# Raport z lotu SITL: 20261204_115746_13_wiatr_7ms_45st

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `13_wiatr_7ms_45st.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 tent (punkt zapasowy), D2 mannequin (punkt zapasowy), kurs 287.1 deg, 109 elem.; v2: D1 mannequin (cel z mission_input.yaml), D2 tent (cel z mission_input.yaml), kurs 281.5 deg, 109 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.9 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.9 | 41.5 | 4.4 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.8 | 45.9 | 0.1 | misja v1 wgrana i zweryfikowana (109 elementów, ogon zapasowy) |
| TAKEOFF | 7.8 | 46.0 | 7.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.3 | 53.6 | 86.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 26.5 | 139.6 | 367.5 | początek spirali (punkt 13) |
| DROP_UPDATE | 99.8 | 507.1 | 45.1 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 108.7 | 552.1 | 194.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 147.4 | 746.1 | 73.9 | sekwencja lądowania (DO_LAND_START, punkt 105) |
| LANDED | 162.2 | 820.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **774.1 s**.

## Start

Kurs na rozbiegu (GPS, 244 próbek): 296.22° vs oś pasa 286.08° → odchyłka **+10.14°** (maks. 11.12°), kryterium ±10.0°: **NIE**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 7.00 | 326 | -5.84 / +3.86 | SIM_WIND_SPD 7, SIM_WIND_DIR 326.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 6.94 | 326 | -5.76 / +3.87 | średnia wektorowa 60 próbek z t 448-507 s, rozrzut RMS 0.02 m/s, chwilowo 6.92-6.97 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 6.94 | 326 | -5.76 / +3.87 | autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.07 m/s** (wzdłuż kursu zrzutu +0.01 m/s, w poprzek +0.07 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **81.83%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 178/313 kadrów, w strefie 90); AGL (NMT) kadrów w strefie: średnio 49.1 m (47.2–52.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **412.6 s** (+45.5% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 7.0 m/s z 326° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 42.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.264 (+26.4%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 81.83% (**17.17 p.p. poniżej kryterium 99.0%**); dziury 5232 m² (brzeg długi 1357, krótki 944, środek 2931; przyczyna przechylenie 3639 / położenie 1593 m²); pasy 287°: kąt znoszenia +18.1°, odchyłka od pasa -0.1 m (95% |0.3|), V nad ziemią 8.0 m/s; pasy 107°: kąt znoszenia -18.4°, odchyłka od pasa +4.1 m (95% |33.5|), V nad ziemią 18.5 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **5232 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 94.47%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 1357 | 694 | 663 |
| brzeg krótki (końce pasów) | 944 | 235 | 709 |
| środek strefy | 2931 | 2710 | 221 |
| **razem** | **5232** | 3639 | 1593 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 5214 | środek strefy | 3 (+36.0 m) | wejście: → pas 3 RLR 317° (pętla) | 3629 / 1585 |
| 8 | środek strefy | 1 (+18.0 m) | wyjście: → pas 2 RLR 354° (pętla) | 8 / 0 |
| 4 | brzeg długi (pasy skrajne) | 5 (+53.1 m) | wyjście: → pas 6 LSL 180° (zawrót) | 0 / 4 |
| 3 | środek strefy | 1 (+18.0 m) | wyjście: → pas 2 RLR 354° (pętla) | 0 / 3 |
| 3 | środek strefy | 1 (+18.0 m) | wyjście: → pas 2 RLR 354° (pętla) | 2 / 1 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 24.5 m, maks. 97.5 m; pasy nad strefą średnio 1.5 m, 95% ≤ 5.7 m, maks. 37.6 m. Próbki śladu nad strefą z |przechyleniem| > progu: 9.6%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.3 / 91.9 | 35 | +37.5 / +30.0 | 91.8 |
| → 2 (-18.0 m): RLR 354° (pętla) | 39.7 / 97.5 | 27 | +0.5 / -1.2 | 2.8 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.4 / 83.5 | 38 | -63.9 / -10.4 | 83.8 |
| → 4 (-36.0 m): RLR 265° (pętla) | 26.7 / 65.3 | 24 | -0.1 / +0.3 | 2.4 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 18.0 / 69.2 | 47 | -75.7 / -30.1 | 77.9 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 8.5 / 17.7 | 17 | -0.1 / +1.6 | 4.5 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +9.3°, maks. |19.6|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 3019 | +18.1 | 8.0 | -0.1 | 0.3 | 0.2 |
| 107° | 815 | -18.4 | 18.5 | +4.1 | 33.5 | 10.9 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 4.94 | 10.72 | 12.07 | 75 |
| search | 11.70 | 65.57 | 97.70 | 769 |
| drop_approach | 67.06 | 203.62 | 205.95 | 98 |
| drop_pass | 58.79 | 163.63 | 177.56 | 59 |

## Zrzuty

Plan: mannequin → tent, kurs 281.5°, V = 14 m/s nad ziemią / 19.56 m/s względem powietrza, kąt znoszenia +14.4°, 50 m AGL, jeden przelot, odstęp zwolnień 7.64 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 281.5 deg, 14 m/s nad ziemią / 19.56 m/s względem powietrza, jeden przelot, trasa 978 m; wiatr 6.94 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: tent -> mannequin: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.08 m/s, granica zakresu 12)

Prosta zrzutowa (306 próbek telemetrii): prędkość względem powietrza 19.51 m/s (19.24-19.72; plan 19.56; zakres 12-20 m/s: **OK**), nad ziemią 13.13 m/s (plan 14), kąt znoszenia +5.3° (plan +14.4°, maks. |15.0|°), maks. |przechylenie| 18.5°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | cel z mission_input.yaml | 623.65 | +0.43 / -2.09 | 49.25 | 13.44 | 296.6 | -16.5 | **9.03** (-2.74 / +8.61) |
| 2 | namiot | cel z mission_input.yaml | 631.25 | -0.07 / +0.13 | 50.19 | 14.17 | 280.5 | +1.1 | **0.85** (+0.42 / -0.74) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 9.03 (-2.74 / +8.61) | -3.37 / -2.67 | 9.07 (-2.73 / +8.65) | -3.35 / -2.63 | 3.37 |
| 2 | 0.85 (+0.42 / -0.74) | -3.36 / -2.44 | 0.82 (+0.43 / -0.70) | -3.35 / -2.40 | 3.40 |

## Lądowanie

Kurs lądowania 286.1° (DECYZJA lądowanie: kurs 286.1 deg; wiatr 6.94 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2336183, 16.2491495, -17.7 m względem planowanego punktu wzdłuż osi, -1.54 m w poprzek, na pasie: True.
Zatrzymanie: 1174.3 m przed końcem pasa, -0.40 m od osi, na pasie: **True**; dobieg od przyziemienia 1.8 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000036.BIN`: 213 komunikatów misji (MSG), zmiany trybu: 46.0 s → 10, 517.1 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 623.655 (40 ms) | 623.655 | +0.42 / -2.09 m | +0.43 / -2.09 m |
| 2 | 631.255 (40 ms) | 631.255 | -0.08 / +0.13 m | -0.07 / +0.13 m |

Przyziemienie (SITL „Hit ground”): 12.0 m za progiem, -18.0 m względem NAV_LAND, -1.55 m od osi, AGL (NMT) +0.20 m, na pasie: True. Zatrzymanie: -16.0 m względem NAV_LAND (dobieg 2.0 m), 1174 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ❌ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ❌ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ❌ pokrycie strefy 81.83% ≥ 99.0%
- ❌ czas przeszukiwania 412.6 s > 340.2 s (limit +20.0% względem 283.5 s, lot +45.5%) - KRYTERIUM NIESPEŁNIONE

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
