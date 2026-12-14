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

| nr | awaria | flagi | wykrycie | decyzja | uzasadnienie | test jednostkowy | SITL |
|---|---|---|---|---|---|---|---|
| F1 | brak klatek od początku przeszukiwania | `--inject-no-frames-s 0` | `CAMERA_NO_FRAMES` po `frame_timeout_s` | oba punkty zapasowe | brak danych o celach | `test_no_frames_timeout_logged_once`, `test_no_frames_from_t` | ✅ `20261214_221827_F1`: `CAMERA_NO_FRAMES` po 10,0 s, decyzja przed końcem przeszukiwania (termin), oba punkty zapasowe, oba zrzuty (0,8 / 1,1 m), lądowanie na pasie |
| F5 | zawieszenie procesu detekcji | `--inject-detector-hang-s 0` | `VISION_HANG` po `heartbeat_timeout_s`, zabicie procesu | punkty zapasowe przed terminem (albo cele sprzed zawieszenia, jeśli wiarygodne) | zawieszony proces nie odda wyniku; czekanie nie może blokować misji | `test_stale_heartbeat_kills_process_permanent_failure`, `test_real_hung_process_detected_and_killed`, `test_detector_hang_process_then_killed` | ✅ `20261214_222058_F5`: `VISION_HANG` 4,9 s po zawieszeniu, proces zabity, oba punkty zapasowe bez czekania, oba zrzuty (0,3 / 0,0 m), lądowanie na pasie |
| F7 | brak wykrycia namiotu | `--inject-drop-class tent` | namiot: brak wykrycia | manekin z wizji + punkt zapasowy namiotu | karta 4.1: jeden cel wykryty | `test_one_missing_vision_plus_fallback`, `test_drop_one_class_detections_and_targets` | ✅ `20261214_222326_F7`: manekin z wizji (1,0 m od Etapu 1) + punkt zapasowy namiotu, oba zrzuty (0,9 / 0,3 m), lądowanie na pasie |
| F8 | brak wykrycia obu celów | `--inject-drop-class all` | oba: brak wykrycia | oba punkty zapasowe | karta 4.1: żaden cel nie wykryty | `test_none_detected_both_fallback`, `test_drop_both_classes` | ✅ `20261214_222601_F8`: oba punkty zapasowe (termin), oba zrzuty (1,4 / 0,1 m), lądowanie na pasie |
| F10 | niska bateria w locie zintegrowanym (karta 4.2) | `--inject-battery-fail-s T` (Etap 2) | `SYS_STATUS` < 10,8 V przez 2 s | przerwanie misji, powrót, lądowanie na pasie | jak w Etapie 2 | testy Etapu 2 | ✅ `20261214_223506_F10`: 10,27 V < 10,8 V przez 2 s, `DO_LAND_START` przyjęte, nadzór wizji kończy pracę, lądowanie na pasie (kod 2) |
| — | awaria procesu (wyjątek / `exit 1`) | `--inject-detector-crash-s T` | `VISION_CRASH` | cele sprzed awarii, jeśli wiarygodne, inaczej punkty zapasowe | proces bez restartu (rozdz. 2) | `test_crash_uses_last_result_before_failure`, `test_detector_crash_exit_process`, `test_detector_crash_exception_process` | tylko testy jednostkowe |
| — | klatki uszkodzone | `--inject-corrupt-frames truncated\|black` | wizja odrzuca klatkę (`frames_bad`), brak detekcji | jak przy braku wykrycia | — | `test_truncated_frame`, `test_black_frame` | tylko testy jednostkowe |
| — | zawieszenie strumienia | `--inject-stream-hang-s T` | `CAMERA_NO_FRAMES` | jak F1 | — | `test_stream_hang_blocks_until_stop` + reguła F1 | tylko testy jednostkowe |
| — | cel niewiarygodny (pewność, R95, obserwacje, poza strefą) | — | kryteria z rozdz. 3 | punkt zapasowy tej klasy | — | `test_unreliable_target_goes_to_fallback`, `test_target_outside_zone` | — |

Loty F1–F10 (i I1, I2) jednym poleceniem: `etap3/run_flights.sh --speedup 4` (pojedynczo: `--only F7`).

Uszkodzone klatki i zawieszenie strumienia są sprawdzone tylko testami jednostkowymi: ich skutek dla misji jest
taki sam jak brak klatek albo brak wykrycia, które są sprawdzone w SITL (F1, F7, F8).

Szczegółowe wyniki lotów (czas do wykrycia i do decyzji, czy zrzucono, przewidywany błąd, lądowanie):
[`etap3/results/FAILSAFE.md`](../../etap3/results/FAILSAFE.md).

## 7. Ograniczenia

- Brak restartu procesu wizji po awarii (rozdz. 2); po awarii zostają cele sprzed niej albo punkty zapasowe.
- Zawieszenie wykrywane po heartbeacie: proces, który wysyła heartbeat, ale nie przetwarza klatek, nie jest
  „zawieszony”; wtedy działa limit braku klatek i termin decyzji.
- Uszkodzone klatki i zawieszenie strumienia tylko w testach jednostkowych (wyżej).
- Wiarygodność celu oceniana progami; nie porównujemy celów z wizji z położeniem z `mission_input.yaml`
  (rozbieżność współrzędnych manekina opisana w rozdz. „Integracja”).
