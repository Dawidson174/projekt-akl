# Projekt AKL — dokumentacja końcowa (Etap 3)

Autonomiczny stałopłat z wizją komputerową w ArduPilot SITL: start z pasa → przeszukanie strefy → wykrycie celów
(człowiek i namiot) na zdjęciach robionych w locie → wyznaczenie ich położenia → zrzut ładunku na oba cele →
lądowanie na pasie. Dokument opisuje, **jak i dlaczego** działa całość po integracji Etapu 1 (wizja, geolokalizacja,
balistyka, planery) z Etapem 2 (misja w SITL). Szczegóły metod są w opisach etapów, do których prowadzą odnośniki:
[`etap1/docs/opis_etap1.md`](../etap1/docs/opis_etap1.md), [`etap2/docs/opis_etap2.md`](../etap2/docs/opis_etap2.md).

Wszystkie liczby pochodzą z plików w repozytorium (wyniki, logi przebiegów); źródło jest podane przy tabeli.

**Spis treści**
1. [Cel i architektura](#1-cel-i-architektura)
2. [Modele i uzasadnienia](#2-modele-i-uzasadnienia)
3. [Założenia i parametry](#3-założenia-i-parametry)
4. [Integracja: zdjęcia w locie → cele → aktualizacja misji](#4-integracja-zdjęcia-w-locie--cele--aktualizacja-misji)
5. [Procedury awaryjne](#5-procedury-awaryjne)
6. [Profilowanie i optymalizacja](#6-profilowanie-i-optymalizacja)
7. [Logi i odtworzenie misji](#7-logi-i-odtworzenie-misji)
8. [Ograniczenia](#8-ograniczenia)
9. [Wyniki](#9-wyniki)

---

## 1. Cel i architektura

**Cel:** oprogramowanie komputera pokładowego (docelowo NVIDIA Jetson) prowadzi całą misję z autopilotem
ArduPlane: samo planuje trasę, samo rozpoznaje cele na zdjęciach z kamery i samo aktualizuje misję w autopilocie.
Wymagania karty: misja nie może czekać w nieskończoność na wynik wizji, ładunki muszą zostać zrzucone zawsze
(w razie awarii na punkty zapasowe), każda decyzja musi być w logu, a obciążenie komputera pokładowego ma być małe.

```mermaid
flowchart TB
  subgraph POKLAD[komputer pokładowy]
    CAM[kamera<br/>etap3/camera.py<br/>zdjęcie wg pozycji samolotu] -->|Frame| VIS[proces wizji<br/>etap3/vision_worker.py<br/>detekcja → geolokalizacja → łączenie]
    VIS -->|VisionResult + VisionStatus<br/>heartbeat| SUP[nadzór wizji<br/>etap3/vision_supervisor.py<br/>limity czasu, wiarygodność]
    SUP -->|TargetDecision<br/>zawsze oba cele| RUN[program misji<br/>etap2/mission_runner.py<br/>maszyna stanów]
    RUN -->|ogon misji v2<br/>przelot zrzutowy| MB[etap2/mission_builder.py<br/>+ planery Etapu 1]
  end
  RUN <-->|MAVLink UDP 14551<br/>SERIAL1| AP[ArduPlane SITL]
  AP -->|pozycja, orientacja,<br/>wyzwalanie kamery| CAM
  AP -->|TCP 5760| MP[MAVProxy] -->|UDP 14550| QGC[QGroundControl / mapa]
  RUN --> LOG[runs/&lt;przebieg&gt;:<br/>log programu, events.jsonl,<br/>track.csv, misje, *.BIN]
```

![Architektura: przepływ danych między kamerą, wizją, nadzorem, programem misji i autopilotem](img/architektura.svg)

| element | proces | rola | szczegóły |
|---|---|---|---|
| kamera | program misji | dla każdego zdjęcia: pozycja i orientacja samolotu w chwili zdjęcia (z SITL) i obraz | rozdz. 4 |
| proces wizji | osobny proces | detekcja YOLO, geolokalizacja z niepewnością Monte Carlo, łączenie w cele, heartbeat | rozdz. 2, 4 |
| nadzór wizji | program misji | limity czasu, reguły wiarygodności, wybór „wizja albo punkt zapasowy” dla każdego celu | rozdz. 5 |
| program misji | główny proces | maszyna stanów Etapu 2, podmiana ogona misji w locie, failsafe baterii i łącza | [opis Etapu 2, rozdz. 2–3](../etap2/docs/opis_etap2.md#2-maszyna-stanów-mission_runnerpy) |
| autopilot | ArduPlane SITL | wykonuje misję; misja jest w każdej chwili kompletna (bezpieczny ogon) | [opis Etapu 2, rozdz. 3](../etap2/docs/opis_etap2.md#3-struktura-misji-i-uzasadnienie) |

**Dlaczego wizja w osobnym procesie:** awaria, zawieszenie albo przeciążenie detektora nie zatrzymuje programu
misji ani łącza z autopilotem; nadzór wykrywa to po heartbeacie i podejmuje decyzję awaryjną (rozdz. 5). Proces
wizji można ponownie uruchomić (lekki detektor ONNX Runtime jest gotowy po 0,8 s, rozdz. 6).

**Dlaczego bez czekania na wynik w pętli (`LOITER`):** misja startowa (v1) ma już ogon z przelotem zrzutowym na punkty
zapasowe i lądowaniem. Przed końcem przeszukiwania program liczy przelot zrzutowy na cele z wizji i podmienia ogon
(misja v2). Jeśli wynik nie zdąży, zostaje v1: ładunki są zrzucone, a misja nie czeka w nieskończoność
([opis Etapu 2, rozdz. 3](../etap2/docs/opis_etap2.md#3-struktura-misji-i-uzasadnienie)).

> **DO UZUPEŁNIENIA (integracja):** sposób komunikacji kamera → proces wizji → program misji (kolejka, port lub pliki),
> częstotliwość heartbeatu, polecenie uruchomienia (`etap3/run_integrated.sh`).

## 2. Modele i uzasadnienia

### 2.1. Detekcja celów
**YOLO26n** (2,5 M parametrów, 5 MB) dostrojony do dwóch klas (`mannequin`, `tent`) na zbiorze od prowadzącego:
wszystkie obrazy z obiektami + 1000 pustych, namiot powielony (klasa rzadsza), augmentacje pod zdjęcia lotnicze
o zmierzchu (obroty, jasność). Wejście **960 px**: przy 640 manekin (~60 px na zdjęciu 1920 px) kurczy się do
~20 px i jego mAP50 spada o 8 pkt, 1280 nie poprawia wyniku, a jest o 50% wolniejsze. Wynik na zbiorze testowym:
mAP50 = 0,93 (namiot 0,99, manekin 0,87). CLAHE (normalizacja jasności) wyłączone: na zdjęciach testowych dodawało
fałszywe alarmy. Szczegóły: [opis Etapu 1, rozdz. 2](../etap1/docs/opis_etap1.md#2-model-detekcji).

### 2.2. Geolokalizacja piksel → WGS84
Kamera otworkowa AR0234 (1920×1200 px, f = 8 mm = 2666,7 px; kadr 36,0 × 22,5 m na 50 m AGL). Promień przez środek
ramki obracany jest przez montaż kamery i orientację samolotu (yaw, pitch, roll) do układu NED i przecinany
z terenem (NMT GUGiK, siatka 25 m, 3 iteracje wysokości w punkcie celu). Montaż kamery i stałe przesunięcia
orientacji wyznaczono kalibracją (skupienie wielokrotnych obserwacji tego samego obiektu + punkt kontrolny na
ziemi). Niepewność pojedynczej detekcji: **Monte Carlo**, 200 próbek (GPS, wysokość, orientacja, piksel),
typowo σ ≈ 2,3 m (dominuje GPS). Zdjęcia odrzucane filtrem: |AGL − mediana| > 10 m, |roll| > 25°, |pitch| > 35°,
nieświeża pozycja. Szczegóły: [opis Etapu 1, rozdz. 3](../etap1/docs/opis_etap1.md#3-geolokalizacja-piksel--wgs84-srcgeopy).

### 2.3. Łączenie detekcji w cele
Osobno dla każdej klasy: **DBSCAN** w układzie lokalnym (eps 6 m), pozycja celu = średnia ważona `conf/σ²`.
Niepewność celu zawiera składnik GPS, który nie maleje z liczbą zdjęć (błąd GPS jest w przelocie w dużej części
systematyczny): **R95 ≈ 5 m** na obu przelotach testowych. Jeden obiekt klasy: wygrywa skupisko o największej sumie
pewności, reszta jest w logu jako odrzucona. Brak klasy → punkt zapasowy (rozdz. 5).
Szczegóły: [opis Etapu 1, rozdz. 4](../etap1/docs/opis_etap1.md#4-łączenie-detekcji-srcfusepy).

### 2.4. Balistyka ładunku
Punkt materialny 3D z **oporem kwadratowym względem powietrza** (wiatr), całkowanie RK4 (dt = 1 ms), opóźnienie
mechanizmu zwolnienia 0,2 s. Model próżniowy nie wystarcza: przy 20 m/s opór skraca zasięg o 6 m, więcej niż promień
celu. Przy 14 m/s i 50 m zasięg od komendy zwolnienia wynosi ok. 44 m. Największy wpływ na trafienie: prędkość nad
ziemią (3 m na 1 m/s) i parametry ładunku (założone). Wiatr w Etapie 2 i 3 pochodzi z estymaty autopilota (`WIND`).
Szczegóły: [opis Etapu 1, rozdz. 5](../etap1/docs/opis_etap1.md#5-model-ruchu-ładunku-srcballisticspy).

### 2.5. Przeszukiwanie
**Rozszerzająca się spirala „racetrack” od środka strefy**: pierwszy pas idzie wzdłuż osi przez środek (najbardziej
prawdopodobne miejsce obejrzane po 8 s), kolejne na przemian po obu stronach co 18 m (nakładanie kadrów 20%
w poprzek, 60% wzdłuż). Zakręty i pętle leżą poza strefą (pasy przedłużone 60 m przed strefą i 35 m za nią), bo
odstęp pasów 18 m jest mniejszy niż 2R zakrętu; zdjęcia robione w przechyleniu > 10° nie liczą się do pokrycia.
Pokrycie ze śladu lotu w SITL: 99,9–100%.
Szczegóły: [opis Etapu 1, rozdz. 6](../etap1/docs/opis_etap1.md#6-trasa-przeszukiwania-dla-stałopłata-srcsearch_plannerpy),
[opis Etapu 2, rozdz. 9.4](../etap2/docs/opis_etap2.md#94-pokrycie-strefy-diagnoza-dziur-i-poprawka).

### 2.6. Zrzut
**Oba zrzuty na jednej prostej**: kurs przez oba cele, punkty zwolnienia D_i = cel − wektor balistyczny (z wiatrem
prosta jest odsunięta o dryf, samolot leci z kątem znoszenia). Kolejność celów: krótsze dojście Dubinsa od końca
przeszukiwania. Prosta 150 m przed D1 (samolot zdąży się ustabilizować) i 30 m za D2. Zwolnienie wyzwala
`DO_SET_SERVO` w misji w chwili osiągnięcia D (przecięcie prostopadłej, promień akceptacji 0); średnie opóźnienie
pętli misji ArduPlane (10 Hz) jest skompensowane. Gdy wyjście serwa się nie zmieni, program wysyła komendę sam.
Szczegóły: [opis Etapu 1, rozdz. 7](../etap1/docs/opis_etap1.md#7-przelot-zrzutowy-oba-zrzuty-na-jednej-prostej-srcdrop_plannerpy),
[opis Etapu 2, rozdz. 4](../etap2/docs/opis_etap2.md#4-wyzwalanie-zrzutu-i-jego-błąd).

### 2.7. Start i lądowanie
Start: `NAV_TAKEOFF` wzdłuż osi pasa i wznoszenie na prostej do 50 m (punkt 450 m od środka pasa), bez skrętu nisko.
Lądowanie: dolot Dubinsa do osi pasa, `DO_LAND_START`, prosta 150 m, ścieżka schodzenia 6° z 30 m, `NAV_LAND` 30 m
za progiem; program sprawdza przed startem, czy przyziemienie i dobieg mieszczą się na pasie. Przy wietrze ≥ 3 m/s
start i lądowanie pod wiatr. Szczegóły: [opis Etapu 2, rozdz. 3](../etap2/docs/opis_etap2.md#3-struktura-misji-i-uzasadnienie).

## 3. Założenia i parametry

Pełne listy z komentarzami: `etap1/config.yaml`, `etap2/config.yaml`, `etap2/sitl/plane_params.parm`,
`etap3/config.yaml`. Najważniejsze:

| parametr | wartość | dlaczego |
|---|---|---|
| wysokość przeszukiwania i zrzutu | 50 m AGL (teren z NMT) | karta; kadr 36,0 × 22,5 m, manekin ~30 px na wejściu detektora |
| prędkość przelotowa / zakres | 14 m/s / 12–20 m/s | karta; `AIRSPEED_CRUISE`, `AIRSPEED_MIN/MAX` |
| przechylenie: limit / planowanie łuków | 30° / 25° (R = 42,9 m) | 5° rezerwy na korekty L1; przy planowaniu na limicie tor odbiegał od łuków |
| nakładanie kadrów w poprzek / wzdłuż | 20% (pasy co 18 m) / 60% (zdjęcie co 14,4 m ≈ 1 Hz) | pełne pokrycie przy krótkim czasie przeszukiwania (30% w poprzek: +27% czasu, +0,7 pkt pokrycia) |
| prosta przed strefą / za strefą | 60 m / 35 m | samolot wychodzi z pętli i wejścia w przechylenie przed strefą (pomiar w SITL) |
| wejście detektora | 960 px (prostokąt 960×608) | najlepsze mAP50 manekina; 640 gubi małe obiekty |
| próg pewności detekcji | 0,25 | do geolokalizacji i łączenia; wiarygodność celu ocenia dalej nadzór |
| wątki detektora na CPU | 1 (`detector.threads`) | −42% CPU na zdjęcie bez zmiany wyników (rozdz. 6) |
| Monte Carlo niepewności | 200 próbek, σ orientacji 1,5°, σ AGL 2 m, σ piksela 5 px | koszt 2–3 ms na przelot, więc mniejsza liczba próbek nic nie daje (rozdz. 6) |
| DBSCAN łączenia | eps 6 m, min. 1 obserwacja | ~2,5 σ pojedynczej detekcji; jedno skupisko na obiekt |
| ładunek | kula 0,5 kg, ⌀ 10 cm, Cd 0,47, opóźnienie 0,2 s | założenie (brak pomiaru rzeczywistego ładunku) |
| prosta przed D1 / za D2 | 150 m / 30 m | przy 80 m zrzut 1 w przechyleniu 10,5° (lot testowy 4) |
| promień akceptacji D1/D2 | 0 (przecięcie prostopadłej) | promień 1 m dał zwolnienie 1,24 m za wcześnie |
| podmiana ogona misji | na przedostatnim punkcie spirali, min. 6 s lotu do końca | decyzja w trakcie przeszukiwania, bez czekania |
| punkty zapasowe | środki zachodniej i wschodniej połowy strefy | najmniejsza średnia odległość do celu w danej połowie |
| bateria: program / autopilot | 10,8 V przez 2 s / 10,5 V przez 10 s | program reaguje pierwszy, autopilot działa także bez programu |
| utrata łącza z autopilotem | brak HEARTBEAT > 3 s, ponowne łączenie co 2 s | misja w autopilocie jest kompletna, `FS_GCS_ENABL 0` |
| progi i limity czasu nadzoru wizji | z `etap3/config.yaml` | **DO UZUPEŁNIENIA (failsafe):** wartości i uzasadnienie (rozdz. 5) |

**Założenia:** teren lokalnie płaski wokół celu (NMT co 25 m), kamera bez dystorsji, sztywny montaż kamery,
jeden człowiek i jeden namiot w strefie, lot poziomy ze stałą prędkością w chwili zrzutu, świat SITL zgodny z NMT
(baza terenu SITL generowana z tej samej siatki).

## 4. Integracja: zdjęcia w locie → cele → aktualizacja misji

**Kontrakt między modułami** (`etap3/contracts.py`, zmiany tylko za zgodą zespołu):

| struktura | pola | kto tworzy → kto używa |
|---|---|---|
| `Pose` | `lat, lon, alt_msl_m, alt_agl_m, roll_deg, pitch_deg, yaw_deg, t_utc` | kamera → wizja |
| `Frame` | `frame_id, image_path, pose_photo` (z metadanych zdjęcia), `pose_sitl` (stan SITL), `dist_m`, `ok`, `error` | kamera → wizja |
| `TargetEstimate` | `cls, lat, lon, sigma_m, cep50_m, r95_m, conf_max, conf_mean, n_obs` | wizja → nadzór |
| `VisionStatus` | `heartbeat_t, frames_in, frames_bad, detections, last_frame_t, last_error, alive` | wizja → nadzór |
| `VisionResult` | `targets` (dla każdej klasy cel albo brak), `status`, `t_utc` | wizja → nadzór |
| `TargetDecision` | `drop_targets` (**zawsze oba** cele), `source` (`vision` / `fallback`), `reasons`, `failsafe` | nadzór → program misji |

Przepływ: kamera (zdjęcie według pozycji samolotu w SITL) → proces wizji → `VisionResult` →
`VisionSupervisor.decide(...)` → `TargetDecision` → program misji liczy ogon misji v2 (przelot zrzutowy na
wybrane cele) i wgrywa go z weryfikacją odczytem.

> **DO UZUPEŁNIENIA (integracja):** skąd pochodzą zdjęcia w SITL (wybór zdjęcia z przelotów testowych według pozycji
> samolotu, `dist_m`), w którym stanie maszyny stanów zapada decyzja, jak wgrywana jest misja v2, polecenie
> uruchomienia lotu zintegrowanego i wynik lotu I1 (cele z wizji vs prawda, błąd zrzutu, czas).

## 5. Procedury awaryjne

Karta wymaga dla każdej sytuacji: sposobu wykrycia, decyzji, uzasadnienia i wyniku testu. Zasada nadrzędna (karta
4.1): **ładunki muszą zostać zrzucone zawsze**, w razie potrzeby na punkty zapasowe, a misja nie może czekać
w nieskończoność.

| sytuacja (karta) | wykrycie | decyzja | uzasadnienie | test |
|---|---|---|---|---|
| 4.1 limity czasu wizji | **DO UZUPEŁNIENIA (failsafe)** | | | F1 (SITL) |
| 4.1 awaria kamery | | | | F5 (SITL / test jedn.) |
| 4.1 awaria detekcji | | | | F7 (SITL) |
| 4.1 brak jednego celu | | punkt zapasowy dla brakującej klasy, drugi cel z wizji | ładunek zrzucony w połowie strefy, gdzie cel jest najbardziej prawdopodobny | F8 (SITL) |
| 4.1 brak obu celów | | oba punkty zapasowe (ogon v1) | jw. | test jedn. |
| 4.2 niska bateria (Etap 2) | `SYS_STATUS` < 10,8 V przez 2 s; autopilot: 10,5 V przez 10 s | `DO_LAND_START` (przerwanie, powrót, lądowanie) | dwie warstwy: program reaguje pierwszy, autopilot działa także bez programu | SITL Etapu 2: lądowanie na pasie |
| 4.2 niska bateria w locie zintegrowanym | jw. | jw. | jw. | F10 (SITL) |
| utrata łącza programu z autopilotem (Etap 2) | brak HEARTBEAT > 3 s | ponowne łączenie; autopilot kończy misję sam (ogon v1) | misja zawsze kompletna | SITL Etapu 2: zrzut na punkty zapasowe, lądowanie |

> **DO UZUPEŁNIENIA (failsafe):** rozdział `docs/rozdzialy/failsafe.md` (reguły, progi, wyniki testów jednostkowych
> i lotów F1, F5, F7, F8, F10 z odnośnikami do przebiegów).

Wyniki testów failsafe Etapu 2 w SITL: [opis Etapu 2, rozdz. 6](../etap2/docs/opis_etap2.md#6-failsafe).

## 6. Profilowanie i optymalizacja

Pełny raport: [`etap3/results/PROFILING.md`](../etap3/results/PROFILING.md), tabele:
[`etap3/results/profiling/TABELE.md`](../etap3/results/profiling/TABELE.md). Pomiar: pipeline Etapu 1 na obu
przelotach testowych (502 zdjęcia), czasy etapów, `cProfile`, szczyt RSS (`psutil`) i alokacji (`tracemalloc`),
CPU, 1/2/4 wątki, narzut logowania. Komputer pomiarowy: Apple M5, CPU. **Pomiarów na Jetsonie nie ma.**

**Najbardziej zasobożerny fragment: inferencja detektora** — ok. 85% czasu procesora przetwarzania na pokładzie,
54% czasu całości; geolokalizacja z Monte Carlo, łączenie, balistyka i planery razem < 0,7 s na przelot.

| konfiguracja detektora (zdjecia2) | czas na zdjęcie | CPU na zdjęcie | szczyt RSS | gotowość do 1. detekcji | cele |
|---|---|---|---|---|---|
| przed: PyTorch CPU, domyślnie 8 wątków | 32 ms | 93 ms | 637 MB | 1,6 s | odniesienie |
| ONNX Runtime przez ultralytics, model 960×960 (hipoteza) | 46 ms | 337 ms | 771 MB | 1,5 s | ≤ 0,1 m |
| **po: PyTorch CPU, 1 wątek** | 52 ms | **54 ms (−42%)** | 637 MB | 1,5 s | identyczne |
| **po: lekki detektor ONNX Runtime bez PyTorch, 960×608, 1 wątek** | 93 ms | 95 ms | **468 MB (−27%)** | **0,8 s** | identyczne |

- Zdjęcia przychodzą co ok. 1 s, więc opóźnienie inferencji (50–90 ms) nie ogranicza misji; liczy się czas procesora
  odbierany innym procesom, pamięć (na Jetsonie wspólna dla CPU i GPU) i czas ponownego uruchomienia wizji po awarii.
- Pierwotna hipoteza (ONNX Runtime zamiast PyTorch) została **odrzucona pomiarem**: istniejący model ONNX ma
  kwadratowe wejście (58% więcej pikseli), a ONNX Runtime na tym procesorze liczy wolniej.
- Lekki detektor ONNX Runtime (letterbox i NMS jak w ultralytics, test zgodności detekcji) jest też drogą na Jetsona:
  ten sam model ONNX → TensorRT FP16 (`trtexec --fp16` albo dostawca TensorRT w `onnxruntime-gpu`).

**Narzut logowania:** 1,7–3,3 ms na przelot przy pełnym logu (DEBUG), czyli < 0,02% czasu; jeden wpis INFO 4,4 µs,
WARNING 6,6 µs (natychmiastowy zapis), ERROR 41 µs (zapis + `fsync`). Logowanie zostaje pełne również w locie.

> **DO UZUPEŁNIENIA (profilowanie w locie, po locie I1):** CPU i RAM procesu wizji w locie zintegrowanym.

## 7. Logi i odtworzenie misji

**Format i zapis** (wspólny logger `etap1/src/logger.py`, karta rozdz. 5): każdy wpis ma czas UTC, czas od startu
programu, moduł, poziom i treść; każde uruchomienie ma osobny katalog. WARNING i ERROR są zapisywane natychmiast
(ERROR także `fsync`), pozostałe co 50 wpisów lub co 1 s, plus zapis przy wyjściu i przy sygnale przerwania, więc log
jest kompletny także po awarii. Moduły Etapu 3 logują pod nazwami `camera`, `vision`, `supervisor`, `faults`,
`profiling`.

**Pliki jednego przebiegu** (`etap2/runs/<data>_<nazwa>/`):

| plik | zawartość | do czego |
|---|---|---|
| `etap2.log` | log programu: stany, decyzje, failsafe, momenty z pełnym stanem samolotu | przebieg i przyczyny decyzji |
| `events.jsonl` | zdarzenia (zapis po każdym) | analiza programowa |
| `track.csv` | ślad 2 Hz ze stanem i fazą programu | mapa, pokrycie |
| `mission_v1.md`, `mission_v2.md` (+ `.waypoints`) | misja startowa i po podmianie ogona | co autopilot miał wykonać |
| `autopilot/*.BIN`, `mav.tlog` | log autopilota (niezależny od programu) | weryfikacja: zwolnienia (RCOU), przyziemienie |
| `report.md`, `map.html`, `profile.png` | raport po locie | odtwarzalny z plików przebiegu (`python -m etap2.report`) |

**Przykład odtworzenia** (lot Etapu 2, `etap2/runs/20261203_191718_01_dane_wejsciowe`; pełny opis:
[opis Etapu 2, rozdz. 7](../etap2/docs/opis_etap2.md#7-odtworzenie-przebiegu-misji-z-logów-przykład)):

1. **Fazy:** `grep "STAN:" etap2.log` — przejścia maszyny stanów z czasem autopilota i przyczyną
   (np. `t=348.6 SEARCH -> DROP_UPDATE`, `t=373.1 DROP_UPDATE -> DROP_PASS (ogon misji v2)`).
2. **Decyzje:** `grep -E "DECYZJA|Weryfikacja misji|FAILSAFE" etap2.log`.
3. **Co było w misji:** `mission_v2.md` — punkt D1 i `DO_SET_SERVO 6 1900` (zwolnienie ładunku 1).
4. **Zwolnienie według programu:** `grep "ZRZUT 1" etap2.log` — czas, pozycja, wysokość, kurs, prędkość
   i przewidywany punkt uderzenia (`t=402.235 s`, −0,51 m wzdłuż toru od D1).
5. **To samo z logu autopilota:** `python -m etap2.bin_analysis runs/<przebieg>` — `Passed waypoint #81`
   i zmiana wyjścia RCOU C6 1100 → 1900 µs przy `t = 402.255 s` (−0,23 m od D1); różnica z programem mieści się
   w oknie próbkowania 40 ms.
6. **Lądowanie:** w `.BIN` `Flare`, `SIM Hit ground`, `Auto disarmed`; w logu programu momenty przyziemienia,
   zatrzymania i rozbrojenia.

> **DO UZUPEŁNIENIA (integracja i failsafe, po lotach):** ten sam przykład na locie I1 (dodatkowo: `grep` po modułach `camera`,
> `vision`, `supervisor` — zdjęcia, detekcje, cele, decyzja nadzoru) i na jednym locie awaryjnym (wykrycie
> awarii, decyzja, zrzut na punkt zapasowy, lądowanie).

## 8. Ograniczenia

- **Brak pomiarów na komputerze docelowym (Jetson).** Profilowanie wykonano na CPU komputera deweloperskiego;
  ścieżka ONNX → TensorRT FP16 jest przygotowana, ale nie sprawdzona.
- **Czas przeszukiwania przy wietrze:** przy 4–7 m/s przeszukiwanie trwa o 44–111% dłużej (większy promień
  zakrętów nad ziemią przy zachowaniu pełnego pokrycia); kryterium czasu przeszukiwania nie jest wtedy spełnione
  ([wyniki Etapu 2](../etap2/results/SCENARIOS.md)).
- **Start z miejsca postoju tylko w SITL:** kolejny lot na tym samym procesie SITL startuje z miejsca, w którym
  samolot zatrzymał się po lądowaniu, a nie ze środka pasa. Przebiegi oceniane startują po świeżym uruchomieniu SITL.
- **Zdjęcia w locie pochodzą z przelotów testowych** (wielowirnikowiec, inna wysokość i orientacja niż stałopłat
  w SITL), dobierane według pozycji samolotu. Położenie manekina wyznaczone z tych zdjęć i położenie przyjęte
  w danych wejściowych misji różnią się. **DO UZUPEŁNIENIA (integracja):** wartość rozbieżności i jej wpływ na wynik.
- **Testy awarii tylko częściowo w SITL:** F1, F5, F7, F8, F10 w SITL, pozostałe przypadki testami jednostkowymi.
- **Model ładunku i świat SITL:** parametry ładunku założone, model fizyczny `plane` to typowy model SITL, a nie
  konkretny płatowiec; dobieg i przyziemienie trzeba zmierzyć od nowa dla prawdziwego samolotu.
- **Geolokalizacja:** błąd bezwzględny ograniczony przez GPS (R95 ≈ 5 m), brak kalibracji dystorsji obiektywu,
  kalibracja montażu kamery z jednego punktu kontrolnego (dla innego samolotu i montażu trzeba ją powtórzyć).

## 9. Wyniki

### 9.1. Etap 2: misja w SITL (16 przebiegów, ten sam kod)
Źródło: [`etap2/results/SCENARIOS.md`](../etap2/results/SCENARIOS.md).

| grupa scenariuszy | wynik | pokrycie | przewidywany błąd trafienia | uwagi |
|---|---|---|---|---|
| 01–08: cele z danych, zamienione, losowe, blisko siebie (13 i 6 m), przy krawędzi, prosta prostopadła, jeden cel | 8 × SUKCES, kryteria spełnione | 100% | 0,14–0,83 m | przy 6 m: dwa przeloty zrzutowe; jeden cel: punkt zapasowy |
| 10–14: wiatr 4 m/s (boczny, czołowy, w plecy), 7 m/s, turbulencja | 5 × SUKCES | 99,9–100% | 0,19–1,45 m | niespełnione kryterium czasu przeszukiwania (rozdz. 8) |
| bateria (program / autopilot) | przerwanie i lądowanie na pasie | — | — | failsafe 4.2 |
| utrata łącza | SUKCES, zrzut na punkty zapasowe | 100% | 0,26 i 1,18 m | ogon v1 |

Kryterium błędu trafienia: ≤ 5 m. Lądowanie: przyziemienie na pasie we wszystkich przebiegach.

### 9.2. Integracja
> **DO UZUPEŁNIENIA (integracja):** lot I1 (i I2): cele z wizji (położenie, R95, liczba obserwacji) vs położenie
> w danych, punkty zrzutu, błędy zwolnień i przewidywane trafienia, czas misji, lądowanie.

### 9.3. Failsafe
> **DO UZUPEŁNIENIA (failsafe):** F1, F5, F7, F8, F10: wykrycie (po ilu sekundach), decyzja, źródło celów (wizja / punkt
> zapasowy), zrzut, lądowanie; wyniki testów jednostkowych.

### 9.4. Profilowanie
Rozdz. 6: inferencja detektora zoptymalizowana (−42% CPU na zdjęcie albo −27% RAM i 2× szybszy start, te same
cele), narzut logowania < 0,02%.
