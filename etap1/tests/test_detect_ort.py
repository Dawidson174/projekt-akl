"""Lekki detektor ONNX Runtime (src/detect_ort.py): geometria letterboxa, NMS, zgodność z PyTorch."""
from pathlib import Path

import numpy as np
import pytest

from src.detect_ort import letterbox, nms

ROOT = Path(__file__).resolve().parents[2]
ETAP1 = ROOT / "etap1"


def test_letterbox_matches_ultralytics_rect():
    """1920x1200 -> 960x600 + po 4 px ramki u góry i u dołu (jak prostokąt PyTorch 960x608)."""
    img = np.zeros((1200, 1920, 3), np.uint8)
    out, r, (px, py) = letterbox(img, (608, 960))
    assert out.shape == (608, 960, 3)
    assert r == pytest.approx(0.5) and (px, py) == (0, 4)
    assert (out[:4] == 114).all() and (out[-4:] == 114).all() and (out[4:-4] == 0).all()
    from ultralytics.data.augment import LetterBox
    ref = LetterBox((608, 960), auto=False, stride=32)(image=img)
    assert np.array_equal(out, ref)


def test_nms_suppresses_overlap_only():
    boxes = np.array([[0, 0, 10, 10], [1, 1, 11, 11], [50, 50, 60, 60]], float)
    scores = np.array([0.9, 0.8, 0.7])
    assert nms(boxes, scores, 0.5) == [0, 2]
    assert nms(boxes, scores, 0.9) == [0, 1, 2]


@pytest.mark.skipif(not (ROOT / "zdjecia2").exists(), reason="brak danych przelotu zdjecia2")
def test_same_detections_as_pytorch():
    """Te same detekcje co ultralytics/PyTorch (CPU) na zdjęciach z celami: klasa, ramka +-2 px, pewność +-0,02."""
    import cv2
    from src.detect import Detector
    from src.detect_ort import OrtDetector
    files = sorted((ROOT / "zdjecia2").glob("*_0025[2-5].jpg"))  # zdjęcia z manekinem i namiotem
    assert files
    pt = Detector(str(ETAP1 / "models/best.pt"), 960, 0.25, 0.5, "cpu", threads=1)
    ort = OrtDetector(str(ETAP1 / "models/best_960x608.onnx"), 0.25, 0.5, threads=1)
    for f in files:
        img = cv2.imread(str(f))
        a = sorted(pt(img), key=lambda d: (d["cls"], d["x1"]))
        b = sorted(ort(img), key=lambda d: (d["cls"], d["x1"]))
        assert [d["cls"] for d in a] == [d["cls"] for d in b], f.name
        for da, db in zip(a, b):
            assert abs(da["conf"] - db["conf"]) < 0.02
            for k in ("x1", "y1", "x2", "y2"):
                assert abs(da[k] - db[k]) < 2.0, (f.name, k)
