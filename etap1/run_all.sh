#!/usr/bin/env bash
# Odtworzenie wszystkich wyników Etapu 1 po treningu (wagi w models/best.pt).
# Użycie: ./run_all.sh            (z katalogu etap1, z aktywnym .venv lub bez - używa .venv/bin/python)
#        ./run_all.sh --help     (tylko opis; zgodny z bash 3.2 = /bin/bash na macOS)
set -euo pipefail
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 0; fi
cd "$(dirname "$0")"
PY=${PY:-.venv/bin/python}

$PY -m pytest -q tests
# 1. detekcje na obu przelotach (potrzebne do kalibracji montażu, która korzysta z obu przelotów)
for d in zdjecia2 zdjecia3; do $PY -m src.detect predict --config config.yaml --dataset ../$d; done
# 2. kalibracja montażu kamery + weryfikacje geometrii
$PY -m src.gcp_check --config config.yaml > /dev/null   # obserwacje punktu kontrolnego -> data/gcp.json
$PY -m src.calibrate --config config.yaml
$PY -m src.gcp_check --config config.yaml > /dev/null   # raport błędu GCP dla skalibrowanego montażu
$PY -m src.agl_check --config config.yaml
for d in zdjecia2 zdjecia3; do $PY -m src.ortho_check --config config.yaml --dataset ../$d --tag skalibrowany; done
# 3. trasa przeszukiwania stałopłata (spirala) + misja ArduPilot, potem pełny pipeline - jedno polecenie na przelot
$PY -m src.search_planner --config config.yaml > /dev/null
for d in zdjecia2 zdjecia3; do $PY -m src.run_pipeline --config config.yaml --dataset ../$d; done
$PY -m src.recall_check --config config.yaml > /dev/null
$PY -m src.run_pipeline --config config.yaml --dataset ../zdjecia3 --simulate-missing tent --out results/_test_failsafe --reuse-detections > /dev/null
# 4. raporty
$PY -m src.ballistics --config config.yaml > /dev/null
$PY -m src.summary --config config.yaml > /dev/null
echo "Gotowe: results/SUMMARY.md"
