# Raport z lotu SITL: 20261204_072111_cov_konfiguracja_koncowa

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 104 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 6.4 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.6 | 30.7 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.6 | 35.0 | 0.0 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 7.7 | 35.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 44.1 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 23.7 | 99.1 | 269.5 | początek spirali (punkt 13) |
| DROP_UPDATE | 91.0 | 368.6 | 27.0 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 97.8 | 395.6 | 104.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 123.7 | 499.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 100) |
| LANDED | 135.1 | 545.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **510.0 s**.

## Start

Kurs na rozbiegu (GPS, 340 próbek): 286.08° vs oś pasa 286.08° → odchyłka **-0.00°** (maks. 0.12°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 167/292 kadrów, w strefie 117); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.6–51.9 m).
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

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.6 m, maks. 43.4 m; pasy nad strefą średnio 0.5 m, 95% ≤ 1.9 m, maks. 4.4 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.3%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.5 / 43.4 | 52 | +4.1 / +4.3 | 7.9 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.9 / 43.1 | 47 | +3.5 / +5.4 | 11.0 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.6 / 38.8 | 49 | +1.6 / +5.3 | 10.2 |
| → 4 (-36.0 m): RLR 265° (pętla) | 17.6 / 31.5 | 54 | -0.6 / +4.7 | 11.6 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.7 / 26.0 | 53 | -2.8 / +7.5 | 16.5 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.4 / 22.0 | 36 | -3.9 / +8.9 | 19.8 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.53 | 28.11 | 29.67 | 63 |
| search | 6.58 | 32.35 | 44.66 | 560 |
| drop_approach | 13.79 | 26.63 | 26.85 | 35 |
| drop_pass | 2.37 | 13.09 | 15.69 | 39 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 424.45 | +0.34 / -0.45 | 50.72 | 14.08 | 102.1 | -0.2 | **0.59** (+0.59 / +0.04) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 432.05 | +0.35 / -0.01 | 49.98 | 14.13 | 101.4 | -0.1 | **0.76** (+0.75 / -0.06) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365210, 16.2328344, -14.4 m względem planowanego punktu wzdłuż osi, -0.05 m w poprzek, na pasie: True.
Zatrzymanie: 1149.2 m przed końcem pasa, -0.09 m od osi, na pasie: **True**; dobieg od przyziemienia 23.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000035.BIN`: 203 komunikatów misji (MSG), zmiany trybu: 35.1 s → 10, 371.9 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 424.454 (40 ms) | 424.454 | +0.34 / -0.45 m | +0.34 / -0.45 m |
| 2 | 432.055 (40 ms) | 432.055 | +0.34 / -0.00 m | +0.35 / -0.01 m |

Przyziemienie (SITL „Hit ground”): 14.0 m za progiem, -16.0 m względem NAV_LAND, -0.06 m od osi, AGL (NMT) +0.26 m, na pasie: True. Zatrzymanie: +9.2 m względem NAV_LAND (dobieg 25.2 m), 1149 m przed końcem pasa, na pasie: True.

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
- ✅ czas przeszukiwania 296.5 s ≤ 340.2 s (+20.0% względem 283.5 s)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
