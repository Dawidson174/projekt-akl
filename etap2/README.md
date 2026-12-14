# Etap 2 — misja stałopłata w ArduPilot SITL

Start z pasa → przelot → przeszukiwanie strefy (spirala z Etapu 1) → przelot zrzutowy na dwa cele (planer i balistyka
z Etapu 1, `DO_SET_SERVO`) → lądowanie na pasie, z failsafe baterii i łącza. Kod Etapu 1 jest **importowany**
(`etap1.src.*`, patrz `e1.py`), a nie kopiowany. Opis rozwiązania: [`docs/opis_etap2.md`](docs/opis_etap2.md).

## Wymagania

- macOS lub Linux, Python 3.10 (pyenv 3.10.18), ArduPilot z zbudowanym SITL ArduPlane (`~/Documents/ArduPilot`,
  `./waf configure --board sitl && ./waf plane`). Sprawdzone z **ArduPlane V4.8.0-dev (git 5b556d3f)**.
- `sim_vehicle.py` w PATH (`Tools/autotest`) oraz MAVProxy 1.8.75 w interpreterze, którego używa `sim_vehicle.py`.
- Sieć przy pierwszym uruchomieniu dla nowych danych: siatka NMT z GUGiK (cache w `data/terrain_<skrót>.json`).

## Instalacja

```bash
cd Projekt_AKL/etap2
python3.10 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd .. && etap2/.venv/bin/python -m pytest -c etap2/pytest.ini etap2/tests      # testy bez SITL
```

### Skrypty a bash 3.2 (macOS)

`#!/usr/bin/env bash` na macOS to zwykle `/bin/bash` 3.2. Skrypty (`run_mission.sh`, `run_scenarios.sh`,
`sitl/start_sitl.sh`, `pack_logs.sh`, `etap1/run_all.sh`) działają w nim przy `set -u`:
- puste tablice są rozwijane jako `${TAB[@]+"${TAB[@]}"}`, bo w bash 3.2 `"${TAB[@]}"` dla pustej tablicy daje
  `TAB[@]: unbound variable`;
- nie ma konstrukcji z bash 4+ (`declare -A`, `mapfile`/`readarray`, `${x,,}`, `|&`);
- każdy skrypt ma `--help`, a skrypty lotów także `--dry-run` (wypisują polecenia zamiast je wykonywać).

Test `tests/test_scripts.py` sprawdza to statycznie i uruchamia każdy skrypt przez `/bin/bash` z `--help`, a skrypty
lotów także z `--dry-run` i pustymi opcjami (bez SITL).

## Dane wejściowe — jedyny plik, który się zmienia

`mission_input.yaml`: 4 narożniki pasa, 4 narożniki strefy, cele (człowiek, namiot) i punkty zapasowe, w dowolnej
kolejności narożników. Podmiana celów lub pasa nie wymaga zmian w kodzie. Pozostałe parametry są w `config.yaml`
(z komentarzami), a parametry symulacji w `sitl/plane_params.parm`.
**Obecnie pas pochodzi z OSM i ortofoto, a namiot z Etapu 1**; do zastąpienia danymi od prowadzącego
(szczegóły w `results/pas_osm/README.md`).

## Uruchomienie

Jednym poleceniem (SITL w tle → misja → raport → zatrzymanie SITL):
```bash
etap2/run_mission.sh etap2/mission_input.yaml [--speedup 4] [--name nazwa]
```

Prezentacja w dwóch terminalach:
```bash
# terminal 1: SITL + MAVProxy z mapą i konsolą (home = środek pasa, kurs = wybrany zwrot startu)
etap2/sitl/start_sitl.sh --map --console
# terminal 2: program misji (łączy się z SITL przez UDP 14551, port SERIAL1)
etap2/run_mission.sh etap2/mission_input.yaml --no-sitl
```
Podgląd w QGroundControl: połączenie UDP na porcie **14550** (wyjście MAVProxy). Program ma własne łącze na
14551 (SITL SERIAL1), niezależne od MAVProxy i QGC.

Lot testowy bez zrzutu (start, krąg, lądowanie): `etap2/run_mission.sh etap2/mission_input.yaml --mission circuit`.

### Kolejny lot na tym samym SITL (bez restartu)

`run_mission.sh ... --no-sitl` można uruchomić ponownie na tym samym procesie SITL. W PREFLIGHT program:
- wykrywa `PreArm: In landing sequence` (po lądowaniu ArduPlane zostaje w sekwencji lądowania i nie da się go
  uzbroić) i wychodzi z niej komendą `MAV_CMD_DO_SET_MISSION_CURRENT 1`; decyzja trafia do logu i do zdarzenia
  `preflight_fix`;
- zapisuje do EEPROM `AIRSPEED_CRUISE` i `TRIM_THROTTLE` (`preflight.persist_params`), bo po przyziemieniu
  ArduPlane przeładowuje je z EEPROM i bez zapisu następny lot odbyłby się przy 22 m/s;
- w SITL przywraca `SIM_BATT_VOLTAGE` po teście baterii (`sitl_tests.battery_nominal_volt`).

**Odstępstwo od karty, dopuszczalne tylko w testach:** po lądowaniu samolot stoi ok. 40 m za progiem, a nie
w środku pasa. Przy `preflight.sitl_start_where_stopped: true` (działa tylko w SITL) kolejny lot startuje z miejsca
postoju, kursem wzdłuż osi, jeśli przed samolotem zostaje ≥ 300 m pasa. Misja jest wtedy przeliczana z home w tym
miejscu. **Pokaz i scenariusze oceniane startują w środku pasa, po świeżym uruchomieniu SITL**
(`run_mission.sh` bez `--no-sitl` i `run_scenarios.sh` za każdym razem uruchamiają SITL od nowa). Na sprzęcie
samolot poza środkiem pasa jest błędem PREFLIGHT.

Test: dwa loty pod rząd na jednym procesie SITL, `runs/20261203_230656_ponowny_lot_1` i
`runs/20261203_230911_ponowny_lot_2`, oba zakończone sukcesem (szczegóły: `docs/opis_etap2.md`, rozdz. 2.1).

## Wyniki i logi

Każde uruchomienie tworzy `runs/<YYYYMMDD_HHMMSS>[_nazwa]/`:

| plik | zawartość |
|---|---|
| `etap2.log` | log programu: UTC, czas od startu, moduł (`input`, `mission`, `mavlink`, `runner`, `drop`, `failsafe`, `sitl`, moduły Etapu 1), poziom |
| `events.jsonl` | zdarzenia: przejścia stanów, kluczowe momenty ze stanem samolotu, zwolnienia, decyzje failsafe |
| `track.csv` | ślad lotu z częstotliwością 2 Hz |
| `mission_vN.waypoints` / `.md` / `.json` | wgrane wersje misji (QGC WPL 110 i tabela z opisem roli elementów) |
| `autopilot/*.BIN`, `autopilot/mav.tlog` | logi autopilota (dataflash) i MAVProxy |
| `report.md`, `map.html`, `profile.png` | raport po locie, mapa z legendą (z warstwą dziur w pokryciu), profil wysokości i prędkości |
| `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json` | diagnoza pokrycia z rzeczywistego śladu `.BIN`: mapa dziur (miejsce i przyczyna), odchyłka od trasy i przechylenie wzdłuż drogi lotu z zaznaczonymi pętlami |

Raport można odtworzyć poleceniem `python -m etap2.report etap2/runs/<przebieg>`.

### Warianty konfiguracji

`--overlay etap2/variants/<plik>.yaml` (można powtórzyć) nakłada zmienione klucze na `config.yaml` w SITL i w programie;
pełna użyta konfiguracja trafia do `run_meta.json`. Porównanie przebiegów: `python -m etap2.coverage_table runs/<A> runs/<B> ...`
(tabela pokrycia, czasu przeszukiwania i odchyłek; przykład: `results/COVERAGE_VARIANTS.md`).

## Scenariusze testowe

```bash
etap2/.venv/bin/python -m etap2.make_scenarios --seed 42     # scenarios/01..03 z mission_input.yaml
etap2/run_scenarios.sh --speedup 4                            # 3 scenariusze + 2 testy baterii -> results/SCENARIOS.md
```

## Wyniki (SITL, ArduPlane V4.8.0-dev, git 5b556d3f)

Pełna tabela: [`results/SCENARIOS.md`](results/SCENARIOS.md), opis i historia strojenia:
[`docs/opis_etap2.md`](docs/opis_etap2.md) (rozdz. 9). Wszystkie kryteria z `config.yaml` spełnione w 6/6 przebiegach:

- misja pełna (scenariusze 01–03): 496–498 s od uzbrojenia do rozbrojenia, kurs rozbiegu +0,01° od osi pasa,
  pokrycie strefy ze śladu 96,7% (plan 100%), zwolnienia ≤ 0,8 m od D1/D2 wzdłuż i ≤ 0,6 m w poprzek toru,
  przewidywane błędy trafienia 0,74–1,41 m, przyziemienie 12,9–13,0 m za progiem 10L (≤ 0,12 m od osi),
  dobieg 25,4 m;
- niska bateria: przerwanie misji, powrót i lądowanie na pasie, zarówno przez program (`DO_LAND_START`), jak i przez
  sam failsafe autopilota;
- utrata łącza programu: autopilot sam kończy misję (ogon zapasowy v1), a program odzyskuje łącze po 14,6 s.

Pokrycie strefy (pkt 3 poprawek, `docs/opis_etap2.md`, rozdz. 9.4): w powyższych przebiegach dziury w pokryciu
leżały przy długich krawędziach (skrajne pasy bez zapasu) i przy wejściach nad strefę po pętlach (samolot jeszcze
w zakręcie). Po zmianie konfiguracji (kadr skrajnych pasów 5 m poza krawędzią, prosta 60 m przed wejściem nad
strefę, `NAVL1_DAMPING 0.85`) pokrycie ze śladu wynosi **100,00%** (kryterium ≥ 99%) przy czasie przeszukiwania
296,5 s, czyli +4,6% (limit +20%): `runs/20261204_072111_cov_konfiguracja_koncowa`, warianty w
`results/COVERAGE_VARIANTS.md`.

Logi programu, misje i raporty przebiegów są w repozytorium (`runs/`). Logi autopilota (`autopilot/*.BIN`, `mav.tlog`,
ok. 35 MB na lot) zostają w tych samych katalogach lokalnie i nie są w git.
