# Profilowanie przetwarzania obrazu (Etap 3)

Pomiar pipeline'u Etapu 1 (detekcja → geolokalizacja → łączenie → balistyka → planery) na przelotach testowych:
czas każdego etapu, CPU, pamięć, `cProfile`, liczba wątków, narzut logowania. Wyniki i wnioski:
[`../results/PROFILING.md`](../results/PROFILING.md), tabele: [`../results/profiling/TABELE.md`](../results/profiling/TABELE.md).

Wymagania: środowisko Etapu 1 (`etap1/.venv`), katalogi przelotów `zdjecia2/`, `zdjecia3/` w katalogu głównym repo
(zdjęcia + `telemetry.jsonl`). Bez SITL. Pomiary uruchamiać bez innych obciążeń CPU w tle, bo zaburzają czasy.

## Cała seria (ok. 10 min)

```bash
etap3/profiling/run_profiling.sh                 # oba przeloty
etap3/profiling/run_profiling.sh zdjecia3        # jeden przelot
```

Dla każdego przelotu skrypt uruchamia kolejno:

| znacznik | konfiguracja |
|---|---|
| `pt_cpu_t0` | PyTorch na CPU, domyślne wątki (konfiguracja przed optymalizacją, odniesienie) |
| `pt_cpu_t1`, `pt_cpu_t2`, `pt_cpu_t4` | PyTorch na CPU, 1 / 2 / 4 wątki (`detector.threads`) |
| `pt_mps` | PyTorch na GPU Apple (MPS), konfiguracja Etapu 1, dla porównania |
| `onnx_cpu_t0` | ONNX Runtime przez ultralytics, model `best.onnx` 960×960 |
| `ort_cpu_t0` … `ort_cpu_t4` | lekki detektor ONNX Runtime bez PyTorch (`etap1/src/detect_ort.py`, `best_960x608.onnx`) |
| `pt_cpu_t1_skip` | 1 wątek, bez inferencji na zdjęciach odrzuconych przez filtr (`detector.skip_unusable`) |
| `pt_cpu_t0_logOFF`, `pt_cpu_t0_logINFO` | próg loggera OFF / INFO (DEBUG = `pt_cpu_t0`), narzut logowania |
| `prof_pt_cpu_t0` | `cProfile` top 20 i szczyt `tracemalloc` (czasy z tego przebiegu nie idą do tabel) |

Na końcu: koszt jednego wpisu logu (`etap1/src/bench_logging.py` → `bench_logging.txt`) i tabele (`make_report.py`).

## Pojedynczy pomiar

```bash
etap1/.venv/bin/python etap3/profiling/profile_etap1.py --dataset zdjecia2 --device cpu --threads 1 --tag moj_test
etap1/.venv/bin/python etap3/profiling/profile_etap1.py --help      # wszystkie opcje
```

Najważniejsze opcje: `--device cpu|mps`, `--threads N` (0 = domyślne bibliotek), `--backend ultralytics|ort`,
`--weights`, `--skip-unusable`, `--mc-samples N`, `--log-level OFF|INFO|DEBUG`, `--cprofile`, `--tracemalloc`.

Profiler uruchamia niezmieniony `etap1/src/run_pipeline.py` i tylko owija funkcje modułów Etapu 1 licznikami czasu.
Wyniki Etapu 1 i logi idą do katalogu tymczasowego, więc `etap1/results/` nie jest nadpisywany.

## Pliki

| plik | zawartość |
|---|---|
| `profile_etap1.py` | jeden pomiar → `etap3/results/profiling/<znacznik>_<przelot>.json` (+ `.cprofile.txt`) |
| `run_profiling.sh` | cała seria pomiarów |
| `make_report.py` | tabele z wyników → `etap3/results/profiling/TABELE.md` |

Wynik JSON zawiera m.in.: czasy etapów (`stages_s`), liczbę wywołań, czas i CPU całości, szczyt RSS, szczyt
`tracemalloc`, faktycznie użytą liczbę wątków PyTorch / ONNX Runtime, czas do pierwszej detekcji, czas spędzony
w logowaniu, cele i punkty zrzutu (do sprawdzenia, że optymalizacja nie zmienia wyników).
