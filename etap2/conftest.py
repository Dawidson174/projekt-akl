# pytest uruchamiany z etap2/ albo z Projekt_AKL/: pakiet etap2 i etap1.src muszą być importowalne.
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
