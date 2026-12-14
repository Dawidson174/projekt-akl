"""Raport modelu detekcji -> results/model_metrics.json + results/model_report.md

python -m src.model_report --config config.yaml [--weights models/best.pt]
- metryki P/R/mAP50/mAP50-95 per klasa na valid i test (imgsz z configu),
- porównanie imgsz 640 / 960 / 1280 (mAP na valid + czas inferencji),
- czas inferencji i pamięć: PyTorch MPS, PyTorch CPU, ONNX Runtime CPU (osobne podprocesy -> czysty pomiar RSS),
- wpływ CLAHE na zdjęciach testowych (liczba detekcji / średnia pewność, ocena wizualna osobno).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

from .logger import get_logger, setup_logging

log = get_logger("model_report")

_BENCH = r"""
import json, sys, time, resource, glob
import numpy as np, cv2
w, imgsz, dev, n, ds = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
files = sorted(glob.glob(ds + '/*.jpg'))[40:40 + n]
imgs = [cv2.imread(f) for f in files]
rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
from ultralytics import YOLO
m = YOLO(w, task='detect')
for im in imgs[:3]:
    m.predict(im, imgsz=imgsz, device=dev, verbose=False)
ts = []
for im in imgs:
    t0 = time.perf_counter(); m.predict(im, imgsz=imgsz, device=dev, verbose=False); ts.append(time.perf_counter() - t0)
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
mps = None
if dev == 'mps':
    import torch; mps = torch.mps.driver_allocated_memory() / 2**20
print(json.dumps({'median_ms': 1000 * float(np.median(ts)), 'p95_ms': 1000 * float(np.percentile(ts, 95)),
                  'fps': 1 / float(np.median(ts)), 'peak_rss_mb': rss / 2**20, 'mps_driver_mb': mps}))
"""


def bench(py: str, weights: str, imgsz: int, dev: str, ds: str, n: int = 40) -> dict:
    r = subprocess.run([py, "-c", _BENCH, weights, str(imgsz), dev, str(n), ds], capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        log.error(f"Benchmark {weights} {imgsz} {dev} nieudany: {r.stderr[-500:]}")
        return {}


def clahe_compare(cfg: dict, weights: str, datasets: list[Path], imgsz: int) -> dict:
    import cv2
    import numpy as np
    from .detect import Detector
    out = {}
    for clahe in (False, True):
        det = Detector(weights, imgsz, 0.25, cfg["detector"]["iou"], cfg["detector"]["device"], clahe=clahe)
        for ds in datasets:
            confs = {0: [], 1: []}
            nimg = 0
            for f in sorted(ds.glob("*.jpg")):
                d = det(cv2.imread(str(f)))
                nimg += bool(d)
                for x in d:
                    confs[x["cls"]].append(x["conf"])
            out[f"{ds.name}_clahe={clahe}"] = {
                "images_with_det": nimg,
                "mannequin_n": len(confs[0]), "mannequin_conf_mean": float(np.mean(confs[0])) if confs[0] else 0,
                "mannequin_n_conf50": int(sum(c >= 0.5 for c in confs[0])),
                "tent_n": len(confs[1]), "tent_conf_mean": float(np.mean(confs[1])) if confs[1] else 0,
                "tent_n_conf50": int(sum(c >= 0.5 for c in confs[1]))}
            log.info(f"CLAHE={clahe} {ds.name}: {out[f'{ds.name}_clahe={clahe}']}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--weights")
    ap.add_argument("--skip-bench", action="store_true")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    root = cfg_path.parent
    cfg = yaml.safe_load(open(cfg_path))
    setup_logging(root / cfg["logging"]["dir"], run_name="model_report")
    from .detect import evaluate, export_onnx
    w = a.weights or str(root / cfg["paths"]["model"])
    imgsz = cfg["detector"]["imgsz"]
    M = {"model": Path(w).name, "imgsz": imgsz}
    M["valid"] = evaluate(cfg, root, w, "valid", imgsz)
    M["test"] = evaluate(cfg, root, w, "test", imgsz)
    M["imgsz_compare"] = {}
    for s in (640, 960, 1280):
        r = M["valid"] if s == imgsz else evaluate(cfg, root, w, "valid", s)
        M["imgsz_compare"][s] = {"mAP50": r["mAP50"], "mAP50_95": r["mAP50_95"],
                                 "mannequin_mAP50": r["per_class"].get("mannequin", {}).get("mAP50"),
                                 "tent_mAP50": r["per_class"].get("tent", {}).get("mAP50"),
                                 "val_speed_ms": r["speed_ms"]}
    onnx = export_onnx(w, imgsz)
    M["onnx"] = {"path": str(Path(onnx).relative_to(root)) if Path(onnx).is_relative_to(root) else onnx,
                 "size_mb": Path(onnx).stat().st_size / 2 ** 20, "pt_size_mb": Path(w).stat().st_size / 2 ** 20}
    ds = str((root / ".." / list(cfg["datasets"])[0]).resolve())
    if not a.skip_bench:
        py = sys.executable
        M["bench"] = {}
        for s in (640, 960, 1280):
            M["bench"][f"mps_{s}"] = bench(py, w, s, "mps", ds)
        M["bench"][f"cpu_{imgsz}"] = bench(py, w, imgsz, "cpu", ds)
        M["bench"][f"onnx_cpu_{imgsz}"] = bench(py, onnx, imgsz, "cpu", ds)
        b = M["bench"][f"mps_{imgsz}"]
        M["inference"] = (f"MPS imgsz {imgsz}: mediana {b.get('median_ms', 0):.1f} ms/zdjęcie "
                          f"(p95 {b.get('p95_ms', 0):.1f} ms), szczytowe RSS procesu {b.get('peak_rss_mb', 0):.0f} MB")
    M["clahe"] = clahe_compare(cfg, w, [(root / ".." / d).resolve() for d in cfg["datasets"]], imgsz)
    (root / cfg["paths"]["results"] / "model_metrics.json").write_text(json.dumps(M, indent=2, ensure_ascii=False))
    print(json.dumps(M, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
