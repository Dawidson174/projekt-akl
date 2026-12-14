#!/usr/bin/env bash
# Pełna misja Etapu 2 jednym poleceniem: SITL w tle -> program misji -> raport -> zatrzymanie SITL.
#   etap2/run_mission.sh [mission_input.yaml] [--speedup N] [--name NAZWA] [--map] [opcje mission_runner...]
#   etap2/run_mission.sh mission_input.yaml --no-sitl      # SITL już działa (np. start_sitl.sh --map --console w 2. terminalu)
#   etap2/run_mission.sh --dry-run ...                      # tylko wypisz polecenia (test skryptu, bez SITL)
#   etap2/run_mission.sh ... --overlay etap2/variants/X.yaml   # wariant konfiguracji (SITL i program)
# Podgląd w trakcie lotu: QGroundControl / MAVProxy na UDP 14550 (MAVProxy uruchomiony przez sim_vehicle.py).
# Zgodny z bash 3.2 (/bin/bash na macOS): puste tablice przy set -u rozwijane jako ${TAB[@]+"${TAB[@]}"}.
set -uo pipefail
ETAP2="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="$ETAP2/$(basename "${BASH_SOURCE[0]}")"
usage() { sed -n '2,8p' "$SELF" | sed 's/^# \{0,1\}//'; }
cd "$ETAP2/.."
export PATH="$HOME/Documents/ArduPilot/Tools/autotest:$PATH"
PY="$ETAP2/.venv/bin/python"
DRY=0
run() { if [[ $DRY -eq 1 ]]; then printf '%q ' "$@"; echo; else "$@"; fi; }

INPUT="$ETAP2/mission_input.yaml"
if [[ $# -gt 0 && "$1" != -* ]]; then INPUT="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; shift; fi
SPEEDUP=1; START_SITL=1; MAP=(); RUNNER_ARGS=(); OVERLAY=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --dry-run) DRY=1; shift ;;
    --speedup) SPEEDUP="${2:?brak wartości dla --speedup}"; shift 2 ;;
    --no-sitl) START_SITL=0; shift ;;
    --map) MAP=(--map --console); shift ;;
    --overlay) OVERLAY+=(--overlay "$(cd "$(dirname "${2:?brak wartości dla --overlay}")" && pwd)/$(basename "$2")"); shift 2 ;;
    *) RUNNER_ARGS+=("$1"); shift ;;
  esac
done

if [[ $START_SITL -eq 1 ]]; then
  run "$PY" -m etap2.sitl_launch --input "$INPUT" --speedup "$SPEEDUP" --headless ${MAP[@]+"${MAP[@]}"} ${OVERLAY[@]+"${OVERLAY[@]}"} || { echo "SITL nie wystartował"; exit 3; }
fi
run "$PY" -m etap2.mission_runner --input "$INPUT" ${OVERLAY[@]+"${OVERLAY[@]}"} ${RUNNER_ARGS[@]+"${RUNNER_ARGS[@]}"}
CODE=$?
if [[ $START_SITL -eq 1 ]]; then run "$PY" -m etap2.sitl_launch --stop >/dev/null; fi
exit $CODE
