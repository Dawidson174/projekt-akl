"""Pełny pipeline Etapu 1 dla jednego przelotu.

python -m src.run_pipeline --dataset ../zdjecia2 --config config.yaml [--reuse-detections] [--no-map-bg]

Kroki: telemetria + NMT -> filtr zdjęć -> detekcja -> geolokalizacja (+MC niepewność) ->
łączenie w cele (+failsafe) -> trasa przeszukiwania stałopłata (punkt końca) -> balistyka ->
przelot zrzutowy (oba zrzuty w jednej prostej) -> wyniki (JSON/CSV) + mapa (HTML/PNG).
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import ballistics, drop_planner, fuse, geo, search_planner, viz
from .logger import get_logger, run_dir, setup_logging

log = get_logger("pipeline")


def load_mount(cfg: dict, cfg_dir: Path) -> geo.Mount:
    mc = cfg["camera"]["mount"]
    if mc["variant"] != "auto":
        m = geo.Mount(mc["variant"], mc["roll_offset_deg"], mc["pitch_offset_deg"], mc["yaw_offset_deg"],
                      mc.get("latency_scale", 1.0))
        log.info(f"Montaż kamery z configu: {m}")
        return m
    p = cfg_dir / "data" / "mount_calibration.json"
    if p.exists():
        c = json.loads(p.read_text())
        m = geo.Mount(c["variant"], c["roll_offset_deg"], c["pitch_offset_deg"], c.get("yaw_offset_deg", 0.0),
                      c.get("latency_scale", 1.0))
        log.info(f"Montaż kamery z kalibracji {p}: {m}")
        return m
    log.warning("Brak pliku kalibracji montażu - uruchamiam kalibrację (python -m src.calibrate)")
    from .calibrate import run as calib_run
    return calib_run(cfg, cfg_dir)


def search_end_heading(tel: pd.DataFrame, cfg_ds: dict) -> float:
    h = cfg_ds.get("search_end_heading_deg", "auto")
    if h != "auto":
        return float(h)
    fast = tel[tel.groundspeed_ms > 5.0]
    r = fast.iloc[-1] if len(fast) else tel.iloc[-1]
    return float(math.degrees(math.atan2(r.ve_ms, r.vn_ms)) % 360)


def main() -> None:
    ap = argparse.ArgumentParser(description="Etap 1: detekcja -> cele -> punkty zrzutu")
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--reuse-detections", action="store_true",
                    help="użyj istniejącego results/<dataset>/detections.csv zamiast ponownej inferencji")
    ap.add_argument("--weights")
    ap.add_argument("--no-map-bg", action="store_true", help="PNG bez podkładu ortofoto (bez sieci)")
    ap.add_argument("--simulate-missing", choices=["mannequin", "tent", "both"],
                    help="test failsafe: usuń detekcje danej klasy (symulacja braku wykrycia)")
    ap.add_argument("--out", help="katalog wyników (domyślnie results/<przelot>)")
    a = ap.parse_args()

    t_start = time.perf_counter()
    cfg_path = Path(a.config).resolve()
    cfg_dir = cfg_path.parent
    cfg = yaml.safe_load(open(cfg_path))
    ds_path = Path(a.dataset).resolve()
    ds = ds_path.name
    setup_logging(cfg_dir / cfg["logging"]["dir"], run_name=ds)
    log.info(f"=== Etap 1, przelot {ds} ({ds_path}) ===")
    log.info(f"Konfiguracja: {json.dumps(cfg, ensure_ascii=False)}")
    if ds not in cfg["datasets"]:
        log.error(f"Przelot {ds} nie ma wpisu w config.datasets (punkt końca przeszukiwania)")
        raise SystemExit(2)
    cfg_ds = cfg["datasets"][ds]
    out = Path(a.out).resolve() if a.out else cfg_dir / cfg["paths"]["results"] / ds
    out.mkdir(parents=True, exist_ok=True)
    timings = {}

    # ---------------------------------------------------------------- kontekst geometryczny
    t0 = time.perf_counter()
    from .calibrate import context
    frame, terrain, cam = context(cfg, cfg_dir)
    log.info(f"Kamera: {cam}, f={cam.f_px:.1f} px, HFOV={2 * math.degrees(math.atan(cam.width / 2 / cam.f_px)):.1f} "
             f"deg, VFOV={2 * math.degrees(math.atan(cam.height / 2 / cam.f_px)):.1f} deg")
    mount = load_mount(cfg, cfg_dir)
    tel = geo.load_telemetry(ds_path, frame, terrain, latency_scale=mount.latency_scale)
    if cfg["altitude"]["source"] == "fixed":
        tel["agl_m"] = cfg["altitude"]["fixed_agl_m"]
        log.warning(f"AGL stałe z configu: {cfg['altitude']['fixed_agl_m']} m")
    tel = geo.filter_images(tel, cfg["image_filter"])
    log.info(f"Telemetria: {len(tel)} zdjęć, mediana AGL {tel.agl_m.median():.2f} m "
             f"(alt_msl med {tel.alt_msl_m.median():.2f}, teren med {tel.terrain_msl_m.median():.2f} m n.p.m.), "
             f"mediana opóźnienia zdjęcie-pozycja {tel.latency_s.median():.3f} s (korekta x{mount.latency_scale:.1f})")
    for _, r in tel.iterrows():
        log.debug(f"IMG {r.file} lat={r.lat:.7f} lon={r.lon:.7f} alt_msl={r.alt_msl_m:.2f} agl={r.agl_m:.2f} "
                  f"roll={r.roll_deg:.2f} pitch={r.pitch_deg:.2f} yaw={r.yaw_deg:.2f} gs={r.groundspeed_ms:.2f} "
                  f"h_acc={r.gps_h_acc_m:.2f} age={r.position_age:.3f} usable={r.usable}")
        if not r.usable:
            log.info(f"ODRZUCONE zdjęcie {r.file}: {r.reject_reason}")
    log.info(f"Zdjęcia użyteczne do geolokalizacji: {int(tel.usable.sum())}/{len(tel)}")
    tel.drop(columns=["ages"], errors="ignore").to_csv(out / "telemetry_used.csv", index=False)
    timings["telemetria+NMT"] = time.perf_counter() - t0

    # ---------------------------------------------------------------- detekcja
    t0 = time.perf_counter()
    csv = out / "detections.csv"
    if a.out and not csv.exists():
        csv = cfg_dir / cfg["paths"]["results"] / ds / "detections.csv"
    if a.reuse_detections and csv.exists():
        dets = pd.read_csv(csv)
        log.info(f"Wczytano {len(dets)} detekcji z {csv}")
    else:
        from .detect import Detector, run_on_dataset
        d = cfg["detector"]
        if d.get("backend", "ultralytics") == "onnxruntime":  # lekki detektor bez PyTorch (src/detect_ort.py)
            from .detect_ort import OrtDetector
            det = OrtDetector(a.weights or str(cfg_dir / d["onnx_weights"]), d["conf"], d["iou"],
                              d.get("threads", 0), d["clahe"])
        else:
            weights = a.weights or str(cfg_dir / cfg["paths"]["model"])
            try:
                det = Detector(weights, d["imgsz"], d["conf"], d["iou"], d["device"], d["clahe"], d.get("threads", 0))
            except Exception as e:  # np. MPS niedostępne
                log.error(f"Nie można uruchomić detektora na {d['device']}: {e} - próba na CPU")
                det = Detector(weights, d["imgsz"], d["conf"], d["iou"], "cpu", d["clahe"], d.get("threads", 0))
        only = set(tel.file[tel.usable]) if d.get("skip_unusable", False) else None
        dets = run_on_dataset(det, ds_path, out, only=only)
    if a.simulate_missing:
        drop = ["mannequin", "tent"] if a.simulate_missing == "both" else [a.simulate_missing]
        dets = dets[~dets.class_name.isin(drop)]
        log.warning(f"TEST FAILSAFE: usunięto detekcje klas {drop} (symulacja braku wykrycia)")
    timings["detekcja"] = time.perf_counter() - t0

    # ---------------------------------------------------------------- geolokalizacja
    t0 = time.perf_counter()
    g = geo.geolocate_detections(dets, tel, cam, mount, terrain)
    n_bad = int((~g.usable).sum())
    if n_bad:
        log.info(f"Pominięto {n_bad} detekcji ze zdjęć odrzuconych przez filtr")
    g = g[g.usable & g.ray_valid].copy()
    rng = np.random.default_rng(0)
    gc = cfg["geo"]
    sig = [geo.mc_uncertainty(cam, mount, r, terrain, gc["sigma_att_deg"], cfg["altitude"]["sigma_agl_m"],
                              gc["sigma_pixel_px"], gc["mc_samples"], rng)[:2] for r in g.itertuples()]
    g["sigma_n"] = [s[0] for s in sig]
    g["sigma_e"] = [s[1] for s in sig]
    g["sigma_m"] = np.sqrt((g.sigma_n ** 2 + g.sigma_e ** 2) / 2)
    g["lat"], g["lon"] = frame.to_latlon(g.tn.values, g.te.values)
    for r in g.itertuples():
        log.info(f"GEO {r.file} {r.class_name} conf={r.conf:.3f} px=({r.cx:.0f},{r.cy:.0f}) -> "
                 f"lat={r.lat:.7f} lon={r.lon:.7f} (N={r.tn:.2f} E={r.te:.2f} m) sigma={r.sigma_m:.2f} m "
                 f"AGL_cel={r.agl_target_m:.2f} m")
    timings["geolokalizacja+MC"] = time.perf_counter() - t0

    # ---------------------------------------------------------------- łączenie
    t0 = time.perf_counter()
    gps_sys = float(tel[tel.usable].gps_h_acc_m.median() / math.sqrt(2))
    targets, fused = fuse.fuse(g, frame, cfg["fuse"], gps_sys)
    detected = {t["class"]: (t["n"], t["e"]) for t in targets}
    fb_ne = {c: tuple(float(v) for v in frame.to_ne(*ll)) for c, ll in cfg["fallback_targets"].items()}
    plan_targets, used_fb = drop_planner.targets_with_fallback(detected, fb_ne)
    for cls, is_fb in used_fb.items():
        if is_fb:
            fb = cfg["fallback_targets"][cls]
            n, e = plan_targets[cls]
            targets.append({"class": cls, "lat": fb[0], "lon": fb[1], "n": n, "e": e,
                            "sigma_m": float("nan"), "cep50_m": float("nan"), "r95_m": 0.0, "n_obs": 0,
                            "n_images": 0, "conf_max": 0.0, "conf_mean": 0.0, "conf_agg": 0.0, "conf_sum": 0.0,
                            "std_obs_m": float("nan"), "reliable": False, "fallback": True, "files": []})
    n_fb = sum(used_fb.values())
    log.info("Przelot zrzutowy przez: " + {0: "dwa wykryte cele", 1: "wykryty cel i punkt zapasowy",
                                             2: "dwa punkty zapasowe"}[n_fb])
    timings["łączenie"] = time.perf_counter() - t0

    # ---------------------------------------------------------------- balistyka i zrzut
    t0 = time.perf_counter()
    p = ballistics.Payload.from_cfg(cfg["payload"])
    ballistics.log_params(p)
    H = cfg["drop"]["agl_m"]
    table = ballistics.range_table(p, cfg["drop"]["speeds_table_ms"], H)
    for r in table:
        log.info(f"Balistyka V={r['speed_ms']} m/s: t={r['t_fall_s']:.3f} s zasięg={r['range_m']:.2f} m "
                 f"(próżnia t={r['t_vac_s']:.3f} s, {r['range_vac_m']:.2f} m; z opóźnieniem {r['range_vac_delay_m']:.2f} m)")
    # punkt końca przeszukiwania: z trasy planera stałopłata albo z configu (wartość od prowadzącego)
    route = search_planner.plan_from_cfg(cfg, cfg_dir)
    se_source = cfg["drop"].get("search_end_source", "planner")
    if se_source == "planner":
        (ela,), (elo,) = route.latlon([route.end_pose()[0]], [route.end_pose()[1]])
        se = [float(ela), float(elo)]
        hdg0 = float(route.zone.heading_deg(route.end_pose()[2]))
        log.info(f"Koniec przeszukiwania z planera ({route.pattern}): {se[0]:.7f} {se[1]:.7f}, kurs {hdg0:.1f} deg")
    elif se_source == "config":
        se = cfg_ds["search_end"]
        hdg0 = search_end_heading(tel, cfg_ds)
        log.info(f"Koniec przeszukiwania z configu (od prowadzącego): {se}, kurs {hdg0:.1f} deg (z telemetrii)")
    else:
        raise SystemExit(f"drop.search_end_source: nieznana wartość {se_source!r} (planner | config)")
    sn, se_e = frame.to_ne(se[0], se[1])
    plan = drop_planner.plan(plan_targets, (float(sn), float(se_e)), hdg0, p, cfg["drop"], terrain.height)

    def ll(n, e):
        la, lo = frame.to_latlon(n, e)
        return float(la), float(lo)
    for k in ("entry", "exit"):
        plan[f"{k}_lat"], plan[f"{k}_lon"] = ll(plan[f"{k}_n"], plan[f"{k}_e"])
    for d in plan["drops"]:
        for k in ("release", "entry", "impact", "target"):
            pre = "" if k == "release" else f"{k}_"
            d[f"{pre}lat"], d[f"{pre}lon"] = ll(d[f"{k}_n"], d[f"{k}_e"])
        d["fallback_target"] = bool(used_fb.get(d["target"], False))
        log.info(f"PUNKT ZRZUTU D{d['seq']} {d['target']}: lat={d['lat']:.7f} lon={d['lon']:.7f} {d['alt_agl_m']:.1f} m AGL "
                 f"{d['alt_msl_m']:.1f} m MSL kurs={d['course_deg']:.1f} V={d['speed_ms']} m/s "
                 f"t_spadania={d['time_fall_s']:.2f} s zasięg={d['range_along_m']:.2f} m"
                 + (" [PUNKT ZAPASOWY]" if d["fallback_target"] else ""))
    for key in ("path", "approach", "pass"):
        k_la, k_lo = frame.to_latlon(np.array([q[0] for q in plan[f"{key}_ne"]]),
                                     np.array([q[1] for q in plan[f"{key}_ne"]]))
        plan[f"{key}_lat"], plan[f"{key}_lon"] = k_la.tolist(), k_lo.tolist()
    plan["start_heading_deg"] = hdg0
    smp = route.sample(2.0)
    rla, rlo = route.latlon(smp["x"], smp["y"])
    search_route = {"pattern": route.pattern, "lat": rla.tolist(), "lon": rlo.tolist(),
                    "leg": (smp["role"] == "leg").tolist(), "metrics": route.metrics}
    timings["balistyka+planowanie"] = time.perf_counter() - t0

    # ---------------------------------------------------------------- zapis wyników
    t0 = time.perf_counter()
    tcols = ["class", "lat", "lon", "sigma_m", "cep50_m", "r95_m", "conf_max", "conf_mean", "conf_agg",
             "n_obs", "n_images", "std_obs_m", "reliable"]
    tdf = pd.DataFrame(targets)
    tdf["fallback"] = tdf.get("fallback", False)
    tdf["fallback"] = tdf["fallback"].fillna(False)
    tdf[tcols + ["fallback"]].to_csv(out / "targets.csv", index=False, float_format="%.7f")
    (out / "targets.json").write_text(json.dumps(
        {"dataset": ds, "mount": vars(mount), "targets": targets}, indent=2, ensure_ascii=False, default=float))
    dcols = ["seq", "target", "lat", "lon", "alt_agl_m", "alt_msl_m", "course_deg", "aircraft_heading_deg",
             "speed_ms", "airspeed_ms", "time_fall_s", "time_total_s", "range_along_m", "range_cross_m",
             "time_from_entry_s", "impact_lat", "impact_lon", "target_lat", "target_lon", "impact_target_dist_m",
             "target_cross_track_m", "fallback_target"]
    pcols = ["course_deg", "aircraft_heading_deg", "speed_ms", "airspeed_ms", "alt_msl_m", "alt_agl_m",
             "entry_lat", "entry_lon", "exit_lat", "exit_lon", "straight_before_m", "straight_after_m",
             "release_interval_s", "release_interval_ok", "min_release_interval_s", "order_ok", "approach_len_m",
             "dubins_word", "maneuver", "length_m", "turn_radius_m", "crab_deg"]
    ddf = pd.DataFrame(plan["drops"])[dcols]
    for k in ("entry_lat", "entry_lon", "release_interval_s", "maneuver"):
        ddf[f"pass_{k}"] = plan[k]
    ddf.to_csv(out / "drop_points.csv", index=False, float_format="%.7f")
    (out / "drop_points.json").write_text(json.dumps(
        {"dataset": ds, "order": plan["order"], "route_length_m": plan["length_m"],
         "turn_radius_m": plan["turn_radius_m"], "search_end_source": se_source, "search_end": se,
         "search_end_heading_deg": hdg0, "search_pattern": route.pattern,
         "drop_pass": {k: plan[k] for k in pcols} | {"alternatives": plan["alternatives"]},
         "payload": vars(p), "range_table": table,
         "drops": [{k: d[k] for k in dcols} for d in plan["drops"]]},
        indent=2, ensure_ascii=False, default=float))
    fused.to_csv(out / "detections_geo.csv", index=False)
    timings["zapis"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    title = f"AKL Etap 1 - przelot {ds}"
    try:
        viz.folium_map(out / "map.html", cfg["search_zone"], tel, se, fused, [t for t in targets if not t.get("fallback")],
                       plan, frame, title, fallback=cfg["fallback_targets"], search_route=search_route)
        viz.static_png(out / "map.png", cfg["search_zone"], tel, se, fused,
                       [t for t in targets if not t.get("fallback")], plan, title,
                       cache_dir=None if a.no_map_bg else cfg_dir / "data" / "tiles", search_route=search_route)
    except Exception as e:
        log.error(f"Błąd wizualizacji (wyniki liczbowe zapisane): {e!r}")
    timings["mapa"] = time.perf_counter() - t0
    total = time.perf_counter() - t_start
    log.info("Czasy etapów [s]: " + ", ".join(f"{k}={v:.2f}" for k, v in timings.items()) + f", RAZEM={total:.2f}")
    (out / "run_info.json").write_text(json.dumps({"log_dir": str(run_dir()), "timings_s": timings,
                                                   "total_s": total}, indent=2, ensure_ascii=False))
    print(f"\nWyniki: {out}\nLog: {run_dir()}")
    for t in targets:
        print(f"  CEL {t['class']:<9s} {t['lat']:.7f} {t['lon']:.7f}  R95={t['r95_m']:.1f} m  "
              f"obs={t['n_obs']}  conf_max={t['conf_max']:.2f}{'  [ZAPASOWY]' if t.get('fallback') else ''}")
    print(f"  PRZELOT ZRZUTOWY kurs {plan['course_deg']:.1f}  V {plan['speed_ms']} m/s  wejście "
          f"{plan['entry_lat']:.7f} {plan['entry_lon']:.7f}  odstęp zwolnień {plan['release_interval_s']:.2f} s")
    for d in plan["drops"]:
        print(f"  D{d['seq']} {d['target']:<9s} {d['lat']:.7f} {d['lon']:.7f}  {d['alt_agl_m']:.1f} m AGL / "
              f"{d['alt_msl_m']:.1f} m MSL{'  [ZAPASOWY]' if d['fallback_target'] else ''}")


if __name__ == "__main__":
    main()
