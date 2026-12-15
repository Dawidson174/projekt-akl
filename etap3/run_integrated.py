"""Lot zintegrowany Etapu 3: program misji Etapu 2 + kamera (zdjęcia przelotu według pozycji samolotu) + proces wizji
+ nadzór wizji (failsafe 4.1).

    python -m etap3.run_integrated --dataset zdjecia2 [--name NAZWA] [opcje etap2.mission_runner] [--inject-...]

Wszystkie flagi programu misji Etapu 2 działają bez zmian (np. --inject-battery-fail-s dla F10).
Wyniki: etap2/runs/<data>_<nazwa>/ (etap2.log, vision.log, events.jsonl, report.md, integration.md).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etap2 import mission_runner  # noqa: E402

from . import faults  # noqa: E402
from .integration import VisionTargets, cfg_path, finalize_report, load_config  # noqa: E402


def resolve_dataset(name: str, cfg3: dict) -> Path:
    p = Path(name)
    if p.is_dir():
        return p.resolve()
    q = cfg_path(cfg3, cfg3["paths"]["datasets_root"]) / name
    if q.is_dir():
        return q
    raise SystemExit(f"--dataset: nie ma katalogu {p} ani {q} (dane od prowadzącego: zdjecia2/, zdjecia3/)")


def build_parser():
    p = mission_runner.build_parser("Etap 3: lot zintegrowany (wizja w locie -> cele -> aktualizacja misji)")
    p.add_argument("--dataset", required=True, help="przelot testowy ze zdjęciami: zdjecia2 | zdjecia3 | ścieżka")
    p.add_argument("--etap3-config", default=None, help="domyślnie etap3/config.yaml")
    faults.add_cli_args(p)
    return p


def main(argv=None) -> int:
    made = {}

    def factory(a, cfg, rdir):
        cfg3 = load_config(a.etap3_config)
        made.update(rdir=rdir, cfg3=cfg3)
        return VisionTargets(cfg3, resolve_dataset(a.dataset, cfg3), faults.from_args(a))
    code = mission_runner.main(argv, provider_factory=factory, parser=build_parser())
    if made:
        try:
            finalize_report(made["rdir"], made["cfg3"])     # oceny zrzutów z raportu Etapu 2 (.BIN)
        except Exception as e:
            print(f"Uzupełnienie raportu integracji nieudane: {e!r}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
