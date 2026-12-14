"""Bezwzględna weryfikacja geolokalizacji: mozaika zdjęć rzutowanych na ortofoto.

Każde zaakceptowane zdjęcie jest rzutowane modelem geolokalizacji (te same funkcje co dla detekcji)
na płaszczyznę terenu: 4 narożniki kadru -> lat/lon -> piksele podkładu (kafle Esri World Imagery,
zoom 19) -> homografia -> cv2.warpPerspective. Jeśli model (montaż, offsety, AGL, czas) jest poprawny,
krawędzie dróg/pasa startowego/miedz na zdjęciach pokrywają się z ortofoto. Porównanie kilku wariantów
montażu pokazuje, który jest fizycznie poprawny - niezależnie od detekcji.

python -m src.ortho_check --dataset ../zdjecia2 --config config.yaml [--variant rot270 --roll 12 --pitch 2]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import yaml

from . import geo
from .calibrate import context
from .logger import get_logger, setup_logging
from .viz import _fetch_background, _tile_xy

log = get_logger("ortho_check")
Z = 19


def mosaic(ds_path: Path, cfg: dict, cfg_dir: Path, mount: geo.Mount, step: int = 1, max_frames: int | None = None,
           alpha: float = 0.6):
    frame, terrain, cam = context(cfg, cfg_dir)
    tel = geo.filter_images(geo.load_telemetry(ds_path, frame, terrain, mount.latency_scale), cfg["image_filter"])
    tel = tel[tel.usable].iloc[::step]
    if max_frames:
        tel = tel.iloc[:max_frames]
    corners = np.array([[0, 0], [cam.width, 0], [cam.width, cam.height], [0, cam.height]], float)
    polys = []
    for r in tel.itertuples():
        n, e, _, ok = geo.project(cam, mount, corners[:, 0], corners[:, 1], [r.roll_deg] * 4, [r.pitch_deg] * 4,
                                  [r.yaw_deg] * 4, [r.alt_msl_m] * 4, [r.n] * 4, [r.e] * 4, terrain)
        if not ok.all():
            continue
        lat, lon = frame.to_latlon(n, e)
        polys.append((r.file, lat, lon))
    alll = np.concatenate([p[1] for p in polys])
    allo = np.concatenate([p[2] for p in polys])
    la0, la1, lo0, lo1 = alll.min() - 1e-4, alll.max() + 1e-4, allo.min() - 1.5e-4, allo.max() + 1.5e-4
    bg, ext = _fetch_background(la0, la1, lo0, lo1, z=Z, cache_dir=cfg_dir / "data" / "tiles")
    x0, y0 = _tile_xy(ext[3], ext[0], Z)  # lewy górny róg podkładu (lat_top, lon_left)
    H_bg, W_bg = bg.shape[:2]
    canvas = np.zeros((H_bg, W_bg, 3), np.uint8)
    mask = np.zeros((H_bg, W_bg), np.uint8)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    for fn, lat, lon in polys:
        img = cv2.imread(str(ds_path / fn))
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        img = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        dst = []
        for la, lo in zip(lat, lon):
            tx, ty = _tile_xy(la, lo, Z)
            dst.append(((tx - x0) * 256, (ty - y0) * 256))
        Hm = cv2.getPerspectiveTransform(corners.astype(np.float32), np.array(dst, np.float32))
        w = cv2.warpPerspective(img, Hm, (W_bg, H_bg), flags=cv2.INTER_LINEAR)
        m = cv2.warpPerspective(np.full(img.shape[:2], 255, np.uint8), Hm, (W_bg, H_bg), flags=cv2.INTER_NEAREST)
        canvas[m > 0] = w[m > 0]
        mask |= m
    bgr = cv2.cvtColor(bg, cv2.COLOR_RGB2BGR)
    blend = bgr.copy()
    sel = mask > 0
    blend[sel] = (alpha * canvas[sel] + (1 - alpha) * bgr[sel]).astype(np.uint8)
    # kontury kadrów dla czytelności
    return bgr, canvas, blend, mask, len(polys)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--variant")
    ap.add_argument("--roll", type=float, default=0.0)
    ap.add_argument("--pitch", type=float, default=0.0)
    ap.add_argument("--latency", type=float, default=1.0)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = yaml.safe_load(open(cfg_path))
    root = cfg_path.parent
    setup_logging(root / cfg["logging"]["dir"], run_name="ortho_check")
    ds = Path(a.dataset).resolve()
    if a.variant:
        mount = geo.Mount(a.variant, a.roll, a.pitch, latency_scale=a.latency)
    else:
        c = json.loads((root / "data" / "mount_calibration.json").read_text())
        mount = geo.Mount(c["variant"], c["roll_offset_deg"], c["pitch_offset_deg"],
                          latency_scale=c.get("latency_scale", 1.0))
    bg, canvas, blend, mask, n = mosaic(ds, cfg, root, mount, step=a.step)
    out = root / cfg["paths"]["results"] / ds.name
    out.mkdir(parents=True, exist_ok=True)
    tag = a.tag or f"{mount.variant}_r{mount.roll_off:+.1f}_p{mount.pitch_off:+.1f}"
    side = np.hstack([bg, canvas])
    cv2.putText(side, f"ortofoto Esri | mozaika {n} zdjec {ds.name}, montaz {tag}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3)
    cv2.imwrite(str(out / f"ortho_{tag}_side.jpg"), side, [cv2.IMWRITE_JPEG_QUALITY, 85])
    cv2.imwrite(str(out / f"ortho_{tag}_blend.jpg"), blend, [cv2.IMWRITE_JPEG_QUALITY, 85])
    log.info(f"Mozaika {n} zdjęć, montaż {mount} -> {out}/ortho_{tag}_*.jpg")
    print(out / f"ortho_{tag}_side.jpg")


if __name__ == "__main__":
    main()
