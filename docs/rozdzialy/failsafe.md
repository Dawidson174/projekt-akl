# Procedury awaryjne wizji (karta projektu, rozdz. 4)

Kod: `etap3/vision_supervisor.py` (nadzór wizji i decyzja o celach), `etap3/faults.py` (wstrzykiwanie awarii),
testy: `etap3/tests/test_supervisor.py`, `etap3/tests/test_faults.py`. Failsafe baterii i łącza pochodzi z Etapu 2
([opis Etapu 2, rozdz. 6](../../etap2/docs/opis_etap2.md#6-failsafe)) i działa bez zmian także w locie zintegrowanym.

## 1. Zasada

Wizja jest **doradcą**, a nie warunkiem misji. Od startu w autopilocie jest wgrana kompletna misja v1 z ogonem
„zrzut na punkty zapasowe + lądowanie” (Etap 2), więc samolot zrzuci oba ładunki i wyląduje nawet wtedy, gdy
program misji albo proces wizji przestaną działać. Nadzór wizji rozstrzyga tylko, **na które punkty** zrzucić
ładunki w ogonie v2: na cele z wizji czy na punkty zapasowe z `mission_input.yaml` (`fallback_targets`).
Decyzja `TargetDecision` zawiera **zawsze oba cele** (karta 4.1: ładunki muszą zostać zrzucone zawsze).

Nadzór to czysta logika (bez SITL i MAVLinka): program misji podaje mu bieżący czas, ostatni `VisionResult`
i `VisionStatus` (heartbeat, liczniki klatek, `alive`), a nadzór zwraca stan wizji i decyzję. Dzięki temu każdą
regułę da się sprawdzić testem jednostkowym, a w SITL zostaje tylko potwierdzenie całego łańcucha.

## 2. Wykrywanie awarii (limity czasu)

Misja nie może czekać w nieskończoność na wizję, dlatego każde oczekiwanie ma limit:

| awaria | wykrycie | reakcja |
|---|---|---|
| kamera nie podaje klatek / zerwany strumień | brak nowej klatki dłużej niż `frame_timeout_s` od ostatniej (albo od początku SEARCH) | `FAILSAFE CAMERA_NO_FRAMES` (WARNING, raz na epizod); decyzja oprze się na tym, co wizja zdążyła wyznaczyć; gdy klatki wrócą, wizja działa dalej |
| zawieszenie procesu detekcji | heartbeat procesu wizji starszy niż `heartbeat_timeout_s` | `FAILSAFE VISION_HANG` (ERROR), zabicie procesu (`terminate`, po `kill_timeout_s` `kill`), dalej jak awaria |
| awaria procesu (wyjątek, `exit 1`) | `VisionStatus.alive == False` (proces zakończony) | `FAILSAFE VISION_CRASH` (ERROR) |
| brak stanu procesu wizji | brak jakiegokolwiek `VisionStatus` dłużej niż `heartbeat_timeout_s` od początku SEARCH | `FAILSAFE VISION_NO_STATUS` (ERROR), zabicie procesu |
| brak wyniku przed terminem decyzji | w DROP_UPDATE nadzór czeka na wynik najwyżej do terminu (niżej) | `NO_RESULT_BY_DEADLINE`, oba punkty zapasowe |

**Termin decyzji.** Po wejściu w DROP_UPDATE nadzór czeka na komplet wiarygodnych celów najwyżej
`decision_max_wait_s`, ale nigdy tak długo, by do końca przeszukiwania zostało mniej niż
`update_min_time_left_s + plan_margin_s` (czas na policzenie i wgranie ogona v2, ta sama zasada co
`drop.update_min_time_left_s` w Etapie 2). Czekanie kończy się wcześniej, gdy oba cele są wiarygodne albo wizja
jest niesprawna. Czas do końca przeszukiwania i rezerwa są w sekundach czasu autopilota, czekanie w sekundach
rzeczywistych: zapas jest dzielony przez zmierzony stosunek czasów (SITL `--speedup`). W lotach ×4: DROP_UPDATE
ok. 26 s autopilota przed końcem przeszukiwania, zapas (26 − 6 − 4) / 4 = 4 s rzeczywiste.

**Koniec nadzoru.** Po decyzji proces wizji jest zatrzymywany (zwalnia CPU na przelot zrzutowy i lądowanie), a nadzór
nie zgłasza już awarii kamery. Tak samo, gdy misja opuści przeszukiwanie przed decyzją (np. failsafe baterii, F10):
zrzutu nie będzie, więc wizja nie jest potrzebna.

**Po awarii bez restartu.** Zawieszony proces jest zabijany i traktowany jak awaria; procesu wizji nie
uruchamiamy ponownie. Uzasadnienie: ponowne wczytanie modelu i rozgrzanie detektora trwa kilka–kilkanaście sekund,
przeszukiwanie trwa kilka minut, a restart dokłada nowy, nieprzetestowany stan (powtórzona awaria, podwójne
klatki). Punkty zapasowe dają przewidywalny wynik, a reguła „ostatni wynik sprzed awarii” (niżej) zachowuje
cele wyznaczone wcześniej. Restart procesu to możliwe rozszerzenie (rozdz. 6).

**Wynik sprzed awarii.** Cele są nieruchome, więc wynik wizji wyznaczony przed awarią jest nadal oceniany
(`use_result_after_failure: true`): jeśli spełnia kryteria wiarygodności, jest użyty, a decyzja i tak zawiera kod
awarii.

## 3. Wiarygodność celu i reguły decyzji

Cel z wizji jest **wiarygodny**, gdy jednocześnie:
- `conf_max >= min_conf` (najwyższa pewność detekcji w skupisku),
- `r95_m <= max_r95_m` (promień 95% niepewności położenia),
- `n_obs >= min_obs` (liczba obserwacji w skupisku),
- cel leży w strefie przeszukiwania albo najwyżej `zone_margin_m` poza nią,
- dane są kompletne (bez `NaN`).

Reguły (karta 4.1):

| wizja | decyzja | kody `failsafe` |
|---|---|---|
| oba cele wiarygodne | oba z wizji | — |
| jeden wiarygodny | ten z wizji + punkt zapasowy drugiego | `FALLBACK_TENT` albo `FALLBACK_MANNEQUIN` |
| żaden wiarygodny / brak wyniku | oba punkty zapasowe | `FALLBACK_MANNEQUIN`, `FALLBACK_TENT` (+ `NO_RESULT_BY_DEADLINE`) |

Każda decyzja ma listę przyczyn (`reasons`, np. „namiot: niewiarygodny (R95 14,0 m > 10,0 m)”), trafia do logu
(`DECYZJA NADZORU` przy obu celach z wizji, `FAILSAFE DECYZJA` jako WARNING przy jednym punkcie zapasowym i ERROR
przy dwóch) i do `events.jsonl` (zdarzenie `vision_decision`; awarie jako `failsafe` z polem `type`).

## 4. Parametry

Sekcja `supervisor:` w `etap3/config.yaml`; nieznany klucz jest błędem (literówka nie zmienia cicho progu).

| parametr | wartość | dlaczego |
|---|---|---|
| `frame_timeout_s` | 10 s | kamera podaje klatkę co ok. 1 s; 10 s bez klatki to ok. 140 m lotu przy 14 m/s, czyli wyraźnie dłużej niż przerwa między zdjęciami na zakręcie spirali |
| `heartbeat_timeout_s` | 5 s | heartbeat co ≤ 1 s; 5 pominiętych z rzędu wyklucza chwilowe obciążenie CPU (inferencja jednego zdjęcia na CPU trwa ok. 30–90 ms, `etap3/results/PROFILING.md`, więc 5 s bez heartbeatu to nie jest wolna klatka, tylko zawieszenie) |
| `kill_timeout_s` | 2 s | czas na łagodne zakończenie (`terminate`) przed `kill` |
| `decision_max_wait_s` | 10 s | wizja przetwarza klatki na bieżąco; 10 s wystarcza na dokończenie kolejki kilku klatek, a nie opóźnia decyzji o więcej niż jedno okrążenie fragmentu spirali |
| `update_min_time_left_s` | 6 s | jak `drop.update_min_time_left_s` w Etapie 2 |
| `plan_margin_s` | 4 s | zapas na policzenie ogona v2 i jego wgranie z weryfikacją (w Etapie 2 ok. 1–2 s) |
| `min_conf` | 0,5 | cele Etapu 1 mają `conf_max` 0,82–0,90; detekcje przypadkowe zwykle < 0,5 (próg detekcji w Etapie 1 to 0,25) |
| `max_r95_m` | 10 m | cele Etapu 1 mają R95 ok. 5 m; przy 10 m przewidywany błąd trafienia z wizji nie jest gorszy niż przy znanym punkcie zapasowym w pobliżu celu |
| `min_obs` | 2 | jak `fuse.min_observations` w Etapie 1: pojedyncza detekcja może być fałszywa |
| `zone_margin_m` | 15 m | cel przy krawędzi strefy może wyjść poza nią przez błąd geolokalizacji (R95 + błąd pozy); cel dalej niż 15 m poza strefą to fałszywe wykrycie |
| `use_result_after_failure` | `true` | cele są nieruchome, wynik sprzed awarii pozostaje ważny |

## 5. Wstrzykiwanie awarii

Flagi programu (przekazywane przez `run_integrated.sh` do programu misji i procesu wizji); czas `T` w sekundach
rzeczywistych od początku SEARCH:

| flaga | awaria | gdzie działa |
|---|---|---|
| `--inject-no-frames-s T` | kamera nie podaje klatek od `T` | `ReplayFrameSource` |
| `--inject-corrupt-frames truncated\|black` (`--inject-corrupt-from-s T`) | ucięty JPEG / czarna klatka | `ReplayFrameSource` (kopia pliku, oryginał nietknięty) |
| `--inject-stream-hang-s T` | odczyt strumienia blokuje się | `ReplayFrameSource` |
| `--inject-detector-hang-s T` | proces detekcji zawiesza się (`sleep` bez końca) | proces wizji |
| `--inject-detector-crash-s T` (`--inject-crash-mode exception\|exit`) | wyjątek albo `exit 1` procesu wizji | proces wizji |
| `--inject-drop-class mannequin\|tent\|all` | wizja nie widzi klasy | proces wizji (detekcje i cele) |

Każde zadziałanie awarii jest logowane raz (moduł `faults`, `AWARIA WSTRZYKNIĘTA [...]`), więc w logu widać chwilę
wstrzyknięcia, chwilę wykrycia (`FAILSAFE ...`, moduł `supervisor`) i decyzję.

## 6. Scenariusze i wyniki

**Loty w SITL** (×4, `zdjecia2`, przebiegi w `etap2/runs/`; szczegóły:
[`etap3/results/FAILSAFE.md`](../../etap3/results/FAILSAFE.md)):

| nr | awaria (flaga) | wykrycie | decyzja i uzasadnienie | wynik w SITL |
|---|---|---|---|---|
| F1 | brak klatek od początku przeszukiwania (`--inject-no-frames-s 0`) | brak klatek > 10 s | oba punkty zapasowe: brak danych o celach | ✅ wykrycie po 10,0 s; oba zrzuty (0,8 i 1,1 m); lądowanie na pasie (`20261214_221827_F1`) |
| F2 | klatki uszkodzone: ucięty JPEG (`--inject-corrupt-frames truncated`) | kontrola znaczników JPEG, klatka odrzucona | brak wyników wizji: oba punkty zapasowe po terminie | ✅ 133 z 133 klatek odrzuconych; oba zrzuty (1,3 i 0,2 m); lądowanie (`20261215_003758_F2`) |
| F3 | zawieszenie strumienia (`--inject-stream-hang-s 0`) | brak klatek > 10 s | jak F1 | ✅ wykrycie po 10,0 s; oba zrzuty (1,3 i 0,1 m); lądowanie (`20261215_004032_F3`) |
| F4 | klatki uszkodzone: czarne (`--inject-corrupt-frames black`) | kontrola jasności, klatka odrzucona | jak F2 | ✅ 134 z 134 klatek odrzuconych; oba zrzuty (1,0 i 0,2 m); lądowanie (`20261215_004302_F4`) |
| F5 | zawieszenie procesu detekcji (`--inject-detector-hang-s 0`) | heartbeat starszy niż 5 s, zabicie procesu | punkty zapasowe bez czekania: zawieszony proces nie odda wyniku | ✅ wykrycie 4,9 s po zawieszeniu; oba zrzuty (0,3 i 0,0 m); lądowanie (`20261214_222058_F5`) |
| F6 | awaria procesu detekcji, `exit 1` (`--inject-detector-crash-s 0 --inject-crash-mode exit`) | proces nie żyje | punkty zapasowe bez czekania; bez restartu | ✅ wykrycie 25 ms po zakończeniu procesu; oba zrzuty (0,2 i 0,1 m); lądowanie (`20261215_004532_F6`) |
| F7 | brak wykrycia namiotu (`--inject-drop-class tent`) | namiot niewykryty do terminu | manekin z wizji + punkt zapasowy namiotu (karta 4.1) | ✅ manekin 1,0 m od Etapu 1; oba zrzuty (0,9 i 0,3 m); lądowanie (`20261214_222326_F7`) |
| F8 | brak wykrycia obu celów (`--inject-drop-class all`) | oba niewykryte do terminu | oba punkty zapasowe (karta 4.1) | ✅ oba zrzuty (1,4 i 0,1 m); lądowanie (`20261214_222601_F8`) |
| F9 | niewiarygodne dane (wariant konfiguracji: R95 ≤ 2 m) | cele z wizji z R95 5,0–5,5 m > 2 m | oba punkty zapasowe (karta 4.1: niewiarygodne dane) | ✅ oba zrzuty (0,3 i 0,4 m); lądowanie (`20261215_004802_F9`) |
| F10 | niska bateria w locie zintegrowanym (`--inject-battery-fail-s 40`) | 10,27 V < 10,8 V przez 2 s | przerwanie, powrót nad pas, lądowanie (karta 4.2); nadzór wizji kończy pracę | ✅ lądowanie na pasie, kod 2 (`20261214_223506_F10`) |

**Wszystkie sytuacje w skrócie** (każda sprawdzona w SITL, wiersze wyżej):

| sytuacja (flaga) | wykrycie | decyzja |
|---|---|---|
| awaria procesu: wyjątek albo `exit 1` (`--inject-detector-crash-s T`, F6) | proces nie żyje (`VISION_CRASH`) | cele sprzed awarii, jeśli wiarygodne, inaczej punkty zapasowe; bez restartu |
| klatki uszkodzone (`--inject-corrupt-frames truncated` albo `black`, F2, F4) | kontrola JPEG i jasności, klatka odrzucona (`frames_bad`) | jak przy braku wykrycia (F8) |
| zawieszenie strumienia (`--inject-stream-hang-s T`, F3) | brak klatek > 10 s | jak F1 |
| cel niewiarygodny (pewność, R95, obserwacje, poza strefą; F9) | kryteria z rozdz. 3 | punkt zapasowy tej klasy |

**Testy jednostkowe** (`etap3/tests/test_supervisor.py`, `test_faults.py`, `test_integration.py`):

| sytuacja | testy |
|---|---|
| brak klatek (F1) | `test_no_frames_timeout_logged_once`, `test_no_frames_from_t` |
| zawieszenie detekcji (F5) | `test_stale_heartbeat_kills_process_permanent_failure`, `test_real_hung_process_detected_and_killed`, `test_detector_hang_process_then_killed` |
| brak jednej klasy (F7) | `test_one_missing_vision_plus_fallback`, `test_drop_one_class_detections_and_targets` |
| brak obu klas (F8) | `test_none_detected_both_fallback`, `test_drop_both_classes` |
| przerwanie przed decyzją (F10) | `test_abort_before_decision_stops_supervision` |
| awaria procesu | `test_crash_uses_last_result_before_failure`, `test_detector_crash_exit_process`, `test_detector_crash_exception_process` |
| klatki uszkodzone | `test_truncated_frame`, `test_black_frame` |
| zawieszenie strumienia | `test_stream_hang_blocks_until_stop` |
| cel niewiarygodny | `test_unreliable_target_goes_to_fallback`, `test_target_outside_zone` |

Loty F1–F10 (i I1, I2) jednym poleceniem: `etap3/run_flights.sh --speedup 4` (pojedynczo: `--only F7`).

Wszystkie sytuacje z karty 4.1 (kamera: brak klatek, klatki uszkodzone, zawieszenie strumienia; detekcja: awaria,
zawieszenie; brak jednego / obu celów; niewiarygodne dane) i 4.2 (bateria) są sprawdzone w SITL.

## 7. Ograniczenia

- Brak restartu procesu wizji po awarii (rozdz. 2); po awarii zostają cele sprzed niej albo punkty zapasowe.
- Zawieszenie wykrywane po heartbeacie: proces, który wysyła heartbeat, ale nie przetwarza klatek, nie jest
  „zawieszony”; wtedy działa limit braku klatek i termin decyzji.
- Awarie są wstrzykiwane programowo (pliki, proces), a nie na prawdziwej kamerze.
- Wiarygodność celu oceniana progami; nie porównujemy celów z wizji z położeniem z `mission_input.yaml`
  (rozbieżność współrzędnych manekina opisana w rozdz. „Integracja”).
