# Raport z lotu SITL: 20261203_225956_ponowny_lot_1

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
| DROP_PASS | 94.1 | 381.1 | 104.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 120.2 | 485.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 131.5 | 531.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **496.0 s**.

## Start

Kurs na rozbiegu (GPS, 344 próbek): 286.08° vs oś pasa 286.08° → odchyłka **-0.00°** (maks. 0.19°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **96.98%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 150/279 kadrów, w strefie 110); AGL (NMT) kadrów w strefie: średnio 49.8 m (48.0–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **283.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **869 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 97.56%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 527 | 0 | 527 |
| brzeg krótki (końce pasów) | 171 | 165 | 6 |
| środek strefy | 171 | 0 | 171 |
| **razem** | **869** | 165 | 704 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 304 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 304 |
| 223 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 223 |
| 150 | środek strefy | 0 (+0.0 m) | - | 0 / 150 |
| 87 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 87 / 0 |
| 54 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 48 / 6 |
| 22 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 22 / 0 |
| 21 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 21 |
| 8 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 8 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.3 m, maks. 42.4 m; pasy nad strefą średnio 1.5 m, 95% ≤ 7.0 m, maks. 13.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 5.9%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.6 / 42.4 | 45 | +13.2 / +26.1 | 13.2 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.0 / 39.6 | 44 | +10.4 / +22.3 | 10.4 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.2 / 38.5 | 45 | +5.7 / +16.9 | 5.9 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.5 / 31.7 | 48 | +3.0 / +14.3 | 7.9 |
| → 5 (+48.1 m): RLR 212° (pętla) | 16.8 / 27.0 | 56 | -3.6 / +7.3 | 12.9 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 16.0 / 24.7 | 48 | -8.2 / -1.0 | 13.3 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.87 | 28.22 | 29.92 | 60 |
| search | 6.48 | 31.78 | 43.51 | 535 |
| drop_approach | 14.44 | 27.87 | 28.49 | 35 |
| drop_pass | 2.15 | 11.50 | 14.00 | 39 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 410.35 | +0.64 / -0.27 | 50.71 | 14.10 | 102.7 | -0.7 | **1.15** (+0.94 / +0.66) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 417.95 | +0.56 / +0.22 | 50.01 | 14.13 | 101.3 | -0.0 | **0.99** (+0.99 / +0.07) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365228, 16.2328197, -15.4 m względem planowanego punktu wzdłuż osi, +0.03 m w poprzek, na pasie: True.
Zatrzymanie: 1149.4 m przed końcem pasa, +0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 24.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000026.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 34.9 s → 10, 359.9 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 410.335 (40 ms) | 410.355 | +0.35 / -0.28 m | +0.64 / -0.27 m |
| 2 | 417.934 (40 ms) | 417.954 | +0.28 / +0.22 m | +0.56 / +0.22 m |

Przyziemienie (SITL „Hit ground”): 13.6 m za progiem, -16.4 m względem NAV_LAND, +0.03 m od osi, AGL (NMT) +0.34 m, na pasie: True. Zatrzymanie: +9.0 m względem NAV_LAND (dobieg 25.4 m), 1149 m przed końcem pasa, na pasie: True.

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
