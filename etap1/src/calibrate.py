"""Kalibracja montażu kamery na podstawie detekcji z obu przelotów (ten sam zestaw kamera+autopilot).

python -m src.calibrate --config config.yaml
Wymaga results/<dataset>/detections.csv (python -m src.detect predict ...).
Zapisuje data/mount_calibration.json oraz results/calibration.csv / calibration.md (rozrzut przed/po).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import yaml

import numpy as np

from .geo import (Camera, LocalFrame, Mount, Terrain, apply_latency, calibrate, evaluate_mount, filter_images,
                  load_telemetry, project)
from .logger import get_logger, setup_logging

log = get_logger("calibrate")


def context(cfg: dict, cfg_dir: Path):
    zone = cfg["search_zone"]
    lat0 = sum(p[0] for p in zone) / len(zone)
    lon0 = sum(p[1] for p in zone) / len(zone)
    frame = LocalFrame(lat0, lon0)
    alt = cfg["altitude"]
    fixed = None
    if alt["source"] == "fixed":
        fixed = None  # obsługiwane w load_telemetry przez stałe AGL - patrz run_pipeline
    elif alt.get("terrain_msl_m") is not None:
        fixed = float(alt["terrain_msl_m"])
    terrain = Terrain(frame, cfg_dir / alt["dem_cache"], fixed_msl=fixed)
    return frame, terrain, Camera.from_cfg(cfg["camera"])


def run(cfg: dict, cfg_dir: Path) -> Mount:
    frame, terrain, cam = context(cfg, cfg_dir)
    sets, names = [], []
    for ds in cfg["datasets"]:
        dpath = (cfg_dir / ".." / ds).resolve()
        csv = cfg_dir / cfg["paths"]["results"] / ds / "detections.csv"
        if not csv.exists():
            log.warning(f"Brak {csv} - przelot {ds} pominięty w kalibracji")
            continue
        tel = filter_images(load_telemetry(dpath, frame, terrain), cfg["image_filter"])
        sets.append((pd.read_csv(csv), tel))
        names.append(ds)
    if not sets:
        log.error("Brak detekcji do kalibracji - używam montażu rot0 bez offsetów")
        return Mount()
    mc = cfg["calibration"]["min_conf"]
    gcp = []
    gp = cfg_dir / "data" / "gcp.json"
    if cfg["calibration"].get("use_gcp", True) and gp.exists():
        from .gcp_check import gcp_frame
        rec = json.loads(gp.read_text())
        G = gcp_frame(rec, cfg, cfg_dir, frame, terrain)
        G = G[G.usable].reset_index(drop=True)
        gn, ge = frame.to_ne(rec["lat"], rec["lon"])
        gcp = [(G, (float(gn), float(ge)))]
        log.info(f"Kalibracja z punktem kontrolnym (GCP) z {gp}: {len(G)} obserwacji")
    else:
        log.info("Kalibracja bez punktu kontrolnego (tylko skupienie detekcji)")
    mount, table = calibrate(sets, cam, terrain, min_conf=mc, gcp=gcp)
    out = cfg_dir / cfg["paths"]["results"]
    table.drop(columns=["detail"]).to_csv(out / "calibration_grid.csv", index=False)

    # --- raport przed/po
    mount_det, _ = calibrate(sets, cam, terrain, min_conf=mc) if gcp else (mount, None)

    def lbl(m):
        return (f"{m.variant}, roll_off={m.roll_off:+.1f}°, pitch_off={m.pitch_off:+.1f}°, "
                f"latency x{m.latency_scale:.1f}")

    def gcp_err(m):
        if not gcp:
            return "-"
        G, (gn, ge) = gcp[0]
        Q = apply_latency(G.copy(), m.latency_scale)
        n, e, _, ok = project(cam, m, Q.u, Q.v, Q.roll_deg, Q.pitch_deg, Q.yaw_deg, Q.alt_msl_m, Q.n, Q.e, terrain)
        d = np.hypot(n[ok] - gn, e[ok] - ge)
        return f"{np.sqrt((d ** 2).mean()):.2f} (śr. {np.hypot((n[ok] - gn).mean(), (e[ok] - ge).mean()):.2f})"

    cases = [("naiwny: rot0, bez offsetów", Mount("rot0")),
             ("nadir bez orientacji (gimbal_rot270, tylko yaw)", Mount("gimbal_rot270")),
             (f"{mount.variant} bez offsetów, latency x1", Mount(mount.variant)),
             (f"kalibracja tylko z detekcji: {lbl(mount_det)}", mount_det),
             (f"**SKALIBROWANY** (detekcje{' + GCP' if gcp else ''}): {lbl(mount)}", mount)]
    cls = {0: "manekin", 1: "namiot"}
    md = ["# Kalibracja montażu kamery\n",
          f"Detekcje o conf >= {mc} ze zdjęć zaakceptowanych przez filtr. Rozrzut = położenia detekcji jednej klasy "
          "wokół najgęstszego punktu (promień 15 m); `inl/all` - ile detekcji mieści się w 15 m; RMS - średni "
          "kwadratowy promień wokół średniej. GCP = punkt kontrolny (krzyż na drodze kołowania, `results/gcp_check.md`):"
          " RMS błędu bezwzględnego i długość średniego wektora błędu [m].\n",
          "| Montaż | " + " | ".join(f"{n} {cls[c]}" for n in names for c in (0, 1)) + " | GCP RMS (bias) [m] |",
          "|---|" + "---|" * (2 * len(names) + 1)]
    for label, m in cases:
        ev = evaluate_mount(sets, cam, terrain, m, mc)
        cells = []
        for k in range(len(names)):
            for c in (0, 1):
                e = ev[f"{k}_{c}"]
                cells.append(f"{e['inliers']}/{e['total']}, {e['rms_m']:.2f}" if e.get("inliers") else "-")
        md.append(f"| {label} | " + " | ".join(cells) + f" | {gcp_err(m)} |")
        log.info(f"Rozrzut [{label}]: {ev}; GCP {gcp_err(m)}")
    md.append("\n## Najlepszy wynik dla każdego wariantu montażu\n")
    md.append("| wariant | score | roll_off | pitch_off | latency_scale |\n|---|---|---|---|---|")
    for v in table.variant.unique():
        r = table[table.variant == v].iloc[0]
        md.append(f"| {v} | {r.score:.2f} | {r.roll_off:+.1f} | {r.pitch_off:+.1f} | {r.latency_scale:.1f} |")

    # --- walidacja krzyżowa: kalibracja na jednym przelocie (jego detekcje i jego zdjęcia GCP), ocena na drugim
    if len(sets) == 2:
        md.append("\n## Walidacja krzyżowa (kalibracja na jednym przelocie, ocena na drugim)\n")
        md.append("| kalibracja na | wynik | rozrzut detekcji na drugim przelocie (manekin / namiot) | GCP drugiego "
                  "przelotu RMS [m] |\n|---|---|---|---|")
        for k in (0, 1):
            g_in = g_out = []
            if gcp:
                G, gne = gcp[0]
                g_in = [(G[G.dataset == names[k]].reset_index(drop=True), gne)]
                g_out = [(G[G.dataset == names[1 - k]].reset_index(drop=True), gne)]
            mk, _ = calibrate([sets[k]], cam, terrain, min_conf=mc, gcp=g_in)
            ev = evaluate_mount([sets[1 - k]], cam, terrain, mk, mc)
            c = [f"{ev[f'0_{j}']['inliers']}/{ev[f'0_{j}']['total']}, {ev[f'0_{j}']['rms_m']:.2f} m"
                 if ev[f'0_{j}'].get("inliers") else "-" for j in (0, 1)]
            ge = "-"
            if g_out and len(g_out[0][0]):
                Gq, (gn, gee) = g_out[0]
                Q = apply_latency(Gq.copy(), mk.latency_scale)
                n, e, _, ok = project(cam, mk, Q.u, Q.v, Q.roll_deg, Q.pitch_deg, Q.yaw_deg, Q.alt_msl_m, Q.n, Q.e,
                                      terrain)
                ge = f"{np.sqrt(((n[ok] - gn) ** 2 + (e[ok] - gee) ** 2).mean()):.2f}"
            md.append(f"| {names[k]} | {lbl(mk)} | {names[1 - k]}: {c[0]} / {c[1]} | {ge} |")
    (out / "calibration.md").write_text("\n".join(md) + "\n")
    rec = {"variant": mount.variant, "roll_offset_deg": mount.roll_off, "pitch_offset_deg": mount.pitch_off,
           "yaw_offset_deg": mount.yaw_off, "latency_scale": mount.latency_scale, "datasets": names,
           "used_gcp": bool(gcp)}
    p = cfg_dir / "data" / "mount_calibration.json"
    p.write_text(json.dumps(rec, indent=2))
    log.info(f"Zapisano kalibrację {p}: {rec}")
    return mount


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = yaml.safe_load(open(cfg_path))
    setup_logging(cfg_path.parent / cfg["logging"]["dir"], run_name="calibrate")
    run(cfg, cfg_path.parent)


if __name__ == "__main__":
    main()
