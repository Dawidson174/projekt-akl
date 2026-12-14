# Raport z lotu SITL: 20261204_071118_cov_AD_wejscie60

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 104 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.4 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.5 | 30.7 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.6 | 35.0 | 0.0 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 7.6 | 35.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 44.1 | 55.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.7 | 99.6 | 270.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 91.2 | 369.6 | 26.5 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 97.8 | 396.1 | 104.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 123.9 | 500.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 100) |
| LANDED | 135.3 | 546.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **511.0 s**.

## Start

Kurs na rozbiegu (GPS, 340 próbek): 286.08° vs oś pasa 286.08° → odchyłka **-0.00°** (maks. 0.12°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **99.66%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 165/292 kadrów, w strefie 116); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.6–51.9 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **296.5 s** (+4.6% względem 283.5 s przed poprawkami pokrycia).

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **98 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.74%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 58 | 0 | 58 |
| brzeg krótki (końce pasów) | 25 | 22 | 3 |
| środek strefy | 15 | 0 | 15 |
| **razem** | **98** | 22 | 76 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 26 | brzeg długi (pasy skrajne) | 5 (+53.1 m) | wejście: → pas 5 LSL 180° (zawrót) | 0 / 26 |
| 22 | brzeg długi (pasy skrajne) | 6 (-53.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 22 |
| 22 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 22 / 0 |
| 11 | środek strefy | 0 (+0.0 m) | - | 0 / 11 |
| 10 | brzeg długi (pasy skrajne) | 6 (-53.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 10 |
| 7 | środek strefy | 0 (+0.0 m) | - | 0 / 7 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.7 m, maks. 44.5 m; pasy nad strefą średnio 0.7 m, 95% ≤ 2.5 m, maks. 5.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 1.2%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.8 / 44.5 | 47 | +5.4 / +6.6 | 8.1 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.9 / 43.5 | 45 | +4.8 / +7.2 | 9.4 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.7 / 39.5 | 46 | +3.1 / +6.7 | 8.9 |
| → 4 (-36.0 m): RLR 265° (pętla) | 18.3 / 33.5 | 49 | +1.0 / +5.6 | 9.9 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.8 / 26.2 | 52 | -1.2 / +8.3 | 15.7 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.0 / 20.5 | 32 | -2.7 / +9.7 | 19.0 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.95 | 28.69 | 30.26 | 64 |
| search | 6.68 | 32.77 | 45.58 | 559 |
| drop_approach | 13.68 | 26.69 | 27.15 | 36 |
| drop_pass | 2.18 | 11.75 | 14.58 | 39 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 425.33 | +0.46 / -0.37 | 50.73 | 14.13 | 103.0 | -0.7 | **1.14** (+0.83 / +0.78) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 432.94 | +0.30 / +0.18 | 49.98 | 14.09 | 101.3 | -0.0 | **0.59** (+0.59 / +0.02) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365209, 16.2328315, -14.6 m względem planowanego punktu wzdłuż osi, +0.01 m w poprzek, na pasie: True.
Zatrzymanie: 1149.4 m przed końcem pasa, -0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 23.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000032.BIN`: 203 komunikatów misji (MSG), zmiany trybu: 35.1 s → 10, 372.9 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 425.335 (40 ms) | 425.335 | +0.45 / -0.37 m | +0.46 / -0.37 m |
| 2 | 432.935 (40 ms) | 432.935 | +0.30 / +0.18 m | +0.30 / +0.18 m |

Przyziemienie (SITL „Hit ground”): 13.9 m za progiem, -16.1 m względem NAV_LAND, +0.01 m od osi, AGL (NMT) +0.28 m, na pasie: True. Zatrzymanie: +9.0 m względem NAV_LAND (dobieg 25.1 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ✅ pokrycie strefy 99.66% ≥ 99.0%
- ✅ czas przeszukiwania 296.5 s ≤ 340.2 s (+20.0% względem 283.5 s)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
