# Misja v1: ogon zapasowy: zrzut na punkty zapasowe + lądowanie

Home (środek pasa): 52.2364593, 16.2331806, 89.27 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-69, ogon: 70-101.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2364593 | 16.2331806 | 89.3 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 15 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 106.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 15 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2353393 | 16.2395099 | 53.8 | 50.0 | +3.8 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2353337 | 16.2398225 | 54.0 | 50.0 | +4.0 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2354215 | 16.2401006 | 54.2 | 50.0 | +4.2 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2355808 | 16.2402751 | 54.1 | 50.0 | +4.1 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2357720 | 16.2403028 | 54.1 | 50.0 | +4.1 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2359477 | 16.2401767 | 54.0 | 50.0 | +4.0 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382502 | 16.2372239 | 52.8 | 50.0 | +2.8 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383297 | 16.2370855 | 52.7 | 50.0 | +2.7 | przelot do strefy | przelot do strefy: Dubins LSL (R=42.9 m) |
| 10 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383802 | 16.2369147 | 52.5 | 50.0 | +2.5 | przeszukiwanie | spirala: pas 0 start |
| 11 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392018 | 16.2325448 | 50.0 | 50.3 |  | przeszukiwanie | spirala: pas 0 koniec |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392902 | 16.2322974 | 50.0 | 50.5 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396071 | 16.2319377 | 50.0 | 51.0 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396866 | 16.2316201 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396517 | 16.2312818 | 48.5 | 50.0 | -1.5 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395128 | 16.2310240 | 48.6 | 50.0 | -1.4 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393114 | 16.2309237 | 49.0 | 50.0 | -1.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391077 | 16.2310109 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389626 | 16.2312595 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389195 | 16.2315953 | 50.0 | 50.5 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390587 | 16.2321824 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 1 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390470 | 16.2324683 | 50.0 | 50.2 |  | przeszukiwanie | spirala: pas 1 start |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382254 | 16.2368381 | 52.5 | 50.0 | +2.5 | przeszukiwanie | spirala: pas 1 koniec |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381548 | 16.2370525 | 52.6 | 50.0 | +2.6 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378944 | 16.2374291 | 52.8 | 50.0 | +2.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378367 | 16.2377394 | 52.9 | 50.0 | +2.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378819 | 16.2380552 | 53.2 | 50.0 | +3.2 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380178 | 16.2382921 | 53.5 | 50.0 | +3.5 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382082 | 16.2383868 | 53.7 | 50.0 | +3.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384021 | 16.2383141 | 53.8 | 50.0 | +3.8 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385479 | 16.2380934 | 53.7 | 50.0 | +3.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386066 | 16.2377835 | 53.4 | 50.0 | +3.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385198 | 16.2372337 | 52.9 | 50.0 | +2.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385350 | 16.2369912 | 52.6 | 50.0 | +2.6 | przeszukiwanie | spirala: pas 2 start |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393565 | 16.2326214 | 50.0 | 50.5 |  | przeszukiwanie | spirala: pas 2 koniec |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394082 | 16.2324479 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396142 | 16.2320362 | 50.0 | 51.0 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396337 | 16.2316986 | 48.8 | 50.0 | -1.2 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395424 | 16.2313939 | 48.7 | 50.0 | -1.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393671 | 16.2312109 | 49.0 | 50.0 | -1.0 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391590 | 16.2312032 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389789 | 16.2313731 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388792 | 16.2316708 | 50.0 | 50.4 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389090 | 16.2322002 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 3 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388922 | 16.2323917 | 50.0 | 50.1 |  | przeszukiwanie | spirala: pas 3 start |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380706 | 16.2367615 | 52.3 | 50.0 | +2.3 | przeszukiwanie | spirala: pas 3 koniec |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379104 | 16.2373007 | 52.7 | 50.0 | +2.7 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379418 | 16.2376460 | 53.0 | 50.0 | +3.0 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380816 | 16.2379106 | 53.2 | 50.0 | +3.2 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382866 | 16.2380125 | 53.4 | 50.0 | +3.4 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384933 | 16.2379201 | 53.5 | 50.0 | +3.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386377 | 16.2376621 | 53.3 | 50.0 | +3.3 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386898 | 16.2370678 | 52.7 | 50.0 | +2.7 | przeszukiwanie | spirala: pas 4 start |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395113 | 16.2326980 | 50.0 | 50.7 |  | przeszukiwanie | spirala: pas 4 koniec |
| 56 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395622 | 16.2322696 | 50.0 | 50.9 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 57 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394738 | 16.2319478 | 50.0 | 50.8 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392929 | 16.2317544 | 50.0 | 50.7 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390765 | 16.2317505 | 50.0 | 50.6 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388930 | 16.2319371 | 50.0 | 50.3 |  | przeszukiwanie | spirala: zakręt -> pas 5 |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387881 | 16.2323402 | 50.0 | 50.0 |  | przeszukiwanie | spirala: pas 5 start |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379666 | 16.2367100 | 52.2 | 50.0 | +2.2 | przeszukiwanie | spirala: pas 5 koniec |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379601 | 16.2370389 | 52.5 | 50.0 | +2.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380568 | 16.2373279 | 52.8 | 50.0 | +2.8 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385174 | 16.2375449 | 53.1 | 50.0 | +3.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 66 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386901 | 16.2373916 | 53.1 | 50.0 | +3.1 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 67 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387939 | 16.2371193 | 52.8 | 50.0 | +2.8 | przeszukiwanie | spirala: pas 6 start |
| 68 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396154 | 16.2327495 | 50.0 | 50.8 |  | przeszukiwanie | spirala: pas 6 koniec |
| 69 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 70 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14.0 m/s nad ziemią = 14.00 m/s względem powietrza |
| 71 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396992 | 16.2325102 | 51.0 | 52.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401144 | 16.2317690 | 51.0 | 52.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2402052 | 16.2314877 | 51.0 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2401996 | 16.2311700 | 51.0 | 53.1 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2400993 | 16.2308976 | 51.0 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2399298 | 16.2307401 | 51.0 | 53.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397348 | 16.2307381 | 51.0 | 52.9 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395641 | 16.2308920 | 51.0 | 52.5 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394616 | 16.2311624 | 51.0 | 52.2 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 107.0 deg, 150 m przed D1 |
| 80 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390688 | 16.2332522 | 51.0 | 50.8 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na człowiek (manekin) (punkt zapasowy) |
| 81 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387492 | 16.2349519 | 51.0 | 49.9 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na namiot (punkt zapasowy) |
| 83 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 84 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386685 | 16.2353816 | 51.0 | 49.6 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 85 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 86 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385726 | 16.2356414 | 51.5 | 50.0 | +1.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 87 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384132 | 16.2357977 | 51.7 | 50.0 | +1.7 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 88 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382275 | 16.2358141 | 51.5 | 50.0 | +1.5 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 89 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380587 | 16.2356867 | 51.6 | 50.0 | +1.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 90 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379462 | 16.2354453 | 51.6 | 50.0 | +1.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 91 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379163 | 16.2351462 | 51.3 | 50.0 | +1.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 92 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383222 | 16.2271372 | 48.1 | 50.0 | -1.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 93 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382918 | 16.2268366 | 48.1 | 50.0 | -1.9 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 94 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381781 | 16.2265946 | 48.2 | 50.0 | -1.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 95 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380078 | 16.2264685 | 48.4 | 50.0 | -1.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 96 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2378211 | 16.2264880 | 48.6 | 50.0 | -1.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 97 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376620 | 16.2266484 | 48.7 | 50.0 | -1.3 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 98 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 30.0 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 99 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 30.0 | 31.3 |  | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 100 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 30.0 | 31.3 |  | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 101 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | 0.0 | 0.1 |  | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 460 m; kurs startu narzucony: samolot stoi na pasie kursem 106.1 deg (kolejny lot na tym samym SITL)
- Przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, odstęp zwolnień 8.67 s, dojście Dubins RSL: łuki 19 m / 154 m, prosta 69 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
