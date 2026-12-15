#!/usr/bin/env bash
# Podgląd postępu setup_wsl.sh: kółko, etap N/6, czas, ostatnia linia logu. Kończy się po zakończeniu instalacji.
#   bash etap3/wsl/progress.sh [~/setup.log]
LOG="${1:-$HOME/setup.log}"
STAGES=("Pakiety systemowe" "ArduPilot (" "Zależności ArduPilota" "Budowa SITL" "Projekt w" "Venvy Pythona" "Kontrola systemu")
SPIN='|/-\'
T0=$(stat -c %Y "$LOG" 2>/dev/null || date +%s)
i=0
while true; do
  [[ -f "$LOG" ]] || { printf '\rczekam na %s ...' "$LOG"; sleep 1; continue; }
  n=0; name="start"
  for k in "${!STAGES[@]}"; do
    if grep -q "^=== ${STAGES[$k]}" "$LOG"; then n=$((k + 1)); name="${STAGES[$k]}"; fi
  done
  (( n > 6 )) && n=6
  el=$(( $(date +%s) - T0 ))
  last=$(tail -n 1 "$LOG" | tr -d '\r' | cut -c1-70)
  if grep -q '^EXIT ' "$LOG"; then
    code=$(grep '^EXIT ' "$LOG" | tail -1 | cut -d' ' -f2)
    printf '\r\033[K'
    if [[ "$code" == "0" ]]; then echo "GOTOWE po $((el / 60)) min $((el % 60)) s - instalacja zakończona"
    else echo "BŁĄD (kod $code) po $((el / 60)) min - ostatnie linie logu:"; tail -n 15 "$LOG"; fi
    exit 0
  fi
  printf '\r\033[K %s  etap %d/6: %-22s %3d:%02d  | %s' "${SPIN:i++%4:1}" "$n" "${name%(}" $((el / 60)) $((el % 60)) "$last"
  sleep 0.25
done
