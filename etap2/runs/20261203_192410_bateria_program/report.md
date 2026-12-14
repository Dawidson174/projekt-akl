# Raport z lotu SITL: 20261203_192410_bateria_program

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `01_dane_wejsciowe.yaml`; wersja misji wykonana: v1
- **status: przerwana przez failsafe, lądowanie na pasie** (kod wyjścia 2, stan końcowy LANDED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 4.1 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.2 | 22.3 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.2 | 26.6 | 0.4 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 5.4 | 27.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.5 | 35.6 | 54.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 21.0 | 89.6 | 42.5 | początek spirali (punkt 13) |
| ABORT_RTL_LAND | 31.6 | 132.1 | 77.9 | niski poziom baterii 10.27 V |
| LANDED | 51.1 | 210.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **183.0 s**.

## Start

Kurs na rozbiegu (GPS, 346 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.06°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **18.27%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 18/42 kadrów, w strefie 14); AGL (NMT) kadrów w strefie: średnio 49.0 m (48.3–49.7 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **42.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **23538 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 21.47%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 5313 | 0 | 5313 |
| brzeg krótki (końce pasów) | 4734 | 865 | 3869 |
| środek strefy | 13491 | 59 | 13432 |
| **razem** | **23538** | 924 | 22614 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 23538 | środek strefy | 0 (+0.0 m) | - | 924 / 22614 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 23.7 m, maks. 43.2 m; pasy nad strefą średnio 1.7 m, 95% ≤ 8.0 m, maks. 13.0 m. Próbki śladu nad strefą z |przechyleniem| > progu: 15.6%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 23.7 / 43.2 | 62 | - | - |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 12.14 | 28.74 | 29.90 | 60 |
| search | 10.82 | 42.82 | 44.07 | 81 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365243, 16.2328173, -15.6 m względem planowanego punktu wzdłuż osi, -0.08 m w poprzek, na pasie: True.
Zatrzymanie: 1149.8 m przed końcem pasa, -0.00 m od osi, na pasie: **True**; dobieg od przyziemienia 24.1 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000020.BIN`: 55 komunikatów misji (MSG), zmiany trybu: 26.7 s → 10.

Przyziemienie (SITL „Hit ground”): 13.2 m za progiem, -16.8 m względem NAV_LAND, -0.09 m od osi, AGL (NMT) +0.45 m, na pasie: True. Zatrzymanie: +8.6 m względem NAV_LAND (dobieg 25.5 m), 1150 m przed końcem pasa, na pasie: True.

## Failsafe

- battery_low t=132.1 s: voltage=10.266, state=SEARCH; przyziemienie 66.1 s po decyzji
- min. napięcie baterii: 10.26 V

## Kryteria (config.yaml: criteria)

- ✅ misja przerwana przez failsafe, powrót nad pas i lądowanie (karta 4.2)
- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
