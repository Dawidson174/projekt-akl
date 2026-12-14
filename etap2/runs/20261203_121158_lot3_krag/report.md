# Raport z lotu SITL: 20261203_121158_lot3_krag

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.5 | 22.3 | 1.0 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 4.7 | 23.3 | 0.7 | misja v1 wgrana i zweryfikowana (24 elementów, ogon zapasowy) |
| TAKEOFF | 4.9 | 24.0 | 5.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.3 | 29.6 | 266.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| LANDING | 72.7 | 295.6 | 48.4 | sekwencja lądowania (DO_LAND_START, punkt 20) |
| LANDED | 84.8 | 344.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **320.0 s**.

## Start

Kurs na rozbiegu (GPS, 219 próbek): 286.07° vs oś pasa 286.08° → odchyłka **-0.01°** (maks. 0.07°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 353 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 977 m

## Przeszukiwanie

Lot testowy (lot testowy: start, krąg, lądowanie) - bez przeszukiwania i zrzutów.

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 5.00 | 37.69 | 45.84 | 195 |

## Zrzuty

Brak przelotu zrzutowego w tej misji.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365219, 16.2328172, -15.6 m względem planowanego punktu wzdłuż osi, +0.17 m w poprzek, na pasie: True.
Zatrzymanie: 1149.4 m przed końcem pasa, +0.15 m od osi, na pasie: **True**; dobieg od przyziemienia 24.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000003.BIN`: 48 komunikatów misji (MSG), zmiany trybu: 23.4 s → 10.

Przyziemienie (SITL „Hit ground”): 13.7 m za progiem, -16.3 m względem NAV_LAND, +0.18 m od osi, AGL (NMT) +0.43 m, na pasie: True. Zatrzymanie: +8.9 m względem NAV_LAND (dobieg 25.3 m), 1149 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 11.88 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`.
