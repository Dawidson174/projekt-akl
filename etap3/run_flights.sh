#!/usr/bin/env bash
# Wszystkie loty Etapu 3 po kolei (każdy z osobnym SITL): I1, F1-F10, I2.
#   etap3/run_flights.sh [--speedup N] [--only "I1 F7"] [--dry-run]
# Wyniki: etap2/runs/<data>_<lot>/ (report.md, integration.md, etap2.log, vision.log); podsumowanie na końcu.
# Zgodny z bash 3.2 (macOS).
set -uo pipefail
ETAP3="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SELF="$ETAP3/$(basename "${BASH_SOURCE[0]}")"
usage() { sed -n '2,4p' "$SELF" | sed 's/^# \{0,1\}//'; }
SPEEDUP=4; ONLY=""; DRY=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --speedup) SPEEDUP="${2:?brak wartości}"; shift 2 ;;
    --only) ONLY="${2:?brak wartości}"; shift 2 ;;
    --dry-run) DRY=(--dry-run); shift ;;
    *) echo "Nieznana opcja: $1"; usage; exit 2 ;;
  esac
done

# nazwa | przelot | flagi
FLIGHTS="I1|zdjecia2|
F1|zdjecia2|--inject-no-frames-s 0
F2|zdjecia2|--inject-corrupt-frames truncated
F3|zdjecia2|--inject-stream-hang-s 0
F4|zdjecia2|--inject-corrupt-frames black
F5|zdjecia2|--inject-detector-hang-s 0
F6|zdjecia2|--inject-detector-crash-s 0 --inject-crash-mode exit
F7|zdjecia2|--inject-drop-class tent
F8|zdjecia2|--inject-drop-class all
F9|zdjecia2|--etap3-config etap3/variants/f9_niewiarygodne.yaml
F10|zdjecia2|--inject-battery-fail-s 40
I2|zdjecia3|"

SUMMARY=""
while IFS='|' read -r NAME DS FLAGS; do
  [[ -z "$NAME" ]] && continue
  if [[ -n "$ONLY" && " $ONLY " != *" $NAME "* ]]; then continue; fi
  echo "=== Lot $NAME ($DS) $FLAGS"
  # shellcheck disable=SC2086
  "$ETAP3/run_integrated.sh" --dataset "$DS" --speedup "$SPEEDUP" --name "$NAME" $FLAGS ${DRY[@]+"${DRY[@]}"}
  SUMMARY="$SUMMARY$NAME: kod $?
"
done <<EOF
$FLIGHTS
EOF
echo "=== Podsumowanie (kod 0 = sukces, 2 = lądowanie po failsafe, np. F10)"
printf '%s' "$SUMMARY"
