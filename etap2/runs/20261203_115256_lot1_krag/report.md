# Raport z lotu SITL: 20261203_115256_lot1_krag

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: PORAŻKA (LANDING)** (kod wyjścia 4, stan końcowy FAILED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 0.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 0.5 | 27.4 | 1.0 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 0.8 | 28.4 | 0.6 | misja v1 wgrana i zweryfikowana (24 elementów, ogon zapasowy) |
| TAKEOFF | 0.9 | 29.0 | 5.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 2.3 | 34.6 | 266.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| LANDING | 68.9 | 301.1 | 51.9 | sekwencja lądowania (DO_LAND_START, punkt 20) |
| FAILED | 81.8 | 353.0 | - | przyziemienie/zatrzymanie POZA PASEM: {'lat': 52.2366516, 'lon': 16.2320836, 'n': 174.8897826262347, 'e': -607.1725169262866, 'along_m': -631.8678354806095, 'cross_m': 0.18386200846009615, 'to_runway_end_m': 1226.0255486455121, 'on_runway': False, 'groundspeed': 12.089848518371582, 'landed_state': 4, 't_boot_s': 333.554} / {'lat': 52.236445, 'lon': 16.2332529, 'n': 151.89186855757126, 'e': -527.2939123348528, 'along_m': -548.7444653086301, 'cross_m': 0.15463468690583682, 'to_runway_end_m': 1142.9021784735328, 'on_runway': True, 'groundspeed': 0.3779236674308777, 'landed_state': 1, 't_boot_s': 351.054} |

Czas od uzbrojenia do końca: **324.0 s**.

## Start

Kurs na rozbiegu (GPS, 226 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.10°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 353 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 977 m

## Przeszukiwanie

Lot testowy (lot testowy: start, krąg, lądowanie) - bez przeszukiwania i zrzutów.

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 4.94 | 37.56 | 45.52 | 195 |

## Zrzuty

Brak przelotu zrzutowego w tej misji.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1098.3 m.
Przyziemienie: 52.2366516, 16.2320836, -67.7 m względem planowanego punktu wzdłuż osi, +0.18 m w poprzek, na pasie: False.
Zatrzymanie: 1142.9 m przed końcem pasa, +0.15 m od osi, na pasie: **True**; dobieg od przyziemienia 83.1 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000001.BIN`: 48 komunikatów misji (MSG), zmiany trybu: 28.5 s → 10.

Przyziemienie (SITL „Hit ground”): -31.2 m za progiem, -61.2 m względem NAV_LAND, +0.19 m od osi, AGL (NMT) +5.29 m, na pasie: False. Zatrzymanie: +15.6 m względem NAV_LAND (dobieg 76.8 m), 1143 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 11.88 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ❌ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`.
