"""Testy wstrzykiwania awarii: flagi, kamera/strumień (brak, uszkodzone, zawieszenie), proces wizji
(zawieszenie, wyjątek, exit 1), brak jednej klasy / obu."""
import argparse
import multiprocessing as mp
import pickle
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etap3.faults import (FaultConfig, FaultInjector, InjectedCrash, add_cli_args, from_args,  # noqa: E402
                          parse_argv)
from etap3.vision_supervisor import kill_process  # noqa: E402


class Clock:
    def __init__(self, t=100.0):
        self.t = t

    def __call__(self):
        return self.t


def inj(clock=None, **kw):
    c = clock or Clock()
    return FaultInjector(FaultConfig(**kw), clock=c).arm(c.t), c


# ---------------------------------------------------------------------- flagi
def test_cli_roundtrip():
    argv = ["--inject-no-frames-s", "5", "--inject-corrupt-frames", "black", "--inject-corrupt-from-s", "2",
            "--inject-detector-crash-s", "7", "--inject-crash-mode", "exit", "--inject-drop-class", "tent",
            "--inject-stream-hang-s", "3", "--inject-detector-hang-s", "9"]
    cfg = parse_argv(argv + ["--speedup", "4"])          # obce flagi ignorowane
    assert cfg.no_frames_s == 5 and cfg.corrupt_frames == "black" and cfg.crash_mode == "exit"
    assert cfg.drop_class == ["tent"] and cfg.active
    assert parse_argv(cfg.to_argv()) == cfg


def test_cli_all_classes_and_defaults():
    p = add_cli_args(argparse.ArgumentParser())
    cfg = from_args(p.parse_args(["--inject-drop-class", "all"]))
    assert cfg.drop_class == ["mannequin", "tent"]
    assert not from_args(p.parse_args([])).active


@pytest.mark.parametrize("kw", [{"corrupt_frames": "blurry"}, {"crash_mode": "segv"}, {"drop_class": ["car"]},
                                {"no_frames_s": -1.0}])
def test_invalid_config_rejected(kw):
    with pytest.raises(ValueError):
        FaultConfig(**kw)


def test_inactive_injector_is_transparent():
    i, c = inj()
    f = {"frame_id": 1, "image_path": "x.jpg"}
    assert i.filter_frame(f) is f
    i.before_detect()
    assert i.filter_targets({"tent": 1}) == {"tent": 1}


def test_not_armed_does_nothing():
    i = FaultInjector(FaultConfig(no_frames_s=0.0))
    assert i.filter_frame({"image_path": "x"}) is not None


# ---------------------------------------------------------------------- kamera / strumień
def test_no_frames_from_t():
    i, c = inj(no_frames_s=10.0)
    f = {"frame_id": 1, "image_path": "x.jpg"}
    c.t = 105.0
    assert i.filter_frame(f) is f
    c.t = 110.0
    assert i.filter_frame(f) is None and i.n_dropped_frames == 1


def _jpeg(tmp_path):
    PIL = pytest.importorskip("PIL.Image")
    p = tmp_path / "IMG_1.jpg"
    PIL.new("RGB", (64, 48), (200, 120, 40)).save(p, "JPEG")
    return p, PIL


def test_truncated_frame(tmp_path):
    src = tmp_path / "IMG_1.jpg"
    src.write_bytes(b"\xff\xd8" + b"x" * 3000 + b"\xff\xd9")
    i, c = inj(corrupt_frames="truncated")
    i.tmp_dir = tmp_path / "bad"
    out = i.filter_frame({"frame_id": 1, "image_path": str(src)})
    data = Path(out["image_path"]).read_bytes()
    assert len(data) < src.stat().st_size and not data.endswith(b"\xff\xd9")
    assert Path(src).stat().st_size == 3004          # oryginał nietknięty


def test_black_frame(tmp_path):
    src, PIL = _jpeg(tmp_path)
    i, c = inj(corrupt_frames="black")
    i.tmp_dir = tmp_path / "bad"
    out = i.filter_frame({"frame_id": 1, "image_path": str(src)})
    with PIL.open(out["image_path"]) as im:
        assert im.size == (64, 48) and max(im.convert("L").getextrema()) <= 8


def test_corrupt_from_t_and_dataclass_frame(tmp_path):
    from dataclasses import dataclass

    @dataclass
    class Frame:
        frame_id: int
        image_path: str

    src = tmp_path / "a.jpg"
    src.write_bytes(b"\xff\xd8" + b"y" * 300)
    i, c = inj(corrupt_frames="truncated", corrupt_from_s=5.0)
    i.tmp_dir = tmp_path / "bad"
    f = Frame(1, str(src))
    assert i.filter_frame(f) is f
    c.t = 106.0
    g = i.filter_frame(f)
    assert isinstance(g, Frame) and g.image_path != f.image_path and i.n_corrupted_frames == 1


def test_stream_hang_blocks_until_stop():
    c = Clock()
    i = FaultInjector(FaultConfig(stream_hang_s=0.0), clock=c).arm(c.t)
    stop = threading.Event()
    done = []
    th = threading.Thread(target=lambda: done.append(i.maybe_hang_stream(stop, poll_s=0.02)), daemon=True)
    th.start()
    time.sleep(0.3)
    assert th.is_alive() and not done
    stop.set()
    th.join(2)
    assert done == [True]


def test_stream_hang_not_yet():
    i, c = inj(stream_hang_s=50.0)
    assert i.maybe_hang_stream(threading.Event()) is False


# ---------------------------------------------------------------------- proces wizji
def test_detector_crash_exception():
    i, c = inj(detector_crash_s=3.0)
    i.before_detect()
    c.t = 103.0
    with pytest.raises(InjectedCrash):
        i.before_detect()


def _detect_worker(inj, q):
    q.put("start")
    q.close()
    q.join_thread()         # "start" musi wyjść z kolejki przed os._exit (bez opróżniania wątku podającego)
    inj.before_detect()
    q.put("after")


def _run_proc(cfg):
    ctx = mp.get_context("spawn")
    q = ctx.Queue()
    p = ctx.Process(target=_detect_worker, args=(FaultInjector(cfg).arm(), q), daemon=True)
    p.start()
    assert q.get(timeout=60) == "start"
    return p, q


def test_detector_crash_exit_process():
    p, q = _run_proc(FaultConfig(detector_crash_s=0.0, crash_mode="exit"))
    p.join(30)
    assert p.exitcode == 1


def test_detector_crash_exception_process():
    p, q = _run_proc(FaultConfig(detector_crash_s=0.0))
    p.join(30)
    assert p.exitcode not in (0, None)


def test_detector_hang_process_then_killed():
    p, q = _run_proc(FaultConfig(detector_hang_s=0.0))
    time.sleep(1.0)
    assert p.is_alive() and q.empty()
    info = kill_process(p, 2.0)
    assert not p.is_alive() and "zabity" in info


def test_injector_picklable():
    i = FaultInjector(FaultConfig(drop_class=["tent"]), clock=lambda: 5.0).arm()
    j = pickle.loads(pickle.dumps(i))
    assert j.cfg == i.cfg and j.t0 == 5.0 and callable(j.clock)


# ---------------------------------------------------------------------- brak klas
def test_drop_one_class_detections_and_targets():
    i, c = inj(drop_class=["tent"])
    dets = [{"cls": "tent"}, {"cls": "mannequin"}, {"class": "tent"}]
    assert i.filter_detections(dets) == [{"cls": "mannequin"}] and i.n_dropped_detections == 2
    assert i.filter_targets({"mannequin": "M", "tent": "T"}) == {"mannequin": "M", "tent": None}


def test_drop_both_classes():
    i, c = inj(drop_class=["all"])

    class D:
        def __init__(self, cls):
            self.cls = cls

    assert i.filter_detections([D("tent"), D("mannequin")]) == []
    assert i.filter_targets({"mannequin": "M", "tent": "T"}) == {"mannequin": None, "tent": None}
