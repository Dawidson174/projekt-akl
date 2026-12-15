#!/usr/bin/env bash
# Komplet pomiarów profilowania Etapu 1 (bez SITL). Uruchamiać z katalogu głównego repo:
#   etap3/profiling/run_profiling.sh [zdjecia2 zdjecia3]
# Wyniki: etap3/results/profiling/*.json, *.cprofile.txt, bench_logging.txt, TABELE.md (make_report.py).
# Nie uruchamiać równolegle z innymi obciążeniami CPU (zaburza czasy).
set -euo pipefail
cd "$(dirname "$0")/../.."
PY=etap1/.venv/bin/python
P=etap3/profiling/profile_etap1.py
if [ $# -gt 0 ]; then DATASETS=("$@"); else DATASETS=(zdjecia2 zdjecia3); fi
OUT=etap3/results/profiling
mkdir -p "$OUT"

for ds in "${DATASETS[@]}"; do
  # PyTorch na CPU: domyślne wątki (t0 = przed optymalizacją) i 1, 2, 4 wątki (przybliżenie komputera pokładowego)
  for t in 0 1 2 4; do $PY $P --dataset "$ds" --device cpu --threads $t --tag pt_cpu_t$t; done
  # konfiguracja Etapu 1 na komputerze deweloperskim (GPU Apple przez MPS), punkt odniesienia
  $PY $P --dataset "$ds" --device mps --tag pt_mps || echo "MPS niedostępne - pomijam"
  # ONNX Runtime przez ultralytics, model 960x960 z Etapu 1 (pierwotna hipoteza z planu)
  $PY $P --dataset "$ds" --device cpu --weights etap1/models/best.onnx --tag onnx_cpu_t0
  # lekki detektor ONNX Runtime bez PyTorch, model 960x608
  for t in 0 1 2 4; do $PY $P --dataset "$ds" --device cpu --threads $t --backend ort --tag ort_cpu_t$t; done
  # bez inferencji na zdjęciach odrzuconych przez filtr
  $PY $P --dataset "$ds" --device cpu --threads 1 --skip-unusable --tag pt_cpu_t1_skip
  # narzut logowania: konfiguracja domyślna przy progu OFF / INFO / DEBUG (DEBUG = pt_cpu_t0)
  for lv in OFF INFO; do $PY $P --dataset "$ds" --device cpu --log-level $lv --tag pt_cpu_t0_log$lv; done
  # cProfile top 20 + szczyt tracemalloc (czasy z tego przebiegu nie idą do tabel)
  $PY $P --dataset "$ds" --device cpu --cprofile --tracemalloc --tag prof_pt_cpu_t0
done

# koszt jednego wpisu logu (INFO / WARNING / ERROR / DEBUG odfiltrowany)
(cd etap1 && .venv/bin/python -m src.bench_logging) | tee "$OUT/bench_logging.txt"
$PY etap3/profiling/make_report.py
