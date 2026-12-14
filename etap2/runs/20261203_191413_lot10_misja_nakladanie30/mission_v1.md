# Misja v1: ogon zapasowy: zrzut na punkty zapasowe + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-86, ogon: 87-118.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362918 | 16.2343835 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2364461 | 16.2342225 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2366286 | 16.2341959 | 45.1 | 50.0 | -4.9 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2367980 | 16.2343096 | 45.3 | 50.0 | -4.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369160 | 16.2345379 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376667 | 16.2370092 | 47.5 | 50.0 | -2.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377836 | 16.2372363 | 47.6 | 50.0 | -2.4 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379515 | 16.2373506 | 47.6 | 50.0 | -2.4 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381330 | 16.2373266 | 47.7 | 50.0 | -2.3 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382873 | 16.2371696 | 47.6 | 50.0 | -2.4 | przelot do strefy | przelot do strefy: Dubins RSL (R=42.9 m) |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383802 | 16.2369147 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: pas 0 start |
| 14 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392018 | 16.2325448 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: pas 0 koniec |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392924 | 16.2322937 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396159 | 16.2319370 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396981 | 16.2316188 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396645 | 16.2312780 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395253 | 16.2310177 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393226 | 16.2309167 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391178 | 16.2310057 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389729 | 16.2312576 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389318 | 16.2315963 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390775 | 16.2321869 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390663 | 16.2324778 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: pas 1 start |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382448 | 16.2368477 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: pas 1 koniec |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381696 | 16.2370709 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378945 | 16.2374446 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378313 | 16.2377572 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378739 | 16.2380790 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380107 | 16.2383213 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382039 | 16.2384175 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384005 | 16.2383411 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385462 | 16.2381131 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386011 | 16.2377963 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385012 | 16.2372356 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385157 | 16.2369817 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: pas 2 start |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393372 | 16.2326118 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 2 koniec |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393962 | 16.2324217 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396284 | 16.2320073 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396570 | 16.2316615 | 43.6 | 50.0 | -6.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395679 | 16.2313443 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393885 | 16.2311536 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391743 | 16.2311486 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389916 | 16.2313306 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388968 | 16.2316435 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389474 | 16.2321990 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389309 | 16.2324108 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: pas 3 start |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381093 | 16.2367806 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 3 koniec |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378997 | 16.2373299 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378932 | 16.2376541 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379869 | 16.2379402 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381559 | 16.2381118 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383549 | 16.2381231 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385308 | 16.2379710 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386365 | 16.2376962 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386511 | 16.2370487 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: pas 4 start |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394726 | 16.2326788 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: pas 4 koniec |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395822 | 16.2322049 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395393 | 16.2318834 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394025 | 16.2316414 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392093 | 16.2315454 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390129 | 16.2316218 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388672 | 16.2318497 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387954 | 16.2323438 | 44.9 | 50.0 | -5.2 | przeszukiwanie | spirala: pas 5 start |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379739 | 16.2367136 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 5 koniec |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379676 | 16.2370433 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380648 | 16.2373327 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385109 | 16.2375409 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386831 | 16.2373874 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387865 | 16.2371157 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: pas 6 start |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396081 | 16.2327458 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 6 koniec |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396145 | 16.2324166 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 7 |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395176 | 16.2321275 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 7 |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390643 | 16.2319147 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 7 |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388917 | 16.2320681 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: zakręt -> pas 7 |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387881 | 16.2323402 | 44.9 | 50.0 | -5.1 | przeszukiwanie | spirala: pas 7 start |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379666 | 16.2367100 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 7 koniec |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379601 | 16.2370389 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 8 |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380568 | 16.2373279 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 8 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385174 | 16.2375449 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 8 |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386901 | 16.2373916 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 8 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387939 | 16.2371193 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: pas 8 start |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396154 | 16.2327495 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 8 koniec |
| 86 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 87 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14.0 m/s nad ziemią = 14.00 m/s względem powietrza |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396992 | 16.2325102 | 45.9 | 52.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401144 | 16.2317690 | 45.9 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402052 | 16.2314877 | 45.9 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401996 | 16.2311700 | 45.9 | 53.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400993 | 16.2308976 | 45.9 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399298 | 16.2307401 | 45.9 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397348 | 16.2307381 | 45.9 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395641 | 16.2308920 | 45.9 | 52.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394616 | 16.2311624 | 45.9 | 52.2 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 107.0 deg, 150 m przed D1 |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390688 | 16.2332522 | 45.9 | 50.8 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na człowiek (manekin) (punkt zapasowy) |
| 98 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387492 | 16.2349519 | 45.9 | 49.9 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na namiot (punkt zapasowy) |
| 100 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 101 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386685 | 16.2353816 | 45.9 | 49.6 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 102 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 103 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385726 | 16.2356414 | 46.4 | 50.0 | -3.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 104 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384132 | 16.2357977 | 46.5 | 50.0 | -3.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 105 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382275 | 16.2358141 | 46.4 | 50.0 | -3.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 106 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380587 | 16.2356867 | 46.5 | 50.0 | -3.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 107 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379462 | 16.2354453 | 46.5 | 50.0 | -3.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 108 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379163 | 16.2351462 | 46.2 | 50.0 | -3.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 109 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383222 | 16.2271372 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 110 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382918 | 16.2268366 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 111 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381781 | 16.2265946 | 43.1 | 50.0 | -6.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 112 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380078 | 16.2264685 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 113 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378211 | 16.2264880 | 43.4 | 50.0 | -6.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 114 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376620 | 16.2266484 | 43.6 | 50.0 | -6.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 115 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 116 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 117 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 118 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 394 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 974 m
- Przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, odstęp zwolnień 8.67 s, dojście Dubins RSL: łuki 19 m / 154 m, prosta 69 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
