# Integracja Etapu 1 i 2 (karta projektu, Etap 3, zad. 1)

Kod: `etap3/` (pakiet importuje Etap 1 i 2 bez kopiowania), wpięcie w `etap2/mission_runner.py` parametrem
`targets_provider`. Uruchomienie:

```bash
etap3/run_integrated.sh --dataset zdjecia2 --speedup 4 --map --name I1
```

## 1. Architektura

```
            program misji (proces główny, etap2/mission_runner.py)                 proces wizji (spawn)
 ┌───────────────────────────────────────────────────────────────────┐       ┌──────────────────────────────┐
 │ maszyna stanów Etapu 2  ──step()──>  VisionTargets.tick()          │       │ etap3/vision_worker.py       │
 │   SEARCH:  ReplayFrameSource ── Frame ───────────────────────────────queue──> detekcja (etap1 detect.py)  │
 │            (pozycja z SITL -> zdjęcie)                             │       │ geolokalizacja (geo.py + MC) │
 │   co krok: VisionSupervisor.poll() <── VisionStatus (heartbeat) ────queue─── łączenie (fuse.py, przyrost.)│
 │                                    <── VisionResult (cele) ─────────────── │                              │
 │   DROP_UPDATE: VisionSupervisor.decide() -> TargetDecision         │       └──────────────────────────────┘
 │            -> MissionBuilder.replace_tail -> upload v2 (MAVLink)   │
 └──────────────┬────────────────────────────────────────────────────┘
                │ MAVLink UDP 14551 (program)      SITL ArduPlane; MAVProxy / QGC na UDP 14550
```

| element | plik | proces | rola |
|---|---|---|---|
| kontrakt | `etap3/contracts.py` | — | `Pose`, `Frame`, `TargetEstimate`, `VisionStatus`, `VisionResult`, `TargetDecision` |
| kamera | `etap3/camera.py` | główny | zdjęcia testowe według pozycji samolotu w SITL |
| wizja | `etap3/vision_worker.py` | osobny (`multiprocessing`, `spawn`) | detekcja, geolokalizacja, łączenie przyrostowo; heartbeat co 0,5 s |
| nadzór | `etap3/vision_supervisor.py` | główny | limity czasu, wiarygodność celów, decyzja (rozdz. „Procedury awaryjne”) |
| integracja | `etap3/integration.py` | główny | sklejenie powyższych w pętli programu misji, raport `integration.md` |
| program misji | `etap2/mission_runner.py` | główny | maszyna stanów Etapu 2; z `targets_provider` cele zrzutu z nadzoru |

**Dlaczego osobny proces wizji.** Inferencja i Monte Carlo zajmują CPU (rozdz. „Profilowanie”); w osobnym procesie
nie opóźniają pętli MAVLink (heartbeat programu, kontrola łącza, failsafe baterii). Zawieszenie albo awaria wizji
nie zatrzymuje programu misji: proces można zabić, a misja ma zawsze gotowy ogon zapasowy. `spawn` zamiast `fork`:
jednakowe zachowanie na macOS, Linuksie (Jetson) i Windows, czysty stan procesu (bez skopiowanych gniazd MAVLink).

**Kolejki.** Klatki: ograniczona kolejka (32); gdy wizja nie nadąża, klatka jest pomijana z wpisem w logu (pętla
programu misji nigdy nie czeka na wizję). Wyniki i heartbeat: kolejka zwrotna odbierana bez blokowania w każdym
kroku pętli.

**Zachowanie Etapu 2 bez zmian.** Bez `targets_provider` (domyślnie `None`) program misji liczy ogon v2 na cele
z `mission_input.yaml`, jak w Etapie 2 (`python -m etap2.mission_runner`, `etap2/run_mission.sh`). Ogon zapasowy v1
(zrzut na punkty zapasowe + lądowanie) jest wgrany od startu w obu trybach.

## 2. Zdjęcia według pozycji samolotu

Karta dopuszcza „zdjęcia testowe powiązane z pozycją samolotu”. W fazie SEARCH, co `camera.period_s` = 1 s czasu
autopilota (jak w przelotach testowych), kamera bierze pozycję samolotu z SITL i podaje najbliższe jeszcze
niepodane zdjęcie z przelotu (`zdjecia2`/`zdjecia3`), jeśli leży najdalej `camera.replay_max_dist_m` = 30 m od
samolotu (ok. 2 s lotu przy 14 m/s; kadr przy 50 m AGL ma ok. 56 × 35 m). Bez zdjęcia w pobliżu kamera nadal
„działa” (klatka bez obrazu: liczy się do nadzoru kamery, nie trafia do detekcji).

**Geolokalizacja z pozy zdjęcia, nie z SITL.** Położenie celu na zdjęciu wynika z tego, gdzie i jak była ustawiona
kamera, która je zrobiła. Gdyby przeliczać piksele z pozą samolotu SITL (inna pozycja, kurs, przechylenie), cel
„przesunąłby się” o błąd odtworzenia lotu. Dlatego proces wizji liczy współrzędne z telemetrii zdjęcia (metadane,
z korektą opóźnienia jak w Etapie 1), a poza SITL w chwili klatki i odległość zdjęcie–samolot trafiają do logu
(`KLATKA ...`, moduł `camera`) i raportu (`integration.md`, mediana i maksimum odległości).

**Każde zdjęcie raz.** Prawdziwa kamera nie zrobi dwa razy tego samego zdjęcia; wielokrotne podanie tej samej
klatki sztucznie zwiększałoby liczbę obserwacji celu i zaniżało R95.

**Ten sam wynik co Etap 1.** Proces wizji używa tego samego kodu i parametrów co Etap 1. Sprawdzenie bez SITL
(wszystkie zdjęcia przelotu po kolei): cele identyczne z `etap1/results/<przelot>/targets.json` (0,0 m, ta sama
liczba obserwacji i R95) dla `zdjecia2` i `zdjecia3`; test `test_vision_pipeline_real_photos_matches_stage1`.

## 3. Aktualizacja misji

W DROP_UPDATE (przedostatni punkt spirali, jak w Etapie 2) program misji pyta nadzór o decyzję. Nadzór czeka na
komplet wiarygodnych celów najwyżej do terminu (rozdz. „Procedury awaryjne”), a pętla programu misji w tym czasie
działa (MAVLink, failsafe baterii). `TargetDecision` ma zawsze oba cele; cele z wizji przechodzą do
`MissionBuilder.replace_tail` (źródło w misji: „cel z wizji”), brakujące uzupełnia punkt zapasowy z
`mission_input.yaml`. Dalej jak w Etapie 2: liczenie przelotu zrzutowego z wiatrem, upload v2 z weryfikacją,
a przy niepowodzeniu zostaje v1.

## 4. Logi

| plik | zawartość |
|---|---|
| `etap2.log` | log programu misji; nowe moduły: `camera` (każda klatka: zdjęcie, odległość, poza SITL i zdjęcia), `integration` (`ZDJĘCIE ...` z pełnym stanem samolotu), `supervisor` (`FAILSAFE ...`, `DECYZJA NADZORU`), `faults` (`AWARIA WSTRZYKNIĘTA`) |
| `vision.log` | log procesu wizji: `DET` (klasa, pewność, ramka, zdjęcie), `GEO` (współrzędne detekcji z niepewnością), `CEL` (cel z R95), `WYNIK WIZJI`, odrzucone klatki |
| `events.jsonl` | dodatkowo: `photo` (zdjęcie + stan samolotu), `failsafe` z `module: supervisor`, `vision_decision`, `test_injection` |
| `integration.md`, `integration.json` | klatki podane/przetworzone/odrzucone, cele z wizji vs Etap 1 vs `mission_input.yaml`, źródło celów, decyzja, kryteria |

Odtworzenie decyzji: `grep -E "ZDJĘCIE|FAILSAFE|DECYZJA" etap2.log` i `grep -E "DET|CEL" vision.log`.

## 5. Kryteria lotu zintegrowanego (ustalone przed lotami, `etap3/config.yaml`)

- misja zakończona sukcesem (kod 0: start, oba zrzuty, lądowanie na pasie, rozbrojenie);
- oba cele z wizji (w locie bez wstrzykniętej awarii);
- każdy cel z wizji najwyżej R95 + 2 m od celu Etapu 1 (`etap1/results/<przelot>/targets.json`);
- przewidywany błąd trafienia każdego ładunku ≤ 5 m;
- decyzja nadzoru przed końcem przeszukiwania.

Niespełnione kryterium raport (`integration.md`) pisze wprost („❌ NIESPEŁNIONE”).

**Znana rozbieżność:** manekin z `mission_input.yaml` (dane od prowadzącego) leży 66–99 m od manekina wykrytego na
zdjęciach. Danych nie poprawiamy; raport podaje obie odległości (wizja vs Etap 1, wizja vs `mission_input.yaml`).

## 6. Wyniki

| lot | przelot | wynik | klatki (ze zdjęciem / przetworzone / odrzucone) | cele z wizji vs Etap 1 | źródło celów | przewidywany błąd trafienia |
|---|---|---|---|---|---|---|
| I1 | `zdjecia2` | ✅ wszystkie kryteria; kod 0: start, oba zrzuty, lądowanie na pasie, rozbrojenie (`etap2/runs/20261214_221530_I1`) | 125 / 113 / 12 (12 = zdjęcia odrzucone filtrem Etapu 1: AGL, przechylenie) | manekin 0,5 m (R95 5,5 m, 3 obs.), namiot 0,1 m (R95 5,0 m, 6 obs.) | oba z wizji; decyzja 26 s autopilota przed końcem przeszukiwania, bez czekania (oba cele już wiarygodne) | 0,5 m (namiot), 1,5 m (manekin; zwolnienie w przerwie telemetrii, ocena z `.BIN`) |
| I2 | `zdjecia3` | ✅ wszystkie kryteria; kod 0 (`etap2/runs/20261214_222935_I2`) | 117 / 116 / 1 | manekin 0,1 m (R95 5,2 m, 3 obs.), namiot 0,3 m (R95 5,7 m, 2 obs.) | oba z wizji; decyzja 26 s autopilota przed końcem przeszukiwania, bez czekania | 0,4 m (manekin), 0,8 m (namiot) |

Wspólne warunki: bez wiatru, ArduPlane SITL 4.8.0-dev (5b556d3f) w WSL2/Ubuntu 24.04, `--speedup 4`. Odległość
pozycji zdjęcia od samolotu w SITL: mediana 4,5 m (I1) i 4,2 m (I2), maksimum < 30 m (limit `replay_max_dist_m`).
Manekin z `mission_input.yaml` leży 65,5 m (I1) i 98,8 m (I2) od manekina z wizji, tak jak od celu Etapu 1 - rozbieżność
danych wejściowych, nie błąd wizji; w locie zintegrowanym zrzut idzie na cel z wizji.

**Zasoby procesu wizji w locie** (pomiar `psutil` co 1 s w czasie przeszukiwania, raport `integration.md`; komputer
deweloperski, CPU, PyTorch): CPU średnio 145–157% jednego rdzenia (p95 360–430%), RSS ok. 580 MB (maks. ok. 610 MB).
Przy `--speedup 4` kamera podaje 4 klatki na sekundę rzeczywistą, więc w czasie rzeczywistym obciążenie jest ok. 4 razy
mniejsze (≈ 40% rdzenia). Wartości nie są pomiarem na Jetsonie (rozdz. „Profilowanie”).

Loty awaryjne F1–F10 (z tym samym kodem integracji): [`etap3/results/FAILSAFE.md`](../../etap3/results/FAILSAFE.md).

## 7. Ograniczenia

- Zdjęcia pochodzą z przelotu testowego, nie z kamery w symulatorze: kamera „widzi” cele tylko tam, gdzie leciało
  urządzenie, które robiło zdjęcia, a pora zdjęcia nie zależy od trasy SITL.
- Proces wizji nie jest restartowany po awarii (rozdz. „Procedury awaryjne”).
- Czas w SITL przyspieszonym (`--speedup`): okres kamery liczony w czasie autopilota, limity nadzoru w sekundach
  rzeczywistych (termin decyzji przeliczany przez zmierzony stosunek czasów).
- Przy ×4 zdarzają się chwilowe przerwy telemetrii programu (okno > 0,5 s) w chwili zwolnienia; program oznacza takie
  zwolnienie jako niepewne, a raport ocenia je z logu `.BIN` autopilota (Etap 2, rozdz. 4).
