# Raport z lotu SITL: 20261203_230656_ponowny_lot_1

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 103 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 6.4 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.6 | 30.7 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.7 | 35.0 | 0.0 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 7.7 | 35.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 44.1 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.4 | 98.1 | 259.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 88.2 | 357.1 | 24.5 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 94.3 | 381.6 | 105.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 120.5 | 486.6 | 44.4 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 131.6 | 531.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **496.0 s**.

## Start

Kurs na rozbiegu (GPS, 340 próbek): 286.08° vs oś pasa 286.08° → odchyłka **-0.00°** (maks. 0.12°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **97.04%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 151/279 kadrów, w strefie 110); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.9–51.7 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **283.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **852 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 97.56%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 539 | 0 | 539 |
| brzeg krótki (końce pasów) | 147 | 145 | 2 |
| środek strefy | 166 | 5 | 161 |
| **razem** | **852** | 150 | 702 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 318 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 318 |
| 221 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 221 |
| 138 | środek strefy | 0 (+0.0 m) | - | 0 / 138 |
| 87 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 87 / 0 |
| 27 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 27 / 0 |
| 23 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 23 |
| 18 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 18 / 0 |
| 11 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 11 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 42.3 m; pasy nad strefą średnio 1.5 m, 95% ≤ 7.2 m, maks. 13.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 5.9%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.6 / 42.3 | 45 | +13.2 / +26.2 | 13.3 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.5 / 40.9 | 44 | +10.8 / +23.5 | 10.9 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.4 / 39.2 | 45 | +6.0 / +16.8 | 6.1 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.2 / 31.1 | 49 | +2.8 / +14.3 | 8.1 |
| → 5 (+48.1 m): RLR 212° (pętla) | 17.0 / 27.4 | 57 | -3.5 / +7.3 | 12.6 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 16.0 / 24.6 | 49 | -8.3 / -1.0 | 13.4 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.09 | 29.25 | 30.52 | 61 |
| search | 6.58 | 32.27 | 43.30 | 534 |
| drop_approach | 13.96 | 27.72 | 28.47 | 36 |
| drop_pass | 2.20 | 11.81 | 14.12 | 39 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 410.95 | +0.74 / -0.27 | 50.71 | 14.13 | 102.8 | -0.6 | **1.32** (+1.11 / +0.71) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 418.56 | +0.57 / +0.23 | 49.97 | 14.13 | 101.3 | -0.1 | **0.98** (+0.98 / +0.04) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365209, 16.2328307, -14.6 m względem planowanego punktu wzdłuż osi, +0.03 m w poprzek, na pasie: True.
Zatrzymanie: 1149.2 m przed końcem pasa, -0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 23.7 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000028.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 35.1 s → 10, 360.4 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 410.935 (40 ms) | 410.955 | +0.45 / -0.28 m | +0.74 / -0.27 m |
| 2 | 418.535 (40 ms) | 418.555 | +0.29 / +0.23 m | +0.57 / +0.23 m |

Przyziemienie (SITL „Hit ground”): 13.9 m za progiem, -16.1 m względem NAV_LAND, +0.02 m od osi, AGL (NMT) +0.29 m, na pasie: True. Zatrzymanie: +9.1 m względem NAV_LAND (dobieg 25.2 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
