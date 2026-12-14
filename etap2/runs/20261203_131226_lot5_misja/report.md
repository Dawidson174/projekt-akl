# Raport z lotu SITL: 20261203_131226_lot5_misja

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 102 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 101 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.5 | 22.3 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.5 | 26.5 | 0.5 | misja v1 wgrana i zweryfikowana (102 elementów, ogon zapasowy) |
| TAKEOFF | 5.6 | 27.0 | 6.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.2 | 33.1 | 48.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 19.2 | 81.1 | 238.5 | początek spirali (punkt 11) |
| DROP_UPDATE | 78.7 | 319.6 | 21.0 | bieżący punkt 68 >= 68 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 84.0 | 340.6 | 106.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 110.6 | 447.1 | 44.9 | sekwencja lądowania (DO_LAND_START, punkt 97) |
| LANDED | 121.8 | 492.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **465.0 s**.

## Start

Kurs na rozbiegu (GPS, 201 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.07°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 376 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 999 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3144 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **93.41%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 130/256 kadrów, w strefie 100); AGL (NMT) kadrów w strefie: średnio 49.9 m (48.4–51.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **259.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **1899 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 96.17%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 582 | 14 | 568 |
| brzeg krótki (końce pasów) | 1001 | 633 | 368 |
| środek strefy | 316 | 150 | 166 |
| **razem** | **1899** | 797 | 1102 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 554 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 334 / 220 |
| 343 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 343 |
| 281 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 269 / 12 |
| 281 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 133 / 148 |
| 225 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 225 |
| 146 | środek strefy | 0 (+0.0 m) | - | 0 / 146 |
| 31 | środek strefy | 0 (+0.0 m) | - | 31 / 0 |
| 17 | brzeg krótki (końce pasów) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 17 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 43.4 m; pasy nad strefą średnio 2.4 m, 95% ≤ 10.3 m, maks. 25.0 m. Próbki śladu nad strefą z |przechyleniem| > progu: 13.2%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.9 / 43.4 | 45 | +7.2 / +29.9 | 13.5 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.3 / 40.3 | 44 | +3.5 / +27.8 | 10.4 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.5 / 39.3 | 45 | +0.5 / +23.1 | 6.3 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.2 / 31.1 | 49 | -3.7 / +11.8 | 7.9 |
| → 5 (+48.1 m): RLR 212° (pętla) | 16.8 / 26.9 | 57 | -10.6 / -0.5 | 13.2 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 16.1 / 24.7 | 48 | -13.3 / -19.2 | 13.7 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.69 | 32.25 | 33.62 | 56 |
| search | 7.23 | 33.85 | 44.25 | 489 |
| drop_approach | 13.09 | 27.36 | 28.14 | 38 |
| drop_pass | 2.25 | 12.00 | 13.92 | 40 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 371.53 | +0.36 / -0.26 | 50.73 | 14.12 | 102.8 | -0.7 | **1.04** (+0.71 / +0.76) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 379.13 | +0.13 / +0.29 | 50.01 | 14.15 | 101.2 | -0.0 | **0.61** (+0.60 / +0.09) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365153, 16.2328622, -12.4 m względem planowanego punktu wzdłuż osi, +0.03 m w poprzek, na pasie: True.
Zatrzymanie: 1147.1 m przed końcem pasa, +0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 23.6 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000005.BIN`: 197 komunikatów misji (MSG), zmiany trybu: 26.6 s → 10, 322.8 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 371.535 (40 ms) | 371.535 | +0.35 / -0.26 m | +0.36 / -0.26 m |
| 2 | 379.135 (40 ms) | 379.135 | +0.12 / +0.29 m | +0.13 / +0.29 m |

Przyziemienie (SITL „Hit ground”): 16.4 m za progiem, -13.6 m względem NAV_LAND, +0.03 m od osi, AGL (NMT) +0.11 m, na pasie: True. Zatrzymanie: +11.3 m względem NAV_LAND (dobieg 25.0 m), 1147 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 11.88 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
