"""Wspólne logowanie dla wszystkich modułów Etapu 1.

Wymagania (karta projektu, rozdz. 5):
- każdy wpis: czas UTC, czas od startu programu, nazwa modułu, poziom, treść,
- każde uruchomienie -> osobny katalog logs/YYYYMMDD_HHMMSS/,
- zapis bieżący: flush natychmiast dla WARNING/ERROR, dla pozostałych co N wpisów
  lub co T sekund (mały narzut), plus flush przy wyjściu (atexit) i przy sygnale.
"""
from __future__ import annotations

import atexit
import logging
import os
import signal
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

_T0 = time.monotonic()
_RUN_DIR: Path | None = None
_HANDLER: "FlushingFileHandler | None" = None


class _Formatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        utc = datetime.fromtimestamp(record.created, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        rel = record.created_mono - _T0 if hasattr(record, "created_mono") else time.monotonic() - _T0
        return f"{utc} | +{rel:10.3f}s | {record.name.removeprefix('akl.'):<12s} | {record.levelname:<7s} | {record.getMessage()}"


class FlushingFileHandler(logging.FileHandler):
    """Plik logu z wymuszonym flush: zawsze dla >=WARNING, okresowo dla reszty."""

    def __init__(self, path: Path, flush_every: int = 50, flush_interval_s: float = 1.0):
        super().__init__(path, mode="a", encoding="utf-8", delay=False)
        self.flush_every = flush_every
        self.flush_interval_s = flush_interval_s
        self._pending = 0
        self._last_flush = time.monotonic()

    def emit(self, record: logging.LogRecord) -> None:
        record.created_mono = time.monotonic()
        try:
            msg = self.format(record)
            self.stream.write(msg + "\n")
            self._pending += 1
            now = record.created_mono
            if (record.levelno >= logging.WARNING or self._pending >= self.flush_every
                    or now - self._last_flush >= self.flush_interval_s):
                self.hard_flush(fsync=record.levelno >= logging.ERROR)
        except Exception:  # pragma: no cover
            self.handleError(record)

    def hard_flush(self, fsync: bool = False) -> None:
        if self.stream and not self.stream.closed:
            self.stream.flush()
            if fsync:
                os.fsync(self.stream.fileno())
        self._pending = 0
        self._last_flush = time.monotonic()


def setup_logging(log_root: str | Path = "logs", console_level: int = logging.INFO,
                  run_name: str | None = None, log_name: str = "etap1.log") -> Path:
    """Tworzy katalog logs/YYYYMMDD_HHMMSS[_nazwa]/ i podpina handler pliku. Idempotentne.
    log_name - nazwa pliku logu w katalogu przebiegu (Etap 2 używa tego samego loggera)."""
    global _RUN_DIR, _HANDLER
    if _RUN_DIR is not None:
        return _RUN_DIR
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_dir = Path(log_root) / (stamp + (f"_{run_name}" if run_name else ""))
    i = 1
    while run_dir.exists():  # dwa uruchomienia w tej samej sekundzie
        run_dir = Path(log_root) / f"{stamp}_{i}"
        i += 1
    run_dir.mkdir(parents=True)
    root = logging.getLogger("akl")
    root.setLevel(logging.DEBUG)
    root.propagate = False
    fmt = _Formatter()
    _HANDLER = FlushingFileHandler(run_dir / log_name)
    _HANDLER.setLevel(logging.DEBUG)
    _HANDLER.setFormatter(fmt)
    root.addHandler(_HANDLER)
    con = logging.StreamHandler(sys.stderr)
    con.setLevel(console_level)
    con.setFormatter(fmt)
    root.addHandler(con)
    _RUN_DIR = run_dir

    atexit.register(_final_flush)
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            prev = signal.getsignal(sig)

            def _h(signum, frame, _prev=prev):
                get_logger("logger").error(f"Przerwanie sygnałem {signum} - zapisuję log")
                _final_flush()
                if callable(_prev):
                    _prev(signum, frame)
                else:
                    sys.exit(128 + signum)
            signal.signal(sig, _h)
        except (ValueError, OSError):  # nie w głównym wątku
            pass
    get_logger("logger").info(f"Start logowania, katalog: {run_dir}")
    return run_dir


def _final_flush() -> None:
    if _HANDLER is not None:
        try:
            _HANDLER.hard_flush(fsync=True)
        except Exception:
            pass


def get_logger(module: str) -> logging.Logger:
    return logging.getLogger(f"akl.{module}")


def run_dir() -> Path | None:
    return _RUN_DIR
