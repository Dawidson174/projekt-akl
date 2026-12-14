# AKL — Etap 1: detekcja celów, geolokalizacja, model zrzutu, punkty zrzutu

Program wykrywa na zdjęciach z przelotu **człowieka (manekin)** i **namiot**, przelicza położenia z pikseli
na współrzędne WGS84, łączy wiele obserwacji w jeden cel z oszacowaną niepewnością, modeluje lot ładunku
po zwolnieniu i wyznacza **jeden przelot zrzutowy z oboma punktami zrzutu na jednej prostej** (współrzędne D1/D2,
wysokość, kurs, prędkość, odstęp zwolnień) z uwzględnieniem punktu, w którym samolot kończy przeszukiwanie strefy.
Trasę przeszukiwania dla stałopłata (rozszerzająca się spirala prostokątna od środka strefy, zakręty Dubinsa)
generuje `src/search_planner.py`, razem z oceną pokrycia kamery i plikiem misji ArduPilot (`.waypoints`).

Opis metod, założeń i ograniczeń: [`docs/opis_etap1.md`](docs/opis_etap1.md).
Wyniki zbiorcze: [`results/SUMMARY.md`](results/SUMMARY.md).

## 1. Instalacja (macOS / Linux, Python 3.10+)

```bash
cd etap1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Na Apple Silicon PyTorch używa GPU przez `mps`; na innych maszynach ustaw w `config.yaml`
`detector.device: cpu` (lub `0` dla CUDA / Jetson).

Pierwsze uruchomienie pobiera siatkę wysokości terenu z NMT GUGiK (ok. 500 zapytań, ~1 min) do
`data/terrain.json` — kolejne uruchomienia działają offline (poza opcjonalnym podkładem ortofoto w `map.png`;
`--no-map-bg` wyłącza pobieranie kafli).

## 2. Uruchomienie — jedno polecenie na przelot

```bash
python -m src.search_planner --config config.yaml   # trasa przeszukiwania stałopłata + misja -> results/search_plan/
python -m src.run_pipeline --dataset ../zdjecia2 --config config.yaml
python -m src.run_pipeline --dataset ../zdjecia3 --config config.yaml
python -m src.summary --config config.yaml          # results/SUMMARY.md dla obu przelotów
```

Pipeline: telemetria + NMT → filtr zdjęć → detekcja (YOLO) → geolokalizacja z niepewnością Monte Carlo →
łączenie detekcji w cele (DBSCAN, punkty zapasowe) → trasa przeszukiwania stałopłata (punkt i kurs końca
przeszukiwania) → model balistyczny (RK4) → przelot zrzutowy w jednej prostej (dojście Dubinsa, D1, D2)
→ wyniki JSON/CSV + mapa HTML/PNG. Skąd brać punkt końca przeszukiwania, ustawia `drop.search_end_source`:
`planner` (domyślnie, koniec spirali) albo `config` (`datasets.<przelot>.search_end` od prowadzącego). Opcja `--reuse-detections` pomija ponowną inferencję (używa
`results/<przelot>/detections.csv`).

### Pozostałe polecenia (odtworzenie całego Etapu 1)

```bash
python -m src.prepare_data --config config.yaml                       # podzbiór treningowy -> data/yolo/
python -m src.detect train --config config.yaml --time 2.0 --name full960   # fine-tuning YOLO26n (MPS)
cp runs/full960/weights/best.pt models/best.pt
python -m src.detect predict --config config.yaml --dataset ../zdjecia2      # same detekcje
python -m src.gcp_check --config config.yaml       # punkt kontrolny (krzyż na drodze kołowania) -> data/gcp.json, results/gcp_check.md
python -m src.calibrate --config config.yaml       # kalibracja montażu kamery (oba przeloty + GCP) -> data/mount_calibration.json
python -m src.agl_check --config config.yaml       # niezależna weryfikacja wysokości AGL -> results/agl_check.md
python -m src.ortho_check --config config.yaml --dataset ../zdjecia2 --tag skalibrowany   # mozaika na ortofoto
python -m src.recall_check --config config.yaml    # czy detektor znalazł cel na każdym zdjęciu, na którym go widać
python -m src.ballistics --config config.yaml      # tabela zasięgów i wrażliwość -> results/ballistics.md
python -m src.model_report --config config.yaml    # metryki, czasy, pamięć, ONNX, CLAHE -> results/model_metrics.json
python -m src.bench_logging --log-dir logs/<katalog>   # narzut logowania
python -m pytest -q tests                          # testy jednostkowe
./run_all.sh                                       # wszystko powyżej po treningu (bez model_report)
```

Test procedury awaryjnej (brak wykrycia celu → punkt zapasowy z `config.yaml: fallback_targets`):
`python -m src.run_pipeline --dataset ../zdjecia3 --simulate-missing tent --out results/_test_failsafe --reuse-detections`

## 3. Konfiguracja

Wszystkie parametry są w [`config.yaml`](config.yaml): strefa przeszukiwania i punkty końca przeszukiwania
(od prowadzącego), punkty zapasowe (failsafe), kamera, montaż kamery (`variant: auto` = z kalibracji),
źródło wysokości (NMT / stała), progi filtrowania zdjęć, detektor, niepewności, łączenie detekcji,
parametry ładunku, prędkość/wysokość zrzutu, przechylenie maksymalne i minimalna prosta przed zrzutem.
Nowy przelot = nowy wpis w `datasets:` (nazwa katalogu + `search_end`), bez zmian w kodzie.

Sekcje dodane dla stałopłata:
- `platform` — wysokość 50 m AGL, prędkości 12/14/20 m/s, przechylenie 30° (kotwice YAML używane w `search` i `drop`);
- `search` — wzorzec (`spiral` | `lawnmower_skip` | `lawnmower` | `lanes_optimal`), orientacja kadru względem kadłuba
  (`camera_long_side`: `auto` z kalibracji montażu, `along_track`, `cross_track`), nakładanie 20% w poprzek / 60% wzdłuż,
  częstotliwość zdjęć, maks. przechylenie kadrów użytecznych (10°), zapas prostej za strefą;
- `mission` — home, start, wyzwalanie kamery, gęstość punktów na zakrętach w pliku `.waypoints`;
- `drop` — prosta przed D1 (50 m) i za D2 (30 m), min. odstęp zwolnień (1 s), `search_end_source`.
Nowa strefa = nowe narożniki `search_zone`; trasa i misja generują się bez zmian w kodzie.

## 4. Struktura katalogów

```
etap1/
├── config.yaml              # wszystkie parametry
├── requirements.txt         # przypięte wersje bibliotek
├── src/
│   ├── logger.py            # wspólne logowanie (UTC, czas od startu, moduł, poziom; flush)
│   ├── prepare_data.py      # podzbiór treningowy (wszystkie obrazy z obiektami + 1000 pustych)
│   ├── detect.py            # trening, ewaluacja, inferencja, eksport ONNX
│   ├── geo.py               # model kamery, rotacje, NMT, piksel -> WGS84, niepewność MC, kalibracja
│   ├── calibrate.py         # kalibracja montażu kamery + raport przed/po + walidacja krzyżowa
│   ├── gcp_check.py         # punkt kontrolny (krzyż na drodze kołowania) - błąd bezwzględny
│   ├── ortho_check.py       # mozaika zdjęć rzutowanych na ortofoto (weryfikacja wizualna)
│   ├── agl_check.py         # weryfikacja AGL z rozmiaru i ruchu obiektów
│   ├── recall_check.py      # kompletność detekcji na zdjęciach testowych (rzut wsteczny celów)
│   ├── fuse.py              # DBSCAN, średnia ważona, CEP/R95, wybór celu
│   ├── ballistics.py        # model 3D z oporem kwadratowym (RK4), tabela, wrażliwość
│   ├── search_planner.py    # trasa przeszukiwania stałopłata (spirala od środka), pokrycie, porównanie, misja .waypoints
│   ├── drop_planner.py      # przelot zrzutowy: D1, D2 na jednej prostej, kierunek, failsafe, dojście Dubinsa
│   ├── viz.py               # mapa folium + PNG
│   ├── run_pipeline.py      # CLI całego Etapu 1 dla jednego przelotu
│   ├── summary.py           # results/SUMMARY.md
│   ├── model_report.py      # metryki modelu, czasy, pamięć
│   └── bench_logging.py     # narzut logowania
├── tests/                   # pytest: test_core (geometria, balistyka, Dubins), test_search_planner, test_drop_line
├── models/                  # best.pt (PyTorch) i best.onnx (pod TensorRT na Jetsonie)
├── data/                    # terrain.json (cache NMT), gcp.json, mount_calibration.json; data/yolo, data/tiles (generowane, poza git)
├── results/                 # wyniki (patrz niżej)
├── logs/YYYYMMDD_HHMMSS_<nazwa>/etap1.log   # osobny katalog na każde uruchomienie
└── docs/opis_etap1.md       # opis metod
```

## 5. Wyniki (`results/<przelot>/`)

| plik | zawartość |
|---|---|
| `targets.json`, `targets.csv` | cele: klasa, lat, lon, σ / CEP50 / R95 [m], pewność (max, średnia, zagregowana), liczba obserwacji |
| `drop_points.json`, `drop_points.csv` | przelot zrzutowy: jeden kurs (nad ziemią i samolotu) i jedna prędkość, punkt wejścia na prostą i wyjścia, D1 i D2 (lat, lon, AGL, MSL), czas spadania, zasięg, odstęp czasu między zwolnieniami, przewidywane punkty uderzenia i ich odległość od celów, warianty kierunku, opis dojścia |
| `detections.csv` | wszystkie detekcje (plik, klasa, pewność, bbox, środek) |
| `detections_geo.csv` | detekcje zgeolokalizowane (N/E, lat/lon, σ, skupisko, status target/rejected) |
| `telemetry_used.csv` | telemetria po korekcie opóźnienia, AGL, decyzja filtra (i powód odrzucenia) |
| `annotated/` | kadry z narysowanymi detekcjami |
| `map.html`, `map.png` | mapa: strefa, przelot zarejestrowany (dron), planowana trasa przeszukiwania (stałopłat), detekcje, cele z okręgami niepewności, planowane dojście, przelot zrzutowy (D1, D2), punkty uderzenia, legenda |
| `run_info.json` | katalog logu i czasy etapów |

Trasa przeszukiwania (`results/search_plan/`): `search_route.json` (parametry, pasy, zakręty, metryki, porównanie),
`comparison.md` (tabela wzorców), `search_plan.png` (trasa na ortofoto z pokryciem kamery), `search_compare.png`,
`search_mission.waypoints` (QGC WPL 110 dla SITL ArduPlane).

Wspólne: `results/SUMMARY.md`, `model_metrics.json`, `calibration.md` (+`calibration_grid.csv`), `gcp_check.md`,
`agl_check.md`, `recall_check.md`, `ballistics.md` (+`.png`), `ortho_porownanie.jpg`; w `results/<przelot>/` także
`ortho_*_side.jpg` / `ortho_*_blend.jpg` (mozaiki na ortofoto).

## 6. Logi

Każde uruchomienie tworzy `logs/YYYYMMDD_HHMMSS_<nazwa>/etap1.log`. Format wpisu:

```
2026-11-29T12:04:42.057Z | +     9.697s | fuse         | INFO    | CEL tent: lat=52.2386849 lon=16.2342995 ...
  czas UTC                 czas od startu   moduł          poziom    treść
```

WARNING/ERROR są zapisywane na dysk natychmiast (ERROR dodatkowo `fsync`), pozostałe co 50 wpisów lub co 1 s,
oraz przy wyjściu i przy SIGINT/SIGTERM. Aby odtworzyć przebieg: `grep "DET "` (detekcje), `grep "IMG "`
(pozycja/orientacja każdego zdjęcia, poziom DEBUG), `grep ODRZUCONE`, `grep "GEO "`, `grep CEL`,
`grep "PUNKT ZRZUTU\|PRZELOT ZRZUTOWY\|Decyzja kierunku"`, `grep "Ocena\|Trasa"` (planer przeszukiwania), `grep -E "WARNING|ERROR|FAILSAFE"`.
