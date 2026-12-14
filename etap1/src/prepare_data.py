"""Przygotowanie podzbioru treningowego (bez modyfikacji train_data/).

- zachowuje WSZYSTKIE obrazy z obiektami, losowo `n_empty` pustych (tło),
- obrazy zawierające namiot są dodatkowo powielane `tent_oversample` razy (oversampling klasy rzadszej),
- duże klatki DJI (3840x2160, 5280x3956) są zmniejszane do max boku `max_side` px (szybszy dataloader;
  model i tak widzi obraz przeskalowany do imgsz<=1024, etykiety YOLO są znormalizowane więc się nie zmieniają),
- valid/test pozostają NIENARUSZONE (dowiązania do oryginałów).
Wynik: data/yolo/{train,valid,test}/{images,labels} + data/yolo/data.yaml z bezwzględnymi ścieżkami.

Uruchomienie: python -m src.prepare_data --config config.yaml
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

import yaml
from PIL import Image

from .logger import get_logger, setup_logging

log = get_logger("prepare")


def _classes(label: Path) -> list[int]:
    out = []
    for line in label.read_text().splitlines():
        if line.strip():
            out.append(int(line.split()[0]))
    return out


def _link(src: Path, dst: Path) -> None:
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    dst.symlink_to(src.resolve())


def build(src_root: Path, out_root: Path, n_empty: int, tent_oversample: int, max_side: int, seed: int) -> dict:
    rng = random.Random(seed)
    stats = {}
    for split in ("train", "valid", "test"):
        img_out = out_root / split / "images"
        lab_out = out_root / split / "labels"
        img_out.mkdir(parents=True, exist_ok=True)
        lab_out.mkdir(parents=True, exist_ok=True)
        imgs = sorted((src_root / split / "images").glob("*.jpg"))
        if split != "train":
            for ip in imgs:
                _link(ip, img_out / ip.name)
                _link(src_root / split / "labels" / (ip.stem + ".txt"), lab_out / (ip.stem + ".txt"))
            stats[split] = {"images": len(imgs)}
            continue
        pos, neg = [], []
        for ip in imgs:
            cl = _classes(src_root / split / "labels" / (ip.stem + ".txt"))
            (pos if cl else neg).append((ip, cl))
        rng.shuffle(neg)
        chosen = pos + neg[:n_empty]
        n_written = 0
        n_resized = 0
        for ip, cl in chosen:
            copies = 1 + (tent_oversample if 1 in cl else 0)
            lp = src_root / split / "labels" / (ip.stem + ".txt")
            with Image.open(ip) as im:
                big = max(im.size) > max_side
            for k in range(copies):
                name = ip.stem if k == 0 else f"{ip.stem}_dup{k}"
                dst = img_out / (name + ".jpg")
                if big:
                    if k == 0:
                        with Image.open(ip) as im:
                            s = max_side / max(im.size)
                            im.convert("RGB").resize((round(im.size[0] * s), round(im.size[1] * s)),
                                                     Image.Resampling.LANCZOS).save(dst, quality=93)
                        n_resized += 1
                        first = dst
                    else:
                        _link(first, dst)
                else:
                    _link(ip, dst)
                _link(lp, lab_out / (name + ".txt"))
                n_written += 1
        stats["train"] = {"positive": len(pos), "empty_total": len(neg), "empty_kept": min(n_empty, len(neg)),
                          "with_tent": sum(1 for _, c in pos if 1 in c), "written": n_written,
                          "resized": n_resized}
    data_yaml = {
        "path": str(out_root.resolve()),
        "train": str((out_root / "train" / "images").resolve()),
        "val": str((out_root / "valid" / "images").resolve()),
        "test": str((out_root / "test" / "images").resolve()),
        "nc": 2,
        "names": ["mannequin", "tent"],
    }
    (out_root / "data.yaml").write_text(yaml.safe_dump(data_yaml, sort_keys=False))
    return stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config))
    setup_logging(cfg["logging"]["dir"], run_name="prepare")
    d = cfg["detector"]["train"]
    src = (Path(a.config).parent / cfg["paths"]["train_data"]).resolve()
    out = (Path(a.config).parent / cfg["paths"]["yolo_data"]).resolve()
    log.info(f"Źródło: {src} -> {out}; n_empty={d['n_empty']} tent_oversample={d['tent_oversample']}")
    stats = build(src, out, d["n_empty"], d["tent_oversample"], d["max_side"], d["seed"])
    log.info(f"Statystyki podzbioru: {stats}")


if __name__ == "__main__":
    main()
