# Raport z lotu SITL: 20261204_070900_cov_AC_l1tlum

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 104 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 103 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 6.4 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.6 | 30.9 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.7 | 35.1 | 0.9 | misja v1 wgrana i zweryfikowana (104 elementów, ogon zapasowy) |
| TAKEOFF | 7.9 | 36.0 | 8.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 44.1 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.4 | 98.1 | 257.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 87.6 | 355.1 | 24.5 | bieżący punkt 69 >= 69 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 93.7 | 379.6 | 104.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 119.7 | 483.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 131.0 | 529.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **493.0 s**.

## Start

Kurs na rozbiegu (GPS, 340 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.00°** (maks. 0.15°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3484 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **99.41%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 155/277 kadrów, w strefie 114); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.9–51.7 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **281.5 s** (-0.7% względem 283.5 s przed poprawkami pokrycia).

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **170 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.53%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 0 | 0 | 0 |
| brzeg krótki (końce pasów) | 163 | 35 | 128 |
| środek strefy | 7 | 0 | 7 |
| **razem** | **170** | 35 | 135 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 81 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 11 / 70 |
| 58 | brzeg krótki (końce pasów) | 3 (+36.0 m) | wejście: → pas 3 RLR 322° (pętla) | 0 / 58 |
| 15 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 15 / 0 |
| 9 | brzeg krótki (końce pasów) | 2 (-18.0 m) | wejście: → pas 2 RLR 359° (pętla) | 9 / 0 |
| 7 | środek strefy | 0 (+0.0 m) | - | 0 / 7 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.2 m, maks. 41.4 m; pasy nad strefą średnio 1.3 m, 95% ≤ 6.4 m, maks. 13.4 m. Próbki śladu nad strefą z |przechyleniem| > progu: 3.8%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.4 / 41.4 | 48 | +12.1 / +24.9 | 12.1 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.1 / 39.3 | 46 | +8.8 / +21.4 | 8.8 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.2 / 37.7 | 46 | +4.1 / +15.3 | 6.5 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.2 / 30.7 | 50 | +1.0 / +13.5 | 9.5 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 17.1 / 24.7 | 56 | -8.4 / +2.3 | 15.5 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 14.9 / 23.1 | 43 | -10.6 / -0.7 | 16.3 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.98 | 28.54 | 29.80 | 60 |
| search | 6.65 | 31.16 | 42.56 | 532 |
| drop_approach | 13.84 | 26.24 | 26.58 | 34 |
| drop_pass | 2.43 | 13.48 | 16.06 | 40 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 408.43 | +0.01 / -0.42 | 50.70 | 14.15 | 102.2 | -0.3 | **0.45** (+0.44 / +0.09) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 416.03 | -0.14 / +0.00 | 49.98 | 14.14 | 101.3 | -0.1 | **0.32** (+0.29 / -0.13) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365179, 16.2328515, -13.2 m względem planowanego punktu wzdłuż osi, -0.05 m w poprzek, na pasie: True.
Zatrzymanie: 1148.0 m przed końcem pasa, -0.07 m od osi, na pasie: **True**; dobieg od przyziemienia 23.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000031.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 35.2 s → 10, 358.4 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 408.455 (40 ms) | 408.435 | +0.29 / -0.41 m | +0.01 / -0.42 m |
| 2 | 416.054 (40 ms) | 416.034 | +0.14 / +0.00 m | -0.14 / +0.00 m |

Przyziemienie (SITL „Hit ground”): 15.4 m za progiem, -14.6 m względem NAV_LAND, -0.05 m od osi, AGL (NMT) +0.11 m, na pasie: True. Zatrzymanie: +10.5 m względem NAV_LAND (dobieg 25.1 m), 1148 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ✅ pokrycie strefy 99.41% ≥ 99.0%
- ✅ czas przeszukiwania 281.5 s ≤ 340.2 s (+20.0% względem 283.5 s)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
