# AKL Etap 1 — opis rozwiązania

Detekcja celów (człowiek/manekin, namiot), wyznaczanie ich współrzędnych WGS84, model ruchu ładunku,
trasa przeszukiwania dla stałopłata (spirala od środka strefy, misja ArduPilot) i przelot zrzutowy z oboma
zrzutami na jednej prostej. Wszystkie liczby w tym dokumencie pochodzą z plików wygenerowanych przez kod
(`results/…`); tam, gdzie czegoś nie dało się wiarygodnie wyznaczyć, jest to napisane wprost.

## 1. Dane wejściowe i ich weryfikacja

**Zbiór treningowy** (`train_data/`, eksport Roboflow YOLO, klasy `0=mannequin`, `1=tent`):

| podzbiór | obrazy | puste (tło) | instancje manekin | instancje namiot |
|---|---|---|---|---|
| train | 4609 | 3332 | 2034 | 1038 |
| valid | 1229 | 915 | 453 | 276 |
| test | 655 | 474 | 407 instancji łącznie (walidator) | |

Uwaga: wstępne liczniki instancji z polecenia (1262 / 534) były zaniżone — część plików etykiet nie kończy
się znakiem nowej linii, więc `cat *.txt | awk` sklejał wiersze. Liczby powyżej policzono parserem
(train) i walidatorem Ultralytics (valid). 4 etykiety są wielokątami (segmentacja) — Ultralytics zamienia je
na prostokąty. Obrazy: 4069 `IMG_*` 1920×1200 (ta sama kamera co dane testowe), 540 `DJI_*` (3840×2160,
5280×3956). Mediana rozmiaru manekina na `IMG_*`: 62×51 px, namiotu 116×113 px.

**Przeloty testowe** `zdjecia2` (276 zdjęć) i `zdjecia3` (226 zdjęć), zdjęcia co 1,0 s; `geo.txt` jest
identyczny z pozycjami z `telemetry.jsonl` (różnice 1e-14°). Telemetria pochodzi z autopilota CubeOrange
pracującego jako „pasażer”: `armed=false`, tryb `RTL`/`CIRCLE`. Wnioski z danych:

1. **Wysokość.** `alt_rel_m` ≈ 0 przez cały lot (home ustawiony w powietrzu), `terrain_height_m = 0`,
   więc `height_above_terrain_m` = `alt_msl`. Wysokość AGL liczę jako `alt_msl − teren`, gdzie teren
   pochodzi z **NMT GUGiK** (usługa `GetHByXY`, układ PL-1992, siatka 25 m wokół strefy, interpolacja
   dwuliniowa, cache `data/terrain.json`). Teren w strefie: 85,9–94,7 m n.p.m. na siatce 21×25 węzłów (88,7–91,6 m w narożnikach strefy). Mediana AGL w przelotach:
   49,5 m (`zdjecia2`) i 49,2 m (`zdjecia3`) przy `alt_msl` ≈ 139,5–139,7 m — zgodna z nominalnymi 50 m. Weryfikacja niezależna — sekcja 3.4.
2. **Orientacja.** Pitch −13…−28° przy 12 m/s i roll ≈ +9° w **obu** kierunkach przelotu (110°/290°)
   oraz w zawisie → to nie jest przechylenie w zakręcie, tylko stały bias (krzywo zamontowany autopilot
   lub brak trymu AHRS) — trzeba go skalibrować (sekcja 3.3). Platforma to najpewniej wielowirnikowiec.
3. **Synchronizacja czasu.** Czas z nazwy pliku jest o 0,146–0,265 s (mediana 0,154 s) późniejszy niż
   `pi_time` rekordu telemetrii, a pozycja ma dodatkowo wiek `position_age` (~0,04–0,06 s). Łącznie
   ~0,2 s → przy 12 m/s to 2,4 m. Kod potrafi ekstrapolować pozycję na chwilę zdjęcia
   (`p += λ · v_NE · latency`), ale czy znacznik czasu w nazwie pliku to faktycznie chwila naświetlenia,
   nie wiadomo — dlatego skala λ ∈ {0; 0,5; 1} jest parametrem kalibracji (sekcja 3.3).
4. **Zdjęcia testowe są ciemne** (zmierzch, ~17:20 UTC) — sprawdzone CLAHE (sekcja 2.4).
5. **Zdjęcia nieprzydatne** (start, wznoszenie, zakręty) — filtr w sekcji 3.5.

## 2. Model detekcji

### 2.1 Wybór modelu
**YOLO26n** (`ultralytics` 8.4, najmniejszy wariant najnowszej generacji, 2,53 M parametrów) — docelowo
Jetson, więc liczy się mały model; YOLO26 nie wymaga NMS (eksport ONNX → TensorRT bez dodatkowych warstw).
Fine-tuning z wag COCO.

### 2.2 Dane i trening
- `src/prepare_data.py`: **wszystkie** 1277 obrazów z obiektami + losowe **1000 z 3332 pustych**
  (seed 0); obrazy z namiotem (870) powielone 1× (oversampling klasy rzadszej) → 3147 obrazów.
  Klatki DJI zmniejszone do 1920 px dłuższego boku (szybszy dataloader; model i tak widzi obraz
  przeskalowany do imgsz). **valid/test bez zmian** (dowiązania do oryginałów).
- Augmentacje pod zdjęcia lotnicze: `flipud=0.5`, `fliplr=0.5`, `degrees=10`, `hsv_v=0.5` (jasność —
  zmierzch), `scale=0.4`, mozaika (wyłączona w 3 ostatnich epokach), harmonogram cosinusowy.
- `imgsz=960`, batch 8, MPS (Apple M5, 16 GB). Batch 16 zajmował 11,5 GB i powodował swapowanie
  (niestabilne 1–4,7 s/iterację), batch 8: 6,3 GB, ~1,0 s/iterację.
- **Budżet czasu:** próbna 1 epoka = 0,118 h (7 min) i już mAP50 = 0,753 na valid. Pełny trening:
  `time=2.0` h (Ultralytics dopasowuje liczbę epok do czasu) → **18 epok** (2,01 h) epok.

### 2.3 Wyniki
Najlepsze wagi (`models/best.pt`, 5,2 MB, 2,53 M parametrów), imgsz 960, próg conf domyślny walidatora:

| zbiór | klasa | obrazy / instancje | P | R | mAP50 | mAP50-95 |
|---|---|---|---|---|---|---|
| valid | wszystkie | 1229 / 729 | 0,922 | 0,906 | **0,939** | **0,676** |
| valid | manekin | 231 / 453 | 0,902 | 0,815 | 0,886 | 0,536 |
| valid | namiot | 227 / 276 | 0,941 | 0,996 | 0,992 | 0,815 |
| test | wszystkie | 655 / 407 | 0,929 | 0,882 | **0,930** | **0,682** |
| test | manekin | | 0,924 | 0,764 | 0,867 | 0,551 |
| test | namiot | | 0,933 | 1,000 | 0,994 | 0,813 |

Przebieg treningu (mAP50 na valid): 0,837 po 1. epoce → 0,912 po 5. → 0,936 po 12. → 0,939 (`models/train_results.csv`).
Słabszą klasą jest manekin (mały obiekt, ~60×50 px, recall 0,76–0,82); namiot jest wykrywany praktycznie bezbłędnie.

**Czas i pamięć inferencji** (`results/model_metrics.json`, 40 zdjęć testowych 1920×1200, mediana):

| backend | imgsz | czas / zdjęcie | p95 | szczytowe RSS procesu |
|---|---|---|---|---|
| PyTorch MPS (M5) | 640 | 8,2 ms | 9,3 ms | 785 MB |
| PyTorch MPS (M5) | **960** | **11,1 ms** | 12,3 ms | 785 MB |
| PyTorch MPS (M5) | 1280 | 16,6 ms | 18,0 ms | 792 MB |
| PyTorch CPU | 960 | 32,0 ms | 33,1 ms | 683 MB |
| ONNX Runtime CPU | 960 | 46,9 ms | 47,9 ms | 803 MB |

RSS obejmuje cały proces Pythona z bibliotekami (sam model to 5 MB / 2,5 M parametrów). Zdjęcia są co 1 s,
więc nawet wariant CPU ma ~30× zapasu. Eksport: `models/best.onnx` (9,6 MB, opset 17, wejście 960×960) —
na Jetsonie do konwersji `trtexec --onnx=best.onnx --fp16` (TensorRT; nie testowane na Jetsonie).

### 2.4 Rozdzielczość wejścia i CLAHE
**imgsz** (ten sam model, walidacja na `valid`):

| imgsz | mAP50 | mAP50-95 | mAP50 manekin | mAP50 namiot | czas MPS |
|---|---|---|---|---|---|
| 640 | 0,897 | 0,629 | 0,804 | 0,991 | 8,2 ms |
| **960** | **0,939** | **0,676** | **0,886** | 0,992 | 11,1 ms |
| 1280 | 0,927 | 0,674 | 0,860 | 0,994 | 16,6 ms |

Przy 640 manekin (~60 px na zdjęciu 1920 px) kurczy się do ~20 px i mAP50 tej klasy spada o 8 pkt.
1280 nie poprawia wyniku (model trenowany na 960) i jest o 50% wolniejsze. **Wybór: 960** — najlepsza
dokładność, a czas (11 ms) jest pomijalny przy 1 zdjęciu/s. Kafelkowanie niepotrzebne: przy 960 skala
zmniejszenia to tylko 2×, a manekin ma nadal ~30 px.

**CLAHE** (normalizacja jasności, kanał L w LAB, przed inferencją), liczba detekcji na zdjęciach testowych:

| przelot | CLAHE | manekin (conf ≥ 0,5) | namiot (conf ≥ 0,5) | zdjęć z detekcją |
|---|---|---|---|---|
| zdjecia2 | nie | 28 (16) | 28 (26) | 44 |
| zdjecia2 | tak | 35 (27) | 30 (29) | 49 |
| zdjecia3 | nie | 4 (4) | 3 (3) | 7 |
| zdjecia3 | tak | 8 (5) | 3 (3) | 11 |

Obejrzałem każdą detekcję, która pojawia się tylko z CLAHE (13 sztuk): prawdziwe są wyłącznie te na
zdjęciach z odcinka wznoszenia `zdjecia2` (~95 m AGL — i tak odrzucane przez filtr zdjęć), natomiast
na zdjęciach użytecznych CLAHE dodaje **fałszywe alarmy**: „namiot” na namalowanym krzyżu (00061),
„manekiny” na asfalcie i oznakowaniu (00408, 00441) i w trawie (00288, 00446). Model nie był trenowany
na obrazach po CLAHE, więc przesunięcie rozkładu jasności szkodzi precyzji. **Decyzja: CLAHE wyłączone**
(`detector.clahe: false`); lepszą drogą jest augmentacja jasności w treningu (`hsv_v=0.5` — już użyta).

### 2.5 Detekcja na zdjęciach testowych
`results/<przelot>/detections.csv` + `annotated/` (kadry z ramkami). Wszystkie detekcje obejrzałem na
wycinkach:

- `zdjecia2`: 56 detekcji (28 manekin, 28 namiot) na 44 zdjęciach. Na wysokości przelotu: namiot
  6 razy (00051–53, 00076–78), manekin 7 razy (00104–106, 00136–138, 00225) — wszystkie poprawne.
  Na odcinku wznoszenia (00236–00264, ~80–97 m AGL) ten sam namiot i manekin są wykrywane dalej (mniejsze,
  conf 0,25–0,87) — poprawne, ale zdjęcia są odrzucane przez filtr. Na zdjęciach 00268–00276 (ok. 97 m,
  nad płytą postojową) „manekin” o conf 0,27–0,47 to ciemny obiekt obok zaparkowanego samochodu —
  najpewniej prawdziwy człowiek (operator) lub torba, nie cel; zdjęcia odrzucone przez filtr.
- `zdjecia3`: 7 detekcji — manekin 4× (00325–328), namiot 3× (00353–355), wszystkie poprawne.

**Kompletność** (`src/recall_check.py`, `results/recall_check.md`): po wyznaczeniu celów rzutuję je wstecz
na wszystkie zaakceptowane zdjęcia — na **każdym** zdjęciu, na którym środek celu wypada w kadrze,
detektor go znalazł. Cele są widoczne na niewielu zdjęciach z powodu geometrii lotu: przy 12 m/s
i zdjęciu co 1 s punkt terenu jest w kadrze przez ~3 s (36 m wzdłuż toru), a przejścia co ~20–25 m
obejmują go 1–2 razy; w `zdjecia3` każdy cel widać tylko z jednego przejścia.

## 3. Geolokalizacja piksel → WGS84 (`src/geo.py`)

### 3.1 Model kamery
Kamera otworkowa, AR0234: 1920×1200 px, piksel 3,0 µm (EXIF `FocalPlaneXResolution` = 3333,33 px/cm),
f = 8 mm → **f = 2666,7 px**, cx = 960, cy = 600, HFOV 39,6°, VFOV 25,4°, pokrycie 36,0 × 22,5 m na 50 m,
GSD 1,875 cm/px. **Założenie/ograniczenie:** pomijam dystorsję obiektywu — nie ma danych kalibracyjnych, więc jej
wielkość jest nieznana; błąd rośnie ku brzegom kadru (częściowo wchłaniają go offsety z kalibracji).

### 3.2 Łańcuch przekształceń
Dla środka ramki (u, v):

```
r_cam  = [(u − cx)/f, (v − cy)/f, 1]ᵀ                     kamera: x w prawo, y w dół, z = oś optyczna
r_body = R_mount · r_cam                                   kadłub FRD (x przód, y prawe skrzydło, z w dół)
r_NED  = Rz(ψ) · Ry(θ − θ₀) · Rx(φ − φ₀) · r_body          ψ, θ, φ = yaw, pitch, roll z telemetrii; φ₀, θ₀ = offsety
t      = AGL / r_NED,z                                     przecięcie z płaszczyzną terenu
(ΔN, ΔE) = t · (r_NED,x, r_NED,y)
(lat, lon) = AEQD⁻¹(N_samolotu + ΔN, E_samolotu + ΔE)       lokalny układ azymutalny (pyproj) wokół środka strefy
```

AGL w punkcie celu = `alt_msl − NMT(cel)`; ponieważ położenie celu zależy od AGL, robię 3 iteracje
(różnice terenu w strefie są małe, zbieżność natychmiastowa). Pozycja samolotu: EKF (`lat`, `lon`) z
korektą opóźnienia (sekcja 1 pkt 3).

### 3.3 Kalibracja montażu kamery (`src/calibrate.py`, `src/gcp_check.py`)
Nieznane: jak kamera jest obrócona względem kadłuba, czy telemetria ma stały bias orientacji i czy
znacznik czasu zdjęcia wymaga korekty. Hipotezy / parametry:
- 8 wariantów sztywnego montażu w nadirze: obrót kadru wokół osi optycznej o 0/90/180/270° × odbicie
  lustrzane, oraz 4 warianty „gimbal” (kamera stabilizowana w nadirze — roll/pitch ignorowane),
- 2 offsety ciągłe roll/pitch (φ₀, θ₀) — fizycznie: krzywo zamontowany autopilot / brak trymu AHRS
  (w zawisie AHRS pokazuje roll ≈ +9°, pitch ≈ −4°, a wielowirnikowiec w zawisie jest prawie poziomo),
- skala korekty opóźnienia λ ∈ {0; 0,5; 1}.

**Kryterium względne (detekcje):** skupienie położeń tego samego obiektu widzianego na wielu zdjęciach
— suma po (przelot, klasa) wysokości maksimum gęstości jądrowej (jądro Gaussa σ = 3 m, wagi = pewność
detekcji), tj. „ile detekcji się pokrywa”. Przeloty w przeciwnych kierunkach (110°/290°) sprawiają, że
błąd orientacji przesuwa obiekt w przeciwne strony — rozrzut rośnie. Kryterium jest odporne na fałszywe
alarmy (leżą daleko od maksimum).

**Kryterium bezwzględne (punkt kontrolny, GCP):** na początku obu przelotów (zawis + pierwszy odcinek)
w kadrze jest namalowany krzyż na drodze kołowania, widoczny także na ortofoto. `src/gcp_check.py`
wykrywa go automatycznie (kolor farby + maksimum transformaty odległości = skrzyżowanie ramion) na
30 zdjęciach i wyznacza jego środek na ortofoto Esri (0,18 m/px). Ten sam kształt składnika
(Σ exp(−d²/2σ²), d = odległość od położenia z ortofoto) jest dodawany do wyniku — krzyż to po prostu
jeszcze jeden obiekt, którego prawdziwe położenie znamy. To rozwiązuje degenerację, której same detekcje
nie rozstrzygają: wszystkie detekcje są z lotu ~12 m/s, więc offset pitch (1° ≈ 0,9 m) i opóźnienie
(0,1 s ≈ 1,2 m) przesuwają obiekt prawie tak samo; zdjęcia GCP z zawisu wyznaczają pitch niezależnie
od opóźnienia.

Przeszukanie łączne: 8 wariantów × offsety co 2° w ±14° × λ, potem doprecyzowanie co 0,5° (±2°);
4 warianty gimbal × λ. Tylko 2 parametry ciągłe + 2 wybory dyskretne — przeuczenie sprawdzam
**walidacją krzyżową** (kalibracja na jednym przelocie — jego detekcje i jego zdjęcia krzyża — ocena
rozrzutu i błędu GCP na drugim).

**Weryfikacja wizualna (`src/ortho_check.py`):** wszystkie zaakceptowane zdjęcia przelotu są rzutowane
tym samym modelem na teren (homografia z 4 narożników kadru) i nakładane na ortofoto. Przy poprawnym
modelu drogi kołowania, krzyż i krawędzie pól na zdjęciach z różnych przejść pokrywają się ze sobą
i z ortofoto (`results/<przelot>/ortho_*_side.jpg`, `ortho_*_blend.jpg`).

**Wynik** (`results/calibration.md`, `results/gcp_check.md`, `data/mount_calibration.json`):
wariant **`rot270`** — prawa krawędź kadru (+u) wskazuje przód samolotu, górna krawędź — lewe skrzydło
(dłuższy bok kadru, 36 m, leży wzdłuż toru lotu); **roll_off = +11,5°, pitch_off = −4,0°, λ = 0**
(bez ekstrapolacji pozycji). Offsety są zgodne z intuicją fizyczną: w zawisie AHRS pokazuje roll ≈ +9°,
pitch ≈ −4°. Kierunek „prawa krawędź = przód” widać też bezpośrednio na zdjęciach: przy locie do przodu
obiekty przesuwają się w kadrze od prawej do lewej (namiot: 1477 → 880 → 345 px na 00051–53).

| Montaż | rozrzut zdjecia2 manekin / namiot | rozrzut zdjecia3 manekin / namiot | GCP RMS (|średni błąd|) |
|---|---|---|---|
| naiwny: rot0, bez offsetów | 1/7, 1/6 obs. w 15 m | 1/4, 1/3 | 18,5 m (15,0 m) |
| gimbal_rot270 (tylko yaw) | 4/7: 3,7 m; 3/6: 1,1 m | 4/4: 1,7 m; 3/3: 1,1 m | 11,4 m (5,4 m) |
| rot270 bez offsetów, λ = 1 | 4/7: 1,4 m; 3/6: 0,5 m | 4/4: 0,9 m; 3/3: 1,2 m | 10,1 m (9,7 m) |
| tylko detekcje: rot270, +13,5°/−2,0°, λ = 0,5 | 7/7: 1,9 m; 6/6: 1,0 m | 4/4: 0,3 m; 3/3: 0,6 m | 4,1 m (3,3 m) |
| **detekcje + GCP: rot270, +11,5°/−4,0°, λ = 0** | **7/7: 2,3 m; 6/6: 2,8 m** | **4/4: 0,4 m; 3/3: 0,5 m** | **2,6 m (1,0 m)** |

(„k/n: x m” = k z n detekcji w promieniu 15 m od najgęstszego punktu, RMS wokół ich średniej.)
Kalibracja na samych detekcjach prawie pokrywa się z łączną (różnica 2° roll i 2° pitch), ale zostawia
3,3 m systematycznego błędu bezwzględnego; dodanie GCP usuwa go kosztem nieco większego rozrzutu
dwóch przejść w `zdjecia2` (2,3–2,8 m). Na krzyżu (30 zdjęć, zawis i lot 0–13 m/s) błąd bezwzględny
po kalibracji: mediana 2,1 m, RMS 2,6 m, max 5,5 m — na poziomie dokładności GPS (h_acc ≈ 2,5 m)
i ortofoto (1–2 m).

**Walidacja krzyżowa:** kalibracja na `zdjecia2` → na `zdjecia3` rozrzut 0,3 / 0,5 m, GCP RMS 4,3 m;
kalibracja na `zdjecia3` → na `zdjecia2` rozrzut 4,9 / 5,6 m, GCP RMS 3,6 m. Asymetria jest zrozumiała:
w `zdjecia3` każdy cel widać tylko z jednego przejścia, więc offsety są słabo wyznaczone (różnica
3° roll/pitch). Dlatego kalibracja końcowa używa obu przelotów; parametry przenoszą się między przelotami
z błędem rzędu 4 m — to realistyczna miara niepewności montażu.

**Weryfikacja wizualna:** `results/ortho_porownanie.jpg` — mozaika wszystkich zdjęć `zdjecia2` dla
naiwnego montażu, `rot90_mirror`, gimbala, `rot270` bez offsetów i po kalibracji, oraz `zdjecia3` po
kalibracji. Tylko w wariancie skalibrowanym droga kołowania jest jedną ciągłą taśmą pokrywającą się
z ortofoto, a krzyż występuje raz, w miejscu krzyża z ortofoto; w pozostałych droga i krzyż „rozdwajają
się” między przejściami.

![porównanie mozaik](../results/ortho_porownanie.jpg)

### 3.4 Wysokość AGL — weryfikacja niezależna (`src/agl_check.py`)
Źródło podstawowe: AGL = `alt_msl` − NMT (sekcja 1). Sprawdzenia niezależne (`results/agl_check.md`):

| metoda | wynik | wniosek |
|---|---|---|
| NMT GUGiK pod samolotem | mediana AGL 49,5 m (`zdjecia2`), 49,2 m (`zdjecia3`) | zgodne z nominalnymi 50 m |
| rozmiar manekina przy AGL z NMT (przekątna ramki) | 1,75 m (13 det.) / 1,87 m (3 det.) | oczekiwane ~1,8 m — zgodne |
| rozmiar namiotu przy AGL z NMT (√(w·h)) | 2,96 m (7 det.) / 2,66 m (1 det.) | oczekiwane 2–3 m — zgodne |
| ruch obiektu między kolejnymi zdjęciami, wzór uproszczony Δs·f/Δp | 55,2 m (13 par) | **obciążony** — zakłada kamerę w nadirze |
| ruch obiektu, pełny model geometrii (skala AGL, przy której 2 kolejne położenia się pokrywają) | s = 1,040 (95%: 1,005–1,070) → **51,7 m** | zgodne z NMT w granicach 4% |
| rozmiar namiotu na dwóch wysokościach (50 i ~95 m) → regresja 1/s(alt) | teren 76,1 m (95%: 68–82 m) → AGL 62 m | **niezgodne**, ale niewiarygodne (niżej) |

**Rozbieżności (zgłaszam, nie ukrywam):** (1) Wzór uproszczony daje 55 m, bo przesunięcie obiektu
w pikselach maleje w poprzek kadru (np. 632 → 559 → 471 px dla trzech kolejnych par tego samego
manekina) — kamera jest pochylona (~12° po uwzględnieniu offsetu), więc skala obrazu nie jest stała;
pełny model geometrii usuwa to obciążenie (51,7 m). (2) Regresja rozmiaru namiotu na dwóch wysokościach
wskazuje teren ~14 m niżej niż NMT, ale opiera się na 8 detekcjach, z czego te z ~95 m są przy górnej
krawędzi kadru (widok skośny, przechylenie ~10°, ramka częściowo ucięta), a rozmiar ramki zależy od
orientacji namiotu — przedział ufności jest szeroki. Trzy pozostałe niezależne metody (rozmiar
manekina, rozmiar namiotu, ruch w pełnym modelu) zgadzają się z NMT w granicach 4–5%.
**Przyjęte: AGL z NMT, σ_AGL = 2 m** w modelu niepewności. Ewentualny błąd skali AGL o 4% daje
przy obiekcie 18 m od nadiru błąd położenia ~0,7 m.

### 3.5 Filtr zdjęć
Zdjęcie jest odrzucane (z powodem w logu i w `telemetry_used.csv`), gdy: |AGL − mediana AGL przelotu|
> 10 m (start, wznoszenie, końcowy skok do ~187 m n.p.m. w `zdjecia2`), |roll| > 25° lub |pitch| > 35°
(ostre manewry), pozycja nieświeża (`position_age` > 0,5 s lub `position_stale`), brak fixa GPS.
Wynik: `zdjecia2` — odrzucono **43/276** (41 × AGL: wznoszenie do ~187 m n.p.m. na końcu
przelotu, zdjęcia 00236–00276; 2 × |roll| > 25° w zakrętach: 00066, 00180); `zdjecia3` — odrzucono
**2/226** (|roll| > 25°: 00341, 00398). Brak nieświeżych pozycji (`position_age` ≤ 0,16 s). Każde
odrzucenie jest w logu (`ODRZUCONE <plik>: <powód>`) i w `telemetry_used.csv`.

### 3.6 Niepewność pojedynczej detekcji
Monte Carlo (200 próbek na detekcję, `geo.mc_uncertainty`): pozycja GPS N/E ~ N(0, (h_acc/√2)²) z
`gps_h_acc_m` (≈2,3–2,9 m), AGL ~ N(0, 2 m²), roll/pitch/yaw ~ N(0, 1,5°²) każda oś, środek ramki
~ N(0, 5 px²). Wynik: kowariancja N/E → σ_N, σ_E; σ = √((σ_N² + σ_E²)/2). Typowo σ ≈ 2,0–2,7 m na detekcję (mediana 2,3 m) — dominuje GPS (≈1,8 m na oś), potem
orientacja (1,5° ≈ 1,3 m przy 50 m).

## 4. Łączenie detekcji (`src/fuse.py`)
- Osobno dla każdej klasy: DBSCAN w lokalnym układzie N/E, `eps = 6 m`, `min_samples = 1`,
  detekcje z conf ≥ 0,25 ze zdjęć zaakceptowanych przez filtr.
- Pozycja skupiska: średnia ważona `w_i = conf_i / σ_i²`.
- Niepewność celu: σ = √(max(σ_model, σ_emp)² + σ_GPS²), gdzie σ_model = (Σ 1/σ_i²)^−½ (błąd średniej
  przy niezależnych obserwacjach), σ_emp = rozrzut obserwacji/√n, a σ_GPS = mediana(h_acc)/√2 — błąd GPS
  w kilkuminutowym przelocie jest w dużej części systematyczny i nie maleje z liczbą zdjęć.
  CEP50 = 1,1774 σ, R95 = 2,4477 σ (rozkład 2D o równych wariancjach). Dodatkowo raportuję elipsę 95%
  rozrzutu obserwacji (`ellipse_obs_m`, `ellipse_angle_deg` w `targets.json`).
- Pewność celu: `conf_max`, `conf_mean` oraz zagregowana `1 − Π(1 − conf_i)` (prawdopodobieństwo, że
  co najmniej jedna detekcja jest prawdziwa, przy założeniu niezależności — optymistyczna).
- Jeden obiekt klasy na przelot: wybierane jest skupisko o największej sumie pewności; pozostałe
  oznaczone `rejected` z wpisem w logu (położenie, liczba obserwacji, odległość od celu).
- Brak klasy → WARNING + **punkt zapasowy** z `config.yaml: fallback_targets` (środki zachodniej
  i wschodniej połowy strefy) — przygotowanie pod failsafe Etapu 3 (test: `--simulate-missing tent`).

**Wynik** (`results/<przelot>/targets.json|csv`):

| przelot | cel | lat, lon | obs. | rozrzut obs. | σ / CEP50 / R95 [m] | conf max / śr. |
|---|---|---|---|---|---|---|
| zdjecia2 | manekin | 52.2388063, 16.2350174 | 7 (3 przejścia) | 1,65 m | 1,99 / 2,35 / 4,88 | 0,82 / 0,79 |
| zdjecia2 | namiot | 52.2386840, 16.2342993 | 6 (2 przejścia) | 1,99 m | 2,03 / 2,39 / 4,97 | 0,90 / 0,81 |
| zdjecia3 | manekin | 52.2385138, 16.2343875 | 4 (1 przejście) | 0,30 m | 2,01 / 2,36 / 4,91 | 0,83 / 0,81 |
| zdjecia3 | namiot | 52.2387228, 16.2346437 | 3 (1 przejście) | 0,37 m | 2,08 / 2,45 / 5,09 | 0,89 / 0,87 |

W obu przelotach na wysokości przelotu nie było fałszywych skupisk — każda klasa dała jedno skupisko.
R95 ≈ 5 m wynika głównie z błędu GPS (systematyczny w obrębie przelotu, nie uśrednia się); zgodność
z punktem kontrolnym (RMS 2,6 m) potwierdza ten rząd wielkości. W `zdjecia3` mały rozrzut (0,3 m) nie
oznacza dokładności 0,3 m — obserwacje pochodzą z jednego przejścia, więc mają wspólny błąd orientacji
i GPS; dlatego σ celu ma składnik systematyczny.

## 5. Model ruchu ładunku (`src/ballistics.py`)
Punkt materialny 3D (N, E, D) z oporem kwadratowym względem powietrza:

```
dv/dt = g·e_D − k·|v − w|·(v − w),   k = ρ·Cd·A / (2m)
dx/dt = v
```

w = wiatr (N, E, 0). Całkowanie **RK4**, dt = 1 ms, koniec przy przecięciu z ziemią (interpolacja
liniowa ostatniego kroku). Stan początkowy: prędkość ładunku = prędkość samolotu (lot poziomy),
wysokość 50 m AGL. **Opóźnienie mechanizmu** 0,2 s: przez ten czas ładunek leci z samolotem.
Rzut w próżni do porównania: t = √(2h/g) = 3,193 s, zasięg = V·t (38,3–63,9 m dla 12–20 m/s).

**Założenia (jawne, w `config.yaml: payload`)**: ładunek ≈ kula 0,5 kg, ⌀10 cm (A = 0,0079 m²,
Cd = 0,47 — wartość podręcznikowa dla kuli w zakresie Re ~10⁵), ρ = 1,20 kg/m³ (20 °C, ~1000 hPa;
w przelotach ciśnienie 992–993 hPa), wiatr 0 (brak wiarygodnego pomiaru — w telemetrii `wind_speed_ms=0`
bo autopilot nie był uzbrojony). Prędkość graniczna 46,9 m/s ≫ prędkości w czasie spadania (~30 m/s),
więc opór skraca zasięg tylko o kilka procent.

**Wyniki** (`results/ballistics.md`, `results/ballistics.png`), H = 50 m, zasięg od komendy zwolnienia:

| V [m/s] | t spadania [s] | zasięg z oporem [m] | próżnia: t / zasięg [m] | próżnia + 0,2 s opóźnienia [m] | V uderzenia [m/s] |
|---|---|---|---|---|---|
| 12 | 3,345 | 38,11 | 3,193 / 38,32 | 40,72 | 29,3 |
| 14 | 3,353 | 44,15 | 3,193 / 44,71 | 47,51 | 29,6 |
| 16 | 3,362 | 50,09 | 3,193 / 51,09 | 54,29 | 30,0 |
| 18 | 3,371 | 55,94 | 3,193 / 57,48 | 61,08 | 30,4 |
| 20 | 3,381 | 61,71 | 3,193 / 63,87 | 67,87 | 30,8 |

Opór wydłuża spadanie o ~0,15–0,19 s i skraca zasięg o 2,6–6,2 m względem próżni z opóźnieniem — przy
20 m/s to więcej niż promień celu, więc model próżniowy nie wystarcza. Test jednostkowy: przy Cd = 0
RK4 odtwarza parabolę z dokładnością 1e-4 m.

**Wrażliwość** (V = 14 m/s, zmiana punktu uderzenia przy niezmienionym punkcie zwolnienia):

| zaburzenie | Δ wzdłuż [m] | Δ w bok [m] |
|---|---|---|
| prędkość ±1 m/s | ±3,0 | 0 |
| wysokość ±5 m | +1,8 / −1,9 | 0 |
| Cd ×0,5 / ×2 | +1,6 / −3,0 | 0 |
| masa ×0,5 | −3,0 | 0 |
| opóźnienie +0,1 s | +1,4 | 0 |
| wiatr czołowy / w plecy 5 m/s | −3,2 / +2,4 | 0 |
| wiatr boczny 5 m/s | −0,1 | +2,1 |

Największe znaczenie mają prędkość względem ziemi (3 m na 1 m/s) i parametry ładunku — dla lekkiego,
„dużego” ładunku (woreczek 0,2 kg, Cd 1, A 0,02 m²) zasięg spada z 44 do 23 m, dlatego Cd/A/m trzeba
zmierzyć dla rzeczywistego ładunku (np. zrzut próbny) przed Etapem 2. Wiatr jest w modelu (`payload.wind_ne_ms`)
i w planowaniu punktów zrzutu — w Etapie 3 należy go podać z estymaty autopilota (`WIND`).

## 6. Trasa przeszukiwania dla stałopłata (`src/search_planner.py`)

Dane z Etapu 1 nagrał dron wielowirnikowy, który latał pasami i zawracał w miejscu. Stałopłat tak nie
poleci, dlatego trasa przeszukiwania dla samolotu powstaje w osobnym planerze:
`python -m src.search_planner --config config.yaml` → `results/search_plan/` (`search_route.json`,
`comparison.md`, `search_plan.png`, `search_compare.png`, `search_mission.waypoints`). Wszystkie parametry są
w `config.yaml` (`platform`, `search`, `mission`). Trasa powstaje dla dowolnych narożników `search_zone` bez
zmian w kodzie (test `test_any_zone_corners_without_code_changes`).

**Parametry (z configu):** stałopłat, H = 50 m AGL, V = 14 m/s (zakres 12–20), φ_max = 30° →
**R = V²/(g·tan φ) = 34,6 m**, zawrót na sąsiedni pas wymaga odstępu ≥ **2R = 69,2 m**. Kamera AR0234,
f = 8 mm, 1920 × 1200 px, piksel 3 µm → kadr **36,0 × 22,5 m** na 50 m. Orientację kadru względem kadłuba
ustawia `search.camera_long_side` (`auto` bierze ją z kalibracji montażu: `rot270`, czyli dłuższy bok
wzdłuż lotu), więc **pas pokrycia w poprzek trasy = 22,5 m**. Nakładanie: 20% w poprzek → **odstęp pasów
s = 22,5 · 0,8 = 18,0 m**; 60% wzdłuż → zdjęcie co 36 · 0,4 = **14,4 m = 0,97 Hz** przy 14 m/s.

**Strefa** (z narożników): **242,4 × 118,7 m**, pole 28 745 m², dłuższa oś w kursie 107,0°. Wymiary
w zadaniu („ok. 265 × 110 m”) były przybliżone; planer używa wartości policzonych z narożników.

### 6.1 Wzorzec: rozszerzająca się spirala prostokątna („stadionowa”) od środka
Odpowiednik expanding square / expanding spiral z procedur SAR, ale dopasowany do wydłużonego
prostokąta. Spirala kołowa marnowałaby dużo lotu poza strefą o proporcjach 2:1.
1. Układ strefy: x wzdłuż dłuższej osi, y w poprzek, początek w środku ciężkości wielokąta.
2. **Pas 0 to przelot wzdłuż osi przez środek strefy.** Najbardziej prawdopodobne miejsce jest obejrzane
   jako pierwsze, po 8 s od początku przeszukiwania.
3. Kolejne pasy leżą na przemian po obu stronach osi w odległości k·s (+18, −18, +36, −36 m). Wszystkie
   zakręty są w tę samą stronę (`spiral_turn: left`), więc to faktycznie spirala. Ostatni pas po każdej
   stronie jest dociągnięty do krawędzi (±48,1 m). Między nim a pasem ±36 m odstęp wynosi 12,1 m
   (nakładanie 46%), żeby pas pokrycia sięgał krawędzi strefy. Razem: **7 pasów: 0, +18, −18, +36, −36,
   +48,1, −48,1 m**.
4. Proste biegną wzdłuż dłuższego boku i są przedłużone o `turn_margin_m` = 10 m za krawędź strefy.
   Ten zapas wystarcza na wejście w przechylenie: 30° przy 45°/s to 0,67 s, czyli 9,3 m. Dzięki temu
   zakręty wypadają poza strefą (zmierzone: **0 m zakrętów nad strefą**).
5. **Każde połączenie pasów to najkrótsza ścieżka Dubinsa o promieniu R** (`drop_planner.dubins_shortest`).

### 6.2 Co jest niewykonalne i jak to rozwiązano
Środek spirali w czystej postaci jest niewykonalny. Kolejne przeskoki boczne wynoszą 18, 36 i 54 m, a każdy
z nich jest < 2R = 69,2 m: samolot nie zawróci na taki pas zwykłym zawrotem o 180°. Ścieżka Dubinsa w tych
miejscach daje **pętlę typu „łza”/omega** (słowo RLR: odejście w przeciwną stronę, duży łuk, powrót).
Pętla jest dłuższa, ale wykonalna przy promieniu ≥ R. Dalej (przeskoki ≥ 72 m) wystarcza zwykły zawrót LSL:

| → pas | przeskok [m] | Dubins | skręt łącznie [°] | długość [m] | typ |
|---|---|---|---|---|---|
| 1 | 18,0 | RLR | 384 | 232 | pętla (łza/omega) |
| 2 | 36,0 | RLR | 342 | 207 | pętla (łza/omega) |
| 3 | 54,0 | RLR | 289 | 174 | pętla (łza/omega) |
| 4 | 72,0 | LSL | 180 | 112 | zawrót |
| 5 | 84,1 | LSL | 180 | 124 | zawrót |
| 6 | 96,2 | LSL | 180 | 136 | zawrót |

Test `test_all_turns_respect_min_radius` sprawdza dwie rzeczy: łuki mają promień dokładnie R, a krzywizna
próbkowanej trasy nigdzie nie przekracza 1/R (zmierzony min. promień 34,6 m). Sprawdza też ciągłość
położenia i kursu między segmentami.

**Zdjęcia w zakrętach są ukośne.** Kamera jest zamocowana na sztywno, więc przy przechyleniu 30° środek
kadru przesuwa się w bok o 50·tan 30° = **28,9 m**, a kadr robi się trapezem. Ocena trasy wyzwala kamerę
ze stałą częstotliwością na całej trasie. Do pokrycia liczy tylko kadry z |przechyleniem| ≤
`max_useful_bank_deg` = 10° (przesunięcie ≤ 8,8 m, uwzględniane). Na prostych w pobliżu łuku przechylenie
narasta liniowo (rampa 9,3 m). W spirali **74 ze 196 zdjęć** pada w zakrętach i nie liczy się do pokrycia.

### 6.3 Ocena i porównanie (`results/search_plan/comparison.md`)
Pokrycie liczone jest na siatce 1 m wewnątrz wielokąta strefy, wyłącznie z kadrów użytecznych.
„Maks. luka” to średnica największego koła wpisanego w niepokryty obszar. Wszystkie wzorce używają tego
samego zestawu 7 pasów i różnią się tylko kolejnością oraz zakrętami:

| miara | spirala od środka | pasy co drugi | pasy kolejno | pasy, optymalna kolejność (odniesienie) |
|---|---|---|---|---|
| pokrycie strefy [%] | 100,00 | 100,00 | 100,00 | 100,00 |
| maks. luka w pokryciu [m] | 0 | 0 | 0 | 0 |
| długość trasy [m] | 2819 | 3126 | 3242 | 2703 |
|   w tym zakręty [m] | 984 | 1290 | 1406 | 867 |
| czas lotu przy 14 m/s [s] | 201 | 223 | 232 | 193 |
| zakręty / w tym pętle łza-omega | 6 / 3 | 6 / 6 | 6 / 6 | 6 / 3 |
| zdjęcia razem / użyteczne | 196 / 122 | 218 / 122 | 226 / 122 | 188 / 124 |
| czas do pokrycia środka strefy [s] | 8 | 180 | 115 | 183 |
| czas do 50% pokrycia [s] | 101 | 78 | 112 | 69 |
| czas do 95% pokrycia [s] | 191 | 207 | 221 | 184 |

Wnioski:
- **Pasy z przeskokiem „co drugi” nie rozwiązują problemu zakrętów przy tym odstępie.** Przeskok o dwa pasy
  to 30–36 m, nadal < 2R. Żeby wszystkie zakręty były zwykłymi zawrotami, przeskok musiałby wynosić
  ≥ 4 pasy (72 m), a przy 7 pasach taka kolejność nie istnieje. Dlatego w tym wariancie wszystkie 6 zakrętów
  to pętle i trasa jest o 11% dłuższa od spirali.
- **Spirala nie jest najkrótsza.** Przegląd zupełny kolejności pasów (wariant `lanes_optimal`, tylko jako
  odniesienie) daje trasę o 116 m (4%) krótszą. Taka trasa zaczyna jednak od pasa −18 m, a środek strefy
  pokrywa dopiero po 183 s, wobec 8 s w spirali. Wariant „co drugi” szybciej dochodzi do 50% pokrycia
  (78 s wobec 101 s), bo jego pierwsze pasy są rozstawione co 30–36 m.
- Spiralę zostawiamy jako wzorzec domyślny zgodnie z założeniem SAR (najpierw najbardziej prawdopodobny
  obszar wokół środka). Kosztuje to 4% długości trasy wobec optimum. Wzorzec zmienia się jednym parametrem
  (`search.pattern`).

**Ustawienia z Etapu 2 (loty ArduPlane SITL).** W Etapie 2 rzeczywisty ślad lotu pokrywał tylko 96,7% strefy.
Diagnoza i warianty: `etap2/docs/opis_etap2.md`, rozdz. 9.4. Planer dostał trzy parametry z wartościami
domyślnymi równymi zachowaniu opisanemu wyżej:
- `edge_margin_m`: kadr skrajnych pasów wychodzi poza długą krawędź; pas nie jest dokładany, dopóki zapas mieści się
  w luzie ostatniego odstępu;
- `turn_margin_entry_m`: dłuższa prosta tylko przed wejściem nad strefę;
- `loop_bank_deg`: osobne przechylenie dla pętli; sprawdzone w SITL i odrzucone.

Etap 2 używa łuków przy 25° (R = 42,9 m), prostej 60 m przed wejściem i 35 m za wyjściem oraz zapasu 5 m przy
krawędzi (`config_overlays/etap2_sitl.yaml`; `python -m src.search_planner --config config.yaml --overlay
config_overlays/etap2_sitl.yaml` → `results/search_plan_etap2/comparison.md`). Porównanie wzorców przy tych
ustawieniach (plan, nie lot):

| miara | spirala od środka | pasy co drugi | pasy kolejno | pasy, optymalna kolejność (odniesienie) |
|---|---|---|---|---|
| pokrycie strefy (plan) [%] | 100,00 | 100,00 | 100,00 | 100,00 |
| długość trasy [m] | 3676 | 3978 | 4095 | 3569 |
|   w tym zakręty [m] | 1316 | 1617 | 1735 | 1209 |
| czas lotu przy 14 m/s [s] | 263 | 284 | 293 | 255 |
| zakręty / w tym pętle łza-omega | 6 / 4 | 6 / 6 | 6 / 6 | 6 / 4 |
| czas do pokrycia środka strefy [s] | 12 | 229 | 146 | 12 |
| czas do 50% pokrycia [s] | 133 | 104 | 144 | 122 |
| czas do 95% pokrycia [s] | 251 | 273 | 281 | 244 |

Wybór spirali zostaje, choć jej przewaga jest tu mniejsza. Kolejność optymalna (tylko odniesienie) też zaczyna
od pasa środkowego (0, +18, −53,1, +36, −36, +53,1, −18 m) i jest o 107 m (3%) krótsza. Pas −18 m, sąsiedni do
środka, przelatuje jednak jako ostatni. Spirala pokrywa oba pasy wokół środka (±18 m) jako drugi i trzeci, zgodnie
z założeniem SAR. Przy R = 42,9 m (2R = 85,7 m) spirala ma cztery pętle łza/omega, a nie trzy jak przy R = 34,6 m.
W locie SITL spirala z tymi ustawieniami pokryła 100% strefy (rzeczywisty ślad z `.BIN`, autopilot z `NAVL1_DAMPING 0.85`; przy domyślnym 0,75 było to 99,66%).

### 6.4 Eksport misji dla ArduPilota (`search_mission.waypoints`)
Format QGC WPL 110 (Mission Planner / QGroundControl / MAVProxy). Kolumny: INDEX, CURRENT, FRAME,
COMMAND, P1–P4, LAT, LON, ALT, AUTOCONTINUE. Zawartość pliku:
- wiersz 0: home (ramka 0, wysokość MSL). Domyślnie to środek strefy z wysokością terenu z NMT
  (90,1 m n.p.m.); rzeczywiste lotnisko ustawia się w `mission.home`;
- `NAV_TAKEOFF` (22) na 50 m;
- `NAV_WAYPOINT` (16) na **50 m w ramce 3 (MAV_FRAME_GLOBAL_RELATIVE_ALT, względem home)**: początek
  i koniec każdego pasa oraz punkty pośrednie na zakrętach co ok. 25 m. Bez nich ArduPlane ścinałby
  pętle łza/omega i nie wychodziłby na pas w osi;
- `DO_SET_CAM_TRIGG_DIST` (206) = 14,4 m po pierwszym punkcie trasy i 0 na końcu.

Razem 51 wierszy. Ograniczenia: wysokość względna do home jest stała, a teren w strefie (NMT) waha się
między 88,7 a 91,6 m n.p.m., więc rzeczywiste AGL wyniesie ok. 48,5–51,5 m. Do Etapu 2 można przejść na
ramkę terenową (10) albo ustawić `TERRAIN_FOLLOW`. Plik nie był jeszcze lądowany w SITL (to zadanie Etapu 2).
Rzeczywisty tor ArduPlane (L1/TECS, `WP_RADIUS`, `NAVL1_PERIOD`) będzie odbiegał od idealnych łuków Dubinsa.

## 7. Przelot zrzutowy: oba zrzuty na jednej prostej (`src/drop_planner.py`)

Wcześniejsza wersja planowała osobne podejście do każdego celu: dwa kursy i manewr Dubinsa między
zrzutami. Obecne wymaganie to **jeden przelot: oba punkty zrzutu na jednej prostej, bez zakrętu między
zwolnieniami.**

1. **Kurs nad ziemią** ψ to kierunek prostej przez oba cele (T1 → T2 albo T2 → T1). Punkty zwolnienia:
   **D_i = T_i − d_i(ψ)**, gdzie d_i to wektor od komendy zwolnienia do uderzenia z modelu balistycznego
   (sekcja 5: opóźnienie mechanizmu 0,2 s, opór, wiatr). Bez wiatru d_i = s·u(ψ), s = 44,1 m przy 14 m/s
   i 50 m, więc **E, D1, T1, D2, T2 leżą na jednej prostej** (test: odchyłka < 0,1 m).
2. **Wiatr.** Ładunek dryfuje w bok (składowa `cross`), więc oba punkty zwolnienia przesuwają się o ten sam
   wektor dryfu. **Ścieżka nad ziemią nadal jest prostą przez D1 i D2**, równoległą do T1T2 i odsuniętą
   o dryf; cele leżą w tej samej odległości od tej prostej (`target_cross_track_m`). Samolot utrzymuje tę
   prostą z kątem znoszenia: kurs samolotu (`aircraft_heading_deg`) różni się od kursu nad ziemią
   (`course_deg`), a prędkość względem powietrza to |V·u − w|. Planer ostrzega, gdy wypada ona poza
   12–20 m/s. Kurs ψ jest iterowany tak, żeby dokładnie pokrywał się z kierunkiem D1 → D2. Test z wiatrem
   (3, −2) m/s sprawdza, że punkt uderzenia = cel, D1 i D2 leżą na prostej kursu, a dryf obu celów jest
   jednakowy.
3. **Wysokość:** cały przelot odbywa się na stałej wysokości MSL = 50 m + średnia NMT w obu celach.
   Zasięg balistyczny liczony jest osobno dla rzeczywistego AGL nad każdym celem (np. 49,8 i 50,2 m).
4. **Trasa:** koniec przeszukiwania (pozycja, kurs) → Dubins (R = 34,6 m) → wejście E = D1 − 50 m·u →
   D1 → D2 → wyjście X = D2 + 30 m·u. Prosta trwa bez przerwy od E aż za D2 (`straight_min_m`,
   `straight_after_m`).
5. **Wybór kierunku:** porównywane są obie kolejności celów; wygrywa najkrótsza trasa od końca
   przeszukiwania. Obie długości trafiają do logu (`Decyzja kierunku`) i do `drop_points.json`
   (`drop_pass.alternatives`).
6. **Warunki brzegowe (logowane):**
   - odstęp czasu między zwolnieniami = (odległość D1–D2 wzdłuż kursu)/V ≥ `min_release_interval_s` = 1 s
     (dwa osobne kanały serwa / DO_SET_SERVO). Gdy cele są za blisko wzdłuż kursu, planer zapisuje ERROR
     z informacją, ile wyniósłby odstęp przy 12 m/s, i ustawia `release_interval_ok: false`
     (test `test_targets_too_close_along_course_reported`);
   - kolejność D1 przed D2 wzdłuż kursu (`order_ok`);
   - **failsafe (karta, rozdz. 4.1):** brak wykrycia klasy oznacza, że jej punkt bierze się z
     `fallback_targets` (`drop_planner.targets_with_fallback`). Logika przelotu się nie zmienia: prosta
     przechodzi przez cel i punkt zapasowy albo przez dwa punkty zapasowe (testy jednego celu i braku celów).
7. **Punkt końca przeszukiwania** (`drop.search_end_source`): `planner` (domyślnie) bierze koniec trasy
   z sekcji 6 (52.2380324, 16.2363601, kurs 107,0°, wspólny dla obu przelotów, bo zależy tylko od strefy).
   `config` bierze wartość od prowadzącego dla zdjęć testowych (`datasets.<przelot>.search_end`) i kurs
   z telemetrii.

**Wyniki** (`results/<przelot>/drop_points.json|csv`, V = 14 m/s, 50 m AGL, wiatr 0, koniec przeszukiwania
z planera):

| przelot | kolejność | kurs [°] | wejście E (lat, lon) | D1 (lat, lon) | D2 (lat, lon) | odstęp zwolnień | dojście | trasa od końca przeszukiwania |
|---|---|---|---|---|---|---|---|---|
| zdjecia2 | manekin → namiot | 254,5 | 52.2390321, 16.2363445 | 52.2389121, 16.2356391 | 52.2387902, 16.2349230 | 3,63 s | Dubins LSL 173 m | 304 m (odwrotnie: 546 m) |
| zdjecia3 | namiot → manekin | 217,0 | 52.2393988, 16.2354724 | 52.2390398, 16.2350322 | 52.2388308, 16.2347761 | 2,08 s | Dubins LSL 258 m | 367 m (odwrotnie: 438 m) |

Wysokość przelotu: 140,1 m MSL (oba przeloty). AGL nad celami: 49,8 / 50,2 m (`zdjecia2`) i 50,0 / 50,0 m
(`zdjecia3`). Czas spadania 3,35–3,36 s, zasięg 44,1–44,2 m. W poprzedniej wersji (dwa osobne podejścia,
koniec przeszukiwania z configu) trasa do drugiego zrzutu miała 467 / 529 m.
Odległość przewidywanego punktu uderzenia od celu wynosi 0,000 m, ale to tylko kontrola spójności: ten sam
model liczy punkt zwolnienia i symulację sprawdzającą. Rzeczywisty błąd zrzutu wynika z niepewności celu
(R95 ≈ 5 m, sekcja 4) oraz z parametrów ładunku i wiatru (sekcja 5).
Test failsafe (`--simulate-missing tent`, `results/_test_failsafe/`) dał prostą przez wykryty manekin
i punkt zapasowy namiotu: kurs 260,8°, odstęp zwolnień 5,86 s.

**Zalecana prędkość zrzutu: 14 m/s.** Uzasadnienie (liczby z `results/ballistics.md`): mniejsza prędkość
oznacza krótszy zasięg balistyczny (44,2 m wobec 61,7 m przy 20 m/s), mniejszy wpływ błędu chwili
zwolnienia (0,1 s = 1,4 m wobec 2,0 m) i mniejszy promień zakrętu (34,6 m wobec 70,6 m), a więc krótsze
manewry nad małą strefą. Jednocześnie zostaje ~17% zapasu nad dolną granicą 12 m/s. Większa prędkość
wydłuża też odstęp D1–D2 w metrach, ale skraca go w sekundach.

## 8. Logowanie (`src/logger.py`)
Wpis: `czas UTC | +czas od startu | moduł | poziom | treść`. Każde uruchomienie → osobny katalog
`logs/YYYYMMDD_HHMMSS_<nazwa>/`. WARNING/ERROR → natychmiastowy `flush` (ERROR także `fsync`), pozostałe
co 50 wpisów lub co 1 s, plus `atexit` i obsługa SIGINT/SIGTERM — log jest kompletny po przerwaniu.
Logowane: konfiguracja, pozycja/wysokość/orientacja/prędkość każdego zdjęcia (DEBUG `IMG`), odrzucone
zdjęcia z powodem, każda detekcja (`DET`), każda geolokalizacja z niepewnością (`GEO`), cele (`CEL`),
odrzucone skupiska, parametry ładunku, tabela balistyczna, punkty zrzutu, decyzje awaryjne (`FAILSAFE`),
błędy, czasy etapów. Narzut (`src/bench_logging.py`): 5,5 µs na wpis INFO, 8 µs WARNING (flush), 29–36 µs ERROR
(flush + fsync), 0,09 µs na odfiltrowany DEBUG. Pełne uruchomienie dla przelotu to 270–420 wpisów
(63–91 kB) ≈ 1,5–2,3 ms, czyli ~0,03% czasu uruchomienia (5,9–6,8 s, z czego ~5–6 s to wczytanie
modelu i inferencja).

**Odtworzenie przebiegu z logu** (`logs/<data>_<przelot>/etap1.log`): `grep " IMG "` — pozycja,
wysokość, orientacja, prędkość dla każdego zdjęcia; `grep ODRZUCONE` — odrzucone zdjęcia z powodem;
`grep " DET "` — detekcje; `grep " GEO "` — współrzędne każdej detekcji z σ; `grep "CEL\|Odrzucone skupisko"`
— cele; `grep "Balistyka\|Parametry ładunku"`; `grep "ZRZUT"` — przelot zrzutowy, D1/D2, decyzja kierunku;
`grep "Trasa\|Ocena\|Koniec przeszukiwania"` — trasa przeszukiwania stałopłata;
`grep -E "WARNING|ERROR|FAILSAFE"` — awarie i decyzje. Test procedury awaryjnej:
`--simulate-missing tent` (log `logs/*_zdjecia3` z wpisem `FAILSAFE: klasa tent niewykryta -> punkt
zapasowy`, wyniki w `results/_test_failsafe/`).

## 9. Założenia i ograniczenia
**Założenia:** płaski teren lokalnie wokół celu (NMT co 25 m, interpolacja), kamera otworkowa bez
dystorsji, sztywny montaż kamery względem autopilota (stałe offsety), orientacja z AHRS bez opóźnienia,
jeden namiot i jeden człowiek na przelot, ładunek = kula 0,5 kg, wiatr 0, lot poziomy ze stałą prędkością
w chwili zrzutu (stała prędkość względem ziemi wzdłuż prostej zrzutowej), punkt i kurs końca przeszukiwania = koniec
trasy z planera stałopłata (albo z configu + kurs ostatniego odcinka telemetrii z V > 5 m/s), trasa przeszukiwania
liczona dla wiatru 0 (z wiatrem promień zakrętu nad ziemią rośnie po stronie z wiatrem).

**Ograniczenia i co może pójść źle:**
- Kalibracja montażu jest wyznaczona z kilkunastu detekcji i jednego punktu kontrolnego; przeniesienie
  między przelotami daje ~4 m błędu (walidacja krzyżowa). W Etapie 3 (inny samolot, inna kamera/montaż)
  kalibrację trzeba powtórzyć — kod jest gotowy (`src/calibrate.py`, `src/gcp_check.py`).
- Błąd bezwzględny jest ograniczony przez GPS (h_acc ≈ 2,5 m, w dużej części systematyczny) — R95 ≈ 5 m.
- Brak kalibracji dystorsji obiektywu (błąd rośnie przy brzegach kadru; tam leży część obserwacji).
- Odchyłka znacznika czasu zdjęcia jest nieznana; dane wskazują brak potrzeby ekstrapolacji (λ = 0),
  ale przy 20 m/s błąd 0,1 s to 2 m.
- Weryfikacja AGL: jedna metoda (regresja rozmiaru namiotu na dwóch wysokościach) daje wynik niezgodny
  z NMT; uznałem ją za niewiarygodną (opis w 3.4), ale to warto sprawdzić na większej liczbie danych.
- Zdjęcia testowe nie mają etykiet: jakość detekcji na nich oceniona wizualnie i przez spójność
  geometryczną (wszystkie detekcje na wysokości przelotu poprawne, brak pominięć), nie metrykami.
- Telemetria pochodzi z wielowirnikowca; w Etapie 3 stałopłat będzie miał inne kąty (pitch ~0–5°,
  przechylenia w zakrętach do 30°) — filtr zdjęć (|roll| > 25°) i kalibracja to uwzględniają, ale
  bias AHRS będzie inny.
- Parametry ładunku (m, Cd, A) są założone — największe źródło błędu zrzutu po prędkości.
- Trasa przeszukiwania i przelot zrzutowy są zaplanowane geometrycznie (Dubins, wiatr 0 dla trasy przeszukiwania);
  nie były jeszcze sprawdzone w SITL ArduPlane — rzeczywisty tor autopilota (L1/TECS) będzie odbiegał od łuków
  Dubinsa, a przy wietrze zakręty z wiatrem są szersze nad ziemią. To pierwsze zadanie Etapu 2.

**Co warto poprawić:** pomiar Cd/masy ładunku i zrzut próbny; kalibracja kamery (dystorsja) szachownicą;
więcej punktów kontrolnych (np. markery na ziemi) i wspólna kalibracja z pełną mozaiką (fotometryczna
zgodność nakładających się zdjęć); estymata wiatru z autopilota; trening z większą liczbą ciemnych
zdjęć z kamery AR0234 (domena testowa) i ewentualnie wariant imgsz 1280 trenowany od początku;
TensorRT FP16 na Jetsonie i pomiar czasu tam.

## 10. Do wyjaśnienia przez zespół

Kluczowe fragmenty kodu, które każdy członek zespołu powinien umieć omówić na prezentacji
(numery linii aktualne na dzień oddania Etapu 1).

1. **Piksel → teren: `geo.project()` (`src/geo.py:282`).** Cały łańcuch z sekcji 3.2 w ~30 liniach,
   wektorowo dla wielu pikseli naraz: promień w układzie kamery → `mount.R` (wariant montażu) →
   `R_ned_body()` z roll/pitch/yaw minus offsety → przecięcie z płaszczyzną `t = AGL / r_D` → iteracja
   z wysokością terenu NMT w punkcie przecięcia. Pytania kontrolne: dlaczego dla pitch = +10° punkt
   wypada 8,8 m *przed* samolotem (test `test_pitch_10deg_shifts_forward`)? Po co warunek `down > 0.05`?
2. **Macierz rotacji ZYX: `geo.R_ned_body()` (`src/geo.py:78`).** Konwencja lotnicza: najpierw yaw
   wokół osi D, potem pitch wokół nowej osi E, na końcu roll wokół osi przodu. Kolumna 3 macierzy to
   kierunek osi „dół” kadłuba w NED — dla kamery w nadirze to oś optyczna.
3. **Kalibracja montażu: `geo.calibrate()` + `geo.concentration_score()` (`src/geo.py:347`, `:371`).**
   Kryterium „ile obserwacji tego samego obiektu się pokrywa” (maksimum gęstości jądrowej) + składnik
   punktu kontrolnego. Dlaczego przeloty w przeciwnych kierunkach ujawniają błędy orientacji? Dlaczego
   sam rozrzut detekcji nie odróżnia offsetu pitch od opóźnienia zdjęcia, a GCP z zawisu tak?
4. **Niepewność Monte Carlo: `geo.mc_uncertainty()` (`src/geo.py:328`).** Losujemy zaburzenia GPS,
   wysokości, orientacji i piksela, rzutujemy 200 razy, liczymy kowariancję. Skąd `h_acc/√2`
   (błąd poziomy radialny → na oś)?
5. **Łączenie detekcji: `fuse.fuse()` i `fuse.summarize_cluster()` (`src/fuse.py:34`, `:62`).** DBSCAN
   per klasa, średnia ważona `conf/σ²`, dlaczego σ celu ma składnik GPS, który nie maleje z liczbą zdjęć,
   jak liczony jest CEP50/R95, co się dzieje, gdy klasy nie wykryto (punkt zapasowy).
6. **Balistyka RK4: `ballistics.simulate()` (`src/ballistics.py:58`).** Równanie ruchu z oporem
   kwadratowym względem powietrza (wiatr!), 4 etapy RK4, interpolacja chwili uderzenia, opóźnienie
   mechanizmu jako lot z samolotem. Test: przy Cd = 0 wynik = parabola (`test_vacuum_matches_parabola`).
7. **Przelot zrzutowy w jednej prostej: `drop_planner.plan()` + `_pass_geometry()` + `dubins_shortest()`
   (`src/drop_planner.py:177`, `:157`, `:80`).** Kurs = kierunek T1→T2 (iterowany do kierunku D1→D2 przy
   wietrze), D_i = T_i − wektor balistyczny, prosta 50 m przed D1 i 30 m za D2, wybór kolejności celów po długości
   dojścia Dubinsa, kontrola odstępu zwolnień ≥ 1 s, failsafe `targets_with_fallback()` (`:126`). Testy:
   `tests/test_drop_line.py` (współliniowość < 0,1 m, kolejność, wiatr, jeden cel / brak celów).
8. **Trasa przeszukiwania: `search_planner.lane_order()` + `plan_route()` + `evaluate()`
   (`src/search_planner.py:333`, `:381`, `:456`).** Dlaczego pas 0 idzie przez środek, skąd odstęp 18 m
   i dlaczego przy 2R = 69 m wewnętrzne zakręty spirali muszą być pętlami łza/omega (Dubins RLR), dlaczego do
   pokrycia liczą się tylko kadry z przechyleniem ≤ 10°. Eksport misji `export_waypoints()` (`:538`):
   co oznacza ramka 3 i komenda 206. Testy: `tests/test_search_planner.py`.
9. **Logowanie odporne na przerwanie: `logger.FlushingFileHandler` (`src/logger.py:32`).** Flush
   natychmiast dla WARNING/ERROR (+`fsync` dla ERROR), okresowo dla reszty, `atexit` + obsługa SIGTERM;
   zmierzony koszt wpisu (sekcja 8).
