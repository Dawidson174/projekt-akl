# Raport z lotu SITL: 20261207_081008_11_wiatr_czolowy_4ms

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `11_wiatr_czolowy_4ms.yaml`; wersja misji wykonana: v2
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: ogon misji podmieniony na v2 (cele z mission_input.yaml); v1: D1 mannequin (punkt zapasowy), D2 tent (punkt zapasowy), kurs 107.0 deg, 166 elem.; v2: D1 tent (cel z mission_input.yaml), D2 mannequin (cel z mission_input.yaml), kurs 101.5 deg, 165 elem.

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 6.9 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 7.0 | 41.5 | 6.7 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 8.3 | 48.2 | 4.8 | misja v1 wgrana i zweryfikowana (166 elementów, ogon zapasowy) |
| TAKEOFF | 9.2 | 53.0 | 7.4 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 10.7 | 60.4 | 97.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 30.1 | 157.4 | 398.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 109.4 | 555.4 | 20.6 | bieżący punkt 120 >= 120 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 113.5 | 576.0 | 129.0 | ogon misji v2: dojście i przelot zrzutowy |
| LANDING | 139.2 | 705.0 | 51.0 | sekwencja lądowania (DO_LAND_START, punkt 161) |
| LANDED | 149.4 | 756.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **703.0 s**.

## Start

Kurs na rozbiegu (GPS, 268 próbek): 106.03° vs oś pasa 106.08° → odchyłka **-0.06°** (maks. 0.28°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 106.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 1010 m; wiatr 4.00 m/s z 102° (SITL SIM_WIND_* odczytane z autopilota (tryb testowy: wiatr symulatora znany przed startem)) >= 3.0 m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy; przeciwny zwrot startu (286.1 deg) dałby najwyżej 531 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 4.00 | 102 | +0.80 / -3.92 | SIM_WIND_SPD 4, SIM_WIND_DIR 101.5, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 3.96 | 101 | +0.78 / -3.88 | średnia wektorowa 60 próbek z t 496-555 s, rozrzut RMS 0.02 m/s, chwilowo 3.95-3.99 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 3.96 | 101 | +0.78 / -3.88 | autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s |

Błąd wiatru użytego w planie względem rzeczywistego: **0.04 m/s** (wzdłuż kursu zrzutu +0.04 m/s, w poprzek +0.01 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 5143 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **99.98%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 211/390 kadrów, w strefie 119); AGL (NMT) kadrów w strefie: średnio 49.8 m (47.8–52.3 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **418.6 s** (+47.7% względem 283.5 s przed poprawkami pokrycia).
Wiatr rzeczywisty (SITL) 4.0 m/s z 102° > 0.5 m/s: kryterium czasu obowiązuje tak samo jak bez wiatru (ocena w sekcji „Kryteria”). Łuki R = 70.9 m (bez wiatru 42.9 m). Oczekiwany czynnik czasu pasów (tam i z powrotem, 14 m/s względem powietrza, pasy 287°/107°): ×1.088 (+8.8%); zawroty z wiatrem dodatkowo dłuższe.
Wpływ wiatru na pokrycie: 99.98% (kryterium 99.0% spełnione); dziury 5 m² (brzeg długi 4, krótki 1, środek 0; przyczyna przechylenie 0 / położenie 5 m²); pasy 287°: kąt znoszenia +1.9°, odchyłka od pasa +0.5 m (95% |5.1|), V nad ziemią 18.0 m/s; pasy 107°: kąt znoszenia -1.7°, odchyłka od pasa -0.2 m (95% |0.6|), V nad ziemią 10.2 m/s.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **5 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 99.98%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 4 | 0 | 4 |
| brzeg krótki (końce pasów) | 1 | 0 | 1 |
| środek strefy | 0 | 0 | 0 |
| **razem** | **5** | 0 | 5 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 5 | brzeg długi (pasy skrajne) | 6 (-53.1 m) | wejście: → pas 6 RLR 292° (pętla) | 0 / 5 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 13.2 m, maks. 51.9 m; pasy nad strefą średnio 0.6 m, 95% ≤ 1.8 m, maks. 11.6 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.0%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 400° (pętla) | 17.4 / 51.9 | 33 | -0.0 / -1.5 | 6.1 |
| → 2 (-18.0 m): RLR 382° (pętla) | 9.1 / 22.8 | 10 | +11.7 / +8.2 | 14.5 |
| → 3 (+36.0 m): RLR 362° (pętla) | 17.0 / 50.5 | 32 | -0.3 / -1.7 | 4.9 |
| → 4 (-36.0 m): RLR 341° (pętla) | 8.9 / 21.6 | 10 | +6.3 / +5.6 | 9.0 |
| → 5 (+53.1 m): RLR 319° (pętla) | 16.3 / 46.5 | 30 | -0.3 / -1.4 | 3.2 |
| → 6 (-53.1 m): RLR 292° (pętla) | 8.5 / 20.9 | 9 | +1.8 / +6.8 | 16.2 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.4°, maks. |5.3|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1347 | +1.9 | 18.0 | +0.5 | 5.1 | 1.4 |
| 107° | 1784 | -1.7 | 10.2 | -0.2 | 0.6 | 0.2 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 3.75 | 15.03 | 17.19 | 119 |
| search | 5.72 | 23.00 | 52.95 | 780 |
| drop_approach | 11.79 | 31.46 | 32.56 | 60 |
| drop_pass | 0.90 | 5.24 | 6.73 | 55 |

## Zrzuty

Plan: tent → mannequin, kurs 101.5°, V = 14 m/s nad ziemią / 17.96 m/s względem powietrza, kąt znoszenia -0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 7.69 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: tent -> mannequin, kurs 101.5 deg, 14 m/s nad ziemią / 17.96 m/s względem powietrza, jeden przelot, trasa 798 m; wiatr 3.96 m/s z 101° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s); odrzucone: mannequin -> tent: prędkość nad ziemią 14 -> 16 m/s (względem powietrza 12.04 m/s, granica zakresu 12)

Prosta zrzutowa (286 próbek telemetrii): prędkość względem powietrza 17.74 m/s (14.06-18.57; plan 17.96; zakres 12-20 m/s: **OK**), nad ziemią 13.90 m/s (plan 14), kąt znoszenia -0.0° (plan -0.0°, maks. |2.9|°), maks. |przechylenie| 10.0°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | namiot | cel z mission_input.yaml | 626.03 | -0.09 / +0.24 | 50.73 | 14.13 | 101.5 | +0.1 | **0.34** (+0.27 / +0.20) |
| 2 | człowiek (manekin) | cel z mission_input.yaml | 633.63 | -0.07 / +0.18 | 50.03 | 14.11 | 101.5 | -0.1 | **0.32** (+0.25 / +0.20) |

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 0.34 (+0.27 / +0.20) | -2.52 / +0.00 | 0.37 (+0.30 / +0.21) | -2.49 / +0.01 | 3.39 |
| 2 | 0.32 (+0.25 / +0.20) | -2.47 / -0.00 | 0.34 (+0.27 / +0.21) | -2.44 / +0.01 | 3.36 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 3.96 m/s z 101° (autopilot WIND, średnia wektorowa z 60 próbek (ostatnie 60 s przeszukiwania), rozrzut RMS 0.02 m/s) >= 3.0 m/s -> lądowanie pod wiatr). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365270, 16.2327952, -17.2 m względem planowanego punktu wzdłuż osi, +0.05 m w poprzek, na pasie: True.
Zatrzymanie: 1166.0 m przed końcem pasa, -0.21 m od osi, na pasie: **True**; dobieg od przyziemienia 9.5 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000042.BIN`: 325 komunikatów misji (MSG), zmiany trybu: 52.3 s → 10, 564.5 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 626.034 (40 ms) | 626.034 | -0.10 / +0.24 m | -0.09 / +0.24 m |
| 2 | 633.635 (40 ms) | 633.635 | -0.08 / +0.18 m | -0.07 / +0.18 m |

Przyziemienie (SITL „Hit ground”): 12.0 m za progiem, -18.0 m względem NAV_LAND, +0.05 m od osi, AGL (NMT) +0.40 m, na pasie: True. Zatrzymanie: -7.8 m względem NAV_LAND (dobieg 10.2 m), 1166 m przed końcem pasa, na pasie: True.

## Failsafe

- brak zdarzeń failsafe
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ✅ pokrycie strefy 99.98% ≥ 99.0%
- ❌ czas przeszukiwania 418.6 s > 340.2 s (limit +20.0% względem 283.5 s, lot +47.7%) - KRYTERIUM NIESPEŁNIONE

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
