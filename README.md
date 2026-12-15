# Projekt AKL: autonomiczny stałopłat z wizją komputerową w ArduPilot SITL

Projekt zespołowy z przedmiotu **Programowanie robotów latających** (Politechnika Poznańska, Automatyka i Robotyka, studia II stopnia).

Oprogramowanie komputera pokładowego realizuje autonomiczną misję stałopłata współpracującego z autopilotem ArduPilot: **start z pasa → przeszukanie strefy → wykrycie celów (człowiek i namiot) → wyznaczenie ich położenia → zrzut ładunku na oba cele → lądowanie na pasie**. Całość jest weryfikowana w symulatorze **ArduPilot SITL (ArduPlane)**, z naciskiem na niskie zużycie zasobów (docelowo NVIDIA Jetson), jasno zdefiniowane procedury awaryjne i pełne logowanie.

| etap | zakres | stan |
|---|---|---|
| [Etap 1](etap1/) | detekcja celów (YOLO), geolokalizacja piksel → WGS84, łączenie detekcji, model balistyczny ładunku, punkty zrzutu, trasa przeszukiwania | ✅ zaliczony |
| [Etap 2](etap2/) | pełna misja w SITL: start, przeszukiwanie, zrzut (`DO_SET_SERVO`), lądowanie; failsafe baterii i łącza; scenariusze testowe | ✅ zaliczony |
| [Etap 3](etap3/) | integracja Etapu 1 i 2 (zdjęcia w locie → cele → aktualizacja misji), failsafe awarii kamery i detekcji, profilowanie i optymalizacja, dokumentacja końcowa ([`docs/dokumentacja_etap3.md`](docs/dokumentacja_etap3.md)) | ✅ gotowy: loty I1, I2 i F1–F10 w SITL |

## Najważniejsze wyniki

**Etap 1** (szczegóły: [`etap1/results/SUMMARY.md`](etap1/results/SUMMARY.md), opis: [`etap1/docs/opis_etap1.md`](etap1/docs/opis_etap1.md))
- Detektor YOLO26n dostrojony do dwóch klas: mAP50 = 0,93 na zbiorze testowym (namiot 0,99, manekin 0,87); inferencja ~11 ms na zdjęcie (Apple M, imgsz 960), eksport ONNX pod TensorRT.
- Geolokalizacja z modelem kamery AR0234 (8 mm), kalibracją montażu kamery i wysokością terenu z NMT GUGiK; niepewność z Monte Carlo: CEP50 ≈ 2,4 m, R95 ≈ 5 m na cel.
- Model balistyczny 3D z oporem kwadratowym (RK4); oba zrzuty na jednej prostej, dojście Dubinsa z uwzględnieniem końca przeszukiwania.
- Trasa przeszukiwania dla stałopłata: rozszerzająca się spirala „racetrack” od środka strefy, pokrycie kamerą 100% w planie.

**Etap 2** (tabela: [`etap2/results/SCENARIOS.md`](etap2/results/SCENARIOS.md), opis: [`etap2/docs/opis_etap2.md`](etap2/docs/opis_etap2.md))
- Własny program w Pythonie (`pymavlink`) z maszyną stanów: połączenie → kontrola przed lotem → wgranie misji → start → przeszukiwanie → aktualizacja misji → przelot zrzutowy → lądowanie.
- 16 przebiegów SITL, ten sam kod dla różnych danych wejściowych (zamienione cele, losowe cele, cele 6 m od siebie, cel przy krawędzi, jeden cel, wiatr 4 i 7 m/s, turbulencja): wszystkie misje zakończone sukcesem.
- Pokrycie strefy ze śladu lotu 99,9–100%, przewidywany błąd trafienia ≤ 1,5 m (kryterium ≤ 5 m), rozbieg w osi pasa, przyziemienie na pasie.
- Failsafe: niska bateria (dwie warstwy: program i autopilot), utrata łącza z programem (autopilot sam kończy misję z zapasowym ogonem misji).
- Znane ograniczenie: przy wietrze 4–7 m/s czas przeszukiwania rośnie o 44–111% (większy promień zakrętów przy pełnym pokryciu); opis w dokumentacji Etapu 2.

**Etap 3** (dokumentacja końcowa: [`docs/dokumentacja_etap3.md`](docs/dokumentacja_etap3.md), profilowanie: [`etap3/results/PROFILING.md`](etap3/results/PROFILING.md))
- Profilowanie przetwarzania obrazu na obu przelotach testowych: najbardziej zasobożerna jest inferencja detektora (ok. 85% czasu procesora przetwarzania na pokładzie); geolokalizacja z Monte Carlo, łączenie, balistyka i planery razem < 0,7 s na przelot.
- Optymalizacja inferencji bez zmiany wyników (te same cele i punkty zrzutu): 1 wątek detektora na CPU → −42% czasu procesora na zdjęcie; lekki detektor ONNX Runtime bez PyTorch → −27% pamięci, gotowość do pierwszej detekcji 1,6 → 0,8 s; przygotowana ścieżka ONNX → TensorRT FP16 na Jetsona (bez pomiarów na Jetsonie).
- Narzut logowania < 0,02% czasu przetwarzania (wpis INFO 4,4 µs).
- Integracja: w locie kamera podaje zdjęcia z przelotu testowego najbliższe pozycji samolotu w SITL, osobny proces wizji (kod Etapu 1) wyznacza cele, nadzór wizji wybiera cel z wizji albo punkt zapasowy, program podmienia ogon misji w autopilocie. Loty I1 (`zdjecia2`) i I2 (`zdjecia3`): oba cele z wizji 0,1–0,5 m od celów Etapu 1, przewidywany błąd trafienia ≤ 1,5 m, lądowanie na pasie; wszystkie kryteria spełnione ([wyniki](docs/rozdzialy/integracja.md)).
- Failsafe wizji (karta 4.1) i baterii (4.2), każda sytuacja w SITL: brak klatek (F1), klatki ucięte i czarne (F2, F4), zawieszenie strumienia (F3), zawieszenie i awaria procesu detekcji (F5, F6), brak namiotu (F7), brak obu celów (F8), niewiarygodne dane (F9) — oba ładunki zawsze zrzucone, decyzja przed końcem przeszukiwania; niska bateria (F10) — przerwanie i lądowanie na pasie ([`etap3/results/FAILSAFE.md`](etap3/results/FAILSAFE.md)).

## Struktura repozytorium

```
.
├── etap1/              # wizja, geolokalizacja, balistyka, planery (Python, YOLO)
│   ├── src/            # moduły (detect, geo, fuse, ballistics, search_planner, drop_planner, logger, ...)
│   ├── models/         # best.pt, best.onnx
│   ├── results/        # wyniki dla przelotów testowych, metryki modelu
│   └── docs/           # opis metod
├── etap2/              # misja w ArduPilot SITL (pymavlink), importuje kod Etapu 1
│   ├── mission_runner.py, mission_builder.py, mavlink_link.py, failsafe.py, report.py, ...
│   ├── sitl/           # parametry ArduPlane i skrypt startu SITL
│   ├── scenarios/      # scenariusze testowe (dane wejściowe + nakładki z wiatrem)
│   ├── runs/           # logi programu, misje i raporty z lotów
│   ├── results/        # tabele zbiorcze
│   └── docs/           # opis rozwiązania
├── etap3/              # integracja i failsafe wizji (importuje Etap 1 i 2), profilowanie
│   ├── contracts.py, camera.py, vision_worker.py, vision_supervisor.py, faults.py, integration.py
│   ├── run_integrated.sh, run_flights.sh, check_system.py, config.yaml
│   ├── wsl/            # środowisko Linux na Windows (WSL2): setup_wsl.ps1, setup_wsl.sh
│   ├── profiling/      # pomiary pipeline'u Etapu 1: run_profiling.sh, profile_etap1.py, make_report.py
│   └── results/        # FAILSAFE.md, PROFILING.md, profiling/ (wyniki pomiarów, tabele)
├── docs/               # dokumentacja końcowa projektu (dokumentacja_etap3.md, rozdzialy/)
└── README_ZESPOL.md    # instrukcja dla członków zespołu
```

Dane od prowadzącego (zdjęcia treningowe i testowe) **nie są publikowane** w tym repozytorium.

## Szybki start

Wymagania: macOS lub Linux, Python 3.10, ArduPilot z zbudowanym SITL ArduPlane (sprawdzone z ArduPlane V4.8.0-dev), MAVProxy; opcjonalnie QGroundControl do podglądu.

**Windows:** SITL działa w WSL2. Jednorazowo (PowerShell, z katalogu repo; instaluje Ubuntu 24.04, ArduPilot SITL, MAVProxy, venvy i kopię repo w `~/projekt-akl`):
```powershell
powershell -ExecutionPolicy Bypass -File etap3\wsl\setup_wsl.ps1
```
Potem polecenia poniżej w WSL: `wsl -d Ubuntu-24.04`, `cd ~/projekt-akl`. Kontrola środowiska na każdym systemie: `etap2/.venv/bin/python -m etap3.check_system`.

```bash
# Etap 1
cd etap1 && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q tests && cd ..

# Etap 2
cd etap2 && python3.10 -m venv .venv && .venv/bin/pip install -r requirements.txt && cd ..
etap2/.venv/bin/python -m pytest -c etap2/pytest.ini etap2/tests

# lot w SITL z mapą (podgląd w QGroundControl: UDP 14550)
etap2/run_mission.sh etap2/scenarios/01_dane_wejsciowe.yaml --map --name pokaz

# Etap 3: pakiety wizji w środowisku Etapu 2, testy (bez SITL)
etap2/.venv/bin/pip install -r etap3/requirements.txt
etap2/.venv/bin/python -m pytest -q etap3/tests
```

Szczegóły uruchomienia: [`etap1/README.md`](etap1/README.md), [`etap2/README.md`](etap2/README.md).

### Etap 3: lot zintegrowany (`etap3/run_integrated.sh`)

Pełna misja w SITL, w której cele pochodzą z wizji: w czasie przeszukiwania kamera podaje zdjęcia z przelotu testowego
najbliższe aktualnej pozycji samolotu, proces wizji wykrywa i lokalizuje cele, a nadzór wizji wybiera dla każdego
celu wynik wizji albo punkt zapasowy; przed końcem przeszukiwania program podmienia ogon misji (przelot zrzutowy).

```bash
etap3/run_integrated.sh --help                                  # wszystkie opcje
etap3/run_integrated.sh --dataset zdjecia2 --map --speedup 4    # lot zintegrowany z mapą
etap3/run_integrated.sh --dataset zdjecia3 --dry-run            # tylko wypisz polecenia, bez lotu
etap3/run_flights.sh --speedup 4                                # wszystkie loty: I1, F1, F5, F7, F8, F10, I2
```

| flaga | znaczenie |
|---|---|
| `--dataset <katalog>` | przelot testowy w katalogu głównym repo (zdjęcia + `telemetry.jsonl`), np. `zdjecia2` |
| `--map` | mapa i konsola MAVProxy (podgląd także w QGroundControl, UDP 14550) |
| `--speedup <N>` | przyspieszenie symulacji |
| `--dry-run` | bez uruchamiania lotu (wypisuje polecenia) |
| `--help` | opis opcji |
| `--inject-…` | wstrzykiwanie awarii (kamera, proces wizji, brak celów; bateria jak w Etapie 2), przekazywane dalej do programu misji; lista w `--help` |

Wyniki lotu: katalog przebiegu w `etap2/runs/`: `etap2.log` (moduły `camera`, `integration`, `supervisor`, `faults`), `vision.log` (proces wizji), `integration.md` (klatki, cele z wizji vs Etap 1, decyzja nadzoru, zasoby wizji, kryteria), raport Etapu 2 i mapa.

### Etap 3: profilowanie (`etap3/profiling/run_profiling.sh`)

Pomiar pipeline'u Etapu 1 bez SITL (ok. 10 min, wymaga `zdjecia2/` i `zdjecia3/` w katalogu głównym):

```bash
etap3/profiling/run_profiling.sh          # wyniki: etap3/results/profiling/, tabele: TABELE.md
```

Opis pomiarów i pojedynczych uruchomień: [`etap3/profiling/README.md`](etap3/profiling/README.md); wyniki i wnioski:
[`etap3/results/PROFILING.md`](etap3/results/PROFILING.md).

## Logi

Każde uruchomienie tworzy osobny katalog logów (`etap1/logs/…`, `etap2/runs/…`) z wpisami w formacie: czas UTC, czas od startu programu, moduł, poziom, treść; zdarzenia krytyczne zapisywane natychmiast. Z logów programu i logów autopilota (`.BIN`, `.tlog`) da się odtworzyć przebieg misji, także po nieudanym zakończeniu (przykład w dokumentacji Etapu 2, rozdz. 7, i w dokumentacji końcowej, rozdz. 7). Narzut logowania zmierzono w profilowaniu Etapu 3: < 0,02% czasu przetwarzania.

## Zespół

Projekt trzyosobowy, Politechnika Poznańska, 2026/2027.

- Dawid Zieliński
- Aleksander Terlikowski
- Krzysztof Terebiński
