# Misja v2: zrzut na cele z mission_input.yaml + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-70, ogon: 71-101.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363184 | 16.2343421 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2365175 | 16.2341948 | 45.3 | 50.0 | -4.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2367339 | 16.2342478 | 45.2 | 50.0 | -4.8 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368976 | 16.2344842 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377508 | 16.2367130 | 47.3 | 50.0 | -2.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379131 | 16.2369483 | 47.3 | 50.0 | -2.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381277 | 16.2370032 | 47.4 | 50.0 | -2.6 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383264 | 16.2368601 | 47.4 | 50.0 | -2.6 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384460 | 16.2365647 | 47.0 | 50.0 | -3.0 | przeszukiwanie | spirala: pas 0 start |
| 12 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391360 | 16.2328948 | 44.9 | 50.0 | -5.1 | przeszukiwanie | spirala: pas 0 koniec |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392244 | 16.2326474 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395413 | 16.2322877 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396208 | 16.2319700 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395859 | 16.2316318 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394470 | 16.2313740 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392456 | 16.2312737 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390419 | 16.2313609 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388968 | 16.2316095 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388537 | 16.2319452 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389929 | 16.2325323 | 44.8 | 50.0 | -5.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389812 | 16.2328182 | 45.0 | 50.0 | -5.0 | przeszukiwanie | spirala: pas 1 start |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382912 | 16.2364882 | 47.0 | 50.0 | -3.0 | przeszukiwanie | spirala: pas 1 koniec |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382206 | 16.2367026 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379602 | 16.2370792 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379025 | 16.2373895 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379477 | 16.2377053 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380836 | 16.2379422 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382740 | 16.2380369 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384679 | 16.2379642 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386137 | 16.2377434 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386724 | 16.2374336 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385856 | 16.2368838 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386008 | 16.2366413 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 2 start |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392908 | 16.2329713 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: pas 2 koniec |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393424 | 16.2327978 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395484 | 16.2323862 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395679 | 16.2320486 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394766 | 16.2317438 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393014 | 16.2315609 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390933 | 16.2315532 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389131 | 16.2317230 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388135 | 16.2320208 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388433 | 16.2325502 | 44.9 | 50.0 | -5.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388264 | 16.2327416 | 45.0 | 50.0 | -5.0 | przeszukiwanie | spirala: pas 3 start |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381364 | 16.2364116 | 46.9 | 50.0 | -3.1 | przeszukiwanie | spirala: pas 3 koniec |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379762 | 16.2369507 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380076 | 16.2372961 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381474 | 16.2375607 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383524 | 16.2376626 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385591 | 16.2375702 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387035 | 16.2373122 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387556 | 16.2367179 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 4 start |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394455 | 16.2330479 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 4 koniec |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394964 | 16.2326195 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394080 | 16.2322977 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392271 | 16.2321044 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390107 | 16.2321004 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388272 | 16.2322871 | 44.8 | 50.0 | -5.2 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387223 | 16.2326901 | 45.1 | 50.0 | -4.8 | przeszukiwanie | spirala: pas 5 start |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380324 | 16.2363601 | 46.8 | 50.0 | -3.2 | przeszukiwanie | spirala: pas 5 koniec |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380259 | 16.2366890 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381226 | 16.2369780 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385832 | 16.2371950 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387559 | 16.2370417 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388597 | 16.2367694 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: pas 6 start |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395496 | 16.2330994 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 6 koniec |
| 70 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 71 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14.0 m/s nad ziemią = 14.00 m/s względem powietrza |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395633 | 16.2328349 | 45.5 | 51.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395086 | 16.2325848 | 45.5 | 51.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393953 | 16.2323940 | 45.5 | 51.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378902 | 16.2307563 | 45.5 | 51.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377114 | 16.2306532 | 45.5 | 51.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375240 | 16.2307016 | 45.5 | 51.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373736 | 16.2308898 | 45.5 | 51.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372965 | 16.2311721 | 45.5 | 51.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373115 | 16.2314800 | 45.5 | 51.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins LSL |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374149 | 16.2317390 | 45.5 | 50.8 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 42.7 deg, 150 m przed D1 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384007 | 16.2332216 | 45.5 | 50.0 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na namiot (cel z mission_input.yaml) |
| 83 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389495 | 16.2340469 | 45.5 | 50.0 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na człowiek (manekin) (cel z mission_input.yaml) |
| 85 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391522 | 16.2343518 | 45.5 | 49.8 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 87 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393315 | 16.2345039 | 45.5 | 50.0 | -4.5 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395335 | 16.2344870 | 45.2 | 50.0 | -4.8 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397023 | 16.2343059 | 45.0 | 50.0 | -5.0 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397916 | 16.2340104 | 44.4 | 50.0 | -5.6 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397767 | 16.2336819 | 44.3 | 50.0 | -5.7 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383015 | 16.2268767 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381943 | 16.2266169 | 43.1 | 50.0 | -6.9 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380233 | 16.2264737 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378312 | 16.2264830 | 43.4 | 50.0 | -6.6 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376657 | 16.2266423 | 43.6 | 50.0 | -6.4 | powrót nad pas | dolot do osi pasa: Dubins LSL |
| 98 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 100 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 101 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 376 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 999 m
- Przelot zrzutowy: tent -> mannequin, kurs 42.7 deg, odstęp zwolnień 5.94 s, dojście Dubins LSL: łuki 55 m / 128 m, prosta 201 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
