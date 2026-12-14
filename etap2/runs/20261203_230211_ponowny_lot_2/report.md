# Raport z lotu SITL: 20261203_230211_ponowny_lot_2

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: vNone
- **status: PORAŻKA (PREFLIGHT)** (kod wyjścia 3, stan końcowy FAILED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 544.0 | 19.4 | HEARTBEAT autopilota, typ FIXED_WING |
| FAILED | 4.9 | 563.4 | - | niezgodne parametry autopilota: AIRSPEED_CRUISE=22.0 (oczekiwane 14.0) |

## Start

Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 460 m; kurs startu narzucony: samolot stoi na pasie kursem 106.1 deg (kolejny lot na tym samym SITL)

## Przeszukiwanie

Plan: spirala 7 pasów, 3494 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000026.BIN`: 203 komunikatów misji (MSG), zmiany trybu: 34.9 s → 10, 359.9 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 410.335 (40 ms) | nan | +36.42 / +23.95 m | - / - m |
| 2 | 417.934 (40 ms) | nan | +22.17 / +14.09 m | - / - m |

Przyziemienie (SITL „Hit ground”): 13.6 m za progiem, -16.4 m względem NAV_LAND, +0.03 m od osi, AGL (NMT) +0.34 m, na pasie: True. Zatrzymanie: +9.0 m względem NAV_LAND (dobieg 25.4 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe

## Kryteria (config.yaml: criteria)

- ❌ start wzdłuż osi pasa (±10.0°)
- ❌ zwolnienia: 0/2
- ❌ przewidywany błąd trafienia ≤ 5.0 m
- ❌ przyziemienie i zatrzymanie na pasie
- ❌ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`.
