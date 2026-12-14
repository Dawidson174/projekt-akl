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
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392702 | 16.2323173 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393786 | 16.2321358 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396935 | 16.2318475 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398124 | 16.2315740 | 43.4 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398526 | 16.2312452 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398069 | 16.2309184 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396834 | 16.2306503 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395034 | 16.2304876 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392984 | 16.2304585 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391040 | 16.2305682 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389539 | 16.2307975 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388742 | 16.2311066 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388789 | 16.2314417 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390410 | 16.2319677 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390685 | 16.2322172 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390470 | 16.2324683 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: pas 1 start |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382254 | 16.2368381 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: pas 1 koniec |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381248 | 16.2371323 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377877 | 16.2375452 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376879 | 16.2378554 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376786 | 16.2382053 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377615 | 16.2385284 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379209 | 16.2387635 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381265 | 16.2388659 | 48.9 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383393 | 16.2388161 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385189 | 16.2386237 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386313 | 16.2383251 | 48.9 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386550 | 16.2379770 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385172 | 16.2373272 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385350 | 16.2369912 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: pas 2 start |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393565 | 16.2326214 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 2 koniec |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394389 | 16.2323631 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397217 | 16.2319410 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398011 | 16.2316334 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397970 | 16.2312998 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397101 | 16.2309976 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395553 | 16.2307790 | 43.4 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393594 | 16.2306815 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391561 | 16.2307221 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389804 | 16.2308936 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388625 | 16.2311666 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388229 | 16.2314940 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389127 | 16.2321019 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388922 | 16.2323917 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: pas 3 start |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380706 | 16.2367615 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 3 koniec |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380076 | 16.2369764 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377760 | 16.2374214 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377252 | 16.2377569 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377655 | 16.2380962 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378896 | 16.2383765 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380745 | 16.2385461 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382859 | 16.2385736 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384850 | 16.2384539 | 48.9 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386348 | 16.2382092 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387076 | 16.2378847 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386682 | 16.2373041 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386898 | 16.2370678 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: pas 4 start |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395113 | 16.2326980 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: pas 4 koniec |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395166 | 16.2323612 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394141 | 16.2320685 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390119 | 16.2318974 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388452 | 16.2320522 | 44.6 | 50.0 | -5.3 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387451 | 16.2323189 | 44.9 | 50.0 | -5.1 | przeszukiwanie | spirala: pas 5 start |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379236 | 16.2366886 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 5 koniec |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379169 | 16.2370155 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380121 | 16.2373035 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385579 | 16.2375672 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387322 | 16.2374143 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388369 | 16.2371406 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: pas 6 start |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396584 | 16.2327709 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 6 koniec |
| 86 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 87 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14.0 m/s nad ziemią = 14.00 m/s względem powietrza |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397259 | 16.2325627 | 45.9 | 52.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401308 | 16.2317379 | 45.9 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402094 | 16.2314533 | 45.9 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401942 | 16.2311422 | 45.9 | 53.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400888 | 16.2308815 | 45.9 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399194 | 16.2307358 | 45.9 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397278 | 16.2307411 | 45.9 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395615 | 16.2308960 | 45.9 | 52.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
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
- Przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, odstęp zwolnień 8.67 s, dojście Dubins RSL: łuki 16 m / 151 m, prosta 72 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
