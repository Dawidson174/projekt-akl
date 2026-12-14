# Misja v1: lot testowy: start, krąg, lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-2, ogon: 3-23.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 12 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 12 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363179 | 16.2343713 | 45.5 | 50.0 | -4.5 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2365131 | 16.2342765 | 45.4 | 50.0 | -4.6 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2367025 | 16.2343987 | 45.2 | 50.0 | -4.8 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368049 | 16.2346854 | 45.5 | 50.0 | -4.5 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376775 | 16.2419505 | 51.5 | 50.0 | +1.5 | przelot do strefy | krąg: zakręt Dubinsa RSR na odcinek równoległy do pasa |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376711 | 16.2421882 | 51.6 | 50.0 | +1.6 | przelot do strefy | krąg: początek odcinka równoległego, 300 m od osi pasa |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2358179 | 16.2526546 | 56.0 | 50.0 | +6.0 | przelot do strefy | krąg: koniec odcinka równoległego, 150 m za końcem pasa |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2357147 | 16.2529082 | 56.1 | 50.0 | +6.1 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2355408 | 16.2530197 | 56.2 | 50.0 | +6.2 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2353592 | 16.2529489 | 56.2 | 50.0 | +6.2 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2352351 | 16.2527214 | 56.2 | 50.0 | +6.2 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2352134 | 16.2524192 | 56.1 | 50.0 | +6.1 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381727 | 16.2271471 | 43.2 | 50.0 | -6.8 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381509 | 16.2268449 | 43.1 | 50.0 | -6.9 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380268 | 16.2266174 | 43.2 | 50.0 | -6.8 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378451 | 16.2265468 | 43.4 | 50.0 | -6.6 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376713 | 16.2266584 | 43.6 | 50.0 | -6.4 | powrót nad pas | krąg: dolot do osi pasa, Dubins RSL |
| 20 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 23 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1098.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 353 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 977 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
- Krąg po stronie strefy: odcinek równoległy 300 m od osi pasa
