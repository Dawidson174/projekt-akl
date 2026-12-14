"""Kompletność detekcji na nieoznakowanych zdjęciach testowych (recall "z geometrii").

Każdy wyznaczony cel jest rzutowany wstecz (teren -> kamera) na wszystkie zaakceptowane zdjęcia przelotu;
jeśli wpada w kadr (z marginesem `margin` px - pojedyncze obserwacje mają rozrzut ~±2 m ≈ ±100 px),
sprawdzamy, czy detektor coś tam znalazł. Wynik -> results/recall_check.md

python -m src.recall_check --config config.yaml
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import geo
from .calibrate import context
from .logger import get_logger, setup_logging
from .run_pipeline import load_mount

log = get_logger("recall_check")


def backproject(cam, mount, t_n, t_e, t_h, r):
    P = np.array([t_n - r.n, t_e - r.e, r.alt_msl_m - t_h])
    R = geo.R_ned_body([r.roll_deg - mount.roll_off], [r.pitch_deg - mount.pitch_off], [r.yaw_deg + mount.yaw_off])[0]
    c = mount.R.T @ (R.T @ P)
    if c[2] <= 0:
        return None
    return cam.f_px * c[0] / c[2] + cam.cx, cam.f_px * c[1] / c[2] + cam.cy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--margin", type=float, default=0.0,
                    help="ujemny = cel musi być co najmniej tyle px wewnątrz kadru")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    root = cfg_path.parent
    cfg = yaml.safe_load(open(cfg_path))
    setup_logging(root / cfg["logging"]["dir"], run_name="recall_check")
    frame, terrain, cam = context(cfg, root)
    mount = load_mount(cfg, root)
    md = ["# Kompletność detekcji na zdjęciach testowych\n",
          f"Cel rzutowany wstecz na każde zaakceptowane zdjęcie; liczone zdjęcia, na których cel leży co najmniej "
          f"{-a.margin:.0f} px wewnątrz kadru. Detekcja = jakakolwiek ramka tej klasy na zdjęciu (conf >= "
          f"{cfg['detector']['conf']}).\n",
          "| przelot | cel | zdjęć z celem w kadrze | wykryty | pominięty na (zdjęcie: u, v) |", "|---|---|---|---|---|"]
    for ds in cfg["datasets"]:
        res = root / cfg["paths"]["results"] / ds
        tel = pd.read_csv(res / "telemetry_used.csv")
        tel = tel[tel.usable]
        det = pd.read_csv(res / "detections.csv")
        for t in json.loads((res / "targets.json").read_text())["targets"]:
            if t.get("fallback"):
                continue
            h = float(terrain.height(np.array([t["n"]]), np.array([t["e"]]))[0])
            vis, hit, miss = 0, 0, []
            for r in tel.itertuples():
                p = backproject(cam, mount, t["n"], t["e"], h, r)
                if p is None:
                    continue
                u, v = p
                m = -a.margin
                if m <= u <= cam.width - m and m <= v <= cam.height - m:
                    vis += 1
                    if ((det.file == r.file) & (det.class_name == t["class"])).any():
                        hit += 1
                    else:
                        miss.append(f"{r.file[-9:-4]}: {u:.0f}, {v:.0f}")
            md.append(f"| {ds} | {t['class']} | {vis} | {hit} | {'; '.join(miss) or '-'} |")
            log.info(f"{ds} {t['class']}: w kadrze {vis}, wykryty {hit}, pominięty {miss}")
    md.append("\nCele są widoczne tylko na kilku zdjęciach, bo przy 12 m/s i zdjęciu co 1 s punkt terenu jest w kadrze "
              "przez ~3 s (36 m wzdłuż toru), a sąsiednie przejścia (co ~20-25 m) obejmują go 1-2 razy.\n")
    (root / cfg["paths"]["results"] / "recall_check.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
