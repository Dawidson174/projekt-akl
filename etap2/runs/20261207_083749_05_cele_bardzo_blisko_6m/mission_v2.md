# Misja v2: zrzut na cele z mission_input.yaml + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-72, ogon: 73-116.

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
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396639 | 16.2324358 | 46.5 | 52.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSR (R=42.9 m) |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395626 | 16.2321439 | 46.5 | 52.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSR (R=42.9 m) |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393836 | 16.2319786 | 46.5 | 52.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSR (R=42.9 m) |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391778 | 16.2319870 | 46.5 | 52.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSR (R=42.9 m) |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390041 | 16.2321668 | 46.5 | 52.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSR (R=42.9 m) |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389121 | 16.2324667 | 46.5 | 51.8 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSR (R=42.9 m) |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388518 | 16.2329681 | 46.5 | 51.4 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 101.6 deg, 150 m przed D1 |
| 80 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14 m/s nad ziemią = 14.00 m/s względem powietrza (wiatr 0.00 m/s z 260° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0)) |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385832 | 16.2351094 | 46.5 | 50.4 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na namiot (cel z mission_input.yaml) |
| 82 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385280 | 16.2355497 | 46.5 | 50.2 |  | przelot zrzutowy | X1: koniec pierwszego przelotu (30 m za D1) |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385400 | 16.2358739 | 46.5 | 50.0 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386499 | 16.2361449 | 46.5 | 49.7 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388283 | 16.2362901 | 46.5 | 49.6 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390273 | 16.2362705 | 46.5 | 49.7 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391936 | 16.2360915 | 46.5 | 49.9 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392828 | 16.2358009 | 46.5 | 50.1 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395957 | 16.2333057 | 46.5 | 52.2 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395837 | 16.2329815 | 46.5 | 52.3 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394738 | 16.2327106 | 46.5 | 52.3 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392954 | 16.2325654 | 46.5 | 52.1 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390964 | 16.2325850 | 46.5 | 51.8 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389300 | 16.2327640 | 46.5 | 51.6 |  | przelot zrzutowy | pętla na drugi przelot: Dubins LSL (443 m) |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388409 | 16.2330546 | 46.5 | 51.3 |  | przelot zrzutowy | E2: wejście na prostą drugiego przelotu, kurs 101.6 deg, 150 m przed D2 |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385724 | 16.2351959 | 46.5 | 50.4 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na człowiek (manekin) (cel z mission_input.yaml) |
| 98 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385171 | 16.2356362 | 46.5 | 50.1 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 100 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 101 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384319 | 16.2359196 | 46.6 | 50.0 | -3.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 102 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382727 | 16.2360995 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 103 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380799 | 16.2361304 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 104 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379022 | 16.2360046 | 46.6 | 50.0 | -3.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 105 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377846 | 16.2357537 | 46.5 | 50.0 | -3.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 106 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377569 | 16.2354414 | 46.3 | 50.0 | -3.7 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 107 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383211 | 16.2271548 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 108 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382953 | 16.2268501 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 109 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381837 | 16.2266020 | 43.1 | 50.0 | -6.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 110 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380131 | 16.2264702 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 111 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378245 | 16.2264862 | 43.4 | 50.0 | -6.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 112 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376633 | 16.2266463 | 43.6 | 50.0 | -6.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 113 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 114 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 115 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 116 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m
- Przelot zrzutowy: tent -> mannequin, kurs 101.6 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, odstęp zwolnień 44.52 s (DWA PRZELOTY), dojście Dubins LSR: łuki 139 m / 0 m, prosta 35 m
- DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.6 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, DWA PRZELOTY, trasa 977 m; wiatr 0.00 m/s z 260° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0); zmiany: drugi przelot: nawet przy najmniejszej prędkości nad ziemią 12 m/s (względem powietrza 12 m/s) odstęp 0.50 s < 1 s - pętla na tę samą prostą między zwolnieniami; odrzucone: mannequin -> tent: dłuższa trasa (1498 m)
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 260° (autopilot WIND, średnia z 60 próbek (ostatnie 60 s przeszukiwania) 0.00 m/s < 0.5 m/s -> przyjęto 0) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
