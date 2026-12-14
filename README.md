# Projekt AKL: autonomiczny stałopłat z wizją komputerową w ArduPilot SITL

Projekt zespołowy z przedmiotu **Programowanie robotów latających** (Politechnika Poznańska, Automatyka i Robotyka, studia II stopnia).

Oprogramowanie komputera pokładowego realizuje autonomiczną misję stałopłata współpracującego z autopilotem ArduPilot: **start z pasa → przeszukanie strefy → wykrycie celów (człowiek i namiot) → wyznaczenie ich położenia → zrzut ładunku na oba cele → lądowanie na pasie**. Całość jest weryfikowana w symulatorze **ArduPilot SITL (ArduPlane)**, z naciskiem na niskie zużycie zasobów (docelowo NVIDIA Jetson), jasno zdefiniowane procedury awaryjne i pełne logowanie.

| etap | zakres | stan |
|---|---|---|
| [Etap 1](etap1/) | detekcja celów (YOLO), geolokalizacja piksel → WGS84, łączenie detekcji, model balistyczny ładunku, punkty zrzutu, trasa przeszukiwania | ✅ zaliczony |
| [Etap 2](etap2/) | pełna misja w SITL: start, przeszukiwanie, zrzut (`DO_SET_SERVO`), lądowanie; failsafe baterii i łącza; scenariusze testowe | ✅ zaliczony |
| [Etap 3](etap3/) | integracja Etapu 1 i 2 (zdjęcia w locie → cele → aktualizacja misji), failsafe awarii kamery i detekcji, profilowanie i optymalizacja, dokumentacja końcowa ([`docs/dokumentacja_etap3.md`](docs/dokumentacja_etap3.md)) | 🚧 w trakcie: profilowanie gotowe, integracja i failsafe w toku |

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
- Integracja (zdjęcia w locie według pozycji samolotu, osobny proces wizji, aktualizacja misji) i procedury awaryjne wizji: w toku.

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
│   ├── profiling/      # pomiary pipeline'u Etapu 1: run_profiling.sh, profile_etap1.py, make_report.py
│   └── results/        # PROFILING.md, profiling/ (wyniki pomiarów, tabele)
├── docs/               # dokumentacja końcowa projektu (dokumentacja_etap3.md)
└── README_ZESPOL.md    # instrukcja dla członków zespołu
```

Dane od prowadzącego (zdjęcia treningowe i testowe) **nie są publikowane** w tym repozytorium.

## Szybki start

Wymagania: macOS lub Linux, Python 3.10, ArduPilot z zbudowanym SITL ArduPlane (sprawdzone z ArduPlane V4.8.0-dev), MAVProxy; opcjonalnie QGroundControl do podglądu.

```bash
# Etap 1
cd etap1 && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q tests && cd ..

# Etap 2
cd etap2 && python3.10 -m venv .venv && .venv/bin/pip install -r requirements.txt && cd ..
etap2/.venv/bin/python -m pytest -c etap2/pytest.ini etap2/tests

# lot w SITL z mapą (podgląd w QGroundControl: UDP 14550)
etap2/run_mission.sh etap2/scenarios/01_dane_wejsciowe.yaml --map --name pokaz

# Etap 3: testy (bez SITL, środowisko Etapu 2)
etap2/.venv/bin/python -m pytest -q etap3/tests
```

Szczegóły uruchomienia: [`etap1/README.md`](etap1/README.md), [`etap2/README.md`](etap2/README.md).

### Etap 3: lot zintegrowany (`etap3/run_integrated.sh`)

> Skrypt jest w przygotowaniu: dostarcza go Dawid (integracja). Poniżej uzgodniony interfejs.

Pełna misja w SITL, w której cele pochodzą z wizji: w czasie przeszukiwania kamera podaje zdjęcia z przelotu testowego
najbliższe aktualnej pozycji samolotu, proces wizji wykrywa i lokalizuje cele, a nadzór wizji wybiera dla każdego
celu wynik wizji albo punkt zapasowy; przed końcem przeszukiwania program podmienia ogon misji (przelot zrzutowy).

```bash
etap3/run_integrated.sh --help                                  # wszystkie opcje
etap3/run_integrated.sh --dataset zdjecia2 --map --speedup 4    # lot zintegrowany z mapą
etap3/run_integrated.sh --dataset zdjecia3 --dry-run            # tylko sprawdzenie konfiguracji i danych, bez lotu
```

| flaga | znaczenie |
|---|---|
| `--dataset <katalog>` | przelot testowy w katalogu głównym repo (zdjęcia + `telemetry.jsonl`), np. `zdjecia2` |
| `--map` | mapa i konsola MAVProxy (podgląd także w QGroundControl, UDP 14550) |
| `--speedup <N>` | przyspieszenie symulacji |
| `--dry-run` | bez uruchamiania lotu (sprawdzenie wejścia) |
| `--help` | opis opcji |
| `--inject-…` | wstrzykiwanie awarii (kamera, proces wizji, brak celów; bateria jak w Etapie 2), przekazywane dalej do programu misji; lista w `--help` |

Wyniki lotu: katalog przebiegu w `etap2/runs/` (log programu z modułami `camera`, `vision`, `supervisor`, raport, mapa).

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
