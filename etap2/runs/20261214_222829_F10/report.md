# Raport z lotu SITL: 20261214_222829_F10

- autopilot: ArduPlane 4.8.0 (typ 0, git 35a2cf8c)
- wejście: `mission_input.yaml`; wersja misji wykonana: v1
- **status: przerwana przez failsafe, lądowanie na pasie** (kod wyjścia 2, stan końcowy LANDED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.1 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.1 | 0.0 | 2.7 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 2.8 | 36.7 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 3.9 | 40.9 | 0.1 | misja v1 wgrana i zweryfikowana (105 elementów, ogon zapasowy) |
| TAKEOFF | 3.9 | 41.0 | 9.1 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 6.2 | 50.1 | 55.0 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 19.9 | 105.1 | 42.5 | początek spirali (punkt 13) |
| ABORT_RTL_LAND | 30.5 | 147.6 | 74.4 | niski poziom baterii 10.27 V |
| LANDED | 49.1 | 222.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **181.0 s**.

## Start

Kurs na rozbiegu (GPS, 339 próbek): 286.10° vs oś pasa 286.08° → odchyłka **+0.02°** (maks. 0.12°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 412 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 950 m

## Wiatr

| wiatr | prędkość [m/s] | z kierunku [°] | N / E [m/s] | źródło / uwagi |
|---|---|---|---|---|
| rzeczywisty (SITL) na wysokości zrzutu | 0.00 | 0 | -0.00 / -0.00 | SIM_WIND_SPD 0, SIM_WIND_DIR 0, SIM_WIND_TURB 0, SIM_WIND_T 1 - tylko do oceny (i kierunku startu w trybie testowym) |

## Przeszukiwanie

Plan: spirala 7 pasów, 3676 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **19.81%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 22/42 kadrów, w strefie 16); AGL (NMT) kadrów w strefie: średnio 48.7 m (48.0–49.6 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **42.5 s** (-85.0% względem 283.5 s przed poprawkami pokrycia).

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **23094 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 19.89%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 5313 | 0 | 5313 |
| brzeg krótki (końce pasów) | 4230 | 23 | 4207 |
| środek strefy | 13551 | 0 | 13551 |
| **razem** | **23094** | 23 | 23071 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 11901 | środek strefy | 4 (-36.0 m) | wyjście: → pas 5 LSL 180° (zawrót) | 0 / 11901 |
| 11193 | środek strefy | 3 (+36.0 m) | wyjście: → pas 4 RLR 265° (pętla) | 23 / 11170 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 21.5 m, maks. 44.3 m; pasy nad strefą średnio 0.5 m, 95% ≤ 1.9 m, maks. 4.3 m. Próbki śladu nad strefą z |przechyleniem| > progu: 1.6%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 386° (pętla) | 21.5 / 44.3 | 66 | - | - |

Znoszenie na pasach nad strefą (kadry obracane wg: yaw; kąt znoszenia kadrów nad strefą średnio +0.0°, maks. |1.1|°):

| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | |odchyłka| 95% [m] | |przechylenie| śr. [°] |
|---|---|---|---|---|---|---|
| 287° | 431 | +0.0 | 14.0 | +0.1 | 1.9 | 1.9 |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.43 | 28.22 | 29.71 | 62 |
| search | 8.58 | 43.68 | 45.38 | 82 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14 m/s nad ziemią / 14.00 m/s względem powietrza, kąt znoszenia +0.0°, 50 m AGL, jeden przelot, odstęp zwolnień 8.67 s; kompensacja opóźnienia mission.update(): 0.70 m.

DECYZJA przelot zrzutowy: mannequin -> tent, kurs 107.0 deg, 14 m/s nad ziemią / 14.00 m/s względem powietrza, jeden przelot, trasa 541 m; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)); odrzucone: tent -> mannequin: dłuższa trasa (984 m)

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.00 m/s z 0° (config.yaml: wind (prognoza / pomiar na lotnisku)) < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365245, 16.2328057, -16.4 m względem planowanego punktu wzdłuż osi, +0.11 m w poprzek, na pasie: True.
Zatrzymanie: 1150.3 m przed końcem pasa, +0.14 m od osi, na pasie: **True**; dobieg od przyziemienia 24.4 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000007.BIN`: 53 komunikatów misji (MSG), zmiany trybu: 41.0 s → 10.

Przyziemienie (SITL „Hit ground”): 12.7 m za progiem, -17.3 m względem NAV_LAND, +0.11 m od osi, AGL (NMT) +0.41 m, na pasie: True. Zatrzymanie: +8.2 m względem NAV_LAND (dobieg 25.5 m), 1150 m przed końcem pasa, na pasie: True.

## Failsafe

- battery_low t=147.6 s: voltage=10.267, state=SEARCH; przyziemienie 63.3 s po decyzji
- min. napięcie baterii: 10.27 V

## Kryteria (config.yaml: criteria)

- ✅ misja przerwana przez failsafe, powrót nad pas i lądowanie (karta 4.2)
- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
