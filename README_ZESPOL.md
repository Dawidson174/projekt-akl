# README dla zespołu: jak zacząć pracę nad projektem

Instrukcja dla nas trojga: jak postawić środowisko, gdzie co jest i jak pracujemy w Etapie 3.

## 1. Sklonuj repo i dołóż dane

```bash
git clone https://github.com/Dawidson174/projekt-akl.git Projekt_AKL
cd Projekt_AKL
```

Danych od prowadzącego nie ma w repo. Wrzuć je do katalogu głównego (obok `etap1/` i `etap2/`), dokładnie pod tymi nazwami:

```
Projekt_AKL/
├── train_data/     # zdjęcia oznakowane (Etap 1, tylko do treningu; do Etapu 3 niepotrzebne)
├── zdjecia2/       # przelot testowy 1: *.jpg + telemetry.jsonl + geo.txt
├── zdjecia3/       # przelot testowy 2
├── etap1/
└── etap2/
```

Te katalogi są w `.gitignore`, więc nie trafią przypadkiem do repo.

## 2. ArduPilot SITL

Potrzebny zbudowany SITL ArduPlane. Na macOS sprawdzone z **ArduPlane V4.8.0-dev (git 5b556d3f)**.

```bash
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git ~/Documents/ArduPilot
cd ~/Documents/ArduPilot
Tools/environment_install/install-prereqs-mac.sh     # albo install-prereqs-ubuntu.sh na Linuksie
./waf configure --board sitl && ./waf plane
```

Uwagi:
- Skrypty Etapu 2 szukają ArduPilota w **`~/Documents/ArduPilot`** (`etap2/run_mission.sh`, `run_scenarios.sh`, `config.yaml: sitl.ardupilot_dir`). Najprościej sklonować go właśnie tam. Pierwszy krok Etapu 3 (osoba A) zamienia to na zmienną `ARDUPILOT_DIR`.
- Na macOS z nowym Xcode build może wymagać poprawki wyrównania struktury w `libraries/AP_Common/AP_FWVersion*.h` (u Dawida jest niezatwierdzona lokalnie). Jak build się wysypie na linkerze, napisz do niego.
- `sim_vehicle.py` (z `Tools/autotest`) i MAVProxy muszą działać w tym samym interpreterze. Sprawdź: `sim_vehicle.py -v ArduPlane --help`.
- Opcjonalnie **QGroundControl** do podglądu lotu (łączy się sam na UDP 14550).

## 3. Środowiska Pythona i testy

Python 3.10 (np. przez `pyenv`).

```bash
cd etap1 && python3.10 -m venv .venv && .venv/bin/pip install -r requirements.txt && cd ..
cd etap2 && python3.10 -m venv .venv && .venv/bin/pip install -r requirements.txt && cd ..

etap1/.venv/bin/python -m pytest -q etap1/tests                     # testy Etapu 1
etap2/.venv/bin/python -m pytest -c etap2/pytest.ini etap2/tests    # testy Etapu 2 (bez SITL)
```

Etap 1 na Apple Silicon liczy na GPU przez `mps`. Na innym komputerze ustaw w `etap1/config.yaml` `detector.device: cpu` (albo `0` dla CUDA). Pierwsze uruchomienie pobiera siatkę wysokości terenu z NMT GUGiK (potrzebny internet, potem działa z cache).

Jak venv przestanie działać po przeniesieniu katalogu projektu (`bad interpreter`), usuń `.venv` i załóż go od nowa.

## 4. Pierwszy lot w SITL

```bash
etap2/run_mission.sh etap2/scenarios/01_dane_wejsciowe.yaml --map --speedup 2 --name test
```

Otworzy się mapa i konsola MAVProxy. Lot trwa ok. 5 min przy `--speedup 2` (start, przelot, przeszukiwanie, zrzut na dwa cele, lądowanie). Raport i logi lądują w `etap2/runs/<data>_test/` (`report.md`, `map.html`, `etap2.log`).

Scenariusze z wiatrem uruchamia się z nakładką:
```bash
etap2/run_mission.sh etap2/scenarios/10_wiatr_boczny_4ms.yaml --map \
  --overlay etap2/scenarios/overlays/10_wiatr_boczny_4ms.yaml --name test_wiatr
```
Wszystkie scenariusze naraz (ok. 30–60 min): `etap2/run_scenarios.sh --speedup 5`.

Rzeczy, które wyglądają na błąd, a nim nie są:
- czerwone **`PreArm: In landing sequence`** po lądowaniu: normalne, samolot stoi na pasie po misji;
- `run_mission.sh` sam zatrzymuje SITL po locie.

Rzeczy, które są błędem:
- dwa SITL naraz na jednym komputerze (porty 14550/14551 zajęte);
- `sudo` przy skryptach: nie używać, pliki w `runs/` robią się wtedy rootowe.

## 5. Jak pracujemy (Etap 3)

- **Gałęzie**: `etap3/a-integracja`, `etap3/b-failsafe`, `etap3/c-profilowanie-docs`. Na `main` tylko przez pull request, po testach i przejrzeniu przez jedną osobę.
- **Przed PR**: `git pull --rebase origin main`, wszystkie testy (sekcja 3 + `etap3/tests`).
- **Nie commitujemy**: danych od prowadzącego, logów autopilota (`*.BIN`, `*.tlog`), `etap2/sitl/work/`, `deliverables/`, `.venv/`. Logi programu z lotów tylko wtedy, gdy są potrzebne do dokumentacji (`git add -f etap2/runs/<przebieg>/...`).
- **Kontrakt** między modułami (`etap3/contracts.py`): zmiany tylko za zgodą wszystkich.
- **Kryteria** ocen ustalamy przed lotami i nie zmieniamy ich po cichu.
- **Postęp**: co zrobione i co dalej opisujemy w opisie PR i na grupie.

## 6. Gdzie czego szukać

| czego szukasz | gdzie |
|---|---|
| wymagania kursu | karta projektu (PDF od prowadzącego) |
| jak działa Etap 1 | `etap1/README.md`, `etap1/docs/opis_etap1.md` |
| jak działa Etap 2 | `etap2/README.md`, `etap2/docs/opis_etap2.md` |
| maszyna stanów misji | `etap2/mission_runner.py` (stany CONNECT → … → LANDED) |
| budowa misji (start, spirala, zrzut, lądowanie) | `etap2/mission_builder.py` |
| failsafe Etapu 2 | `etap2/failsafe.py`, `etap2/docs/opis_etap2.md` rozdz. 6 |
| dane wejściowe misji | `etap2/mission_input.yaml` (jedyny plik zmieniany dla nowych danych) |
| parametry | `etap1/config.yaml`, `etap2/config.yaml`, `etap2/sitl/plane_params.parm` |
| wyniki lotów | `etap2/results/SCENARIOS.md`, `etap2/runs/` |
