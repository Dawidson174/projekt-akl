# Raport z lotu SITL: 20261207_083556_04_cele_blisko_13m

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `04_cele_blisko_13m.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 103 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 5.2 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 5.3 | 33.3 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 6.1 | 37.6 | 0.4 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 6.2 | 38.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.9 | 46.6 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 18.9 | 101.6 | 270.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 72.7 | 371.6 | 26.5 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 78.0 | 398.1 | 96.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 97.3 | 494.6 | 44.4 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 106.1 | 539.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **501.0 s**.

## Start

Kurs na rozbiegu (GPS, 341 próbek): 286.10° vs oś pasa 286.08° → odchyłka **+0.02°** (maks. 0.15°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 0.00 | 0 | -0.00 / -0.00 | SIM_WIND_SPD 0, SIM_WIND_DIR 0, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 0.00 | 260 | +0.00 / +0.00 | średnia wektorowa 60 próbek z t 312-371 s, rozrzut RMS 0.03 m/s, chwilowo 0.00-0.05 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 0.00 | 260 | +0.00 / +0.00 | autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0 |

Błąd wiatru użytego w planie względem rzeczywistego: **0.00 m/s** (wzdłuż kursu zrzutu +0.00 m/s, w poprzek -0.00 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 170/292 kadrów, w strefie 115); AGL (NMT) kadrów w strefie: średnio 49.7 m (47.5–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **296.5 s** (+4.6% względem 283.5 s przed poprawkami pokrycia).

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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 43.5 m; pasy nad strefą średnio 0.5 m, 95% ≤ 1.9 m, maks. 4.5 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.4%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.5 / 43.5 | 52 | +4.2 / +4.2 | 7.5 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.7 / 42.8 | 47 | +3.4 / +5.4 | 10.7 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.9 / 39.3 | 50 | +1.4 / +5.4 | 10.8 |
| → 4 (-36.0 m): RLR 265° (pętla) | 17.7 / 32.0 | 53 | -0.5 / +4.7 | 11.1 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.5 / 25.8 | 52 | -2.9 / +7.6 | 16.6 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.0 / 20.9 | 34 | -4.0 / +8.6 | 19.4 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.1°, maks. |1.5|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1720 | -0.0 | 14.1 | -0.1 | 2.0 | 1.2 |
| 107° | 1284 | +0.1 | 14.1 | -0.0 | 1.9 | 0.9 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.59 | 28.19 | 29.60 | 63 |
| search | 6.61 | 31.98 | 44.78 | 552 |
| drop_approach | 18.17 | 26.29 | 26.69 | 27 |
| drop_pass | 2.31 | 11.59 | 14.17 | 32 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 13 m/s nad ziemią / 13.00 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 1.00 s; kompensacja opóźnienia mission.update(): 0.65 m.

DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 13 m/s nad ziemią / 13.00 m/s względem powietrza, jeden przelot, trasa 363 m; wiatr 0.00 m/s z 260° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0); zmiany: obniżenie prędkości nad ziemią do 13 m/s (względem powietrza 13.00 m/s): odstęp zwolnień 1.00 s >= 1 s; odrzucone: mannequin -> tent: większa zmiana prędkości (12.9 m/s)

Prosta zrzutowa (183 próbek telemetrii): prędkość względem powietrza 12.99 m/s (12.39-13.80; plan 13.00; zakres 12-20 m/s: **OK**), nad ziemią 13.13 m/s (plan 13), kąt znoszenia -0.5° (plan +0.0°, maks. |2.9|°), maks. |przechylenie| 17.7°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 425.35 | +0.47 / +0.10 | 50.48 | 13.10 | 101.7 | -0.4 | **0.83** (+0.80 / +0.24) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 426.35 | +0.50 / +0.15 | 50.33 | 13.09 | 101.5 | -0.4 | **0.79** (+0.78 / +0.14) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.83 (+0.80 / +0.24) | +0.00 / -0.00 | 0.83 (+0.80 / +0.24) | +0.00 / -0.00 | 3.35 |
| 2 | 0.79 (+0.78 / +0.14) | +0.00 / -0.00 | 0.79 (+0.78 / +0.14) | +0.00 / -0.00 | 3.35 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 260° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365295, 16.2327854, -17.9 m względem planowanego punktu wzdłuż osi, -0.04 m w poprzek, na pasie: True.
Zatrzymanie: 1151.6 m przed końcem pasa, -0.07 m od osi, na pasie: **True**; dobieg od przyziemienia 24.6 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000053.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 37.7 s → 10, 378.6 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 425.335 (40 ms) | 425.355 | +0.20 / +0.09 m | +0.47 / +0.10 m |
| 2 | 426.334 (40 ms) | 426.354 | +0.23 / +0.15 m | +0.50 / +0.15 m |

Przyziemienie (SITL „Hit ground”): 11.0 m za progiem, -19.0 m względem NAV_LAND, -0.04 m od osi, AGL (NMT) +0.44 m, na pasie: True. Zatrzymanie: +6.8 m względem NAV_LAND (dobieg 25.8 m), 1152 m przed końcem pasa, na pasie: True.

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
- ✅ czas przeszukiwania 296.5 s ≤ 340.2 s (+20.0% względem 283.5 s)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
