# Raport z lotu SITL: 20261207_090430_14_wiatr_boczny_4ms_turb2

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `14_wiatr_boczny_4ms_turb2.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 168 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 169 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.5 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.5 | 39.4 | 6.8 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.9 | 46.1 | 4.9 | misja v1 wgrana i zweryfikowana (168 elementów, ogon zapasowy) |
| TAKEOFF | 8.8 | 51.0 | 8.8 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.6 | 59.8 | 95.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 29.5 | 154.8 | 387.5 | początek spirali (punkt 13) |
| DROP_UPDATE | 106.8 | 542.3 | 27.8 | bieżący punkt 120 >= 120 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 112.3 | 570.1 | 140.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 140.3 | 710.6 | 50.4 | sekwencja lądowania (DO_LAND_START, punkt 165) |
| LANDED | 150.4 | 761.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **710.0 s**.

## Start

Kurs na rozbiegu (GPS, 392 próbek): 107.64° vs oś pasa 106.08° → odchyłka **+1.55°** (maks. 4.00°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 1010 m; wiatr 4.00 m/s z 192° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 531 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 192 | +3.92 / +0.80 | SIM_WIND_SPD 4, SIM_WIND_DIR 191.5, SIM_WIND_TURB 2, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 4.12 | 190 | +4.06 / +0.72 | średnia wektorowa 60 próbek z t 483-542 s, rozrzut RMS 0.06 m/s, chwilowo 4.07-4.24 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 4.12 | 190 | +4.06 / +0.72 | autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.06 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.16 m/s** (wzdłuż kursu zrzutu -0.10 m/s, w poprzek -0.12 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 5143 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 217/383 kadrów, w strefie 118); AGL (NMT) kadrów w strefie: średnio 49.9 m (46.5–53.6 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **415.3 s** (+46.5% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 192° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 70.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.044 (+4.4%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 100.00% (kryterium 99.0% spełnione); dziury 0 m² (brzeg długi 0, krótki 0, środek 0; przyczyna przechylenie 0 / położenie 0 m²); pasy 287°: kąt znoszenia -16.8°, odchyłka od pasa -0.1 m (95% |0.9|), V nad ziemią 13.6 m/s; pasy 107°: kąt znoszenia +16.7°, odchyłka od pasa -0.4 m (95% |1.3|), V nad ziemią 12.9 m/s.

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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 10.3 m, maks. 32.1 m; pasy nad strefą średnio 0.4 m, 95% ≤ 1.1 m, maks. 2.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 400° (pętla) | 11.0 / 32.1 | 17 | +0.9 / -7.6 | 9.6 |
| → 2 (-18.0 m): RLR 382° (pętla) | 10.5 / 22.5 | 10 | +2.3 / -4.0 | 8.4 |
| → 3 (+36.0 m): RLR 362° (pętla) | 10.7 / 31.4 | 17 | -0.0 / -6.6 | 8.0 |
| → 4 (-36.0 m): RLR 341° (pętla) | 10.1 / 18.5 | 11 | +1.2 / -2.1 | 6.2 |
| → 5 (+53.1 m): RLR 319° (pętla) | 8.8 / 21.4 | 9 | +0.9 / -2.2 | 4.0 |
| → 6 (-53.1 m): RLR 292° (pętla) | 10.2 / 16.9 | 12 | +1.3 / -3.9 | 4.3 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio -2.3°, maks. |18.2|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1785 | -16.8 | 13.6 | -0.1 | 0.9 | 1.1 |
| 107° | 1410 | +16.7 | 12.9 | -0.4 | 1.3 | 1.3 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 4.84 | 24.73 | 26.79 | 138 |
| search | 4.54 | 16.78 | 32.72 | 774 |
| drop_approach | 9.52 | 22.67 | 23.68 | 65 |
| drop_pass | 0.83 | 4.67 | 7.41 | 41 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14 m/s nad ziemią / 14.69 m/s względem powietrza, kąt znoszenia +16.3°, 50 m AGL, jeden przelot, odstęp zwolnień 7.69 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 14.69 m/s względem powietrza, jeden przelot, trasa 679 m; wiatr 4.12 m/s z 190° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.06 m/s); odrzucone: mannequin -> tent: dłuższa trasa (1196 m)

Prosta zrzutowa (216 próbek telemetrii): prędkość względem powietrza 14.75 m/s (12.02-17.24; plan 14.69; zakres 12-20 m/s: **OK**), nad ziemią 14.07 m/s (plan 14), kąt znoszenia +15.6° (plan +16.3°, maks. |18.0|°), maks. |przechylenie| 7.7°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 615.83 | -0.46 / +0.20 | 50.39 | 14.00 | 100.8 | +1.5 | **0.57** (-0.53 / -0.23) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 623.55 | +0.67 / +0.07 | 49.17 | 14.03 | 101.7 | +0.3 | **0.65** (+0.55 / +0.35) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.57 (-0.53 / -0.23) | -0.08 / -1.64 | 0.65 (-0.59 / -0.29) | -0.14 / -1.69 | 3.36 |
| 2 | 0.65 (+0.55 / +0.35) | -0.09 / -1.59 | 0.57 (+0.49 / +0.30) | -0.15 / -1.65 | 3.31 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 4.12 m/s z 190° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.06 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2364102, 16.2334718, +30.9 m względem planowanego punktu wzdłuż osi, -0.27 m w poprzek, na pasie: True.
Zatrzymanie: 1067.7 m przed końcem pasa, +6.20 m od osi, na pasie: **True**; dobieg od przyziemienia 59.8 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000064.BIN`: 333 komunikatów misji (MSG), zmiany trybu: 50.3 s → 10, 551.6 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 615.834 (40 ms) | 615.834 | -0.47 / +0.20 m | -0.46 / +0.20 m |
| 2 | 623.555 (40 ms) | 623.555 | +0.66 / +0.07 m | +0.67 / +0.07 m |

Przyziemienie (SITL „Hit ground”): 105.3 m za progiem, +75.3 m względem NAV_LAND, -0.33 m od osi, AGL (NMT) +0.48 m, na pasie: True. Zatrzymanie: +90.5 m względem NAV_LAND (dobieg 15.2 m), 1068 m przed końcem pasa, na pasie: True.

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
- ❌ czas przeszukiwania 415.3 s > 340.2 s (limit +20.0% względem 283.5 s, lot +46.5%) - KRYTERIUM NIESPEŁNIONE

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
