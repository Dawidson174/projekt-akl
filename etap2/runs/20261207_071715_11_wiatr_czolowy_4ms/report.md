# Raport z lotu SITL: 20261207_071715_11_wiatr_czolowy_4ms

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `11_wiatr_czolowy_4ms.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 101 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 100 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.8 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.9 | 42.1 | 4.1 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.7 | 46.2 | 4.9 | misja v1 wgrana i zweryfikowana (101 elementów, ogon zapasowy) |
| TAKEOFF | 8.7 | 51.0 | 7.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.2 | 58.6 | 93.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 28.7 | 151.6 | 301.5 | początek spirali (punkt 9) |
| DROP_UPDATE | 88.8 | 453.1 | 21.0 | bieżący punkt 66 >= 66 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 93.0 | 474.1 | 102.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 113.4 | 576.1 | 52.9 | sekwencja lądowania (DO_LAND_START, punkt 96) |
| LANDED | 123.9 | 629.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **578.0 s**.

## Start

Kurs na rozbiegu (GPS, 265 próbek): 106.02° vs oś pasa 106.08° → odchyłka **-0.06°** (maks. 0.32°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 950 m; wiatr 4.00 m/s z 102° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 412 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 102 | +0.80 / -3.92 | SIM_WIND_SPD 4, SIM_WIND_DIR 101.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 3.97 | 102 | +0.81 / -3.89 | średnia wektorowa 60 próbek z t 393-452 s, rozrzut RMS 0.02 m/s, chwilowo 3.95-4.02 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 3.97 | 102 | +0.81 / -3.89 | autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.03 m/s** (wzdłuż kursu zrzutu +0.03 m/s, w poprzek -0.01 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **93.26%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 171/301 kadrów, w strefie 105); AGL (NMT) kadrów w strefie: średnio 50.2 m (47.9–52.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **322.5 s** (+13.8% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 102° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 42.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.088 (+8.8%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 93.26% (**5.74 p.p. poniżej kryterium 99.0%**); dziury 1942 m² (brzeg długi 590, krótki 727, środek 625; przyczyna przechylenie 1785 / położenie 157 m²); pasy 287°: kąt znoszenia +0.7°, odchyłka od pasa -0.5 m (95% |5.1|), V nad ziemią 18.0 m/s; pasy 107°: kąt znoszenia -1.6°, odchyłka od pasa -0.1 m (95% |0.4|), V nad ziemią 10.2 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **1942 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.45%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 590 | 494 | 96 |
| brzeg krótki (końce pasów) | 727 | 678 | 49 |
| środek strefy | 625 | 613 | 12 |
| **razem** | **1942** | 1785 | 157 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 1937 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 265° (pętla) | 1785 / 152 |
| 5 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 0 / 5 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 26.8 m, maks. 97.6 m; pasy nad strefą średnio 0.6 m, 95% ≤ 2.5 m, maks. 13.6 m. Próbki śladu nad strefą z |przechyleniem| > progu: 6.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 40.7 / 97.6 | 39 | +1.4 / -1.7 | 4.4 |
| → 2 (-18.0 m): RLR 354° (pętla) | 12.7 / 40.3 | 33 | -8.5 / +18.8 | 39.8 |
| → 3 (+36.0 m): RLR 317° (pętla) | 39.2 / 87.2 | 40 | +0.7 / -0.4 | 3.2 |
| → 4 (-36.0 m): RLR 265° (pętla) | 10.8 / 31.0 | 31 | -13.8 / +8.5 | 31.0 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 26.8 / 49.1 | 44 | -0.2 / +1.8 | 6.8 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 9.6 / 31.1 | 28 | -26.0 / -17.1 | 34.5 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio -0.1°, maks. |2.3|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1284 | +0.7 | 18.0 | -0.5 | 5.1 | 3.4 |
| 107° | 1783 | -1.6 | 10.2 | -0.1 | 0.4 | 0.3 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 4.88 | 25.27 | 29.22 | 113 |
| search | 11.03 | 65.41 | 97.53 | 601 |
| drop_approach | 53.56 | 95.76 | 96.38 | 40 |
| drop_pass | 9.83 | 50.54 | 61.05 | 43 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14 m/s nad ziemią / 17.97 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 7.69 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 17.97 m/s względem powietrza, jeden przelot, trasa 490 m; wiatr 3.97 m/s z 102° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: mannequin -> tent: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.03 m/s, granica zakresu 12)

Prosta zrzutowa (230 próbek telemetrii): prędkość względem powietrza 17.91 m/s (17.74-18.05; plan 17.97; zakres 12-20 m/s: **OK**), nad ziemią 14.27 m/s (plan 14), kąt znoszenia +1.9° (plan +0.0°, maks. |9.3|°), maks. |przechylenie| 20.5°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 507.33 | -0.67 / -0.95 | 50.87 | 14.05 | 103.0 | -0.2 | **0.56** (-0.52 / +0.20) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 515.05 | +0.63 / +0.06 | 50.15 | 14.11 | 101.3 | -0.1 | **1.01** (+1.01 / -0.07) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.56 (-0.52 / +0.20) | -2.52 / -0.02 | 0.53 (-0.50 / +0.19) | -2.50 / -0.02 | 3.40 |
| 2 | 1.01 (+1.01 / -0.07) | -2.47 / +0.00 | 1.03 (+1.03 / -0.08) | -2.45 / -0.00 | 3.36 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 3.97 m/s z 102° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365205, 16.2328365, -14.2 m względem planowanego punktu wzdłuż osi, -0.04 m w poprzek, na pasie: True.
Zatrzymanie: 1163.5 m przed końcem pasa, -0.35 m od osi, na pasie: **True**; dobieg od przyziemienia 9.0 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000038.BIN`: 195 komunikatów misji (MSG), zmiany trybu: 50.3 s → 10, 460.8 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 507.334 (40 ms) | 507.334 | -0.68 / -0.95 m | -0.67 / -0.95 m |
| 2 | 515.055 (40 ms) | 515.055 | +0.62 / +0.06 m | +0.63 / +0.06 m |

Przyziemienie (SITL „Hit ground”): 15.2 m za progiem, -14.8 m względem NAV_LAND, -0.04 m od osi, AGL (NMT) +0.25 m, na pasie: True. Zatrzymanie: -5.4 m względem NAV_LAND (dobieg 9.4 m), 1164 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ❌ pokrycie strefy 93.26% ≥ 99.0%
- ✅ czas przeszukiwania 322.5 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +13.8%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
