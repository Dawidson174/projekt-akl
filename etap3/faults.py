"""Wstrzykiwanie awarii kamery i wizji (testy failsafe, karta projektu rozdz. 4.1).

Flagi linii poleceń (przekazywane przez run_integrated.sh do programu misji i dalej do procesu wizji):

    --inject-no-frames-s T          od T s: kamera nie podaje klatek (awaria kamery)            [F1: T=0]
    --inject-corrupt-frames KIND    klatki uszkodzone: truncated (ucięty JPEG) | black (czarna klatka)
    --inject-corrupt-from-s T       od kiedy klatki są uszkodzone (domyślnie 0)
    --inject-stream-hang-s T        od T s: odczyt strumienia blokuje się (zawieszenie strumienia)
    --inject-detector-hang-s T      od T s: proces detekcji zawiesza się (sleep bez końca)     [F5]
    --inject-detector-crash-s T     od T s: awaria procesu detekcji
    --inject-crash-mode MODE        exception (wyjątek, domyślnie) | exit (os._exit(1))
    --inject-drop-class CLS         wizja „nie widzi” klasy: mannequin | tent | all (powtarzalna)  [F7: tent, F8: all]

Czas T w sekundach rzeczywistych od `arm(t0)` (program misji wywołuje arm() na początku SEARCH, t0 = time.time()
przekazywany do procesu wizji, więc oba procesy liczą od tej samej chwili).

Punkty zaczepienia:
  - ReplayFrameSource:   `frame = inj.filter_frame(frame)` (None = brak klatki), `inj.maybe_hang_stream(stop)`,
  - proces wizji:        `inj.before_detect()` (zawieszenie / awaria), `dets = inj.filter_detections(dets)`,
                         `targets = inj.filter_targets(targets)`.
Każde zadziałanie awarii jest logowane raz (moduł `faults`, WARNING), żeby log pokazywał chwilę wstrzyknięcia.
"""
from __future__ import annotations

import argparse
import copy
import dataclasses
import os
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from etap2.e1 import get_logger

log = get_logger("faults")

CLASSES = ("mannequin", "tent")
CORRUPT_KINDS = ("truncated", "black")
CRASH_MODES = ("exception", "exit")


class InjectedCrash(RuntimeError):
    """Wstrzyknięta awaria procesu detekcji."""


@dataclass
class FaultConfig:
    no_frames_s: float | None = None
    corrupt_frames: str | None = None
    corrupt_from_s: float = 0.0
    stream_hang_s: float | None = None
    detector_hang_s: float | None = None
    detector_crash_s: float | None = None
    crash_mode: str = "exception"
    drop_class: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.corrupt_frames is not None and self.corrupt_frames not in CORRUPT_KINDS:
            raise ValueError(f"--inject-corrupt-frames: {self.corrupt_frames!r} nie w {CORRUPT_KINDS}")
        if self.crash_mode not in CRASH_MODES:
            raise ValueError(f"--inject-crash-mode: {self.crash_mode!r} nie w {CRASH_MODES}")
        dc = []
        for c in self.drop_class or []:
            if c == "all":
                dc += list(CLASSES)
            elif c in CLASSES:
                dc.append(c)
            else:
                raise ValueError(f"--inject-drop-class: {c!r} nie w {CLASSES + ('all',)}")
        self.drop_class = sorted(set(dc))
        for k in ("no_frames_s", "corrupt_from_s", "stream_hang_s", "detector_hang_s", "detector_crash_s"):
            v = getattr(self, k)
            if v is not None and v < 0:
                raise ValueError(f"{k} < 0")

    @property
    def active(self) -> bool:
        return (any(getattr(self, k) is not None for k in ("no_frames_s", "corrupt_frames", "stream_hang_s",
                                                           "detector_hang_s", "detector_crash_s"))
                or bool(self.drop_class))

    def describe(self) -> str:
        parts = []
        if self.no_frames_s is not None:
            parts.append(f"brak klatek od {self.no_frames_s:g} s")
        if self.corrupt_frames:
            parts.append(f"klatki uszkodzone ({self.corrupt_frames}) od {self.corrupt_from_s:g} s")
        if self.stream_hang_s is not None:
            parts.append(f"zawieszenie strumienia od {self.stream_hang_s:g} s")
        if self.detector_hang_s is not None:
            parts.append(f"zawieszenie detekcji od {self.detector_hang_s:g} s")
        if self.detector_crash_s is not None:
            parts.append(f"awaria procesu detekcji ({self.crash_mode}) od {self.detector_crash_s:g} s")
        if self.drop_class:
            parts.append(f"brak wykrycia klas: {', '.join(self.drop_class)}")
        return "; ".join(parts) if parts else "brak"

    def to_argv(self) -> list[str]:
        """Flagi odpowiadające tej konfiguracji (do przekazania dalej)."""
        a = []
        for k, flag in (("no_frames_s", "--inject-no-frames-s"), ("stream_hang_s", "--inject-stream-hang-s"),
                        ("detector_hang_s", "--inject-detector-hang-s"),
                        ("detector_crash_s", "--inject-detector-crash-s")):
            if getattr(self, k) is not None:
                a += [flag, f"{getattr(self, k):g}"]
        if self.corrupt_frames:
            a += ["--inject-corrupt-frames", self.corrupt_frames, "--inject-corrupt-from-s", f"{self.corrupt_from_s:g}"]
        if self.detector_crash_s is not None and self.crash_mode != "exception":
            a += ["--inject-crash-mode", self.crash_mode]
        for c in self.drop_class:
            a += ["--inject-drop-class", c]
        return a


def add_cli_args(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
    g = p.add_argument_group("wstrzykiwanie awarii (failsafe 4.1)")
    g.add_argument("--inject-no-frames-s", type=float, metavar="T", help="od T s kamera nie podaje klatek")
    g.add_argument("--inject-corrupt-frames", choices=CORRUPT_KINDS, help="klatki uszkodzone")
    g.add_argument("--inject-corrupt-from-s", type=float, default=0.0, metavar="T")
    g.add_argument("--inject-stream-hang-s", type=float, metavar="T", help="od T s odczyt strumienia się blokuje")
    g.add_argument("--inject-detector-hang-s", type=float, metavar="T", help="od T s proces detekcji się zawiesza")
    g.add_argument("--inject-detector-crash-s", type=float, metavar="T", help="od T s awaria procesu detekcji")
    g.add_argument("--inject-crash-mode", choices=CRASH_MODES, default="exception")
    g.add_argument("--inject-drop-class", action="append", default=[], metavar="CLS",
                   help="wizja nie widzi klasy: mannequin | tent | all (można powtórzyć)")
    return p


def from_args(ns) -> FaultConfig:
    return FaultConfig(no_frames_s=ns.inject_no_frames_s, corrupt_frames=ns.inject_corrupt_frames,
                       corrupt_from_s=ns.inject_corrupt_from_s, stream_hang_s=ns.inject_stream_hang_s,
                       detector_hang_s=ns.inject_detector_hang_s, detector_crash_s=ns.inject_detector_crash_s,
                       crash_mode=ns.inject_crash_mode, drop_class=list(ns.inject_drop_class or []))


def parse_argv(argv: list[str]) -> FaultConfig:
    p = add_cli_args(argparse.ArgumentParser(add_help=False))
    ns, _ = p.parse_known_args(argv)
    return from_args(ns)


class FaultInjector:
    """Stan wstrzykiwania w jednym procesie. Obiekt (z FaultConfig i t0) można przekazać do procesu `spawn`."""

    def __init__(self, cfg: FaultConfig | None = None, t0: float | None = None, clock=time.time,
                 tmp_dir: str | Path | None = None):
        self.cfg = cfg or FaultConfig()
        self.t0 = t0
        self.clock = clock
        self.tmp_dir = Path(tmp_dir) if tmp_dir else None
        self._fired: set[str] = set()
        self.n_dropped_frames = 0
        self.n_corrupted_frames = 0
        self.n_dropped_detections = 0

    def __getstate__(self):  # zegar nie musi być picklowalny
        d = dict(self.__dict__)
        d["clock"] = None
        return d

    def __setstate__(self, d):
        self.__dict__.update(d)
        self.clock = time.time

    # ------------------------------------------------------------------ czas
    def arm(self, t0: float | None = None):
        self.t0 = self.clock() if t0 is None else t0
        if self.cfg.active:
            log.warning(f"Wstrzykiwanie awarii aktywne: {self.cfg.describe()} (t0={self.t0:.3f})")
        return self

    def elapsed(self) -> float | None:
        return None if self.t0 is None else self.clock() - self.t0

    def _on(self, at_s: float | None) -> bool:
        e = self.elapsed()
        return at_s is not None and e is not None and e >= at_s

    def _fire(self, key: str, msg: str):
        if key not in self._fired:
            self._fired.add(key)
            log.warning(f"AWARIA WSTRZYKNIĘTA [{key}] t={self.elapsed():.1f} s: {msg}")

    # ------------------------------------------------------------------ kamera / strumień
    def filter_frame(self, frame):
        """Dla ReplayFrameSource. None => klatka nie powstała. Uszkodzona => kopia z image_path na zły plik."""
        if frame is None:
            return None
        if self._on(self.cfg.no_frames_s):
            self._fire("no_frames", "kamera nie podaje klatek")
            self.n_dropped_frames += 1
            return None
        if self.cfg.corrupt_frames and self._on(self.cfg.corrupt_from_s) and _get(frame, "image_path"):
            self._fire("corrupt_frames", f"klatki uszkodzone ({self.cfg.corrupt_frames})")
            self.n_corrupted_frames += 1
            return self._corrupt(frame)
        return frame

    def _tmp(self) -> Path:
        if self.tmp_dir is None:
            self.tmp_dir = Path(tempfile.mkdtemp(prefix="akl_faults_"))
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        return self.tmp_dir

    def _corrupt(self, frame):
        src = Path(_get(frame, "image_path"))
        dst = self._tmp() / f"{self.cfg.corrupt_frames}_{src.name}"
        if self.cfg.corrupt_frames == "truncated":
            data = src.read_bytes()
            dst.write_bytes(data[: max(1, len(data) // 3)])
        else:
            write_black_jpeg(src, dst)
        return _with(frame, image_path=str(dst))

    def stream_hung(self) -> bool:
        """Nieblokująca wersja zawieszenia strumienia (kamera w pętli programu misji: pętla nie może stanąć,
        więc od stream_hang_s strumień po prostu nie oddaje klatek ani sygnału końca)."""
        if self._on(self.cfg.stream_hang_s):
            self._fire("stream_hang", "odczyt strumienia zawieszony (brak klatek bez sygnału końca)")
            return True
        return False

    def maybe_hang_stream(self, stop: threading.Event | None = None, poll_s: float = 0.2) -> bool:
        """Blokuje odczyt strumienia od stream_hang_s (do ustawienia `stop`). True, jeśli zawieszenie trwało."""
        if not self._on(self.cfg.stream_hang_s):
            return False
        self._fire("stream_hang", "odczyt strumienia zablokowany")
        stop = stop or threading.Event()
        while not stop.wait(poll_s):
            pass
        return True

    # ------------------------------------------------------------------ proces wizji
    def before_detect(self):
        """Wołane w procesie wizji przed detekcją każdej klatki."""
        if self._on(self.cfg.detector_crash_s):
            self._fire("detector_crash", f"awaria procesu detekcji ({self.cfg.crash_mode})")
            if self.cfg.crash_mode == "exit":
                _flush_logs()
                os._exit(1)
            raise InjectedCrash("wstrzyknięta awaria procesu detekcji")
        if self._on(self.cfg.detector_hang_s):
            self._fire("detector_hang", "proces detekcji zawieszony (sleep bez końca)")
            _flush_logs()
            while True:
                time.sleep(3600)

    def filter_detections(self, dets: list, cls_of=None) -> list:
        """Usuwa detekcje klas z --inject-drop-class. cls_of(d) -> nazwa klasy (domyślnie pole cls / class)."""
        if not self.cfg.drop_class:
            return dets
        cls_of = cls_of or _cls_of
        out = [d for d in dets if cls_of(d) not in self.cfg.drop_class]
        if len(out) != len(dets):
            self._fire("drop_class", f"usunięte detekcje klas {self.cfg.drop_class}")
            self.n_dropped_detections += len(dets) - len(out)
        return out

    def filter_targets(self, targets: dict) -> dict:
        """Cele z wizji bez klas z --inject-drop-class (None dla tych klas)."""
        if not self.cfg.drop_class:
            return targets
        out = dict(targets)
        for c in self.cfg.drop_class:
            if out.get(c) is not None:
                self._fire("drop_class", f"usunięte cele klas {self.cfg.drop_class}")
            out[c] = None
        return out


# ---------------------------------------------------------------------- pomocnicze
def _get(obj, name):
    return obj[name] if isinstance(obj, dict) else getattr(obj, name)


def _with(obj, **kw):
    if isinstance(obj, dict):
        return {**obj, **kw}
    if dataclasses.is_dataclass(obj):
        return dataclasses.replace(obj, **kw)
    o = copy.copy(obj)
    for k, v in kw.items():
        setattr(o, k, v)
    return o


def _cls_of(d):
    """Nazwa klasy detekcji: class_name (detektor Etapu 1), cls / class (gdy napis)."""
    get = d.get if isinstance(d, dict) else (lambda k, default=None: getattr(d, k, default))
    for k in ("class_name", "cls", "class"):
        v = get(k)
        if isinstance(v, str):
            return v
    return None


def _flush_logs():
    import logging
    for h in logging.getLogger("akl").handlers:
        try:
            h.flush()
        except Exception:
            pass


def write_black_jpeg(src: Path, dst: Path):
    """Czarna klatka JPEG o rozmiarze zdjęcia źródłowego (Pillow, a bez niego OpenCV)."""
    try:
        from PIL import Image
        with Image.open(src) as im:
            size = im.size
        Image.new("RGB", size, (0, 0, 0)).save(dst, "JPEG")
    except ImportError:
        import cv2
        import numpy as np
        im = cv2.imread(str(src))
        h, w = (im.shape[:2] if im is not None else (1080, 1920))
        cv2.imwrite(str(dst), np.zeros((h, w, 3), np.uint8))
