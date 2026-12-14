"""Wykrywanie zwolnień ładunku i ocena zrzutu.

Zwolnienie = zmiana wyjścia SERVOn ładunku z "zamknięte" na "otwarte" w SERVO_OUTPUT_RAW (25 Hz). Chwila
zwolnienia: środek przedziału między ostatnią próbką "zamknięte" a pierwszą "otwarte" (time_usec autopilota).
Stan samolotu w tej chwili: interpolacja liniowa GLOBAL_POSITION_INT (10 Hz, time_boot_ms) - pozycja, wysokość,
prędkość nad ziemią; najbliższa próbka ATTITUDE; prędkość względem powietrza z VFR_HUD.
Przewidywany punkt uderzenia liczony modelem balistycznym Etapu 1 (etap1.src.ballistics.release_offset) z
RZECZYWISTEGO stanu: kurs i prędkość nad ziemią z wektora prędkości, wysokość nad terenem z NMT w punkcie
uderzenia (iteracja). Wiatr w modelu - dwa warianty: oszacowany (ten, z którym policzono plan przelotu
zrzutowego) i - tylko w SITL - rzeczywisty wiatr symulatora (SIM_WIND_*). Różnica pokazuje wpływ błędu szacunku
wiatru na trafienie. Dryf ładunku = przesunięcie punktu uderzenia przez wiatr (model z wiatrem - model bez wiatru,
z tego samego stanu w chwili zwolnienia). Do kryterium (criteria.predicted_miss_max_m): wiatr rzeczywisty, gdy znany.
"""
from __future__ import annotations

import math
from collections import deque

import numpy as np

from dataclasses import replace

from .e1 import Payload, get_logger, release_offset
from .geometry import along_cross

log = get_logger("drop")


class DropMonitor:
    def __init__(self, cfg: dict, world, events):
        d = cfg["drop"]
        self.ch = [int(c) for c in d["payload_servos"]]
        self.thr = (int(d["servo_hold_pwm"]) + int(d["servo_release_pwm"])) / 2
        self.window_max = float(d.get("release_window_max_s", 0.5))
        self.w = world
        self.events = events
        self.gpi = deque(maxlen=200)          # (t, lat, lon, alt_msl, alt_rel, vn, ve, vd)
        self.att = deque(maxlen=200)          # (t, roll, pitch, yaw)
        self.airspeed = 0.0
        self.prev = {}                        # kanał -> (t_us, pwm)
        self.pending = []                     # zwolnienia czekające na próbkę pozycji po chwili zwolnienia
        self.releases = []
        self.plan = None                      # info misji: releases (D, cel), payload, kurs
        self.mission_seq = -1
        self.true_wind = None                 # wind.Wind: rzeczywisty wiatr SITL (tylko ocena), None poza SITL

    def set_plan(self, mission):
        self.plan = mission.info

    def observe(self, msg, t):
        if t == "GLOBAL_POSITION_INT":
            self.gpi.append((msg.time_boot_ms / 1000.0, msg.lat / 1e7, msg.lon / 1e7, msg.alt / 1000.0,
                             msg.relative_alt / 1000.0, msg.vx / 100.0, msg.vy / 100.0, msg.vz / 100.0))
            if self.pending:
                self._resolve()
        elif t == "ATTITUDE":
            self.att.append((msg.time_boot_ms / 1000.0, math.degrees(msg.roll), math.degrees(msg.pitch),
                             math.degrees(msg.yaw) % 360))
        elif t == "VFR_HUD":
            self.airspeed = msg.airspeed
        elif t == "MISSION_CURRENT":
            self.mission_seq = msg.seq
        elif t == "SERVO_OUTPUT_RAW" and getattr(msg, "port", 0) == 0:
            for k, ch in enumerate(self.ch):
                pwm = getattr(msg, f"servo{ch}_raw", 0)
                prev = self.prev.get(ch)
                if prev is not None and prev[1] < self.thr <= pwm:
                    t_rel = (prev[0] + msg.time_usec) / 2e6
                    log.info(f"Wykryto ZWOLNIENIE ładunku {k + 1}: SERVO{ch} {prev[1]} -> {pwm} us między "
                             f"t={prev[0] / 1e6:.3f} a {msg.time_usec / 1e6:.3f} s (chwila {t_rel:.3f} s), "
                             f"bieżący punkt misji {self.mission_seq}")
                    self.pending.append({"payload": k + 1, "servo": ch, "t": t_rel, "dt_window_s": (msg.time_usec - prev[0]) / 1e6,
                                         "pwm": pwm, "mission_seq": self.mission_seq})
                self.prev[ch] = (msg.time_usec, pwm)

    def released(self, payload_no: int) -> bool:
        return any(r["payload"] == payload_no for r in self.releases) or any(p["payload"] == payload_no for p in self.pending)

    # ------------------------------------------------------------------ ocena zwolnienia
    def _interp(self, t):
        g = list(self.gpi)
        for a, b in zip(g, g[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / max(b[0] - a[0], 1e-6)
                return tuple(a[i] + f * (b[i] - a[i]) for i in range(1, 8))
        return None

    def _resolve(self):
        rest = []
        for p in self.pending:
            if self.gpi and self.gpi[-1][0] >= p["t"]:
                st = self._interp(p["t"])
                if st is None:                      # brak próbki przed zwolnieniem - najbliższa
                    st = min(self.gpi, key=lambda r: abs(r[0] - p["t"]))[1:]
                self._evaluate(p, st)
            else:
                rest.append(p)
        self.pending = rest

    def _impact(self, pl, pos, gs, course, alt_msl):
        """Punkt uderzenia z modelu balistycznego Etapu 1 dla stanu w chwili zwolnienia; wysokość nad terenem
        w punkcie uderzenia z NMT (iteracja)."""
        imp = np.array(pos, float)
        h, res = None, None
        for _ in range(3):
            h = alt_msl - self.w.ground(*imp)
            dn, de, res = release_offset(pl, gs, h, course)
            imp = np.array([pos[0] + dn, pos[1] + de])
        return imp, h, res

    def _evaluate(self, p, st):
        lat, lon, alt_msl, alt_rel, vn, ve, vd = st
        att = min(self.att, key=lambda r: abs(r[0] - p["t"])) if self.att else (p["t"], 0.0, 0.0, 0.0)
        pos = self.w.ne(lat, lon)
        gs = math.hypot(vn, ve)
        course = math.degrees(math.atan2(ve, vn)) % 360
        rec = {"payload": p["payload"], "servo": p["servo"], "t_boot_s": p["t"], "detect_window_s": p["dt_window_s"],
               "lat": lat, "lon": lon, "n": float(pos[0]), "e": float(pos[1]), "alt_msl": alt_msl, "alt_rel": alt_rel,
               "agl_release_nmt": alt_msl - self.w.ground(*pos), "vn": vn, "ve": ve, "vd": vd, "groundspeed": gs,
               "course_deg": course, "airspeed": self.airspeed, "roll": att[1], "pitch": att[2], "yaw": att[3],
               "mission_seq": p["mission_seq"], "uncertain": p["dt_window_s"] > self.window_max}
        info = self.plan or {}
        rels = info.get("releases", [])
        plan = rels[p["payload"] - 1] if p["payload"] - 1 < len(rels) else None
        if plan:
            psi = info["drop"]["course_deg"]
            D = (plan["release_n"], plan["release_e"])
            a, c = along_cross(pos, D, psi)
            rec.update({"target": plan["target"], "target_source": plan.get("source"), "planned_n": D[0], "planned_e": D[1],
                        "along_err_m": a, "cross_err_m": c, "planned_course_deg": psi, "planned_speed_ms": plan["speed_ms"],
                        "planned_agl_m": plan["alt_agl_m"]})
            pl = Payload(**info["drop"]["payload"]) if "payload" in info["drop"] else None
            if pl is not None:
                tn, te = plan["target_n"], plan["target_e"]
                pl_est = replace(pl, wind_ne_ms=tuple(pl.wind_ne_ms))
                pl_0 = replace(pl, wind_ne_ms=(0.0, 0.0))
                variants = {"est": pl_est, "none": pl_0}
                if self.true_wind is not None:
                    variants["true"] = replace(pl, wind_ne_ms=tuple(float(v) for v in self.true_wind.ne))
                res_v = {k: self._impact(v, pos, gs, course, alt_msl) for k, v in variants.items()}
                main = "true" if "true" in res_v else "est"
                imp, h, res = res_v[main]
                ila, ilo = self.w.ll(*imp)
                ia, ic = along_cross(imp, (tn, te), psi)
                rec.update({"impact_n": float(imp[0]), "impact_e": float(imp[1]), "impact_lat": ila, "impact_lon": ilo,
                            "agl_impact_nmt": h, "fall_time_s": res.time_fall_s, "impact_miss_m": float(math.hypot(imp[0] - tn, imp[1] - te)),
                            "impact_along_m": ia, "impact_cross_m": ic, "target_n": tn, "target_e": te,
                            "impact_wind": "rzeczywisty (SITL)" if main == "true" else "oszacowany (plan)",
                            "wind_ne_ms": list(pl.wind_ne_ms)})
                for k, (q, _, _) in res_v.items():
                    if k == "none":
                        continue
                    a_, c_ = along_cross(q, (tn, te), psi)
                    da, dc = along_cross(q, res_v["none"][0], psi)
                    rec[f"impact_{k}"] = {"miss_m": float(math.hypot(q[0] - tn, q[1] - te)), "along_m": a_, "cross_m": c_,
                                          "drift_along_m": da, "drift_cross_m": dc,
                                          "wind_ne_ms": list(variants[k].wind_ne_ms)}
                if self.true_wind is not None:
                    rec["true_wind_ne_ms"] = list(self.true_wind.ne)
        self.releases.append(rec)
        if rec["uncertain"]:
            log.warning(f"ZRZUT {p['payload']}: zwolnienie w czasie przerwy danych (okno {p['dt_window_s']:.1f} s > "
                        f"{self.window_max:g} s) - chwila i pozycja NIEZNANE programowi, wartości poniżej są orientacyjne; "
                        f"ocena w raporcie z logu autopilota (.BIN)")
        log.info(
            f"ZRZUT {p['payload']} ({rec.get('target', '?')}): t={p['t']:.3f} s, {lat:.7f},{lon:.7f}, "
            f"{alt_msl:.2f} m MSL / {alt_rel:.2f} m wzgl. / {rec['agl_release_nmt']:.2f} m AGL (NMT), kurs nad ziemią "
            f"{course:.1f} deg (odchylenie {att[3]:.1f}), V {gs:.2f} m/s nad ziemią / {self.airspeed:.2f} m/s IAS, "
            f"wznoszenie {-vd:+.2f} m/s, przechylenie {att[1]:+.1f} pochylenie {att[2]:+.1f} deg; "
            + (f"vs D{p['payload']}: {rec['along_err_m']:+.2f} m wzdłuż / {rec['cross_err_m']:+.2f} m w poprzek toru; "
               f"przewidywane uderzenie {rec.get('impact_miss_m', float('nan')):.2f} m od celu "
               f"({rec.get('impact_along_m', float('nan')):+.2f} wzdłuż / {rec.get('impact_cross_m', float('nan')):+.2f} w poprzek, "
               f"wiatr {rec.get('impact_wind', '-')})"
               + (f"; przy wietrze oszacowanym {rec['impact_est']['miss_m']:.2f} m, dryf ładunku "
                  f"{rec['impact_est']['drift_along_m']:+.2f}/{rec['impact_est']['drift_cross_m']:+.2f} m"
                  if "impact_est" in rec else "")
               + (f"; przy rzeczywistym dryf {rec['impact_true']['drift_along_m']:+.2f}/"
                  f"{rec['impact_true']['drift_cross_m']:+.2f} m" if "impact_true" in rec else "")
               if plan else "brak planu zwolnienia"))
        self.events.write("release", **rec)
