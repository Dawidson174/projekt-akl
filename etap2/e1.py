"""Most do kodu Etapu 1 (import, bez kopiowania).

etap1/ nie ma __init__.py, więc przy Projekt_AKL/ w sys.path jest pakietem przestrzeni nazw (PEP 420),
a etap1/src/ zwykłym pakietem z importami względnymi. Dzięki temu Etap 2 używa dokładnie tych samych modułów
co Etap 1 (jeden logger, jeden model balistyczny, ta sama spirala i ten sam planer przelotu zrzutowego),
a w Etapie 3 oba programy łączą się bez zmian w etap1.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # Projekt_AKL/
ETAP1_DIR = ROOT / "etap1"
ETAP2_DIR = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etap1.src import drop_planner as dp            # noqa: E402  dojście Dubinsa, przelot zrzutowy, punkty zapasowe
from etap1.src import search_planner as sp          # noqa: E402  spirala racetrack, ocena pokrycia, eksport QGC WPL
from etap1.src.ballistics import Payload, log_params, release_offset, simulate  # noqa: E402
from etap1.src.geo import LocalFrame, Terrain       # noqa: E402
from etap1.src.logger import get_logger, run_dir, setup_logging  # noqa: E402

__all__ = ["dp", "sp", "Payload", "log_params", "release_offset", "simulate", "LocalFrame", "Terrain",
           "get_logger", "run_dir", "setup_logging", "ROOT", "ETAP1_DIR", "ETAP2_DIR"]
