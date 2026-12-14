# Raport z lotu SITL: 20261203_190349_bateria_program

- autopilot: ArduPlane 4.8.0 (typ 0, git 5b556d3f)
- wejście: `01_dane_wejsciowe.yaml`; wersja misji wykonana: v1
- **status: przerwana przez failsafe, lądowanie na pasie** (kod wyjścia 2, stan końcowy LANDED)
- decyzja podmiany ogona: -

## Czasy faz

Początek liczony od połączenia programu; czas trwania w czasie autopilota (niezależny od `--speedup`), a przed pierwszą telemetrią w czasie programu.

| stan | od połączenia [s] | czas autopilota [s] | czas trwania [s] | przyczyna wejścia |
|---|---|---|---|---|
| CONNECT | 0.0 | 0.0 | 0.2 (program) | plan gotowy, łączenie z udpin:127.0.0.1:14551 |
| PREFLIGHT | 0.2 | 0.0 | 4.3 (program) | HEARTBEAT autopilota, typ FIXED_WING |
| UPLOAD | 4.5 | 22.3 | 4.2 | nawigacja gotowa, parametry zgodne, zaczepy zamknięte |
| ARM | 5.5 | 26.5 | 0.5 | misja v1 wgrana i zweryfikowana (102 elementów, ogon zapasowy) |
| TAKEOFF | 5.7 | 27.0 | 8.6 | uzbrojony w trybie AUTO - start (NAV_TAKEOFF) |
| TRANSIT | 7.8 | 35.6 | 51.5 | start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy |
| SEARCH | 20.7 | 87.1 | 42.5 | początek spirali (punkt 11) |
| ABORT_RTL_LAND | 31.3 | 129.6 | 83.4 | niski poziom baterii 10.27 V |
| LANDED | 52.1 | 213.0 | - | przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone |

Czas od uzbrojenia do końca: **186.0 s**.

## Start

Kurs na rozbiegu (GPS, 344 próbek): 286.09° vs oś pasa 286.08° → odchyłka **+0.01°** (maks. 0.06°), kryterium ±10.0°: **OK**.
Wybór zwrotu: DECYZJA start: kurs 286.1 deg (oś pasa), pierwszy pas spirali 287.0 deg, przelot 376 m; wiatr 0.0 m/s < 3.0 m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu wznoszenia do początku spirali; przeciwny zwrot startu (106.1 deg) dałby najwyżej 999 m

## Przeszukiwanie

Plan: spirala 7 pasów, 3144 m, pokrycie planowane 100.00%; kadr 36.0 × 22.5 m (AR0234, f = 8 mm, 50 m AGL), odstęp pasów 18.0 m, zdjęcia co 14.4 m.
Rzeczywisty ślad (log autopilota .BIN (POS ~10 Hz)): pokrycie strefy **17.49%** (kadry co 14.4 m drogi wzdłuż śladu, liczone tylko przy |przechyleniu| ≤ 10°: 16/42 kadrów, w strefie 13); AGL (NMT) kadrów w strefie: średnio 49.3 m (48.7–50.0 m).
Czas przeszukiwania (SEARCH + DROP_UPDATE, od 1. do ostatniego punktu spirali, czas autopilota): **42.5 s**.

### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)

Dziury: **23762 m²** z 28798 m² strefy. Gdyby liczyć także kadry przy większym przechyleniu, pokrycie wyniosłoby 23.98%.

| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |
|---|---|---|---|
| brzeg długi (pasy skrajne) | 5313 | 231 | 5082 |
| brzeg krótki (końce pasów) | 4475 | 764 | 3711 |
| środek strefy | 13974 | 876 | 13098 |
| **razem** | **23762** | 1871 | 21891 |

Największe dziury:

| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |
|---|---|---|---|---|
| 23762 | środek strefy | 0 (+0.0 m) | - | 1871 / 21891 |

Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio 22.7 m, maks. 42.4 m; pasy nad strefą średnio 4.0 m, 95% ≤ 20.7 m, maks. 24.9 m. Próbki śladu nad strefą z |przechyleniem| > progu: 23.1%.

| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |
|---|---|---|---|---|
| → 1 (+18.0 m): RLR 391° (pętla) | 22.7 / 42.4 | 54 | - | - |

Odległość śladu od zaplanowanej trasy (łamana punktów misji):

| faza | średnio [m] | 95% [m] | maks. [m] | próbek |
|---|---|---|---|---|
| transit | 11.80 | 29.57 | 30.83 | 56 |
| search | 12.03 | 41.65 | 43.57 | 81 |

## Zrzuty

Plan: mannequin → tent, kurs 107.0°, V = 14.0 m/s, 50 m AGL; kompensacja opóźnienia mission.update(): 0.70 m.

| ładunek | cel | źródło celu | t [s] | błąd zwolnienia wzdłuż / w poprzek [m] | AGL [m] | V nad ziemią [m/s] | kurs [°] | przechylenie [°] | przewidywany błąd trafienia [m] (wzdłuż / w poprzek) |
|---|---|---|---|---|---|---|---|---|---|
| - | brak zwolnień | | | | | | | | |

## Lądowanie

Kurs lądowania 106.1° (DECYZJA lądowanie: kurs 106.1 deg; wiatr 0.0 m/s < 3.0 m/s -> krótszy dolot od końca przelotu zrzutowego). Plan: przyziemienie 30 m za progiem, zapas planowany 1118.3 m.
Przyziemienie: 52.2365157, 16.2328659, -12.2 m względem planowanego punktu wzdłuż osi, -0.08 m w poprzek, na pasie: True.
Zatrzymanie: 1147.2 m przed końcem pasa, -0.03 m od osi, na pasie: **True**; dobieg od przyziemienia 23.3 m.

## Kontrola z logu autopilota (.BIN)

Plik `autopilot/00000012.BIN`: 53 komunikatów misji (MSG), zmiany trybu: 26.6 s → 10.

Przyziemienie (SITL „Hit ground”): 16.5 m za progiem, -13.5 m względem NAV_LAND, -0.09 m od osi, AGL (NMT) +0.10 m, na pasie: True. Zatrzymanie: +11.3 m względem NAV_LAND (dobieg 24.9 m), 1147 m przed końcem pasa, na pasie: True.

## Failsafe

- battery_low t=129.6 s: voltage=10.266, state=SEARCH; przyziemienie 72.6 s po decyzji
- min. napięcie baterii: 10.27 V

## Kryteria (config.yaml: criteria)

- ✅ misja przerwana przez failsafe, powrót nad pas i lądowanie (karta 4.2)
- ✅ start wzdłuż osi pasa (±10.0°)
- ✅ przyziemienie i zatrzymanie na pasie
- ✅ rozbrojenie

Pliki: `etap2.log` (log programu), `events.jsonl`, `track.csv`, `mission_v*.waypoints/.md`, `autopilot/*.BIN` (dataflash), `autopilot/mav.tlog` (MAVProxy), `map.html`, `profile.png`, `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`.
