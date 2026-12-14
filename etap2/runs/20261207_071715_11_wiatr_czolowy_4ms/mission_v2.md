# Misja v2: zrzut na cele z mission_input.yaml + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-68, ogon: 69-99.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 106.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2339601 | 16.2473006 | 53.1 | 50.0 | +3.1 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2339622 | 16.2476602 | 53.4 | 50.0 | +3.4 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2340853 | 16.2479588 | 53.4 | 50.0 | +3.4 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2342888 | 16.2480982 | 53.5 | 50.0 | +3.5 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2345059 | 16.2480327 | 53.6 | 50.0 | +3.6 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2346653 | 16.2477838 | 53.5 | 50.0 | +3.5 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382812 | 16.2373902 | 47.8 | 50.0 | -2.2 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383144 | 16.2372646 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: pas 0 start |
| 10 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392018 | 16.2325448 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: pas 0 koniec |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393202 | 16.2322511 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397082 | 16.2319707 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398276 | 16.2316917 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398402 | 16.2313523 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397422 | 16.2310520 | 43.1 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395624 | 16.2308791 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393537 | 16.2308844 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391773 | 16.2310664 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390851 | 16.2313715 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391294 | 16.2319131 | 44.4 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391128 | 16.2321183 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 1 start |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382254 | 16.2368381 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: pas 1 koniec |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381314 | 16.2370948 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377929 | 16.2374560 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377097 | 16.2377900 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377532 | 16.2381435 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379089 | 16.2383997 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381254 | 16.2384740 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383313 | 16.2383420 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384587 | 16.2380472 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384692 | 16.2373412 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: pas 2 start |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393565 | 16.2326214 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 2 koniec |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394261 | 16.2324091 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396871 | 16.2320207 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397394 | 16.2316960 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396815 | 16.2313739 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395299 | 16.2311465 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393280 | 16.2310790 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391337 | 16.2311906 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390025 | 16.2314495 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389580 | 16.2320418 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 3 start |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380706 | 16.2367615 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 3 koniec |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378533 | 16.2373326 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378547 | 16.2376766 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379672 | 16.2379676 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381571 | 16.2381183 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383671 | 16.2380833 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385343 | 16.2378731 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386240 | 16.2374177 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: pas 4 start |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395113 | 16.2326980 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: pas 4 koniec |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395413 | 16.2324344 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395424 | 16.2319438 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394362 | 16.2316853 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392668 | 16.2315417 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390758 | 16.2315483 | 44.1 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389103 | 16.2317034 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388109 | 16.2319690 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: pas 5 start |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379236 | 16.2366886 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 5 koniec |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379072 | 16.2369027 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379917 | 16.2373304 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381586 | 16.2377919 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383275 | 16.2379221 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385142 | 16.2379074 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386746 | 16.2377513 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387711 | 16.2374905 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: pas 6 start |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396584 | 16.2327709 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 6 koniec |
| 68 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 69 | DO_CHANGE_SPEED | 0 | 17.97 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14 m/s nad ziemią = 17.97 m/s względem powietrza (wiatr 3.97 m/s z 102° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s)) |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396674 | 16.2327131 | 46.1 | 52.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397824 | 16.2317983 | 46.1 | 52.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397705 | 16.2314739 | 46.1 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396605 | 16.2312028 | 46.1 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394821 | 16.2310576 | 46.1 | 52.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392830 | 16.2310773 | 46.1 | 52.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391166 | 16.2312566 | 46.1 | 52.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390276 | 16.2315473 | 46.1 | 51.8 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 101.5 deg, 150 m przed D1 |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387602 | 16.2336890 | 46.1 | 50.7 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na namiot (cel z mission_input.yaml) |
| 79 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385673 | 16.2352333 | 46.1 | 49.9 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na człowiek (manekin) (cel z mission_input.yaml) |
| 81 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385123 | 16.2356736 | 46.1 | 49.6 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 83 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384271 | 16.2359572 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382679 | 16.2361373 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380750 | 16.2361684 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378973 | 16.2360425 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377797 | 16.2357915 | 46.6 | 50.0 | -3.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377520 | 16.2354791 | 46.4 | 50.0 | -3.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383211 | 16.2271551 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382953 | 16.2268503 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381837 | 16.2266022 | 43.1 | 50.0 | -6.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380132 | 16.2264702 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378246 | 16.2264862 | 43.4 | 50.0 | -6.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376633 | 16.2266463 | 43.6 | 50.0 | -6.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 96 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 98 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 99 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 950 m; wiatr 4.00 m/s z 102° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 412 m
- Przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 17.97 m/s względem powietrza, odstęp zwolnień 7.69 s, dojście Dubins LSL: łuki 4 m / 135 m, prosta 64 m
- DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 17.97 m/s względem powietrza, jeden przelot, trasa 490 m; wiatr 3.97 m/s z 102° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: mannequin -> tent: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.03 m/s, granica zakresu 12)
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 3.97 m/s z 102° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr
