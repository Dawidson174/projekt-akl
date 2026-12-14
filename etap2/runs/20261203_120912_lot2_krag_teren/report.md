# Raport z lotu SITL: 20261203_120912_lot2_krag_teren

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: PORAŻKA (LANDING)** (kod wyjścia 4, stan końcowy FAILED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 0.4 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 0.5 | 31.7 | 1.0 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 0.8 | 32.7 | 0.3 | misja v1 wgrana i zweryfikowana (24 elementów, ogon zapasowy) |
| TAKEOFF | 0.9 | 33.0 | 6.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 2.4 | 39.1 | 266.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| LANDING | 68.8 | 305.1 | 48.9 | sekwencja lądowania (DO_LAND_START, punkt 20) |
| FAILED | 81.0 | 354.0 | - | przyziemienie/zatrzymanie POZA PASEM: {'lat': 52.2366516, 'lon': 16.2320834, 'n': 174.8897843017197, 'e': -607.1861799813751, 'along_m': -631.8809643243121, 'cross_m': 0.18764520025953857, 'to_runway_end_m': 1226.0386774892147, 'on_runway': False, 'groundspeed': 12.124465942382812, 'landed_state': 4, 't_boot_s': 337.854} / {'lat': 52.2364569, 'lon': 16.2331853, 'n': 153.21649742789444, 'e': -531.9119042214946, 'along_m': -553.5486769266283, 'cross_m': 0.16107197466854473, 'to_runway_end_m': 1147.706390091531, 'on_runway': True, 'groundspeed': 0.39285868406295776, 'landed_state': 1, 't_boot_s': 352.354} |

Czas od uzbrojenia do końca: **321.0 s**.

## Start

Kurs na rozbiegu (GPS, 223 próbek): 286.11° vs oś pasa 286.08° → odchyłka **+0.02°** (maks. 0.15°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 353 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 977 m

## Przeszukiwanie

Lot testowy (lot testowy: start, krąg, lądowanie) - bez przeszukiwania i zrzutów.

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 4.91 | 37.23 | 45.01 | 194 |

## Zrzuty

Brak przelotu zrzutowego w tej misji.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1098.3 m.
Przyziemienie: 52.2366516, 16.2320834, -67.7 m względem planowanego punktu wzdłuż osi, +0.19 m w poprzek, na pasie: False.
Zatrzymanie: 1147.7 m przed końcem pasa, +0.16 m od osi, na pasie: **True**; dobieg od przyziemienia 78.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000002.BIN`: 48 komunikatów misji (MSG), zmiany trybu: 32.8 s → 10.

Przyziemienie (SITL „Hit ground”): 15.8 m za progiem, -14.2 m względem NAV_LAND, +0.17 m od osi, AGL (NMT) +0.19 m, na pasie: True. Zatrzymanie: +10.7 m względem NAV_LAND (dobieg 24.9 m), 1148 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 11.88 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ❌ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`.
