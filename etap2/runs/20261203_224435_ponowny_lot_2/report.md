# Raport z lotu SITL: 20261203_224435_ponowny_lot_2

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: PORAŻKA (LINK)** (kod wyjścia 6, stan końcowy FAILED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 545.0 | -514.6 | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 12.9 | 30.4 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 14.0 | 34.7 | 0.2 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 14.0 | 34.9 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 16.3 | 44.0 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 29.8 | 98.0 | 37.9 | początek spirali (punkt 13) |
| FAILED | 342.1 | 135.9 | - | brak łącza z autopilotem przez 300.0 s - program kończy pracę (misja w autopilocie kompletna) |

Czas od uzbrojenia do końca: **101.0 s**.

## Start

Kurs na rozbiegu (GPS, 345 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.16°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **18.55%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 19/38 kadrów, w strefie 14); AGL (NMT) kadrów w strefie: średnio 48.9 m (48.3–49.6 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **37.9 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **23455 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 21.17%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 5313 | 0 | 5313 |
| brzeg krótki (końce pasów) | 4529 | 595 | 3934 |
| środek strefy | 13613 | 159 | 13454 |
| **razem** | **23455** | 754 | 22701 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 23455 | środek strefy | 0 (+0.0 m) | - | 754 / 22701 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 41.6 m; pasy nad strefą średnio 1.5 m, 95% ≤ 7.3 m, maks. 12.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 14.9%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 18.5 / 41.6 | 59 | - | - |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000025.BIN`: 38 komunikatów misji (MSG), zmiany trybu: 34.9 s → 10.

## Failsafe

- link_lost t=135.9 s: state=SEARCH
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ❌ zwolnienia: 0/2
- ❌ przewidywany błąd trafienia ≤ 5.0 m
- ❌ przyziemienie i zatrzymanie na pasie
- ❌ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
