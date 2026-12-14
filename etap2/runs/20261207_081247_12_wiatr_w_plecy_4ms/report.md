# Raport z lotu SITL: 20261207_081247_12_wiatr_w_plecy_4ms

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `12_wiatr_w_plecy_4ms.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 tent (punkt zapasowy), D2 mannequin (punkt zapasowy), kurs 287.0 deg, 166 elem.; v2: D1 mannequin (cel z mission_input.yaml), D2 tent (cel z mission_input.yaml), kurs 281.5 deg, 165 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.7 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.8 | 41.6 | 6.7 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 8.2 | 48.3 | 4.7 | misja v1 wgrana i zweryfikowana (166 elementów, ogon zapasowy) |
| TAKEOFF | 9.1 | 53.0 | 7.5 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.6 | 60.5 | 80.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 26.7 | 141.0 | 399.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 106.2 | 540.0 | 20.8 | bieżący punkt 120 >= 120 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 110.3 | 560.8 | 185.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 147.3 | 746.3 | 50.7 | sekwencja lądowania (DO_LAND_START, punkt 161) |
| LANDED | 157.5 | 797.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **744.0 s**.

## Start

Kurs na rozbiegu (GPS, 296 próbek): 286.11° vs oś pasa 286.08° → odchyłka **+0.03°** (maks. 0.37°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 107.0 deg, przelot 531 m; wiatr 4.00 m/s z 282° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 1010 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 282 | -0.80 / +3.92 | SIM_WIND_SPD 4, SIM_WIND_DIR 281.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 3.95 | 281 | -0.76 / +3.88 | średnia wektorowa 61 próbek z t 480-540 s, rozrzut RMS 0.02 m/s, chwilowo 3.94-3.99 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 3.95 | 281 | -0.76 / +3.88 | autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.05 m/s** (wzdłuż kursu zrzutu +0.05 m/s, w poprzek +0.02 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 5143 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **99.97%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 210/391 kadrów, w strefie 118); AGL (NMT) kadrów w strefie: średnio 50.1 m (47.1–51.9 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **419.8 s** (+48.1% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 282° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 70.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 107°/287°): ×1.088 (+8.8%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 99.97% (kryterium 99.0% spełnione); dziury 9 m² (brzeg długi 0, krótki 8, środek 1; przyczyna przechylenie 0 / położenie 9 m²); pasy 107°: kąt znoszenia +2.1°, odchyłka od pasa +0.1 m (95% |4.0|), V nad ziemią 18.1 m/s; pasy 287°: kąt znoszenia -1.8°, odchyłka od pasa -0.3 m (95% |0.6|), V nad ziemią 10.1 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **9 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.97%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 0 | 0 | 0 |
| brzeg krótki (końce pasów) | 8 | 0 | 8 |
| środek strefy | 1 | 0 | 1 |
| **razem** | **9** | 0 | 9 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 4 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 0 / 4 |
| 2 | brzeg krótki (końce pasów) | 6 (-53.1 m) | wejście: → pas 6 RLR 292° (pętla) | 0 / 2 |
| 2 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 0 / 2 |
| 1 | środek strefy | 0 (+0.0 m) | - | 0 / 1 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 13.0 m, maks. 49.8 m; pasy nad strefą średnio 0.7 m, 95% ≤ 1.7 m, maks. 9.7 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 400° (pętla) | 16.6 / 49.6 | 32 | -0.2 / -1.7 | 6.0 |
| → 2 (-18.0 m): RLR 382° (pętla) | 9.1 / 22.3 | 10 | +9.9 / +6.3 | 13.0 |
| → 3 (+36.0 m): RLR 362° (pętla) | 16.9 / 49.8 | 31 | -0.4 / -1.9 | 5.0 |
| → 4 (-36.0 m): RLR 341° (pętla) | 8.9 / 21.6 | 9 | +5.1 / +5.2 | 9.2 |
| → 5 (+53.1 m): RLR 319° (pętla) | 16.3 / 46.2 | 30 | -0.3 / -1.6 | 3.7 |
| → 6 (-53.1 m): RLR 292° (pętla) | 8.5 / 20.6 | 9 | +1.4 / +7.4 | 16.0 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.5°, maks. |6.4|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 107° | 1340 | +2.1 | 18.1 | +0.1 | 4.0 | 1.7 |
| 287° | 1790 | -1.8 | 10.1 | -0.3 | 0.6 | 0.2 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 3.22 | 14.10 | 17.15 | 87 |
| search | 5.70 | 22.18 | 50.56 | 784 |
| drop_approach | 10.91 | 30.89 | 31.55 | 67 |
| drop_pass | 0.86 | 4.82 | 6.71 | 55 |

## Zrzuty

Plan: mannequin → tent, kurs 281.5°, V = 14 m/s nad ziemią / 17.95 m/s względem powietrza, kąt znoszenia -0.1°, 50 m AGL, jeden przelot, odstęp zwolnień 7.64 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 281.5 deg, 14 m/s nad ziemią / 17.95 m/s względem powietrza, jeden przelot, trasa 860 m; wiatr 3.95 m/s z 281° (autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: tent -> mannequin: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.05 m/s, granica zakresu 12)

Prosta zrzutowa (315 próbek telemetrii): prędkość względem powietrza 17.74 m/s (14.01-18.65; plan 17.95; zakres 12-20 m/s: **OK**), nad ziemią 13.92 m/s (plan 14), kąt znoszenia -0.3° (plan -0.1°, maks. |2.7|°), maks. |przechylenie| 9.5°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | cel z mission_input.yaml | 614.35 | +0.74 / +0.23 | 49.09 | 14.18 | 281.5 | -0.0 | **1.23** (+1.21 / +0.23) |
| 2 | namiot | cel z mission_input.yaml | 621.83 | -0.38 / +0.15 | 50.28 | 14.09 | 281.4 | +0.0 | **0.13** (-0.11 / +0.07) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 1.23 (+1.21 / +0.23) | -2.49 / +0.00 | 1.26 (+1.24 / +0.24) | -2.46 / +0.01 | 3.35 |
| 2 | 0.13 (-0.11 / +0.07) | -2.53 / +0.00 | 0.12 (-0.08 / +0.08) | -2.50 / +0.01 | 3.39 |

## Lądowanie

Kurs lądowania 286.1° (DECYZJA lądowanie: kurs 286.1 deg; wiatr 3.95 m/s z 281° (autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2336321, 16.2491574, -17.8 m względem planowanego punktu wzdłuż osi, +0.09 m w poprzek, na pasie: True.
Zatrzymanie: 1166.4 m przed końcem pasa, -0.13 m od osi, na pasie: **True**; dobieg od przyziemienia 9.8 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000043.BIN`: 325 komunikatów misji (MSG), zmiany trybu: 52.4 s → 10, 549.3 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 614.335 (40 ms) | 614.355 | +0.44 / +0.23 m | +0.74 / +0.23 m |
| 2 | 621.854 (40 ms) | 621.835 | -0.11 / +0.14 m | -0.38 / +0.15 m |

Przyziemienie (SITL „Hit ground”): 11.3 m za progiem, -18.7 m względem NAV_LAND, +0.10 m od osi, AGL (NMT) +0.33 m, na pasie: True. Zatrzymanie: -8.3 m względem NAV_LAND (dobieg 10.5 m), 1167 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ✅ pokrycie strefy 99.97% ≥ 99.0%
- ❌ czas przeszukiwania 419.8 s > 340.2 s (limit +20.0% względem 283.5 s, lot +48.1%) - KRYTERIUM NIESPEŁNIONE

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
