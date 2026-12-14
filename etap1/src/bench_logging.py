"""Pomiar narzutu logowania (wymóg rozdz. 5: logowanie nie może istotnie obciążać systemu).

python -m src.bench_logging [--log-dir <katalog uruchomienia pipeline'u>]
Mierzy czas jednego wpisu INFO (flush okresowy) i WARNING (flush natychmiast) oraz ERROR (flush+fsync),
a dla wskazanego logu pipeline'u szacuje udział logowania w czasie całego uruchomienia.
"""
from __future__ import annotations

import argparse
import json
import logging
import tempfile
import time
from pathlib import Path

from . import logger as L


def bench(n: int = 20000) -> dict:
    tmp = Path(tempfile.mkdtemp())
    L.setup_logging(tmp, console_level=logging.CRITICAL + 1, run_name="bench")
    lg = L.get_logger("bench")
    msg = "DET file=IMG_20260812_200647_602_3fb7f4_00077.jpg cls=tent conf=0.848 bbox=(726,489,876,670)"
    res = {}
    for lvl, k in ((logging.INFO, n), (logging.WARNING, n // 4), (logging.ERROR, 500)):
        t0 = time.perf_counter()
        for i in range(k):
            lg.log(lvl, msg)
        res[logging.getLevelName(lvl)] = (time.perf_counter() - t0) / k * 1e6
    # wpis odfiltrowany (poziom poniżej progu loggera) - koszt wywołania bez zapisu
    lg2 = logging.getLogger("akl.bench_off")
    lg2.setLevel(logging.WARNING)
    t0 = time.perf_counter()
    for i in range(n):
        lg2.debug(msg)
    res["DEBUG_odfiltrowany"] = (time.perf_counter() - t0) / n * 1e6
    return {k: round(v, 2) for k, v in res.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log-dir", action="append", default=[])
    a = ap.parse_args()
    r = bench()
    print("Koszt jednego wpisu [us]:", json.dumps(r, ensure_ascii=False))
    for d in a.log_dir:
        p = Path(d) / "etap1.log"
        lines = p.read_text(encoding="utf-8").splitlines()
        lv = {k: sum(f"| {k:<7s} |" in l for l in lines) for k in ("DEBUG", "INFO", "WARNING", "ERROR")}
        cost_ms = (lv["DEBUG"] + lv["INFO"]) * r["INFO"] / 1000 + lv["WARNING"] * r["WARNING"] / 1000 \
            + lv["ERROR"] * r["ERROR"] / 1000
        info = Path(d).name
        print(f"{info}: wpisów {len(lines)} {lv}, rozmiar {p.stat().st_size / 1024:.0f} kB, "
              f"szacowany koszt logowania {cost_ms:.1f} ms")


if __name__ == "__main__":
    main()
