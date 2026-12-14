# Misja v1: lot testowy: start, krąg, lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-2, ogon: 3-26.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363079 | 16.2343574 | 45.5 | 50.0 | -4.5 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2364899 | 16.2342027 | 45.4 | 50.0 | -4.6 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2366949 | 16.2342222 | 45.1 | 50.0 | -4.8 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368645 | 16.2344104 | 45.4 | 50.0 | -4.6 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369508 | 16.2347138 | 45.6 | 50.0 | -4.4 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376810 | 16.2419121 | 51.5 | 50.0 | +1.5 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376711 | 16.2421882 | 51.6 | 50.0 | +1.6 | przelot do strefy | krąg: początek odcinka równoległego, 300 m od osi pasa |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2358179 | 16.2526546 | 56.0 | 50.0 | +6.0 | przelot do strefy | krąg: koniec odcinka równoległego, 150 m za końcem pasa |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2357184 | 16.2529274 | 56.1 | 50.0 | +6.1 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2355496 | 16.2530859 | 56.2 | 50.0 | +6.2 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2353547 | 16.2530895 | 56.3 | 50.0 | +6.3 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2351837 | 16.2529375 | 56.2 | 50.0 | +6.2 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350803 | 16.2526685 | 56.3 | 50.0 | +6.3 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350709 | 16.2523516 | 56.3 | 50.0 | +6.3 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383152 | 16.2272146 | 43.0 | 50.0 | -7.0 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383058 | 16.2268977 | 43.0 | 50.0 | -7.0 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382023 | 16.2266288 | 43.0 | 50.0 | -7.0 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380312 | 16.2264768 | 43.2 | 50.0 | -6.8 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378364 | 16.2264806 | 43.4 | 50.0 | -6.6 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376677 | 16.2266392 | 43.6 | 50.0 | -6.4 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 23 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 26 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 376 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 999 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
- Krąg po stronie strefy: odcinek równoległy 300 m od osi pasa
