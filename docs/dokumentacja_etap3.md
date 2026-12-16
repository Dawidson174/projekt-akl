# Projekt AKL — dokumentacja końcowa (Etap 3)

**Autorzy:** Dawid Zieliński, Aleksander Terlikowski, Krzysztof Terebiński (Politechnika Poznańska)

Autonomiczny stałopłat z wizją komputerową w ArduPilot SITL: start z pasa → przeszukanie strefy → wykrycie celów
(człowiek i namiot) na zdjęciach robionych w locie → wyznaczenie ich położenia → zrzut ładunku na oba cele →
lądowanie na pasie. Dokument opisuje, **jak i dlaczego** działa całość po integracji Etapu 1 (wizja, geolokalizacja,
balistyka, planery) z Etapem 2 (misja w SITL). Szczegóły metod są w opisach etapów, do których prowadzą odnośniki:
[`etap1/docs/opis_etap1.md`](../etap1/docs/opis_etap1.md), [`etap2/docs/opis_etap2.md`](../etap2/docs/opis_etap2.md).

Wszystkie liczby pochodzą z plików w repozytorium (wyniki, logi przebiegów).

**Spis treści**
1. [Cel i architektura](#1-cel-i-architektura)
2. [Modele i uzasadnienia](#2-modele-i-uzasadnienia)
3. [Założenia i parametry](#3-założenia-i-parametry)
4. [Integracja: zdjęcia w locie → cele → aktualizacja misji](#4-integracja-zdjęcia-w-locie--cele--aktualizacja-misji)
5. [Procedury awaryjne](#5-procedury-awaryjne)
6. [Profilowanie i optymalizacja](#6-profilowanie-i-optymalizacja)
7. [Logi i odtworzenie misji](#7-logi-i-odtworzenie-misji)
8. [Ograniczenia i możliwe usprawnienia](#8-ograniczenia-i-możliwe-usprawnienia)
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
| kamera | program misji | w SEARCH co 1 s czasu autopilota najbliższe zdjęcie z przelotu testowego do pozycji samolotu w SITL (≤ 30 m, każde raz); poza zdjęcia z jego metadanych, poza SITL do logu | rozdz. 4 |
| proces wizji | osobny proces | detekcja YOLO, geolokalizacja z niepewnością Monte Carlo, łączenie w cele, heartbeat | rozdz. 2, 4 |
| nadzór wizji | program misji | limity czasu, reguły wiarygodności, wybór „wizja albo punkt zapasowy” dla każdego celu | rozdz. 5 |
| program misji | główny proces | maszyna stanów Etapu 2, podmiana ogona misji w locie, failsafe baterii i łącza | [opis Etapu 2, rozdz. 2–3](../etap2/docs/opis_etap2.md#2-maszyna-stanów-mission_runnerpy) |
| autopilot | ArduPlane SITL | wykonuje misję; misja jest w każdej chwili kompletna (bezpieczny ogon) | [opis Etapu 2, rozdz. 3](../etap2/docs/opis_etap2.md#3-struktura-misji-i-uzasadnienie) |

**Dlaczego wizja w osobnym procesie:** awaria, zawieszenie albo przeciążenie detektora nie zatrzymuje programu
misji ani łącza z autopilotem; nadzór wykrywa to po heartbeacie, zabija zawieszony proces i podejmuje decyzję
awaryjną (rozdz. 5). Procesu nie uruchamiamy ponownie: w kilkuminutowym przeszukiwaniu restart daje mało czasu na
nowe obserwacje, a punkty zapasowe dają przewidywalny wynik (lekki detektor ONNX Runtime gotowy po 0,8 s, rozdz. 6,
umożliwia restart jako dalsze usprawnienie).

**Dlaczego bez czekania na wynik w pętli (`LOITER`):** misja startowa (v1) ma już ogon z przelotem zrzutowym na punkty
zapasowe i lądowaniem. Przed końcem przeszukiwania program liczy przelot zrzutowy na cele z wizji i podmienia ogon
(misja v2). Jeśli wynik nie zdąży, zostaje v1: ładunki są zrzucone, a misja nie czeka w nieskończoność
([opis Etapu 2, rozdz. 3](../etap2/docs/opis_etap2.md#3-struktura-misji-i-uzasadnienie)).

**Komunikacja:** kamera i nadzór działają w procesie programu misji (wołane w każdym kroku jego pętli, bez blokowania),
wizja w osobnym procesie `multiprocessing` (`spawn`). Dwie kolejki: klatki → wizja (ograniczona do 32; gdy wizja nie
nadąża, klatka jest pomijana z wpisem w logu) i wizja → program misji (`VisionResult` po każdej klatce z detekcją,
`VisionStatus` z heartbeatem co 0,5 s z pętli detekcji). Łącze z autopilotem bez zmian: MAVLink UDP 14551. Wizja ma
własny log `vision.log` w katalogu przebiegu. Uruchomienie lotu zintegrowanego (SITL + program + raport):

```bash
etap3/run_integrated.sh --dataset zdjecia2 --speedup 4 --map --name I1     # lot pokazowy
etap3/run_flights.sh --speedup 4                                            # I1, F1, F5, F7, F8, F10, I2
python -m etap3.check_system                                                # kontrola środowiska
```
Bez `targets_provider` program misji działa dokładnie jak w Etapie 2. Środowisko na Windows: WSL2 + Ubuntu 24.04
(`etap3/wsl/setup_wsl.ps1`), na macOS/Linux bez zmian. Szczegóły: [rozdział „Integracja”](rozdzialy/integracja.md) (w PDF: załącznik A).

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
| brak klatek z kamery | 10 s | kamera ~1 klatka/s; 10 s = ok. 140 m lotu, dłużej niż przerwa na zakręcie spirali |
| heartbeat procesu wizji | co 0,5 s, limit 5 s | 5 pominiętych z rzędu wyklucza chwilowe obciążenie (inferencja 30–90 ms na zdjęcie) |
| termin decyzji | ≤ 10 s, z rezerwą 6 + 4 s czasu autopilota przed końcem przeszukiwania | misja nie czeka; zostaje czas na liczenie i wgranie ogona v2 |
| wiarygodność celu z wizji | pewność ≥ 0,5, R95 ≤ 10 m, ≥ 2 obserwacje, w strefie + 15 m | cele Etapu 1: pewność 0,82–0,90, R95 ≈ 5 m; pojedyncza detekcja może być fałszywa |
| kamera w SITL | najbliższe zdjęcie ≤ 30 m od samolotu, każde raz | ok. 2 s lotu; kadr 36 × 22,5 m; powtórne zdjęcie zaniżałoby R95 |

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

**Zdjęcia w SITL** (karta: „zdjęcia testowe powiązane z pozycją samolotu”): w SEARCH, co 1 s czasu autopilota, kamera
bierze pozycję samolotu z SITL i podaje najbliższe jeszcze niepodane zdjęcie przelotu testowego, jeśli leży ≤ 30 m od
samolotu (w lotach mediana 4,2–4,7 m). Geolokalizacja liczy z pozy zapisanej przy zdjęciu (metadane), bo piksel celu
wynika z tego, gdzie była kamera, która zrobiła zdjęcie; poza SITL i odległość trafiają do logu (`KLATKA`, `ZDJĘCIE`
z pełnym stanem samolotu). Proces wizji używa kodu i parametrów Etapu 1: na wszystkich zdjęciach przelotu daje
cele identyczne z Etapem 1 (0,0 m, test `test_vision_pipeline_real_photos_matches_stage1`).

**Decyzja i aktualizacja misji:** w DROP_UPDATE (przedostatni punkt spirali, ok. 26 s autopilota przed końcem
przeszukiwania) nadzór czeka na komplet wiarygodnych celów najwyżej do terminu (pętla programu misji działa dalej),
`TargetDecision` trafia do `MissionBuilder.replace_tail` (źródło w misji: „cel z wizji” / „punkt zapasowy”), ogon v2
jest liczony z wiatrem z autopilota i wgrywany z weryfikacją odczytem; przy niepowodzeniu zostaje v1. Po decyzji proces
wizji jest zatrzymywany.

**Lot I1** (`zdjecia2`, ×4, `etap2/runs/20261214_221530_I1`): oba cele z wizji — manekin 0,5 m, namiot 0,1 m od celów
Etapu 1 (R95 5,5 i 5,0 m); decyzja 26 s autopilota przed końcem przeszukiwania bez czekania; przewidywany błąd
trafienia 0,5 i 1,5 m; lądowanie na pasie, misja 559 s czasu autopilota. Wszystkie kryteria spełnione (rozdz. 9.2).
Szczegóły: [rozdział „Integracja”](rozdzialy/integracja.md) (w PDF: załącznik A).

## 5. Procedury awaryjne

Karta wymaga dla każdej sytuacji: sposobu wykrycia, decyzji, uzasadnienia i wyniku testu. Zasada nadrzędna (karta
4.1): **ładunki muszą zostać zrzucone zawsze**, w razie potrzeby na punkty zapasowe, a misja nie może czekać
w nieskończoność.

| sytuacja (karta) | wykrycie | decyzja | uzasadnienie | test |
|---|---|---|---|---|
| 4.1 awaria kamery: brak klatek | brak klatki > 10 s (`CAMERA_NO_FRAMES`) | decyzja z tym, co wizja zdążyła wyznaczyć; bez wyniku — oba punkty zapasowe | misja nie czeka na kamerę | **F1 (SITL)** ✅ |
| 4.1 awaria kamery: klatki uszkodzone, zawieszenie strumienia | kontrola JPEG i jasności (`frames_bad`); brak klatek > 10 s | jak przy braku wykrycia / F1 | skutek dla misji jak F1 / F8 | **F2, F4, F3 (SITL)** ✅ |
| 4.1 zawieszenie procesu detekcji | heartbeat starszy niż 5 s (`VISION_HANG`) | zabicie procesu, bez restartu; punkty zapasowe (albo cele sprzed awarii, jeśli wiarygodne) | zawieszony proces nie odda wyniku | **F5 (SITL)** ✅ + test z prawdziwym procesem |
| 4.1 awaria procesu detekcji | proces nie żyje (`VISION_CRASH`) | jw. | jw. | **F6 (SITL)** ✅ (`exit 1`) + testy jedn. (wyjątek) |
| 4.1 limit czasu na wynik | termin w DROP_UPDATE (≤ 10 s, rezerwa 10 s autopilota) | brakujące cele — punkty zapasowe | karta: misja nie może czekać w nieskończoność | F1, F7, F8 (SITL) |
| 4.1 brak jednego celu / cel niewiarygodny | brak klasy albo pewność < 0,5, R95 > 10 m, < 2 obserwacji, poza strefą | ten cel z wizji + punkt zapasowy drugiego | karta 4.1; ładunek w połowie strefy, gdzie cel najbardziej prawdopodobny | **F7, F9 (SITL)** ✅ |
| 4.1 brak obu celów | brak obu klas | oba punkty zapasowe | karta 4.1: ładunki zawsze zrzucone | **F8 (SITL)** ✅ |
| 4.2 niska bateria (Etap 2) | `SYS_STATUS` < 10,8 V przez 2 s; autopilot: 10,5 V przez 10 s | `DO_LAND_START` (przerwanie, powrót, lądowanie) | dwie warstwy: program reaguje pierwszy, autopilot działa także bez programu | SITL Etapu 2: lądowanie na pasie |
| 4.2 niska bateria w locie zintegrowanym | jw. | jw.; nadzór wizji kończy pracę (zrzutu nie będzie) | jw. | **F10 (SITL)** ✅ |
| utrata łącza programu z autopilotem (Etap 2) | brak HEARTBEAT > 3 s | ponowne łączenie; autopilot kończy misję sam (ogon v1) | misja zawsze kompletna | SITL Etapu 2: zrzut na punkty zapasowe, lądowanie |

Reguły, progi z uzasadnieniem, wstrzykiwanie awarii (`--inject-*`, `etap3/faults.py`) i testy jednostkowe:
[rozdział „Procedury awaryjne wizji”](rozdzialy/failsafe.md) (w PDF: załącznik B). Wyniki lotów F1–F10 z czasami wykrycia i decyzji:
[`etap3/results/FAILSAFE.md`](../etap3/results/FAILSAFE.md) i rozdz. 9.3.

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

**W locie zintegrowanym** (pomiar `psutil` co 1 s w czasie przeszukiwania, `integration.md` przebiegów F7, F8, I2;
SITL ×4, PyTorch CPU, komputer deweloperski w WSL2): proces wizji średnio 145–157% jednego rdzenia (p95 360–430%),
RSS ok. 580 MB (maks. ok. 610 MB). Przy ×4 kamera podaje 4 zdjęcia na sekundę rzeczywistą, więc w czasie
rzeczywistym obciążenie jest ok. 4 razy mniejsze (≈ 40% rdzenia). Po decyzji proces wizji jest zatrzymywany.

## 7. Logi i odtworzenie misji

**Format i zapis** (wspólny logger `etap1/src/logger.py`, karta rozdz. 5): każdy wpis ma czas UTC, czas od startu
programu, moduł, poziom i treść; każde uruchomienie ma osobny katalog. WARNING i ERROR są zapisywane natychmiast
(ERROR także `fsync`), pozostałe co 50 wpisów lub co 1 s, plus zapis przy wyjściu i przy sygnale przerwania, więc log
jest kompletny także po awarii. Moduły Etapu 3 logują pod nazwami `camera`, `integration`, `supervisor`, `faults`
(log programu misji) i `vision` (proces wizji, osobny plik `vision.log`), profilowanie pod `profiling`.

**Pliki jednego przebiegu** (`etap2/runs/<data>_<nazwa>/`):

| plik | zawartość | do czego |
|---|---|---|
| `etap2.log` | log programu: stany, decyzje, failsafe, momenty z pełnym stanem samolotu | przebieg i przyczyny decyzji |
| `events.jsonl` | zdarzenia (zapis po każdym) | analiza programowa |
| `track.csv` | ślad 2 Hz ze stanem i fazą programu | mapa, pokrycie |
| `mission_v1.md`, `mission_v2.md` (+ `.waypoints`) | misja startowa i po podmianie ogona | co autopilot miał wykonać |
| `autopilot/*.BIN`, `mav.tlog` | log autopilota (niezależny od programu) | weryfikacja: zwolnienia (RCOU), przyziemienie |
| `report.md`, `map.html`, `profile.png` | raport po locie | odtwarzalny z plików przebiegu (`python -m etap2.report`) |
| `vision.log` | log procesu wizji: `DET` (klasa, pewność, ramka, zdjęcie), `GEO` (współrzędne z niepewnością), `CEL`, `WYNIK WIZJI` | wyniki detekcji i cele |
| `integration.md`, `integration.json` | klatki, cele z wizji vs Etap 1 vs dane misji, decyzja nadzoru, zasoby wizji, kryteria | ocena lotu zintegrowanego |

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

**Lot zintegrowany I1** (`etap2/runs/20261214_221530_I1`):

1. **Fazy:** `grep "STAN:" etap2.log` — `t=147 s TRANSIT -> SEARCH`, potem DROP_UPDATE, DROP_PASS, `LANDED` (t = 559 s).
2. **Zdjęcia:** `grep "ZDJĘCIE" etap2.log` — każde zdjęcie z pełnym stanem samolotu w SITL; `grep "KLATKA" etap2.log` —
   plik, odległość zdjęcie–samolot, poza SITL i poza zdjęcia (125 zdjęć, mediana 4,5 m).
3. **Detekcje i cele:** `grep -E "DET|GEO|CEL|WYNIK WIZJI" vision.log` — klasa, pewność, ramka, nazwa zdjęcia,
   współrzędne z niepewnością, cel z R95 po każdej klatce z detekcją.
4. **Decyzja nadzoru:** `grep -E "Nadzór wizji|DECYZJA NADZORU|FAILSAFE" etap2.log` — termin decyzji i „oba cele
   z wizji” z przyczynami (pewność, R95, obserwacje); w `events.jsonl` zdarzenie `vision_decision`.
5. **Misja v2:** `grep "DECYZJA: ogon misji" etap2.log` i `mission_v2.md` — D1/D2 policzone na cele z wizji
   (źródło „cel z wizji”).
6. **Zwolnienia i lądowanie:** jak w przykładzie Etapu 2 (`ZRZUT`, `.BIN`); wynik zbiorczy w `integration.md`.

**Lot awaryjny F5** (`etap2/runs/20261214_222058_F5`, zawieszenie detekcji):
`grep -E "AWARIA WSTRZYKNIĘTA" vision.log` — chwila zawieszenia (pierwsza klatka); `grep -E "FAILSAFE|DECYZJA" etap2.log`
— `FAILSAFE VISION_HANG` (heartbeat nieświeży 5,0 s, proces zabity `terminate`), potem `FAILSAFE DECYZJA: oba punkty
zapasowe` z przyczyną; `mission_v2.md` — D1/D2 na punktach zapasowych; `ZRZUT 1/2` i `LANDED` jak wyżej.

## 8. Ograniczenia i możliwe usprawnienia

**Ograniczenia:**


- **Brak pomiarów na komputerze docelowym (Jetson).** Profilowanie wykonano na CPU komputera deweloperskiego;
  ścieżka ONNX → TensorRT FP16 jest przygotowana, ale nie sprawdzona.
- **Czas przeszukiwania przy wietrze:** przy 4–7 m/s przeszukiwanie trwa o 44–111% dłużej (większy promień
  zakrętów nad ziemią przy zachowaniu pełnego pokrycia); kryterium czasu przeszukiwania nie jest wtedy spełnione
  ([wyniki Etapu 2](../etap2/results/SCENARIOS.md)).
- **Start z miejsca postoju tylko w SITL:** kolejny lot na tym samym procesie SITL startuje z miejsca, w którym
  samolot zatrzymał się po lądowaniu, a nie ze środka pasa. Przebiegi oceniane startują po świeżym uruchomieniu SITL.
- **Zdjęcia w locie pochodzą z przelotów testowych** (wielowirnikowiec, inna wysokość i orientacja niż stałopłat
  w SITL), dobierane według pozycji samolotu. Położenie manekina wyznaczone z tych zdjęć i położenie przyjęte
  w danych wejściowych misji różnią się: manekin 66,0 m (`zdjecia2`) i 98,9 m (`zdjecia3`), namiot 0,0 m i 23,8 m.
  W locie zintegrowanym zrzut idzie na cel z wizji (zgodny z Etapem 1 do 0,5 m), więc rozbieżność nie wpływa na
  trafienie w cel widoczny na zdjęciach; danych wejściowych nie zmienialiśmy, raport podaje obie odległości.
- **Chwilowe przerwy telemetrii przy SITL ×4:** zwolnienie w przerwie danych (okno > 0,5 s) program oznacza jako
  niepewne; ocena trafienia pochodzi wtedy z logu `.BIN` autopilota (I1, F7: po 1 zwolnieniu).
- **Awarie wstrzykiwane programowo:** wszystkie sytuacje z karty 4.1 i 4.2 sprawdzono w SITL (F1–F10), ale awarie
  są symulowane w programie (brak klatek, uszkodzone pliki, zawieszenie, `exit 1`), a nie na prawdziwej kamerze.
- **Model ładunku i świat SITL:** parametry ładunku założone, model fizyczny `plane` to typowy model SITL, a nie
  konkretny płatowiec; dobieg i przyziemienie trzeba zmierzyć od nowa dla prawdziwego samolotu.
- **Geolokalizacja:** błąd bezwzględny ograniczony przez GPS (R95 ≈ 5 m), brak kalibracji dystorsji obiektywu,
  kalibracja montażu kamery z jednego punktu kontrolnego (dla innego samolotu i montażu trzeba ją powtórzyć).

**Analiza błędów** (loty SITL, rozdz. 9): przewidywany błąd trafienia 0,0–1,5 m (kryterium 5 m) wynika głównie
z odchyłki toru od prostej zrzutowej i z chwili zwolnienia (pętla misji ArduPlane 10 Hz); błąd położenia celu z wizji
względem Etapu 1 to 0,1–1,0 m, a jego niepewność bezwzględna (R95 ≈ 5 m) pochodzi z GPS zdjęć. Największe ryzyko dla
trafienia w prawdziwy obiekt to więc błąd geolokalizacji (GPS, montaż kamery), a nie wykonanie zrzutu.

**Możliwe usprawnienia:**
- **Jetson:** detektor ONNX → TensorRT FP16 na GPU i pomiar zasobów na komputerze docelowym (ścieżka przygotowana).
- **Restart procesu wizji** po awarii, gdy do decyzji zostało dość czasu (lekki detektor ONNX gotowy po 0,8 s).
- **Prawdziwa kamera** zamiast zdjęć testowych: wyzwalanie zdjęć z autopilota (`CAMERA_FEEDBACK`) i poza z chwili
  wykonania zdjęcia; wtedy test zawieszenia strumienia na sprzęcie.
- **Dokładniejsze cele:** filtr Kalmana / ważenie obserwacji po geometrii (wysokość, przechylenie), kalibracja
  dystorsji obiektywu, kilka punktów kontrolnych do kalibracji montażu kamery.
- **Wiatr:** krótsze przeszukiwanie przy silnym wietrze (pasy z wiatrem / pod wiatr, mniejsze nakładanie przy
  stabilnym przechyleniu) i estymata wiatru z ostatnich prostych zamiast średniej z okna.
- **Decyzja wcześniej:** podmiana ogona misji, gdy oba cele są wiarygodne przed końcem spirali, zamiast zawsze na
  przedostatnim punkcie (krótsza misja).

## 9. Wyniki

### 9.1. Etap 2: misja w SITL (16 przebiegów, ten sam kod)

| grupa scenariuszy | wynik | pokrycie | przewidywany błąd trafienia | uwagi |
|---|---|---|---|---|
| 01–08: cele z danych, zamienione, losowe, blisko siebie (13 i 6 m), przy krawędzi, prosta prostopadła, jeden cel | 8 × SUKCES, kryteria spełnione | 100% | 0,14–0,83 m | przy 6 m: dwa przeloty zrzutowe; jeden cel: punkt zapasowy |
| 10–14: wiatr 4 m/s (boczny, czołowy, w plecy), 7 m/s, turbulencja | 5 × SUKCES | 99,9–100% | 0,19–1,45 m | niespełnione kryterium czasu przeszukiwania (rozdz. 8) |
| bateria (program / autopilot) | przerwanie i lądowanie na pasie | — | — | failsafe 4.2 |
| utrata łącza | SUKCES, zrzut na punkty zapasowe | 100% | 0,26 i 1,18 m | ogon v1 |

Kryterium błędu trafienia: ≤ 5 m. Lądowanie: przyziemienie na pasie we wszystkich przebiegach.

### 9.2. Integracja
Loty w SITL ×4, bez wiatru.

| lot | zdjęcia podane / przetworzone | manekin z wizji vs Etap 1 | namiot z wizji vs Etap 1 | błąd trafienia (przewidywany) | wynik |
|---|---|---|---|---|---|
| I1 (zdjecia2) | 125 / 113 | 0,5 m (R95 5,5 m, 3 obs.) | 0,1 m (R95 5,0 m, 6 obs.) | 0,5 i 1,5 m | ✅ wszystkie kryteria |
| I2 (zdjecia3) | 117 / 116 | 0,1 m (R95 5,2 m, 3 obs.) | 0,3 m (R95 5,7 m, 2 obs.) | 0,4 i 0,8 m | ✅ wszystkie kryteria |

W obu lotach oba cele pochodzą z wizji, decyzja zapadła 26 s czasu autopilota przed końcem przeszukiwania (bez
czekania), samolot wylądował na pasie i został rozbrojony (misja 559 s i 552 s czasu autopilota).

Kryteria ustalone przed lotami (`etap3/config.yaml`): sukces misji, oba cele z wizji, cel z wizji ≤ R95 + 2 m od celu
Etapu 1, przewidywany błąd trafienia ≤ 5 m, decyzja przed końcem przeszukiwania.

### 9.3. Failsafe
Czasy wykrycia liczone od wejścia w SEARCH, w sekundach rzeczywistych (×4 = czas autopilota).

| lot | awaria | wykrycie | decyzja (źródło celów) | zrzuty, błąd trafienia | lądowanie |
|---|---|---|---|---|---|
| F1 | brak klatek od początku | brak klatek po 10,0 s | oba punkty zapasowe (po terminie) | oba: 0,8 i 1,1 m | ✅ na pasie |
| F2 | klatki ucięte (JPEG) | każda klatka odrzucona | oba punkty zapasowe (po terminie) | oba: 1,3 i 0,2 m | ✅ na pasie |
| F3 | zawieszenie strumienia | brak klatek po 10,0 s | oba punkty zapasowe (po terminie) | oba: 1,3 i 0,1 m | ✅ na pasie |
| F4 | klatki czarne | każda klatka odrzucona | oba punkty zapasowe (po terminie) | oba: 1,0 i 0,2 m | ✅ na pasie |
| F5 | zawieszenie detekcji | brak heartbeatu 4,9 s, proces zabity | oba punkty zapasowe, bez czekania | oba: 0,3 i 0,0 m | ✅ na pasie |
| F6 | awaria procesu (exit 1) | proces nie żyje, 25 ms | oba punkty zapasowe, bez czekania | oba: 0,2 i 0,1 m | ✅ na pasie |
| F7 | brak namiotu | namiot niewykryty | manekin z wizji + punkt zapasowy namiotu | oba: 0,9 i 0,3 m | ✅ na pasie |
| F8 | brak obu celów | oba niewykryte | oba punkty zapasowe (po terminie) | oba: 1,4 i 0,1 m | ✅ na pasie |
| F9 | niewiarygodne dane (R95 > 2 m) | oba cele niewiarygodne | oba punkty zapasowe (po terminie) | oba: 0,3 i 0,4 m | ✅ na pasie |
| F10 | niska bateria | 10,27 V < 10,8 V przez 2 s | przerwanie misji, powrót nad pas | brak (przerwanie przed zrzutem) | ✅ na pasie |

Kody w logu: F1 i F3 `CAMERA_NO_FRAMES`, F2 i F4 odrzucone klatki (`frames_bad`), F5 `VISION_HANG`, F6 `VISION_CRASH`, F7 `FALLBACK_TENT`, F8 `FALLBACK_MANNEQUIN` i `FALLBACK_TENT`
(oba z `NO_RESULT_BY_DEADLINE`), F10 `FAILSAFE BATERIA` i `MAV_CMD_DO_LAND_START` (przyjęte); po przerwaniu nadzór
wizji kończy pracę. Wszystkie kryteria lotów spełnione.

Testy jednostkowe nadzoru, wstrzykiwania i integracji: 64 (`etap3/tests`), w tym zawieszenie i awaria prawdziwego
procesu wizji; testy Etapu 1 i 2 przechodzą bez zmian zachowania (68 i 101 w Linuksie; na Windows 89 z Etapu 2, bo
12 testów wymaga basha albo SITL).

### 9.4. Profilowanie
Rozdz. 6: inferencja detektora zoptymalizowana (−42% CPU na zdjęcie albo −27% RAM i 2× szybszy start, te same
cele), narzut logowania < 0,02%.
