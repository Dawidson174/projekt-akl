#!/usr/bin/env bash
# Środowisko Linux (Ubuntu 24.04, WSL2 albo natywnie) dla całego projektu: ArduPilot SITL + MAVProxy, Python 3.10,
# kopia repo w ~/projekt-akl z venvami Etapu 1 i 2 (+ pakiety Etapu 3) i danymi zdjecia2/zdjecia3.
#   bash etap3/wsl/setup_wsl.sh [--src KATALOG_REPO_WINDOWS] [--branch GAŁĄŹ] [--skip-ardupilot]
# Powtórne uruchomienie jest bezpieczne (kroki już zrobione są pomijane). Czas: ok. 30-60 min (budowa ArduPilota).
set -euo pipefail
SRC=""; BRANCH="etap3/a-integracja"; SKIP_AP=0
AP_DIR="${ARDUPILOT_DIR:-$HOME/Documents/ArduPilot}"
AP_COMMIT="5b556d3ffd9dae2985f849d8adc253449f01ecb8"   # ArduPlane V4.8.0-dev, ta sama wersja co w Etapie 2 (README_ZESPOL.md)
PROJ="$HOME/projekt-akl"
REPO_URL="https://github.com/Dawidson174/projekt-akl.git"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --src) SRC="$2"; shift 2 ;;
    --branch) BRANCH="$2"; shift 2 ;;
    --skip-ardupilot) SKIP_AP=1; shift ;;
    -h|--help) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Nieznana opcja $1"; exit 2 ;;
  esac
done
step() { echo; echo "=== $*"; }
trap 'echo "EXIT $?"' EXIT                      # prawdziwy kod wyjścia na końcu logu (etap3/wsl/progress.sh)
retry() { local n; for n in 1 2 3 4 5; do "$@" && return 0; echo "Ponowienie ($n/5): $*"; sleep 5; done; return 1; }
export GIT_HTTP_VERSION=HTTP/1.1
git config --global http.version HTTP/1.1      # długie pobrania z GitHuba: HTTP/2 zrywa strumień (curl 92)
git config --global http.postBuffer 524288000

step "Pakiety systemowe i Python 3.10"
sudo apt-get update -y
sudo apt-get install -y software-properties-common git rsync curl build-essential
if ! command -v python3.10 >/dev/null; then
  sudo add-apt-repository -y ppa:deadsnakes/ppa
  sudo apt-get update -y
fi
sudo apt-get install -y python3.10 python3.10-venv python3.10-dev libgl1 libglib2.0-0

if [[ $SKIP_AP -eq 0 ]]; then
  step "ArduPilot (${AP_COMMIT:0:8}) w $AP_DIR"
  # paczki źródeł commita i submodułów przez HTTPS (protokół gita zrywa długie transfery: curl 92 / early EOF);
  # potem lokalne repo gita (waf i install-prereqs oczekują repozytorium)
  if [[ ! -f "$AP_DIR/.akl_source_$AP_COMMIT" ]]; then
    TB=()
    [[ -n "${AP_TARBALL:-}" && -f "${AP_TARBALL:-}" ]] && TB=(--tarball "$AP_TARBALL")
    python3 "$(dirname "$0")/fetch_github_tree.py" ArduPilot/ardupilot "$AP_COMMIT" "$AP_DIR" ${TB[@]+"${TB[@]}"}
    cd "$AP_DIR"
    git init -q && git add -A >/dev/null && git -c user.name=akl -c user.email=akl@localhost commit -q -m "ArduPilot $AP_COMMIT (paczka źródeł)"
    touch "$AP_DIR/.akl_source_$AP_COMMIT"
  fi
  cd "$AP_DIR"
  if [[ ! -f "$HOME/.akl_prereqs_done" ]]; then
    step "Zależności ArduPilota (install-prereqs-ubuntu.sh: kompilator, MAVProxy w ~/venv-ardupilot)"
    Tools/environment_install/install-prereqs-ubuntu.sh -y
    touch "$HOME/.akl_prereqs_done"
  fi
  # venv ArduPilota (MAVProxy, pymavlink dla sim_vehicle.py i waf)
  if [[ -f "$HOME/venv-ardupilot/bin/activate" ]]; then
    # shellcheck disable=SC1091
    source "$HOME/venv-ardupilot/bin/activate"
  fi
  step "Budowa SITL ArduPlane"
  ./waf configure --board sitl --no-submodule-update
  ./waf plane --no-submodule-update 2>/dev/null || ./waf plane
  ls -la build/sitl/bin/arduplane
fi

step "Projekt w $PROJ (gałąź $BRANCH)"
if [[ ! -d "$PROJ/.git" ]]; then
  git clone "$REPO_URL" "$PROJ"
fi
cd "$PROJ"
[[ -n "$SRC" && -f "$SRC/.git/info/exclude" ]] && cp "$SRC/.git/info/exclude" .git/info/exclude   # lokalne wykluczenia jak w repo źródłowym
if [[ -n "$SRC" ]]; then
  git remote get-url win >/dev/null 2>&1 || git remote add win "$SRC"
  git fetch --quiet win
  git checkout -B "$BRANCH" "win/$BRANCH"
else
  git fetch --quiet origin
  git checkout -B "$BRANCH" "origin/$BRANCH"
fi

if [[ -n "$SRC" ]]; then
  step "Dane od prowadzącego (zdjecia2, zdjecia3) z $SRC"
  for d in zdjecia2 zdjecia3; do
    if [[ -d "$SRC/$d" ]]; then rsync -a "$SRC/$d/" "$PROJ/$d/"; else echo "UWAGA: brak $SRC/$d"; fi
  done
fi

step "Venvy Pythona 3.10 (PyTorch w wersji CPU)"
TORCH_IDX=(--extra-index-url https://download.pytorch.org/whl/cpu)
[[ -x etap1/.venv/bin/python ]] || python3.10 -m venv etap1/.venv
[[ -x etap2/.venv/bin/python ]] || python3.10 -m venv etap2/.venv
etap1/.venv/bin/pip install -q --upgrade pip
etap1/.venv/bin/pip install -q "${TORCH_IDX[@]}" -r etap1/requirements.txt
etap2/.venv/bin/pip install -q --upgrade pip
etap2/.venv/bin/pip install -q -r etap2/requirements.txt
etap2/.venv/bin/pip install -q "${TORCH_IDX[@]}" -r etap3/requirements.txt

step "Kontrola systemu"
etap2/.venv/bin/python -m etap3.check_system || true
echo
echo "Gotowe. Lot pokazowy: cd ~/projekt-akl && etap3/run_integrated.sh --dataset zdjecia2 --speedup 4 --map --name I1"
