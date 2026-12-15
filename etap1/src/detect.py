"""Detekcja: trening (fine-tuning YOLO 'n'), ewaluacja, inferencja na przelotach, eksport ONNX.

Przykłady:
  python -m src.detect train --config config.yaml --epochs 1 --name trial
  python -m src.detect val   --config config.yaml --weights models/best.pt --split test
  python -m src.detect predict --config config.yaml --dataset ../zdjecia2
  python -m src.detect export --config config.yaml --weights models/best.pt
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import yaml

from .logger import get_logger, setup_logging

log = get_logger("detect")
CLASS_NAMES = ["mannequin", "tent"]
COLORS = {0: (0, 0, 255), 1: (255, 160, 0)}  # BGR: manekin czerwony, namiot niebieski


# ----------------------------------------------------------------------------- trening
def train(cfg: dict, cfg_dir: Path, epochs: int | None, time_h: float | None, name: str,
          imgsz: int | None = None, weights: str | None = None) -> Path:
    from ultralytics import YOLO

    t = cfg["detector"]["train"]
    data_yaml = (cfg_dir / cfg["paths"]["yolo_data"] / "data.yaml").resolve()
    model = YOLO(weights or cfg["detector"]["base_weights"])
    kw = dict(data=str(data_yaml), epochs=epochs or t["epochs"], imgsz=imgsz or cfg["detector"]["imgsz"],
              batch=t["batch"], workers=t["workers"], device=cfg["detector"]["device"],
              project=str((cfg_dir / "runs").resolve()), name=name, exist_ok=True, seed=t["seed"],
              patience=t["patience"], plots=True, cos_lr=True, close_mosaic=3,
              # augmentacje pod zdjęcia lotnicze o zmierzchu: obroty o 90/180 (flipud), jasność (hsv_v)
              flipud=0.5, fliplr=0.5, degrees=10.0, hsv_v=0.5, scale=0.4, mosaic=1.0)
    if time_h:
        kw["time"] = time_h
    log.info(f"Trening: {kw}")
    t0 = time.time()
    res = model.train(**kw)
    log.info(f"Trening zakończony w {time.time() - t0:.1f} s; save_dir={model.trainer.save_dir}")
    return Path(model.trainer.save_dir)


# ----------------------------------------------------------------------------- ewaluacja
def evaluate(cfg: dict, cfg_dir: Path, weights: str, split: str, imgsz: int) -> dict:
    from ultralytics import YOLO

    data_yaml = (cfg_dir / cfg["paths"]["yolo_data"] / "data.yaml").resolve()
    m = YOLO(weights)
    r = m.val(data=str(data_yaml), split="val" if split == "valid" else split, imgsz=imgsz,
              device=cfg["detector"]["device"], batch=8, plots=False, verbose=False,
              project=str((cfg_dir / "runs").resolve()), name=f"val_{split}_{imgsz}", exist_ok=True)
    out = {"split": split, "imgsz": imgsz, "weights": weights,
           "mAP50": float(r.box.map50), "mAP50_95": float(r.box.map),
           "precision": float(r.box.mp), "recall": float(r.box.mr), "per_class": {},
           "speed_ms": {k: float(v) for k, v in r.speed.items()}}
    for i, c in enumerate(r.box.ap_class_index):
        p, rc, ap50, ap = r.box.class_result(i)
        out["per_class"][CLASS_NAMES[int(c)]] = {"precision": float(p), "recall": float(rc),
                                                 "mAP50": float(ap50), "mAP50_95": float(ap)}
    log.info(f"Ewaluacja {split} imgsz={imgsz}: {json.dumps(out)}")
    return out


# ----------------------------------------------------------------------------- inferencja
def apply_clahe(img_bgr: np.ndarray) -> np.ndarray:
    """Normalizacja jasności: CLAHE na kanale L przestrzeni LAB (zdjęcia o zmierzchu)."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    cl = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[:, :, 0])
    return cv2.cvtColor(cv2.merge([cl, lab[:, :, 1], lab[:, :, 2]]), cv2.COLOR_LAB2BGR)


class Detector:
    def __init__(self, weights: str, imgsz: int, conf: float, iou: float, device: str, clahe: bool = False,
                 threads: int = 0):
        from ultralytics import YOLO
        self.model = YOLO(weights)
        self.imgsz, self.conf, self.iou, self.device, self.clahe = imgsz, conf, iou, device, clahe
        self.threads = threads  # wątki PyTorch na CPU (0 = domyślne ultralytics); patrz etap3/results/PROFILING.md
        self.times_ms: list[float] = []
        log.info(f"Detektor: weights={weights} imgsz={imgsz} conf={conf} iou={iou} device={device} clahe={clahe}"
                 + (f" wątki={threads}" if threads else ""))

    def _pin_threads(self) -> None:
        # ultralytics ustawia własną liczbę wątków przy budowie predyktora (pierwsze predict) -> ponownie po nim
        import torch
        if torch.get_num_threads() != self.threads:
            torch.set_num_threads(self.threads)

    def __call__(self, img_bgr: np.ndarray) -> list[dict]:
        if self.clahe:
            img_bgr = apply_clahe(img_bgr)
        if self.threads:
            self._pin_threads()
        t0 = time.perf_counter()
        r = self.model.predict(img_bgr, imgsz=self.imgsz, conf=self.conf, iou=self.iou,
                               device=self.device, verbose=False)[0]
        if self.threads:
            self._pin_threads()
        self.times_ms.append((time.perf_counter() - t0) * 1000)
        dets = []
        for (x1, y1, x2, y2), c, s in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.cls.cpu().numpy(),
                                          r.boxes.conf.cpu().numpy()):
            dets.append({"cls": int(c), "class_name": CLASS_NAMES[int(c)], "conf": float(s),
                         "x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2),
                         "cx": float((x1 + x2) / 2), "cy": float((y1 + y2) / 2),
                         "w": float(x2 - x1), "h": float(y2 - y1)})
        return dets


def draw(img: np.ndarray, dets: list[dict], text: str = "") -> np.ndarray:
    out = img.copy()
    for d in dets:
        c = COLORS[d["cls"]]
        p1, p2 = (int(d["x1"]), int(d["y1"])), (int(d["x2"]), int(d["y2"]))
        cv2.rectangle(out, p1, p2, c, 2)
        cv2.putText(out, f"{d['class_name']} {d['conf']:.2f}", (p1[0], max(15, p1[1] - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, c, 2)
    if text:
        cv2.putText(out, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    return out


def run_on_dataset(det: Detector, dataset: Path, out_dir: Path, save_annotated: bool = True,
                   save_all_frames: bool = False, only: set[str] | None = None) -> pd.DataFrame:
    """Detekcja na wszystkich *.jpg przelotu -> detections.csv (+ kadry z ramkami).
    only - nazwy plików do inferencji (np. tylko zdjęcia przepuszczone przez filtr); None = wszystkie."""
    ann = out_dir / "annotated"
    ann.mkdir(parents=True, exist_ok=True)
    rows = []
    files = sorted(dataset.glob("*.jpg"))
    if only is not None:
        log.info(f"Pomijam inferencję na {sum(f.name not in only for f in files)} zdjęciach odrzuconych przez filtr")
        files = [f for f in files if f.name in only]
    log.info(f"Inferencja na {len(files)} zdjęciach z {dataset}")
    for f in files:
        img = cv2.imread(str(f))
        if img is None:
            log.error(f"Nie można wczytać obrazu {f.name} - pomijam")
            continue
        dets = det(img)
        for d in dets:
            log.info(f"DET file={f.name} cls={d['class_name']} conf={d['conf']:.3f} "
                     f"bbox=({d['x1']:.0f},{d['y1']:.0f},{d['x2']:.0f},{d['y2']:.0f})")
            rows.append({"file": f.name, **d})
        if save_annotated and (dets or save_all_frames):
            cv2.imwrite(str(ann / f.name), draw(img, dets, f.name), [cv2.IMWRITE_JPEG_QUALITY, 85])
    df = pd.DataFrame(rows, columns=["file", "cls", "class_name", "conf", "x1", "y1", "x2", "y2",
                                     "cx", "cy", "w", "h"])
    df.to_csv(out_dir / "detections.csv", index=False)
    t = np.array(det.times_ms[1:] or det.times_ms)
    log.info(f"Detekcje: {len(df)} (manekin {int((df.cls == 0).sum())}, namiot {int((df.cls == 1).sum())}) "
             f"na {df.file.nunique()} zdjęciach; czas inferencji median {np.median(t):.1f} ms, "
             f"p95 {np.percentile(t, 95):.1f} ms")
    return df


# ----------------------------------------------------------------------------- eksport
def export_onnx(weights: str, imgsz: int) -> str:
    from ultralytics import YOLO
    p = YOLO(weights).export(format="onnx", imgsz=imgsz, opset=17, simplify=True, dynamic=False)
    log.info(f"Eksport ONNX: {p}")
    return str(p)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["train", "val", "predict", "export"])
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--epochs", type=int)
    ap.add_argument("--time", type=float, dest="time_h")
    ap.add_argument("--name", default="train")
    ap.add_argument("--weights")
    ap.add_argument("--imgsz", type=int)
    ap.add_argument("--split", default="valid")
    ap.add_argument("--dataset")
    ap.add_argument("--clahe", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = yaml.safe_load(open(cfg_path))
    cfg_dir = cfg_path.parent
    setup_logging(cfg_dir / cfg["logging"]["dir"], run_name=f"detect_{a.cmd}")
    imgsz = a.imgsz or cfg["detector"]["imgsz"]
    weights = a.weights or str(cfg_dir / cfg["paths"]["model"])
    if a.cmd == "train":
        train(cfg, cfg_dir, a.epochs, a.time_h, a.name, imgsz=a.imgsz, weights=a.weights)
    elif a.cmd == "val":
        r = evaluate(cfg, cfg_dir, weights, a.split, imgsz)
        print(json.dumps(r, indent=2))
    elif a.cmd == "predict":
        ds = Path(a.dataset).resolve()
        det = Detector(weights, imgsz, cfg["detector"]["conf"], cfg["detector"]["iou"],
                       cfg["detector"]["device"], clahe=a.clahe or cfg["detector"]["clahe"])
        out = Path(a.out) if a.out else cfg_dir / cfg["paths"]["results"] / ds.name
        run_on_dataset(det, ds, out)
    elif a.cmd == "export":
        print(export_onnx(weights, imgsz))


if __name__ == "__main__":
    main()
