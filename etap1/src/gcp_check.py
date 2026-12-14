"""Punkt kontrolny (GCP): namalowany krzyż na drodze kołowania - bezwzględny błąd geolokalizacji.

Krzyż jest widoczny na zdjęciach z obu przelotów (początek lotu: zawis i pierwszy odcinek) oraz na
ortofoto (Esri World Imagery). Środek krzyża = maksimum transformaty odległości maski farby
(skrzyżowanie ramion jest "najgrubszym" miejscem), więc działa także dla częściowo uciętych ramion.

Dla każdego zdjęcia z krzyżem: piksel środka -> geolokalizacja (ten sam kod co dla detekcji) ->
błąd względem położenia z ortofoto. Wynik dla kilku hipotez montażu -> results/gcp_check.md.

python -m src.gcp_check --config config.yaml
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import yaml

from . import geo
from .calibrate import context
from .logger import get_logger, setup_logging
from .viz import _fetch_background, _tile_xy

log = get_logger("gcp_check")


def cross_center_photo(img: np.ndarray, min_area: int = 8000):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[:, :, 0] >= 5) & (hsv[:, :, 0] <= 45) & (hsv[:, :, 2] >= 105)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return None
    i = int(np.argmax(st[1:, 4])) + 1
    if st[i, 4] < min_area:
        return None
    blob = (lab == i).astype(np.uint8)
    dt = cv2.distanceTransform(blob, cv2.DIST_L2, 5)
    y, x = np.unravel_index(np.argmax(dt), dt.shape)
    x0, y0, w, h, _ = st[i]
    # środek nie może leżeć przy krawędzi kadru (wtedy maksimum DT jest niewiarygodne)
    if x < 40 or y < 40 or x > img.shape[1] - 40 or y > img.shape[0] - 40:
        return None
    return float(x), float(y), int(st[i, 4])


def cross_center_ortho(bg: np.ndarray, ext, guess_latlon, z: int = 19, win_m: float = 25.0):
    """Środek krzyża na ortofoto: jasna, mało nasycona farba w oknie wokół przybliżenia."""
    x0, y0 = _tile_xy(ext[3], ext[0], z)
    gx, gy = _tile_xy(guess_latlon[0], guess_latlon[1], z)
    px, py = (gx - x0) * 256, (gy - y0) * 256
    mpp = 156543.03 * np.cos(np.radians(guess_latlon[0])) / 2 ** z
    r = int(win_m / mpp)
    x1, y1 = int(max(0, px - r)), int(max(0, py - r))
    crop = cv2.cvtColor(bg[y1:int(py + r), x1:int(px + r)], cv2.COLOR_RGB2HSV)
    m = ((crop[:, :, 2] >= 170) & (crop[:, :, 1] <= 90)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = int(np.argmax(st[1:, 4])) + 1
    blob = (lab == i).astype(np.uint8)
    dt = cv2.distanceTransform(blob, cv2.DIST_L2, 3)
    yy, xx = np.unravel_index(np.argmax(dt), dt.shape)
    X, Y = x0 + (x1 + xx + 0.5) / 256, y0 + (y1 + yy + 0.5) / 256
    nn = 2 ** z
    lon = X / nn * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * Y / nn))))
    return float(lat), float(lon), int(st[i, 4]), mpp


def extract(cfg: dict, root: Path) -> dict:
    """Obserwacje krzyża na zdjęciach + jego położenie na ortofoto -> data/gcp.json."""
    frame, terrain, cam = context(cfg, root)
    obs = []
    for ds in cfg["datasets"]:
        dpath = (root / ".." / ds).resolve()
        for f in sorted(dpath.glob("*.jpg")):
            c = cross_center_photo(cv2.imread(str(f)))
            if c is not None:
                obs.append({"dataset": ds, "file": f.name, "u": c[0], "v": c[1], "area": c[2]})
    guess = cfg["calibration"]["gcp_guess_latlon"]
    bg, ext = _fetch_background(guess[0] - 3e-4, guess[0] + 3e-4, guess[1] - 5e-4, guess[1] + 5e-4, z=19,
                                cache_dir=root / "data" / "tiles")
    olat, olon, oarea, mpp = cross_center_ortho(bg, ext, guess)
    rec = {"name": "krzyż na drodze kołowania", "lat": olat, "lon": olon, "ortho_m_per_px": mpp,
           "source": "Esri World Imagery z19, środek = max transformaty odległości maski farby",
           "observations": obs}
    (root / "data" / "gcp.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False))
    log.info(f"GCP: ortofoto {olat:.7f}, {olon:.7f}; obserwacje na {len(obs)} zdjęciach -> data/gcp.json")
    return rec


def gcp_frame(rec: dict, cfg: dict, root: Path, frame, terrain) -> pd.DataFrame:
    """Obserwacje GCP połączone z telemetrią (kolumny surowe - latency stosuje kalibracja/raport)."""
    O = pd.DataFrame(rec["observations"])
    parts = []
    for ds, g in O.groupby("dataset"):
        tel = geo.filter_images(geo.load_telemetry((root / ".." / ds).resolve(), frame, terrain),
                                cfg["image_filter"])
        parts.append(g.merge(tel, on="file"))
    return pd.concat(parts, ignore_index=True)


def run(cfg: dict, root: Path, mounts: dict[str, geo.Mount], rec: dict) -> str:
    frame, terrain, cam = context(cfg, root)
    P = gcp_frame(rec, cfg, root, frame, terrain)
    on, oe = frame.to_ne(rec["lat"], rec["lon"])
    md = ["# Punkt kontrolny: krzyż na drodze kołowania\n",
          f"Środek krzyża na ortofoto Esri (zoom 19, {rec['ortho_m_per_px']:.2f} m/px): "
          f"**{rec['lat']:.7f}, {rec['lon']:.7f}**. Krzyż wykryty automatycznie (kolor farby + transformata "
          f"odległości) na {len(P)} zdjęciach ({int(P.usable.sum())} zaakceptowanych przez filtr): "
          f"zawis na początku obu przelotów i pierwszy odcinek lotu (kurs ~100-115°). Błąd = położenie z "
          "geolokalizacji środka krzyża na zdjęciu − położenie z ortofoto. Samo ortofoto ma błąd bezwzględny "
          "rzędu 1–2 m, GPS (EKF) ~2,5 m (h_acc).\n",
          "| montaż | zdjęć | błąd średni N [m] | błąd średni E [m] | |średni wektor| [m] | mediana odległości [m] | "
          "RMS [m] | max [m] |", "|---|---|---|---|---|---|---|---|"]
    per = {}
    for label, m in mounts.items():
        Q = geo.apply_latency(P.copy(), m.latency_scale)
        n, e, _, ok = geo.project(cam, m, Q.u, Q.v, Q.roll_deg, Q.pitch_deg, Q.yaw_deg, Q.alt_msl_m, Q.n, Q.e,
                                  terrain)
        dn, de = n - on, e - oe
        d = np.hypot(dn, de)
        sel = P.usable.values & ok
        per[label] = (dn, de, d)
        md.append(f"| {label} | {int(sel.sum())} | {dn[sel].mean():+.2f} | {de[sel].mean():+.2f} | "
                  f"{np.hypot(dn[sel].mean(), de[sel].mean()):.2f} | {np.median(d[sel]):.2f} | "
                  f"{np.sqrt((d[sel] ** 2).mean()):.2f} | {d[sel].max():.2f} |")
        log.info(f"GCP [{label}]: mediana {np.median(d[sel]):.2f} m, RMS {np.sqrt((d[sel] ** 2).mean()):.2f} m")
    best = list(mounts)[0]
    dn, de, d = per[best]
    md += [f"\n## Szczegóły dla montażu: {best}\n",
           "| przelot | zdjęcie | użyte | u, v [px] | AGL [m] | roll | pitch | yaw | V [m/s] | błąd N | błąd E | odl. [m] |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(P.itertuples()):
        md.append(f"| {r.dataset} | {r.file[-9:-4]} | {'tak' if r.usable else 'nie'} | {r.u:.0f}, {r.v:.0f} | "
                  f"{r.agl_m:.1f} | {r.roll_deg:+.1f} | {r.pitch_deg:+.1f} | {r.yaw_deg:.0f} | {r.groundspeed_ms:.1f} | "
                  f"{dn[i]:+.2f} | {de[i]:+.2f} | {d[i]:.2f} |")
    txt = "\n".join(md) + "\n"
    (root / cfg["paths"]["results"] / "gcp_check.md").write_text(txt)
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    root = cfg_path.parent
    cfg = yaml.safe_load(open(cfg_path))
    setup_logging(root / cfg["logging"]["dir"], run_name="gcp_check")
    rec = extract(cfg, root)
    mounts = {}
    cp = root / "data" / "mount_calibration.json"
    if cp.exists():
        c = json.loads(cp.read_text())
        cal = geo.Mount(c["variant"], c["roll_offset_deg"], c["pitch_offset_deg"],
                        latency_scale=c.get("latency_scale", 1.0))
        mounts[f"SKALIBROWANY {cal.variant} roll {cal.roll_off:+.1f} pitch {cal.pitch_off:+.1f} "
               f"latency x{cal.latency_scale:.1f}"] = cal
        mounts[f"{cal.variant} bez offsetów, latency x1"] = geo.Mount(cal.variant)
    mounts["naiwny rot0 bez offsetów"] = geo.Mount("rot0")
    mounts["gimbal_rot270 (bez roll/pitch)"] = geo.Mount("gimbal_rot270")
    mounts["rot90_mirror roll +14 pitch +8"] = geo.Mount("rot90_mirror", 14, 8)
    print(run(cfg, root, mounts, rec))


if __name__ == "__main__":
    main()
