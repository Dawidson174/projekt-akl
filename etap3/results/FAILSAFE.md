# Failsafe Etapu 3: wyniki

Opis reguł, progów i wstrzykiwania: [`docs/rozdzialy/failsafe.md`](../../docs/rozdzialy/failsafe.md).
Testy jednostkowe: `etap3/tests/test_supervisor.py`, `etap3/tests/test_faults.py`.

## Loty SITL

Wspólne warunki: dane `zdjecia2`, bez wiatru, `--speedup 4`. Czasy w sekundach czasu autopilota od początku
przeszukiwania.

| nr | awaria | przebieg (`runs/`) | czas do wykrycia | czas do decyzji | decyzja (źródło celów) | zrzucono oba | przewidywany błąd trafienia | lądowanie |
|---|---|---|---|---|---|---|---|---|
| F1 | brak klatek od początku przeszukiwania | **DO UZUPEŁNIENIA** | | | oczekiwana: oba punkty zapasowe | | | |
| F5 | zawieszenie procesu detekcji | **DO UZUPEŁNIENIA** | | | oczekiwana: punkty zapasowe przed terminem | | | |
| F7 | brak wykrycia namiotu | **DO UZUPEŁNIENIA** | | | oczekiwana: manekin z wizji + punkt zapasowy namiotu | | | |
| F8 | brak wykrycia obu celów | **DO UZUPEŁNIENIA** | | | oczekiwana: oba punkty zapasowe | | | |
| F10 | niska bateria w locie zintegrowanym | **DO UZUPEŁNIENIA** | | | oczekiwana: przerwanie, powrót, lądowanie na pasie | | | |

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
