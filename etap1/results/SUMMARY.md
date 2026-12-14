# AKL Etap 1 - podsumowanie wyników

Wszystkie liczby poniżej pochodzą z plików wynikowych wygenerowanych przez kod (`results/<przelot>/*.json`, `results/model_metrics.json`).

## Model detekcji

Model: best.pt, imgsz 960. Inferencja: MPS imgsz 960: mediana 11.1 ms/zdjęcie (p95 12.3 ms), szczytowe RSS procesu 785 MB

| zbiór | klasa | P | R | mAP50 | mAP50-95 |
|---|---|---|---|---|---|
| valid | wszystkie | 0.922 | 0.906 | 0.939 | 0.676 |
| valid | mannequin | 0.902 | 0.815 | 0.886 | 0.536 |
| valid | tent | 0.941 | 0.996 | 0.992 | 0.815 |
| test | wszystkie | 0.929 | 0.882 | 0.930 | 0.682 |
| test | mannequin | 0.924 | 0.764 | 0.867 | 0.551 |
| test | tent | 0.933 | 1.000 | 0.994 | 0.813 |

## Geolokalizacja

Montaż kamery (kalibracja na obu przelotach): wariant `rot270`, offset roll +11.5°, pitch -4.0° (szczegóły: `results/calibration.md`). Wysokość AGL = alt_msl − NMT GUGiK (weryfikacja: `results/agl_check.md`).

## Cele

| przelot | cel | lat | lon | σ [m] | CEP50 [m] | R95 [m] | obserwacje (zdjęcia) | conf max | conf średnia | conf zagregowana | uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|
| zdjecia2 | człowiek (manekin) | 52.2388063 | 16.2350174 | 1.99 | 2.35 | 4.88 | 7 (7) | 0.818 | 0.787 | 1.000 |  |
| zdjecia2 | namiot | 52.2386840 | 16.2342993 | 2.03 | 2.39 | 4.97 | 6 (6) | 0.901 | 0.814 | 1.000 |  |
| zdjecia3 | człowiek (manekin) | 52.2385138 | 16.2343875 | 2.01 | 2.36 | 4.91 | 4 (4) | 0.826 | 0.812 | 0.999 |  |
| zdjecia3 | namiot | 52.2387228 | 16.2346437 | 2.08 | 2.45 | 5.09 | 3 (3) | 0.889 | 0.865 | 0.998 |  |

## Trasa przeszukiwania dla stałopłata (`results/search_plan/`)

Wzorzec: **spiral** (rozszerzająca się spirala prostokątna od środka strefy). Strefa 242.4 × 118.7 m, oś 107.0°. V = 14.0 m/s, H = 50.0 m AGL, R = 34.6 m, kadr 36.0 m wzdłuż × 22.5 m w poprzek trasy, odstęp pasów 18.0 m, zdjęcia 0.97 Hz.

Pasy (offset od osi, kolejno): +0.0, +18.0, -18.0, +36.0, -36.0, +48.1, -48.1 m; pokrycie 100.00%, trasa 2819 m, czas 201 s, zdjęcia 196 (użyteczne 122), zakręty 6 (w tym 3 pętli łza/omega). Misja ArduPilot: `results/search_plan/search_mission.waypoints`.

| miara | spirala od środka (racetrack) | pasy z przeskokiem (co drugi) | pasy kolejno (kosiarka) | pasy, optymalna kolejność (odniesienie) |
|---|---|---|---|---|
| pokrycie strefy [%] | 100.00 | 100.00 | 100.00 | 100.00 |
| maks. luka w pokryciu [m] | 0.0 | 0.0 | 0.0 | 0.0 |
| długość trasy [m] | 2819 | 3126 | 3242 | 2703 |
|   w tym proste (pasy) [m] | 1835 | 1835 | 1835 | 1835 |
|   w tym zakręty [m] | 984 | 1290 | 1406 | 867 |
| czas lotu [s] | 201 | 223 | 232 | 193 |
| liczba pasów | 7 | 7 | 7 | 7 |
| zakręty / w tym pętle łza-omega | 6 / 3 | 6 / 6 | 6 / 6 | 6 / 3 |
| zdjęcia razem / użyteczne | 196 / 122 | 218 / 122 | 226 / 122 | 188 / 124 |
| czas do pokrycia środka strefy [s] | 8 | 180 | 115 | 183 |
| czas do 50% pokrycia [s] | 101 | 78 | 112 | 69 |
| czas do 95% pokrycia [s] | 191 | 207 | 221 | 184 |
| zakręty nad strefą [m] | 0 | 0 | 0 | 0 |
| min. promień krzywizny [m] | 34.6 | 34.6 | 34.6 | 34.6 |


## Przelot zrzutowy (oba zrzuty na jednej prostej)

| przelot | koniec przeszukiwania | kolejność | kurs [°] | V [m/s] | wejście (lat, lon) | odstęp zwolnień [s] | dojście |
|---|---|---|---|---|---|---|---|
| zdjecia2 | planner: 52.2380324, 16.2363601 (kurs 107°) | człowiek (manekin) → namiot | 254.5 | 14 | 52.2390321, 16.2363445 | 3.63 | Dubins LSL: łuki 66 m / 62 m, prosta 45 m |
| zdjecia3 | planner: 52.2380324, 16.2363601 (kurs 107°) | namiot → człowiek (manekin) | 217.0 | 14 | 52.2393988, 16.2354724 | 2.08 | Dubins LSL: łuki 79 m / 72 m, prosta 107 m |

| przelot | punkt | cel | lat | lon | AGL [m] | MSL [m] | t spadania [s] | zasięg [m] | uderzenie (lat, lon) | uderzenie–cel [m] |
|---|---|---|---|---|---|---|---|---|---|---|
| zdjecia2 | D1 | człowiek (manekin) | 52.2389121 | 16.2356391 | 49.8 | 140.1 | 3.35 | 44.1 | 52.2388063, 16.2350174 | 0.000 |
| zdjecia2 | D2 | namiot | 52.2387902 | 16.2349230 | 50.2 | 140.1 | 3.36 | 44.2 | 52.2386840, 16.2342993 | 0.000 |
| zdjecia3 | D1 | namiot | 52.2390398 | 16.2350322 | 50.0 | 140.1 | 3.35 | 44.1 | 52.2387228, 16.2346437 | 0.000 |
| zdjecia3 | D2 | człowiek (manekin) | 52.2388308 | 16.2347761 | 50.0 | 140.1 | 3.35 | 44.1 | 52.2385138, 16.2343875 | 0.000 |

- **zdjecia2**: trasa od końca przeszukiwania do końca prostej zrzutowej 304 m, min. promień zakrętu 34.6 m.
- **zdjecia3**: trasa od końca przeszukiwania do końca prostej zrzutowej 367 m, min. promień zakrętu 34.6 m.

## Weryfikacja

- Punkt kontrolny (krzyż na drodze kołowania, 30 zdjęć): błąd bezwzględny po kalibracji mediana 2.12 m, RMS 2.62 m, |średni wektor| 1.05 m (naiwny montaż: RMS 18.51 m).
- AGL z ruchu obiektów (pełny model): pełny model geometrii (skalibrowany montaż): skala AGL, przy której położenia obiektu z dwóch kolejnych zdjęć się pokrywają: **s = 1.040** (95% bootstrap 1.005–1.070) → AGL ≈ 51.7 m vs NMT 49.7 m.
- Kompletność detekcji na zdjęciach testowych: `results/recall_check.md` (rzut wsteczny celów).

Mapy: `results/<przelot>/map.html` (interaktywna) i `map.png`; trasa przeszukiwania: `results/search_plan/search_plan.png`, `search_compare.png`. Balistyka: `results/ballistics.md`.

