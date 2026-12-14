# Raport z lotu SITL: 20261203_230911_ponowny_lot_2

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 102 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 100 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 0.0 | 4.9 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.9 | 563.5 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.9 | 567.7 | 0.3 | misja v1 wgrana i zweryfikowana (102 elementów, ogon zapasowy) |
| TAKEOFF | 6.0 | 568.0 | 8.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 8.0 | 576.1 | 58.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 22.5 | 634.1 | 257.0 | początek spirali (punkt 10) |
| DROP_UPDATE | 86.8 | 891.1 | 25.0 | bieżący punkt 67 >= 67 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 93.0 | 916.1 | 104.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 119.1 | 1020.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 96) |
| LANDED | 130.5 | 1066.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **498.0 s**.

## Start

Kurs na rozbiegu (GPS, 278 próbek): 105.85° vs oś pasa 106.08° → odchyłka **-0.23°** (maks. 0.93°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 460 m; kurs startu narzucony: samolot stoi na pasie kursem 106.1 deg (kolejny lot na tym samym SITL)

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **97.41%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 158/278 kadrów, w strefie 115); AGL (NMT) kadrów w strefie: średnio 50.2 m (48.8–51.9 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **282.0 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **746 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 97.60%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 588 | 0 | 588 |
| brzeg krótki (końce pasów) | 59 | 55 | 4 |
| środek strefy | 99 | 0 | 99 |
| **razem** | **746** | 55 | 691 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 337 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 337 |
| 252 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 252 |
| 78 | środek strefy | 0 (+0.0 m) | - | 0 / 78 |
| 32 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 32 / 0 |
| 26 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 23 / 3 |
| 19 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 19 |
| 2 | środek strefy | 2 (-18.0 m) | wejście: → pas 2 RLR 359° (pętla) | 0 / 2 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.4 m, maks. 42.7 m; pasy nad strefą średnio 1.5 m, 95% ≤ 7.1 m, maks. 13.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 3.9%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.8 / 42.7 | 45 | +13.3 / +26.8 | 13.3 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.0 / 39.5 | 44 | +10.4 / +22.7 | 10.5 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.1 / 38.2 | 45 | +5.8 / +17.5 | 6.0 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.3 / 31.2 | 48 | +2.9 / +14.4 | 8.1 |
| → 5 (+48.1 m): RLR 212° (pętla) | 16.9 / 27.2 | 57 | -3.6 / +7.5 | 13.1 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 16.2 / 24.7 | 49 | -8.4 / -0.9 | 13.7 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 8.29 | 28.58 | 30.31 | 66 |
| search | 6.55 | 31.76 | 43.86 | 532 |
| drop_approach | 14.23 | 27.47 | 28.11 | 35 |
| drop_pass | 2.21 | 11.83 | 14.15 | 40 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 945.14 | +0.21 / -0.27 | 50.91 | 14.10 | 102.8 | -0.6 | **0.89** (+0.55 / +0.70) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 952.73 | +0.14 / +0.31 | 50.13 | 14.19 | 101.3 | -0.0 | **0.77** (+0.76 / +0.12) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365150, 16.2328635, -12.3 m względem planowanego punktu wzdłuż osi, +0.04 m w poprzek, na pasie: True.
Zatrzymanie: 1147.0 m przed końcem pasa, +0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 23.6 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000028.BIN`: 401 komunikatów misji (MSG), zmiany trybu: 35.1 s → 10, 360.4 s → 10, 567.7 s → 10, 894.4 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 410.935 (40 ms) | 945.135 | +0.45 / -0.28 m | +0.21 / -0.27 m |
| 2 | 418.535 (40 ms) | 952.735 | +0.29 / +0.23 m | +0.14 / +0.31 m |

Przyziemienie (SITL „Hit ground”): 16.5 m za progiem, -13.5 m względem NAV_LAND, +0.03 m od osi, AGL (NMT) +0.31 m, na pasie: True. Zatrzymanie: +11.3 m względem NAV_LAND (dobieg 24.8 m), 1147 m przed końcem pasa, na pasie: True.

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
