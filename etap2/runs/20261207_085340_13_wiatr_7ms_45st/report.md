# Raport z lotu SITL: 20261207_085340_13_wiatr_7ms_45st

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `13_wiatr_7ms_45st.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 tent (punkt zapasowy), D2 mannequin (punkt zapasowy), kurs 287.1 deg, 230 elem.; v2: D1 mannequin (cel z mission_input.yaml), D2 tent (cel z mission_input.yaml), kurs 281.5 deg, 229 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.9 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.9 | 41.5 | 9.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 8.8 | 50.8 | 4.2 | misja v1 wgrana i zweryfikowana (230 elementów, ogon zapasowy) |
| TAKEOFF | 9.6 | 55.0 | 7.7 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 11.2 | 62.7 | 120.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 35.2 | 183.2 | 578.0 | początek spirali (punkt 17) |
| DROP_UPDATE | 150.4 | 761.2 | 21.5 | bieżący punkt 171 >= 171 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 154.7 | 782.7 | 215.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 197.6 | 997.7 | 60.3 | sekwencja lądowania (DO_LAND_START, punkt 225) |
| LANDED | 209.6 | 1058.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **1003.0 s**.

## Start

Kurs na rozbiegu (GPS, 257 próbek): 287.26° vs oś pasa 286.08° → odchyłka **+1.18°** (maks. 7.34°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 107.0 deg, przelot 605 m; wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 1070 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 7.00 | 326 | -5.84 / +3.86 | SIM_WIND_SPD 7, SIM_WIND_DIR 326.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 6.97 | 326 | -5.81 / +3.85 | średnia wektorowa 60 próbek z t 702-761 s, rozrzut RMS 0.04 m/s, chwilowo 6.93-7.00 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 6.97 | 326 | -5.81 / +3.85 | autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.04 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.03 m/s** (wzdłuż kursu zrzutu +0.02 m/s, w poprzek +0.03 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 6437 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 309/482 kadrów, w strefie 118); AGL (NMT) kadrów w strefie: średnio 50.1 m (46.7–52.1 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **599.5 s** (+111.5% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 7.0 m/s z 326° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 96.4 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 107°/287°): ×1.264 (+26.4%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 100.00% (kryterium 99.0% spełnione); dziury 0 m² (brzeg długi 0, krótki 0, środek 0; przyczyna przechylenie 0 / położenie 0 m²); pasy 107°: kąt znoszenia -17.7°, odchyłka od pasa -0.4 m (95% |2.0|), V nad ziemią 18.9 m/s; pasy 287°: kąt znoszenia +18.4°, odchyłka od pasa -0.1 m (95% |0.3|), V nad ziemią 8.0 m/s.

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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 10.3 m, maks. 64.0 m; pasy nad strefą średnio 0.4 m, 95% ≤ 1.3 m, maks. 4.7 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 405° (pętla) | 14.8 / 64.0 | 21 | -0.3 / +0.1 | 5.0 |
| → 2 (-18.0 m): RLR 392° (pętla) | 6.9 / 23.4 | 10 | +3.2 / -6.1 | 13.7 |
| → 3 (+36.0 m): RLR 379° (pętla) | 13.3 / 57.7 | 20 | -0.5 / -0.2 | 4.5 |
| → 4 (-36.0 m): RLR 364° (pętla) | 7.0 / 22.9 | 11 | +3.6 / -5.1 | 12.4 |
| → 5 (+53.1 m): RLR 350° (pętla) | 11.0 / 48.7 | 18 | -0.2 / -0.2 | 4.3 |
| → 6 (-53.1 m): RLR 334° (pętla) | 7.6 / 23.8 | 13 | +4.8 / -3.3 | 11.0 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio -2.0°, maks. |19.0|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 107° | 1278 | -17.7 | 18.9 | -0.4 | 2.0 | 1.7 |
| 287° | 2260 | +18.4 | 8.0 | -0.1 | 0.3 | 0.1 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 1.57 | 6.68 | 10.35 | 139 |
| search | 5.54 | 23.60 | 64.24 | 1120 |
| drop_approach | 6.41 | 21.06 | 23.18 | 98 |
| drop_pass | 0.69 | 3.25 | 3.37 | 61 |

## Zrzuty

Plan: mannequin → tent, kurs 281.5°, V = 14 m/s nad ziemią / 19.56 m/s względem powietrza, kąt znoszenia +14.6°, 50 m AGL, jeden przelot, odstęp zwolnień 7.64 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 281.5 deg, 14 m/s nad ziemią / 19.56 m/s względem powietrza, jeden przelot, trasa 1042 m; wiatr 6.97 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.04 m/s); odrzucone: tent -> mannequin: prędkość nad ziemią 14 -> 15.9 m/s (względem powietrza 12.02 m/s, granica zakresu 12)

Prosta zrzutowa (353 próbek telemetrii): prędkość względem powietrza 19.12 m/s (14.03-20.14; plan 19.56; zakres 12-20 m/s: **OK**), nad ziemią 13.70 m/s (plan 14), kąt znoszenia +15.5° (plan +14.6°, maks. |19.8|°), maks. |przechylenie| 7.8°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | cel z mission_input.yaml | 855.95 | +0.46 / -0.08 | 49.17 | 14.15 | 281.6 | -0.1 | **0.90** (+0.90 / -0.07) |
| 2 | namiot | cel z mission_input.yaml | 863.43 | -0.64 / -0.02 | 50.29 | 14.08 | 281.7 | -0.0 | **0.40** (-0.39 / +0.06) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.90 (+0.90 / -0.07) | -3.31 / -2.41 | 0.92 (+0.92 / -0.06) | -3.30 / -2.39 | 3.36 |
| 2 | 0.40 (-0.39 / +0.06) | -3.37 / -2.46 | 0.38 (-0.37 / +0.08) | -3.35 / -2.45 | 3.40 |

## Lądowanie

Kurs lądowania 286.1° (DECYZJA lądowanie: kurs 286.1 deg; wiatr 6.97 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.04 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2336193, 16.2491617, -18.5 m względem planowanego punktu wzdłuż osi, -1.20 m w poprzek, na pasie: True.
Zatrzymanie: 1174.8 m przed końcem pasa, -0.07 m od osi, na pasie: **True**; dobieg od przyziemienia 2.0 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000061.BIN`: 453 komunikatów misji (MSG), zmiany trybu: 54.9 s → 10, 773.7 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 855.955 (40 ms) | 855.955 | +0.45 / -0.08 m | +0.46 / -0.08 m |
| 2 | 863.434 (40 ms) | 863.434 | -0.64 / -0.02 m | -0.64 / -0.02 m |

Przyziemienie (SITL „Hit ground”): 11.0 m za progiem, -19.0 m względem NAV_LAND, -1.28 m od osi, AGL (NMT) +0.36 m, na pasie: True. Zatrzymanie: -16.6 m względem NAV_LAND (dobieg 2.4 m), 1175 m przed końcem pasa, na pasie: True.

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
- ❌ czas przeszukiwania 599.5 s > 340.2 s (limit +20.0% względem 283.5 s, lot +111.5%) - KRYTERIUM NIESPEŁNIONE

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
