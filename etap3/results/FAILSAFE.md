# Failsafe Etapu 3: wyniki

Opis reguł, progów i wstrzykiwania: [`docs/rozdzialy/failsafe.md`](../../docs/rozdzialy/failsafe.md).
Testy jednostkowe: `etap3/tests/test_supervisor.py`, `etap3/tests/test_faults.py`.

## Loty SITL

Wspólne warunki: dane `zdjecia2`, bez wiatru, ArduPlane SITL 4.8.0-dev (5b556d3f) w WSL2/Ubuntu 24.04,
`--speedup 4`, polecenie `etap3/run_flights.sh --speedup 4`. Czasy od wejścia w SEARCH: sekundy rzeczywiste
(limity nadzoru są w sekundach rzeczywistych), w nawiasie czas autopilota (×4). Przeszukiwanie trwa ok. 74 s
rzeczywistych (~300 s autopilota); DROP_UPDATE (przedostatni punkt spirali) po ok. 67,5 s, ok. 26 s autopilota
przed końcem przeszukiwania.

| nr | awaria (flaga) | przebieg (`etap2/runs/`) | czas do wykrycia | czas do decyzji | decyzja (źródło celów) | zrzucono oba | przewidywany błąd trafienia | lądowanie | kryteria |
|---|---|---|---|---|---|---|---|---|---|
| I1 | brak (lot zintegrowany) | `20261214_221530_I1` | — | 67,5 s (270 s), bez czekania | **oba z wizji** (manekin 0,5 m, namiot 0,1 m od Etapu 1) | ✅ | 0,5 m / 1,5 m | ✅ na pasie, rozbrojony (kod 0) | ✅ wszystkie |
| F1 | brak klatek od początku przeszukiwania (`--inject-no-frames-s 0`) | `20261214_221827_F1` | `CAMERA_NO_FRAMES` po 10,0 s (40 s) | 71,4 s (286 s): termin 4 s po DROP_UPDATE, ~10 s autopilota przed końcem przeszukiwania | **oba punkty zapasowe** (`NO_RESULT_BY_DEADLINE`) | ✅ | 0,8 m / 1,1 m | ✅ (kod 0) | ✅ |
| F2 | klatki uszkodzone: ucięty JPEG (`--inject-corrupt-frames truncated`) | `20261215_003758_F2` | każda klatka odrzucona przez proces wizji („ucięty JPEG”, 133 z 133) | 71,4 s (286 s): po terminie | **oba punkty zapasowe** (`NO_RESULT_BY_DEADLINE`) | ✅ | 1,3 m / 0,2 m | ✅ (kod 0) | ✅ |
| F3 | zawieszenie strumienia (`--inject-stream-hang-s 0`) | `20261215_004032_F3` | `CAMERA_NO_FRAMES` po 10,0 s (40 s) | 71,5 s (286 s): po terminie | **oba punkty zapasowe** | ✅ | 1,3 m / 0,1 m | ✅ (kod 0) | ✅ |
| F4 | klatki uszkodzone: czarne (`--inject-corrupt-frames black`) | `20261215_004302_F4` | każda klatka odrzucona („czarna klatka”, 134 z 134) | 71,5 s (286 s): po terminie | **oba punkty zapasowe** | ✅ | 1,0 m / 0,2 m | ✅ (kod 0) | ✅ |
| F5 | zawieszenie procesu detekcji (`--inject-detector-hang-s 0`) | `20261214_222058_F5` | zawieszenie przy 1. klatce (1,6 s); `VISION_HANG` po 4,9 s bez heartbeatu (6,5 s od SEARCH), proces zabity (`terminate`) | 67,5 s (270 s), bez czekania (wizja niesprawna) | **oba punkty zapasowe** | ✅ | 0,3 m / 0,0 m | ✅ (kod 0) | ✅ |
| F6 | awaria procesu detekcji, `exit 1` (`--inject-detector-crash-s 0 --inject-crash-mode exit`) | `20261215_004532_F6` | `VISION_CRASH` 25 ms po zakończeniu procesu (przy 1. klatce, 1,6 s) | 67,3 s (270 s), bez czekania | **oba punkty zapasowe** | ✅ | 0,2 m / 0,1 m | ✅ (kod 0) | ✅ |
| F7 | brak wykrycia namiotu (`--inject-drop-class tent`) | `20261214_222326_F7` | namiot: brak wykrycia | 71,5 s (286 s): czekanie do terminu na namiot | **manekin z wizji** (1,0 m od Etapu 1) **+ punkt zapasowy namiotu** | ✅ | 0,9 m / 0,3 m (zrzut 2 oceniony z `.BIN`) | ✅ (kod 0) | ✅ |
| F8 | brak wykrycia obu celów (`--inject-drop-class all`) | `20261214_222601_F8` | oba: brak wykrycia | 71,5 s (286 s): czekanie do terminu | **oba punkty zapasowe** | ✅ | 1,4 m / 0,1 m | ✅ (kod 0) | ✅ |
| F9 | niewiarygodne dane (wariant `etap3/variants/f9_niewiarygodne.yaml`: R95 ≤ 2 m) | `20261215_004802_F9` | manekin R95 5,5 m, namiot R95 5,0 m > 2 m: niewiarygodne | 71,4 s (286 s): czekanie do terminu | **oba punkty zapasowe** | ✅ | 0,3 m / 0,4 m | ✅ (kod 0) | ✅ |
| F10 | niska bateria w locie zintegrowanym (`--inject-battery-fail-s 40`) | `20261214_223506_F10` | wstrzyknięcie 40 s autopilota po SEARCH (`SIM_BATT_VOLTAGE` 10,3 V); `FAILSAFE BATERIA` po 2 s (10,27 V < 10,8 V), `MAV_CMD_DO_LAND_START` → ACCEPTED | — (misja przerwana przed decyzją) | **przerwanie misji, powrót nad pas, lądowanie** (karta 4.2); nadzór wizji kończy pracę | — (przed zrzutem) | — | ✅ na pasie 75 s autopilota po decyzji, rozbrojony (kod 2) | ✅ (przerwanie i lądowanie) |
| I2 | brak (lot zintegrowany, `zdjecia3`) | `20261214_222935_I2` | — | 67,4 s (270 s), bez czekania | **oba z wizji** (manekin 0,1 m, namiot 0,3 m od Etapu 1) | ✅ | 0,4 m / 0,8 m | ✅ (kod 0) | ✅ wszystkie |

Wnioski:
- Wszystkie sytuacje karty 4.1 i 4.2 sprawdzono w SITL. We wszystkich lotach z awarią wizji (F1–F9) **oba
  ładunki zostały zrzucone** w strefie, a decyzja zapadła
  przed końcem przeszukiwania; misja nie czekała na wizję dłużej niż termin nadzoru (4 s rzeczywiste = 16 s
  autopilota przy ×4, rezerwa 10 s autopilota na liczenie i wgranie ogona v2).
- Niska bateria (F10, karta 4.2) w locie zintegrowanym: program misji przerywa przeszukiwanie, nadzór wizji kończy
  pracę (proces wizji zatrzymany), zrzutu nie ma - samolot ląduje na pasie. Pierwszy lot F10 (`20261214_222829_F10`)
  ujawnił fałszywe zgłoszenie `CAMERA_NO_FRAMES` po przerwaniu (kamera działa tylko w SEARCH) i kryteria oceniane
  jak dla pełnej misji; po poprawce lot powtórzono (wiersz w tabeli).
- Zawieszenie detekcji wykryte po 4,9 s (limit 5 s); po zabiciu procesu misja leciała dalej bez wizji.
- Przewidywany błąd trafienia ≤ 1,5 m we wszystkich zrzutach (kryterium 5 m). Dla zwolnień w chwilowej przerwie
  telemetrii (okno > 0,5 s) ocena programu jest orientacyjna; raport Etapu 2 ocenia je z logu `.BIN` autopilota i ta
  ocena trafia do kryteriów (I1 zrzut 2: 1,5 m; F7 zrzut 2: 0,3 m zamiast orientacyjnych 0,4 / 8,8 m).
- Proces wizji w locie (F7, F8, I2, ×4): CPU średnio 145–157% jednego rdzenia (p95 360–430%), RSS ok. 580 MB
  (maks. ok. 610 MB). Przy ×4 kamera podaje 4 klatki na sekundę rzeczywistą; w czasie rzeczywistym (×1) obciążenie
  jest ok. 4 razy mniejsze.

Jak odczytać z przebiegu:
```bash
grep -E "AWARIA WSTRZYKNIĘTA|FAILSAFE|DECYZJA" <run>/etap2.log
grep -E '"kind": "(failsafe|vision_decision)"' <run>/events.jsonl
```

## Testy jednostkowe

| awaria | testy | wynik |
|---|---|---|
| brak klatek (F1) | `test_no_frames_timeout_logged_once`, `test_no_frames_not_before_timeout`, `test_frames_resume_after_gap`, `test_no_frames_from_t` | ✅ |
| zawieszenie detekcji (F5) | `test_stale_heartbeat_kills_process_permanent_failure`, `test_real_hung_process_detected_and_killed`, `test_detector_hang_process_then_killed` | ✅ |
| awaria procesu (wyjątek, exit 1) | `test_crash_uses_last_result_before_failure`, `test_crash_without_using_old_result`, `test_detector_crash_exception`, `test_detector_crash_exit_process`, `test_detector_crash_exception_process` | ✅ |
| brak jednej klasy (F7) | `test_one_missing_vision_plus_fallback`, `test_drop_one_class_detections_and_targets` | ✅ |
| brak obu klas (F8) | `test_none_detected_both_fallback`, `test_drop_both_classes` | ✅ |
| brak wyniku przed terminem | `test_no_result_both_fallback_always_two_targets`, `test_deadline_bounded_by_time_left`, `test_ready_conditions` | ✅ |
| klatki uszkodzone | `test_truncated_frame`, `test_black_frame`, `test_corrupt_from_t_and_dataclass_frame` | ✅ |
| zawieszenie strumienia | `test_stream_hang_blocks_until_stop`, `test_stream_hang_not_yet` | ✅ |
| cel niewiarygodny | `test_unreliable_target_goes_to_fallback` (pewność, R95, obserwacje), `test_target_outside_zone`, `test_target_just_outside_zone_within_margin`, `test_nan_target_unreliable` | ✅ |
