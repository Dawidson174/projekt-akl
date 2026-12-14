# Raport z lotu SITL: 20261207_090709_lacze_utrata

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `01_dane_wejsciowe.yaml`; wersja misji wykonana: v1
- **status: SUKCES** (kod wyjścia 0, stan końcowy LANDED)
- decyzja podmiany ogona: FAILSAFE: zostaje ogon zapasowy v1 (zrzut na punkty zapasowe) - za mało czasu do końca przeszukiwania (0.0 s < 6.0 s)

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.0 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.0 | 0.0 | 5.2 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 5.3 | 33.3 | 4.3 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 6.1 | 37.6 | 0.4 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 6.2 | 38.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.9 | 46.6 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 18.9 | 101.6 | 331.0 | początek spirali (punkt 13) |
| DROP_UPDATE | 85.3 | 432.6 | 0.0 | bieżący punkt 85 >= 70 (punkt spirali nr 2 od końca) - liczenie przelotu zrzutowego na cele |
| DROP_PASS | 85.9 | 432.6 | 72.0 | ogon misji v1: dojście i przelot zrzutowy |
| LANDING | 99.3 | 504.6 | 44.4 | sekwencja lądowania (DO_LAND_START, punkt 101) |
| LANDED | 108.1 | 549.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **511.0 s**.

## Start

Kurs na rozbiegu (GPS, 341 próbek): 286.10° vs oś pasa 286.08° → odchyłka **+0.02°** (maks. 0.15°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 0.00 | 0 | -0.00 / -0.00 | SIM_WIND_SPD 0, SIM_WIND_DIR 0, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |
| oszacowany przez autopilota (WIND) | 0.03 | 259 | +0.01 / +0.03 | średnia wektorowa 1 próbek z t 432-432 s, rozrzut RMS 0.00 m/s, chwilowo 0.03-0.03 m/s |
| prognoza (config.yaml wind) | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) |
| **użyty w planie przelotu zrzutowego i lądowania (v2)** | 0.00 | 0 | -0.00 / -0.00 | config.yaml: wind (prognoza / pomiar na lotnisku) - szacunek autopilota niedostępny (1 próbek WIND < 30 w oknie: ostatnie 60 s przeszukiwania) |

Błąd wiatru użytego w planie względem rzeczywistego: **0.00 m/s** (wzdłuż kursu zrzutu +0.00 m/s, w poprzek -0.00 m/s). Model: 1 m/s błędu wzdłuż kursu to ok. 3,5 m błędu trafienia (prędkość względem powietrza zadana z błędnego wiatru zmienia prędkość nad ziemią: 3,0 m; dryf ładunku: 0,5 m), w poprzek ok. 0,4 m (dryf ładunku).

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **100.00%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 187/326 kadrów, w strefie 119); AGL (NMT) kadrów w strefie: średnio 49.7 m (47.5–51.8 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **296.2 s** (+4.5% względem 283.5 s przed poprawkami pokrycia). Przerwa łącza w trakcie przeszukiwania: program zobaczył jego koniec z opóźnieniem (331.0 s), dlatego koniec wzięty z .BIN (ostatni punkt spirali, t = 397.7 s).

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **0 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 100.00%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 0 | 0 | 0 |
| brzeg krótki (końce pasów) | 0 | 0 | 0 |
| środek strefy | 0 | 0 | 0 |
| **razem** | **0** | 0 | 0 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 18.5 m, maks. 43.5 m; pasy nad strefą średnio 2.1 m, 95% ≤ 3.0 m, maks. 53.2 m. Próbki śladu nad strefą z |przechyleniem| > progu: 0.4%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 20.5 / 43.5 | 52 | +4.2 / +4.2 | 7.5 |
| → 2 (-18.0 m): RLR 354° (pętla) | 20.7 / 42.8 | 47 | +3.4 / +5.4 | 10.7 |
| → 3 (+36.0 m): RLR 317° (pętla) | 19.9 / 39.3 | 50 | +1.4 / +5.4 | 10.8 |
| → 4 (-36.0 m): RLR 265° (pętla) | 17.7 / 32.0 | 53 | -0.5 / +4.7 | 11.1 |
| → 5 (+53.1 m): LSL 180° (zawrót) | 15.5 / 25.8 | 52 | -2.9 / +7.6 | 16.6 |
| → 6 (-53.1 m): LSL 180° (zawrót) | 13.0 / 20.9 | 34 | -4.0 / +8.6 | 19.4 |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.0°, maks. |1.5|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 1812 | -0.1 | 14.1 | +2.6 | 52.8 | 1.1 |
| 107° | 1284 | +0.1 | 14.1 | -0.0 | 1.9 | 0.9 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.59 | 28.19 | 29.60 | 63 |
| search | 7.30 | 34.84 | 44.78 | 471 |
| drop_pass | 0.21 | 0.24 | 0.24 | 7 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14 m/s nad ziemią / 14.00 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 8.67 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, jeden przelot, trasa 541 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)); odrzucone: tent -> mannequin: dłuższa trasa (984 m)

Prosta zrzutowa (38 próbek telemetrii): prędkość względem powietrza 13.99 m/s (13.94-14.04; plan 14.00; zakres 12-20 m/s: **OK**), nad ziemią 14.14 m/s (plan 14), kąt znoszenia -0.5° (plan +0.0°, maks. |0.6|°), maks. |przechylenie| 0.4°.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | człowiek (manekin) | punkt zapasowy | 430.06 | +0.94 / -0.17 | 50.74 | 14.08 | 107.6 | +0.0 | **1.18** (+1.16 / +0.24) |
| 2 | namiot | punkt zapasowy | 438.55 | -0.17 / +0.23 | 49.91 | 14.14 | 106.9 | -0.1 | **0.26** (+0.24 / +0.09) |

Ładunek 1: zwolnienie w czasie przerwy łącza (okno wykrycia 85.7 s), program nie znał chwili ani pozycji. Wiersz policzony tym samym modelem ze stanu samolotu w logu .BIN.

Przewidywany punkt uderzenia (model balistyczny Etapu 1 ze stanu w chwili zwolnienia) przy dwóch wiatrach; dryf ładunku = przesunięcie punktu uderzenia przez wiatr (względem tego samego zwolnienia bez wiatru):

| ładunek | wiatr rzeczywisty (SITL): błąd [m] (wzdłuż / w poprzek) | dryf [m] (wzdłuż / w poprzek) | wiatr oszacowany (plan): błąd [m] (wzdłuż / w poprzek) | dryf [m] | czas spadania [s] |
|---|---|---|---|---|---|
| 1 | 1.18 (+1.16 / +0.24) | +0.00 / -0.00 | 1.18 (+1.16 / +0.24) | +0.00 / -0.00 | 3.37 |
| 2 | 0.26 (+0.24 / +0.09) | +0.00 / -0.00 | 0.26 (+0.24 / +0.09) | +0.00 / -0.00 | 3.34 |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365301, 16.2327800, -18.3 m względem planowanego punktu wzdłuż osi, +0.00 m w poprzek, na pasie: True.
Zatrzymanie: 1151.8 m przed końcem pasa, -0.01 m od osi, na pasie: **True**; dobieg od przyziemienia 24.8 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000065.BIN`: 204 komunikatów misji (MSG), zmiany trybu: 37.7 s → 10.

| ładunek | t RCOU [s] (okno) | t program [s] | błąd wzdłuż / w poprzek: RCOU 50 Hz | program (SERVO_OUTPUT_RAW 25 Hz) |
|---|---|---|---|---|
| 1 | 430.055 (40 ms) | 389.475 | +0.94 / -0.17 m | +59.16 / +26.62 m |
| 2 | 438.535 (40 ms) | 438.555 | -0.46 / +0.23 m | -0.17 / +0.23 m |

Przyziemienie (SITL „Hit ground”): 10.8 m za progiem, -19.2 m względem NAV_LAND, -0.00 m od osi, AGL (NMT) +0.47 m, na pasie: True. Zatrzymanie: +6.6 m względem NAV_LAND (dobieg 25.8 m), 1152 m przed końcem pasa, na pasie: True.

## Failsafe

- link_lost t=346.7 s: state=SEARCH; przyziemienie 190.7 s po decyzji
- drop_update_failed t=432.6 s: reason=za mało czasu do końca przeszukiwania (0.0 s < 6.0 s); przyziemienie 104.8 s po decyzji
- min. napięcie baterii: 12.24 V

## Kryteria (config.yaml: criteria)

- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ zwolnienia: 2/2
- ✅ przewidywany błąd trafienia ≤ 5.0 m
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie
- ✅ pokrycie strefy 100.00% ≥ 99.0%
- ✅ czas przeszukiwania 296.2 s ≤ 340.2 s (limit +20.0% względem 283.5 s, lot +4.5%)

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
