# Misja v1: ogon zapasowy: zrzut na punkty zapasowe + lądowanie

Home (środek pasa): 52.2350805, 16.2409717, 94.40 m n.p.m. Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. Prefiks (identyczny we wszystkich wersjach): elementy 0-56, ogon: 57-83.

| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2350805 | 16.2409717 | 94.4 | 0.0 |  | home | home = środek geometryczny pasa (wysokość MSL z NMT) |
| 1 | NAV_TAKEOFF | 12 | 0 | 0 | 0 | 0.0000000 | 0.0000000 | 25.0 |  |  | start | start z pasa kursem 286.1 deg (kurs z ustawienia samolotu w SITL), pochylenie min. 12 deg, do 25 m |
| 2 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2362006 | 16.2346424 | 45.6 | 50.0 | -4.4 | wznoszenie | punkt wznoszenia na przedłużeniu osi pasa, 450 m od środka pasa - bez skrętu na małej wysokości |
| 3 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2363320 | 16.2343557 | 45.5 | 50.0 | -4.5 | przelot do strefy | przelot do strefy: Dubins RSL (R=34.6 m) |
| 4 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2365470 | 16.2342819 | 45.3 | 50.0 | -4.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=34.6 m) |
| 5 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2367383 | 16.2344578 | 45.3 | 50.0 | -4.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=34.6 m) |
| 6 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379098 | 16.2367413 | 47.2 | 50.0 | -2.8 | przelot do strefy | przelot do strefy: Dubins RSL (R=34.6 m) |
| 7 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380994 | 16.2369168 | 47.3 | 50.0 | -2.7 | przelot do strefy | przelot do strefy: Dubins RSL (R=34.6 m) |
| 8 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383131 | 16.2368464 | 47.4 | 50.0 | -2.6 | przelot do strefy | przelot do strefy: Dubins RSL (R=34.6 m) |
| 9 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2384460 | 16.2365647 | 47.0 | 50.0 | -3.0 | przeszukiwanie | spirala: pas 0 start |
| 10 | DO_SET_CAM_TRIGG_DIST | 14.4 | 0 | 1 | 0 |  |  |  |  |  | przeszukiwanie | włącz wyzwalanie kamery co 14.4 m (0.97 Hz przy 14.0 m/s) |
| 11 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391360 | 16.2328948 | 44.9 | 50.0 | -5.1 | przeszukiwanie | spirala: pas 0 koniec |
| 12 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392040 | 16.2327009 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 13 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394754 | 16.2323391 | 44.1 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 14 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395035 | 16.2319933 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 15 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393877 | 16.2316997 | 44.0 | 50.0 | -6.0 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 16 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2391828 | 16.2315978 | 44.1 | 50.0 | -5.9 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 17 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389860 | 16.2317356 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 18 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388906 | 16.2320480 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 19 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389914 | 16.2325952 | 44.8 | 50.0 | -5.2 | przeszukiwanie | spirala: zakręt -> pas 1 |
| 20 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389812 | 16.2328182 | 45.0 | 50.0 | -5.0 | przeszukiwanie | spirala: pas 1 start |
| 21 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382912 | 16.2364882 | 47.0 | 50.0 | -3.0 | przeszukiwanie | spirala: pas 1 koniec |
| 22 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380360 | 16.2370196 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 23 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380305 | 16.2373435 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 24 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381467 | 16.2376066 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 25 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383369 | 16.2377013 | 48.0 | 50.0 | -2.0 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 26 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385235 | 16.2375888 | 48.1 | 50.0 | -1.9 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 27 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386301 | 16.2373151 | 47.9 | 50.0 | -2.1 | przeszukiwanie | spirala: zakręt -> pas 2 |
| 28 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386008 | 16.2366413 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: pas 2 start |
| 29 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392908 | 16.2329713 | 44.6 | 50.0 | -5.4 | przeszukiwanie | spirala: pas 2 koniec |
| 30 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394513 | 16.2324591 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 31 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393993 | 16.2321311 | 44.2 | 50.0 | -5.8 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 32 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392322 | 16.2319297 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 33 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2390245 | 16.2319448 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 34 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388690 | 16.2321697 | 44.6 | 50.0 | -5.3 | przeszukiwanie | spirala: zakręt -> pas 3 |
| 35 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388264 | 16.2327416 | 45.0 | 50.0 | -5.0 | przeszukiwanie | spirala: pas 3 start |
| 36 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381364 | 16.2364116 | 46.9 | 50.0 | -3.1 | przeszukiwanie | spirala: pas 3 koniec |
| 37 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381322 | 16.2366837 | 47.1 | 50.0 | -2.9 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 38 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2382150 | 16.2369201 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 39 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385401 | 16.2370583 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 40 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386747 | 16.2369332 | 47.4 | 50.0 | -2.6 | przeszukiwanie | spirala: zakręt -> pas 4 |
| 41 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387556 | 16.2367179 | 47.2 | 50.0 | -2.8 | przeszukiwanie | spirala: pas 4 start |
| 42 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394455 | 16.2330479 | 44.4 | 50.0 | -5.6 | przeszukiwanie | spirala: pas 4 koniec |
| 43 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2394509 | 16.2327836 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 44 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393739 | 16.2325509 | 44.4 | 50.0 | -5.7 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 45 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2389473 | 16.2323457 | 44.7 | 50.0 | -5.3 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 46 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388067 | 16.2324692 | 44.9 | 50.0 | -5.1 | przeszukiwanie | spirala: zakręt -> pas 5 |
| 47 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387223 | 16.2326901 | 45.1 | 50.0 | -4.8 | przeszukiwanie | spirala: pas 5 start |
| 48 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380324 | 16.2363601 | 46.8 | 50.0 | -3.2 | przeszukiwanie | spirala: pas 5 koniec |
| 49 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380269 | 16.2366236 | 47.0 | 50.0 | -3.0 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 50 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381034 | 16.2368560 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 51 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383574 | 16.2370505 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 52 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386337 | 16.2371142 | 47.6 | 50.0 | -2.4 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 53 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2387749 | 16.2369908 | 47.5 | 50.0 | -2.5 | przeszukiwanie | spirala: zakręt -> pas 6 |
| 54 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2388597 | 16.2367694 | 47.3 | 50.0 | -2.7 | przeszukiwanie | spirala: pas 6 start |
| 55 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395496 | 16.2330994 | 44.3 | 50.0 | -5.7 | przeszukiwanie | spirala: pas 6 koniec |
| 56 | DO_SET_CAM_TRIGG_DIST | 0 | 0 | 0 | 0 |  |  |  |  |  | przeszukiwanie | wyłącz wyzwalanie kamery (koniec przeszukiwania) |
| 57 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | dojście do przelotu zrzutowego | prędkość zrzutu: 14.0 m/s nad ziemią = 14.00 m/s względem powietrza |
| 58 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2396432 | 16.2328650 | 45.9 | 51.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 59 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397788 | 16.2326733 | 45.9 | 52.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 60 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398771 | 16.2324107 | 45.9 | 52.2 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 61 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2398641 | 16.2321038 | 45.9 | 52.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 62 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2397445 | 16.2318657 | 45.9 | 52.3 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 63 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2395624 | 16.2317842 | 45.9 | 52.0 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 64 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2393849 | 16.2318893 | 45.9 | 51.7 |  | dojście do przelotu zrzutowego | dojście do prostej zrzutowej: Dubins RSL |
| 65 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2392774 | 16.2321422 | 45.9 | 51.5 |  | dojście do przelotu zrzutowego | E: wejście na prostą zrzutową, kurs 107.0 deg, 80 m przed D1 |
| 66 | NAV_WAYPOINT | 0 | 1 | 0 | 0 | 52.2390688 | 16.2332522 | 45.9 | 50.8 |  | przelot zrzutowy | D1: punkt zwolnienia ładunku 1 na człowiek (manekin) (punkt zapasowy) |
| 67 | DO_SET_SERVO | 6 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 1 (SERVO6 -> 1900 us) w D1 |
| 68 | NAV_WAYPOINT | 0 | 1 | 0 | 0 | 52.2387492 | 16.2349519 | 45.9 | 49.9 |  | przelot zrzutowy | D2: punkt zwolnienia ładunku 2 na namiot (punkt zapasowy) |
| 69 | DO_SET_SERVO | 7 | 1900 | 0 | 0 |  |  |  |  |  | przelot zrzutowy | ZWOLNIENIE ładunku 2 (SERVO7 -> 1900 us) w D2 |
| 70 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2386685 | 16.2353816 | 45.9 | 49.6 |  | przelot zrzutowy | X: koniec prostej zrzutowej (30 m za D2) |
| 71 | DO_CHANGE_SPEED | 0 | 14 | -1 | 0 |  |  |  |  |  | powrót nad pas | powrót do prędkości przelotowej 14.0 m/s |
| 72 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2385353 | 16.2356635 | 46.4 | 50.0 | -3.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 73 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2383213 | 16.2357335 | 46.4 | 50.0 | -3.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 74 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381317 | 16.2355571 | 46.4 | 50.0 | -3.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 75 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2380600 | 16.2352213 | 46.3 | 50.0 | -3.7 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 76 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381781 | 16.2270642 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 77 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2381055 | 16.2267267 | 43.2 | 50.0 | -6.8 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 78 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2379142 | 16.2265514 | 43.4 | 50.0 | -6.6 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 79 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2376994 | 16.2266254 | 43.6 | 50.0 | -6.4 | powrót nad pas | dolot do osi pasa: Dubins RSL |
| 80 | DO_LAND_START | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 |  |  | lądowanie | początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START) |
| 81 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2375681 | 16.2269120 | 24.8 | 31.2 | -5.2 | lądowanie | A1: wyrównanie na osi pasa, 150 m przed ścieżką schodzenia |
| 82 | NAV_WAYPOINT | 0 | 0 | 0 | 0 | 52.2371949 | 16.2290219 | 24.8 | 31.2 | -5.2 | lądowanie | A2: początek ścieżki schodzenia 6.0 deg (285 m do przyziemienia) |
| 83 | NAV_LAND | 0 | 0 | 0 | 0 | 52.2364847 | 16.2330367 | -5.2 | 0.0 | -5.2 | lądowanie | przyziemienie na osi pasa 30 m za progiem, kurs 106.1 deg, zapas po dobiegu 1118.3 m |

## Decyzje planowania

- DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 353 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 977 m
- Przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, odstęp zwolnień 8.67 s, dojście Dubins RSL: łuki 19 m / 128 m, prosta 20 m
- DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego
