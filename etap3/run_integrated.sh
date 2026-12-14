#!/usr/bin/env bash
# Lot zintegrowany Etapu 3 jednym poleceniem: SITL w tle -> program misji z wizją -> raport -> zatrzymanie SITL.
#   etap3/run_integrated.sh [mission_input.yaml] --dataset zdjecia2 [--speedup N] [--name NAZWA] [--map]
#   etap3/run_integrated.sh --dataset zdjecia2 --inject-drop-class tent --name F7      # test failsafe
#   etap3/run_integrated.sh --dry-run ...       # tylko wypisz polecenia (test skryptu, bez SITL)
#   etap3/run_integrated.sh ... --no-sitl       # SITL już działa
# Flagi --inject-* (etap3/faults.py) i opcje etap2.mission_runner są przekazywane dalej bez zmian.
# ArduPilot: zmienna ARDUPILOT_DIR (domyślnie ~/Documents/ArduPilot). Zgodny z bash 3.2 (macOS).
set -uo pipefail
ETAP3="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="$ETAP3/$(basename "${BASH_SOURCE[0]}")"
usage() { sed -n '2,8p' "$SELF" | sed 's/^# \{0,1\}//'; }
cd "$ETAP3/.."
ARDUPILOT_DIR="${ARDUPILOT_DIR:-$HOME/Documents/ArduPilot}"
export PATH="$ARDUPILOT_DIR/Tools/autotest:$PATH"
# Linux/WSL: MAVProxy z install-prereqs-ubuntu.sh (ten sam interpreter co sim_vehicle.py)
if [[ -d "$HOME/venv-ardupilot/bin" ]]; then export PATH="$HOME/venv-ardupilot/bin:$PATH"; fi
PY="${PY:-etap2/.venv/bin/python}"
DRY=0
run() { if [[ $DRY -eq 1 ]]; then printf '%q ' "$@"; echo; else "$@"; fi; }

INPUT="etap2/mission_input.yaml"
if [[ $# -gt 0 && "$1" != -* ]]; then INPUT="$1"; shift; fi
SPEEDUP=1; START_SITL=1; MAP=(); ARGS=(); OVERLAY=(); DATASET=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --dry-run) DRY=1; shift ;;
    --speedup) SPEEDUP="${2:?brak wartości dla --speedup}"; shift 2 ;;
    --no-sitl) START_SITL=0; shift ;;
    --map) MAP=(--map --console); shift ;;
    --dataset) DATASET="${2:?brak wartości dla --dataset}"; shift 2 ;;
    --overlay) OVERLAY+=(--overlay "$(cd "$(dirname "${2:?brak wartości dla --overlay}")" && pwd)/$(basename "$2")"); shift 2 ;;
    *) ARGS+=("$1"); shift ;;
  esac
done
[[ -n "$DATASET" ]] || { echo "Brak --dataset (zdjecia2 | zdjecia3)"; usage; exit 2; }
INPUT="$(cd "$(dirname "$INPUT")" && pwd)/$(basename "$INPUT")"

if [[ $START_SITL -eq 1 ]]; then
  run "$PY" -m etap2.sitl_launch --input "$INPUT" --speedup "$SPEEDUP" --headless ${MAP[@]+"${MAP[@]}"} ${OVERLAY[@]+"${OVERLAY[@]}"} || { echo "SITL nie wystartował"; exit 3; }
fi
run "$PY" -m etap3.run_integrated --input "$INPUT" --dataset "$DATASET" ${OVERLAY[@]+"${OVERLAY[@]}"} ${ARGS[@]+"${ARGS[@]}"}
CODE=$?
if [[ $START_SITL -eq 1 ]]; then run "$PY" -m etap2.sitl_launch --stop >/dev/null; fi
exit $CODE
