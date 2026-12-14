# Raport z lotu SITL: 20261203_192153_03_cele_losowe_seed42

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `03_cele_losowe_seed42.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 105 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 42.7 deg, 103 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 0.0 | 4.1 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.1 | 22.3 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.2 | 26.6 | 0.4 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 5.3 | 27.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.4 | 35.6 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 20.9 | 89.6 | 259.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 85.6 | 348.6 | 24.5 | bieżący punkt 70 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 91.7 | 373.1 | 107.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 118.4 | 480.1 | 44.9 | sekwencja lądowania (DO_LAND_START, punkt 99) |
| LANDED | 129.7 | 525.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **498.0 s**.

## Start

Kurs na rozbiegu (GPS, 346 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.06°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **96.70%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 149/279 kadrów, w strefie 110); AGL (NMT) kadrów w strefie: średnio 49.8 m (48.0–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **283.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **951 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 97.46%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 554 | 0 | 554 |
| brzeg krótki (końce pasów) | 228 | 217 | 11 |
| środek strefy | 169 | 3 | 166 |
| **razem** | **951** | 220 | 731 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 331 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 331 |
| 224 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 224 |
| 132 | środek strefy | 0 (+0.0 m) | - | 0 / 132 |
| 101 | brzeg krótki (końce pasów) | 4 (-36.0 m) | wejście: → pas 4 RLR 272° (pętla) | 99 / 2 |
| 49 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 41 / 8 |
| 37 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 37 / 0 |
| 26 | środek strefy | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 0 / 26 |
| 25 | brzeg krótki (końce pasów) | 0 (+0.0 m) | - | 25 / 0 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.4 m, maks. 43.2 m; pasy nad strefą średnio 1.5 m, 95% ≤ 7.2 m, maks. 13.5 m. Próbki śladu nad strefą z |przechyleniem| > progu: 6.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.9 / 43.2 | 45 | +13.5 / +26.7 | 13.5 |
| → 2 (-18.0 m): RLR 359° (pętla) | 18.9 / 39.3 | 44 | +10.6 / +23.5 | 10.7 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.3 / 38.8 | 45 | +6.0 / +17.0 | 6.1 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.4 / 31.4 | 48 | +3.0 / +14.4 | 7.8 |
| → 5 (+48.1 m): RLR 212° (pętla) | 16.9 / 27.2 | 56 | -3.5 / +7.5 | 12.9 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 15.9 / 24.3 | 49 | -8.3 / -0.9 | 13.6 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.14 | 28.74 | 29.90 | 60 |
| search | 6.53 | 31.87 | 44.07 | 534 |
| drop_approach | 11.86 | 26.48 | 27.94 | 61 |
| drop_pass | 2.73 | 14.17 | 17.62 | 36 |

## Zrzuty

Plan: tent → mannequin, kurs 42.7°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 415.55 | +0.61 / -0.11 | 50.02 | 14.12 | 44.2 | -1.1 | **1.41** (+0.98 / +1.02) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 421.43 | +0.72 / +0.51 | 50.12 | 14.19 | 42.2 | -0.2 | **1.32** (+1.32 / +0.10) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365240, 16.2328084, -16.2 m względem planowanego punktu wzdłuż osi, +0.12 m w poprzek, na pasie: True.
Zatrzymanie: 1150.1 m przed końcem pasa, +0.07 m od osi, na pasie: **True**; dobieg od przyziemienia 24.4 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000019.BIN`: 201 komunikatów misji (MSG), zmiany trybu: 26.7 s → 10, 352.1 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 415.535 (40 ms) | 415.555 | +0.32 / -0.12 m | +0.61 / -0.11 m |
| 2 | 421.455 (40 ms) | 421.435 | +1.00 / +0.50 m | +0.72 / +0.51 m |

Przyziemienie (SITL „Hit ground”): 12.9 m za progiem, -17.1 m względem NAV_LAND, +0.12 m od osi, AGL (NMT) +0.45 m, na pasie: True. Zatrzymanie: +8.3 m względem NAV_LAND (dobieg 25.4 m), 1150 m przed końcem pasa, na pasie: True.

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
