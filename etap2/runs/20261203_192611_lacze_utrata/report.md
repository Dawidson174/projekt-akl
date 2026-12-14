# Raport z lotu SITL: 20261203_192611_lacze_utrata

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: FAILSAFE: zostaje ogon zapasowy v1 (zrzut na punkty zapasowe) - za mało czasu do końca przeszukiwania (0.0 s < 6.0 s)

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.5 | 22.3 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.5 | 26.6 | 0.4 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 5.6 | 27.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.8 | 35.6 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 21.3 | 89.6 | 299.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 95.9 | 388.6 | 0.0 | bieżący punkt 80 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 96.3 | 388.6 | 91.5 | ogon misji v1: dojście i przelot zrzutowy |
| LANDING | 118.8 | 480.1 | 44.9 | sekwencja lądowania (DO_LAND_START, punkt 101) |
| LANDED | 130.0 | 525.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **498.0 s**.

## Start

Kurs na rozbiegu (GPS, 345 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.06°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **96.70%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 153/295 kadrów, w strefie 110); AGL (NMT) kadrów w strefie: średnio 49.8 m (48.0–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **299.0 s**.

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
| search | 7.52 | 34.89 | 44.07 | 443 |
| drop_approach | 19.90 | 28.01 | 29.88 | 11 |
| drop_pass | 2.09 | 11.21 | 12.45 | 42 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | punkt zapasowy | 405.75 | +0.75 / -0.28 | 50.88 | 14.10 | 108.2 | -0.3 | **1.23** (+1.07 / +0.61) |
| 2 | namiot | punkt zapasowy | 414.24 | -0.59 / +0.29 | 50.01 | 14.13 | 106.8 | +0.1 | **0.18** (-0.16 / +0.10) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365230, 16.2328179, -15.5 m względem planowanego punktu wzdłuż osi, +0.04 m w poprzek, na pasie: True.
Zatrzymanie: 1150.0 m przed końcem pasa, +0.00 m od osi, na pasie: **True**; dobieg od przyziemienia 23.8 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000022.BIN`: 204 komunikatów misji (MSG), zmiany trybu: 26.7 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 405.735 (41 ms) | 405.755 | +0.46 / -0.29 m | +0.75 / -0.28 m |
| 2 | 414.255 (40 ms) | 414.235 | -0.31 / +0.29 m | -0.59 / +0.29 m |

Przyziemienie (SITL „Hit ground”): 12.9 m za progiem, -17.1 m względem NAV_LAND, +0.04 m od osi, AGL (NMT) +0.46 m, na pasie: True. Zatrzymanie: +8.4 m względem NAV_LAND (dobieg 25.4 m), 1150 m przed końcem pasa, na pasie: True.

## Failsafe

- link_lost t=319.7 s: state=SEARCH; przyziemienie 193.9 s po decyzji
- drop_update_failed t=388.6 s: reason=za mało czasu do końca przeszukiwania (0.0 s < 6.0 s); przyziemienie 125.0 s po decyzji
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
