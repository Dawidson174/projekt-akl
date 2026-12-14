# Raport z lotu SITL: 20261203_224220_ponowny_lot_1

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
| UPLOAD | 6.5 | 30.5 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.6 | 34.8 | 0.2 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 7.6 | 35.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 44.1 | 53.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.3 | 97.6 | 259.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 88.0 | 356.6 | 24.5 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 94.1 | 381.1 | 105.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 120.3 | 486.1 | 44.9 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 131.5 | 531.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **496.0 s**.

## Start

Kurs na rozbiegu (GPS, 339 próbek): 286.08° vs oś pasa 286.08° → odchyłka **-0.00°** (maks. 0.15°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **97.47%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 154/279 kadrów, w strefie 112); AGL (NMT) kadrów w strefie: średnio 49.8 m (48.0–51.7 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **283.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **730 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 97.60%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 530 | 0 | 530 |
| brzeg krótki (końce pasów) | 41 | 40 | 1 |
| środek strefy | 159 | 0 | 159 |
| **razem** | **730** | 40 | 690 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 321 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 321 |
| 210 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 210 |
| 136 | środek strefy | 0 (+0.0 m) | - | 0 / 136 |
| 37 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 37 / 0 |
| 20 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 20 |
| 3 | środek strefy | 0 (+0.0 m) | - | 0 / 3 |
| 3 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 3 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.4 m, maks. 42.5 m; pasy nad strefą średnio 1.5 m, 95% ≤ 7.0 m, maks. 12.8 m. Próbki śladu nad strefą z |przechyleniem| > progu: 5.9%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.7 / 42.5 | 45 | +12.8 / +25.8 | 12.8 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.5 / 40.7 | 44 | +10.3 / +22.9 | 10.4 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.1 / 38.4 | 45 | +5.9 / +16.7 | 6.1 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.5 / 31.7 | 48 | +2.9 / +14.5 | 7.7 |
| → 5 (+48.1 m): RLR 212° (pętla) | 16.8 / 27.1 | 57 | -3.7 / +7.3 | 12.8 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 16.0 / 24.7 | 48 | -8.3 / -1.2 | 13.3 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.15 | 28.77 | 30.32 | 59 |
| search | 6.54 | 32.07 | 43.65 | 535 |
| drop_approach | 14.27 | 27.80 | 28.40 | 35 |
| drop_pass | 2.29 | 12.17 | 14.68 | 41 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 410.65 | +0.70 / -0.26 | 50.70 | 14.13 | 102.8 | -0.7 | **1.28** (+1.06 / +0.71) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 418.25 | +0.57 / +0.23 | 49.98 | 14.13 | 101.3 | -0.1 | **0.98** (+0.98 / +0.04) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365219, 16.2328245, -15.1 m względem planowanego punktu wzdłuż osi, +0.04 m w poprzek, na pasie: True.
Zatrzymanie: 1149.5 m przed końcem pasa, +0.00 m od osi, na pasie: **True**; dobieg od przyziemienia 23.9 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000024.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 35.0 s → 10, 359.8 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 410.655 (40 ms) | 410.655 | +0.69 / -0.26 m | +0.70 / -0.26 m |
| 2 | 418.255 (41 ms) | 418.255 | +0.57 / +0.23 m | +0.57 / +0.23 m |

Przyziemienie (SITL „Hit ground”): 13.5 m za progiem, -16.5 m względem NAV_LAND, +0.03 m od osi, AGL (NMT) +0.34 m, na pasie: True. Zatrzymanie: +8.8 m względem NAV_LAND (dobieg 25.3 m), 1150 m przed końcem pasa, na pasie: True.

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
