# Raport z lotu SITL: 20261207_071928_12_wiatr_w_plecy_4ms

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `12_wiatr_w_plecy_4ms.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 tent (punkt zapasowy), D2 mannequin (punkt zapasowy), kurs 287.0 deg, 109 elem.; v2: D1 mannequin (cel z mission_input.yaml), D2 tent (cel z mission_input.yaml), kurs 281.5 deg, 109 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 6.6 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.8 | 41.4 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.7 | 45.7 | 4.3 | misja v1 wgrana i zweryfikowana (109 elementów, ogon zapasowy) |
| TAKEOFF | 8.5 | 50.0 | 8.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.2 | 58.1 | 65.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.1 | 123.1 | 298.5 | początek spirali (punkt 13) |
| DROP_UPDATE | 82.6 | 421.6 | 35.9 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 89.8 | 457.5 | 187.6 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 127.2 | 645.1 | 51.9 | sekwencja lądowania (DO_LAND_START, punkt 105) |
| LANDED | 137.6 | 697.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **647.1 s**.

## Start

Kurs na rozbiegu (GPS, 290 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.35°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 4.00 m/s z 282° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 282 | -0.80 / +3.92 | SIM_WIND_SPD 4, SIM_WIND_DIR 281.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 3.98 | 281 | -0.77 / +3.90 | średnia wektorowa 61 próbek z t 362-422 s, rozrzut RMS 0.03 m/s, chwilowo 3.95-4.02 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 3.98 | 281 | -0.77 / +3.90 | autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.03 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.03 m/s** (wzdłuż kursu zrzutu +0.02 m/s, w poprzek +0.02 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **93.32%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 174/298 kadrów, w strefie 106); AGL (NMT) kadrów w strefie: średnio 49.7 m (47.5–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **334.4 s** (+18.0% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 282° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 42.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.088 (+8.8%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 93.32% (**5.68 p.p. poniżej kryterium 99.0%**); dziury 1923 m² (brzeg długi 509, krótki 954, środek 460; przyczyna przechylenie 1734 / położenie 189 m²); pasy 287°: kąt znoszenia -1.7°, odchyłka od pasa -0.1 m (95% |0.4|), V nad ziemią 10.1 m/s; pasy 107°: kąt znoszenia +0.7°, odchyłka od pasa -0.1 m (95% |4.1|), V nad ziemią 18.1 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **1923 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.34%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 509 | 406 | 103 |
| brzeg krótki (końce pasów) | 954 | 869 | 85 |
| środek strefy | 460 | 459 | 1 |
| **razem** | **1923** | 1734 | 189 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 1923 | brzeg krótki (końce pasów) | 3 (+36.0 m) | wejście: → pas 3 RLR 317° (pętla) | 1734 / 189 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 23.6 m, maks. 94.7 m; pasy nad strefą średnio 0.4 m, 95% ≤ 1.7 m, maks. 9.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 5.3%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 12.9 / 41.8 | 33 | -6.1 / +21.9 | 41.5 |
| → 2 (-18.0 m): RLR 354° (pętla) | 40.1 / 94.7 | 40 | +1.3 / -1.2 | 3.5 |
| → 3 (+36.0 m): RLR 317° (pętla) | 11.9 / 35.5 | 32 | -9.4 / +15.3 | 35.2 |
| → 4 (-36.0 m): RLR 265° (pętla) | 35.0 / 72.6 | 39 | -0.1 / +0.2 | 3.7 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 9.6 / 27.8 | 29 | -18.4 / -1.4 | 29.5 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 15.8 / 24.6 | 47 | -0.6 / +2.5 | 6.8 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio -0.5°, maks. |2.4|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 2388 | -1.7 | 10.1 | -0.1 | 0.4 | 0.2 |
| 107° | 960 | +0.7 | 18.1 | -0.1 | 4.1 | 4.2 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.25 | 32.55 | 33.95 | 59 |
| search | 9.18 | 49.58 | 96.40 | 622 |
| drop_approach | 41.59 | 94.70 | 97.59 | 99 |
| drop_pass | 11.54 | 56.39 | 65.79 | 43 |

## Zrzuty

Plan: mannequin → tent, kurs 281.5°, V = 14 m/s nad ziemią / 17.98 m/s względem powietrza, kąt znoszenia -0.1°, 50 m AGL, jeden przelot, odstęp zwolnień 7.64 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 281.5 deg, 14 m/s nad ziemią / 17.98 m/s względem powietrza, jeden przelot, trasa 979 m; wiatr 3.98 m/s z 281° (autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.03 m/s); odrzucone: tent -> mannequin: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.02 m/s, granica zakresu 12)

Prosta zrzutowa (226 próbek telemetrii): prędkość względem powietrza 17.90 m/s (17.63-18.03; plan 17.98; zakres 12-20 m/s: **OK**), nad ziemią 14.27 m/s (plan 14), kąt znoszenia -2.7° (plan -0.1°, maks. |10.0|°), maks. |przechylenie| 20.0°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | cel z mission_input.yaml | 521.95 | +0.11 / +0.87 | 49.32 | 14.06 | 279.8 | +0.2 | **0.56** (+0.33 / -0.45) |
| 2 | namiot | cel z mission_input.yaml | 529.55 | +0.48 / -0.22 | 50.37 | 14.17 | 281.6 | +0.0 | **1.04** (+1.02 / -0.15) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.56 (+0.33 / -0.45) | -2.49 / +0.02 | 0.56 (+0.35 / -0.44) | -2.47 / +0.03 | 3.36 |
| 2 | 1.04 (+1.02 / -0.15) | -2.55 / -0.00 | 1.05 (+1.04 / -0.14) | -2.53 / +0.01 | 3.40 |

## Lądowanie

Kurs lądowania 286.1° (DECYZJA lądowanie: kurs 286.1 deg; wiatr 3.98 m/s z 281° (autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.03 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2336374, 16.2491267, -15.7 m względem planowanego punktu wzdłuż osi, +0.07 m w poprzek, na pasie: True.
Zatrzymanie: 1164.6 m przed końcem pasa, -0.16 m od osi, na pasie: **True**; dobieg od przyziemienia 9.4 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000039.BIN`: 213 komunikatów misji (MSG), zmiany trybu: 49.9 s → 10, 429.8 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 521.954 (40 ms) | 521.954 | +0.11 / +0.87 m | +0.11 / +0.87 m |
| 2 | 529.555 (40 ms) | 529.555 | +0.47 / -0.22 m | +0.48 / -0.22 m |

Przyziemienie (SITL „Hit ground”): 13.6 m za progiem, -16.4 m względem NAV_LAND, +0.08 m od osi, AGL (NMT) +0.29 m, na pasie: True. Zatrzymanie: -6.4 m względem NAV_LAND (dobieg 10.0 m), 1165 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ❌ pokrycie strefy 93.32% ≥ 99.0%
- ✅ czas przeszukiwania 334.4 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +18.0%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
