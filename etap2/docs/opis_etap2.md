# Etap 2 — opis rozwiązania: misja stałopłata w ArduPilot SITL

Autopilot: **ArduPlane V4.8.0-dev (git 5b556d3f)** w SITL (model `plane`). Program misji: Python 3.10, pymavlink 2.4.50.
Wszystkie liczby w rozdziale [Wyniki](#9-wyniki-lotów-sitl) pochodzą z plików w `etap2/runs/`.

## 1. Architektura i przepływ danych

```mermaid
flowchart LR
  IN[mission_input.yaml<br/>pas, strefa, cele, punkty zapasowe] --> W[world.py<br/>walidacja, układ lokalny,<br/>pas, teren NMT]
  CFG[config.yaml] --> W
  W --> MB[mission_builder.py<br/>start, Dubins, spirala,<br/>przelot zrzutowy, lądowanie]
  E1[etap1.src: search_planner,<br/>drop_planner, ballistics,<br/>geo, logger, viz] --> MB
  MB -->|misja v1 / v2| RUN[mission_runner.py<br/>maszyna stanów]
  RUN <-->|MAVLink UDP 14551<br/>SERIAL1| AP[ArduPlane SITL]
  AP -->|TCP 5760| MP[MAVProxy] -->|UDP 14550| QGC[QGroundControl / mapa]
  RUN --> LNK[mavlink_link.py<br/>ACK, ponowienia, upload/odczyt]
  RUN --> DM[drop_monitor.py<br/>SERVO_OUTPUT_RAW + balistyka]
  RUN --> FS[failsafe.py<br/>bateria]
  RUN --> LOG[runs/&lt;przebieg&gt;: etap2.log, events.jsonl,<br/>track.csv, mission_vN, autopilot/*.BIN, mav.tlog]
  LOG --> REP[report.py: report.md,<br/>map.html, profile.png]
  SL[sitl_launch.py / start_sitl.sh] -->|--custom-location home, kurs<br/>plane_params.parm| AP
```

| moduł | rola |
|---|---|
| `e1.py` | most do kodu Etapu 1 (`etap1.src.*` jako pakiet; bez kopiowania) |
| `world.py`, `geometry.py` | wczytanie i walidacja wejścia, układ lokalny (LocalFrame z Etapu 1, środek: średnia narożników pasa), pas (środek geometryczny, oś dłuższego boku, progi), teren NMT GUGiK (Terrain z Etapu 1, cache na siatkę), korekta wysokości względnej |
| `mission_builder.py` | budowa misji, decyzje (zwrot startu i pierwszego pasa spirali, kierunek przelotu zrzutowego, kierunek lądowania), zapis `.waypoints`/`.md`/`.json`, podmiana ogona |
| `mavlink_link.py` | łącze MAVLink: HEARTBEAT, strumienie (`SET_MESSAGE_INTERVAL`), `COMMAND_LONG` z `COMMAND_ACK` i ponowieniem, parametry, protokół misji (upload z ponawianiem, odczyt i porównanie), telemetria |
| `mission_runner.py` | maszyna stanów z limitami czasu, kluczowe momenty, failsafe, kopiowanie logów autopilota |
| `drop_monitor.py` | wykrycie zwolnienia (zmiana wyjścia serwa), stan samolotu w chwili zwolnienia, przewidywany punkt uderzenia (balistyka Etapu 1) |
| `failsafe.py` | monitor baterii programu (druga warstwa obok `BATT_*` autopilota) |
| `tracklog.py` | `track.csv` (2 Hz) i `events.jsonl` (flush po każdym zdarzeniu) |
| `report.py`, `scenarios_table.py` | raport po locie, mapa (wspólna legenda z Etapu 1), tabela scenariuszy |
| `sitl_launch.py` | home i kurs z `mission_input.yaml` → `sim_vehicle.py --custom-location ... --add-param-file ...` |

Program łączy się z autopilotem **osobnym portem SITL (SERIAL1 → UDP 14551)**, a nie przez MAVProxy. Dzięki temu
strumienie danych programu nie kolidują ze strumieniami MAVProxy, a awaria MAVProxy lub QGC nie przerywa łącza
programu. Odpowiada to komputerowi pokładowemu (Jetson) podłączonemu do drugiego portu telemetrii Pixhawka.

## 2. Maszyna stanów (`mission_runner.py`)

```
CONNECT → PREFLIGHT → UPLOAD → ARM → TAKEOFF → TRANSIT → SEARCH → DROP_UPDATE → DROP_PASS → LANDING → LANDED
                         (każdy stan lotu) ── failsafe ──→ ABORT_RTL_LAND → (jak LANDING) → LANDED
           (błąd przed startem / nieodwracalny) ──→ FAILED
```

| stan | wejście | wyjście | limit czasu |
|---|---|---|---|
| CONNECT | plan zbudowany, wejście poprawne | HEARTBEAT autopilota typu FIXED_WING | 60 s |
| PREFLIGHT | — | strumienie, `AUTOPILOT_VERSION`, fix GPS 3D, EKF (flagi 0x37), brak sekwencji lądowania z poprzedniego lotu (rozdz. 2.1), samolot w środku pasa (≤ 10 m) i odchylenie = kurs startu (≤ 10°) (w SITL dopuszczalny start z miejsca postoju, 2.1), `persist_params` zapisane do EEPROM, parametry kluczowe zgodne, zaczepy zamknięte | 180 s |
| UPLOAD | — | misja v1 wgrana (`MISSION_COUNT`/`MISSION_REQUEST_INT`/`MISSION_ITEM_INT`/`MISSION_ACK`, 3 ponowienia) **i odczytana z autopilota zgodnie z planem** | 2 s/element |
| ARM | — | tryb AUTO (`DO_SET_MODE` + HEARTBEAT), uzbrojenie (`COMPONENT_ARM_DISARM` + HEARTBEAT) | 60 s |
| TAKEOFF | uzbrojony w AUTO | wysokość ≥ 10 m i prędkość ≥ 10 m/s; pomiar kursu rozbiegu; `NAV_TAKEOFF` zakończony | 120 s* |
| TRANSIT | — | pierwszy punkt spirali bieżący; moment „wejście do strefy” | 300 s* |
| SEARCH | — | bieżący = przedostatni punkt spirali | 900 s* |
| DROP_UPDATE | — | v2 policzona, wgrana i zweryfikowana (albo decyzja failsafe: zostaje v1); bieżący ≥ początek ogona | 20 s liczenia, 900 s* |
| DROP_PASS | — | bieżący ≥ `DO_LAND_START`; zapasowe zwolnienie komendą, gdy wyjście serwa się nie zmieniło | 400 s* |
| LANDING | — | przyziemienie (wysokość < 0,5 m), zatrzymanie (V < 0,5 m/s przez 1 s i `landed_state` = ON_GROUND), rozbrojenie (HEARTBEAT), punkt w wielokącie pasa | 600 + 60 s* |

\* czas autopilota (`time_boot_ms`), niezależny od `--speedup`; komunikacja ma limity w czasie rzeczywistym.
Każde przejście trafia do logu (poziom INFO) z przyczyną i pełnym stanem samolotu oraz do `events.jsonl`.

### 2.1. Kolejny lot na tym samym autopilocie (bez restartu)

Po udanym locie ArduPlane 4.8 zostaje w sekwencji lądowania: bieżącym elementem misji jest `NAV_LAND`, a flaga
`AP_Mission::_flags.in_landing_sequence` pozostaje ustawiona. Uzbrojenie jest wtedy zablokowane
(`ArduPlane/AP_Arming_Plane.cpp:125-129`: „PreArm: In landing sequence”, gdy flaga jest ustawiona
i `!starts_with_takeoff_cmd()`). `AP_Mission::starts_with_takeoff_cmd()` (`AP_Mission.cpp:257-264`) sprawdza
**bieżący** element nawigacyjny, a nie pierwszy element misji, więc samo wgranie nowej misji blokady nie zdejmuje.
PREFLIGHT (`mission_runner.py`, `_clear_landing_sequence`, `_start_where_stopped`) obsługuje cztery skutki
poprzedniego lotu:

| skutek poprzedniego lotu | wykrycie | decyzja (log WARNING + zdarzenie `preflight_fix`) | źródło w ArduPilocie |
|---|---|---|---|
| sekwencja lądowania | `MAV_CMD_RUN_PREARM_CHECKS` i nasłuch STATUSTEXT przez `preflight.prearm_wait_s` (2 s) | `MAV_CMD_DO_SET_MISSION_CURRENT 1`, potem kontrola `MISSION_CURRENT` = 1 i ponowny pre-arm bez komunikatu; po wgraniu v1 jeszcze raz `DO_SET_MISSION_CURRENT 1`, bo poprzedni element 1 pochodził ze starej misji | `AP_Mission::set_current_cmd()` czyści flagę (`AP_Mission.cpp:663-667`) |
| `AIRSPEED_CRUISE` 22 m/s zamiast 14 m/s | odczyt parametru | w każdym PREFLIGHT zapis `preflight.persist_params` (`AIRSPEED_CRUISE`, `TRIM_THROTTLE`) do EEPROM | `AP_Landing_Slope.cpp:130-137`: po zwolnieniu poniżej 3 m/s `airspeed_cruise.load()` i `throttle_cruise.load()`. Wartość z pliku `--defaults` nie jest zapisana w EEPROM, więc wraca wartość domyślna modelu SITL (`models/plane.parm`: 22 m/s, 50%) |
| `SIM_BATT_VOLTAGE` 10,3 V po teście baterii | odczyt parametru (tylko SITL) | przywrócenie `sitl_tests.battery_nominal_volt` (12,6 V) | — |
| samolot ok. 40 m za progiem, kursem lądowania | pozycja i odchylenie wobec środka pasa i kursu startu | tylko SITL: start z miejsca postoju (niżej); poza SITL stan FAILED | home ustawiany przy uzbrojeniu (`Plane::update_home`) |

Odrzucone rozwiązania:
- **zmiana trybu na nieautomatyczny:** przy rozbrojonym samolocie na ziemi `ArduPlane/mode.cpp:141-146` wywołuje
  `mission.reset()` („In landing sequence: mission reset”). To także zdejmuje blokadę, ale wymaga przejścia przez
  tryb ręczny, a program przełącza tryby dopiero w ARM. `DO_SET_MISSION_CURRENT` działa bez zmiany trybu, od razu
  ustawia `NAV_TAKEOFF` jako bieżący element, a skutek widać w `MISSION_CURRENT`;
- **restart autopilota** (`MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN`, po którym SITL wraca do `--home` w środku pasa):
  sprawdzony w `runs/20261203_224435_ponowny_lot_2`, zakończonym porażką LINK. Według `mav.tlog` MAVProxy przestał
  dostawać dane autopilota w chwili restartu (ostatni `SYSTEM_TIME` o 22:44:40,42, komenda restartu o 22:44:40,47)
  i już ich nie odzyskał. Program ma osobne łącze (SITL SERIAL1), więc nadzorował lot jeszcze przez ok. 100 s czasu
  symulacji (start, przelot, początek spirali). Potem stanęła cała symulacja: `.BIN` kończy się przy t = 134,5 s,
  a ostatnia telemetria programu ma t = 135,9 s. Zatrzymał się więc proces SITL, a nie tylko łącze programu.
  Dokładnej przyczyny nie da się ustalić z zachowanych logów, bo `sim_vehicle.log` nadpisuje kolejny start SITL.
  Obecny kod nie restartuje autopilota (na sprzęcie restart przed lotem też nie jest potrzebny);
- **przestawienie samolotu skryptem Lua (`sim:set_pose`):** EKF nie zbiegał po skoku pozycji. Ta próba nie ma
  zachowanego przebiegu, wniosek pochodzi z komentarza w `config.yaml`.

**Start z miejsca postoju: odstępstwo od karty, dopuszczalne tylko w testach.** Karta wymaga startu ze środka pasa.
Po lądowaniu samolot stoi ok. 40 m za progiem, kursem lądowania. Jeśli program działa z SITL (istnieje parametr
`SIM_SPEEDUP`), `preflight.sitl_start_where_stopped: true`, samolot stoi na pasie kursem wzdłuż osi (±10°)
i ma przed sobą ≥ `min_takeoff_run_m` (300 m) pasa, to misja v1 jest przeliczana z home w miejscu postoju,
a kierunek startu jest równy kursowi samolotu (`MissionBuilder.force_takeoff_deg`). Autopilot ustawia home
w tym samym miejscu przy uzbrojeniu, więc wysokości względne misji się zgadzają. Pokaz i scenariusze oceniane
startują po świeżym uruchomieniu SITL, w środku pasa (`run_mission.sh` bez `--no-sitl`, `run_scenarios.sh`).
Na sprzęcie samolot poza środkiem pasa jest błędem PREFLIGHT.

Test: dwa loty pod rząd na jednym procesie SITL (`--speedup 4`):

| przebieg | wynik | PREFLIGHT | pokrycie ze śladu | czas od uzbrojenia |
|---|---|---|---|---|
| `20261203_230656_ponowny_lot_1` | SUKCES | świeży SITL: brak sekwencji lądowania, start w środku pasa | 97,0% | 496 s |
| `20261203_230911_ponowny_lot_2` | SUKCES | „In landing sequence” przy bieżącym elemencie 102 → `DO_SET_MISSION_CURRENT 1` → pre-arm bez blokady; start 554 m od środka pasa kursem 106,1°, przed samolotem 1148 m pasa | 97,4% | 498 s |

Wcześniejsze próby: `224220` i `224435` (restart autopilota, porażka LINK opisana wyżej) oraz `225956` i `230211`
(drugi lot zatrzymany w PREFLIGHT przez `AIRSPEED_CRUISE=22.0`; stąd `persist_params`).

## 3. Struktura misji i uzasadnienie

Ramka `MAV_FRAME_GLOBAL_RELATIVE_ALT` (względem home = środek pasa, wysokość MSL z NMT). Wysokość względna punktu =
50 m + (teren NMT w punkcie − teren home), gdy różnica przekracza 1 m, co daje 50 m AGL nad strefą i celami.

1. **Start:** `NAV_TAKEOFF` (pochylenie min. 15°, do 25 m) i **punkt wznoszenia** na przedłużeniu osi pasa 450 m od
   środka pasa. Samolot wznosi się na prostej do 50 m i nie skręca nisko. Zwrot startu: przy wietrze ≥ 3 m/s pod
   wiatr, inaczej krótszy przelot od punktu wznoszenia do początku spirali (dojście Dubinsa). Oba zwroty są
   obsługiwane (test `test_both_takeoff_directions`).
2. **Przelot do strefy:** najkrótsza ścieżka Dubinsa, punkty co ~25 m na łukach (funkcje `dubins_shortest` i
   `mission_points` z Etapu 1). Łuki planowane są przy 25° (R = 42,9 m), czyli z rezerwą 5° do limitu autopilota
   30°. Przy planowaniu na samej granicy (30°, R_min = 34,6 m z pierwotnych założeń) L1 nie miał rezerwy na korekty
   (rozdz. 9.1).
3. **Przeszukiwanie:** spirala racetrack od środka strefy (`search_planner` z Etapu 1). Kadr AR0234 przy 50 m AGL
   to 36,0 × 22,5 m, rozstaw pasów 18 m (nakładanie 20%), zdjęcia co 14,4 m (nakładanie 60%). `DO_SET_CAM_TRIGG_DIST`
   włącza wyzwalanie po pierwszym punkcie spirali i wyłącza je po ostatnim. Zwrot pierwszego pasa wybiera program
   (krótszy przelot). Każdy pas zaczyna się 60 m przed strefą i kończy 35 m za nią. Dzięki temu samolot kończy wyjście
   z pętli przed strefą. Skrajne pasy są przesunięte tak, że kadr wychodzi 5 m poza długą krawędź (rozdz. 9.4).
4. **Przelot zrzutowy:** `DO_CHANGE_SPEED` (prędkość zrzutu względem powietrza z wiatrem), dojście Dubinsa z
   planowanego końca spirali, E → D1 [`DO_SET_SERVO` ładunek 1] → D2 [`DO_SET_SERVO` ładunek 2] → X na jednej prostej.
   Kolejność celów, kurs, punkty D1/D2 (balistyka z oporem i wiatrem, opóźnienie mechanizmu 0,2 s) i punkty
   zapasowe pochodzą z `drop_planner` Etapu 1.
5. **Lądowanie:** `DO_CHANGE_SPEED` (przelotowa), dolot Dubinsa do osi pasa, `DO_LAND_START`, A1 (wyrównanie 150 m),
   A2 (początek ścieżki 6° na 30 m, czyli 285 m przed przyziemieniem), `NAV_LAND` na osi 30 m za progiem. Program
   sprawdza, czy przyziemienie i dobieg mieszczą się na pasie, i loguje zapas (za krótki pas = błąd przed startem).
   Kierunek wzdłuż dłuższego boku: przy wietrze ≥ 3 m/s pod wiatr, inaczej krótszy dolot od X.

**Misja startowa (v1) ma już bezpieczny ogon:** zrzut na punkty zapasowe i lądowanie. Przed końcem przeszukiwania
(na przedostatnim punkcie spirali) program liczy przelot zrzutowy na cele z `mission_input.yaml` z **planowanej**
pozycji i kursu końca spirali (prefiks misji jest identyczny), wgrywa misję v2 i odczytuje ją do weryfikacji.
Podmiana w locie jest bezpieczna, bo ArduPilot trzyma aktywną komendę NAV w pamięci, a kolejne elementy czyta z
pamięci misji (`AP_Mission::update`, `MissionItemProtocol_Waypoints`), więc bieżący numer elementu pozostaje ważny.
Dlaczego nie pętla oczekiwania (`LOITER`) na wynik programu:
- misja w autopilocie jest w każdej chwili kompletna: awaria, zawieszenie lub odłączenie programu nie zostawia
  samolotu bez planu ani ładunków niezrzuconych (karta 4.1);
- nie ma straty czasu i energii na krążenie, a decyzja zapada w trakcie przeszukiwania;
- limit czasu jest naturalny: jeśli v2 nie zostanie wgrana i zweryfikowana przed końcem spirali (albo do końca
  zostało mniej niż 6 s lotu), zostaje v1. Ta decyzja failsafe trafia do logu z przyczyną.

## 4. Wyzwalanie zrzutu i jego błąd

- Komendy DO stojące za NAV wykonują się w chwili **osiągnięcia** tej komendy NAV, więc `DO_SET_SERVO` zaraz po D1
  zwalnia ładunek w D1.
- Osiągnięcie punktu (`Plane::verify_nav_wp`): odległość ≤ promień akceptacji albo przecięcie prostej prostopadłej
  do toru w punkcie. **Różnica względem pierwotnego założenia** (duży domyślny promień, ok. 90 m): w ArduPlane 4.8
  `WP_RADIUS` = 50 m, a param2 = 0 nie oznacza „użyj WP_RADIUS”, tylko `WP_RADIUS × |kąt następnego zakrętu|/90°`.
  Dla E, D1, D2, X na jednej prostej (test jednostkowy) daje to 0 m, więc decyduje wyłącznie przecięcie
  prostopadłej. Jawny promień ≥ 1 m (najmniejsza wartość całkowita) okazał się gorszy: w locie `lot4_misja` tor
  przeszedł 0,58 m od D2, autopilot uznał punkt za osiągnięty w promieniu 1 m i ładunek zwolnił 1,24 m za wcześnie.
  Dlatego D1/D2 mają param2 = 0 (`drop.accept_radius_m`).
- `mission.update()` działa w zadaniu `navigate` z częstotliwością 10 Hz (`ArduPlane/Plane.cpp`), więc zwolnienie
  następuje 0–100 ms po przecięciu linii (średnio 50 ms = 0,7 m przy 14 m/s). Kompensacja: D1/D2 w misji przesunięte
  o V·0,05 s do tyłu (`drop.update_delay_comp_s`); zostaje błąd ±0,35 m (rozkład jednostajny).
- Wyjścia ładunku: SERVO6 i SERVO7 z `SERVOn_FUNCTION = 0`, bo `AP_ServoRelayEvents::do_set_servo` odrzuca kanały z
  inną funkcją („Channel in use”). Zamknięte 1100 µs (ustawiane w PREFLIGHT), otwarte 1900 µs.
- Pomiar: `SERVO_OUTPUT_RAW` 25 Hz (ArduPlane odrzuca > 40 Hz), chwila zwolnienia = środek przedziału między
  próbkami, pozycja z interpolacji `GLOBAL_POSITION_INT` (10 Hz) po czasie autopilota. Przewidywany punkt uderzenia
  liczony jest modelem z Etapu 1 z rzeczywistej prędkości nad ziemią, kursu i wysokości nad terenem (NMT).

## 5. Parametry SITL

Pełna lista z uzasadnieniem: `sitl/plane_params.parm`. Nazwy sprawdzono w działającym SITL (np. `AIRSPEED_CRUISE`,
`ROLL_LIMIT_DEG`, `LAND_PITCH_DEG`); program sprawdza kluczowe wartości w PREFLIGHT. Najważniejsze grupy:

| grupa | wartości | dlaczego |
|---|---|---|
| prędkości | `AIRSPEED_CRUISE 14`, `MIN 12`, `MAX 20`, `TECS_LAND_ARSPD 12`, `TRIM_THROTTLE 35` | karta: 12–20 m/s, nominalnie 14 |
| nawigacja | `ROLL_LIMIT_DEG 30`, `NAVL1_PERIOD 12`, `NAVL1_DAMPING 0.85`, `WP_RADIUS 15`, `WP_LOITER_RAD 40` | ciaśniejsze śledzenie łuków co 25 m (przy `WP_RADIUS 50` autopilot ścinałby zakręty); tłumienie L1 0,85 zamiast 0,75 zmniejsza przeregulowanie po wyjściu z pętli (rozdz. 9.4) |
| start | `TKOFF_OPTIONS 1`, `TKOFF_THR_MAX 70`, `TKOFF_THR_MIN 40`, `TKOFF_ROTATE_SPD 11`, `TKOFF_LVL_ALT 10` | rozbieg wzdłuż osi, prędkość po oderwaniu ≤ 20 m/s (rozdz. 9.1) |
| lądowanie | `LAND_FLARE_ALT 3`, `LAND_FLARE_SEC 2`, `LAND_PF_ALT 10`, `LAND_DISARMDELAY 3`, `RTL_AUTOLAND 2` | wyrównanie, automatyczne rozbrojenie (warunek LANDED), RTL prowadzi do sekwencji `DO_LAND_START` |
| zrzut | `SERVO6/7_FUNCTION 0`, `SERVO6/7_TRIM 1100` | wymaganie `do_set_servo`; zaczepy zamknięte |
| kamera | `CAM1_TYPE 1`, `SERVO8_FUNCTION 10`, `CAM_MAX_ROLL 10` | wyzwalanie z misji, bez kadrów ukośnych |
| bateria | `BATT_LOW_VOLT 10.5`, `BATT_LOW_TIMER 10`, `BATT_FS_LOW_ACT 2`, `BATT_CRT_VOLT 10.0`, `BATT_FS_CRT_ACT 2` | warstwa autopilota failsafe (karta 4.2) |
| łącze | `FS_GCS_ENABL 0`, SERIAL1 → UDP 14551 | misja jest zawsze kompletna, więc utrata łącza z programem nie przerywa lotu |
| świat SITL | `SIM_TERRAIN 1`, `TERRAIN_ENABLE 1`, `TERRAIN_SPACING 25`, `TERRAIN_OPTIONS 1`, baza `terrain/N52E016.DAT` z NMT | ziemia symulatora = teren programu (pas ma spadek 0,7%), bez SRTM |
| wiatr | `SIM_WIND_SPD 0` (wiatr z `config.yaml` dopisuje launcher) | testy bez wiatru (ograniczenia, rozdz. 8) |

## 6. Failsafe

| sytuacja | wykrycie | decyzja | uzasadnienie |
|---|---|---|---|
| niski poziom baterii, warstwa programu | `SYS_STATUS.voltage_battery` < 10,8 V nieprzerwanie przez 2 s (czas autopilota) | `MAV_CMD_DO_LAND_START` (skok do sekwencji lądowania + AUTO); przy odrzuceniu tryb RTL (`RTL_AUTOLAND=2`) | karta 4.2: przerwanie, powrót nad pas, lądowanie; próg wyższy niż w autopilocie, więc program reaguje pierwszy |
| niski poziom baterii, warstwa autopilota | `BATT_LOW_VOLT` 10,5 V przez `BATT_LOW_TIMER` 10 s | `BATT_FS_LOW_ACT=2` (Land: skok do `DO_LAND_START`) | działa także bez programu |
| utrata łącza z autopilotem / zawieszenie programu | brak HEARTBEAT > 3 s | log WARNING, ponowne otwieranie gniazda co 2 s; po 300 s koniec programu | misja w autopilocie jest kompletna (bezpieczny ogon), `FS_GCS_ENABL=0`, więc samolot kończy misję sam |
| nieudana podmiana ogona | wyjątek planu, upload lub weryfikacja nieudana, za mało czasu | zostaje v1 (zrzut na punkty zapasowe); przy niezgodności misji ponowny upload v1 | karta 4.1: ładunki zawsze zrzucone w strefie |
| brak zmiany wyjścia serwa po minięciu D | `MISSION_CURRENT` > element zwolnienia + 1 bez wykrytego zwolnienia | `DO_SET_SERVO` komendą programu | karta 4.1 |
| odrzucona komenda / limit czasu | `COMMAND_ACK` ≠ ACCEPTED, brak odpowiedzi | ponowienie (3×), WARNING/ERROR z przyczyną | — |

Wyniki testów w SITL (kod z 03.12, przed poprawkami z rozdz. 2.1 i 9.4; `runs/20261203_1924*` i `runs/20261203_192611_lacze_utrata`):

| test | przebieg | wynik |
|---|---|---|
| bateria, warstwa programu | `--inject-battery-fail-s 40`: `SIM_BATT_VOLTAGE` = 10,3 V po 40 s przeszukiwania | 10,27 V < 10,8 V przez 2,0 s, decyzja przy t = 132,1 s, `MAV_CMD_DO_LAND_START` → ACCEPTED, przyziemienie na pasie 66,1 s po decyzji (13,2 m za progiem), rozbrojenie; kod 2 |
| bateria, sama warstwa autopilota | j.w. + `--no-program-battery` | „Battery 1 is low 10.26V” po `BATT_LOW_TIMER`, autopilot przeskoczył do sekwencji lądowania przy t = 140,1 s (8 s później niż program), program wykrył przeskok i nadzorował lądowanie: przyziemienie 79,4 s po decyzji, 12,9 m za progiem, rozbrojenie; kod 2 |
| utrata łącza | `--inject-link-loss 230 16`: gniazdo programu zamknięte na 16 s przed końcem przeszukiwania | wykrycie po 3,0 s, ponowne łączenie co 2 s, łącze odzyskane po 14,6 s. Autopilot w tym czasie sam zakończył spiralę i wszedł w ogon v1, a program podjął decyzję „FAILSAFE: zostaje ogon zapasowy v1” (do końca przeszukiwania 0 s). Oba zwolnienia na punktach zapasowych (+0,75/−0,28 i −0,59/+0,29 m, przewidywane trafienia 1,23 i 0,18 m), lądowanie na pasie; kod 0 |

## 7. Odtworzenie przebiegu misji z logów (przykład)

Przebieg `runs/20261203_191718_01_dane_wejsciowe` (scenariusz 01). Każdy krok korzysta z innego pliku, a wyniki
muszą się zgadzać.

**1. Fazy i decyzje z logu programu** (`etap2.log`, czas UTC | czas od startu | moduł | poziom | treść):
```
grep "STAN:" etap2.log
... t=22.3  PREFLIGHT -> UPLOAD   (nawigacja gotowa, parametry zgodne, zaczepy zamknięte)
... t=26.6  UPLOAD -> ARM         (misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy))
... t=27.0  ARM -> TAKEOFF
... t=35.6  TAKEOFF -> TRANSIT
... t=89.6  TRANSIT -> SEARCH     (początek spirali (punkt 13))
... t=348.6 SEARCH -> DROP_UPDATE (bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca))
... t=373.1 DROP_UPDATE -> DROP_PASS (ogon misji v2)
... t=477.6 DROP_PASS -> LANDING  (DO_LAND_START, punkt 99)
... t=523.0 LANDING -> LANDED     (przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone)
grep -E "DECYZJA|Weryfikacja misji|FAILSAFE" etap2.log    # decyzje (start, przelot, lądowanie, podmiana ogona)
```
`t` to czas autopilota (`time_boot_ms`), wspólny z logiem `.BIN`.

**2. Co było w misji:** `mission_v2.md` (wersja wykonana) zawiera m.in. wiersze
`81 NAV_WAYPOINT … D1: punkt zwolnienia ładunku 1 na namiot` i `82 DO_SET_SERVO 6 1900 … ZWOLNIENIE ładunku 1`.
Wersja startowa (`mission_v1.md`) ma inny ogon (punkty zapasowe), a prefiks 0–75 jest identyczny.

**3. Zwolnienie według programu** (`grep "ZRZUT 1 (tent)" etap2.log` albo `events.jsonl`, rekord `release`):
`t=402.235 s, 52.2387670,16.2336570, 50.76 m AGL (NMT), kurs nad ziemią 102.8 deg, V 14.14 m/s, przechylenie -0.7;
vs D1: -0.51 m wzdłuż / -0.30 m w poprzek; przewidywane uderzenie 0.74 m od celu`.

**4. To samo z logu autopilota** (`python -m etap2.bin_analysis runs/…`, komunikaty MSG i wyjścia RCOU z `.BIN`):
```
391.235 Passed waypoint #80 dist 15m        # E: wejście na prostą zrzutową
402.235 Passed waypoint #81 dist 0m         # D1 osiągnięty przecięciem prostopadłej (param2 = 0)
402.235 Mission: 82 SetServo                # DO_SET_SERVO wykonane w tej samej chwili
RCOU C6: 1100 -> 1900 us przy t = 402.255 s (okno 40 ms) -> POS: -0.23 m wzdłuż / -0.30 m w poprzek D1
409.935 Passed waypoint #83 dist 1m / Mission: 84 SetServo   # D2
```
Program (−0,51 m) i RCOU (−0,23 m) różnią się o mniej niż okno próbkowania (40 ms = 0,56 m).

**5. Lądowanie:** w `.BIN` komunikaty `Flare 3.0m …`, `SIM Hit ground` (przyziemienie 13,0 m za progiem, 0,03 m od
osi), `Auto disarmed`; w logu programu odpowiadające im momenty `MOMENT [przyziemienie]`, `[zatrzymanie na ziemi]`
i `[rozbrojenie]` z pełnym stanem samolotu.

**6. Ślad i mapa:** `track.csv` (2 Hz, stan i faza programu w każdym wierszu), pełny ślad z `.BIN` (POS ~10 Hz),
`map.html` (plan, ślad, punkty zwolnień, przewidywane uderzenia, przyziemienie) i `profile.png`. Raport można
odtworzyć z samych plików przebiegu: `python -m etap2.report runs/<przebieg>`.

Tak samo odtwarza się przebieg nieudany: log programu jest zapisywany na bieżąco (flush przy WARNING/ERROR,
fsync przy ERROR), `events.jsonl` po każdym zdarzeniu, a `.BIN` niezależnie zapisuje autopilot.

## 8. Ograniczenia

- **Świat SITL:** teren symulatora pochodzi z NMT (pliki `.DAT` generowane z siatki programu, kwantyzacja 1 m,
  zgodność z NMT w punktach kontrolnych ≤ 0,4 m). Model fizyczny `plane` to typowy model SITL, a nie konkretny
  płatowiec. Nadmiar mocy ograniczono parametrami startu, a dobieg (ok. 25 m) i przyziemienie (ok. 15 m przed
  NAV_LAND) zmierzono na tym modelu, więc dla prawdziwego samolotu trzeba je zmierzyć od nowa.
- **Bez wiatru w testach:** scenariusze lecą przy `SIM_WIND_SPD 0`. Wiatr jest obsłużony w planowaniu (kierunek
  startu i lądowania, znoszenie w przelocie zrzutowym, wiatr z `WIND` autopilota w modelu ładunku), ale nie został
  sprawdzony w SITL.
- **Model ładunku** zakłada lot poziomy w chwili zwolnienia (prędkość pionowa jest logowana, ale nie wchodzi do
  modelu Etapu 1) i stały współczynnik oporu. Przewidywany punkt uderzenia to wynik modelu, a nie pomiar.
- **Rozdzielczość zwolnienia:** `mission.update()` 10 Hz (±0,7 m przy 14 m/s po kompensacji średniego opóźnienia),
  pomiar `SERVO_OUTPUT_RAW` 25 Hz, kontrola RCOU w `.BIN`.
- **Przeszukiwanie:** w ciasnych pętlach spirali (odstęp pasów 18 m < 2R) samolot odchyla się od łuków o kilkadziesiąt
  metrów, a przechylenie jest na limicie 30° przez 44–56% czasu pętli. Pokrycie nie traci na tym tylko dlatego, że
  pętle leżą poza strefą, a prosta przed strefą (60 m) wystarcza na wyjście z pętli. Zapas jest wyznaczony bez
  wiatru; wiatr sprawdza pkt 4. Liczba pasów i zapas przy krawędzi (5 m) wynikają z luzu ostatniego odstępu dla tej
  strefy. Dla innej strefy zapas może wymagać dodatkowego pasa.
- **Pas wejściowy** pochodzi z OSM i ortofotomapy, a namiot z Etapu 1 (`results/pas_osm/README.md`). Program nie
  zależy od tego źródła: wystarczy podmienić `mission_input.yaml`, ale pierwsze uruchomienie dla nowego obszaru
  pobiera NMT (kilka minut).
- **Utrata łącza:** mechanizm (wykrycie, ponowne łączenie, misja kontynuowana przez autopilota) jest gotowy, a jego
  pełne testy przewidziano na Etap 3.
- **Kolejny lot na tym samym SITL** startuje z miejsca postoju po lądowaniu, a nie ze środka pasa
  (`preflight.sitl_start_where_stopped`, rozdz. 2.1). To odstępstwo od karty jest dopuszczalne tylko w testach.
  Przebiegi oceniane startują po świeżym uruchomieniu SITL, w środku pasa.

## 9. Wyniki lotów SITL

### 9.1. Loty testowe i strojenie (`runs/*lot1..lot8*`)

Każda zmiana parametrów wynika z pomiaru w poprzednim locie (log programu i `.BIN`).
Przyziemienie podano według komunikatu SITL „Hit ground” i POS z `.BIN`.

| lot | misja | wynik | obserwacja | zmiana |
|---|---|---|---|---|
| lot1_krag | start, krąg, lądowanie | PORAŻKA | przyziemienie 31 m **przed** progiem: SITL miał płaski teren (`SIM_TERRAIN 0`), a punkt NAV_LAND według NMT leży 5,2 m niżej niż home (pas ma spadek 0,7%), więc samolot uderzył w ziemię 5 m nad celem i wyrównał dopiero po przyziemieniu | baza terenu SITL z NMT (`sitl_terrain.py`), `SIM_TERRAIN 1` |
| lot2_krag_teren | j.w. | PORAŻKA (błąd programu) | według `.BIN` lądowanie poprawne (15,8 m za progiem, dobieg 24,9 m), ale program wykrywał przyziemienie jako wysokość względem home < 0,5 m, co na pochyłym pasie zachodzi 5,6 m nad ziemią | przyziemienie = AGL (NMT) < 0,8 m i brak opadania |
| lot3_krag | j.w. | SUKCES | przyziemienie 13,7 m za progiem, 0,17 m od osi, dobieg 25,3 m | dobieg w konfiguracji: 40 m od NAV_LAND (zmierzono +9…11 m) |
| lot4_misja | pełna | SUKCES, ale przewidywany błąd zrzutu 1 = 5,87 m > 5 m | zrzut 1 przy przechyleniu +10,5° i kursie 5,4° od planu (prosta przed D1 tylko 80 m); zrzut 2 −1,24 m (promień akceptacji 1 m); na spirali przechylenie na limicie 30° przez 27% czasu, odchylenie do 57 m, pokrycie ze śladu 88,7% | planowanie łuków przy 25° (R 42,9 m), prosta przed D1 150 m, param2 D1/D2 = 0 |
| lot5_misja | pełna | **SUKCES**, kryteria spełnione | zrzuty +0,36/−0,26 m i +0,13/+0,29 m, przewidywane trafienia 1,04 i 0,61 m, pokrycie ze śladu 93,4%, spirala średnio 7,2 m od planu | — |
| lot6–8_krag_start | start, krąg, lądowanie | SUKCES | prędkość po oderwaniu 26,5 → 24,6 → 20,5 → **19,6 m/s** | ciąg na starcie z TECS (`TKOFF_OPTIONS 1`), `TKOFF_THR_MAX` 100 → 70%, pochylenie startu 15° |
| scenariusze (1. seria) | pełna ×5 | wszystkie kryteria | pokrycie ze śladu 92,5%: luki 20–26% w skrajnych 20 m strefy (wejście w strefę w przechyleniu po zakręcie) | pasy przedłużone 10 → 35 m poza strefę |
| lot9_misja_margines | pełna | SUKCES | pokrycie **96,7%**, przewidywane trafienia 0,77 i 1,35 m, 496 s | — (konfiguracja końcowa) |
| lot10_misja_nakladanie30 | pełna | SUKCES | nakładanie poprzeczne 30%: 9 pasów, pokrycie 97,4%, ale przeszukiwanie 361 s (+27%) i misja 573 s (+28% trasy) | odrzucone, zostaje 20% |

### 9.2. Scenariusze (kod z 03.12, przed poprawkami pokrycia z rozdz. 9.4; `results/SCENARIOS.md`)

`run_scenarios.sh --speedup 4`: ten sam kod, różne pliki wejściowe. Kryteria są zapisane w `config.yaml` przed
lotami. Pokrycie liczone jest ze śladu `.BIN` wyłącznie przy włączonej kamerze.

| przebieg | wynik | kurs rozbiegu vs oś | pokrycie | zwolnienia: wzdłuż/w poprzek, przewidywane trafienie | przyziemienie (`.BIN`) | czas od uzbrojenia |
|---|---|---|---|---|---|---|
| 01 dane wejściowe | SUKCES | +0,01° | 96,7% | namiot −0,51/−0,30 m, 0,74 m; człowiek +0,72/+0,25 m, 1,08 m | 13,0 m za progiem, oś +0,03 m, dobieg 25,4 m | 496 s |
| 02 cele zamienione | SUKCES | +0,01° | 96,7% | człowiek −0,22/−0,29 m, 0,77 m; namiot +0,72/+0,25 m, 1,08 m | 13,0 m, +0,03 m, 25,4 m | 496 s |
| 03 cele losowe seed42 | SUKCES | +0,01° | 96,7% | namiot +0,61/−0,11 m, 1,41 m; człowiek +0,72/+0,51 m, 1,32 m | 12,9 m, +0,12 m, 25,4 m | 498 s |
| bateria (program) | przerwana, lądowanie na pasie | +0,01° | 18,3% | — (przerwane przed zrzutem) | 13,2 m, −0,09 m | 183 s |
| bateria (autopilot) | przerwana, lądowanie na pasie | +0,01° | 18,3% | — | 12,9 m, +0,06 m | 204 s |
| utrata łącza | SUKCES (ogon zapasowy v1) | +0,01° | 96,7% | pkt zapasowe: +0,75/−0,28 m, 1,23 m; −0,59/+0,29 m, 0,18 m | 12,9 m, +0,04 m | 498 s |

Wszystkie kryteria spełnione: start wzdłuż osi (±10°), dwa zwolnienia, przewidywany błąd trafienia ≤ 5 m, lądowanie
na pasie, rozbrojenie (w testach failsafe: przerwanie i lądowanie na pasie, kod 2). Scenariusze 01 i 02 to fizycznie
ten sam lot (ten sam zbiór punktów, zamienione klasy; w `.BIN` identyczne RCOU), a różnica pomiaru programu
(−0,51 i −0,22 m) to faza próbkowania 25 Hz.

### 9.3. Co działa gorzej niż zakładano

- **Pokrycie** w scenariuszach z tej tabeli: 96,7% ze śladu wobec 100% w planie. Diagnoza i poprawka (zapas przy
  krawędzi, dłuższa prosta przed strefą, tłumienie L1) w rozdz. 9.4: po poprawce 100% przy czasie przeszukiwania
  dłuższym o 4,6%. Scenariusze z poprawioną konfiguracją: pkt 8 (`results/SCENARIOS.md`).
- **Odchylenie od trasy** (scenariusz 01, łamana punktów misji): spirala średnio 6,5 m, 95% ≤ 31,9 m, maks. 44,1 m
  (pętle wewnętrzne, odstęp pasów 18 m < 2R); przelot zrzutowy średnio 2,0 m (maks. 13,5 m na początku prostej).
- **Przyziemienie** następuje ok. 17 m przed punktem NAV_LAND (model wyrównuje krótko). Plan ma 30 m zapasu za
  progiem, więc przyziemienie wypada 13 m za progiem.
- **Wiatr** nie był testowany (ograniczenia, rozdz. 8).
- **Test baterii przerywa misję bez zrzutu** (zgodnie z kartą 4.2: powrót i lądowanie). Gdyby ładunki miały zostać
  zrzucone przed powrotem, sekwencja lądowania musiałaby zaczynać się od przelotu zrzutowego.

Pierwszy lot (`lot1_krag`) i błąd wykrywania przyziemienia (`lot2_krag_teren`) opisano w 9.1.

### 9.4. Pokrycie strefy: diagnoza dziur i poprawka

Karta (Etap 2, zad. 4) wymaga pokrycia całej strefy. Przed poprawką rzeczywisty ślad pokrywał 96,7%, a plan 100%.
Kryteria ustalono w `config.yaml` przed lotami wariantów: pokrycie ze śladu ≥ 99% (`criteria.coverage_min_pct`)
i czas przeszukiwania (SEARCH + DROP_UPDATE, od pierwszego do ostatniego punktu spirali, czas autopilota) najwyżej
o 20% dłuższy niż przed poprawką, czyli 283,5 s z scenariusza 01 (`search_time_base_s`,
`search_time_increase_max_pct`).

**Metoda** (`coverage_diag.py`, wywoływany przez raport). Ślad pochodzi z `.BIN` (POS 10 Hz + ATT). Kadry liczone
są co 14,4 m drogi; środek kadru jest przesunięty o AGL·tan(przechylenie), a do pokrycia liczą się tylko kadry
z |przechyleniem| ≤ 10°. Dziura to komórka siatki 1 m bez takiego kadru. Każda dziura ma dwie etykiety:
- przyczyna: **przechylenie**, gdy pokryłby ją kadr o większym przechyleniu (samolot był nad nią, ale w zakręcie),
  albo **położenie**, gdy nie pokrywa jej żaden kadr;
- miejsce: **brzeg długi** (≤ połowa szerokości kadru od krawędzi wzdłuż pasów), **brzeg krótki** (≤ długość kadru
  od końca pasów) albo **środek**.

Odchyłka od trasy jest liczona względem ciągłej trasy planu (łuki, nie łamana punktów misji). Dopasowanie ma postęp
monotoniczny, żeby punkt nie przeskakiwał na pas 18 m obok. Wyniki: `coverage_holes.png` (mapa dziur),
`deviation_along_path.png` (odchyłka i przechylenie wzdłuż drogi lotu z zaznaczonymi pętlami), warstwa „dziury
w pokryciu” na `map.html` i sekcja w `report.md`.

**Diagnoza** (scenariusz 01, `runs/20261203_191718_01_dane_wejsciowe/coverage_holes.png` i
`deviation_along_path.png`). Dziury zajmują 951 m² z 28 798 m²:

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 554 | 0 | 554 |
| brzeg krótki (końce pasów) | 228 | 217 | 11 |
| środek strefy | 169 | 3 | 166 |

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie 30° [% czasu] | odchyłka / przechylenie na granicy strefy [m / °] |
|---|---|---|---|
| → 1 (+18 m): RLR 391° (pętla) | 19,9 / 43,2 | 45 | +13,5 / +26,7 |
| → 2 (−18 m): RLR 359° (pętla) | 18,9 / 39,3 | 44 | +10,6 / +23,5 |
| → 3 (+36 m): RLR 322° (pętla) | 19,3 / 38,8 | 45 | +6,0 / +17,0 |
| → 4 (−36 m): RLR 272° (pętla) | 17,4 / 31,4 | 48 | +3,0 / +14,4 |
| → 5 (+48,1 m): RLR 212° (pętla) | 16,9 / 27,2 | 56 | −3,5 / +7,5 |
| → 6 (−48,1 m): LSL 180° (zawrót) | 15,9 / 24,3 | 49 | −8,3 / −0,9 |

Przyczyny według danych:
1. **Skrajne pasy bez zapasu: 58% powierzchni dziur.** Planer Etapu 1 ustawiał skrajne pasy tak, że kadr sięgał
   dokładnie do długiej krawędzi. Po ostatniej pętli i zawrocie samolot wchodzi na skrajny pas przesunięty do
   środka strefy (maks. 12,9 i 13,6 m w pierwszym kadrze) i dochodzi do pasa przez ok. 150 m. Na tym odcinku przy
   krawędzi zostaje niepokryte pasmo (331 i 224 m², przyczyna: położenie).
2. **Wejście nad strefę w trakcie wychodzenia z pętli: 24% (brzeg krótki) + 18% (środek).** Prosta 35 m przed
   strefą nie wystarcza na wyjście z pętli. Na granicy strefy samolot ma jeszcze 14–27° przechylenia
   (pasy 1–4), więc pierwsze kadry nie liczą się do pokrycia. Przestrzeliwuje też pas o 3–13,5 m, a przy
   nakładaniu pasów 4,5 m zostawia szczeliny między pasami sąsiednimi.
3. **Same pętle nie są przyczyną.** Przechylenie jest na limicie przez 44–56% czasu pętli, a odchyłka sięga 43 m.
   Wymagane przechylenie dla R = 42,9 m przy 14,3 m/s to 26°, więc zapas do limitu wynosi tylko 4°. Pętle leżą jednak
   poza strefą i szkodzą wyłącznie przez spóźnione wyjście. Potwierdza to wariant B niżej: mniejsza odchyłka
   w pętlach nie poprawiła pokrycia.

**Warianty** (scenariusz 01, ten sam kod, nakładki `variants/*.yaml`; pełna tabela: `results/COVERAGE_VARIANTS.md`,
`python -m etap2.coverage_table runs/...`):

| wariant | zmiana | trasa planu [m] | pokrycie ze śladu [%] | dziury: brzeg długi / krótki / środek [m²] | czas przeszukiwania [s] (Δ) | odchyłka w pętlach śr. / maks. [m] | odchyłka nad strefą 95% / maks. [m] | |przechylenie| na granicy strefy, pasy 1–6 [°] |
|---|---|---|---|---|---|---|---|---|
| baza (scenariusz 01) | — | 3494 | 96,70 | 554 / 228 / 169 | 283,5 | 18,4 / 43,2 | 7,2 / 13,5 | 27, 24, 17, 14, 8, 1 |
| lot10 (03.12) | nakładanie poprzeczne 30% (9 pasów) | 4472 | 97,40 | 380 / 300 / 68 | 361,0 (+27,3%) | 18,0 / 42,6 | 6,9 / 14,1 | — |
| A | zapas kadru 5 m poza długą krawędzią | 3484 | 98,58 | 9 / 225 / 174 | 282,5 (−0,4%) | 18,3 / 42,3 | 6,9 / 13,3 | 27, 24, 17, 15, 2, 3 |
| A+B | + pętle przy 20° (R 54,9 m) | 3854 | 97,37 | 18 / 446 / 294 | 302,5 (+6,7%) | 13,7 / 28,1 | 7,8 / 14,3 | 19, 23, 18, 18, 2, 3 |
| A+C | + `NAVL1_DAMPING` 0,85 | 3484 | 99,41 | 0 / 163 / 7 | 281,5 (−0,7%) | 18,2 / 41,4 | 6,4 / 13,4 | 25, 21, 15, 14, 2, 1 |
| A+D | + prosta 60 m przed wejściem nad strefę | 3676 | 99,66 | 58 / 25 / 15 | 296,5 (+4,6%) | 18,7 / 44,5 | 2,5 / 5,3 | 7, 7, 7, 6, 8, 10 |
| **A+C+D** (2 loty) | A + C + D | 3676 | **100,00** | 0 / 0 / 0 | 296,5 (+4,6%) | 18,6 / 43,4 | 1,9 / 4,4 | 4, 5, 5, 5, 8, 9 |
| **konfiguracja końcowa** | `config.yaml` = A+C+D, bez nakładek | 3676 | **100,00** | 0 / 0 / 0 | 296,5 (+4,6%) | 18,6 / 43,4 | 1,9 / 4,4 | 4, 5, 5, 5, 7, 9 |

Przebiegi: `runs/20261204_070414_cov_A_krawedz5`, `..._070636_cov_AB_petle20`, `..._070900_cov_AC_l1tlum`,
`..._071118_cov_AD_wejscie60`, `..._071450_cov_ACD_1`, `..._071712_cov_ACD_2`, `..._072111_cov_konfiguracja_koncowa`,
`runs/20261203_191413_lot10_misja_nakladanie30`.
We wszystkich wariantach misja zakończyła się sukcesem z kompletem kryteriów. Błędy zwolnienia wyniosły ≤ 0,5 m od
D1/D2, a przewidywane trafienia 0,3–1,1 m. Przyziemienie (raport programu) wypadło 13,2–15,6 m przed punktem NAV_LAND (baza: 15,6 m) i ≤ 0,07 m od osi.

**Wybór: A+C+D.** Zapas przy krawędzi skraca trasę o 0,3%, bo mieści się w luzie ostatniego odstępu pasów (5,9 m).
Skrajne pasy leżą na ±53,1 m zamiast ±48,1 m, więc połączenie → pas 5 (odstęp 89,1 m > 2R = 85,7 m) jest zwykłym
zawrotem, a nie pętlą 212°. Tłumienie L1 nie zmienia trasy.
Prosta wejściowa wydłuża trasę o 5,2%, a czas przeszukiwania o 4,6% (limit 20%). Z wyników:
- **sam zapas (A)** usuwa dziury przy długiej krawędzi (554 → 9 m²), ale nie usuwa skutków spóźnionego wyjścia
  z pętli;
- **większy promień pętli (B) został odrzucony.** Odchyłka w pętlach zmalała (maks. 42 → 28 m), ale samolot dalej
  wchodził nad strefę przechylony o 18–23°. Pokrycie spadło (97,4% wobec 98,6% w A), a czas wzrósł o 6,7%. Przyczyną
  dziur jest wyjście z pętli, a nie śledzenie łuku;
- **tłumienie L1 (C)** zmniejsza przestrzelenie pasa po wyjściu z pętli i prawie usuwa szczeliny w środku
  (174 → 7 m²). Samolot nadal wchodzi nad strefę przechylony (14–25°), więc wynik 99,41% jest blisko progu;
- **dłuższa prosta wejściowa (D)** usuwa mechanizm: na granicy strefy przechylenie wynosi < 10°, a odchyłka ≤ 5,4 m;
- **A+C+D** daje 100,00% w obu lotach, z odchyłką nad strefą 95% ≤ 1,9 m.

Odrzucone bez lotu: przelot doczyszczający nad przewidywanymi dziurami. Dziury zależą od dynamiki wyjścia z pętli,
której plan nie modeluje, więc nie da się ich wskazać z planu. Wymagałby też dodatkowego dolotu, a A+C+D usuwa je
taniej. Nakładanie 30% (lot10) kosztuje +27% czasu i daje tylko 97,4%.

Zastrzeżenia: (1) bez wiatru SITL jest deterministyczny, więc dwa loty A+C+D dały identyczne liczby, a powtórka
nie sprawdza odporności. Odporność sprawdzają loty z wiatrem (pkt 4) i pozostałe scenariusze (pkt 5, 8) na tej
samej konfiguracji. (2) Zapas 5 m bez dodatkowego pasa wynika z geometrii tej strefy (luz 5,9 m); dla innej
strefy zapas może wymagać pasa więcej. Planer to loguje (liczba pasów i offsety w `mission_v1.md`).
(3) `NAVL1_DAMPING` dobrano na modelu SITL `plane`; na prawdziwym płatowcu tłumienie L1 trzeba dostroić w locie.
