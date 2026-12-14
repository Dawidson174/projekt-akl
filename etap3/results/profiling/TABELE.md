# Tabele profilowania (generowane: etap3/profiling/make_report.py)

Komputer pomiarowy: Apple M5, 10 rdzeni fiz., 16 GB RAM, Darwin arm64.

## 1. Detektor: konfiguracje i wątki

| przelot | konfiguracja | wątki (torch / ORT) | zdjęć z inferencją | czas całości [s] | CPU [s] | wykorzystanie CPU | ładowanie modelu [s] | pierwsza inferencja [s] | do pierwszej detekcji [s] | inferencja na zdjęcie [ms] | CPU na zdjęcie [ms] | detekcja razem [s] | szczyt RSS [MB] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zdjecia2 | pt_cpu_t0 | 8 / - | 276 | 16.6 | 30.5 | 184% | 0.43 | 0.43 | 1.6 | 32.4 | 93.1 | 11.3 | 637 |
| zdjecia2 | pt_cpu_t1 | 1 / - | 276 | 21.8 | 19.3 | 89% | 0.43 | 0.43 | 1.5 | 52.3 | 54.0 | 16.5 | 637 |
| zdjecia2 | pt_cpu_t2 | 2 / - | 276 | 17.2 | 20.7 | 120% | 0.43 | 0.43 | 1.5 | 36.2 | 59.1 | 12.0 | 637 |
| zdjecia2 | pt_cpu_t4 | 4 / - | 276 | 15.7 | 24.6 | 157% | 0.43 | 0.42 | 1.5 | 29.8 | 71.9 | 10.5 | 636 |
| zdjecia2 | pt_mps | 8 / - | 276 | 10.8 | 6.3 | 58% | 0.42 | 0.67 | 1.8 | 11.3 | 6.3 | 5.4 | 764 |
| zdjecia2 | onnx_cpu_t0 | 2 / 8 | 276 | 20.5 | 108.8 | 530% | 0.42 | 0.41 | 1.5 | 46.2 | 336.8 | 15.1 | 771 |
| zdjecia2 | ort_cpu_t0 | - / 0 | 276 | 17.2 | 43.5 | 253% | 0.01 | 0.04 | 0.7 | 37.7 | 132.6 | 11.8 | 469 |
| zdjecia2 | ort_cpu_t1 | - / 1 | 276 | 32.5 | 32.9 | 101% | 0.01 | 0.10 | 0.8 | 93.3 | 94.7 | 27.0 | 468 |
| zdjecia2 | ort_cpu_t2 | - / 2 | 276 | 21.8 | 35.2 | 162% | 0.01 | 0.05 | 0.7 | 52.7 | 102.8 | 15.9 | 468 |
| zdjecia2 | ort_cpu_t4 | - / 4 | 276 | 16.7 | 40.1 | 240% | 0.01 | 0.04 | 0.7 | 33.8 | 118.8 | 10.8 | 468 |
| zdjecia2 | pt_cpu_t1_skip | 1 / - | 233 | 20.2 | 17.3 | 85% | 0.61 | 0.55 | 1.8 | 52.4 | 54.4 | 14.5 | 637 |
| zdjecia3 | pt_cpu_t0 | 8 / - | 226 | 14.9 | 25.7 | 173% | 0.53 | 0.53 | 1.8 | 32.6 | 94.1 | 9.8 | 636 |
| zdjecia3 | pt_cpu_t1 | 1 / - | 226 | 18.8 | 16.5 | 88% | 0.43 | 0.43 | 1.6 | 52.0 | 54.0 | 13.7 | 637 |
| zdjecia3 | pt_cpu_t2 | 2 / - | 226 | 15.1 | 17.6 | 117% | 0.43 | 0.43 | 1.5 | 35.8 | 59.1 | 10.1 | 637 |
| zdjecia3 | pt_cpu_t4 | 4 / - | 226 | 13.9 | 20.8 | 150% | 0.42 | 0.43 | 1.5 | 29.9 | 72.6 | 8.9 | 636 |
| zdjecia3 | pt_mps | 8 / - | 226 | 9.9 | 5.7 | 58% | 0.43 | 0.70 | 1.8 | 11.0 | 6.7 | 4.7 | 763 |
| zdjecia3 | onnx_cpu_t0 | 2 / 8 | 226 | 18.8 | 92.1 | 489% | 0.42 | 0.42 | 1.5 | 47.9 | 348.5 | 13.1 | 771 |
| zdjecia3 | ort_cpu_t0 | - / 0 | 226 | 16.0 | 37.6 | 235% | 0.01 | 0.04 | 0.8 | 36.3 | 135.1 | 9.5 | 468 |
| zdjecia3 | ort_cpu_t1 | - / 1 | 226 | 28.1 | 28.4 | 101% | 0.01 | 0.10 | 0.8 | 94.5 | 95.8 | 22.5 | 467 |
| zdjecia3 | ort_cpu_t2 | - / 2 | 226 | 19.6 | 30.4 | 155% | 0.01 | 0.05 | 0.7 | 53.6 | 103.9 | 13.8 | 468 |
| zdjecia3 | ort_cpu_t4 | - / 4 | 226 | 14.6 | 33.9 | 232% | 0.01 | 0.04 | 0.7 | 33.9 | 119.3 | 9.0 | 468 |
| zdjecia3 | pt_cpu_t1_skip | 1 / - | 224 | 19.7 | 16.8 | 85% | 0.64 | 0.58 | 1.9 | 52.3 | 54.4 | 14.0 | 637 |

Inferencja na zdjęcie: średnia bez pierwszego zdjęcia (rozgrzewka liczona osobno), z pre/post-processingiem. CPU na zdjęcie: czas procesora całego procesu (wszystkie wątki) w trakcie inferencji, średnio na zdjęcie (z pierwszym). Detekcja razem: ładowanie modelu + wczytanie zdjęć + wszystkie inferencje. Do pierwszej detekcji: od startu procesu profilera (importy, telemetria, model, pierwsza inferencja).

## 2. Czas etapów (pt_cpu_t0: PyTorch, CPU, domyślne wątki; przed optymalizacją)

| etap | zdjecia2 [s] | zdjecia2 [%] | zdjecia3 [s] | zdjecia3 [%] |
|---|---|---|---|---|
| telemetria + NMT | 0.007 | 0.0% | 0.006 | 0.0% |
| ładowanie modelu detektora | 0.431 | 2.6% | 0.527 | 3.5% |
| wczytanie zdjęć (cv2.imread) | 1.544 | 9.3% | 1.401 | 9.4% |
| pierwsza inferencja (rozgrzewka) | 0.429 | 2.6% | 0.530 | 3.6% |
| inferencja pozostałych zdjęć (z pre/post-processingiem) | 8.920 | 53.9% | 7.334 | 49.3% |
| zapis kadrów z ramkami | 0.170 | 1.0% | 0.029 | 0.2% |
| geolokalizacja (promienie, przecięcie z NMT) | 0.001 | 0.0% | 0.001 | 0.0% |
| geolokalizacja: Monte Carlo niepewności | 0.002 | 0.0% | 0.001 | 0.0% |
| łączenie detekcji w cele (DBSCAN) | 0.020 | 0.1% | 0.020 | 0.1% |
| balistyka (tabela zasięgów) | 0.269 | 1.6% | 0.271 | 1.8% |
| planer przeszukiwania | 0.063 | 0.4% | 0.062 | 0.4% |
| planer przelotu zrzutowego | 0.299 | 1.8% | 0.269 | 1.8% |
| mapa HTML (poza pokładem) | 0.154 | 0.9% | 0.140 | 0.9% |
| mapa PNG (poza pokładem) | 4.191 | 25.3% | 4.236 | 28.5% |
| **razem (z narzutem profilera)** | 16.56 | 100% | 14.87 | 100% |

Liczba wywołań: zdjecia2: wczytanie_zdjec=276, detekcja_na_zdjecie=275, zapis_kadrow_z_ramkami=44, geolokalizacja_monte_carlo=13; zdjecia3: wczytanie_zdjec=226, detekcja_na_zdjecie=225, zapis_kadrow_z_ramkami=7, geolokalizacja_monte_carlo=7

## 3. Pamięć i CPU

| przelot | szczyt RSS (psutil) [MB] | szczyt tracemalloc (alokacje Pythona) [MB] | CPU [s] / czas [s] |
|---|---|---|---|
| zdjecia2 | 637 | 235 | 30.5 / 16.6 |
| zdjecia3 | 636 | 234 | 25.7 / 14.9 |

## 4. Narzut logowania (ten sam przebieg przy różnych progach loggera)

| przelot | próg | wpisów | czas w logowaniu [ms] | udział w czasie całości | linii w pliku | rozmiar [kB] | czas całości [s] |
|---|---|---|---|---|---|---|---|
| zdjecia2 | OFF | 0 | 0.0 | 0.000% | 0 | 0 | 17.0 |
| zdjecia2 | INFO | 147 | 2.3 | 0.013% | 147 | 28 | 16.9 |
| zdjecia2 | DEBUG | 429 | 3.3 | 0.020% | 429 | 94 | 16.6 |
| zdjecia3 | OFF | 0 | 0.0 | 0.000% | 0 | 0 | 15.0 |
| zdjecia3 | INFO | 50 | 0.8 | 0.005% | 50 | 12 | 15.0 |
| zdjecia3 | DEBUG | 282 | 1.7 | 0.011% | 282 | 67 | 14.9 |

Koszt jednego wpisu (`etap1/src/bench_logging.py`): `Koszt jednego wpisu [us]: {"INFO": 4.36, "WARNING": 6.56, "ERROR": 41.23, "DEBUG_odfiltrowany": 0.08}`

## 5. Zgodność wyników (względem pt_cpu_t0)

| przelot | konfiguracja | cel | przesunięcie celu [m] | R95 [m] (przed → po) | obserwacji (przed → po) | przesunięcie punktu zrzutu [m] |
|---|---|---|---|---|---|---|
| zdjecia2 | pt_cpu_t1 | mannequin | 0.00 | 4.88 → 4.88 | 7 → 7 | 0.00 |
| zdjecia2 | pt_cpu_t1 | tent | 0.00 | 4.97 → 4.97 | 6 → 6 | 0.00 |
| zdjecia2 | pt_cpu_t4 | mannequin | 0.00 | 4.88 → 4.88 | 7 → 7 | 0.00 |
| zdjecia2 | pt_cpu_t4 | tent | 0.00 | 4.97 → 4.97 | 6 → 6 | 0.00 |
| zdjecia2 | pt_mps | mannequin | 0.00 | 4.88 → 4.88 | 7 → 7 | 0.00 |
| zdjecia2 | pt_mps | tent | 0.00 | 4.97 → 4.97 | 6 → 6 | 0.00 |
| zdjecia2 | onnx_cpu_t0 | mannequin | 0.02 | 4.88 → 4.88 | 7 → 7 | 0.05 |
| zdjecia2 | onnx_cpu_t0 | tent | 0.10 | 4.97 → 4.97 | 6 → 6 | 0.09 |
| zdjecia2 | ort_cpu_t1 | mannequin | 0.00 | 4.88 → 4.88 | 7 → 7 | 0.00 |
| zdjecia2 | ort_cpu_t1 | tent | 0.00 | 4.97 → 4.97 | 6 → 6 | 0.00 |
| zdjecia2 | pt_cpu_t1_skip | mannequin | 0.00 | 4.88 → 4.88 | 7 → 7 | 0.00 |
| zdjecia2 | pt_cpu_t1_skip | tent | 0.00 | 4.97 → 4.97 | 6 → 6 | 0.00 |
| zdjecia3 | pt_cpu_t1 | mannequin | 0.00 | 4.91 → 4.91 | 4 → 4 | 0.00 |
| zdjecia3 | pt_cpu_t1 | tent | 0.00 | 5.09 → 5.09 | 3 → 3 | 0.00 |
| zdjecia3 | pt_cpu_t4 | mannequin | 0.00 | 4.91 → 4.91 | 4 → 4 | 0.00 |
| zdjecia3 | pt_cpu_t4 | tent | 0.00 | 5.09 → 5.09 | 3 → 3 | 0.00 |
| zdjecia3 | pt_mps | mannequin | 0.00 | 4.91 → 4.91 | 4 → 4 | 0.00 |
| zdjecia3 | pt_mps | tent | 0.00 | 5.09 → 5.09 | 3 → 3 | 0.00 |
| zdjecia3 | onnx_cpu_t0 | mannequin | 0.00 | 4.91 → 4.91 | 4 → 4 | 0.00 |
| zdjecia3 | onnx_cpu_t0 | tent | 0.00 | 5.09 → 5.09 | 3 → 3 | 0.01 |
| zdjecia3 | ort_cpu_t1 | mannequin | 0.00 | 4.91 → 4.91 | 4 → 4 | 0.00 |
| zdjecia3 | ort_cpu_t1 | tent | 0.00 | 5.09 → 5.09 | 3 → 3 | 0.00 |
| zdjecia3 | pt_cpu_t1_skip | mannequin | 0.00 | 4.91 → 4.91 | 4 → 4 | 0.00 |
| zdjecia3 | pt_cpu_t1_skip | tent | 0.00 | 5.09 → 5.09 | 3 → 3 | 0.00 |

## 6. cProfile

- zdjecia2: `etap3/results/profiling/prof_pt_cpu_t0_zdjecia2.cprofile.txt`
- zdjecia3: `etap3/results/profiling/prof_pt_cpu_t0_zdjecia3.cprofile.txt`
