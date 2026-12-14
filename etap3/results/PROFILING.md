# Profilowanie i optymalizacja przetwarzania obrazu (Etap 3)

Pomiar pipeline'u Etapu 1 na obu przelotach testowych (`zdjecia2`: 276 zdjęć, `zdjecia3`: 226 zdjęć), wskazanie
najbardziej zasobożernego fragmentu, optymalizacja z liczbami przed i po oraz narzut logowania (karta, rozdz. 5).
Pełne tabele: [`profiling/TABELE.md`](profiling/TABELE.md); surowe wyniki: `profiling/*.json`, cProfile: `profiling/*.cprofile.txt`.

## 1. Metoda

- `etap3/profiling/profile_etap1.py` uruchamia **niezmieniony** `etap1/src/run_pipeline.main()` i owija funkcje modułów
  Etapu 1 licznikami czasu: wczytanie zdjęć, ładowanie modelu, pierwsza inferencja (rozgrzewka), inferencja,
  geolokalizacja (promienie i Monte Carlo osobno), łączenie, balistyka, planery, mapy.
- CPU: czas procesora procesu (`psutil`, wszystkie wątki) i osobno w trakcie inferencji (`time.process_time`);
  pamięć: szczyt RSS próbkowany co 50 ms (`psutil`) i szczyt alokacji Pythona (`tracemalloc`, osobny przebieg);
  `cProfile` top 20 (osobny przebieg, jego czasy nie trafiają do tabel).
- Logowanie: czas spędzony w `logging.Logger.handle` (formatowanie + zapis do pliku i konsoli) przy progu
  OFF / INFO / DEBUG oraz koszt jednego wpisu z `etap1/src/bench_logging.py`.
- Wątki: liczba ustawiana w samym detektorze (`detector.threads`), faktycznie użyta zapisywana w wynikach
  (ultralytics nadpisuje `torch.set_num_threads` przy budowie predyktora, więc sama zmienna `OMP_NUM_THREADS`
  nie wystarcza; to był błąd pierwszej serii pomiarów).
- Zgodność wyników: cele i punkty zrzutu każdej konfiguracji porównane z konfiguracją przed optymalizacją.
- Komputer pomiarowy: Apple M5 (10 rdzeni), 16 GB RAM, macOS. **Komputera docelowego (NVIDIA Jetson) nie mamy**:
  pomiary na CPU przy 1, 2, 4 wątkach są tylko przybliżeniem względnym (rozdz. 5), liczb „dla Jetsona” nie podajemy.

Odtworzenie (ok. 10 min, bez SITL, bez innych obciążeń CPU w tle):
```bash
etap3/profiling/run_profiling.sh            # oba przeloty; wyniki w etap3/results/profiling/
etap1/.venv/bin/python etap3/profiling/make_report.py   # same tabele z istniejących wyników
```

## 2. Gdzie idą zasoby (przed optymalizacją: PyTorch na CPU, domyślne wątki)

| etap | zdjecia2 [s] | udział | zdjecia3 [s] | udział |
|---|---|---|---|---|
| telemetria + NMT (cache) | 0,007 | 0,0% | 0,006 | 0,0% |
| ładowanie modelu + pierwsza inferencja | 0,86 | 5,2% | 1,06 | 7,1% |
| wczytanie zdjęć (dekodowanie JPEG 1920×1200) | 1,54 | 9,3% | 1,40 | 9,4% |
| **inferencja (275 / 225 zdjęć)** | **8,92** | **53,9%** | **7,33** | **49,3%** |
| geolokalizacja z Monte Carlo (13 / 7 detekcji × 200 próbek) | 0,003 | 0,0% | 0,002 | 0,0% |
| łączenie detekcji (DBSCAN) | 0,020 | 0,1% | 0,020 | 0,1% |
| balistyka (tabela zasięgów, RK4) | 0,27 | 1,6% | 0,27 | 1,8% |
| planery: przeszukiwanie + przelot zrzutowy | 0,36 | 2,2% | 0,33 | 2,2% |
| mapy HTML + PNG (poza pokładem) | 4,35 | 26,2% | 4,38 | 29,4% |
| **razem** | **16,6** | | **14,9** | |

- **Najbardziej zasobożerny fragment: inferencja detektora.** Na pokładzie (bez map) to ok. 75% czasu i ok. 85%
  czasu procesora całego przetwarzania: 93 ms CPU na zdjęcie przy 32 ms czasu rzeczywistego, bo PyTorch używa
  8 wątków ze sprawnością ok. 35%. W `cProfile` pierwsze miejsca (tottime) to `torch.conv2d` 5,4 s i `silu` 1,7 s,
  dalej `imread` 1,4 s.
- **Pamięć:** szczyt RSS 637 MB (proces z PyTorch i ultralytics; same alokacje Pythona wg `tracemalloc` 235 MB;
  model to 5 MB). Na Jetsonie RAM jest wspólny dla CPU i GPU, więc liczy się każde 100 MB.
- Geolokalizacja z Monte Carlo, łączenie, balistyka i planery łącznie < 0,7 s na cały przelot: optymalizacja
  liczby próbek Monte Carlo nic by nie dała (2–3 ms).
- Mapa PNG (4,2 s) to głównie sieć: przy `--no-map-bg` `viz.static_png` dostaje `cache_dir=None` i mimo to
  pobiera kafelki ortofotomapy, tylko bez zapisu w cache (66 połączeń HTTPS w `cProfile`). To wizualizacja poza
  pokładem, więc tego nie optymalizujemy; uwaga dla właściciela Etapu 1.

## 3. Optymalizacja: inferencja detektora

| konfiguracja (zdjecia2; zdjecia3 w `TABELE.md`, te same wnioski) | czas na zdjęcie [ms] | CPU na zdjęcie [ms] | CPU procesu [s] | do pierwszej detekcji [s] | szczyt RSS [MB] | cele |
|---|---|---|---|---|---|---|
| **przed:** PyTorch CPU, domyślne wątki (8) | 32,4 | 93,1 | 30,5 | 1,6 | 637 | odniesienie |
| hipoteza z planu: ONNX Runtime przez ultralytics, `best.onnx` 960×960 | 46,2 | 336,8 | 108,8 | 1,5 | 771 | ≤ 0,10 m |
| **po (1): PyTorch CPU, `detector.threads: 1`** | 52,3 | **54,0** | **19,3** | 1,5 | 637 | **identyczne** |
| PyTorch CPU, 2 / 4 wątki | 36,2 / 29,8 | 59,1 / 71,9 | 20,7 / 24,6 | 1,5 | 637 | identyczne |
| **po (2): lekki detektor ONNX Runtime, 960×608, 1 wątek** | 93,3 | 94,7 | 32,9 | **0,8** | **468** | **identyczne** |
| lekki detektor ONNX Runtime, 4 wątki | 33,8 | 118,8 | 40,1 | 0,7 | 468 | identyczne |
| PyTorch na GPU Apple (MPS), konfiguracja Etapu 1, dla porównania | 11,3 | 6,3 | 6,3 | 1,8 | 764 | identyczne |

„Identyczne”: przesunięcie celów i punktów zrzutu 0,00 m, R95 i liczba obserwacji bez zmian (tabela 5 w `TABELE.md`).

**Hipoteza z planu odrzucona pomiarem.** Zamiana PyTorch na ONNX Runtime w ultralytics z istniejącym `best.onnx`
pogarsza wszystko: model ma stałe wejście 960×960 (o 58% więcej pikseli niż prostokąt 960×608, którego PyTorch
używa dla zdjęć 1920×1200), a ONNX Runtime na tym procesorze liczy wolniej niż PyTorch na tym samym CPU.

**Optymalizacja 1 (zalecana na CPU): ograniczenie wątków detektora do 1.** Zdjęcia przychodzą co ok. 1 s, więc
opóźnienie inferencji nie jest wąskim gardłem (52 ms to 5% okresu), za to czas procesora zabierany innym
procesom komputera pokładowego tak. Wynik: CPU na zdjęcie **93 → 54 ms (−42%)**, CPU całego przetwarzania
przelotu 30,5 → 19,3 s (−37%; zdjecia3: 25,7 → 16,5 s, −36%), cele bit w bit te same. Zmiana: parametr
`detector.threads` w `etap1/config.yaml` (domyślnie 0 = jak dotąd) i przypięcie liczby wątków w `Detector`
(ultralytics ustawia własną przy pierwszym `predict`).

**Optymalizacja 2 (pamięć i czas startu): lekki detektor ONNX Runtime bez PyTorch** (`etap1/src/detect_ort.py`,
`detector.backend: onnxruntime`). Model wyeksportowany ze stałym wejściem 960×608 (`models/best_960x608.onnx`),
letterbox i NMS odtwarzają ultralytics (test `etap1/tests/test_detect_ort.py`: te same klasy, ramki ±2 px,
pewność ±0,02). Wynik: szczyt RSS **637 → 468 MB (−27%)**, gotowość do pierwszej detekcji **1,6 → 0,8 s**
(ładowanie modelu + rozgrzewka 0,86 → 0,11 s), brak zależności od PyTorch na pokładzie. Koszt: na tym
procesorze ONNX Runtime zużywa ok. 1,75× więcej CPU na zdjęcie niż PyTorch (95 vs 54 ms przy 1 wątku). Szybszy
start ma znaczenie dla procedur awaryjnych: ponowne uruchomienie procesu wizji po awarii jest krótsze.
Wątki ONNX Runtime mają wyłączone aktywne czekanie (`session.intra_op.allow_spinning = 0`): przy 1 zdjęciu/s
to czysta strata CPU.

**Pominięcie inferencji na zdjęciach odrzuconych przez filtr** (`detector.skip_unusable: true`): detekcje z tych
zdjęć i tak nie trafiają do geolokalizacji, więc cele są identyczne z definicji. Na danych testowych oszczędność
jest mała (zdjecia2: 43 z 276 zdjęć, −16% inferencji, CPU procesu 19,3 → 17,3 s; zdjecia3: 2 z 226), w locie
zintegrowanym większa (zdjęcia ze wznoszenia, zakrętów i podejścia do lądowania). Domyślnie wyłączone, bo
zmienia zawartość `detections.csv` Etapu 1.

**Zalecenie dla procesu wizji w Etapie 3:** na CPU `detector.threads: 1` (najmniej CPU, wyniki bez zmian); gdy
liczy się RAM albo czas ponownego uruchomienia, `backend: onnxruntime` z `threads: 1`. Domyślne zachowanie
Etapu 1 bez zmian (`backend: ultralytics`, `threads: 0`, `skip_unusable: false`).

## 4. Narzut logowania

| przelot | próg | wpisów | czas w logowaniu [ms] | udział w czasie przetwarzania | plik logu [kB] |
|---|---|---|---|---|---|
| zdjecia2 | INFO | 147 | 2,3 | 0,013% | 28 |
| zdjecia2 | DEBUG (domyślny) | 429 | 3,3 | 0,020% | 94 |
| zdjecia3 | INFO | 50 | 0,8 | 0,005% | 12 |
| zdjecia3 | DEBUG (domyślny) | 282 | 1,7 | 0,011% | 67 |

Koszt jednego wpisu (`bench_logging.py`): INFO 4,4 µs (flush co 50 wpisów lub 1 s), WARNING 6,6 µs (flush
natychmiast), ERROR 41 µs (flush + `fsync`), wpis odfiltrowany 0,08 µs. Czas całości przy progu OFF / INFO / DEBUG
(17,0 / 16,9 / 16,6 s) różni się mniej niż rozrzut pomiaru. **Logowanie nie obciąża systemu w istotny sposób**
(< 0,02% czasu), więc zostaje pełne (DEBUG) również w locie.

## 5. Komputer docelowy: NVIDIA Jetson

Liczb dla Jetsona nie podajemy: nie mieliśmy go do pomiarów. Pomiary przy 1, 2 i 4 wątkach pokazują tylko, jak
skaluje się inferencja na CPU (1 → 4 wątki: czas 52 → 30 ms, CPU 54 → 72 ms na zdjęcie), a nie czasy na
rdzeniach ARM Jetsona. Na Jetsonie inferencja powinna iść na GPU:

1. `models/best_960x608.onnx` (stałe wejście 960×608, opset 17) → silnik TensorRT FP16:
   `trtexec --onnx=best_960x608.onnx --fp16 --saveEngine=best_960x608_fp16.engine`
   (silnik buduje się na tym samym Jetsonie i tej samej wersji TensorRT, na której będzie używany);
2. albo bez osobnego silnika: ten sam `OrtDetector` z `onnxruntime-gpu` i dostawcą `TensorrtExecutionProvider`
   (`trt_fp16_enable`) zamiast `CPUExecutionProvider`; letterbox, NMS i przeliczenie ramek zostają bez zmian;
3. po konwersji trzeba sprawdzić zgodność detekcji z PyTorch tym samym testem co dla CPU (FP16 może przesunąć
   pewności blisko progu 0,25).

## 6. Ograniczenia pomiaru

- Jedno uruchomienie na konfigurację; czasy na zdjęcie to średnie z 225–275 zdjęć, więc rozrzut jest mały
  (zdjecia2 i zdjecia3 dają te same wartości na zdjęcie z dokładnością ok. 2%), ale czasy całości mogą się różnić
  o kilka procent między uruchomieniami.
- Pomiar offline na zapisanych zdjęciach (cały przelot naraz). W locie zintegrowanym proces wizji dostaje zdjęcia
  co ok. 1 s; CPU i RAM procesu wizji w locie: rozdział dokumentacji Etapu 3 o profilowaniu.
- Model ładowany z ciepłego cache dysku; pierwsze uruchomienie po starcie systemu jest wolniejsze o kilka sekund
  (import PyTorch).
