"""Raport po locie: python -m etap2.report runs/<przebieg>   (uruchamiany też automatycznie na końcu misji)

Wejście: katalog przebiegu (run_meta.json, events.jsonl, track.csv, mission_vN.json, mission_input.yaml).
Wyjście: report.md, map.html (folium, interaktywna legenda jak w etap1 viz), profile.png.
Wszystkie liczby pochodzą z plików przebiegu (rzeczywisty lot SITL), nie z planu - plan jest tylko odniesieniem.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from .drop_monitor import DropMonitor
from .e1 import get_logger, sp
from .geometry import along_cross
from .world import CLASS_PL, build_world, load_input

log = get_logger("report")
STATE_COLORS = {"TAKEOFF": "#f4a261", "TRANSIT": "#e9c46a", "SEARCH": "#90be6d", "DROP_UPDATE": "#43aa8b",
                "DROP_PASS": "#577590", "LANDING": "#b5838d", "ABORT_RTL_LAND": "#e63946"}


def _load(rdir: Path):
    meta = json.loads((rdir / "run_meta.json").read_text())
    events = [json.loads(l) for l in (rdir / "events.jsonl").read_text().splitlines() if l.strip()]
    track = pd.read_csv(rdir / "track.csv") if (rdir / "track.csv").exists() else pd.DataFrame()
    res = meta["result"]
    ver = res.get("mission_version") or max(int(k) for k in meta["missions"])
    mission = json.loads((rdir / f"mission_v{ver}.json").read_text())
    return meta, events, track, mission


def state_times(events) -> list[dict]:
    """Stany programu: początek od połączenia (czas programu, UTC z events.jsonl) i czas autopilota w osobnej kolumnie.
    Czas trwania: w czasie autopilota (niezależny od --speedup), gdy oba końce mają czas autopilota > 0; przed
    pierwszą telemetrią (CONNECT/PREFLIGHT) czas autopilota jest nieznany (0) - wtedy czas programu."""
    from datetime import datetime
    st = [e for e in events if e["kind"] == "state"]
    if not st:
        return []
    t0 = datetime.fromisoformat(st[0]["utc"])
    out = []
    for a, b in zip(st, st[1:] + [None]):
        ta, tb = a["tel"]["t_boot_s"], (b["tel"]["t_boot_s"] if b else None)
        pa = (datetime.fromisoformat(a["utc"]) - t0).total_seconds()
        pb = (datetime.fromisoformat(b["utc"]) - t0).total_seconds() if b else None
        if b is None:
            dur, src = None, ""
        elif ta > 0 and tb > 0:
            dur, src = tb - ta, "autopilot"
        else:
            dur, src = pb - pa, "program"
        out.append({"state": a["new"], "t0": ta, "t1": tb, "t_prog": pa, "dur": dur, "dur_src": src,
                    "reason": a["reason"]})
    return out


def _polyline_dist(P, Q):
    """Odległość każdego punktu P (k,2) od łamanej Q (m,2)."""
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    A, B = Q[:-1], Q[1:]
    AB = B - A
    L2 = np.maximum((AB ** 2).sum(1), 1e-9)
    d = np.full(len(P), np.inf)
    for i in range(len(A)):
        t = np.clip(((P - A[i]) @ AB[i]) / L2[i], 0, 1)
        d = np.minimum(d, np.linalg.norm(P - (A[i] + t[:, None] * AB[i]), axis=1))
    return d


def actual_coverage(world, cfg, track: pd.DataFrame, builder_params, zone=None) -> dict:
    """Pokrycie strefy z RZECZYWISTEGO śladu: kadry co photo_spacing_m drogi (interpolacja śladu), kadr obrócony
    zgodnie z odchyleniem samolotu (kamera sztywna - przy znoszeniu kadr nie leży wzdłuż śladu), środek kadru
    przesunięty o AGL*tan(przechylenie), do pokrycia tylko kadry z |przechylenie| <= max_useful_bank_deg.
    Siatka i test kadru - etap1 search_planner.coverage_grid (planowana trasa daje tylko strefę i rozmiar kadru)."""
    p = builder_params
    # kamera włączona od pierwszego do ostatniego punktu spirali (DO_SET_CAM_TRIGG_DIST) = stany SEARCH i DROP_UPDATE
    air = track[(track["state"].isin(["SEARCH", "DROP_UPDATE"])) & (track["alt_rel"] > 10)]
    if len(air) < 3:
        return {}
    from .coverage_diag import frames_from_track
    zone = zone or sp.Zone(world.zone_ll, "auto")         # make_report: strefa w układzie trasy misji (jak diagnoza)
    ph = frames_from_track(zone, p, air)
    agl = ph["agl"]
    sq = ph["s"]
    route = SimpleNamespace(zone=zone, params=p)
    gx, gy, inside, cov, first = sp.coverage_grid(route, ph)
    pct = 100.0 * (cov & inside).sum() / inside.sum()
    sel = (ph["useful"]) & np.array([zone.contains(a, b) for a, b in zip(ph["cx"], ph["cy"])])
    return {"coverage_pct": float(pct), "frames_total": int(len(sq)), "frames_useful": int(ph["useful"].sum()),
            "frames_useful_in_zone": int(sel.sum()), "agl_mean_m": float(np.nanmean(agl[sel])) if sel.any() else float("nan"),
            "agl_min_m": float(np.nanmin(agl[sel])) if sel.any() else float("nan"),
            "agl_max_m": float(np.nanmax(agl[sel])) if sel.any() else float("nan")}


def track_from_bin(rdir: Path, world, events) -> pd.DataFrame:
    """Pełny ślad z logu autopilota (POS + ATT, ~10 Hz) ze stanem programu przypisanym po czasie autopilota.
    Niezależny od łącza programu (przerwa łącza = luka w track.csv, ale nie w .BIN)."""
    from .bin_analysis import read_bin
    bins = sorted((Path(rdir) / "autopilot").glob("*.BIN"))
    if not bins:
        return pd.DataFrame()
    d = read_bin(bins[-1], types=("POS", "ATT", "GPS"))
    if not d["POS"] or not d["ATT"]:
        return pd.DataFrame()
    t = np.array([m.TimeUS / 1e6 for m in d["POS"]])
    ta = np.array([m.TimeUS / 1e6 for m in d["ATT"]])
    roll = np.interp(t, ta, [m.Roll for m in d["ATT"]])
    yaw = np.degrees(np.interp(t, ta, np.unwrap(np.radians([m.Yaw for m in d["ATT"]])))) % 360   # kamera sztywna: kadr wg odchylenia
    gps = [m for m in d["GPS"] if getattr(m, "I", 0) == 0]
    if gps:
        tg = np.array([m.TimeUS / 1e6 for m in gps])
        gs = np.interp(t, tg, [m.Spd for m in gps])
        crs = np.degrees(np.interp(t, tg, np.unwrap(np.radians([m.GCrs for m in gps])))) % 360
    else:
        gs = crs = np.full(len(t), np.nan)
    lat = np.array([m.Lat for m in d["POS"]])
    lon = np.array([m.Lng for m in d["POS"]])
    alt = np.array([m.Alt for m in d["POS"]])
    st = state_times(events)
    state = np.array([""] * len(t), dtype=object)
    for s in st:
        hi = s["t1"] if s["t1"] is not None else np.inf
        state[(t >= s["t0"]) & (t < hi)] = s["state"]
    agl = np.array([a - world.ground(*world.ne(la, lo)) for a, la, lo in zip(alt, lat, lon)])
    return pd.DataFrame({"t_boot_s": t, "lat": lat, "lon": lon, "alt_msl": alt, "agl_nmt": agl, "roll": roll,
                         "yaw": yaw, "groundspeed": gs, "course": crs, "state": state, "alt_rel": alt - world.home_msl})


def path_deviation(world, mission, track) -> dict:
    """Odległość śladu od zaplanowanej trasy (łamana punktów NAV) w fazach przelotu, przeszukiwania i zrzutu."""
    out = {}
    nav = [it for it in mission["items"] if it["command"] in (16, 21) and it.get("n") is not None]
    for phase in ("transit", "search", "drop_approach", "drop_pass"):
        pts = [it for it in nav if it["phase"] == phase]
        idx = [i for i, it in enumerate(nav) if it["phase"] == phase]
        if not idx:
            continue
        lo, hi = max(idx[0] - 1, 0), idx[-1]
        Q = np.array([[nav[i]["n"], nav[i]["e"]] for i in range(lo, hi + 1)])
        seqs = [i for i, it in enumerate(mission["items"]) if it["phase"] == phase]
        tr = track[track["mission_seq"].between(min(seqs), max(seqs))]
        if len(tr) < 2 or len(Q) < 2:
            continue
        P = np.array([world.ne(a, b) for a, b in zip(tr["lat"], tr["lon"])])
        d = _polyline_dist(P, Q)
        out[phase] = {"mean_m": float(d.mean()), "max_m": float(d.max()), "p95_m": float(np.percentile(d, 95)), "n": int(len(d))}
    return out


def _fmt(v, f="{:.2f}"):
    return "-" if v is None or (isinstance(v, float) and not math.isfinite(v)) else f.format(v)


def wind_summary(res: dict) -> dict:
    """Wiatr lotu z wyników programu: rzeczywisty (SITL), użyty w planie v2, szacunek autopilota, prognoza."""
    sw = res.get("sitl_wind") or {}
    w = res.get("wind") or {}
    true = sw.get("true_at_drop_agl")
    used = w.get("used")
    ref = true if true is not None else used
    return {"true": true, "used": used, "estimate": w.get("estimate"), "forecast": w.get("forecast"),
            "reliable": w.get("reliable"), "error_vs_true": w.get("error_vs_true"), "sim": sw.get("sim"),
            "ref_speed_ms": None if ref is None else float(ref["speed_ms"]),
            "ref_from_deg": None if ref is None else float(ref["from_deg"]),
            "ref_kind": "rzeczywisty (SITL)" if true is not None else ("użyty w planie" if used else None)}


def leg_time_factor(V: float, speed_ms: float, from_deg: float, lane_heading_deg: float) -> float:
    """Czynnik czasu pary pasów (tam i z powrotem) przy wietrze względem lotu bez wiatru, ta sama prędkość
    względem powietrza V: V*sqrt(V^2 - wc^2) / (V^2 - w^2) (wc - składowa poprzeczna). Zawroty pominięte."""
    wc = speed_ms * math.sin(math.radians(from_deg - lane_heading_deg))
    den = V * V - speed_ms * speed_ms
    return float("inf") if den <= 0 or abs(wc) >= V else V * math.sqrt(V * V - wc * wc) / den


def search_end_from_bin(mission: dict, binr: dict) -> float | None:
    """Chwila minięcia ostatniego punktu spirali według komunikatów MSG autopilota."""
    last = max((i for i, it in enumerate(mission["items"]) if it["phase"] == "search" and it["command"] == 16), default=None)
    return next((t for t, m in binr.get("events", []) if m.startswith((f"Reached waypoint #{last} ", f"Passed waypoint #{last} "))), None)


def from_bin_if_uncertain(r: dict, cfg: dict, world, mission: dict, binr: dict) -> dict:
    """Zwolnienie w czasie przerwy łącza (okno wykrycia > drop.release_window_max_s): ten sam model balistyczny, ale stan samolotu
    z .BIN. Bez .BIN: pola oceny usunięte (kryterium trafienia niespełnione). Pozostałe zwolnienia bez zmian."""
    win = r.get("detect_window_s") or 0.0
    if win <= float(cfg["drop"].get("release_window_max_s", 0.5)):
        return r
    b = next((x for x in binr.get("releases", []) if x["payload"] == r["payload"]), None)
    if b is None:
        return {**{k: v for k, v in r.items() if not k.startswith("impact_") and k not in ("along_err_m", "cross_err_m")},
                "uncertain": True, "program_window_s": win}
    mon = DropMonitor(cfg, world, SimpleNamespace(write=lambda *a, **k: None))
    mon.plan, mon.airspeed = mission["info"], float("nan")
    if r.get("true_wind_ne_ms"):
        mon.true_wind = SimpleNamespace(ne=r["true_wind_ne_ms"])
    if b.get("att"):
        mon.att.append((b["t"], *b["att"]))
    mon._evaluate({"payload": b["payload"], "servo": b["servo"], "t": b["t"], "dt_window_s": b["window_s"],
                   "mission_seq": r.get("mission_seq")},
                  (b["lat"], b["lon"], b["alt_msl"], b["alt_msl"] - world.home_msl, b["vn"], b["ve"], b["vd"]))
    return {**mon.releases[0], "uncertain": True, "program_window_s": win, "state_source": ".BIN"}


def make_report(rdir: str | Path) -> Path:
    rdir = Path(rdir)
    meta, events, track, mission = _load(rdir)
    cfg = meta["config"]
    cfg["_dir"] = str(Path(__file__).resolve().parent)
    world = build_world(cfg, load_input(rdir / "mission_input.yaml"))
    res = meta["result"]
    info = mission["info"]
    from .coverage_diag import mission_builder_for
    params = mission_builder_for(world, info).search_params()
    st = state_times(events)
    is_search = "search" in info.get("prefix", {})
    cov, diag = {}, {}
    if is_search:
        try:
            btrack = track_from_bin(rdir, world, events)
        except Exception as e:
            log.warning(f"Ślad z .BIN niedostępny: {e!r}")
            btrack = pd.DataFrame()
        src = (btrack, "log autopilota .BIN (POS ~10 Hz)") if len(btrack) else (track, "track.csv programu (2 Hz)")
        try:
            from .coverage_diag import search_route
            zone = search_route(world, info).zone
        except Exception as e:
            log.warning(f"Trasa przeszukiwania z misji niedostępna ({e!r}) - strefa w układzie 'auto'")
            zone = None
        cov = actual_coverage(world, cfg, src[0], params, zone) if len(src[0]) else {}
        if cov:
            cov["source"] = src[1]
            try:
                from . import coverage_diag
                diag = coverage_diag.analyze(rdir, world, cfg, info, src[0])
            except Exception as e:
                log.error(f"Diagnoza pokrycia nieudana: {e!r}")
    dev = path_deviation(world, mission, track) if len(track) else {}
    crit = cfg["criteria"]
    L = [f"# Raport z lotu SITL: {rdir.name}\n",
         f"- autopilot: {res.get('autopilot_version') or meta.get('autopilot_version') or '-'}",
         f"- wejście: `{Path(meta['input']).name}`; wersja misji wykonana: v{res.get('mission_version')}",
         f"- **status: {res.get('status')}** (kod wyjścia {res.get('exit')}, stan końcowy {res.get('final_state')})",
         f"- decyzja podmiany ogona: {res.get('drop_update', '-')}", ""]
    # fazy
    L += ["## Czasy faz", "", "Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od "
          "`--speedup`), a przed pierwszą telemetrią w czasie programu.", "",
          "| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |", "|---|---|---|---|---|"]
    for s in st:
        L.append(f"| {s['state']} | {s['t_prog']:.1f} | {s['t0']:.1f} | {_fmt(s['dur'], '{:.1f}')}"
                 f"{' (program)' if s['dur_src'] == 'program' else ''} | {s['reason']} |")
    t_arm = res.get("armed_t")
    t_end = st[-1]["t0"] if st else None
    if t_arm and t_end:
        L.append(f"\nCzas od uzbrojenia do końca: **{t_end - t_arm:.1f} s**.")
    # start
    tk = res.get("takeoff")
    L += ["", "## Start", ""]
    if tk:
        L.append(f"Kurs na rozbiegu (GPS, {tk['samples']} próbek): {tk['course_mean_deg']:.2f}° vs oś pasa "
                 f"{tk['runway_heading_deg']:.2f}° → odchyłka **{tk['dev_deg']:+.2f}°** (maks. {tk['dev_max_deg']:.2f}°), "
                 f"kryterium ±{crit['takeoff_heading_tol_deg']}°: **{'OK' if abs(tk['dev_deg']) <= crit['takeoff_heading_tol_deg'] else 'NIE'}**.")
    L.append(f"Wybór zwrotu: {info['prefix']['takeoff']['reason']}")
    # wiatr
    ws = wind_summary(res)
    L += ["", "## Wiatr", ""]
    if not any((ws["true"], ws["used"])):
        L.append("Brak danych o wietrze w wynikach przebiegu (lot sprzed pkt 4 albo przerwany przed DROP_UPDATE).")
    else:
        L += ["| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |", "|---|---|---|---|---|"]

        def wrow(name, d, note=None):
            if d:
                L.append(f"| {name} | {d['speed_ms']:.2f} | {d['from_deg']:.0f} | {d.get('n_ms', 0):+.2f} / "
                         f"{d.get('e_ms', 0):+.2f} | {note or d.get('source', '')} |")
        if ws["sim"]:
            sim = ws["sim"]
            wrow("rzeczywisty (SITL) na wysokości zrzutu", ws["true"],
                 f"SIM_WIND_SPD {sim.get('SIM_WIND_SPD', 0):g}, SIM_WIND_DIR {sim.get('SIM_WIND_DIR', 0):g}, "
                 f"SIM_WIND_TURB {sim.get('SIM_WIND_TURB', 0):g}, SIM_WIND_T {sim.get('SIM_WIND_T', float('nan')):g} - tylko do "
                 f"oceny (i kierunku startu w trybie testowym)")
        e = ws["estimate"]
        if e and e.get("n"):
            L.append(f"| oszacowany przez autopilota (WIND) | {e['speed_ms']:.2f} | {e['from_deg']:.0f} | {e['n_ms']:+.2f} / "
                     f"{e['e_ms']:+.2f} | średnia wektorowa {e['n']} próbek z t {e['window_s'][0]:.0f}-{e['window_s'][1]:.0f} s, "
                     f"rozrzut RMS {e['rms_ms']:.2f} m/s, chwilowo {e['speed_min_ms']:.2f}-{e['speed_max_ms']:.2f} m/s |")
        wrow("prognoza (config.yaml wind)", ws["forecast"])
        wrow("**użyty w planie przelotu zrzutowego i lądowania (v2)**", ws["used"])
        er = ws["error_vs_true"]
        if er:
            L.append(f"\nBłąd wiatru użytego w planie względem rzeczywistego: **{er['vector_ms']:.2f} m/s** (wzdłuż kursu "
                     f"zrzutu {er['along_ms']:+.2f} m/s, w poprzek {er['cross_ms']:+.2f} m/s). Model: 1 m/s błędu wzdłuż kursu "
                     f"to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość "
                     f"nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).")
    # pokrycie
    L += ["", "## Przeszukiwanie", ""]
    if not is_search:
        L.append(f"Lot testowy ({mission['label']}) - bez przeszukiwania i zrzutów.")
    pm = info["prefix"]["search"]["metrics"] if is_search else None
    if pm: L.append(f"Plan: spirala {pm['lanes']} pasów, {pm['length_m']:.0f} m, pokrycie planowane {pm['coverage_pct']:.2f}%; "
             f"kadr {info['prefix']['search']['footprint_along_m']:.1f} × {info['prefix']['search']['footprint_cross_m']:.1f} m "
             f"(AR0234, f = 8 mm, 50 m AGL), odstęp pasów {info['prefix']['search']['lane_spacing_m']:.1f} m, zdjęcia co "
             f"{info['prefix']['search']['photo_spacing_m']:.1f} m.")
    if cov:
        L.append(f"Rzeczywisty ślad ({cov.get('source', '?')}): pokrycie strefy **{cov['coverage_pct']:.2f}%** (kadry co "
                 f"{params.photo_spacing_m:.1f} m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ "
                 f"{params.max_useful_bank_deg:.0f}°: {cov['frames_useful']}/{cov['frames_total']} kadrów, "
                 f"w strefie {cov['frames_useful_in_zone']}); AGL (NMT) kadrów w strefie: średnio {cov['agl_mean_m']:.1f} m "
                 f"({cov['agl_min_m']:.1f}–{cov['agl_max_m']:.1f} m).")
    # log autopilota: kontrola niezależna; ocena tam, gdzie program nie miał danych (przerwa łącza)
    try:
        from .bin_analysis import analyze
        binr = analyze(rdir, world, mission, cfg)
    except Exception as e:                                    # raport ma powstać także bez .BIN
        log.warning(f"Analiza .BIN nieudana: {e!r}")
        binr = {}
    search_s = sum(s["dur"] or 0.0 for s in st if s["state"] in ("SEARCH", "DROP_UPDATE")) if is_search else None
    link_note = ""
    if search_s and any(f["type"] == "link_lost" and f.get("state") == "SEARCH" for f in res.get("failsafe") or []):
        t0 = next(s["t0"] for s in st if s["state"] == "SEARCH")
        t1 = search_end_from_bin(mission, binr)
        link_note = (f" Przerwa łącza w trakcie przeszukiwania: program zobaczył jego koniec z opóźnieniem ({search_s:.1f} s), "
                     + (f"dlatego koniec wzięty z .BIN (ostatni punkt spirali, t = {t1:.1f} s)." if t1 else
                        "a bez .BIN nie da się tego poprawić - czas zawyżony."))
        search_s = t1 - t0 if t1 else search_s
    if search_s:
        base = crit.get("search_time_base_s")
        L.append(f"Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): "
                 f"**{search_s:.1f} s**" + (f" ({100 * (search_s / base - 1):+.1f}% względem {base:.1f} s przed "
                                             f"poprawkami pokrycia)" if base else "") + "." + link_note)
    wthr = float((cfg.get("wind_estimate") or {}).get("min_valid_ms", 0.5))      # poniżej: wiatr traktowany jako 0
    windy = ws["ref_speed_ms"] is not None and ws["ref_speed_ms"] > wthr
    if search_s and windy and diag:
        lanes = [d["heading_deg"] for d in (diag.get("drift") or {}).get("legs_by_direction", [])]
        if lanes:
            f = leg_time_factor(float(params.speed_ms), ws["ref_speed_ms"], ws["ref_from_deg"], lanes[0])
            L.append(f"Wiatr {ws['ref_kind']} {ws['ref_speed_ms']:.1f} m/s z {ws['ref_from_deg']:.0f}° > {wthr:g} m/s: "
                     f"kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = {params.radius_m:.1f} m "
                     f"(bez wiatru {replace(params, wind_speed_ms=0.0).radius_m:.1f} m). Oczekiwany czynnik czasu pasów "
                     f"(tam i z powrotem, {params.speed_ms:g} m/s względem powietrza, pasy {lanes[0]:.0f}°/"
                     f"{(lanes[0] + 180) % 360:.0f}°): ×{f:.3f} ({100 * (f - 1):+.1f}%); zawroty z wiatrem dodatkowo dłuższe.")
    if cov and windy and crit.get("coverage_min_pct") is not None and diag:
        gap = float(crit["coverage_min_pct"]) - cov["coverage_pct"]
        dr = diag.get("drift") or {}
        legs = dr.get("legs_by_direction", [])
        bc, bz = diag.get("by_category_m2", {}), diag.get("by_cause_m2", {})
        L.append(f"Wpływ wiatru na pokrycie: {cov['coverage_pct']:.2f}% "
                 + (f"(**{gap:.2f} p.p. poniżej kryterium {crit['coverage_min_pct']}%**)" if gap > 0 else
                    f"(kryterium {crit['coverage_min_pct']}% spełnione)")
                 + f"; dziury {diag.get('holes_m2', 0):.0f} m² (brzeg długi {bc.get('long', 0):.0f}, krótki "
                 f"{bc.get('short', 0):.0f}, środek {bc.get('inner', 0):.0f}; przyczyna przechylenie "
                 f"{bz.get('bank', 0):.0f} / położenie {bz.get('position', 0):.0f} m²); "
                 + "; ".join(f"pasy {b_['heading_deg']:.0f}°: kąt znoszenia {_fmt(b_['crab_mean_deg'], '{:+.1f}')}°, "
                             f"odchyłka od pasa {b_['dev_mean_m']:+.1f} m (95% |{b_['dev_abs_p95_m']:.1f}|), V nad ziemią "
                             f"{_fmt(b_['groundspeed_mean_ms'], '{:.1f}')} m/s" for b_ in legs) + ".")
    if diag:
        from .coverage_diag import summary_lines
        L += summary_lines(diag)
    if dev:
        L += ["", "Odległość śladu od zaplanowanej trasy (łamana punktów misji):", "",
              "| faza | średnio [m] | 95% [m] | maks. [m] | próbek |", "|---|---|---|---|---|"]
        for k, v in dev.items():
            L.append(f"| {k} | {v['mean_m']:.2f} | {v['p95_m']:.2f} | {v['max_m']:.2f} | {v['n']} |")
    # zrzuty
    di = info.get("drop") or {}
    dplan = (f"Plan: {' → '.join(di['order'])}, kurs {di['course_deg']:.1f}°, V = {di['speed_ms']:g} m/s nad ziemią / "
             f"{di['airspeed_ms']:.2f} m/s względem powietrza, kąt znoszenia {di.get('crab_deg', 0):+.1f}°, "
             f"{di['alt_agl_m']:.0f} m AGL, {'DWA PRZELOTY' if di.get('passes') == 2 else 'jeden przelot'}, odstęp zwolnień "
             f"{di['release_interval_s']:.2f} s; kompensacja opóźnienia mission.update(): "
             f"{info['releases'][0].get('lead_m', 0):.2f} m.") if di else "Brak przelotu zrzutowego w tej misji."
    L += ["", "## Zrzuty", "", dplan]
    if di.get("decision"):
        L += ["", di["decision"]]
    dps = res.get("drop_pass")
    if dps:
        lo_, hi_ = cfg["drop"]["speed_min_ms"], cfg["drop"]["speed_max_ms"]
        L += ["", f"Prosta zrzutowa ({dps['samples']} próbek telemetrii): prędkość względem powietrza "
                  f"{dps['airspeed_mean_ms']:.2f} m/s ({dps['airspeed_min_ms']:.2f}-{dps['airspeed_max_ms']:.2f}; plan "
                  f"{dps['planned']['airspeed_ms']:.2f}; zakres {lo_:g}-{hi_:g} m/s: "
                  f"**{'OK' if dps['airspeed_in_range'] else 'POZA ZAKRESEM'}**), nad ziemią {dps['groundspeed_mean_ms']:.2f} m/s "
                  f"(plan {dps['planned']['groundspeed_ms']:g}), kąt znoszenia {dps['crab_mean_deg']:+.1f}° (plan "
                  f"{dps['planned']['crab_deg']:+.1f}°, maks. |{dps['crab_abs_max_deg']:.1f}|°), maks. |przechylenie| "
                  f"{dps['roll_abs_max_deg']:.1f}°."]
    L += ["",
          "| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    rels = [from_bin_if_uncertain(r, cfg, world, mission, binr) for r in res.get("releases", [])]
    for r in rels:
        L.append(f"| {r['payload']} | {CLASS_PL.get(r.get('target'), r.get('target'))} | {r.get('target_source', '-')} | "
                 f"{r['t_boot_s']:.2f} | {_fmt(r.get('along_err_m'), '{:+.2f}')} / {_fmt(r.get('cross_err_m'), '{:+.2f}')} | "
                 f"{r['agl_release_nmt']:.2f} | {r['groundspeed']:.2f} | {r['course_deg']:.1f} | {r['roll']:+.1f} | "
                 f"**{_fmt(r.get('impact_miss_m'))}** ({_fmt(r.get('impact_along_m'), '{:+.2f}')} / {_fmt(r.get('impact_cross_m'), '{:+.2f}')}) |")
    if any(r.get("uncertain") for r in rels):
        rels_note = [f"Ładunek {r['payload']}: zwolnienie w czasie przerwy łącza (okno wykrycia {r['program_window_s']:.1f} s), program "
                     f"nie znał chwili ani pozycji. " + ("Wiersz policzony tym samym modelem ze stanu samolotu w logu .BIN."
                                                         if r.get("state_source") else "Brak .BIN: trafienia nie da się ocenić.")
                     for r in rels if r.get("uncertain")]
    else:
        rels_note = []
    if not rels:
        L.append("| - | brak zwolnień | | | | | | | | |")
    L += [x for n in rels_note for x in ("", n)]
    if any("impact_est" in r or "impact_true" in r for r in rels):
        L += ["", "Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; "
                  "dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):", "",
              "| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | "
              "wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |",
              "|---|---|---|---|---|---|"]
        def miss(x):
            return "-" if not x else f"{x['miss_m']:.2f} ({x['along_m']:+.2f} / {x['cross_m']:+.2f})"

        def drift(x):
            return "-" if not x else f"{x['drift_along_m']:+.2f} / {x['drift_cross_m']:+.2f}"
        for r in rels:
            t_, e_ = r.get("impact_true"), r.get("impact_est")
            L.append(f"| {r['payload']} | {miss(t_)} | {drift(t_)} | {miss(e_)} | {drift(e_)} | "
                     f"{_fmt(r.get('fall_time_s'))} |")
    # lądowanie
    lg = res.get("landing") or {}
    L += ["", "## Lądowanie", ""]
    lnd = info["landing"]
    L.append(f"Kurs lądowania {lnd['heading_deg']:.1f}° ({lnd['reason']}). Plan: przyziemienie "
             f"{cfg['landing']['touchdown_from_threshold_m']:.0f} m za progiem, zapas planowany {lnd['margin_m']:.1f} m.")
    if lg.get("touchdown"):
        td, sp_ = lg["touchdown"], lg["stop"]
        L.append(f"Przyziemienie: {td['lat']:.7f}, {td['lon']:.7f}, {td['along_m'] - lnd['touchdown_along_m']:+.1f} m "
                 f"względem planowanego punktu wzdłuż osi, {td['cross_m']:+.2f} m w poprzek, na pasie: {td['on_runway']}.")
        L.append(f"Zatrzymanie: {sp_['to_runway_end_m']:.1f} m przed końcem pasa, {sp_['cross_m']:+.2f} m od osi, "
                 f"na pasie: **{sp_['on_runway']}**; dobieg od przyziemienia {sp_['along_m'] - td['along_m']:.1f} m.")
    if binr:
        (rdir / "bin_summary.json").write_text(json.dumps(binr, indent=1, ensure_ascii=False, default=float))
        L += ["", "## Kontrola z logu autopilota (.BIN)", "",
              f"Plik `autopilot/{binr['file']}`: {len(binr['events'])} komunikatów misji (MSG), zmiany trybu: "
              + ", ".join(f"{t:.1f} s → {m}" for t, m in binr.get("modes", [])[:6]) + "."]
        if binr.get("releases"):
            L += ["", "| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |",
                  "|---|---|---|---|---|"]
            for b in binr["releases"]:
                pr = next((r for r in res.get("releases", []) if r["payload"] == b["payload"]), {})
                L.append(f"| {b['payload']} | {b['t']:.3f} ({b['window_s'] * 1000:.0f} ms) | {pr.get('t_boot_s', float('nan')):.3f} | "
                         f"{b.get('along_err_m', float('nan')):+.2f} / {b.get('cross_err_m', float('nan')):+.2f} m | "
                         f"{_fmt(pr.get('along_err_m'), '{:+.2f}')} / {_fmt(pr.get('cross_err_m'), '{:+.2f}')} m |")
        if binr.get("touchdown"):
            td, stp = binr["touchdown"], binr["stop"]
            L.append(f"\nPrzyziemienie (SITL „Hit ground”): {td['after_threshold_m']:.1f} m za progiem, "
                     f"{td['vs_navland_along_m']:+.1f} m względem NAV_LAND, {td['cross_m']:+.2f} m od osi, AGL (NMT) "
                     f"{td['agl_nmt_m']:+.2f} m, na pasie: {td['on_runway']}. Zatrzymanie: {stp['vs_navland_along_m']:+.1f} m "
                     f"względem NAV_LAND (dobieg {stp['rollout_m']:.1f} m), {stp['to_runway_end_m']:.0f} m przed końcem pasa, "
                     f"na pasie: {stp['on_runway']}.")
    # failsafe
    fs = res.get("failsafe") or []
    L += ["", "## Failsafe", ""]
    td_t = (lg.get("touchdown") or {}).get("t_boot_s")
    L += [f"- {f['type']} t={f.get('t_boot_s', 0):.1f} s: " + ", ".join(f"{k}={v}" for k, v in f.items() if k not in ("type", "t_boot_s"))
          + (f"; przyziemienie {td_t - f['t_boot_s']:.1f} s po decyzji" if td_t and f.get("t_boot_s") else "")
          for f in fs] or ["- brak zdarzeń failsafe"]
    if res.get("battery_min_v") is not None:
        L.append(f"- min. napięcie baterii: {res['battery_min_v']:.2f} V")
    # kryteria
    L += ["", "## Kryteria (config.yaml: criteria)", ""]
    ok_t = tk is not None and abs(tk["dev_deg"]) <= crit["takeoff_heading_tol_deg"]
    ok_r = len(rels) >= crit["releases_required"]
    ok_m = ok_r and all((r.get("impact_miss_m") or 1e9) <= crit["predicted_miss_max_m"] for r in rels)
    ok_l = bool(lg.get("stop", {}).get("on_runway")) and bool(lg.get("touchdown", {}).get("on_runway"))
    ok_d = any(e["kind"] == "moment" and e["key"] == "disarmed" for e in events)
    checks = [(f"start wzdłuż osi pasa (±{crit['takeoff_heading_tol_deg']}°)", ok_t),
              (f"zwolnienia: {len(rels)}/{crit['releases_required']}", ok_r),
              (f"przewidywany błąd trafienia ≤ {crit['predicted_miss_max_m']} m", ok_m),
              ("przyziemienie i zatrzymanie na pasie", ok_l), ("rozbrojenie", ok_d)]
    fs_landed = res.get("exit") == 2                              # misja przerwana przez failsafe
    if not info.get("drop") or fs_landed:                         # lot testowy / failsafe: kryteria zrzutu nie dotyczą
        checks = [c for i, c in enumerate(checks) if i not in (1, 2)]
        ok_r = ok_m = None
    if fs_landed:
        checks.insert(0, ("misja przerwana przez failsafe, powrót nad pas i lądowanie (karta 4.2)", True))
    ok_c = ok_s = None
    if cov and not fs_landed and crit.get("coverage_min_pct") is not None:
        ok_c = cov["coverage_pct"] >= float(crit["coverage_min_pct"])
        checks.append((f"pokrycie strefy {cov['coverage_pct']:.2f}% ≥ {crit['coverage_min_pct']}%", ok_c))
    if search_s and not fs_landed and crit.get("search_time_base_s"):
        lim = float(crit["search_time_base_s"]) * (1 + float(crit["search_time_increase_max_pct"]) / 100)
        ok_s = search_s <= lim
        checks.append((f"czas przeszukiwania {search_s:.1f} s {'≤' if ok_s else '>'} {lim:.1f} s (limit "
                       f"+{crit['search_time_increase_max_pct']}% względem {crit['search_time_base_s']} s, lot "
                       f"{100 * (search_s / float(crit['search_time_base_s']) - 1):+.1f}%)"
                       + ("" if ok_s else " - KRYTERIUM NIESPEŁNIONE"), ok_s))
    for name, ok in checks:
        L.append(f"- {'✅' if ok else '❌'} {name}")
    summary = {"takeoff_ok": ok_t, "releases_ok": ok_r, "miss_ok": ok_m, "landing_ok": ok_l, "disarmed": ok_d,
               "failsafe_landed": fs_landed, "failsafe_types": [f["type"] for f in fs],
               "coverage_pct": cov.get("coverage_pct"), "coverage_ok": ok_c, "search_time_s": search_s,
               "search_time_ok": ok_s, "holes_m2": diag.get("holes_m2"), "holes_by_category_m2": diag.get("by_category_m2"),
               "holes_by_cause_m2": diag.get("by_cause_m2"), "deviation": dev,
               "mission_time_s": (t_end - t_arm) if t_arm and t_end else None,
               "wind": ws, "windy": windy, "drop_pass": dps,
               "drop": {k: di.get(k) for k in ("order", "course_deg", "speed_ms", "airspeed_ms", "crab_deg", "passes",
                                               "speed_nominal_ms", "airspeed_nominal_ms", "speed_changed",
                                               "release_interval_s", "decision")} if di else None,
               "releases": [{"payload": r["payload"], "target": r.get("target"), "target_source": r.get("target_source"),
                             "along_err_m": r.get("along_err_m"), "cross_err_m": r.get("cross_err_m"),
                             "impact_miss_m": r.get("impact_miss_m"), "impact_wind": r.get("impact_wind"),
                             "t_boot_s": r["t_boot_s"], "state_source": r.get("state_source") or "program",
                             "impact_true": r.get("impact_true"), "impact_est": r.get("impact_est")} for r in rels]}
    (rdir / "report_summary.json").write_text(json.dumps(summary, indent=1, default=float))
    L += ["", "Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, "
          "`autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`"
          + (", `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`" if diag else "") + "."]
    (rdir / "report.md").write_text("\n".join(L) + "\n")
    try:
        profile_png(rdir / "profile.png", track, st)
    except Exception as e:
        log.error(f"Wykres profilu nieudany: {e!r}")
    try:
        map_html(rdir / "map.html", world, meta, mission, track, rels, lg, diag)
    except Exception as e:
        log.error(f"Mapa nieudana: {e!r}")
    log.info(f"Raport: {rdir / 'report.md'}")
    return rdir / "report.md"


def profile_png(out: Path, track: pd.DataFrame, st):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if track.empty:
        return
    t = track["t_boot_s"]
    fig, ax = plt.subplots(2, 1, figsize=(12, 6.5), sharex=True)
    ax[0].plot(t, track["alt_rel"], label="wysokość względem home [m]", color="#1d3557")
    ax[0].plot(t, track["agl_nmt"], label="wysokość nad terenem (NMT) [m]", color="#457b9d", ls="--")
    ax[1].plot(t, track["groundspeed"], label="prędkość nad ziemią [m/s]", color="#2a9d8f")
    ax[1].plot(t, track["airspeed"], label="prędkość względem powietrza [m/s]", color="#e76f51")
    for s in st:
        if s["state"] in STATE_COLORS and s["t1"] is not None:
            for a in ax:
                a.axvspan(s["t0"], s["t1"], color=STATE_COLORS[s["state"]], alpha=0.18, lw=0)
            ax[0].text((s["t0"] + s["t1"]) / 2, ax[0].get_ylim()[1] * 0.97 if False else 2, s["state"], rotation=90,
                       fontsize=7, ha="center", va="bottom", color="#333")
    ax[0].set_ylabel("m")
    ax[1].set_ylabel("m/s")
    ax[1].set_xlabel("czas autopilota [s]")
    for a in ax:
        a.grid(alpha=0.3)
        a.legend(loc="upper right", fontsize=8)
    ax[0].set_title("Profil lotu: wysokość i prędkość, tło = stan programu")
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)


def map_html(out: Path, world, meta, mission, track, rels, landing, diag=None):
    import folium
    from etap1.src import viz
    zone = world.zone_ll.tolist()
    rw = [list(world.ll(*p)) for p in world.runway.ne]
    c = np.mean(np.vstack([zone, rw]), axis=0)
    m = folium.Map(location=[float(c[0]), float(c[1])], zoom_start=17, max_zoom=21, tiles=None)
    folium.TileLayer(viz.ESRI, attr="Esri World Imagery", name="Ortofoto (Esri)", max_zoom=21, max_native_zoom=19).add_to(m)
    folium.TileLayer("OpenStreetMap", name="OSM", max_zoom=21, max_native_zoom=19).add_to(m)
    groups = {}

    def G(key, name):
        groups[key] = folium.FeatureGroup(name, overlay=True, control=False).add_to(m)
        return groups[key]
    folium.Polygon(rw + [rw[0]], color="white", weight=3, fill=True, fill_opacity=0.15, tooltip="Pas startowy i lądowisko").add_to(G("runway", "Pas"))
    folium.Polygon(zone, color="yellow", weight=3, fill=True, fill_opacity=0.05, tooltip="Strefa przeszukiwania").add_to(G("zone", "Strefa"))
    inp = meta.get("input")
    # cele, na które misja faktycznie zrzucała (ogon wykonanej misji): w Etapie 3 z wizji albo punkty zapasowe
    srcs = {r["target"]: r.get("source", "") for r in mission["info"].get("releases", [])}
    input_used = bool(srcs) and all("mission_input" in v for v in srcs.values())
    ft = G("targets", "Cele z mission_input.yaml")
    for k, p in world.inp["targets"].items():
        if input_used:
            folium.Marker(list(p), icon=folium.Icon(color="red" if k == "mannequin" else "blue", icon="screenshot"),
                          tooltip=f"CEL {CLASS_PL[k]}: {p[0]:.7f}, {p[1]:.7f}").add_to(ft)
        else:   # dane wejściowe nieużyte do zrzutu (cele z wizji / punkty zapasowe)
            folium.CircleMarker(list(p), radius=7, color="white", weight=2, fill=True, fill_color="gray", fill_opacity=0.8,
                                tooltip=f"{CLASS_PL[k]}: współrzędne z mission_input.yaml (dane wejściowe; zrzut w tym "
                                        f"locie na {srcs.get(k, '?')})").add_to(ft)
    if not input_used and srcs:
        fz = G("drop_targets", "Cele zrzutu")
        for r in mission["info"]["releases"]:
            if r.get("target_lat") is None:
                continue
            vis = "wizj" in r.get("source", "")
            folium.Marker([r["target_lat"], r["target_lon"]],
                          icon=folium.Icon(color=("red" if r["target"] == "mannequin" else "blue") if vis else "orange",
                                           icon="screenshot"),
                          tooltip=f"CEL ZRZUTU {CLASS_PL[r['target']]}: {r.get('source')} "
                                  f"({r['target_lat']:.7f}, {r['target_lon']:.7f})").add_to(fz)
    ff = G("fallback", "Punkty zapasowe")
    for k, p in world.inp["fallback_targets"].items():
        folium.CircleMarker(list(p), radius=6, color="orange", fill=False, tooltip=f"Punkt zapasowy ({CLASS_PL[k]})").add_to(ff)
    fp = G("plan", "Plan misji")
    nav = [it for it in mission["items"] if it["command"] in (16, 21) and it.get("n") is not None]
    folium.PolyLine([[it["lat"], it["lon"]] for it in nav], color="deepskyblue", weight=2, dash_array="6",
                    tooltip=f"Plan misji v{mission['version']}").add_to(fp)
    for it in nav:
        folium.CircleMarker([it["lat"], it["lon"]], radius=2, color="deepskyblue", fill=True,
                            tooltip=f"{it['phase']}: {it['role']} ({it['alt']:.1f} m wzgl.)").add_to(fp)
    if len(track):
        fk = G("track", "Ślad lotu")
        folium.PolyLine(track[["lat", "lon"]].values.tolist(), color="black", weight=6, opacity=0.5).add_to(fk)
        folium.PolyLine(track[["lat", "lon"]].values.tolist(), color="lime", weight=3,
                        tooltip="Rzeczywisty ślad lotu (SITL)").add_to(fk)
    fd = G("drops", "Punkty zwolnienia")
    fi = G("impacts", "Przewidywane uderzenia")
    for r in mission["info"]["releases"]:
        folium.Marker([r["lat"], r["lon"]], icon=folium.Icon(color="green", icon="download"),
                      tooltip=f"D{r['seq']} planowany ({CLASS_PL[r['target']]})").add_to(fd)
    for r in rels:
        folium.CircleMarker([r["lat"], r["lon"]], radius=6, color="black", fill=True, fill_color="lime",
                            tooltip=f"Zwolnienie {r['payload']} rzeczywiste: {r.get('along_err_m', 0):+.2f} m wzdłuż / "
                                    f"{r.get('cross_err_m', 0):+.2f} m w poprzek").add_to(fd)
        if "impact_lat" in r:
            folium.PolyLine([[r["lat"], r["lon"]], [r["impact_lat"], r["impact_lon"]]], color="magenta", weight=2).add_to(fi)
            folium.CircleMarker([r["impact_lat"], r["impact_lon"]], radius=5, color="magenta", fill=True,
                                tooltip=f"Przewidywane uderzenie {r['payload']}: {r['impact_miss_m']:.2f} m od celu").add_to(fi)
    if diag and diag.get("_outlines_latlon"):
        fh = G("holes", "Dziury w pokryciu")
        for poly in diag["_outlines_latlon"]:
            folium.Polygon(poly, color="red", weight=1, fill=True, fill_color="red", fill_opacity=0.55,
                           tooltip="Dziura w pokryciu (rzeczywisty ślad, kadry z |przechyleniem| ≤ progu)").add_to(fh)
    if landing.get("touchdown"):
        fl = G("landing", "Przyziemienie")
        td, s = landing["touchdown"], landing["stop"]
        folium.Marker([td["lat"], td["lon"]], icon=folium.Icon(color="purple", icon="plane"),
                      tooltip=f"Przyziemienie ({td['cross_m']:+.2f} m od osi)").add_to(fl)
        folium.Marker([s["lat"], s["lon"]], icon=folium.Icon(color="black", icon="stop"),
                      tooltip=f"Zatrzymanie: {s['to_runway_end_m']:.1f} m przed końcem pasa").add_to(fl)
    legend = [("runway", "pas startowy i lądowisko", "line", "white", "solid", 3),
              ("zone", "strefa przeszukiwania", "line", "yellow", "solid", 3),
              ("targets", "cele (mission_input.yaml)" if input_used else "cele z mission_input.yaml (dane wejściowe, "
               "nieużyte do zrzutu)", "dot", "crimson" if input_used else "gray", "", 0),
              ("fallback", "punkty zapasowe (failsafe)", "ring", "orange", "", 0),
              ("plan", "plan misji (punkty NAV)", "line", "deepskyblue", "dashed", 2),
              ("track", "rzeczywisty ślad lotu (SITL)", "line", "lime", "solid", 3),
              ("drops", "punkty zwolnienia: plan / rzeczywiste", "dot", "green", "", 0),
              ("impacts", "przewidywane uderzenia", "line", "magenta", "solid", 2),
              ("landing", "przyziemienie i zatrzymanie", "dot", "purple", "", 0)]
    if "drop_targets" in groups:
        legend.insert(3, ("drop_targets", "cele zrzutu: z wizji (czerwony/niebieski) / punkt zapasowy (pomarańczowy)",
                          "dot", "red", "", 0))
    if "holes" in groups:
        legend.insert(2, ("holes", f"dziury w pokryciu ({diag['holes_m2']:.0f} m², {100 - diag['coverage_pct']:.2f}% strefy)",
                          "dot", "red", "", 0))
    folium.LayerControl(collapsed=True).add_to(m)
    title = (f"Etap 3 - lot zintegrowany SITL {out.parent.name}" if (meta.get("result") or {}).get("vision")
             else f"Etap 2 - lot SITL {out.parent.name}")
    viz.add_toggle_legend(m, groups, legend, f"<b>{title}</b>")     # wspólna legenda z Etapu 1
    m.save(str(out))
    log.info(f"Mapa: {out}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Raport po locie SITL (Etap 2)")
    ap.add_argument("run_dir")
    a = ap.parse_args(argv)
    import logging
    logging.basicConfig(level=logging.INFO)
    p = make_report(a.run_dir)
    print(p.read_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
