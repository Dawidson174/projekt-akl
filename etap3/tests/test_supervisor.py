"""Testy nadzoru wizji: limity czasu, wiarygodność celu, reguły decyzji (karta 4.1), zabicie zawieszonego procesu."""
import multiprocessing as mp
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etap3.faults import FaultConfig, FaultInjector  # noqa: E402
from etap3.vision_supervisor import (DEFAULTS, TargetEstimate, VisionResult, VisionStatus,  # noqa: E402
                                     VisionSupervisor, kill_process, supervisor_config)

ZONE = [[52.2385992, 16.2327826], [52.2379620, 16.2361719], [52.2389828, 16.2366769], [52.2396200, 16.2332876]]
FALLBACK = {"mannequin": (52.2389503, 16.2338824), "tent": (52.2386317, 16.2355771)}
# cele Etapu 1 (etap1/results/zdjecia2/targets.json), w strefie
MAN = (52.23880625103993, 16.235017419111703)
TENT = (52.2387, 16.2343)


class Events:
    def __init__(self):
        self.recs = []

    def write(self, kind, **data):
        self.recs.append({"kind": kind, **data})

    def kinds(self, kind):
        return [r for r in self.recs if r["kind"] == kind]


def tgt(cls, ll, conf=0.85, r95=5.0, n=6):
    return TargetEstimate(cls=cls, lat=ll[0], lon=ll[1], sigma_m=r95 / 2.45, cep50_m=r95 / 2.08, r95_m=r95,
                          conf_max=conf, conf_mean=conf - 0.05, n_obs=n)


def status(now, hb_age=0.2, frame_age=0.5, alive=True, frames=20):
    return VisionStatus(heartbeat_t=now - hb_age, frames_in=frames, frames_bad=0, detections=10,
                        last_frame_t=None if frame_age is None else now - frame_age, last_error=None, alive=alive)


def result(now, man=MAN, tent=TENT, **kw):
    t = {"mannequin": tgt("mannequin", man, **kw) if man else None, "tent": tgt("tent", tent, **kw) if tent else None}
    return VisionResult(targets=t, status=status(now), t_utc=now)


@pytest.fixture
def sup():
    s = VisionSupervisor(None, ZONE, FALLBACK, events=Events())
    s.start(1000.0)
    return s


# ---------------------------------------------------------------------- reguły decyzji
def test_both_reliable_both_from_vision(sup):
    d = sup.decide(1050.0, result(1050.0), status(1050.0))
    assert d.source == {"mannequin": "vision", "tent": "vision"}
    assert d.drop_targets["mannequin"] == pytest.approx(MAN)
    assert d.drop_targets["tent"] == pytest.approx(TENT)
    assert not any(f.startswith("FALLBACK") for f in d.failsafe)


def test_one_missing_vision_plus_fallback(sup):  # F7: brak namiotu
    d = sup.decide(1050.0, result(1050.0, tent=None), status(1050.0))
    assert d.source == {"mannequin": "vision", "tent": "fallback"}
    assert d.drop_targets["tent"] == FALLBACK["tent"]
    assert "FALLBACK_TENT" in d.failsafe and "FALLBACK_MANNEQUIN" not in d.failsafe


def test_none_detected_both_fallback(sup):  # F8
    d = sup.decide(1050.0, result(1050.0, man=None, tent=None), status(1050.0))
    assert d.source == {"mannequin": "fallback", "tent": "fallback"}
    assert d.drop_targets == FALLBACK


def test_no_result_both_fallback_always_two_targets(sup):
    d = sup.decide(1050.0, None, status(1050.0))
    assert set(d.drop_targets) == {"mannequin", "tent"}
    assert d.drop_targets == FALLBACK
    assert "NO_RESULT_BY_DEADLINE" in d.failsafe


@pytest.mark.parametrize("kw,needle", [
    ({"conf": 0.3}, "pewność"),
    ({"r95": 14.0}, "R95"),
    ({"n": 1}, "obserwacje"),
])
def test_unreliable_target_goes_to_fallback(sup, kw, needle):
    d = sup.decide(1050.0, result(1050.0, **kw), status(1050.0))
    assert d.source == {"mannequin": "fallback", "tent": "fallback"}
    assert any(needle in r for r in d.reasons)


def test_target_outside_zone(sup):
    far = (52.2420, 16.2340)          # ok. 300 m na północ od strefy
    d = sup.decide(1050.0, result(1050.0, man=far), status(1050.0))
    assert d.source["mannequin"] == "fallback" and d.source["tent"] == "vision"
    assert any("poza strefą" in r for r in d.reasons)


def test_target_just_outside_zone_within_margin(sup):
    # 5 m na zachód od zachodniego narożnika (52.2385992, 16.2327826): w marginesie 15 m
    near = (52.2385992, 16.2327826 - 5.0 / (111320 * 0.6125))
    ok, why = sup.reliable("mannequin", tgt("mannequin", near))
    assert ok, why


def test_nan_target_unreliable(sup):
    ok, why = sup.reliable("tent", tgt("tent", (float("nan"), 16.23)))
    assert not ok and "niepełne" in why


# ---------------------------------------------------------------------- limity czasu
def test_no_frames_timeout_logged_once(sup):  # F1
    st = status(1000.0 + 30, frame_age=None, frames=0)
    assert sup.poll(1030.0, st) == "CAMERA_NO_FRAMES"
    assert sup.poll(1031.0, st) == "CAMERA_NO_FRAMES"
    ev = [r for r in sup.events.kinds("failsafe") if r["type"] == "CAMERA_NO_FRAMES"]
    assert len(ev) == 1
    d = sup.decide(1031.0, None, st)
    assert d.drop_targets == FALLBACK
    assert "CAMERA_NO_FRAMES" in d.failsafe and "NO_RESULT_BY_DEADLINE" in d.failsafe


def test_no_frames_not_before_timeout(sup):
    st = status(1005.0, frame_age=None, frames=0)
    assert sup.poll(1005.0, st) == "ok"


def test_frames_resume_after_gap(sup):
    assert sup.poll(1030.0, status(1030.0, frame_age=20)) == "CAMERA_NO_FRAMES"
    assert sup.poll(1031.0, status(1031.0, frame_age=0.5)) == "ok"
    assert sup.no_frames_since is None


class FakeProc:
    def __init__(self):
        self.alive, self.exitcode, self.calls = True, None, []

    def is_alive(self):
        return self.alive

    def terminate(self):
        self.calls.append("terminate")
        self.alive, self.exitcode = False, -15

    def kill(self):
        self.calls.append("kill")

    def join(self, t=None):
        pass


def test_stale_heartbeat_kills_process_permanent_failure(sup):  # F5
    p = FakeProc()
    assert sup.poll(1040.0, status(1040.0, hb_age=6.0), proc=p) == "VISION_HANG"
    assert p.calls == ["terminate"] and sup.killed
    # bez restartu: nawet świeży stan nie przywraca wizji
    assert sup.health(1041.0, status(1041.0)) == "VISION_HANG"
    d = sup.decide(1041.0, None, None)
    assert d.drop_targets == FALLBACK and "VISION_HANG" in d.failsafe
    assert sup.events.kinds("failsafe")[0]["type"] == "VISION_HANG"


def test_heartbeat_within_limit_ok(sup):
    assert sup.poll(1040.0, status(1040.0, hb_age=4.0), proc=FakeProc()) == "ok"


def test_crash_uses_last_result_before_failure(sup):
    good = result(1020.0)
    sup.poll(1020.0, status(1020.0), result=good)
    assert sup.poll(1030.0, status(1030.0, alive=False)) == "VISION_CRASH"
    d = sup.decide(1050.0, None, None)
    assert d.source == {"mannequin": "vision", "tent": "vision"}
    assert "VISION_CRASH" in d.failsafe


def test_crash_without_using_old_result():
    s = VisionSupervisor({"use_result_after_failure": False}, ZONE, FALLBACK)
    s.start(1000.0)
    s.poll(1020.0, status(1020.0), result=result(1020.0))
    s.poll(1030.0, status(1030.0, alive=False))
    assert s.decide(1050.0, None, None).drop_targets == FALLBACK


def test_no_status_at_all_is_failure(sup):
    assert sup.poll(1010.0, None) == "VISION_NO_STATUS"


def test_deadline_bounded_by_time_left(sup):
    assert sup.deadline(2000.0, 100.0) == pytest.approx(2000.0 + DEFAULTS["decision_max_wait_s"])
    assert sup.deadline(2000.0, 15.0) == pytest.approx(2000.0 + 15.0 - 6.0 - 4.0)
    assert sup.deadline(2000.0, 3.0) == pytest.approx(2000.0)
    # SITL x4: zapas 30 - 10 = 20 s czasu autopilota = 5 s rzeczywistych
    assert sup.deadline(2000.0, 30.0, rate=4.0) == pytest.approx(2005.0)


def test_ready_conditions(sup):
    dl = 1060.0
    assert not sup.ready(1050.0, None, dl)
    assert not sup.ready(1050.0, result(1050.0, tent=None), dl)
    assert sup.ready(1050.0, result(1050.0), dl)
    assert sup.ready(1060.0, None, dl)
    sup.poll(1050.0, status(1050.0, alive=False))
    assert sup.ready(1051.0, None, dl)


# ---------------------------------------------------------------------- konfiguracja i zdarzenia
def test_config_unknown_key_rejected():
    with pytest.raises(ValueError):
        supervisor_config({"supervisor": {"min_conff": 0.5}})


def test_config_override_and_full_config():
    c = supervisor_config({"supervisor": {"max_r95_m": 8.0}, "camera": {}})
    assert c["max_r95_m"] == 8.0 and c["min_obs"] == DEFAULTS["min_obs"]


def test_missing_fallback_rejected():
    with pytest.raises(ValueError):
        VisionSupervisor(None, ZONE, {"mannequin": FALLBACK["mannequin"]})


def test_decision_event_written(sup):
    sup.decide(1050.0, result(1050.0, tent=None), status(1050.0))
    ev = sup.events.kinds("vision_decision")[-1]
    assert ev["source"] == {"mannequin": "vision", "tent": "fallback"}
    assert "FALLBACK_TENT" in ev["failsafe"]


# ---------------------------------------------------------------------- prawdziwy proces: zawieszenie -> zabicie
def _hanging_worker(inj, q):
    q.put(("hb", time.time()))
    inj.before_detect()           # zawiesza się na zawsze
    q.put(("hb", time.time()))    # nie dochodzi


def test_real_hung_process_detected_and_killed():
    ctx = mp.get_context("spawn")
    q = ctx.Queue()
    inj = FaultInjector(FaultConfig(detector_hang_s=0.0)).arm()
    p = ctx.Process(target=_hanging_worker, args=(inj, q), daemon=True)
    p.start()
    try:
        _, hb = q.get(timeout=60)
        s = VisionSupervisor({"heartbeat_timeout_s": 1.0, "kill_timeout_s": 2.0}, ZONE, FALLBACK)
        s.start(hb)
        t_end = time.time() + 30
        h = "ok"
        while h == "ok" and time.time() < t_end:
            time.sleep(0.2)
            h = s.poll(time.time(), VisionStatus(heartbeat_t=hb, last_frame_t=hb, alive=p.is_alive()), proc=p)
        assert h == "VISION_HANG"
        p.join(5)
        assert not p.is_alive()
        assert s.decide(time.time()).drop_targets == FALLBACK
    finally:
        if p.is_alive():
            p.kill()


def test_kill_process_already_dead():
    p = FakeProc()
    p.alive, p.exitcode = False, 1
    assert "już zakończony" in kill_process(p)
