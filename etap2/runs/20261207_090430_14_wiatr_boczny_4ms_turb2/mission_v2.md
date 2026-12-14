# Misja v2: zrzut na cele z mission_input.yaml + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-122, ogon: 123-168.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 106.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2339601 | 16.2473006 | 53.1 | 50.0 | +3.1 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2339359 | 16.2476392 | 53.3 | 50.0 | +3.3 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2339804 | 16.2479722 | 53.5 | 50.0 | +3.5 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2340888 | 16.2482637 | 53.7 | 50.0 | +3.7 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2342494 | 16.2484823 | 53.7 | 50.0 | +3.7 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2344448 | 16.2486042 | 53.9 | 50.0 | +3.9 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2346540 | 16.2486164 | 54.0 | 50.0 | +4.0 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2348542 | 16.2485176 | 54.1 | 50.0 | +4.1 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350240 | 16.2483183 | 54.1 | 50.0 | +4.1 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2351449 | 16.2480401 | 54.1 | 50.0 | +4.1 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382336 | 16.2376529 | 47.9 | 50.0 | -2.1 | przelot do strefy | przelot do strefy: Dubins LSL (R=70.9 m) |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382693 | 16.2375045 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: pas 0 start |
| 14 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392281 | 16.2324049 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 0 koniec |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393065 | 16.2321346 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394290 | 16.2319121 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395854 | 16.2317557 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399678 | 16.2315804 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401414 | 16.2313773 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402639 | 16.2310922 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403217 | 16.2307570 | 42.5 | 50.0 | -7.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403081 | 16.2304095 | 42.1 | 50.0 | -7.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402247 | 16.2300890 | 41.8 | 50.0 | -8.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400809 | 16.2298315 | 42.6 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398929 | 16.2296660 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396818 | 16.2296111 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394715 | 16.2296731 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392857 | 16.2298449 | 43.4 | 50.0 | -6.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391452 | 16.2301073 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390659 | 16.2304305 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390567 | 16.2307783 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391718 | 16.2313589 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391852 | 16.2316201 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391579 | 16.2318784 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 1 start |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381991 | 16.2369780 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: pas 1 koniec |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380972 | 16.2373020 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379328 | 16.2375487 | 47.8 | 50.0 | -2.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375211 | 16.2378250 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373573 | 16.2380686 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372548 | 16.2383890 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372260 | 16.2387472 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372744 | 16.2390998 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373940 | 16.2394040 | 49.0 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375705 | 16.2396228 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377823 | 16.2397298 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380039 | 16.2397120 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382082 | 16.2395714 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383705 | 16.2393253 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384712 | 16.2390033 | 50.0 | 50.5 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384979 | 16.2386447 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 2 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383971 | 16.2379403 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384241 | 16.2375811 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: pas 2 start |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393829 | 16.2324814 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 2 koniec |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394722 | 16.2321854 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396140 | 16.2319501 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399836 | 16.2316365 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401293 | 16.2313807 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402147 | 16.2310606 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402300 | 16.2307125 | 42.6 | 50.0 | -7.4 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401737 | 16.2303758 | 42.4 | 50.0 | -7.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400519 | 16.2300886 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398786 | 16.2298835 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396733 | 16.2297836 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394593 | 16.2298003 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392608 | 16.2299317 | 43.5 | 50.0 | -6.5 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391003 | 16.2301629 | 43.8 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389959 | 16.2304677 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 69 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389596 | 16.2308116 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390309 | 16.2314777 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390031 | 16.2318018 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 3 start |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380443 | 16.2369015 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 3 koniec |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379677 | 16.2371672 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378483 | 16.2373874 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375125 | 16.2377470 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373829 | 16.2380399 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373228 | 16.2383874 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373394 | 16.2387475 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374309 | 16.2390764 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375860 | 16.2393343 | 48.9 | 50.0 | -1.1 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377860 | 16.2394900 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 4 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380067 | 16.2395246 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 4 |
| 83 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382213 | 16.2394338 | 50.0 | 50.5 |  | przeszukiwanie | spirala: zakręt -> pas 4 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384037 | 16.2392287 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 4 |
| 85 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385319 | 16.2389342 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 4 |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385904 | 16.2385859 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 4 |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385511 | 16.2379411 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385789 | 16.2376577 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: pas 4 start |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395376 | 16.2325580 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: pas 4 koniec |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396019 | 16.2323241 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396995 | 16.2321230 | 43.9 | 50.0 | -6.2 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399869 | 16.2317449 | 43.2 | 50.0 | -6.8 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400956 | 16.2314481 | 43.0 | 50.0 | -7.0 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401384 | 16.2311095 | 42.8 | 50.0 | -7.2 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401105 | 16.2307668 | 42.6 | 50.0 | -7.4 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400151 | 16.2304581 | 42.7 | 50.0 | -7.3 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398627 | 16.2302176 | 42.9 | 50.0 | -7.1 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 98 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396702 | 16.2300721 | 43.1 | 50.0 | -6.9 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394590 | 16.2300376 | 43.3 | 50.0 | -6.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 100 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392527 | 16.2301181 | 43.6 | 50.0 | -6.4 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 101 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390740 | 16.2303046 | 43.9 | 50.0 | -6.1 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 102 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389429 | 16.2305764 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 103 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388739 | 16.2309033 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 104 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388826 | 16.2314908 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 105 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388560 | 16.2317290 | 44.5 | 50.0 | -5.5 | przeszukiwanie | spirala: pas 5 start |
| 106 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378973 | 16.2368285 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 5 koniec |
| 107 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378116 | 16.2371161 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 108 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375288 | 16.2376083 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 109 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374439 | 16.2379348 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 110 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374315 | 16.2382889 | 48.2 | 50.0 | -1.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 111 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2374930 | 16.2386290 | 48.4 | 50.0 | -1.6 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 112 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376213 | 16.2389155 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 113 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378014 | 16.2391149 | 49.0 | 50.0 | -1.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 114 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380121 | 16.2392038 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 6 |
| 115 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382289 | 16.2391719 | 50.0 | 50.7 |  | przeszukiwanie | spirala: zakręt -> pas 6 |
| 116 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384265 | 16.2390228 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 6 |
| 117 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385817 | 16.2387741 | 50.0 | 50.7 |  | przeszukiwanie | spirala: zakręt -> pas 6 |
| 118 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386763 | 16.2384547 | 50.0 | 51.0 |  | przeszukiwanie | spirala: zakręt -> pas 6 |
| 119 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387023 | 16.2379143 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 120 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387260 | 16.2377304 | 48.3 | 50.0 | -1.7 | przeszukiwanie | spirala: pas 6 start |
| 121 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396847 | 16.2326309 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: pas 6 koniec |
| 122 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 123 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397559 | 16.2323780 | 46.1 | 52.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 124 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398653 | 16.2321644 | 46.1 | 52.4 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 125 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401723 | 16.2318025 | 46.1 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 126 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402911 | 16.2315240 | 46.1 | 53.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 127 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403493 | 16.2311984 | 46.1 | 53.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 128 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2403408 | 16.2308596 | 46.1 | 53.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 129 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402666 | 16.2305428 | 46.1 | 53.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 130 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401342 | 16.2302809 | 46.1 | 53.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 131 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399577 | 16.2301013 | 46.1 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 132 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397551 | 16.2300226 | 46.1 | 53.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 133 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395478 | 16.2300531 | 46.1 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 134 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393572 | 16.2301894 | 46.1 | 52.6 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 135 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392031 | 16.2304175 | 46.1 | 52.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 136 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391017 | 16.2307137 | 46.1 | 52.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RLR (R=71.8 m) |
| 137 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390506 | 16.2312319 | 46.1 | 52.0 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 101.5 deg, 169 m przed D1 |
| 138 | DO_CHANGE_SPEED | 0 | 14.69 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14 m/s nad ziemią = 14.69 m/s względem powietrza (wiatr 4.12 m/s z 190° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.06 m/s)) |
| 139 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387492 | 16.2336505 | 46.1 | 50.7 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na namiot (cel z mission_input.yaml) |
| 140 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 141 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385566 | 16.2351955 | 46.1 | 49.9 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na człowiek (manekin) (cel z mission_input.yaml) |
| 142 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 143 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385017 | 16.2356359 | 46.1 | 49.7 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 144 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 145 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384271 | 16.2359551 | 46.7 | 50.0 | -3.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 146 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382937 | 16.2362185 | 46.8 | 50.0 | -3.2 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 147 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381156 | 16.2363983 | 46.9 | 50.0 | -3.1 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 148 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379114 | 16.2364757 | 47.0 | 50.0 | -3.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 149 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377028 | 16.2364424 | 47.0 | 50.0 | -3.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 150 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375117 | 16.2363020 | 46.8 | 50.0 | -3.2 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 151 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2373583 | 16.2360692 | 46.5 | 50.0 | -3.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 152 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372588 | 16.2357686 | 46.3 | 50.0 | -3.7 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 153 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372238 | 16.2354320 | 46.1 | 50.0 | -3.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 154 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2372568 | 16.2350948 | 45.9 | 50.0 | -4.1 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 155 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388007 | 16.2275348 | 42.7 | 50.0 | -7.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 156 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388337 | 16.2272060 | 42.6 | 50.0 | -7.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 157 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388019 | 16.2268769 | 42.6 | 50.0 | -7.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 158 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387085 | 16.2265806 | 42.7 | 50.0 | -7.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 159 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385628 | 16.2263468 | 42.9 | 50.0 | -7.1 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 160 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383795 | 16.2261989 | 43.0 | 50.0 | -7.0 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 161 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381771 | 16.2261519 | 43.1 | 50.0 | -6.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 162 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379757 | 16.2262104 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 163 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2377957 | 16.2263686 | 43.4 | 50.0 | -6.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 164 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376552 | 16.2266105 | 43.5 | 50.0 | -6.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 165 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 166 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 167 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 168 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 1010 m; wiatr 4.00 m/s z 192° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 531 m
- Przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 14.69 m/s względem powietrza, odstęp zwolnień 7.69 s, dojście Dubins RLR (pętla/zawrót): 372 m
- DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 14.69 m/s względem powietrza, jeden przelot, trasa 679 m; wiatr 4.12 m/s z 190° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.06 m/s); odrzucone: mannequin -> tent: dłuższa trasa (1196 m)
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 4.12 m/s z 190° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.06 m/s) >= 3.0 m/s -> lądowanie pod wiatr
