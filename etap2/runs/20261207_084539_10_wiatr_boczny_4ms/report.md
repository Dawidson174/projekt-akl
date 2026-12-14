# Raport z lotu SITL: 20261207_084539_10_wiatr_boczny_4ms

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `10_wiatr_boczny_4ms.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 168 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 167 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 0.0 | 6.5 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.5 | 39.5 | 6.8 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.9 | 46.3 | 4.7 | misja v1 wgrana i zweryfikowana (168 elementów, ogon zapasowy) |
| TAKEOFF | 8.8 | 51.0 | 9.0 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.6 | 59.9 | 95.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 29.5 | 154.9 | 381.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 105.5 | 535.9 | 27.2 | bieżący punkt 120 >= 120 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 110.9 | 563.1 | 136.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 138.1 | 699.6 | 43.4 | sekwencja lądowania (DO_LAND_START, punkt 163) |
| LANDED | 146.8 | 743.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **692.1 s**.

## Start

Kurs na rozbiegu (GPS, 388 próbek): 107.65° vs oś pasa 106.08° → odchyłka **+1.56°** (maks. 4.36°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 1010 m; wiatr 4.00 m/s z 192° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 531 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 192 | +3.92 / +0.80 | SIM_WIND_SPD 4, SIM_WIND_DIR 191.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 3.95 | 192 | +3.87 / +0.80 | średnia wektorowa 61 próbek z t 476-536 s, rozrzut RMS 0.02 m/s, chwilowo 3.93-3.99 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 3.95 | 192 | +3.87 / +0.80 | autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.05 m/s** (wzdłuż kursu zrzutu +0.01 m/s, w poprzek +0.05 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 5143 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 218/383 kadrów, w strefie 119); AGL (NMT) kadrów w strefie: średnio 49.9 m (47.6–52.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **408.2 s** (+44.0% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 192° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 70.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.044 (+4.4%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 100.00% (kryterium 99.0% spełnione); dziury 0 m² (brzeg długi 0, krótki 0, środek 0; przyczyna przechylenie 0 / położenie 0 m²); pasy 287°: kąt znoszenia -16.4°, odchyłka od pasa -0.2 m (95% |0.8|), V nad ziemią 13.9 m/s; pasy 107°: kąt znoszenia +16.3°, odchyłka od pasa -0.3 m (95% |0.8|), V nad ziemią 13.1 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **0 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 100.00%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 0 | 0 | 0 |
| brzeg krótki (końce pasów) | 0 | 0 | 0 |
| środek strefy | 0 | 0 | 0 |
| **razem** | **0** | 0 | 0 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 10.6 m, maks. 32.7 m; pasy nad strefą średnio 0.4 m, 95% ≤ 0.8 m, maks. 2.1 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 400° (pętla) | 11.3 / 32.7 | 22 | +2.1 / -5.0 | 10.2 |
| → 2 (-18.0 m): RLR 382° (pętla) | 10.7 / 21.8 | 13 | +2.2 / -3.9 | 8.5 |
| → 3 (+36.0 m): RLR 362° (pętla) | 9.7 / 25.5 | 19 | +1.5 / -3.2 | 6.4 |
| → 4 (-36.0 m): RLR 341° (pętla) | 11.2 / 21.4 | 15 | +1.8 / -3.3 | 6.9 |
| → 5 (+53.1 m): RLR 319° (pętla) | 8.6 / 19.7 | 13 | +1.4 / -1.5 | 3.8 |
| → 6 (-53.1 m): RLR 292° (pętla) | 12.0 / 20.9 | 18 | +1.5 / -1.3 | 3.7 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio -2.3°, maks. |17.3|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1736 | -16.4 | 13.9 | -0.2 | 0.8 | 0.6 |
| 107° | 1378 | +16.3 | 13.1 | -0.3 | 0.8 | 0.8 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 4.84 | 25.28 | 26.79 | 136 |
| search | 4.64 | 18.14 | 33.31 | 761 |
| drop_approach | 9.32 | 21.31 | 21.82 | 63 |
| drop_pass | 0.86 | 4.44 | 7.18 | 41 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14 m/s nad ziemią / 14.54 m/s względem powietrza, kąt znoszenia +15.8°, 50 m AGL, jeden przelot, odstęp zwolnień 7.69 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 14.54 m/s względem powietrza, jeden przelot, trasa 667 m; wiatr 3.95 m/s z 192° (autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: mannequin -> tent: dłuższa trasa (1191 m)

Prosta zrzutowa (238 próbek telemetrii): prędkość względem powietrza 14.50 m/s (13.95-14.74; plan 14.54; zakres 12-20 m/s: **OK**), nad ziemią 14.22 m/s (plan 14), kąt znoszenia +15.3° (plan +15.8°, maks. |16.6|°), maks. |przechylenie| 7.3°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 607.15 | +0.76 / +0.40 | 50.81 | 14.21 | 101.5 | -0.3 | **1.45** (+1.41 / +0.37) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 614.63 | -0.57 / +0.26 | 50.14 | 14.16 | 101.5 | +0.0 | **0.22** (-0.01 / +0.22) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 1.45 (+1.41 / +0.37) | -0.09 / -1.67 | 1.47 (+1.42 / +0.39) | -0.08 / -1.65 | 3.38 |
| 2 | 0.22 (-0.01 / +0.22) | -0.09 / -1.63 | 0.24 (-0.00 / +0.24) | -0.08 / -1.61 | 3.35 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 3.95 m/s z 192° (autopilot WIND, średnia wektorowa z 61 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365240, 16.2328526, -13.3 m względem planowanego punktu wzdłuż osi, -0.72 m w poprzek, na pasie: True.
Zatrzymanie: 1157.9 m przed końcem pasa, +4.80 m od osi, na pasie: **True**; dobieg od przyziemienia 13.7 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000058.BIN`: 329 komunikatów misji (MSG), zmiany trybu: 50.4 s → 10, 545.1 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 607.135 (40 ms) | 607.155 | +0.47 / +0.40 m | +0.76 / +0.40 m |
| 2 | 614.655 (40 ms) | 614.635 | -0.29 / +0.26 m | -0.57 / +0.26 m |

Przyziemienie (SITL „Hit ground”): 15.8 m za progiem, -14.2 m względem NAV_LAND, -0.84 m od osi, AGL (NMT) +0.15 m, na pasie: True. Zatrzymanie: +0.3 m względem NAV_LAND (dobieg 14.5 m), 1158 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ✅ pokrycie strefy 100.00% ≥ 99.0%
- ❌ czas przeszukiwania 408.2 s > 340.2 s (limit +20.0% względem 283.5 s, lot +44.0%) - KRYTERIUM NIESPEŁNIONE

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
