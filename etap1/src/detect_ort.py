"""Lekki detektor: ONNX Runtime na CPU, bez PyTorch i ultralytics (optymalizacja z profilowania Etapu 3).

Ten sam interfejs co `detect.Detector`: `OrtDetector(...)(img_bgr) -> list[dict]` (te same klucze),
więc wymiana nie zmienia reszty pipeline'u. Preprocessing i NMS odtwarzają ultralytics (letterbox z
wyśrodkowanym wypełnieniem 114, RGB/255, NMS osobno dla każdej klasy), aby wyniki były zgodne z PyTorch.

Model: eksport z rozmiarem wejścia równym prostokątowi, którego używa PyTorch dla zdjęć 1920x1200
(960x608, zamiast kwadratu 960x960 z `best.onnx`), np.:
  python -m src.detect_ort export --weights models/best.pt --imgsz 608 960
"""
from __future__ import annotations

import argparse
import shutil
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

from .detect import CLASS_NAMES, apply_clahe
from .logger import get_logger

log = get_logger("detect")


def letterbox(img: np.ndarray, new_hw: tuple[int, int]) -> tuple[np.ndarray, float, tuple[int, int]]:
    """Jak ultralytics LetterBox(auto=False, center=True): skalowanie z zachowaniem proporcji + ramka 114."""
    h0, w0 = img.shape[:2]
    r = min(new_hw[0] / h0, new_hw[1] / w0)
    nw, nh = max(round(w0 * r), 1), max(round(h0 * r), 1)
    dw, dh = (new_hw[1] - nw) / 2, (new_hw[0] - nh) / 2
    if (w0, h0) != (nw, nh):
        img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    top, bottom = round(dh - 0.1), round(dh + 0.1)
    left, right = round(dw - 0.1), round(dw + 0.1)
    img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(114, 114, 114))
    return img, r, (left, top)


def nms(boxes: np.ndarray, scores: np.ndarray, iou: float) -> list[int]:
    """Klasyczny NMS (zachłanny, malejąco po pewności); boxes xyxy."""
    order = scores.argsort()[::-1]
    area = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    keep = []
    while order.size:
        i = order[0]
        keep.append(int(i))
        xx1 = np.maximum(boxes[i, 0], boxes[order[1:], 0])
        yy1 = np.maximum(boxes[i, 1], boxes[order[1:], 1])
        xx2 = np.minimum(boxes[i, 2], boxes[order[1:], 2])
        yy2 = np.minimum(boxes[i, 3], boxes[order[1:], 3])
        inter = np.clip(xx2 - xx1, 0, None) * np.clip(yy2 - yy1, 0, None)
        order = order[1:][inter / (area[i] + area[order[1:]] - inter + 1e-9) <= iou]
    return keep


class OrtDetector:
    def __init__(self, weights: str, conf: float, iou: float, threads: int = 0, clahe: bool = False,
                 max_det: int = 300):
        import onnxruntime as ort
        so = ort.SessionOptions()
        if threads:
            so.intra_op_num_threads = threads
            so.inter_op_num_threads = 1
        # wątki ONNX Runtime domyślnie czekają aktywnie na kolejną pracę; przy 1 zdjęciu/s to czysta strata CPU
        so.add_session_config_entry("session.intra_op.allow_spinning", "0")
        self.session = ort.InferenceSession(str(weights), so, providers=["CPUExecutionProvider"])
        inp = self.session.get_inputs()[0]
        self.input_name = inp.name
        self.in_hw = (int(inp.shape[2]), int(inp.shape[3]))
        self.conf, self.iou, self.clahe, self.max_det = conf, iou, clahe, max_det
        self.times_ms: list[float] = []
        log.info(f"Detektor ONNX Runtime: weights={weights} wejście={self.in_hw[1]}x{self.in_hw[0]} conf={conf} "
                 f"iou={iou} wątki={threads or 'domyślne'} clahe={clahe}")

    def __call__(self, img_bgr: np.ndarray) -> list[dict]:
        if self.clahe:
            img_bgr = apply_clahe(img_bgr)
        t0 = time.perf_counter()
        h0, w0 = img_bgr.shape[:2]
        im, r, (px, py) = letterbox(img_bgr, self.in_hw)
        x = np.ascontiguousarray(im[:, :, ::-1].transpose(2, 0, 1))[None].astype(np.float32) / 255.0
        out = self.session.run(None, {self.input_name: x})[0][0]  # (4 + nc, N): cx, cy, w, h, wyniki klas
        cls_scores = out[4:]
        cls = cls_scores.argmax(0)
        score = cls_scores[cls, np.arange(cls_scores.shape[1])]
        m = score > self.conf
        b, cls, score = out[:4, m].T, cls[m], score[m]
        xyxy = np.stack([b[:, 0] - b[:, 2] / 2, b[:, 1] - b[:, 3] / 2, b[:, 0] + b[:, 2] / 2, b[:, 1] + b[:, 3] / 2], 1)
        keep = nms(xyxy + cls[:, None] * 7680.0, score, self.iou)[: self.max_det]  # przesunięcie = NMS per klasa
        xyxy, cls, score = xyxy[keep], cls[keep], score[keep]
        xyxy[:, [0, 2]] = ((xyxy[:, [0, 2]] - px) / r).clip(0, w0)
        xyxy[:, [1, 3]] = ((xyxy[:, [1, 3]] - py) / r).clip(0, h0)
        self.times_ms.append((time.perf_counter() - t0) * 1000)
        return [{"cls": int(c), "class_name": CLASS_NAMES[int(c)], "conf": float(s),
                 "x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2),
                 "cx": float((x1 + x2) / 2), "cy": float((y1 + y2) / 2), "w": float(x2 - x1), "h": float(y2 - y1)}
                for (x1, y1, x2, y2), c, s in zip(xyxy, cls, score)]


def export(weights: str, imgsz: tuple[int, int], out: str) -> str:
    """Eksport ONNX o stałym prostokątnym wejściu (h, w); wymaga ultralytics (tylko na komputerze deweloperskim)."""
    from ultralytics import YOLO
    with tempfile.TemporaryDirectory() as td:  # eksport zapisuje obok wag: kopia, żeby nie nadpisać best.onnx
        w = Path(td) / Path(weights).name
        shutil.copy(weights, w)
        p = YOLO(str(w)).export(format="onnx", imgsz=list(imgsz), opset=17, simplify=True, dynamic=False)
        shutil.copy(p, out)
    log.info(f"Eksport ONNX {imgsz[1]}x{imgsz[0]}: {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["export"])
    ap.add_argument("--weights", default="models/best.pt")
    ap.add_argument("--imgsz", type=int, nargs=2, default=[608, 960], metavar=("H", "W"))
    ap.add_argument("--out")
    a = ap.parse_args()
    out = a.out or str(Path(a.weights).with_name(f"best_{a.imgsz[1]}x{a.imgsz[0]}.onnx"))
    print(export(a.weights, tuple(a.imgsz), out))


if __name__ == "__main__":
    main()
