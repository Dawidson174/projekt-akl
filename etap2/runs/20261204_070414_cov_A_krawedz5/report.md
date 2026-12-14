# Raport z lotu SITL: 20261204_070414_cov_A_krawedz5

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
| UPLOAD | 6.6 | 30.7 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.6 | 34.9 | 0.1 | misja v1 wgrana i zweryfikowana (104 elementów, ogon zapasowy) |
| TAKEOFF | 7.6 | 35.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 44.1 | 53.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.3 | 97.6 | 258.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 87.7 | 355.6 | 24.5 | bieżący punkt 69 >= 69 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 93.8 | 380.1 | 104.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 119.9 | 484.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 131.3 | 530.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **495.0 s**.

## Start

Kurs na rozbiegu (GPS, 337 próbek): 286.08° vs oś pasa 286.08° → odchyłka **-0.01°** (maks. 0.13°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3484 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **98.58%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 153/278 kadrów, w strefie 111); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.9–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **282.5 s** (-0.4% względem 283.5 s przed poprawkami pokrycia).

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **408 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 98.94%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 9 | 0 | 9 |
| brzeg krótki (końce pasów) | 225 | 104 | 121 |
| środek strefy | 174 | 0 | 174 |
| **razem** | **408** | 104 | 304 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 146 | środek strefy | 0 (+0.0 m) | - | 0 / 146 |
| 138 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 101 / 37 |
| 84 | brzeg krótki (końce pasów) | 3 (+36.0 m) | wejście: → pas 3 RLR 322° (pętla) | 0 / 84 |
| 20 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 20 |
| 9 | brzeg długi (pasy skrajne) | 5 (+53.1 m) | wejście: → pas 5 LSL 180° (zawrót) | 0 / 9 |
| 8 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 8 |
| 3 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 3 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.3 m, maks. 42.3 m; pasy nad strefą średnio 1.5 m, 95% ≤ 6.9 m, maks. 13.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 6.1%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.5 / 42.3 | 45 | +13.3 / +26.5 | 13.3 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.1 / 39.7 | 44 | +10.9 / +23.8 | 11.0 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.4 / 39.1 | 45 | +6.0 / +17.1 | 6.1 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.3 / 31.2 | 49 | +3.0 / +14.8 | 8.1 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 17.1 / 25.4 | 58 | -7.4 / +1.5 | 14.3 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 15.1 / 24.5 | 45 | -9.7 / -2.8 | 14.6 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.91 | 28.62 | 30.32 | 60 |
| search | 6.70 | 31.75 | 43.38 | 534 |
| drop_approach | 14.13 | 26.90 | 27.33 | 34 |
| drop_pass | 2.46 | 13.09 | 15.45 | 40 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 409.15 | +0.42 / -0.35 | 50.72 | 14.12 | 102.9 | -0.8 | **1.05** (+0.75 / +0.73) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 416.75 | +0.28 / +0.17 | 49.99 | 14.16 | 101.2 | +0.1 | **0.79** (+0.79 / -0.04) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365233, 16.2328172, -15.6 m względem planowanego punktu wzdłuż osi, +0.02 m w poprzek, na pasie: True.
Zatrzymanie: 1149.5 m przed końcem pasa, -0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 24.4 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000029.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 35.0 s → 10, 358.9 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 409.135 (40 ms) | 409.155 | +0.13 / -0.36 m | +0.42 / -0.35 m |
| 2 | 416.735 (40 ms) | 416.755 | -0.02 / +0.17 m | +0.28 / +0.17 m |

Przyziemienie (SITL „Hit ground”): 13.5 m za progiem, -16.5 m względem NAV_LAND, +0.02 m od osi, AGL (NMT) +0.32 m, na pasie: True. Zatrzymanie: +8.9 m względem NAV_LAND (dobieg 25.3 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ❌ pokrycie strefy 98.58% ≥ 99.0%
- ✅ czas przeszukiwania 282.5 s ≤ 340.2 s (+20.0% względem 283.5 s)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
