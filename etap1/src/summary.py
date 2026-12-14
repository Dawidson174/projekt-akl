"""Zbiorcze podsumowanie wyników obu przelotów -> results/SUMMARY.md.

python -m src.summary --config config.yaml
Czyta: results/<ds>/targets.json, drop_points.json, run_info.json, results/model_metrics.json (jeśli jest),
data/mount_calibration.json, results/agl_check.md, results/calibration.md.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import yaml

PL = {"mannequin": "człowiek (manekin)", "tent": "namiot"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = yaml.safe_load(open(cfg_path))
    root = cfg_path.parent
    res = root / cfg["paths"]["results"]
    md = ["# AKL Etap 1 - podsumowanie wyników\n",
          "Wszystkie liczby poniżej pochodzą z plików wynikowych wygenerowanych przez kod "
          "(`results/<przelot>/*.json`, `results/model_metrics.json`).\n"]

    mm = res / "model_metrics.json"
    if mm.exists():
        m = json.loads(mm.read_text())
        md.append("## Model detekcji\n")
        md.append(f"Model: {m.get('model', '')}, imgsz {m.get('imgsz', '')}. "
                  f"Inferencja: {m.get('inference', '')}\n")
        md.append("| zbiór | klasa | P | R | mAP50 | mAP50-95 |\n|---|---|---|---|---|---|")
        for split in ("valid", "test"):
            if split not in m:
                continue
            r = m[split]
            md.append(f"| {split} | wszystkie | {r['precision']:.3f} | {r['recall']:.3f} | {r['mAP50']:.3f} | "
                      f"{r['mAP50_95']:.3f} |")
            for c, v in r["per_class"].items():
                md.append(f"| {split} | {c} | {v['precision']:.3f} | {v['recall']:.3f} | {v['mAP50']:.3f} | "
                          f"{v['mAP50_95']:.3f} |")
        md.append("")

    cal = root / "data" / "mount_calibration.json"
    if cal.exists():
        c = json.loads(cal.read_text())
        md.append(f"## Geolokalizacja\n\nMontaż kamery (kalibracja na obu przelotach): wariant `{c['variant']}`, "
                  f"offset roll {c['roll_offset_deg']:+.1f}°, pitch {c['pitch_offset_deg']:+.1f}° "
                  f"(szczegóły: `results/calibration.md`). Wysokość AGL = alt_msl − NMT GUGiK "
                  f"(weryfikacja: `results/agl_check.md`).\n")

    md.append("## Cele\n")
    md.append("| przelot | cel | lat | lon | σ [m] | CEP50 [m] | R95 [m] | obserwacje (zdjęcia) | conf max | "
              "conf średnia | conf zagregowana | uwagi |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    drops_rows = []
    for ds in cfg["datasets"]:
        tj = res / ds / "targets.json"
        if not tj.exists():
            md.append(f"| {ds} | - | brak wyników | | | | | | | | | |")
            continue
        T = json.loads(tj.read_text())["targets"]
        for t in sorted(T, key=lambda x: x["class"]):
            note = "PUNKT ZAPASOWY (nie wykryto)" if t.get("fallback") else (
                "" if t.get("reliable") else "mało obserwacji")
            md.append(f"| {ds} | {PL[t['class']]} | {t['lat']:.7f} | {t['lon']:.7f} | {t['sigma_m']:.2f} | "
                      f"{t['cep50_m']:.2f} | {t['r95_m']:.2f} | {t['n_obs']} ({t['n_images']}) | "
                      f"{t['conf_max']:.3f} | {t['conf_mean']:.3f} | {t['conf_agg']:.3f} | {note} |")
        dj = json.loads((res / ds / "drop_points.json").read_text())
        for d in dj["drops"]:
            drops_rows.append((ds, dj, d))
    sp = res / "search_plan" / "search_route.json"
    if sp.exists():
        r = json.loads(sp.read_text())
        pr, m = r["params"], r["metrics"]
        md.append("\n## Trasa przeszukiwania dla stałopłata (`results/search_plan/`)\n")
        md.append(f"Wzorzec: **{r['pattern']}** (rozszerzająca się spirala prostokątna od środka strefy). Strefa "
                  f"{r['zone']['length_m']:.1f} × {r['zone']['width_m']:.1f} m, oś {r['zone']['axis_heading_deg']:.1f}°. "
                  f"V = {pr['speed_ms']} m/s, H = {pr['agl_m']} m AGL, R = {pr['turn_radius_m']:.1f} m, kadr "
                  f"{pr['footprint_along_m']:.1f} m wzdłuż × {pr['footprint_cross_m']:.1f} m w poprzek trasy, odstęp "
                  f"pasów {pr['lane_spacing_m']:.1f} m, zdjęcia {pr['photo_rate_hz']:.2f} Hz.\n")
        md.append(f"Pasy (offset od osi, kolejno): {', '.join(f'{v:+.1f}' for v in m['lane_offsets_m'])} m; "
                  f"pokrycie {m['coverage_pct']:.2f}%, trasa {m['length_m']:.0f} m, czas {m['flight_time_s']:.0f} s, "
                  f"zdjęcia {m['photos_total']} (użyteczne {m['photos_useful']}), zakręty {m['turns']} (w tym "
                  f"{m['turns_omega']} pętli łza/omega). Misja ArduPilot: `{r['mission_file']}`.\n")
        cmp_md = res / "search_plan" / "comparison.md"
        if cmp_md.exists():
            lines = cmp_md.read_text().splitlines()
            i0 = next(i for i, l in enumerate(lines) if l.startswith("| miara"))
            i1 = next(i for i in range(i0, len(lines)) if not lines[i].startswith("|"))
            md += lines[i0:i1] + [""]
    md.append("\n## Przelot zrzutowy (oba zrzuty na jednej prostej)\n")
    md.append("| przelot | koniec przeszukiwania | kolejność | kurs [°] | V [m/s] | wejście (lat, lon) | odstęp zwolnień [s] | "
              "dojście |")
    md.append("|---|---|---|---|---|---|---|---|")
    passes = {}
    for ds, dj, d in drops_rows:
        passes[ds] = dj
    for ds, dj in passes.items():
        P = dj["drop_pass"]
        md.append(f"| {ds} | {dj['search_end_source']}: {dj['search_end'][0]:.7f}, {dj['search_end'][1]:.7f} "
                  f"(kurs {dj['search_end_heading_deg']:.0f}°) | {' → '.join(PL[o] for o in dj['order'])} | "
                  f"{P['course_deg']:.1f} | {P['speed_ms']:.0f} | {P['entry_lat']:.7f}, {P['entry_lon']:.7f} | "
                  f"{P['release_interval_s']:.2f}{'' if P['release_interval_ok'] else ' (ZA MAŁO)'} | {P['maneuver']} |")
    md.append("\n| przelot | punkt | cel | lat | lon | AGL [m] | MSL [m] | t spadania [s] | zasięg [m] | "
              "uderzenie (lat, lon) | uderzenie–cel [m] |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for ds, dj, d in drops_rows:
        md.append(f"| {ds} | D{d['seq']} | {PL[d['target']]}{' (ZAPASOWY)' if d.get('fallback_target') else ''} | "
                  f"{d['lat']:.7f} | {d['lon']:.7f} | {d['alt_agl_m']:.1f} | {d['alt_msl_m']:.1f} | "
                  f"{d['time_fall_s']:.2f} | {d['range_along_m']:.1f} | {d['impact_lat']:.7f}, {d['impact_lon']:.7f} | "
                  f"{d['impact_target_dist_m']:.3f} |")
    md.append("")
    for ds, dj in passes.items():
        md.append(f"- **{ds}**: trasa od końca przeszukiwania do końca prostej zrzutowej {dj['route_length_m']:.0f} m, "
                  f"min. promień zakrętu {dj['turn_radius_m']:.1f} m.")
    ver = []
    g = res / "gcp_check.md"
    if g.exists():
        row = next((l for l in g.read_text().splitlines() if l.startswith("| SKALIBROWANY")), None)
        naive = next((l for l in g.read_text().splitlines() if l.startswith("| naiwny")), None)
        if row:
            c = [x.strip() for x in row.split("|")[1:-1]]
            ver.append(f"- Punkt kontrolny (krzyż na drodze kołowania, {c[1]} zdjęć): błąd bezwzględny po kalibracji "
                       f"mediana {c[5]} m, RMS {c[6]} m, |średni wektor| {c[4]} m"
                       + (f" (naiwny montaż: RMS {naive.split('|')[7].strip()} m)" if naive else "") + ".")
    a = res / "agl_check.md"
    if a.exists():
        for l in a.read_text().splitlines():
            if l.startswith("(b)"):
                ver.append("- AGL z ruchu obiektów (pełny model): " + l[4:].strip())
    r = res / "recall_check.md"
    if r.exists():
        ver.append("- Kompletność detekcji na zdjęciach testowych: `results/recall_check.md` (rzut wsteczny celów).")
    if ver:
        md.append("\n## Weryfikacja\n")
        md += ver
    md.append("\nMapy: `results/<przelot>/map.html` (interaktywna) i `map.png`; trasa przeszukiwania: `results/search_plan/search_plan.png`, `search_compare.png`. Balistyka: `results/ballistics.md`.\n")
    (res / "SUMMARY.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
