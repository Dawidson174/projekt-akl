# Raport z lotu SITL: 20261214_222601_F8

- autopilot: ArduPlane 4.8.0 (typ 0, git 35a2cf8c)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z nadzoru wizji); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 0.0 | 2.7 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 2.7 | 36.7 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 3.8 | 40.9 | 0.1 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 3.8 | 41.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.1 | 50.1 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 19.8 | 105.1 | 270.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 87.3 | 375.1 | 30.8 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 95.0 | 405.9 | 102.4 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 120.5 | 508.3 | 44.7 | sekwencja lądowania (DO_LAND_START, punkt 101) |
| LANDED | 131.7 | 553.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **512.0 s**.

## Start

Kurs na rozbiegu (GPS, 339 próbek): 286.10° vs oś pasa 286.08° → odchyłka **+0.02°** (maks. 0.12°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 0.00 | 0 | -0.00 / -0.00 | SIM_WIND_SPD 0, SIM_WIND_DIR 0, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 0.01 | 268 | +0.00 / +0.01 | średnia wektorowa 60 próbek z t 332-391 s, rozrzut RMS 0.02 m/s, chwilowo 0.00-0.04 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 0.00 | 268 | +0.00 / +0.00 | autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.01 m/s < 0.5 m/s -> przyjęto 0 |

Błąd wiatru użytego w planie względem rzeczywistego: **0.00 m/s** (wzdłuż kursu zrzutu +0.00 m/s, w poprzek -0.00 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 171/296 kadrów, w strefie 117); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.6–51.9 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **300.8 s** (+6.1% względem 283.5 s przed poprawkami pokrycia).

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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.6 m, maks. 44.3 m; pasy nad strefą średnio 0.5 m, 95% ≤ 1.9 m, maks. 4.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.2%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.8 / 44.3 | 50 | +4.1 / +4.1 | 7.9 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.6 / 42.4 | 46 | +3.4 / +5.2 | 10.3 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.9 / 39.2 | 50 | +1.5 / +5.5 | 10.9 |
| → 4 (-36.0 m): RLR 265° (pętla) | 17.6 / 31.8 | 53 | -0.6 / +4.7 | 11.3 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.3 / 25.4 | 51 | -2.7 / +7.5 | 16.6 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.4 / 21.8 | 35 | -3.9 / +8.8 | 19.7 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.0°, maks. |1.5|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1721 | -0.1 | 14.0 | -0.1 | 1.9 | 1.2 |
| 107° | 1285 | +0.1 | 14.1 | -0.0 | 1.8 | 0.8 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.43 | 28.22 | 29.71 | 62 |
| search | 7.04 | 32.31 | 45.38 | 550 |
| drop_approach | 16.66 | 27.97 | 28.17 | 33 |
| drop_pass | 2.38 | 12.71 | 13.86 | 39 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14 m/s nad ziemią / 14.00 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 8.67 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, jeden przelot, trasa 541 m; wiatr 0.00 m/s z 268° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.01 m/s < 0.5 m/s -> przyjęto 0); odrzucone: tent -> mannequin: dłuższa trasa (984 m)

Prosta zrzutowa (200 próbek telemetrii): prędkość względem powietrza 13.93 m/s (13.77-14.10; plan 14.00; zakres 12-20 m/s: **OK**), nad ziemią 14.09 m/s (plan 14), kąt znoszenia -0.4° (plan +0.0°, maks. |2.2|°), maks. |przechylenie| 19.9°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | punkt zapasowy | 433.85 | +0.90 / -0.17 | 50.85 | 14.16 | 107.5 | +0.0 | **1.39** (+1.38 / +0.21) |
| 2 | namiot | punkt zapasowy | 442.33 | -0.54 / +0.23 | 49.98 | 14.14 | 106.9 | -0.2 | **0.14** (-0.09 / +0.10) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 1.39 (+1.38 / +0.21) | +0.00 / -0.00 | 1.39 (+1.38 / +0.21) | +0.00 / -0.00 | 3.37 |
| 2 | 0.14 (-0.09 / +0.10) | +0.00 / -0.00 | 0.14 (-0.09 / +0.10) | +0.00 / -0.00 | 3.34 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 268° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.01 m/s < 0.5 m/s -> przyjęto 0) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365254, 16.2328072, -16.3 m względem planowanego punktu wzdłuż osi, -0.01 m w poprzek, na pasie: True.
Zatrzymanie: 1150.0 m przed końcem pasa, -0.06 m od osi, na pasie: **True**; dobieg od przyziemienia 24.6 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000006.BIN`: 205 komunikatów misji (MSG), zmiany trybu: 41.0 s → 10, 403.7 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 433.855 (40 ms) | 433.855 | +0.89 / -0.17 m | +0.90 / -0.17 m |
| 2 | 442.335 (40 ms) | 442.335 | -0.55 / +0.24 m | -0.54 / +0.23 m |

Przyziemienie (SITL „Hit ground”): 13.0 m za progiem, -17.0 m względem NAV_LAND, -0.02 m od osi, AGL (NMT) +0.37 m, na pasie: True. Zatrzymanie: +8.4 m względem NAV_LAND (dobieg 25.4 m), 1150 m przed końcem pasa, na pasie: True.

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
- ✅ czas przeszukiwania 300.8 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +6.1%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
