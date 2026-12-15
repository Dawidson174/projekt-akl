"""Proces wizji: detekcja -> geolokalizacja -> łączenie w cele, przyrostowo, w osobnym procesie (multiprocessing, spawn).

Kod Etapu 1 bez kopiowania: detektor (`etap1/src/detect.py`, albo ONNX Runtime z `detect_ort.py`, gdy tak ustawiono
w etap1/config.yaml), telemetria i filtr zdjęć, projekcja i Monte Carlo (`geo.py`), łączenie (`fuse.py`).
Geolokalizacja używa telemetrii zdjęcia z przelotu (poza z metadanych zdjęcia, z korektą opóźnienia jak w Etapie 1).

Komunikacja (dwie kolejki):
  wejście:  Frame (camera.py) albo "STOP",
  wyjście:  ("ready", info) po wczytaniu modelu, ("hb", VisionStatus) co <= heartbeat_period_s,
            ("result", VisionResult) po każdej klatce z detekcją, ("error", opis) przed zakończeniem po błędzie.
Heartbeat idzie z tej samej pętli co detekcja: zawieszenie detekcji zatrzymuje heartbeat (wykrywa to nadzór).
Log procesu: <katalog przebiegu>/vision.log (moduł `vision`), ten sam format co log programu misji.
"""
from __future__ import annotations

import logging
import math
import queue
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path

from .contracts import CLASSES, TargetEstimate, VisionResult, VisionStatus

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class WorkerArgs:
    etap1_config: str
    dataset: str
    run_dir: str
    injector: object = None
    heartbeat_period_s: float = 0.5
    console_level: int = logging.WARNING


# ============================================================================ proces wizji
def _setup_child_logging(a: WorkerArgs):
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from etap1.src import logger as L
    root = logging.getLogger("akl")
    if not root.handlers:
        root.setLevel(logging.DEBUG)
        root.propagate = False
        h = L.FlushingFileHandler(Path(a.run_dir) / "vision.log")
        h.setFormatter(L._Formatter())
        root.addHandler(h)
        c = logging.StreamHandler(sys.stderr)
        c.setLevel(a.console_level)
        c.setFormatter(L._Formatter())
        root.addHandler(c)
    return L.get_logger("vision")


def check_jpeg(path: str) -> str | None:
    """Prosta kontrola pliku: znaczniki początku i końca JPEG. Zwraca opis błędu albo None."""
    try:
        data = Path(path).read_bytes()
    except OSError as e:
        return f"nie można odczytać pliku: {e}"
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return "brak znacznika początku JPEG"
    if data.rstrip(b"\x00")[-2:] != b"\xff\xd9":
        return "ucięty JPEG (brak znacznika końca)"
    return None


class VisionPipeline:
    """Stan przetwarzania (poza samą pętlą procesu, żeby dało się go testować bez procesu)."""

    def __init__(self, etap1_config: str, dataset: str, injector=None, detector=None, log=None):
        import yaml
        from etap1.src import geo
        from etap1.src.calibrate import context
        from etap1.src.run_pipeline import load_mount
        self.log = log or logging.getLogger("akl.vision")
        cfg_path = Path(etap1_config).resolve()
        self.cfg_dir = cfg_path.parent
        self.cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
        self.inj = injector
        self.frame, self.terrain, self.cam = context(self.cfg, self.cfg_dir)
        self.mount = load_mount(self.cfg, self.cfg_dir)
        tel = geo.load_telemetry(Path(dataset), self.frame, self.terrain, latency_scale=self.mount.latency_scale)
        if self.cfg["altitude"]["source"] == "fixed":
            tel["agl_m"] = self.cfg["altitude"]["fixed_agl_m"]
        self.tel = geo.filter_images(tel, self.cfg["image_filter"])
        self.tel_by_file = {r.file: i for i, r in enumerate(self.tel.itertuples())}
        u = self.tel[self.tel.usable]
        self.gps_sys = float(u.gps_h_acc_m.median() / math.sqrt(2)) if len(u) else 1.0
        self.detector = detector if detector is not None else self._make_detector()
        self.geo_rows = []                 # zgeolokalizowane detekcje (DataFrame na klatkę)
        self.status = VisionStatus()
        self.targets: dict = {k: None for k in CLASSES}
        import numpy as np
        self.rng = np.random.default_rng(0)
        self.log.info(f"Wizja gotowa: {len(self.tel)} zdjęć w telemetrii przelotu, użytecznych {int(self.tel.usable.sum())}, "
                      f"błąd systematyczny GPS {self.gps_sys:.2f} m")

    def _make_detector(self):
        import numpy as np
        d = self.cfg["detector"]
        if d.get("backend", "ultralytics") == "onnxruntime":
            from etap1.src.detect_ort import OrtDetector
            return OrtDetector(str(self.cfg_dir / d["onnx_weights"]), d["conf"], d["iou"], d.get("threads", 0),
                               d["clahe"])
        from etap1.src.detect import Detector
        weights = str(self.cfg_dir / self.cfg["paths"]["model"])
        dummy = np.zeros((self.cam.height, self.cam.width, 3), np.uint8)
        try:
            det = Detector(weights, d["imgsz"], d["conf"], d["iou"], d["device"], d["clahe"])
            det(dummy)                                  # rozgrzewka (i sprawdzenie urządzenia)
        except Exception as e:
            self.log.error(f"Detektor na {d['device']} niedostępny ({e}) - CPU")
            det = Detector(weights, d["imgsz"], d["conf"], d["iou"], "cpu", d["clahe"])
            det(dummy)
        det.times_ms.clear()
        return det

    def process(self, fr) -> bool:
        """Jedna klatka. True, jeśli zmieniły się cele."""
        import cv2
        import numpy as np
        import pandas as pd
        from etap1.src import fuse, geo
        st = self.status
        if fr.image_path is None:
            return False
        st.frames_in += 1
        st.last_frame_t = fr.t
        err = check_jpeg(fr.image_path)
        i = self.tel_by_file.get(fr.file)
        if err is None and i is None:
            err = "brak telemetrii zdjęcia"
        img = None
        if err is None:
            img = cv2.imread(fr.image_path)
            if img is None:
                err = "nie można zdekodować obrazu"
            elif float(img.mean()) < 3.0:
                err = "czarna klatka (średnia jasność < 3)"
        if err is not None:
            st.frames_bad += 1
            st.last_error = f"klatka {fr.frame_id} ({fr.file}): {err}"
            self.log.warning(f"ODRZUCONA klatka {fr.frame_id} {fr.file}: {err}")
            return False
        if not bool(self.tel.iloc[i].usable):           # jak w Etapie 1 (zdjęcie bez wiarygodnej pozy / AGL)
            st.frames_bad += 1
            self.log.info(f"ODRZUCONA klatka {fr.frame_id} {fr.file}: filtr zdjęć: {self.tel.iloc[i].reject_reason}")
            return False
        if self.inj is not None:
            self.inj.before_detect()
        dets = self.detector(img)
        if self.inj is not None:
            dets = self.inj.filter_detections(dets)
        st.frames_processed += 1
        if not dets:
            self.log.debug(f"Klatka {fr.frame_id} {fr.file}: brak detekcji")
            return False
        st.detections += len(dets)
        for d in dets:
            self.log.info(f"DET klatka={fr.frame_id} file={fr.file} cls={d['class_name']} conf={d['conf']:.3f} "
                          f"bbox=({d['x1']:.0f},{d['y1']:.0f},{d['x2']:.0f},{d['y2']:.0f})")
        df = pd.DataFrame([{"file": fr.file, **d} for d in dets])
        g = geo.geolocate_detections(df, self.tel.iloc[[i]], self.cam, self.mount, self.terrain)
        g = g[g.usable & g.ray_valid].copy()
        if not len(g):
            return False
        gc = self.cfg["geo"]
        sig = [geo.mc_uncertainty(self.cam, self.mount, r, self.terrain, gc["sigma_att_deg"],
                                  self.cfg["altitude"]["sigma_agl_m"], gc["sigma_pixel_px"], gc["mc_samples"],
                                  self.rng)[:2] for r in g.itertuples()]
        g["sigma_n"] = [s[0] for s in sig]
        g["sigma_e"] = [s[1] for s in sig]
        g["sigma_m"] = np.sqrt((g.sigma_n ** 2 + g.sigma_e ** 2) / 2)
        g["lat"], g["lon"] = self.frame.to_latlon(g.tn.values, g.te.values)
        for r in g.itertuples():
            self.log.info(f"GEO klatka={fr.frame_id} {r.class_name} conf={r.conf:.3f} -> lat={r.lat:.7f} "
                          f"lon={r.lon:.7f} sigma={r.sigma_m:.2f} m")
        self.geo_rows.append(g)
        allg = pd.concat(self.geo_rows, ignore_index=True)
        targets, _ = fuse.fuse(allg, self.frame, self.cfg["fuse"], self.gps_sys)
        new = {k: None for k in CLASSES}
        for t in targets:
            new[t["class"]] = TargetEstimate(cls=t["class"], lat=float(t["lat"]), lon=float(t["lon"]),
                                             sigma_m=float(t["sigma_m"]), cep50_m=float(t["cep50_m"]),
                                             r95_m=float(t["r95_m"]), conf_max=float(t["conf_max"]),
                                             conf_mean=float(t["conf_mean"]), n_obs=int(t["n_obs"]))
        if self.inj is not None:
            new = self.inj.filter_targets(new)
        self.targets = new
        return True

    def result(self) -> VisionResult:
        return VisionResult(targets=dict(self.targets), status=_copy_status(self.status), t_utc=time.time())


def _copy_status(s: VisionStatus) -> VisionStatus:
    return VisionStatus(**vars(s))


def worker_main(a: WorkerArgs, in_q, out_q):
    log = _setup_child_logging(a)
    inj = a.injector
    try:
        log.info(f"Proces wizji: start (dataset {a.dataset})")
        vp = VisionPipeline(a.etap1_config, a.dataset, injector=inj, log=log)
        out_q.put(("ready", {"t": time.time(), "n_photos": len(vp.tel)}))
        last_hb = 0.0
        while True:
            try:
                fr = in_q.get(timeout=a.heartbeat_period_s)
            except queue.Empty:
                fr = None
            if isinstance(fr, str) and fr == "STOP":
                log.info(f"Proces wizji: koniec na żądanie; {vars(vp.status)}")
                break
            if isinstance(fr, tuple) and fr[0] == "ARM":
                if inj is not None:
                    inj.arm(fr[1])
                fr = None
            if fr is not None and vp.process(fr):
                out_q.put(("result", vp.result()))
                log.info("WYNIK WIZJI: " + "; ".join(
                    f"{k}: {'-' if t is None else f'lat={t.lat:.7f} lon={t.lon:.7f} R95={t.r95_m:.1f} m obs={t.n_obs} conf_max={t.conf_max:.2f}'}"
                    for k, t in vp.targets.items()))
            now = time.time()
            if now - last_hb >= a.heartbeat_period_s:
                vp.status.heartbeat_t = now
                out_q.put(("hb", _copy_status(vp.status)))
                last_hb = now
    except BaseException as e:
        log.error(f"Proces wizji: błąd {e!r}\n{traceback.format_exc()}")
        try:
            out_q.put(("error", repr(e)))
        except Exception:
            pass
        for h in logging.getLogger("akl").handlers:
            h.flush()
        raise


# ============================================================================ strona programu misji
class VisionClient:
    """Uruchamia proces wizji i odbiera od niego wyniki (bez blokowania pętli programu misji)."""

    def __init__(self, args: WorkerArgs, cfg_vision: dict, log=None):
        import multiprocessing as mp
        self.args = args
        self.c = cfg_vision
        self.log = log or logging.getLogger("akl.vision")
        self.ctx = mp.get_context("spawn")
        self.in_q = self.ctx.Queue(maxsize=int(cfg_vision.get("queue_max", 32)))
        self.out_q = self.ctx.Queue()
        self.proc = None
        self.status: VisionStatus | None = None
        self.result: VisionResult | None = None
        self.error: str | None = None
        self.ready = False
        self.sent = 0
        self.dropped = 0
        self.n_results = 0

    def start(self):
        self.proc = self.ctx.Process(target=worker_main, args=(self.args, self.in_q, self.out_q), daemon=True,
                                     name="wizja")
        self.proc.start()
        self.log.info(f"Proces wizji uruchomiony (pid {self.proc.pid}), czekam na wczytanie modelu")
        t_end = time.time() + float(self.c.get("start_timeout_s", 120))
        while time.time() < t_end and not self.ready:
            self.poll(timeout=0.5)
            if self.error or not self.proc.is_alive():
                break
        if not self.ready:
            self.log.error(f"Proces wizji nie zgłosił gotowości (błąd: {self.error}, żyje: {self.proc.is_alive()}) "
                           f"- misja z punktami zapasowymi, gdy nadzór nie dostanie wyników")
        else:
            self.log.info("Proces wizji gotowy")
        return self.ready

    def arm_faults(self, t0: float):
        """Początek liczenia czasu wstrzykiwania awarii w procesie wizji (ten sam t0 co w programie misji)."""
        if self.proc is not None:
            try:
                self.in_q.put(("ARM", t0), timeout=1.0)
            except queue.Full:
                self.log.error("Nie można przekazać czasu startu awarii do procesu wizji (kolejka pełna)")

    def submit(self, fr) -> bool:
        if fr is None or fr.image_path is None or self.proc is None:
            return False
        try:
            self.in_q.put_nowait(fr)
            self.sent += 1
            return True
        except queue.Full:
            self.dropped += 1
            self.log.warning(f"Kolejka klatek pełna - klatka {fr.frame_id} pominięta (wizja nie nadąża)")
            return False

    def poll(self, timeout: float = 0.0):
        """Odbiera wszystkie oczekujące wiadomości. Zwraca True, gdy przyszedł nowy wynik."""
        got = False
        while True:
            try:
                kind, obj = self.out_q.get(timeout=timeout) if timeout else self.out_q.get_nowait()
            except (queue.Empty, EOFError, OSError):
                break
            timeout = 0.0
            if kind == "ready":
                self.ready = True
            elif kind == "hb":
                self.status = obj
            elif kind == "result":
                self.result, self.status = obj, obj.status
                self.n_results += 1
                got = True
            elif kind == "error":
                self.error = obj
                self.log.error(f"Proces wizji zgłosił błąd: {obj}")
        return got

    def current_status(self, last_frame_t: float | None) -> VisionStatus | None:
        """Stan do nadzoru: z procesu wizji + alive i ostatnia klatka kamery (strona programu misji)."""
        if self.proc is None:
            return None
        s = _copy_status(self.status) if self.status is not None else VisionStatus()
        s.alive = self.proc.is_alive()
        s.last_frame_t = last_frame_t
        if self.error and not s.last_error:
            s.last_error = self.error
        return s

    def stop(self, timeout_s: float = 5.0):
        if self.proc is None:
            return
        if self.proc.is_alive():
            try:
                self.in_q.put("STOP", timeout=1.0)
            except Exception:
                pass
            self.proc.join(timeout_s)
        if self.proc.is_alive():
            self.proc.terminate()
            self.proc.join(2.0)
        if self.proc.is_alive():
            self.proc.kill()
        self.poll()
        self.log.info(f"Proces wizji zakończony (exitcode {self.proc.exitcode}); klatek wysłanych {self.sent}, "
                      f"pominiętych (kolejka) {self.dropped}, wyników {self.n_results}")
