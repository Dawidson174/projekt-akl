# Misja v1: ogon zapasowy: zrzut na punkty zapasowe + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-173, ogon: 174-229.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362461 | 16.2344430 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363096 | 16.2342569 | 45.4 | 50.0 | -4.6 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377939 | 16.2305854 | 44.2 | 50.0 | -5.8 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379267 | 16.2303293 | 44.1 | 50.0 | -5.9 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380928 | 16.2301314 | 43.9 | 50.0 | -6.1 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382829 | 16.2300029 | 43.8 | 50.0 | -6.2 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384862 | 16.2299510 | 43.7 | 50.0 | -6.3 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386913 | 16.2299787 | 43.7 | 50.0 | -6.3 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388866 | 16.2300843 | 43.9 | 50.0 | -6.1 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390612 | 16.2302620 | 43.9 | 50.0 | -6.1 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392050 | 16.2305017 | 43.8 | 50.0 | -6.2 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393101 | 16.2307899 | 43.8 | 50.0 | -6.2 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393706 | 16.2311104 | 43.9 | 50.0 | -6.2 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393829 | 16.2314450 | 43.9 | 50.0 | -6.2 | przelot do strefy | przelot do strefy: Dubins RSR (R=96.4 m) |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393465 | 16.2317750 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: pas 0 start |
| 18 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383342 | 16.2371596 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: pas 0 koniec |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382538 | 16.2374584 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381334 | 16.2377191 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379796 | 16.2379279 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378004 | 16.2380736 | 48.0 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373913 | 16.2382350 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371975 | 16.2384069 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370366 | 16.2386529 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369191 | 16.2389571 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368526 | 16.2392998 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368413 | 16.2396587 | 48.9 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368860 | 16.2400107 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369839 | 16.2403328 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371285 | 16.2406042 | 50.0 | 50.0 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373106 | 16.2408074 | 50.0 | 49.9 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375182 | 16.2409291 | 50.0 | 49.4 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377380 | 16.2409614 | 50.0 | 49.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379556 | 16.2409023 | 50.0 | 49.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381571 | 16.2407556 | 50.0 | 49.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383292 | 16.2405308 | 50.0 | 49.2 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384610 | 16.2402424 | 50.0 | 49.5 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385437 | 16.2399092 | 50.0 | 49.7 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385721 | 16.2395528 | 50.0 | 50.0 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385443 | 16.2391962 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383929 | 16.2386019 | 49.0 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383571 | 16.2383238 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383562 | 16.2380397 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383903 | 16.2377611 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: pas 1 start |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394026 | 16.2323764 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 1 koniec |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394769 | 16.2320948 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395868 | 16.2318459 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397270 | 16.2316416 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398911 | 16.2314913 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402767 | 16.2312949 | 42.8 | 50.0 | -7.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404595 | 16.2311080 | 42.6 | 50.0 | -7.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2406083 | 16.2308534 | 42.1 | 50.0 | -7.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2407138 | 16.2305468 | 41.7 | 50.0 | -8.3 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2407696 | 16.2302072 | 41.6 | 50.0 | -8.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2407722 | 16.2298557 | 41.8 | 50.0 | -8.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2407213 | 16.2295140 | 42.0 | 50.0 | -8.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2406202 | 16.2292034 | 42.0 | 50.0 | -8.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404752 | 16.2289432 | 42.1 | 50.0 | -7.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402951 | 16.2287493 | 42.3 | 50.0 | -7.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400913 | 16.2286340 | 42.6 | 50.0 | -7.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398762 | 16.2286043 | 42.8 | 50.0 | -7.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396633 | 16.2286620 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394658 | 16.2288036 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392959 | 16.2290204 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391641 | 16.2292988 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390787 | 16.2296216 | 43.6 | 50.0 | -6.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390448 | 16.2299688 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390647 | 16.2303188 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392103 | 16.2309880 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392289 | 16.2313451 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391917 | 16.2316984 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: pas 2 start |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381794 | 16.2370830 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: pas 2 koniec |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380889 | 16.2374092 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379509 | 16.2376879 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377744 | 16.2379011 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373651 | 16.2381707 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371874 | 16.2383868 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370492 | 16.2386693 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369595 | 16.2389997 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369243 | 16.2393564 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2369457 | 16.2397159 | 50.0 | 51.0 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370225 | 16.2400548 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371496 | 16.2403508 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373186 | 16.2405847 | 50.0 | 50.1 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375186 | 16.2407410 | 50.0 | 49.6 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377363 | 16.2408095 | 50.0 | 49.4 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379576 | 16.2407858 | 50.0 | 49.3 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381679 | 16.2406714 | 50.0 | 49.2 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383536 | 16.2404738 | 50.0 | 49.3 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385024 | 16.2402059 | 50.0 | 49.5 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386045 | 16.2398853 | 50.0 | 49.7 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386534 | 16.2395329 | 50.0 | 49.9 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386458 | 16.2391719 | 50.0 | 50.2 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385211 | 16.2385045 | 49.0 | 50.0 | -1.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385085 | 16.2381687 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 98 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385450 | 16.2378376 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: pas 3 start |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395574 | 16.2324530 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: pas 3 koniec |
| 100 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396397 | 16.2321487 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 101 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397635 | 16.2318842 | 43.6 | 50.0 | -6.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 102 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399219 | 16.2316742 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 103 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403002 | 16.2313759 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 104 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404650 | 16.2311480 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 105 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2405899 | 16.2308607 | 42.2 | 50.0 | -7.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 106 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2406674 | 16.2305321 | 41.7 | 50.0 | -8.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 107 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2406925 | 16.2301824 | 41.6 | 50.0 | -8.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 108 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2406638 | 16.2298334 | 41.9 | 50.0 | -8.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 109 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2405829 | 16.2295069 | 42.1 | 50.0 | -7.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 110 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404549 | 16.2292232 | 42.2 | 50.0 | -7.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 111 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402878 | 16.2289999 | 42.5 | 50.0 | -7.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 112 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400920 | 16.2288508 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 113 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398796 | 16.2287853 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 114 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396639 | 16.2288075 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 115 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394583 | 16.2289159 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 116 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392755 | 16.2291038 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 117 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391270 | 16.2293595 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 118 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390219 | 16.2296672 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 119 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389668 | 16.2300076 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 120 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389652 | 16.2303597 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 121 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390657 | 16.2310033 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 122 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390724 | 16.2313152 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 123 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390369 | 16.2316218 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 4 start |
| 124 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380246 | 16.2370064 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: pas 4 koniec |
| 125 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379500 | 16.2372889 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 126 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378396 | 16.2375384 | 47.7 | 50.0 | -2.3 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 127 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376986 | 16.2377430 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 128 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373420 | 16.2380756 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 129 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371851 | 16.2383314 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 130 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370732 | 16.2386439 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 131 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370137 | 16.2389924 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 132 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370106 | 16.2393541 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 133 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2370640 | 16.2397052 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 134 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371704 | 16.2400227 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 135 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373229 | 16.2402857 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 136 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375113 | 16.2404770 | 50.0 | 49.8 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 137 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377235 | 16.2405840 | 50.0 | 49.6 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 138 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379453 | 16.2405996 | 50.0 | 49.5 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 139 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381624 | 16.2405229 | 50.0 | 49.3 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 140 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383603 | 16.2403589 | 50.0 | 49.4 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 141 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385261 | 16.2401184 | 50.0 | 49.5 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 142 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386490 | 16.2398171 | 50.0 | 49.7 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 143 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387209 | 16.2394748 | 50.0 | 49.8 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 144 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387369 | 16.2391140 | 50.0 | 50.2 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 145 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386593 | 16.2384782 | 50.0 | 51.0 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 146 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386579 | 16.2381916 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 147 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386921 | 16.2379104 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: pas 5 start |
| 148 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397044 | 16.2325259 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: pas 5 koniec |
| 149 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397712 | 16.2322666 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 150 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398681 | 16.2320340 | 43.6 | 50.0 | -6.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 151 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399914 | 16.2318373 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 152 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403141 | 16.2314858 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 153 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404565 | 16.2312220 | 42.8 | 50.0 | -7.2 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 154 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2405544 | 16.2309091 | 42.3 | 50.0 | -7.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 155 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2406019 | 16.2305665 | 41.8 | 50.0 | -8.2 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 156 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2405960 | 16.2302154 | 41.7 | 50.0 | -8.3 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 157 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2405371 | 16.2298776 | 41.9 | 50.0 | -8.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 158 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2404288 | 16.2295739 | 42.3 | 50.0 | -7.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 159 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402779 | 16.2293231 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 160 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400936 | 16.2291408 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 161 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398874 | 16.2290382 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 162 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396720 | 16.2290218 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 163 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394608 | 16.2290924 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 164 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392668 | 16.2292458 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 165 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391021 | 16.2294724 | 43.6 | 50.0 | -6.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 166 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389768 | 16.2297582 | 43.7 | 50.0 | -6.3 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 167 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388987 | 16.2300856 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 168 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388727 | 16.2304342 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 169 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389257 | 16.2310376 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 170 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389222 | 16.2312960 | 44.4 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 171 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388898 | 16.2315491 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 6 start |
| 172 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378775 | 16.2369335 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: pas 6 koniec |
| 173 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 174 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378017 | 16.2372196 | 45.9 | 48.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 175 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376891 | 16.2374716 | 45.9 | 48.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 176 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375454 | 16.2376773 | 45.9 | 47.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 177 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363876 | 16.2389954 | 45.9 | 47.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 178 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362252 | 16.2392354 | 45.9 | 47.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 179 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2361050 | 16.2395340 | 45.9 | 47.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 180 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2360347 | 16.2398722 | 45.9 | 47.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 181 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2360187 | 16.2402284 | 45.9 | 46.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 182 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2360581 | 16.2405797 | 45.9 | 46.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 183 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2361503 | 16.2409036 | 45.9 | 46.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 184 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362895 | 16.2411795 | 45.9 | 46.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 185 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2364668 | 16.2413897 | 45.9 | 45.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 186 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2366708 | 16.2415207 | 45.9 | 45.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 187 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2368884 | 16.2415641 | 45.9 | 45.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 188 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371057 | 16.2415172 | 45.9 | 45.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 189 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373089 | 16.2413829 | 45.9 | 45.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 190 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374849 | 16.2411699 | 45.9 | 45.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 191 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376224 | 16.2408918 | 45.9 | 45.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL (R=96.4 m) |
| 192 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377127 | 16.2405664 | 45.9 | 45.5 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 287.1 deg, 315 m przed D1 |
| 193 | DO_CHANGE_SPEED | 0 | 19.91 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14 m/s nad ziemią = 19.91 m/s względem powietrza (wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem))) |
| 194 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385421 | 16.2361616 | 45.9 | 49.0 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na namiot (punkt zapasowy) |
| 195 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 196 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388604 | 16.2344711 | 45.9 | 50.3 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na człowiek (manekin) (punkt zapasowy) |
| 197 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 198 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389412 | 16.2340414 | 45.9 | 50.4 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 199 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 200 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389783 | 16.2336974 | 45.3 | 50.0 | -4.7 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 201 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389623 | 16.2333490 | 45.2 | 50.0 | -4.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 202 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388943 | 16.2330178 | 45.1 | 50.0 | -4.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 203 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387784 | 16.2327238 | 45.1 | 50.0 | -4.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 204 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386218 | 16.2324852 | 45.1 | 50.0 | -4.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 205 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384341 | 16.2323165 | 45.2 | 50.0 | -4.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 206 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382266 | 16.2322281 | 45.0 | 50.0 | -5.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 207 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380122 | 16.2322254 | 45.1 | 50.0 | -4.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 208 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378039 | 16.2323085 | 45.0 | 50.0 | -5.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 209 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376145 | 16.2324723 | 45.1 | 50.0 | -4.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 210 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374556 | 16.2327069 | 45.0 | 50.0 | -5.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 211 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373370 | 16.2329978 | 45.0 | 50.0 | -5.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 212 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372658 | 16.2333273 | 45.1 | 50.0 | -4.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 213 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2342707 | 16.2557217 | 57.6 | 50.0 | +7.6 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 214 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2342000 | 16.2560495 | 57.7 | 50.0 | +7.7 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 215 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2340822 | 16.2563392 | 57.6 | 50.0 | +7.6 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 216 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2339246 | 16.2565733 | 57.2 | 50.0 | +7.2 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 217 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2337366 | 16.2567376 | 57.0 | 50.0 | +7.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 218 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2335297 | 16.2568221 | 56.7 | 50.0 | +6.7 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 219 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2333164 | 16.2568217 | 56.5 | 50.0 | +6.5 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 220 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2331096 | 16.2567365 | 56.4 | 50.0 | +6.3 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 221 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2329218 | 16.2565716 | 56.1 | 50.0 | +6.1 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 222 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2327645 | 16.2563370 | 56.0 | 50.0 | +6.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 223 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2326471 | 16.2560469 | 56.0 | 50.0 | +6.0 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 224 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325767 | 16.2557190 | 55.9 | 50.0 | +5.9 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 225 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325577 | 16.2553729 | 55.8 | 50.0 | +5.8 | powrót nad pas | dolot do osi pasa: Dubins LSR |
| 226 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2325912 | 16.2550298 | 34.1 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 227 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2325912 | 16.2550298 | 34.1 | 28.4 | +4.1 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 228 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2329648 | 16.2529203 | 34.1 | 28.7 | +4.1 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 229 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2336758 | 16.2489061 | 4.1 | 0.0 | +4.1 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 286.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 107.0 deg, przelot 605 m; wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (106.1 deg) dałby najwyżej 1070 m
- Przelot zrzutowy: tent -> mannequin, kurs 287.1 deg, 14 m/s nad ziemią / 19.91 m/s względem powietrza, odstęp zwolnień 8.63 s, dojście Dubins RSL: łuki 64 m / 367 m, prosta 157 m
- DECYZJA przelot zrzutowy: tent -> mannequin, kurs 287.1 deg, 14 m/s nad ziemią / 19.91 m/s względem powietrza, jeden przelot, trasa 1054 m; wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)); odrzucone: mannequin -> tent: prędkość nad ziemią 14 -> 16.6 m/s (względem powietrza 12.05 m/s, granica zakresu 12)
- DECYZJA lądowanie: kurs 286.1 deg; wiatr 7.00 m/s z 326° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> lądowanie pod wiatr
