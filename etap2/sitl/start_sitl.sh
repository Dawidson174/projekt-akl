#!/usr/bin/env bash
# Uruchomienie ArduPlane SITL dla etap2/mission_input.yaml (albo --input PLIK).
# Przykłady:
#   etap2/sitl/start_sitl.sh --map --console          # prezentacja: MAVProxy z mapą, program łączy się na UDP 14551
#   etap2/sitl/start_sitl.sh --headless --speedup 5   # w tle (scenariusze)
#   etap2/sitl/start_sitl.sh --stop
set -euo pipefail
ETAP2="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ETAP2/.."
# sim_vehicle.py z Tools/autotest ArduPilota (PATH jak w ~/.zshrc)
export PATH="$HOME/Documents/ArduPilot/Tools/autotest:$PATH"
exec "$ETAP2/.venv/bin/python" -m etap2.sitl_launch "$@"
