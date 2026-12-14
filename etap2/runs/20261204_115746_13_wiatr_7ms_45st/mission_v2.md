# Misja v2: zrzut na cele z mission_input.yaml + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-72, ogon: 73-108.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362963 | 16.2343759 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2364584 | 16.2342160 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2366478 | 16.2342014 | 45.1 | 50.0 | -4.9 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368184 | 16.2343357 | 45.3 | 50.0 | -4.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369291 | 16.2345863 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375877 | 16.2373107 | 47.8 | 50.0 | -2.2 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376974 | 16.2375600 | 47.8 | 50.0 | -2.2 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378666 | 16.2376948 | 47.8 | 50.0 | -2.2 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380547 | 16.2376828 | 47.9 | 50.0 | -2.1 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382170 | 16.2375270 | 47.8 | 50.0 | -2.2 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383144 | 16.2372646 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: pas 0 start |
| 14 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392018 | 16.2325448 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: pas 0 koniec |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393202 | 16.2322511 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397082 | 16.2319707 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398276 | 16.2316917 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398402 | 16.2313523 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397422 | 16.2310520 | 43.1 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395624 | 16.2308791 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393537 | 16.2308844 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391773 | 16.2310664 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390851 | 16.2313715 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391294 | 16.2319131 | 44.4 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391128 | 16.2321183 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 1 start |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382254 | 16.2368381 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: pas 1 koniec |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381314 | 16.2370948 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377929 | 16.2374560 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377097 | 16.2377900 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377532 | 16.2381435 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379089 | 16.2383997 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381254 | 16.2384740 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383313 | 16.2383420 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384587 | 16.2380472 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384692 | 16.2373412 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: pas 2 start |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393565 | 16.2326214 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 2 koniec |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394261 | 16.2324091 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396871 | 16.2320207 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397394 | 16.2316960 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396815 | 16.2313739 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395299 | 16.2311465 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393280 | 16.2310790 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391337 | 16.2311906 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390025 | 16.2314495 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389580 | 16.2320418 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 3 start |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380706 | 16.2367615 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 3 koniec |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378533 | 16.2373326 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378547 | 16.2376766 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379672 | 16.2379676 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381571 | 16.2381183 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383671 | 16.2380833 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385343 | 16.2378731 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386240 | 16.2374177 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: pas 4 start |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395113 | 16.2326980 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: pas 4 koniec |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395413 | 16.2324344 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395424 | 16.2319438 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394362 | 16.2316853 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392668 | 16.2315417 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390758 | 16.2315483 | 44.1 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389103 | 16.2317034 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388109 | 16.2319690 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: pas 5 start |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379236 | 16.2366886 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 5 koniec |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379072 | 16.2369027 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379917 | 16.2373304 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381586 | 16.2377919 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383275 | 16.2379221 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385142 | 16.2379074 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386746 | 16.2377513 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387711 | 16.2374905 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: pas 6 start |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396584 | 16.2327709 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 6 koniec |
| 72 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 73 | DO_CHANGE_SPEED | 0 | 19.56 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14 m/s nad ziemią = 19.56 m/s względem powietrza (wiatr 6.94 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s)) |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397688 | 16.2324885 | 46.1 | 52.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399527 | 16.2323388 | 46.1 | 52.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401577 | 16.2323645 | 46.1 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403253 | 16.2325582 | 46.1 | 52.8 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404079 | 16.2328648 | 46.1 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403820 | 16.2331970 | 46.1 | 52.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389026 | 16.2389489 | 46.1 | 46.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387904 | 16.2391931 | 46.1 | 46.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386208 | 16.2393223 | 46.1 | 46.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384338 | 16.2393060 | 46.1 | 46.4 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382737 | 16.2391480 | 46.1 | 46.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381782 | 16.2388857 | 46.1 | 47.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSR |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381699 | 16.2385810 | 46.1 | 47.4 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 281.5 deg, 150 m przed D1 |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384381 | 16.2364395 | 46.1 | 49.1 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na człowiek (manekin) (cel z mission_input.yaml) |
| 88 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386303 | 16.2349045 | 46.1 | 50.1 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na namiot (cel z mission_input.yaml) |
| 90 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386854 | 16.2344641 | 46.1 | 50.4 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 92 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386761 | 16.2341537 | 45.5 | 50.0 | -4.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385764 | 16.2338887 | 45.5 | 50.0 | -4.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384109 | 16.2337341 | 45.5 | 50.0 | -4.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382202 | 16.2337279 | 45.7 | 50.0 | -4.3 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380510 | 16.2338714 | 45.5 | 50.0 | -4.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 98 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379448 | 16.2341297 | 45.5 | 50.0 | -4.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2333244 | 16.2554129 | 56.2 | 50.0 | +6.2 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 100 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2332144 | 16.2556766 | 56.2 | 50.0 | +6.2 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 101 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2330391 | 16.2558181 | 56.0 | 50.0 | +6.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 102 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2328436 | 16.2558011 | 55.8 | 50.0 | +5.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 103 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2326786 | 16.2556298 | 55.8 | 50.0 | +5.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 104 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325865 | 16.2553485 | 55.8 | 50.0 | +5.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 105 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2325912 | 16.2550298 | 34.1 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 106 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325912 | 16.2550298 | 34.1 | 28.4 | +4.1 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 107 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2329648 | 16.2529203 | 34.1 | 28.7 | +4.1 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 108 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2336758 | 16.2489061 | 4.1 | 0.0 | +4.1 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 286.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m
- Przelot zrzutowy: mannequin -> tent, kurs 281.5 deg, 14 m/s nad ziemią / 19.56 m/s względem powietrza, odstęp zwolnień 7.64 s, dojście Dubins RSR: łuki 139 m / 126 m, prosta 426 m
- DECYZJA przelot zrzutowy: mannequin -> tent, kurs 281.5 deg, 14 m/s nad ziemią / 19.56 m/s względem powietrza, jeden przelot, trasa 978 m; wiatr 6.94 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: tent -> mannequin: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.08 m/s, granica zakresu 12)
- DECYZJA lądowanie: kurs 286.1 deg; wiatr 6.94 m/s z 326° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr
