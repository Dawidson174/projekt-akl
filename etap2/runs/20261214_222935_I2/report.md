# Raport z lotu SITL: 20261214_222935_I2

- autopilot: ArduPlane 4.8.0 (typ 0, git 35a2cf8c)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z nadzoru wizji); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 mannequin (cel z wizji), D2 tent (cel z wizji), kurs 36.4 deg, 103 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 2.7 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 2.8 | 38.7 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 3.9 | 42.9 | 0.1 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 3.9 | 43.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.2 | 52.1 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 19.9 | 107.1 | 269.5 | początek spirali (punkt 13) |
| DROP_UPDATE | 87.3 | 376.6 | 27.0 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 93.5 | 403.6 | 103.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 119.4 | 507.1 | 44.9 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 130.1 | 552.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **509.0 s**.

## Start

Kurs na rozbiegu (GPS, 341 próbek): 286.11° vs oś pasa 286.08° → odchyłka **+0.03°** (maks. 0.24°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 0.00 | 0 | -0.00 / -0.00 | SIM_WIND_SPD 0, SIM_WIND_DIR 0, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 0.00 | 20 | -0.00 / -0.00 | średnia wektorowa 60 próbek z t 317-376 s, rozrzut RMS 0.03 m/s, chwilowo 0.00-0.05 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 0.00 | 20 | -0.00 / -0.00 | autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0 |

Błąd wiatru użytego w planie względem rzeczywistego: **0.00 m/s** (wzdłuż kursu zrzutu +0.00 m/s, w poprzek +0.00 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 171/292 kadrów, w strefie 116); AGL (NMT) kadrów w strefie: średnio 49.7 m (47.6–51.9 m).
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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 43.2 m; pasy nad strefą średnio 0.5 m, 95% ≤ 1.9 m, maks. 4.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.2%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.5 / 43.2 | 52 | +4.1 / +4.1 | 7.5 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.5 / 42.3 | 46 | +3.5 / +5.3 | 10.5 |
| → 3 (+36.0 m): RLR 317° (pętla) | 20.0 / 39.3 | 49 | +1.6 / +5.5 | 10.7 |
| → 4 (-36.0 m): RLR 265° (pętla) | 17.6 / 31.6 | 53 | -0.6 / +4.7 | 11.3 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.3 / 25.4 | 51 | -2.7 / +7.6 | 16.6 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.4 / 21.8 | 35 | -3.9 / +8.7 | 19.7 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.0°, maks. |1.7|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1722 | -0.1 | 14.0 | -0.1 | 2.0 | 1.2 |
| 107° | 1285 | +0.1 | 14.1 | -0.0 | 1.8 | 0.8 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.52 | 28.05 | 29.77 | 62 |
| search | 6.69 | 32.23 | 44.54 | 544 |
| drop_approach | 11.19 | 25.92 | 26.47 | 63 |
| drop_pass | 5.14 | 21.07 | 23.20 | 28 |

## Zrzuty

Plan: mannequin → tent, kurs 36.4°, V = 14 m/s nad ziemią / 14.00 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 2.07 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 36.4 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, jeden przelot, trasa 615 m; wiatr 0.00 m/s z 20° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0); odrzucone: tent -> mannequin: dłuższa trasa (625 m)

Prosta zrzutowa (158 próbek telemetrii): prędkość względem powietrza 13.89 m/s (13.67-14.09; plan 14.00; zakres 12-20 m/s: **OK**), nad ziemią 14.03 m/s (plan 14), kąt znoszenia -0.4° (plan +0.0°, maks. |3.4|°), maks. |przechylenie| 26.6°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | cel z wizji | 447.95 | +0.11 / -0.43 | 49.80 | 14.10 | 37.2 | -0.3 | **0.42** (+0.40 / +0.13) |
| 2 | namiot | cel z wizji | 450.03 | +0.45 / -0.02 | 49.97 | 14.11 | 36.8 | -0.5 | **0.81** (+0.77 / +0.25) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.42 (+0.40 / +0.13) | +0.00 / +0.00 | 0.42 (+0.40 / +0.13) | +0.00 / +0.00 | 3.35 |
| 2 | 0.81 (+0.77 / +0.25) | +0.00 / +0.00 | 0.81 (+0.77 / +0.25) | +0.00 / +0.00 | 3.35 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 20° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365258, 16.2328082, -16.3 m względem planowanego punktu wzdłuż osi, -0.07 m w poprzek, na pasie: True.
Zatrzymanie: 1150.3 m przed końcem pasa, -0.11 m od osi, na pasie: **True**; dobieg od przyziemienia 24.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000008.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 43.0 s → 10, 388.4 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 447.935 (40 ms) | 447.955 | -0.19 / -0.43 m | +0.11 / -0.43 m |
| 2 | 450.055 (40 ms) | 450.035 | +0.72 / -0.02 m | +0.45 / -0.02 m |

Przyziemienie (SITL „Hit ground”): 12.6 m za progiem, -17.4 m względem NAV_LAND, -0.07 m od osi, AGL (NMT) +0.40 m, na pasie: True. Zatrzymanie: +8.2 m względem NAV_LAND (dobieg 25.6 m), 1150 m przed końcem pasa, na pasie: True.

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
- ✅ czas przeszukiwania 296.5 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +4.6%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
