# Raport z lotu SITL: 20261203_190650_lacze_utrata

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: FAILSAFE: zostaje ogon zapasowy v1 (zrzut na punkty zapasowe) - za mało czasu do końca przeszukiwania (0.0 s < 6.0 s)

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.4 | 22.3 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.4 | 26.5 | 0.5 | misja v1 wgrana i zweryfikowana (102 elementów, ogon zapasowy) |
| TAKEOFF | 5.6 | 27.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.7 | 35.6 | 51.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 20.6 | 87.1 | 279.5 | początek spirali (punkt 11) |
| DROP_UPDATE | 90.4 | 366.6 | 0.0 | bieżący punkt 78 >= 68 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 90.7 | 366.6 | 88.0 | ogon misji v1: dojście i przelot zrzutowy |
| LANDING | 112.4 | 454.6 | 45.4 | sekwencja lądowania (DO_LAND_START, punkt 98) |
| LANDED | 123.7 | 500.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **473.0 s**.

## Start

Kurs na rozbiegu (GPS, 344 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.06°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 376 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 999 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3144 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **92.49%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 132/276 kadrów, w strefie 102); AGL (NMT) kadrów w strefie: średnio 49.9 m (48.4–51.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **279.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **2163 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 96.17%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 574 | 14 | 560 |
| brzeg krótki (końce pasów) | 1329 | 936 | 393 |
| środek strefy | 260 | 109 | 151 |
| **razem** | **2163** | 1059 | 1104 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 882 | brzeg krótki (końce pasów) | 2 (-18.0 m) | wejście: → pas 2 RLR 359° (pętla) | 703 / 179 |
| 562 | brzeg krótki (końce pasów) | 1 (+18.0 m) | wejście: → pas 1 RLR 391° (pętla) | 339 / 223 |
| 341 | brzeg długi (pasy skrajne) | 5 (+48.1 m) | wejście: → pas 5 RLR 212° (pętla) | 0 / 341 |
| 219 | brzeg długi (pasy skrajne) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 219 |
| 140 | środek strefy | 0 (+0.0 m) | - | 0 / 140 |
| 12 | brzeg krótki (końce pasów) | 6 (-48.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 12 / 0 |
| 5 | środek strefy | 0 (+0.0 m) | - | 5 / 0 |
| 2 | środek strefy | 2 (-18.0 m) | wyjście: → pas 3 RLR 322° (pętla) | 0 / 2 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.4 m, maks. 42.4 m; pasy nad strefą średnio 2.4 m, 95% ≤ 10.3 m, maks. 24.9 m. Próbki śladu nad strefą z |przechyleniem| > progu: 13.1%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 19.6 / 42.4 | 45 | +7.6 / +29.9 | 13.4 |
| → 2 (-18.0 m): RLR 359° (pętla) | 19.1 / 39.6 | 44 | +3.6 / +28.2 | 10.3 |
| → 3 (+36.0 m): RLR 322° (pętla) | 19.4 / 39.1 | 45 | +0.6 / +23.3 | 6.3 |
| → 4 (-36.0 m): RLR 272° (pętla) | 17.2 / 31.0 | 49 | -3.6 / +13.2 | 7.8 |
| → 5 (+48.1 m): RLR 212° (pętla) | 16.8 / 27.0 | 57 | -10.5 / -0.6 | 13.2 |
| → 6 (-48.1 m): LSL 180° (zawrót) | 16.1 / 24.7 | 49 | -13.1 / -19.2 | 13.6 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.80 | 29.57 | 30.83 | 56 |
| search | 8.26 | 35.64 | 43.57 | 404 |
| drop_approach | 16.31 | 19.39 | 19.87 | 5 |
| drop_pass | 1.98 | 10.55 | 12.30 | 41 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | punkt zapasowy | 380.43 | +0.53 / -0.13 | 50.89 | 14.10 | 108.2 | -0.5 | **1.15** (+0.86 / +0.77) |
| 2 | namiot | punkt zapasowy | 388.95 | -0.32 / +0.34 | 50.00 | 14.14 | 106.9 | +0.0 | **0.28** (+0.13 / +0.24) |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365154, 16.2328605, -12.5 m względem planowanego punktu wzdłuż osi, +0.05 m w poprzek, na pasie: True.
Zatrzymanie: 1147.5 m przed końcem pasa, +0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 23.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000014.BIN`: 198 komunikatów misji (MSG), zmiany trybu: 26.6 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 380.454 (40 ms) | 380.434 | +0.80 / -0.13 m | +0.53 / -0.13 m |
| 2 | 388.934 (40 ms) | 388.954 | -0.60 / +0.35 m | -0.32 / +0.34 m |

Przyziemienie (SITL „Hit ground”): 16.1 m za progiem, -13.9 m względem NAV_LAND, +0.05 m od osi, AGL (NMT) +0.09 m, na pasie: True. Zatrzymanie: +11.0 m względem NAV_LAND (dobieg 24.9 m), 1147 m przed końcem pasa, na pasie: True.

## Failsafe

- link_lost t=297.2 s: state=SEARCH; przyziemienie 191.4 s po decyzji
- drop_update_failed t=366.6 s: reason=za mało czasu do końca przeszukiwania (0.0 s < 6.0 s); przyziemienie 122.0 s po decyzji
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
