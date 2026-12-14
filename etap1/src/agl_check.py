"""Niezależna weryfikacja wysokości AGL z rozmiaru obiektów w pikselach.

1) Rozmiar namiotu w px przy różnych wysokościach lotu (przelot zdjecia2 ma odcinek ~50 m i ~95 m AGL):
   s = K / (alt_msl - T)  =>  1/s = alt_msl/K - T/K   (regresja liniowa 1/s względem alt_msl)
   => wysokość terenu T = -b/a NIEZALEŻNIE od NMT (wymaga tylko alt_msl z GPS/baro i bbox).
2) Rozmiar fizyczny: L = s * AGL / f  (namiot ~2-3 m, manekin ~1.8 m - przekątna bbox leżącej postaci).
3) Porównanie AGL: NMT vs nominalne 50 m z karty projektu.

python -m src.agl_check --config config.yaml   -> results/agl_check.md
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .calibrate import context
from .geo import load_telemetry
from .logger import get_logger, setup_logging

log = get_logger("agl_check")


def _mount(cfg_dir: Path):
    import json
    from .geo import Mount
    c = json.loads((cfg_dir / "data" / "mount_calibration.json").read_text())
    return Mount(c["variant"], c["roll_offset_deg"], c["pitch_offset_deg"], latency_scale=c.get("latency_scale", 1.0))


def motion_agl(cfg, cfg_dir, frame, terrain, f) -> list[str]:
    """AGL z ruchu obiektu między kolejnymi zdjęciami (odstęp ~1 s).

    (a) wzór uproszczony: AGL = ds * f / dp (ds - przelot samolotu wg GPS, dp - przesunięcie w px) -
        zakłada kamerę dokładnie w nadirze; przy pochyleniu kamery (pitch ~ -12° po kalibracji) jest
        obciążony w górę, bo skala obrazu zmienia się w poprzek kadru (obiekt po stronie "tylnej" kadru
        przesuwa się wolniej).
    (b) pełny model: szukamy współczynnika s skalującego AGL z NMT, przy którym położenia tego samego
        obiektu wyznaczone z dwóch kolejnych zdjęć (pełna geometria, skalibrowany montaż) się pokrywają.
    """
    from .geo import apply_latency, project
    mount = _mount(cfg_dir)
    _, _, cam = context(cfg, cfg_dir)
    out = ["\n## AGL z przesunięcia obiektów między kolejnymi zdjęciami (niezależnie od NMT)\n"]
    rows = []
    for ds in cfg["datasets"]:
        csv = cfg_dir / cfg["paths"]["results"] / ds / "detections.csv"
        tel = load_telemetry((cfg_dir / ".." / ds).resolve(), frame, terrain, mount.latency_scale).set_index("file")
        d = pd.read_csv(csv)
        d = d[d.conf >= 0.4]
        files = list(tel.index)
        idx = {fn: i for i, fn in enumerate(files)}
        for c in (0, 1):
            byf = {fn: g for fn, g in d[d.cls == c].groupby("file")}
            for fn, g in byf.items():
                i = idx.get(fn)
                if i is None or i + 1 >= len(files) or files[i + 1] not in byf or len(g) != 1 \
                        or len(byf[files[i + 1]]) != 1:
                    continue
                a, b = tel.loc[fn], tel.loc[files[i + 1]]
                if min(a.groundspeed_ms, b.groundspeed_ms) < 8 or a.agl_m > 70:
                    continue
                g2 = byf[files[i + 1]]
                dp = float(np.hypot(g2.cx.iloc[0] - g.cx.iloc[0], g2.cy.iloc[0] - g.cy.iloc[0]))
                dsm = float(np.hypot(b.n - a.n, b.e - a.e))
                rows.append({"ds": ds, "cls": c, "file": fn, "agl_naive": dsm / dp * f, "agl_dem": a.agl_m,
                             "u": [g.cx.iloc[0], g2.cx.iloc[0]], "v": [g.cy.iloc[0], g2.cy.iloc[0]],
                             "tel": [a, b]})
    if not rows:
        return out + ["Brak par zdjęć spełniających warunki.\n"]
    r = pd.DataFrame(rows)
    scales = np.arange(0.80, 1.40, 0.005)
    cost = []
    for sc in scales:
        tot = 0.0
        for row in rows:
            pts = []
            for k in (0, 1):
                t = row["tel"][k]
                alt = t.terrain_msl_m + sc * t.agl_m
                n, e, _, _ = project(cam, mount, [row["u"][k]], [row["v"][k]], [t.roll_deg], [t.pitch_deg],
                                     [t.yaw_deg], [alt], [t.n], [t.e], terrain, n_iter=1)
                pts.append((n[0], e[0]))
            tot += (pts[0][0] - pts[1][0]) ** 2 + (pts[0][1] - pts[1][1]) ** 2
        cost.append(tot / len(rows))
    cost = np.array(cost)
    sbest = float(scales[int(np.argmin(cost))])
    # bootstrap po parach
    rng = np.random.default_rng(0)
    per = []
    for row in rows:
        c_row = []
        for sc in scales:
            pts = []
            for k in (0, 1):
                t = row["tel"][k]
                n, e, _, _ = project(cam, mount, [row["u"][k]], [row["v"][k]], [t.roll_deg], [t.pitch_deg],
                                     [t.yaw_deg], [t.terrain_msl_m + sc * t.agl_m], [t.n], [t.e], terrain, n_iter=1)
                pts.append((n[0], e[0]))
            c_row.append((pts[0][0] - pts[1][0]) ** 2 + (pts[0][1] - pts[1][1]) ** 2)
        per.append(c_row)
    per = np.array(per)
    bs = [scales[np.argmin(per[rng.integers(0, len(per), len(per))].mean(0))] for _ in range(500)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    agl_med = float(r.agl_dem.median())
    out.append(f"(a) wzór uproszczony AGL = Δs·f/Δp (kamera w nadirze): {len(r)} par, mediana "
               f"{r.agl_naive.median():.1f} m (IQR {r.agl_naive.quantile(.25):.1f}–{r.agl_naive.quantile(.75):.1f}) "
               f"vs NMT {agl_med:.1f} m. Obciążony w górę: przesunięcie w px maleje w poprzek kadru "
               f"(np. 632→559→471 px dla trzech kolejnych par), bo kamera jest pochylona.\n")
    out.append(f"(b) pełny model geometrii (skalibrowany montaż): skala AGL, przy której położenia obiektu z dwóch "
               f"kolejnych zdjęć się pokrywają: **s = {sbest:.3f}** (95% bootstrap {lo:.3f}–{hi:.3f}) → "
               f"AGL ≈ {sbest * agl_med:.1f} m vs NMT {agl_med:.1f} m.\n")
    log.info(f"AGL z ruchu: uproszczony {r.agl_naive.median():.1f} m, pełny model s={sbest:.3f} ({lo:.3f}-{hi:.3f})")
    return out


def analyse(cfg: dict, cfg_dir: Path) -> str:
    frame, terrain, cam = context(cfg, cfg_dir)
    f = cam.f_px
    lines = ["# Weryfikacja wysokości AGL\n",
             "Wysokość terenu z NMT GUGiK (siatka 25 m, interpolacja dwuliniowa) vs. niezależne oszacowania "
             "z rozmiaru obiektów w pikselach. Do analizy biorę tylko detekcje o conf >= 0.5, których ramka nie "
             "dotyka krawędzi kadru (pełny obiekt).\n"]
    allrows = []
    for ds in cfg["datasets"]:
        csv = cfg_dir / cfg["paths"]["results"] / ds / "detections.csv"
        if not csv.exists():
            continue
        tel = load_telemetry((cfg_dir / ".." / ds).resolve(), frame, terrain)
        d = pd.read_csv(csv).merge(tel[["file", "alt_msl_m", "agl_m", "terrain_msl_m", "roll_deg", "pitch_deg"]],
                                   on="file")
        m = 8
        d = d[(d.conf >= 0.5) & (d.x1 > m) & (d.y1 > m) & (d.x2 < cam.width - m) & (d.y2 < cam.height - m)].copy()
        d["dataset"] = ds
        allrows.append(d)
        lines.append(f"\n## {ds}\n")
        lines.append(f"- mediana alt_msl (wszystkie zdjęcia): {tel.alt_msl_m.median():.2f} m, teren NMT pod "
                     f"samolotem: {tel.terrain_msl_m.median():.2f} m, AGL (NMT) mediana {tel.agl_m.median():.2f} m "
                     f"(min {tel.agl_m.min():.1f}, max {tel.agl_m.max():.1f}); nominalnie 50 m.\n")
        lines.append(f"- `alt_rel_m` (względem home): mediana {tel.alt_rel_m.median():.2f} m - nie nadaje się "
                     f"jako AGL (home ustawiony w powietrzu).\n")
        lines.append(f"- `height_above_terrain_m` z autopilota: mediana {tel.height_above_terrain_m.median():.1f} m "
                     f"(= alt_msl, bo terrain_height_m=0 - brak danych terenu w autopilocie).\n")
        for c, name, ref in ((1, "namiot", "2-3 m"), (0, "manekin", "1.8 m")):
            g = d[d.cls == c]
            if len(g) == 0:
                lines.append(f"- {name}: brak pełnych detekcji o conf>=0.5\n")
                continue
            s = np.sqrt(g.w * g.h) if c == 1 else np.hypot(g.w, g.h)
            L = s * g.agl_m / f
            lines.append(f"- {name}: {len(g)} detekcji, rozmiar w px (mediana) {np.median(s):.1f}, "
                         f"rozmiar fizyczny przy AGL z NMT: mediana {np.median(L):.2f} m "
                         f"(IQR {np.percentile(L, 25):.2f}-{np.percentile(L, 75):.2f}); oczekiwane {ref}.\n")
    if not allrows:
        return "\n".join(lines)
    lines += motion_agl(cfg, cfg_dir, frame, terrain, f)
    d = pd.concat(allrows)
    t = d[d.cls == 1].copy()
    t["s"] = np.sqrt(t.w * t.h)
    if t.alt_msl_m.max() - t.alt_msl_m.min() > 20 and len(t) >= 6:
        a, b = np.polyfit(t.alt_msl_m, 1 / t.s, 1)
        T = -b / a
        K = 1 / a
        # bootstrap niepewności
        rng = np.random.default_rng(0)
        Ts = []
        for _ in range(500):
            i = rng.integers(0, len(t), len(t))
            aa, bb = np.polyfit(t.alt_msl_m.values[i], 1 / t.s.values[i], 1)
            Ts.append(-bb / aa)
        lo, hi = np.percentile(Ts, [2.5, 97.5])
        lines.append("\n## Wysokość terenu z rozmiaru namiotu (niezależnie od NMT)\n")
        lines.append(f"Regresja 1/s = alt_msl/K - T/K na {len(t)} detekcjach namiotu (alt_msl "
                     f"{t.alt_msl_m.min():.1f}-{t.alt_msl_m.max():.1f} m): **T = {T:.1f} m n.p.m.** "
                     f"(95% bootstrap {lo:.1f}-{hi:.1f} m), rozmiar namiotu K/f = {K / f:.2f} m. "
                     f"NMT pod namiotem: {np.median(t.terrain_msl_m):.1f} m n.p.m.\n")
        lines.append(f"Różnica NMT - oszacowanie z obrazu: {np.median(t.terrain_msl_m) - T:+.1f} m. "
                     f"Na wysokości przelotu (~{np.median(t.alt_msl_m[t.alt_msl_m < 150]):.1f} m n.p.m.) daje to "
                     f"AGL {np.median(t.alt_msl_m[t.alt_msl_m < 150]) - T:.1f} m (obraz) vs "
                     f"{np.median(t.agl_m[t.alt_msl_m < 150]):.1f} m (NMT).\n")
        log.info(f"Teren z rozmiaru namiotu: T={T:.1f} m (95% {lo:.1f}-{hi:.1f}), NMT {np.median(t.terrain_msl_m):.1f} m")
        lines.append("\nUwaga: rozmiar w px zależy też od pochylenia kamery (odległość skośna rośnie o 1/cos(kąta) - "
                     "przy 15-20° to 3-6%) i od orientacji namiotu względem kadru - dlatego to weryfikacja, "
                     "a nie źródło wysokości.\n")
    else:
        lines.append("\nZa mały rozrzut wysokości lotu, by wyznaczyć teren z rozmiaru namiotu.\n")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = yaml.safe_load(open(cfg_path))
    setup_logging(cfg_path.parent / cfg["logging"]["dir"], run_name="agl_check")
    txt = analyse(cfg, cfg_path.parent)
    out = cfg_path.parent / cfg["paths"]["results"] / "agl_check.md"
    out.write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
