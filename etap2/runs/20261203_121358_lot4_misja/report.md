# Raport z lotu SITL: 20261203_121358_lot4_misja

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 84 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 84 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.4 | 22.3 | 3.4 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.2 | 25.7 | 0.3 | misja v1 wgrana i zweryfikowana (84 elementów, ogon zapasowy) |
| TAKEOFF | 5.3 | 26.0 | 6.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.8 | 32.1 | 46.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 18.4 | 78.6 | 222.5 | początek spirali (punkt 9) |
| DROP_UPDATE | 74.0 | 301.1 | 20.4 | bieżący punkt 54 >= 54 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 79.1 | 321.5 | 93.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 694.9 | 415.0 | 47.0 | sekwencja lądowania (DO_LAND_START, punkt 80) |
| LANDED | 706.6 | 462.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **436.0 s**.

## Start

Kurs na rozbiegu (GPS, 196 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.06°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 353 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 977 m

## Przeszukiwanie

Plan: spirala 7 pasów, 2819 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **88.70%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 116/239 kadrów, w strefie 97); AGL (NMT) kadrów w strefie: średnio 49.9 m (48.4–51.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **242.9 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **3253 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 92.86%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 631 | 0 | 631 |
| brzeg krótki (końce pasów) | 1951 | 914 | 1037 |
| środek strefy | 671 | 284 | 387 |
| **razem** | **3253** | 1198 | 2055 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 1112 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 384° (pętla) | 695 / 417 |
| 934 | brzeg krótki (końce pasów) | 2 (-18.0 m) | wejście: → pas 2 RLR 342° (pętla) | 307 / 627 |
| 492 | środek strefy | 0 (+0.0 m) | - | 132 / 360 |
| 382 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 LSL 180° (zawrót) | 0 / 382 |
| 249 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 249 |
| 64 | środek strefy | 4 (-36.0 m) | wejście: → pas 4 LSL 180° (zawrót) | 64 / 0 |
| 20 | brzeg krótki (końce pasów) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 20 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 23.7 m, maks. 55.2 m; pasy nad strefą średnio 3.0 m, 95% ≤ 11.2 m, maks. 35.7 m. Próbki śladu nad strefą z |przechyleniem| > progu: 16.6%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 384° (pętla) | 26.6 / 55.2 | 49 | +5.4 / +28.9 | 11.2 |
| → 2 (-18.0 m): RLR 342° (pętla) | 25.0 / 48.0 | 50 | +1.8 / +22.8 | 9.2 |
| → 3 (+36.0 m): RLR 289° (pętla) | 24.7 / 43.1 | 63 | -3.8 / +22.6 | 10.2 |
| → 4 (-36.0 m): LSL 180° (zawrót) | 24.1 / 35.3 | 80 | -23.5 / -23.1 | 26.8 |
| → 5 (+48.1 m): LSL 180° (zawrót) | 20.2 / 29.7 | 64 | -15.4 / -18.5 | 16.9 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 17.8 / 29.4 | 54 | -15.0 / -24.1 | 15.1 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 14.85 | 40.93 | 41.86 | 53 |
| search | 9.06 | 44.28 | 57.07 | 458 |
| drop_approach | 18.76 | 30.63 | 31.12 | 26 |
| drop_pass | 5.41 | 24.12 | 27.25 | 31 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 341.34 | +0.69 / -1.61 | 50.63 | 14.06 | 96.1 | +10.5 | **5.87** (+0.64 / -5.84) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 348.83 | -1.24 / +0.58 | 50.00 | 14.10 | 102.1 | -1.3 | **1.39** (-0.91 / +1.06) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365200, 16.2328314, -14.6 m względem planowanego punktu wzdłuż osi, +0.11 m w poprzek, na pasie: True.
Zatrzymanie: 1149.3 m przed końcem pasa, +0.07 m od osi, na pasie: **True**; dobieg od przyziemienia 23.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000004.BIN`: 163 komunikatów misji (MSG), zmiany trybu: 25.8 s → 10, 304.0 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 341.335 (40 ms) | 341.335 | +0.69 / -1.61 m | +0.69 / -1.61 m |
| 2 | 348.855 (40 ms) | 348.835 | -0.97 / +0.58 m | -1.24 / +0.58 m |

Przyziemienie (SITL „Hit ground”): 13.8 m za progiem, -16.2 m względem NAV_LAND, +0.11 m od osi, AGL (NMT) +0.35 m, na pasie: True. Zatrzymanie: +9.0 m względem NAV_LAND (dobieg 25.2 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 11.88 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ❌ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
