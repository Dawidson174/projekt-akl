# Raport z lotu SITL: 20261207_071502_10_wiatr_boczny_4ms

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `10_wiatr_boczny_4ms.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 100 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 100 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 6.4 | 38.9 | 4.0 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 7.2 | 42.9 | 4.1 | misja v1 wgrana i zweryfikowana (100 elementów, ogon zapasowy) |
| TAKEOFF | 8.0 | 47.0 | 9.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 9.9 | 56.6 | 96.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 29.1 | 152.6 | 287.0 | początek spirali (punkt 9) |
| DROP_UPDATE | 86.3 | 439.6 | 31.0 | bieżący punkt 66 >= 66 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 92.5 | 470.6 | 109.5 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 114.3 | 580.1 | 43.9 | sekwencja lądowania (DO_LAND_START, punkt 96) |
| LANDED | 123.1 | 624.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **577.0 s**.

## Start

Kurs na rozbiegu (GPS, 360 próbek): 107.69° vs oś pasa 106.08° → odchyłka **+1.61°** (maks. 2.70°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 950 m; wiatr 4.00 m/s z 192° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 412 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 192 | +3.92 / +0.80 | SIM_WIND_SPD 4, SIM_WIND_DIR 191.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 3.98 | 191 | +3.90 / +0.79 | średnia wektorowa 60 próbek z t 380-439 s, rozrzut RMS 0.03 m/s, chwilowo 3.96-4.00 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 3.98 | 191 | +3.90 / +0.79 | autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.03 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.02 m/s** (wzdłuż kursu zrzutu -0.00 m/s, w poprzek +0.02 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **96.89%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 168/300 kadrów, w strefie 113); AGL (NMT) kadrów w strefie: średnio 49.9 m (47.6–52.0 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **318.0 s** (+12.2% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 192° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 42.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.044 (+4.4%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 96.89% (**2.11 p.p. poniżej kryterium 99.0%**); dziury 896 m² (brzeg długi 447, krótki 344, środek 105; przyczyna przechylenie 805 / położenie 91 m²); pasy 287°: kąt znoszenia -16.5°, odchyłka od pasa +0.1 m (95% |2.4|), V nad ziemią 13.9 m/s; pasy 107°: kąt znoszenia +16.3°, odchyłka od pasa -0.0 m (95% |2.0|), V nad ziemią 13.2 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **896 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.68%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 447 | 358 | 89 |
| brzeg krótki (końce pasów) | 344 | 342 | 2 |
| środek strefy | 105 | 105 | 0 |
| **razem** | **896** | 805 | 91 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 888 | brzeg długi (pasy skrajne) | 6 (-53.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 805 / 83 |
| 8 | brzeg długi (pasy skrajne) | 6 (-53.1 m) | wejście: → pas 6 LSL 180° (zawrót) | 0 / 8 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 23.3 m, maks. 63.4 m; pasy nad strefą średnio 0.6 m, 95% ≤ 2.3 m, maks. 6.1 m. Próbki śladu nad strefą z |przechyleniem| > progu: 3.5%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 23.3 / 57.1 | 40 | +4.0 / +4.9 | 10.3 |
| → 2 (-18.0 m): RLR 354° (pętla) | 26.9 / 54.2 | 54 | +5.9 / +3.4 | 7.7 |
| → 3 (+36.0 m): RLR 317° (pętla) | 17.2 / 40.3 | 32 | +1.1 / +5.5 | 11.9 |
| → 4 (-36.0 m): RLR 265° (pętla) | 34.3 / 63.4 | 63 | -1.5 / +16.8 | 45.2 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 8.2 / 13.1 | 7 | -3.2 / +4.7 | 11.5 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 26.4 / 58.9 | 62 | -22.8 / -0.3 | 59.0 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio -1.6°, maks. |17.6|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1708 | -16.5 | 13.9 | +0.1 | 2.4 | 1.9 |
| 107° | 1377 | +16.3 | 13.2 | -0.0 | 2.0 | 0.8 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 13.25 | 68.89 | 71.85 | 139 |
| search | 8.61 | 48.65 | 61.67 | 591 |
| drop_approach | 8.31 | 14.39 | 15.17 | 36 |
| drop_pass | 2.38 | 12.04 | 12.56 | 39 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14 m/s nad ziemią / 14.55 m/s względem powietrza, kąt znoszenia +15.9°, 50 m AGL, jeden przelot, odstęp zwolnień 7.69 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 14.55 m/s względem powietrza, jeden przelot, trasa 493 m; wiatr 3.98 m/s z 191° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.03 m/s); odrzucone: mannequin -> tent: dłuższa trasa (982 m)

Prosta zrzutowa (226 próbek telemetrii): prędkość względem powietrza 14.53 m/s (14.36-14.68; plan 14.55; zakres 12-20 m/s: **OK**), nad ziemią 14.29 m/s (plan 14), kąt znoszenia +15.4° (plan +15.9°, maks. |17.8|°), maks. |przechylenie| 24.9°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 499.64 | +0.64 / -0.60 | 50.80 | 14.06 | 101.9 | +0.5 | **0.90** (+0.85 / -0.30) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 507.23 | +0.52 / +0.00 | 50.03 | 14.15 | 101.4 | -0.2 | **1.00** (+0.99 / -0.11) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.90 (+0.85 / -0.30) | -0.09 / -1.66 | 0.90 (+0.85 / -0.30) | -0.09 / -1.65 | 3.38 |
| 2 | 1.00 (+0.99 / -0.11) | -0.08 / -1.63 | 1.00 (+0.99 / -0.10) | -0.08 / -1.62 | 3.34 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 3.98 m/s z 191° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.03 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365308, 16.2328055, -16.6 m względem planowanego punktu wzdłuż osi, -0.56 m w poprzek, na pasie: True.
Zatrzymanie: 1160.9 m przed końcem pasa, +4.84 m od osi, na pasie: **True**; dobieg od przyziemienia 14.1 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000037.BIN`: 195 komunikatów misji (MSG), zmiany trybu: 47.0 s → 10, 447.9 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 499.655 (40 ms) | 499.635 | +0.92 / -0.60 m | +0.64 / -0.60 m |
| 2 | 507.255 (40 ms) | 507.235 | +0.79 / +0.00 m | +0.52 / +0.00 m |

Przyziemienie (SITL „Hit ground”): 12.1 m za progiem, -17.9 m względem NAV_LAND, -0.79 m od osi, AGL (NMT) +0.41 m, na pasie: True. Zatrzymanie: -2.7 m względem NAV_LAND (dobieg 15.1 m), 1161 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ❌ pokrycie strefy 96.89% ≥ 99.0%
- ✅ czas przeszukiwania 318.0 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +12.2%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
