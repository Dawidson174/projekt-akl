"""Testy integracji bez SITL: kamera (zdjęcia według pozycji samolotu), dostawca celów w pętli programu misji,
program misji bez dostawcy = Etap 2, proces wizji na prawdziwych zdjęciach (gdy dane są na dysku)."""
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etap3.camera import ReplayFrameSource, dist_m  # noqa: E402
from etap3.contracts import Frame, Pose, TargetEstimate, VisionResult, VisionStatus  # noqa: E402
from etap3.faults import FaultConfig, FaultInjector  # noqa: E402
from etap3.integration import VisionTargets, load_config  # noqa: E402

ZONE = [[52.2385992, 16.2327826], [52.2379620, 16.2361719], [52.2389828, 16.2366769], [52.2396200, 16.2332876]]
FALLBACK = {"mannequin": [52.2389503, 16.2338824], "tent": [52.2386317, 16.2355771]}
CAM = {"period_s": 1.0, "replay_max_dist_m": 30.0, "each_photo_once": True}
LAT0, LON0 = 52.2388, 16.2340
M_LAT = 1 / 111320.0
M_LON = 1 / (111320.0 * np.cos(np.radians(LAT0)))


def make_dataset(tmp_path, n=5, step_m=20.0):
    """Zdjęcia co step_m na wschód od (LAT0, LON0)."""
    d = tmp_path / "zdjecia_test"
    d.mkdir()
    rows = []
    for i in range(n):
        f = f"IMG_{i:03d}.jpg"
        (d / f).write_bytes(b"\xff\xd8x\xff\xd9")
        rows.append({"file": f, "lat": LAT0, "lon": LON0 + i * step_m * M_LON, "alt_msl_m": 140.0, "roll_deg": 1.0,
                     "pitch_deg": -2.0, "yaw_deg": 90.0, "pi_time": 1000.0 + i})
    (d / "telemetry.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    return d


def pose(east_m=0.0, north_m=0.0):
    return Pose(LAT0 + north_m * M_LAT, LON0 + east_m * M_LON, 140.0, 50.0, 0.0, 0.0, 90.0)


# ---------------------------------------------------------------------- kamera
def test_camera_nearest_photo_once_and_period(tmp_path):
    cam = ReplayFrameSource(make_dataset(tmp_path), CAM)
    f1 = cam.tick(10.0, pose(1.0))
    assert f1.file == "IMG_000.jpg" and f1.dist_m == pytest.approx(1.0, abs=0.1)
    assert cam.tick(10.5, pose(1.0)) is None                     # przed upływem okresu kamery
    f2 = cam.tick(11.0, pose(1.0))                               # IMG_000 już użyte -> następne najbliższe
    assert f2.file == "IMG_001.jpg" and f2.dist_m == pytest.approx(19.0, abs=0.2)
    assert f2.pose_photo.lat == pytest.approx(LAT0) and f2.pose_sitl.lon == pytest.approx(LON0 + M_LON)


def test_camera_no_photo_within_radius_is_empty_frame(tmp_path):
    cam = ReplayFrameSource(make_dataset(tmp_path), CAM)
    fr = cam.tick(10.0, pose(0.0, north_m=200.0))
    assert fr is not None and fr.image_path is None and cam.last_frame_t is not None
    assert cam.stats["frames_empty"] == 1 and cam.stats["frames_photo"] == 0


def test_camera_zone_report(tmp_path):
    cam = ReplayFrameSource(make_dataset(tmp_path), CAM)
    r = cam.zone_report((LAT0, LON0))
    assert r["n"] == 5 and r["min_m"] < 1 and r["max_m"] == pytest.approx(80.0, abs=0.5)


@pytest.mark.parametrize("cfg", [FaultConfig(no_frames_s=0.0), FaultConfig(stream_hang_s=0.0)],
                         ids=["no_frames", "stream_hang"])
def test_camera_injected_no_frames_and_stream_hang(tmp_path, cfg):
    cam = ReplayFrameSource(make_dataset(tmp_path), CAM, injector=FaultInjector(cfg).arm())
    assert cam.tick(10.0, pose(1.0)) is None
    assert cam.last_frame_t is None and cam.stats["frames_lost"] == 1


def test_camera_injected_corrupt_frame(tmp_path):
    inj = FaultInjector(FaultConfig(corrupt_frames="truncated"), tmp_dir=tmp_path / "bad").arm()
    cam = ReplayFrameSource(make_dataset(tmp_path), CAM, injector=inj)
    fr = cam.tick(10.0, pose(1.0))
    assert "bad" in fr.image_path and cam.stats["frames_corrupt"] == 1


def test_camera_missing_telemetry(tmp_path):
    with pytest.raises(FileNotFoundError):
        ReplayFrameSource(tmp_path, CAM)


# ---------------------------------------------------------------------- dostawca celów w pętli programu misji
class FakeProc:
    pid, exitcode = 1, None

    def is_alive(self):
        return True


class FakeClient:
    """Proces wizji bez procesu: po `need` klatkach zwraca oba cele (albo tylko manekina)."""

    def __init__(self, args, cfg, need=2, classes=("mannequin", "tent")):
        self.proc, self.status, self.result, self.error = FakeProc(), VisionStatus(), None, None
        self.frames, self.need, self.classes = [], need, classes
        self.sent = self.dropped = self.n_results = 0
        self.armed = None

    def start(self):
        return True

    def arm_faults(self, t0):
        self.armed = t0

    def submit(self, fr):
        self.frames.append(fr)
        self.sent += 1

    def poll(self, timeout=0.0):
        self.status = VisionStatus(heartbeat_t=time.time(), frames_in=len(self.frames))
        if len(self.frames) >= self.need and self.result is None:
            t = {k: None for k in ("mannequin", "tent")}
            t["mannequin"] = TargetEstimate("mannequin", 52.2388063, 16.2350174, 2.0, 2.3, 4.9, 0.82, 0.79, 7)
            if "tent" in self.classes:
                t["tent"] = TargetEstimate("tent", 52.238684, 16.2342993, 2.0, 2.4, 5.0, 0.9, 0.81, 6)
            self.result = VisionResult(t, self.status, time.time())
            self.n_results += 1

    stopped = False

    def current_status(self, last_frame_t):
        s = VisionStatus(**vars(self.status))
        s.last_frame_t = last_frame_t
        return s

    def stop(self):
        self.stopped = True


class Events:
    def __init__(self):
        self.recs = []

    def write(self, kind, **d):
        self.recs.append({"kind": kind, **d})


class FakeRunner:
    def __init__(self, rdir):
        self.rdir = rdir
        self.state = "TRANSIT"
        self.events = Events()
        self.result = {"exit": 0, "releases": [{"payload": 1, "target": "mannequin", "impact_miss_m": 1.2},
                                               {"payload": 2, "target": "tent", "impact_miss_m": 0.8}]}
        self.drop = None
        self.mission = SimpleNamespace(prefix_len=40)
        self.world = SimpleNamespace(zone_ll=np.array(ZONE), inp={
            "fallback_targets": FALLBACK, "targets": {"mannequin": [52.2384917, 16.2358389],
                                                      "tent": [52.2386840, 16.2342993]}})
        self.east = 0.0
        self.tel = SimpleNamespace(t_boot_s=100.0, lat=LAT0, lon=LON0, alt_msl=140.0, roll=0.0, pitch=0.0, yaw=90.0,
                                   mission_seq=30, groundspeed=14.0, state_str=lambda: "stan",
                                   snapshot=lambda: {"t": 1})

    def agl_now(self):
        return 50.0

    def _time_left_search(self):
        return 60.0

    def step(self):
        self.tel.t_boot_s += 1.0
        self.east += 20.0
        self.tel.lon = LON0 + self.east * M_LON
        self.provider.tick(self)


def run_flight(tmp_path, client_kw=None, faults=None):
    cfg3 = load_config()
    vt = VisionTargets(cfg3, make_dataset(tmp_path), faults or FaultConfig(),
                       worker_factory=lambda a, c: FakeClient(a, c, **(client_kw or {})))
    r = FakeRunner(tmp_path)
    r.provider = vt
    vt.start(r)
    vt.tick(r)
    assert vt.camera.stats["ticks"] == 0                          # przed SEARCH kamera nie działa
    r.state = "SEARCH"
    for _ in range(3):
        r.step()
    r.state = "DROP_UPDATE"
    d = vt.decide(r)
    s = vt.finish(r)
    return vt, r, d, s


def test_provider_full_cycle_both_from_vision(tmp_path):
    vt, r, d, s = run_flight(tmp_path)
    assert d.source == {"mannequin": "vision", "tent": "vision"}
    assert vt.client.armed is not None                            # czas awarii przekazany do procesu wizji
    assert [e for e in r.events.recs if e["kind"] == "photo"]     # moment zdjęcia z pełnym stanem samolotu
    assert (tmp_path / "integration.md").exists() and (tmp_path / "integration.json").exists()
    crit = {c["criterion"]: c["ok"] for c in s["criteria"]}
    assert crit["misja zakończona sukcesem (kod 0)"] and crit["oba cele z wizji"]
    assert crit["decyzja przed końcem przeszukiwania"]
    assert all(v is not False for v in crit.values()), s["criteria"]
    assert s["targets"]["mannequin"]["vision_vs_mission_input_m"] > 50   # znana rozbieżność manekina (66-99 m)
    assert r.result["vision"]["decision"]["source"]["tent"] == "vision"
    # po decyzji: proces wizji zatrzymany, nadzór i kamera nie działają (bez fałszywego CAMERA_NO_FRAMES)
    assert vt.client.stopped
    n = vt.camera.stats["ticks"]
    vt.sup.flags.clear()
    for _ in range(3):
        r.tel.t_boot_s += 30.0
        vt.tick(r)
    assert vt.camera.stats["ticks"] == n and not vt.sup.flags


def test_provider_one_class_missing(tmp_path):
    vt, r, d, s = run_flight(tmp_path, client_kw={"classes": ("mannequin",)}, faults=FaultConfig(drop_class=["tent"]))
    assert d.source == {"mannequin": "vision", "tent": "fallback"}
    assert d.drop_targets["tent"] == tuple(FALLBACK["tent"])
    crit = {c["criterion"]: c["ok"] for c in s["criteria"]}
    assert crit["oba cele z wizji"] is None                       # nie dotyczy przy wstrzykniętej awarii


def test_provider_no_result_waits_until_deadline(tmp_path):
    t0 = time.time()
    vt, r, d, s = run_flight(tmp_path, client_kw={"need": 10 ** 6})
    assert d.drop_targets == {k: tuple(v) for k, v in FALLBACK.items()}
    assert "NO_RESULT_BY_DEADLINE" in d.failsafe
    assert time.time() - t0 < vt.c["supervisor"]["decision_max_wait_s"] + 10
    crit = {c["criterion"]: c["ok"] for c in s["criteria"]}
    assert crit["oba cele z wizji"] is False                      # niespełnione kryterium raport pisze wprost
    assert "NIESPEŁNIONE" in (tmp_path / "integration.md").read_text(encoding="utf-8")


# ---------------------------------------------------------------------- Etap 2 bez zmian
def test_runner_without_provider_is_stage2():
    import inspect

    from etap2 import mission_runner
    sig = inspect.signature(mission_runner.Runner.__init__)
    assert sig.parameters["targets_provider"].default is None
    a = mission_runner.build_parser().parse_args([])
    assert a.mission == "full" and not hasattr(a, "dataset")


def test_builder_default_labels_unchanged_and_vision_labels():
    from etap2.mission_builder import MissionBuilder
    from etap2.tests.fixtures import cfg_for_tests, flat_terrain, make_input
    from etap2.world import build_world
    w = build_world(cfg_for_tests(), make_input(), terrain=flat_terrain())
    b = MissionBuilder(w)
    m0 = b.build(2, "input")
    assert {r["source"] for r in m0.info["releases"]} == {"cel z mission_input.yaml"}
    m1 = b.build(2, "input", detected={"mannequin": w.targets_ne["mannequin"]}, detected_label="cel z wizji")
    src = {r["target"]: r["source"] for r in m1.info["releases"]}
    assert src == {"mannequin": "cel z wizji", "tent": "punkt zapasowy"}


# ---------------------------------------------------------------------- proces wizji na prawdziwych zdjęciach
DS = ROOT / "zdjecia2"


@pytest.mark.skipif(not (DS / "telemetry.jsonl").exists(), reason="brak danych zdjecia2 (dane od prowadzącego)")
def test_vision_pipeline_real_photos_matches_stage1():
    from etap3.vision_worker import VisionPipeline
    ref = {t["class"]: t for t in json.loads((ROOT / "etap1/results/zdjecia2/targets.json").read_text())["targets"]}
    vp = VisionPipeline(str(ROOT / "etap1/config.yaml"), str(DS))
    files = ref["mannequin"]["files"] + ref["tent"]["files"]
    for i, f in enumerate(files):
        vp.process(Frame(i, str(DS / f), None, None, 0.0, t=time.time(), file=f))
    for k in ("mannequin", "tent"):
        t = vp.targets[k]
        assert t is not None and t.n_obs == ref[k]["n_obs"]
        assert float(dist_m(t.lat, t.lon, ref[k]["lat"], ref[k]["lon"])) < 0.5
    assert vp.status.frames_processed == len(files)


def test_vision_resources_sampling(tmp_path):
    import os
    vt = VisionTargets(load_config(), make_dataset(tmp_path), FaultConfig())
    vt.client = SimpleNamespace(proc=SimpleNamespace(pid=os.getpid()))
    for k in range(4):
        vt._sample_resources(1000.0 + 1.1 * k)
    r = vt.resources()
    assert r["samples"] == 3 and r["rss_max_mb"] > 10 and r["cpu_max_pct"] >= 0


def test_abort_before_decision_stops_supervision(tmp_path):  # F10: failsafe baterii w czasie przeszukiwania
    vt = VisionTargets(load_config(), make_dataset(tmp_path), FaultConfig(),
                       worker_factory=lambda a, c: FakeClient(a, c, need=10 ** 6))
    r = FakeRunner(tmp_path)
    r.provider = vt
    vt.start(r)
    r.state = "SEARCH"
    r.step()
    r.state = "ABORT_RTL_LAND"
    for _ in range(5):
        r.tel.t_boot_s += 30.0
        vt.tick(r)
    assert vt.ended == "ABORT_RTL_LAND" and vt.client.stopped and not vt.sup.flags
    r.state, r.result["exit"], r.result["releases"] = "LANDED", 2, []
    r.result["failsafe"] = [{"type": "battery_low"}]
    s = vt.finish(r)
    crit = {c["criterion"]: c["ok"] for c in s["criteria"]}
    assert crit["przerwanie misji przez failsafe i lądowanie na pasie (kod 2)"] is True
    assert crit["oba cele z wizji"] is None and crit["przewidywany błąd trafienia"] is None


def test_finalize_report_uses_stage2_release_assessment(tmp_path):
    from etap3.integration import finalize_report
    vt, r, d, s = run_flight(tmp_path)
    s["releases"][1]["impact_miss_m"] = 8.8                       # ocena orientacyjna (przerwa danych)
    (tmp_path / "integration.json").write_text(json.dumps(s), encoding="utf-8")
    (tmp_path / "report_summary.json").write_text(json.dumps({"releases": [
        {"payload": 1, "target": "tent", "impact_miss_m": 0.5, "state_source": "program"},
        {"payload": 2, "target": "mannequin", "impact_miss_m": 0.3, "state_source": ".BIN"}]}), encoding="utf-8")
    f = finalize_report(tmp_path)
    crit = {c["criterion"]: c for c in f["criteria"]}
    assert crit["przewidywany błąd trafienia <= 5 m"]["ok"] is True
    assert "0.3 m" in crit["przewidywany błąd trafienia <= 5 m"]["detail"]
    assert "NIESPEŁNIONE" not in (tmp_path / "integration.md").read_text(encoding="utf-8")


def test_test_scenario_config_counts_as_injected(tmp_path):
    cfg3 = load_config(ROOT / "etap3/variants/f9_niewiarygodne.yaml")
    assert cfg3["supervisor"]["max_r95_m"] == 2.0 and cfg3["test_scenario"].startswith("F9")
    vt = VisionTargets(cfg3, make_dataset(tmp_path), FaultConfig(),
                       worker_factory=lambda a, c: FakeClient(a, c))
    r = FakeRunner(tmp_path)
    r.provider = vt
    vt.start(r)
    r.state = "SEARCH"
    for _ in range(3):
        r.step()
    r.state = "DROP_UPDATE"
    d = vt.decide(r)
    assert d.source == {"mannequin": "fallback", "tent": "fallback"}       # R95 ok. 5 m > 2 m
    s = vt.finish(r)
    crit = {c["criterion"]: c["ok"] for c in s["criteria"]}
    assert crit["oba cele z wizji"] is None and s["faults"].startswith("F9")
