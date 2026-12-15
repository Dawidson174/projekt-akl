# Raport z lotu SITL: 20261215_004032_F3

- autopilot: ArduPlane 4.8.0 (typ 0, git 35a2cf8c)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z nadzoru wizji); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 2.7 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 2.9 | 40.7 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 3.9 | 44.9 | 0.1 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 4.0 | 45.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.2 | 54.1 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 20.0 | 109.1 | 270.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 87.4 | 379.1 | 30.5 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 95.1 | 409.6 | 102.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 120.5 | 511.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 101) |
| LANDED | 131.9 | 557.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **512.0 s**.

## Start

Kurs na rozbiegu (GPS, 340 próbek): 286.12° vs oś pasa 286.08° → odchyłka **+0.03°** (maks. 0.27°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 0.00 | 0 | -0.00 / -0.00 | SIM_WIND_SPD 0, SIM_WIND_DIR 0, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 0.00 | 301 | -0.00 / +0.00 | średnia wektorowa 60 próbek z t 336-395 s, rozrzut RMS 0.02 m/s, chwilowo 0.00-0.04 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 0.00 | 301 | -0.00 / +0.00 | autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0 |

Błąd wiatru użytego w planie względem rzeczywistego: **0.00 m/s** (wzdłuż kursu zrzutu +0.00 m/s, w poprzek -0.00 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 169/296 kadrów, w strefie 115); AGL (NMT) kadrów w strefie: średnio 49.7 m (47.5–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **300.5 s** (+6.0% względem 283.5 s przed poprawkami pokrycia).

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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 43.7 m; pasy nad strefą średnio 0.5 m, 95% ≤ 1.9 m, maks. 4.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.2%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.6 / 43.7 | 52 | +3.9 / +4.4 | 8.4 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.7 / 42.6 | 46 | +3.6 / +5.5 | 10.9 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.9 / 39.2 | 50 | +1.6 / +5.5 | 10.6 |
| → 4 (-36.0 m): RLR 265° (pętla) | 17.6 / 31.6 | 53 | -0.6 / +4.7 | 11.3 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.4 / 25.5 | 52 | -2.9 / +7.7 | 16.5 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.3 / 21.7 | 35 | -4.0 / +8.7 | 19.7 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.0°, maks. |1.7|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1722 | -0.1 | 14.0 | -0.1 | 2.0 | 1.2 |
| 107° | 1285 | +0.0 | 14.1 | -0.0 | 1.8 | 0.8 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.55 | 28.07 | 29.56 | 62 |
| search | 7.06 | 32.62 | 44.95 | 549 |
| drop_approach | 16.60 | 27.99 | 28.13 | 33 |
| drop_pass | 2.56 | 12.98 | 13.96 | 37 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14 m/s nad ziemią / 14.00 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 8.67 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, jeden przelot, trasa 541 m; wiatr 0.00 m/s z 301° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0); odrzucone: tent -> mannequin: dłuższa trasa (984 m)

Prosta zrzutowa (191 próbek telemetrii): prędkość względem powietrza 13.94 m/s (13.78-14.07; plan 14.00; zakres 12-20 m/s: **OK**), nad ziemią 14.09 m/s (plan 14), kąt znoszenia -0.4° (plan +0.0°, maks. |2.3|°), maks. |przechylenie| 19.7°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | punkt zapasowy | 437.65 | +0.95 / -0.19 | 50.79 | 14.13 | 107.5 | -0.0 | **1.33** (+1.32 / +0.22) |
| 2 | namiot | punkt zapasowy | 446.13 | -0.55 / +0.16 | 49.91 | 14.17 | 106.9 | -0.0 | **0.08** (-0.05 / +0.07) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 1.33 (+1.32 / +0.22) | +0.00 / -0.00 | 1.33 (+1.32 / +0.22) | +0.00 / -0.00 | 3.37 |
| 2 | 0.08 (-0.05 / +0.07) | +0.00 / -0.00 | 0.08 (-0.05 / +0.07) | +0.00 / -0.00 | 3.34 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 301° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365251, 16.2328090, -16.2 m względem planowanego punktu wzdłuż osi, -0.01 m w poprzek, na pasie: True.
Zatrzymanie: 1150.5 m przed końcem pasa, -0.05 m od osi, na pasie: **True**; dobieg od przyziemienia 24.0 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000012.BIN`: 205 komunikatów misji (MSG), zmiany trybu: 45.0 s → 10, 407.5 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 437.655 (40 ms) | 437.655 | +0.94 / -0.19 m | +0.95 / -0.19 m |
| 2 | 446.135 (40 ms) | 446.135 | -0.56 / +0.17 m | -0.55 / +0.16 m |

Przyziemienie (SITL „Hit ground”): 12.5 m za progiem, -17.5 m względem NAV_LAND, -0.02 m od osi, AGL (NMT) +0.35 m, na pasie: True. Zatrzymanie: +7.9 m względem NAV_LAND (dobieg 25.4 m), 1150 m przed końcem pasa, na pasie: True.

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
- ✅ czas przeszukiwania 300.5 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +6.0%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
