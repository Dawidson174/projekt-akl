"""Odtworzenie przebiegu z logu autopilota (dataflash .BIN) - niezależnie od pomiarów programu.

    python -m etap2.bin_analysis runs/<przebieg>        (wywoływane też przez raport)

Z .BIN: MSG (komunikaty: przejścia punktów misji "Mission: N ...", wyrównanie, przyziemienie SITL, rozbrojenie),
MODE, RCOU (wyjścia serw, pętla 50 Hz) -> chwile zwolnień, POS (pozycja) -> położenie w tych chwilach względem
D1/D2 z misji, przyziemienie i zatrzymanie względem pasa, BAT (napięcie).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from .geometry import along_cross


def read_bin(path: Path, types=("MSG", "MODE", "RCOU", "POS", "BAT", "ATT", "GPS")):
    from pymavlink import DFReader
    log = DFReader.DFReader_binary(str(path))
    out = {t: [] for t in types}
    while True:
        m = log.recv_match(type=list(types))
        if m is None:
            break
        out[m.get_type()].append(m)
    return out


def analyze(rdir: Path, world, mission: dict, cfg: dict) -> dict:
    bins = sorted((Path(rdir) / "autopilot").glob("*.BIN"))
    if not bins:
        return {}
    d = read_bin(bins[-1])
    res = {"file": bins[-1].name, "events": []}
    for m in d["MSG"]:
        if any(k in m.Message for k in ("Mission:", "Flare", "Hit ground", "disarm", "Land", "Reached", "Passed",
                                        "Low battery", "Battery", "Flight plan")):
            res["events"].append((round(m.TimeUS / 1e6, 3), m.Message))
    res["modes"] = [(round(m.TimeUS / 1e6, 3), getattr(m, "Mode", None)) for m in d["MODE"]]
    P = np.array([(m.TimeUS / 1e6, m.Lat, m.Lng, m.Alt) for m in d["POS"]]) if d["POS"] else np.empty((0, 4))
    if len(P) < 2:
        return res

    def pos_at(t):
        la, lo, al = (float(np.interp(t, P[:, 0], P[:, k])) for k in (1, 2, 3))
        return la, lo, al
    # zwolnienia z RCOU
    dr = cfg["drop"]
    thr = (dr["servo_hold_pwm"] + dr["servo_release_pwm"]) / 2
    rels = mission["info"].get("releases", [])
    psi = mission["info"].get("drop", {}).get("course_deg")
    res["releases"] = []
    for k, ch in enumerate(dr["payload_servos"]):
        prev = None
        for m in d["RCOU"]:
            v = getattr(m, f"C{ch}", None)
            if v is None:
                break
            if prev is not None and prev[1] < thr <= v:
                t = (prev[0] + m.TimeUS / 1e6) / 2
                la, lo, al = pos_at(t)
                h = 0.3                                    # prędkość: różnica POS (~10 Hz) na przedziale +-0,3 s
                (n0, e0), (n1, e1) = world.ne(*pos_at(t - h)[:2]), world.ne(*pos_at(t + h)[:2])
                att = min(d["ATT"], key=lambda q: abs(q.TimeUS / 1e6 - t)) if d["ATT"] else None
                rec = {"vn": float(n1 - n0) / (2 * h), "ve": float(e1 - e0) / (2 * h), "vd": (pos_at(t - h)[2] - pos_at(t + h)[2]) / (2 * h),
                       "att": [att.Roll, att.Pitch, att.Yaw] if att else None,
                       "payload": k + 1, "servo": ch, "t": round(t, 3), "window_s": round(m.TimeUS / 1e6 - prev[0], 3),
                       "lat": la, "lon": lo, "alt_msl": al}
                if k < len(rels) and psi is not None:
                    a, c = along_cross(world.ne(la, lo), (rels[k]["release_n"], rels[k]["release_e"]), psi)
                    rec.update({"target": rels[k]["target"], "along_err_m": a, "cross_err_m": c})
                res["releases"].append(rec)
                break
            prev = (m.TimeUS / 1e6, v)
    # przyziemienie (SITL: "SIM Hit ground") i zatrzymanie
    hit = [t for t, s in res["events"] if "Hit ground" in s]
    lnd = mission["info"].get("landing")
    if hit and lnd:
        t = hit[-1]
        la, lo, al = pos_at(t)
        p = world.ne(la, lo)
        T = (mission["items"][-1]["n"], mission["items"][-1]["e"])
        a, c = along_cross(p, T, lnd["heading_deg"])
        thr_a = along_cross(p, lnd["threshold_ne"], lnd["heading_deg"])[0]
        res["touchdown"] = {"t": t, "lat": la, "lon": lo, "vs_navland_along_m": a, "cross_m": c, "after_threshold_m": thr_a,
                            "agl_nmt_m": al - world.ground(*p), "on_runway": bool(world.runway.contains(p))}
        ne = np.array([world.ne(x, y) for x, y in zip(P[:, 1], P[:, 2])])
        v = np.r_[np.hypot(*np.diff(ne, axis=0).T) / np.maximum(np.diff(P[:, 0]), 1e-3), 0.0]
        i = int(np.searchsorted(P[:, 0], t))
        j = i + int(np.argmax(v[i:] < 0.3))
        a2, c2 = along_cross(ne[j], T, lnd["heading_deg"])
        res["stop"] = {"t": float(P[j, 0]), "vs_navland_along_m": a2, "cross_m": c2, "rollout_m": a2 - a,
                       "on_runway": bool(world.runway.contains(ne[j])),
                       "to_runway_end_m": world.runway.along(world.runway.end(lnd["heading_deg"]), lnd["heading_deg"])
                       - world.runway.along(ne[j], lnd["heading_deg"])}
    if d["BAT"]:
        res["battery_min_v"] = float(min(m.Volt for m in d["BAT"]))
    return res


def main(argv=None):
    from .world import build_world, load_input
    rdir = Path((argv or sys.argv[1:])[0])
    meta = json.loads((rdir / "run_meta.json").read_text())
    cfg = meta["config"]
    cfg["_dir"] = str(Path(__file__).resolve().parent)
    ver = meta["result"].get("mission_version") or 1
    mission = json.loads((rdir / f"mission_v{ver}.json").read_text())
    w = build_world(cfg, load_input(rdir / "mission_input.yaml"))
    r = analyze(rdir, w, mission, cfg)
    print(json.dumps(r, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
