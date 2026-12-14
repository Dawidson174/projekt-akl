#!/usr/bin/env bash
# Paczka logów do oddania: logi programu, raport, mapa, misje oraz .BIN i .tlog autopilota wybranych przebiegów + INDEX.md.
#   etap2/pack_logs.sh [--dry-run] [--out PLIK.zip] etap2/runs/<przebieg> [etap2/runs/<przebieg> ...]
# Wynik: etap2/deliverables/logs_<data>.zip (poza git). Przebieg bez .BIN albo .tlog => błąd, paczka nie powstaje.
# Zgodny z bash 3.2 (/bin/bash na macOS): puste tablice przy set -u rozwijane jako ${TAB[@]+"${TAB[@]}"}.
set -uo pipefail
ETAP2="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="$ETAP2/$(basename "${BASH_SOURCE[0]}")"
usage() { sed -n '2,5p' "$SELF" | sed 's/^# \{0,1\}//'; }
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "$PWD" "$1" ;; esac; }
DRY=0; OUT=(); RUNS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --dry-run) DRY=1; shift ;;
    --out) OUT=(--out "$(abspath "${2:?brak wartości dla --out}")"); shift 2 ;;
    -*) echo "nieznana opcja $1"; usage; exit 1 ;;
    *) RUNS+=("$(abspath "$1")"); shift ;;
  esac
done
CMD=("$ETAP2/.venv/bin/python" -m etap2.pack_logs ${OUT[@]+"${OUT[@]}"} ${RUNS[@]+"${RUNS[@]}"})
if [[ $DRY -eq 1 ]]; then printf '%q ' ${CMD[@]+"${CMD[@]}"}; echo; exit 0; fi
if [[ ${#RUNS[@]} -eq 0 ]]; then echo "podaj co najmniej jeden przebieg"; usage; exit 1; fi
cd "$ETAP2/.." && exec ${CMD[@]+"${CMD[@]}"}
