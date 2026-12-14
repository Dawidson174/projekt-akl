"""Tabele z wyników profilowania (etap3/results/profiling/*.json) -> etap3/results/profiling/TABELE.md.

python etap3/profiling/make_report.py
Tabele wkleja się do etap3/results/PROFILING.md (tam opis i wnioski).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "etap3" / "results" / "profiling"
REF = "pt_cpu_t0"  # przed optymalizacją: PyTorch, CPU, domyślne wątki, próg logowania DEBUG (jak w Etapie 1)
STAGES = [  # (klucz w stages_s, opis)
    ("telemetria_wczytanie", "telemetria + NMT"),
    ("detektor_ladowanie_modelu", "ładowanie modelu detektora"),
    ("wczytanie_zdjec", "wczytanie zdjęć (cv2.imread)"),
    ("detekcja_pierwsze_zdjecie", "pierwsza inferencja (rozgrzewka)"),
    ("detekcja_na_zdjecie", "inferencja pozostałych zdjęć (z pre/post-processingiem)"),
    ("zapis_kadrow_z_ramkami", "zapis kadrów z ramkami"),
    ("geolokalizacja_promienie", "geolokalizacja (promienie, przecięcie z NMT)"),
    ("geolokalizacja_monte_carlo", "geolokalizacja: Monte Carlo niepewności"),
    ("laczenie", "łączenie detekcji w cele (DBSCAN)"),
    ("balistyka_tabela", "balistyka (tabela zasięgów)"),
    ("planer_przeszukiwania", "planer przeszukiwania"),
    ("planer_zrzutu", "planer przelotu zrzutowego"),
    ("mapa_html", "mapa HTML (poza pokładem)"),
    ("mapa_png", "mapa PNG (poza pokładem)"),
]


def load() -> dict[tuple[str, str], dict]:
    out = {}
    for p in sorted(D.glob("*.json")):
        r = json.loads(p.read_text())
        out[(r["tag"], r["dataset"])] = r
    return out


def dist_m(a: dict, b: dict) -> float:
    dn = (a["lat"] - b["lat"]) * 111_320
    de = (a["lon"] - b["lon"]) * 111_320 * math.cos(math.radians(a["lat"]))
    return math.hypot(dn, de)


def per_frame_ms(r: dict) -> float:
    return r["stages_s"]["detekcja_na_zdjecie"] / r["calls"]["detekcja_na_zdjecie"] * 1000


def main() -> None:
    R = load()
    dss = sorted({k[1] for k in R})
    md = ["# Tabele profilowania (generowane: etap3/profiling/make_report.py)", ""]
    any_r = next(iter(R.values()))
    md += [f"Komputer pomiarowy: {any_r['machine']}.", ""]

    # 1. konfiguracje detektora: wątki, PyTorch / ONNX Runtime / MPS
    md += ["## 1. Detektor: konfiguracje i wątki", "",
           "| przelot | konfiguracja | wątki (torch / ORT) | zdjęć z inferencją | czas całości [s] | CPU [s] "
           "| wykorzystanie CPU | ładowanie modelu [s] | pierwsza inferencja [s] | do pierwszej detekcji [s] "
           "| inferencja na zdjęcie [ms] | CPU na zdjęcie [ms] | detekcja razem [s] | szczyt RSS [MB] |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    order = ["pt_cpu_t0", "pt_cpu_t1", "pt_cpu_t2", "pt_cpu_t4", "pt_mps", "onnx_cpu_t0", "ort_cpu_t0", "ort_cpu_t1",
             "ort_cpu_t2", "ort_cpu_t4", "pt_cpu_t1_skip"]
    for ds in dss:
        for tag in order:
            r = R.get((tag, ds))
            if not r:
                continue
            n = r["calls"]["detekcja_na_zdjecie"] + 1
            ort = r.get("ort_intra_threads")
            thr = f"{r.get('torch_threads') or '-'} / {ort[0] if ort else '-'}"
            st = r["stages_s"]
            det_total = st["detektor_ladowanie_modelu"] + st["detekcja_pierwsze_zdjecie"] + st["detekcja_na_zdjecie"] \
                + st.get("wczytanie_zdjec", 0.0)
            md.append(f"| {ds} | {tag} | {thr} | {n} | {r['wall_s']:.1f} | {r['cpu_s']:.1f} | {r['cpu_util']:.0%} "
                      f"| {st['detektor_ladowanie_modelu']:.2f} | {st['detekcja_pierwsze_zdjecie']:.2f} "
                      f"| {r['ready_s']:.1f} | {per_frame_ms(r):.1f} | {st['detekcja_cpu'] / n * 1000:.1f} | {det_total:.1f} "
                      f"| {r['rss_peak_mb']:.0f} |")
    md += ["", "Inferencja na zdjęcie: średnia bez pierwszego zdjęcia (rozgrzewka liczona osobno), z pre/post-processingiem. "
           "CPU na zdjęcie: czas procesora całego procesu (wszystkie wątki) w trakcie inferencji, średnio na zdjęcie "
           "(z pierwszym). Detekcja razem: ładowanie modelu + wczytanie zdjęć + wszystkie inferencje. Do pierwszej detekcji: od startu "
           "procesu profilera (importy, telemetria, model, pierwsza inferencja).", ""]

    # 2. etapy w konfiguracji odniesienia
    md += [f"## 2. Czas etapów ({REF}: PyTorch, CPU, domyślne wątki; przed optymalizacją)", "",
           "| etap | " + " | ".join(f"{ds} [s] | {ds} [%]" for ds in dss) + " |",
           "|---|" + "---|---|" * len(dss)]
    for key, name in STAGES:
        cells = []
        for ds in dss:
            r = R.get((REF, ds))
            v = r["stages_s"].get(key, 0.0) if r else float("nan")
            cells.append(f"{v:.3f} | {v / r['wall_s']:.1%}" if r else "- | -")
        md.append(f"| {name} | " + " | ".join(cells) + " |")
    cells = [f"{R[(REF, ds)]['wall_s']:.2f} | 100%" if (REF, ds) in R else "- | -" for ds in dss]
    md.append("| **razem (z narzutem profilera)** | " + " | ".join(cells) + " |")
    md += ["", "Liczba wywołań: " + "; ".join(
        f"{ds}: " + ", ".join(f"{k}={v}" for k, v in R[(REF, ds)]["calls"].items() if v > 1)
        for ds in dss if (REF, ds) in R), ""]

    # 3. pamięć
    md += ["## 3. Pamięć i CPU", "", "| przelot | szczyt RSS (psutil) [MB] | szczyt tracemalloc (alokacje Pythona) [MB] "
           "| CPU [s] / czas [s] |", "|---|---|---|---|"]
    for ds in dss:
        r, p = R.get((REF, ds)), R.get(("prof_pt_cpu_t0", ds))
        if r:
            tm = f"{p['tracemalloc_peak_mb']:.0f}" if p and p.get("tracemalloc_peak_mb") else "-"
            md.append(f"| {ds} | {r['rss_peak_mb']:.0f} | {tm} | {r['cpu_s']:.1f} / {r['wall_s']:.1f} |")
    md.append("")

    # 4. logowanie
    md += ["## 4. Narzut logowania (ten sam przebieg przy różnych progach loggera)", "",
           "| przelot | próg | wpisów | czas w logowaniu [ms] | udział w czasie całości | linii w pliku | rozmiar [kB] "
           "| czas całości [s] |", "|---|---|---|---|---|---|---|---|"]
    for ds in dss:
        for tag in (f"{REF}_logOFF", f"{REF}_logINFO", REF):  # REF ma próg DEBUG
            r = R.get((tag, ds))
            if r:
                md.append(f"| {ds} | {r['log_level']} | {r['log_records']} | {r['log_s'] * 1000:.1f} "
                          f"| {r['log_s'] / r['wall_s']:.3%} | {r['log_lines']} | {r['log_kb']:.0f} | {r['wall_s']:.1f} |")
    bl = D / "bench_logging.txt"
    if bl.exists():
        md += ["", "Koszt jednego wpisu (`etap1/src/bench_logging.py`): `" + bl.read_text().strip() + "`"]
    md.append("")

    # 5. zgodność wyników: ONNX Runtime vs PyTorch
    md += [f"## 5. Zgodność wyników (względem {REF})", "",
           "| przelot | konfiguracja | cel | przesunięcie celu [m] | R95 [m] (przed → po) | obserwacji (przed → po) "
           "| przesunięcie punktu zrzutu [m] |", "|---|---|---|---|---|---|---|"]
    for ds in dss:
        base = R.get((REF, ds))
        if not base:
            continue
        bt = {t["class"]: t for t in base["targets"]}
        bd = {d["target"]: d for d in base["drops"]}
        for tag in ("pt_cpu_t1", "pt_cpu_t4", "pt_mps", "onnx_cpu_t0", "ort_cpu_t1", "pt_cpu_t1_skip"):
            r = R.get((tag, ds))
            if not r:
                continue
            dd = {d["target"]: d for d in r["drops"]}
            for t in r["targets"]:
                b = bt.get(t["class"])
                if b:
                    md.append(f"| {ds} | {tag} | {t['class']} | {dist_m(t, b):.2f} | {b['r95_m']:.2f} → {t['r95_m']:.2f} "
                              f"| {b['n_obs']} → {t['n_obs']} | {dist_m(dd[t['class']], bd[t['class']]):.2f} |")
    md.append("")

    # 6. cProfile
    md += ["## 6. cProfile", ""] + [f"- {ds}: `{R[('prof_pt_cpu_t0', ds)]['cprofile_file']}`"
                                    for ds in dss if ("prof_pt_cpu_t0", ds) in R and R[("prof_pt_cpu_t0", ds)].get("cprofile_file")]
    (D / "TABELE.md").write_text("\n".join(md) + "\n")
    print(f"-> {(D / 'TABELE.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
