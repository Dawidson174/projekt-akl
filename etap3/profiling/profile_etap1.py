"""Profilowanie pipeline'u Etapu 1 (jeden przelot, jedno uruchomienie, jedna konfiguracja).

Uruchamiać interpreterem Etapu 1 z katalogu głównego repo:
  etap1/.venv/bin/python etap3/profiling/profile_etap1.py --dataset zdjecia2 --device cpu --threads 2 \
      --log-level INFO --cprofile --tracemalloc --tag cpu_t2

Pipeline to niezmieniony `etap1/src/run_pipeline.main()`; profiler tylko owija funkcje modułów Etapu 1
licznikami czasu (wczytanie zdjęć, inferencja, geolokalizacja, Monte Carlo, łączenie, balistyka, planery),
mierzy CPU, pamięć (szczyt RSS z psutil, szczyt tracemalloc) i czas spędzony w logowaniu.
Wynik: etap3/results/profiling/<tag>_<przelot>.json (+ cProfile top 20 w .txt).
Wyniki Etapu 1 idą do katalogu tymczasowego (results/ Etapu 1 nie jest nadpisywany).
"""
from __future__ import annotations

import time as _time

T_START = _time.perf_counter()  # start procesu (przed importami bibliotek) -> czas do gotowości detektora
import argparse  # noqa: E402
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ETAP1 = ROOT / "etap1"
OUT_DIR = ROOT / "etap3" / "results" / "profiling"


def parse() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset", required=True, help="nazwa katalogu przelotu w katalogu głównym (zdjecia2|zdjecia3)")
    ap.add_argument("--device", default="cpu", help="cpu | mps | 0 (nadpisuje detector.device)")
    ap.add_argument("--threads", type=int, default=0, help="wątki CPU detektora: detector.threads (0 = domyślne bibliotek)")
    ap.add_argument("--backend", default="ultralytics", choices=["ultralytics", "ort"],
                    help="ort = lekki detektor ONNX Runtime bez PyTorch (etap1/src/detect_ort.py)")
    ap.add_argument("--weights", help="np. etap1/models/best.onnx (domyślnie z configu Etapu 1)")
    ap.add_argument("--skip-unusable", action="store_true", help="detector.skip_unusable: true")
    ap.add_argument("--mc-samples", type=int, help="nadpisuje geo.mc_samples")
    ap.add_argument("--log-level", default="DEBUG", choices=["OFF", "INFO", "DEBUG"],
                    help="próg loggera 'akl' (Etap 1 domyślnie zapisuje DEBUG); OFF = tylko błędy krytyczne")
    ap.add_argument("--cprofile", action="store_true")
    ap.add_argument("--tracemalloc", action="store_true", help="szczyt pamięci Pythona (spowalnia ~1,5-3x)")
    ap.add_argument("--tag", required=True)
    return ap.parse_args()


A = parse()

import logging  # noqa: E402

import psutil  # noqa: E402
import yaml  # noqa: E402

sys.path.insert(0, str(ETAP1))
from src import drop_planner, fuse, geo, run_pipeline, search_planner, ballistics, viz  # noqa: E402
from src import detect as detect_mod  # noqa: E402
from src import detect_ort  # noqa: E402
from src import logger as L  # noqa: E402

STAGES: dict[str, float] = {}
READY: dict[str, float] = {}
CALLS: dict[str, int] = {}


def timed(name: str, fn):
    def w(*a, **k):
        t0 = time.perf_counter()
        try:
            return fn(*a, **k)
        finally:
            STAGES[name] = STAGES.get(name, 0.0) + time.perf_counter() - t0
            CALLS[name] = CALLS.get(name, 0) + 1
    return w


def patch(mod, attr: str, name: str) -> None:
    setattr(mod, attr, timed(name, getattr(mod, attr)))


class _Cv2Shim:
    """cv2 dla modułu detect: imread i imwrite mierzone osobno, reszta bez zmian."""

    def __init__(self, cv2):
        self._cv2 = cv2
        self.imread = timed("wczytanie_zdjec", cv2.imread)
        self.imwrite = timed("zapis_kadrow_z_ramkami", cv2.imwrite)

    def __getattr__(self, k):
        return getattr(self._cv2, k)


class RssSampler(threading.Thread):
    def __init__(self, dt: float = 0.05):
        super().__init__(daemon=True)
        self.p, self.dt, self.peak, self.stop = psutil.Process(), dt, 0, threading.Event()

    def run(self):
        while not self.stop.is_set():
            self.peak = max(self.peak, self.p.memory_info().rss)
            time.sleep(self.dt)


def machine() -> str:
    import platform
    import subprocess
    try:
        cpu = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    except OSError:
        cpu = platform.processor()
    return f"{cpu or platform.processor()}, {psutil.cpu_count(logical=False)} rdzeni fiz., " \
           f"{psutil.virtual_memory().total / 2**30:.0f} GB RAM, {platform.system()} {platform.machine()}"


def torch_threads():
    if "torch" not in sys.modules:
        return None
    return sys.modules["torch"].get_num_threads()


def main() -> None:
    cfg_path = ETAP1 / "config.yaml"
    ds_path = ROOT / A.dataset
    if not (ds_path / "telemetry.jsonl").exists():
        raise SystemExit(f"Brak danych przelotu {ds_path} (telemetry.jsonl)")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # nadpisania configu bez zmiany pliku: run_pipeline czyta yaml.safe_load(open(config))
    def load_cfg(f):
        cfg = yaml.safe_load(f)
        cfg["detector"]["device"] = A.device
        cfg["detector"]["threads"] = A.threads  # obsługa w samym detektorze (Etap 1, src/detect*.py)
        if A.backend == "ort":
            cfg["detector"]["backend"] = "onnxruntime"
        cfg["detector"]["skip_unusable"] = A.skip_unusable
        if A.mc_samples:
            cfg["geo"]["mc_samples"] = A.mc_samples
        return cfg
    run_pipeline.yaml = type("Y", (), {"safe_load": staticmethod(load_cfg)})

    # liczniki czasu na funkcjach Etapu 1 (wywoływanych przez run_pipeline jako atrybuty modułów)
    patch(geo, "load_telemetry", "telemetria_wczytanie")
    patch(geo, "geolocate_detections", "geolokalizacja_promienie")
    patch(geo, "mc_uncertainty", "geolokalizacja_monte_carlo")
    patch(fuse, "fuse", "laczenie")
    patch(ballistics, "range_table", "balistyka_tabela")
    patch(search_planner, "plan_from_cfg", "planer_przeszukiwania")
    patch(drop_planner, "plan", "planer_zrzutu")
    patch(viz, "folium_map", "mapa_html")
    patch(viz, "static_png", "mapa_png")
    detect_mod.cv2 = _Cv2Shim(detect_mod.cv2)
    def call_wrap(call):
        def w(self, img):
            t0, c0 = time.perf_counter(), time.process_time()
            r = call(self, img)
            dt = time.perf_counter() - t0
            STAGES["detekcja_cpu"] = STAGES.get("detekcja_cpu", 0.0) + time.process_time() - c0
            if "detekcja_pierwsze_zdjecie" not in STAGES:  # rozgrzewka (budowa predyktora, pierwsze alokacje)
                STAGES["detekcja_pierwsze_zdjecie"] = dt
                READY["s"] = time.perf_counter() - T_START
            else:
                STAGES["detekcja_na_zdjecie"] = STAGES.get("detekcja_na_zdjecie", 0.0) + dt
                CALLS["detekcja_na_zdjecie"] = CALLS.get("detekcja_na_zdjecie", 0) + 1
            return r
        return w
    for cls in (detect_mod.Detector, detect_ort.OrtDetector):
        cls.__init__ = timed("detektor_ladowanie_modelu", cls.__init__)
        cls.__call__ = call_wrap(cls.__call__)  # inferencja + pre/post-processing

    ort_threads = []
    try:  # onnxruntime: liczba wątków ustawiana w SessionOptions (zapisujemy faktycznie użytą)
        import onnxruntime as ort
        _IS = ort.InferenceSession

        def _session(path, sess_options=None, *a, **k):
            so = sess_options or ort.SessionOptions()
            if A.threads and A.backend == "ultralytics":  # ONNX przez ultralytics (OrtDetector ustawia sam)
                so.intra_op_num_threads = A.threads
                so.inter_op_num_threads = 1
            ort_threads.append(so.intra_op_num_threads)
            return _IS(path, so, *a, **k)
        ort.InferenceSession = _session
    except ImportError:
        pass

    # logowanie: ten sam logger co Etap 1, katalog logów w katalogu tymczasowym
    tmp = Path(tempfile.mkdtemp(prefix=f"prof_{A.tag}_"))
    L.setup_logging(tmp / "logs", console_level=logging.WARNING, run_name=A.dataset)
    logging.getLogger("akl").setLevel({"OFF": logging.CRITICAL, "INFO": logging.INFO, "DEBUG": logging.DEBUG}[A.log_level])
    log_time = [0.0, 0]
    _handle = logging.Logger.handle

    def handle(self, record):
        t0 = time.perf_counter()
        try:
            return _handle(self, record)
        finally:
            log_time[0] += time.perf_counter() - t0
            log_time[1] += 1
    logging.Logger.handle = handle

    argv = ["run_pipeline", "--dataset", str(ds_path), "--config", str(cfg_path), "--no-map-bg", "--out", str(tmp / "out")]
    if A.weights:
        argv += ["--weights", str((ROOT / A.weights).resolve())]
    sys.argv = argv

    import tracemalloc
    if A.tracemalloc:
        tracemalloc.start()
    prof = None
    if A.cprofile:
        import cProfile
        prof = cProfile.Profile()
    proc = psutil.Process()
    sampler = RssSampler()
    sampler.start()
    cpu0, t0 = proc.cpu_times(), time.perf_counter()
    if prof:
        prof.enable()
    with contextlib.redirect_stdout(io.StringIO()):
        run_pipeline.main()
    if prof:
        prof.disable()
    wall = time.perf_counter() - t0
    cpu1 = proc.cpu_times()
    sampler.stop.set()
    sampler.join()
    tm_peak = tracemalloc.get_traced_memory()[1] if A.tracemalloc else None
    cpu_s = (cpu1.user - cpu0.user) + (cpu1.system - cpu0.system)

    out = tmp / "out"
    info = json.loads((out / "run_info.json").read_text())
    targets = json.loads((out / "targets.json").read_text())["targets"]
    drops = json.loads((out / "drop_points.json").read_text())["drops"]
    log_file = next((tmp / "logs").rglob("etap1.log"))
    lines = log_file.read_text(encoding="utf-8").splitlines()
    infer = [ln for ln in lines if "czas inferencji median" in ln]
    res = {
        "tag": A.tag, "dataset": A.dataset, "device": A.device, "threads": A.threads or "domyślne",
        "backend": A.backend,
        "weights": A.weights or ("etap1/models/best_960x608.onnx" if A.backend == "ort" else "etap1/models/best.pt"), "mc_samples": A.mc_samples or "config", "skip_unusable": A.skip_unusable,
        "log_level": A.log_level, "cprofile": A.cprofile, "tracemalloc": A.tracemalloc,
        "machine": machine(), "torch_threads": torch_threads(), "ort_intra_threads": ort_threads or None,
        "ready_s": READY.get("s"), "wall_s": wall, "cpu_s": cpu_s, "cpu_util": cpu_s / wall, "cores": psutil.cpu_count(),
        "rss_peak_mb": sampler.peak / 2**20, "tracemalloc_peak_mb": tm_peak / 2**20 if tm_peak else None,
        "timings_pipeline_s": info["timings_s"], "stages_s": STAGES, "calls": CALLS,
        "inference_line": infer[-1].split("| ", 4)[-1] if infer else None,
        "log_s": log_time[0], "log_records": log_time[1], "log_lines": len(lines),
        "log_kb": log_file.stat().st_size / 1024,
        "targets": [{k: t[k] for k in ("class", "lat", "lon", "r95_m", "n_obs", "conf_max")} | {"fallback": bool(t.get("fallback"))}
                    for t in targets],
        "drops": [{k: d[k] for k in ("seq", "target", "lat", "lon", "alt_agl_m", "course_deg")} for d in drops],
    }
    base = OUT_DIR / f"{A.tag}_{A.dataset}"
    if prof:
        import pstats
        s = io.StringIO()
        pstats.Stats(prof, stream=s).strip_dirs().sort_stats("cumulative").print_stats(20)
        s2 = io.StringIO()
        pstats.Stats(prof, stream=s2).strip_dirs().sort_stats("tottime").print_stats(20)
        base.with_suffix(".cprofile.txt").write_text("## sortowanie: cumulative\n" + s.getvalue()
                                                     + "\n## sortowanie: tottime\n" + s2.getvalue())
        res["cprofile_file"] = str(base.with_suffix(".cprofile.txt").relative_to(ROOT))
    base.with_suffix(".json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=float))
    print(f"{A.tag} {A.dataset}: {wall:.1f} s, CPU {cpu_s:.1f} s ({cpu_s / wall:.0%}), RSS max {res['rss_peak_mb']:.0f} MB, "
          f"log {log_time[0] * 1000:.0f} ms / {log_time[1]} wpisów -> {base.with_suffix('.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
