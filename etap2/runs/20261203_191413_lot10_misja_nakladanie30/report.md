# Raport z lotu SITL: 20261203_191413_lot10_misja_nakladanie30

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 119 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 117 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.4 | 22.3 | 4.8 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.6 | 27.1 | 0.9 | misja v1 wgrana i zweryfikowana (119 elementów, ogon zapasowy) |
| TAKEOFF | 5.8 | 28.0 | 8.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.8 | 36.1 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 21.3 | 90.1 | 336.5 | początek spirali (punkt 13) |
| DROP_UPDATE | 105.3 | 426.6 | 24.5 | bieżący punkt 84 >= 84 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 111.4 | 451.1 | 104.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 137.5 | 555.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 113) |
| LANDED | 148.9 | 601.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **573.0 s**.

## Start

Kurs na rozbiegu (GPS, 343 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.05°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 9 pasów, 4472 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 15.7 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **97.40%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 194/356 kadrów, w strefie 142); AGL (NMT) kadrów w strefie: średnio 49.9 m (48.0–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **361.0 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **748 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 98.36%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 380 | 0 | 380 |
| brzeg krótki (końce pasów) | 300 | 277 | 23 |
| środek strefy | 68 | 0 | 68 |
| **razem** | **748** | 277 | 471 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 219 | brzeg długi (pasy skrajne) | 8 (-48.1 m) | wejście: → pas 8 LSL 180° (zawrót) | 0 / 219 |
| 191 | brzeg krótki (końce pasów) | 4 (-31.5 m) | wejście: → pas 4 RLR 299° (pętla) | 172 / 19 |
| 161 | brzeg długi (pasy skrajne) | 7 (+48.1 m) | wejście: → pas 7 LSL 180° (zawrót) | 0 / 161 |
| 78 | brzeg krótki (końce pasów) | 1 (+15.7 m) | wejście: → pas 1 RLR 395° (pętla) | 74 / 4 |
| 68 | środek strefy | 0 (+0.0 m) | - | 0 / 68 |
| 25 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 25 / 0 |
| 6 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 6 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.0 m, maks. 42.6 m; pasy nad strefą średnio 1.5 m, 95% ≤ 6.9 m, maks. 14.1 m. Próbki śladu nad strefą z |przechyleniem| > progu: 5.1%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+15.7 m): RLR 395° (pętla) | 19.6 / 42.6 | 45 | +14.1 / +27.6 | 14.1 |
| → 2 (-15.7 m): RLR 367° (pętla) | 19.0 / 39.8 | 44 | +11.7 / +24.9 | 11.7 |
| → 3 (+31.5 m): RLR 337° (pętla) | 19.3 / 39.4 | 44 | +7.0 / +18.0 | 7.0 |
| → 4 (-31.5 m): RLR 299° (pętla) | 17.6 / 33.4 | 45 | +4.8 / +17.7 | 7.3 |
| → 5 (+47.2 m): RLR 246° (pętla) | 17.2 / 29.9 | 53 | +0.2 / +11.6 | 9.6 |
| → 6 (-47.2 m): LSL 180° (zawrót) | 16.4 / 24.8 | 51 | -8.3 / -0.6 | 13.7 |
| → 7 (+48.1 m): LSL 180° (zawrót) | 15.9 / 24.4 | 48 | -7.7 / -0.3 | 13.6 |
| → 8 (-48.1 m): LSL 180° (zawrót) | 15.7 / 24.2 | 49 | -8.3 / -1.3 | 13.4 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.47 | 29.05 | 30.57 | 60 |
| search | 6.13 | 25.93 | 43.48 | 682 |
| drop_approach | 13.61 | 26.77 | 27.42 | 36 |
| drop_pass | 2.03 | 10.88 | 13.75 | 39 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 480.35 | +0.12 / -0.40 | 50.81 | 14.08 | 102.8 | -0.7 | **0.72** (+0.38 / +0.61) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 487.95 | -0.05 / +0.12 | 50.04 | 14.13 | 101.3 | +0.1 | **0.39** (+0.39 / -0.07) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365244, 16.2328123, -16.0 m względem planowanego punktu wzdłuż osi, -0.00 m w poprzek, na pasie: True.
Zatrzymanie: 1150.2 m przed końcem pasa, -0.03 m od osi, na pasie: **True**; dobieg od przyziemienia 24.1 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000016.BIN`: 229 komunikatów misji (MSG), zmiany trybu: 27.2 s → 10, 430.4 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 480.334 (40 ms) | 480.354 | -0.16 / -0.41 m | +0.12 / -0.40 m |
| 2 | 487.935 (40 ms) | 487.955 | -0.35 / +0.12 m | -0.05 / +0.12 m |

Przyziemienie (SITL „Hit ground”): 12.8 m za progiem, -17.2 m względem NAV_LAND, -0.00 m od osi, AGL (NMT) +0.43 m, na pasie: True. Zatrzymanie: +8.3 m względem NAV_LAND (dobieg 25.5 m), 1150 m przed końcem pasa, na pasie: True.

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
