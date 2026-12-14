# Misja v1: ogon zapasowy: zrzut na punkty zapasowe + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-122, ogon: 123-165.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362591 | 16.2344166 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363484 | 16.2342194 | 45.4 | 50.0 | -4.6 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382398 | 16.2309411 | 44.2 | 50.0 | -5.8 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384092 | 16.2307318 | 44.0 | 50.0 | -6.0 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386115 | 16.2306251 | 44.1 | 50.0 | -5.9 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388241 | 16.2306329 | 44.2 | 50.0 | -5.8 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390233 | 16.2307542 | 44.1 | 50.0 | -5.9 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391868 | 16.2309756 | 43.9 | 50.0 | -6.1 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392965 | 16.2312724 | 43.9 | 50.0 | -6.1 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393401 | 16.2316114 | 44.0 | 50.0 | -6.0 | przelot do strefy | przelot do strefy: Dubins RSR (R=70.9 m) |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393126 | 16.2319549 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 0 start |
| 14 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383539 | 16.2370546 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: pas 0 koniec |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382754 | 16.2373248 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381529 | 16.2375474 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379965 | 16.2377038 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376142 | 16.2378790 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374406 | 16.2380820 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373180 | 16.2383671 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372602 | 16.2387023 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372738 | 16.2390497 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373571 | 16.2393702 | 49.0 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375009 | 16.2396278 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376889 | 16.2397933 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379000 | 16.2398482 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381103 | 16.2397863 | 50.0 | 50.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382962 | 16.2396145 | 50.0 | 50.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384367 | 16.2393522 | 50.0 | 50.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385160 | 16.2390289 | 50.0 | 50.5 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385252 | 16.2386811 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384101 | 16.2381006 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383968 | 16.2378394 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384241 | 16.2375811 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: pas 1 start |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393829 | 16.2324814 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 1 koniec |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394848 | 16.2321574 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396492 | 16.2319108 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400609 | 16.2316344 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402246 | 16.2313907 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403271 | 16.2310703 | 42.6 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403559 | 16.2307120 | 42.4 | 50.0 | -7.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403075 | 16.2303594 | 42.1 | 50.0 | -7.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401878 | 16.2300553 | 42.0 | 50.0 | -8.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400113 | 16.2298364 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397995 | 16.2297295 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395780 | 16.2297474 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393736 | 16.2298880 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392113 | 16.2301342 | 43.6 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391107 | 16.2304562 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390840 | 16.2308148 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391848 | 16.2315191 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391579 | 16.2318784 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 2 start |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381991 | 16.2369780 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: pas 2 koniec |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381098 | 16.2372740 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379680 | 16.2375093 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375984 | 16.2378228 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374526 | 16.2380786 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373672 | 16.2383987 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373519 | 16.2387468 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374082 | 16.2390835 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375299 | 16.2393706 | 48.9 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377033 | 16.2395758 | 50.0 | 50.7 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379085 | 16.2396757 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381226 | 16.2396591 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383211 | 16.2395277 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384816 | 16.2392966 | 50.0 | 50.2 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385859 | 16.2389918 | 50.0 | 50.5 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386223 | 16.2386479 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385511 | 16.2379817 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385789 | 16.2376577 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: pas 3 start |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395376 | 16.2325580 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 3 koniec |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396143 | 16.2322922 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397336 | 16.2320721 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400694 | 16.2317124 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401990 | 16.2314195 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402591 | 16.2310719 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402425 | 16.2307118 | 42.6 | 50.0 | -7.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401510 | 16.2303829 | 42.5 | 50.0 | -7.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399958 | 16.2301250 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397958 | 16.2299693 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395752 | 16.2299348 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393606 | 16.2300256 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391782 | 16.2302307 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390499 | 16.2305253 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389915 | 16.2308736 | 44.1 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390309 | 16.2315184 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390031 | 16.2318018 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 4 start |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380443 | 16.2369015 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 4 koniec |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379800 | 16.2371353 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378825 | 16.2373364 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375951 | 16.2377145 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374863 | 16.2380113 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374435 | 16.2383498 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374714 | 16.2386925 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375668 | 16.2390012 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377192 | 16.2392417 | 50.0 | 51.0 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 98 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379117 | 16.2393873 | 50.0 | 50.7 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381228 | 16.2394218 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 100 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383292 | 16.2393413 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 101 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385079 | 16.2391548 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 102 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386390 | 16.2388831 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 103 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387081 | 16.2385562 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 104 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386993 | 16.2379687 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 105 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387260 | 16.2377304 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: pas 5 start |
| 106 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396847 | 16.2326309 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: pas 5 koniec |
| 107 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397704 | 16.2323434 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 108 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400532 | 16.2318511 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 109 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401381 | 16.2315245 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 110 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401504 | 16.2311705 | 42.8 | 50.0 | -7.2 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 111 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400889 | 16.2308303 | 42.6 | 50.0 | -7.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 112 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399606 | 16.2305438 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 113 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397805 | 16.2303445 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 114 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395698 | 16.2302556 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 115 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393529 | 16.2302876 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 116 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391554 | 16.2304366 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 117 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390002 | 16.2306854 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 118 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389056 | 16.2310047 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 119 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388796 | 16.2315452 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 120 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388560 | 16.2317290 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 6 start |
| 121 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378973 | 16.2368285 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 6 koniec |
| 122 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 123 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378316 | 16.2370663 | 45.9 | 48.4 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 124 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377315 | 16.2372698 | 45.9 | 48.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 125 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2367806 | 16.2387704 | 45.9 | 47.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 126 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2366559 | 16.2390457 | 45.9 | 47.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 127 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2365931 | 16.2393722 | 45.9 | 47.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 128 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2365988 | 16.2397142 | 45.9 | 47.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 129 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2366725 | 16.2400346 | 45.9 | 46.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 130 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368063 | 16.2402984 | 45.9 | 46.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 131 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369855 | 16.2404771 | 45.9 | 46.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 132 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371906 | 16.2405510 | 45.9 | 46.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 133 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373993 | 16.2405122 | 45.9 | 45.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 134 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375889 | 16.2403649 | 45.9 | 45.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 135 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377387 | 16.2401251 | 45.9 | 45.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=70.9 m) |
| 136 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378325 | 16.2398190 | 45.9 | 46.2 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 287.0 deg, 262 m przed D1 |
| 137 | DO_CHANGE_SPEED | 0 | 17.99 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14 m/s nad ziemią = 17.99 m/s względem powietrza (wiatr 4.00 m/s z 282° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem))) |
| 138 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385191 | 16.2361673 | 45.9 | 49.0 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na namiot (punkt zapasowy) |
| 139 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 140 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388369 | 16.2344769 | 45.9 | 50.3 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na człowiek (manekin) (punkt zapasowy) |
| 141 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 142 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389176 | 16.2340471 | 45.9 | 50.5 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 143 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 144 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389446 | 16.2336874 | 45.4 | 50.0 | -4.6 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 145 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388940 | 16.2333345 | 45.2 | 50.0 | -4.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 146 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387719 | 16.2330316 | 45.3 | 50.0 | -4.7 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 147 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385933 | 16.2328156 | 45.4 | 50.0 | -4.6 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 148 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383799 | 16.2327128 | 45.4 | 50.0 | -4.6 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 149 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381579 | 16.2327359 | 45.3 | 50.0 | -4.7 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 150 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379543 | 16.2328819 | 45.3 | 50.0 | -4.7 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 151 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377940 | 16.2331332 | 45.2 | 50.0 | -4.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 152 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376965 | 16.2334589 | 45.2 | 50.0 | -4.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 153 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2338152 | 16.2556021 | 56.9 | 50.0 | +6.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 154 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2337184 | 16.2559262 | 56.8 | 50.0 | +6.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 155 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2335593 | 16.2561768 | 56.6 | 50.0 | +6.6 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 156 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2333571 | 16.2563235 | 56.5 | 50.0 | +6.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 157 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2331363 | 16.2563486 | 56.3 | 50.0 | +6.3 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 158 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2329236 | 16.2562492 | 56.1 | 50.0 | +6.1 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 159 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2327446 | 16.2560371 | 56.0 | 50.0 | +6.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 160 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2326210 | 16.2557381 | 55.9 | 50.0 | +5.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 161 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325677 | 16.2553882 | 55.8 | 50.0 | +5.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 162 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2325912 | 16.2550298 | 34.1 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 163 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325912 | 16.2550298 | 34.1 | 28.4 | +4.1 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 164 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2329648 | 16.2529203 | 34.1 | 28.7 | +4.1 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 165 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2336758 | 16.2489061 | 4.1 | 0.0 | +4.1 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 286.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 107.0 deg, przelot 531 m; wiatr 4.00 m/s z 282° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 1010 m
- Przelot zrzutowy: tent -> mannequin, kurs 287.0 deg, 14 m/s nad ziemią / 17.99 m/s względem powietrza, odstęp zwolnień 8.63 s, dojście Dubins RSL: łuki 36 m / 258 m, prosta 147 m
- DECYZJA przelot zrzutowy: tent -> mannequin, kurs 287.0 deg, 14 m/s nad ziemią / 17.99 m/s względem powietrza, jeden przelot, trasa 854 m; wiatr 4.00 m/s z 282° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)); odrzucone: mannequin -> tent: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.02 m/s, granica zakresu 12)
- DECYZJA lądowanie: kurs 286.1 deg; wiatr 4.00 m/s z 282° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> lądowanie pod wiatr
