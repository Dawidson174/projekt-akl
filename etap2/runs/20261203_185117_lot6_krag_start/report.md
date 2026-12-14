# Raport z lotu SITL: 20261203_185117_lot6_krag_start

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.5 | 22.3 | 1.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 4.7 | 23.5 | 0.5 | misja v1 wgrana i zweryfikowana (27 elementów, ogon zapasowy) |
| TAKEOFF | 4.9 | 24.0 | 6.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.4 | 30.1 | 269.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| LANDING | 73.7 | 299.6 | 47.4 | sekwencja lądowania (DO_LAND_START, punkt 23) |
| LANDED | 85.6 | 347.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **323.0 s**.

## Start

Kurs na rozbiegu (GPS, 227 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.00°** (maks. 0.12°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 376 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 999 m

## Przeszukiwanie

Lot testowy (lot testowy: start, krąg, lądowanie) - bez przeszukiwania i zrzutów.

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 3.59 | 26.90 | 31.79 | 194 |

## Zrzuty

Brak przelotu zrzutowego w tej misji.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365195, 16.2328338, -14.4 m względem planowanego punktu wzdłuż osi, +0.12 m w poprzek, na pasie: True.
Zatrzymanie: 1149.1 m przed końcem pasa, +0.11 m od osi, na pasie: **True**; dobieg od przyziemienia 23.6 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000006.BIN`: 54 komunikatów misji (MSG), zmiany trybu: 23.6 s → 10.

Przyziemienie (SITL „Hit ground”): 14.1 m za progiem, -15.9 m względem NAV_LAND, +0.12 m od osi, AGL (NMT) +0.32 m, na pasie: True. Zatrzymanie: +9.3 m względem NAV_LAND (dobieg 25.2 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 11.88 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`.
