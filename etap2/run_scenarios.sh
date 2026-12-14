#!/usr/bin/env bash
# Test integracyjny w SITL: wszystkie scenariusze z etap2/scenarios/*.yaml (TEN SAM KOD, inne pliki wejściowe; nakładka
# scenarios/overlays/<nazwa>.yaml, np. wiatr SITL) + test niskiej baterii (scenariusz 01, spadek napięcia w locie).
#   etap2/run_scenarios.sh [--speedup N] [--only WZORZEC] [--no-battery] [--table PLIK] [--dry-run]
# Porażka jednego scenariusza nie przerywa pozostałych. Wyniki: etap2/runs/<data>_<scenariusz>/ (raporty)
# i tabela etap2/results/SCENARIOS.md (--table: inny plik). --dry-run: tylko wypisz polecenia (bez SITL).
# Zgodny z bash 3.2 (/bin/bash na macOS): puste tablice przy set -u rozwijane jako ${TAB[@]+"${TAB[@]}"}.
set -uo pipefail
ETAP2="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="$ETAP2/$(basename "${BASH_SOURCE[0]}")"
usage() { sed -n '2,7p' "$SELF" | sed 's/^# \{0,1\}//'; }
cd "$ETAP2/.."
export PATH="$HOME/Documents/ArduPilot/Tools/autotest:$PATH"
PY="$ETAP2/.venv/bin/python"
SPEEDUP=5; ONLY=""; BATTERY=1; DRY=0; TABLE="$ETAP2/results/SCENARIOS.md"
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --dry-run) DRY=1; shift ;;
    --speedup) SPEEDUP="${2:?brak wartości dla --speedup}"; shift 2 ;;
    --only) ONLY="${2:?brak wartości dla --only}"; shift 2 ;;
    --no-battery) BATTERY=0; shift ;;
    --table) TABLE="${2:?brak wartości dla --table}"; shift 2 ;;
    *) echo "nieznana opcja $1"; usage; exit 1 ;;
  esac
done
run() { if [[ $DRY -eq 1 ]]; then printf '%q ' "$@"; echo; else "$@"; fi; }
BATT_S=$("$PY" -c "import yaml;print(yaml.safe_load(open('$ETAP2/config.yaml'))['sitl_tests']['battery_fail_after_search_s'])")
RUNS=()

run_one() {   # $1 = plik scenariusza, $2 = nazwa, reszta = opcje mission_runner
  local f="$1" name="$2"; shift 2
  local ov="$ETAP2/scenarios/overlays/$name.yaml"
  local OVL=()
  [[ -f "$ov" ]] && OVL=(--overlay "$ov")
  echo "=== scenariusz $name ($f${OVL[@]+, nakładka $(basename "$ov")}), speedup $SPEEDUP ==="
  run "$PY" -m etap2.sitl_launch --input "$f" --speedup "$SPEEDUP" --headless ${OVL[@]+"${OVL[@]}"} \
    || { echo "SITL nie wystartował ($name)"; return 0; }
  run "$PY" -m etap2.mission_runner --input "$f" --name "$name" ${OVL[@]+"${OVL[@]}"} "$@"
  echo "kod wyjścia $name: $?"
  run "$PY" -m etap2.sitl_launch --stop >/dev/null
  if [[ $DRY -eq 0 ]]; then
    local d; d="$(ls -td "$ETAP2"/runs/*_"$name" 2>/dev/null | head -1)"
    [[ -n "$d" ]] && RUNS+=("$d")
  fi
  return 0
}

for f in "$ETAP2"/scenarios/*.yaml; do
  name="$(basename "$f" .yaml)"
  [[ -n "$ONLY" && "$name" != *$ONLY* ]] && continue
  run_one "$f" "$name"
done
if [[ $BATTERY -eq 1 && ( -z "$ONLY" || "battery" == *$ONLY* ) ]]; then
  first="$(ls "$ETAP2"/scenarios/*.yaml | head -1)"
  run_one "$first" "bateria_program" --inject-battery-fail-s "$BATT_S"
  run_one "$first" "bateria_autopilot" --inject-battery-fail-s "$BATT_S" --no-program-battery
fi
run "$PY" -m etap2.scenarios_table --out "$TABLE" ${RUNS[@]+"${RUNS[@]}"}
