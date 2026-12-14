# Raport z lotu SITL: 20261204_070636_cov_AB_petle20

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 119 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 118 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 6.4 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.6 | 30.7 | 4.8 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.8 | 35.5 | 0.5 | misja v1 wgrana i zweryfikowana (119 elementów, ogon zapasowy) |
| TAKEOFF | 7.9 | 36.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.0 | 44.6 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.5 | 98.6 | 278.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 93.0 | 376.6 | 24.5 | bieżący punkt 84 >= 84 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 99.1 | 401.1 | 104.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 125.2 | 505.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 114) |
| LANDED | 136.5 | 551.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **515.0 s**.

## Start

Kurs na rozbiegu (GPS, 339 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.19°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3854 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **97.37%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 153/298 kadrów, w strefie 111); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.8–51.7 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **302.5 s** (+6.7% względem 283.5 s przed poprawkami pokrycia).

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **758 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 98.20%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 18 | 0 | 18 |
| brzeg krótki (końce pasów) | 446 | 233 | 213 |
| środek strefy | 294 | 6 | 288 |
| **razem** | **758** | 239 | 519 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 232 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 317° (pętla) | 111 / 121 |
| 222 | środek strefy | 0 (+0.0 m) | - | 0 / 222 |
| 211 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 398° (pętla) | 119 / 92 |
| 66 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 398° (pętla) | 0 / 66 |
| 13 | brzeg długi (pasy skrajne) | 5 (+53.1 m) | wejście: → pas 5 LSL 180° (zawrót) | 0 / 13 |
| 6 | środek strefy | 0 (+0.0 m) | - | 6 / 0 |
| 5 | brzeg długi (pasy skrajne) | 5 (+53.1 m) | wejście: → pas 5 LSL 180° (zawrót) | 0 / 5 |
| 3 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 3 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 13.7 m, maks. 28.1 m; pasy nad strefą średnio 1.6 m, 95% ≤ 7.8 m, maks. 14.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 5.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 398° (pętla) | 13.5 / 28.1 | 34 | +14.4 / +19.2 | 15.5 |
| → 2 (-18.0 m): RLR 374° (pętla) | 13.2 / 26.6 | 32 | +14.0 / +23.0 | 14.3 |
| → 3 (+36.0 m): RLR 347° (pętla) | 12.9 / 25.1 | 29 | +9.7 / +18.2 | 9.8 |
| → 4 (-36.0 m): RLR 317° (pętla) | 13.2 / 25.2 | 29 | +7.6 / +17.8 | 7.7 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 17.1 / 25.3 | 55 | -7.1 / +1.8 | 14.2 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 14.9 / 24.3 | 44 | -9.6 / -2.9 | 14.7 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.12 | 29.25 | 30.50 | 61 |
| search | 5.76 | 23.79 | 30.28 | 570 |
| drop_approach | 14.00 | 27.07 | 27.59 | 35 |
| drop_pass | 2.29 | 12.27 | 15.05 | 40 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 430.33 | +0.18 / -0.48 | 50.67 | 14.11 | 102.8 | -0.7 | **0.74** (+0.48 / +0.56) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 437.93 | +0.09 / +0.12 | 49.93 | 14.18 | 101.2 | -0.1 | **0.62** (+0.61 / -0.10) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365186, 16.2328451, -13.6 m względem planowanego punktu wzdłuż osi, -0.00 m w poprzek, na pasie: True.
Zatrzymanie: 1148.4 m przed końcem pasa, -0.04 m od osi, na pasie: **True**; dobieg od przyziemienia 23.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000030.BIN`: 231 komunikatów misji (MSG), zmiany trybu: 35.6 s → 10, 380.2 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 430.334 (40 ms) | 430.334 | +0.18 / -0.48 m | +0.18 / -0.48 m |
| 2 | 437.935 (40 ms) | 437.935 | +0.08 / +0.12 m | +0.09 / +0.12 m |

Przyziemienie (SITL „Hit ground”): 14.7 m za progiem, -15.3 m względem NAV_LAND, -0.00 m od osi, AGL (NMT) +0.18 m, na pasie: True. Zatrzymanie: +9.9 m względem NAV_LAND (dobieg 25.2 m), 1148 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ❌ pokrycie strefy 97.37% ≥ 99.0%
- ✅ czas przeszukiwania 302.5 s ≤ 340.2 s (+20.0% względem 283.5 s)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
