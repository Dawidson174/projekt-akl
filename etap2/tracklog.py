"""Zapis przebiegu: ślad lotu track.csv (ograniczona częstotliwość) i dziennik zdarzeń events.jsonl.

events.jsonl - jedno zdarzenie w linii (przejścia stanów, kluczowe momenty ze stanem samolotu, zwolnienia,
decyzje failsafe, wersje misji); flush po każdym wpisie, żeby przerwanie programu nie traciło zdarzeń.
track.csv - próbki co 1/track_hz s czasu autopilota; flush co 10 wierszy (mały narzut, karta rozdz. 5).
"""
from __future__ import annotations

import csv
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

TRACK_FIELDS = ["t_boot_s", "utc", "state", "phase", "mission_seq", "mode", "armed", "lat", "lon", "alt_msl", "alt_rel",
                "agl_nmt", "roll", "pitch", "yaw", "course", "groundspeed", "airspeed", "climb", "throttle", "voltage",
                "servo_p1", "servo_p2", "landed_state", "wind_dir", "wind_speed"]


def _clean(o):
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


class EventLog:
    def __init__(self, path: Path):
        self.f = open(path, "a", encoding="utf-8")

    def write(self, kind: str, **data):
        rec = {"utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "kind": kind, **_clean(data)}
        self.f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        self.f.flush()
        return rec

    def close(self):
        try:
            self.f.flush()
            os.fsync(self.f.fileno())
            self.f.close()
        except Exception:
            pass


class TrackWriter:
    def __init__(self, path: Path, hz: float, servo_channels):
        self.f = open(path, "w", newline="", encoding="utf-8")
        self.w = csv.writer(self.f)
        self.w.writerow(TRACK_FIELDS)
        self.period = 1.0 / float(hz)
        self.last_t = -1e9
        self.rows = 0
        self.ch = list(servo_channels)

    def maybe_write(self, tel, state: str, phase: str, agl):
        if tel.lat is None or tel.gps_fix < 3 or (tel.ekf_flags & 0x37) != 0x37 or tel.t_boot_s - self.last_t < self.period:
            return False                                         # bez fixu 3D i gotowości EKF pozycja/wysokość niewiarygodne
        self.last_t = tel.t_boot_s
        course = (np.degrees(np.arctan2(tel.ve, tel.vn)) % 360) if (tel.vn or tel.ve) else tel.hdg
        self.w.writerow([f"{tel.t_boot_s:.3f}", datetime.now(timezone.utc).isoformat(timespec="milliseconds"), state,
                         phase, tel.mission_seq, tel.mode, int(tel.armed), f"{tel.lat:.7f}", f"{tel.lon:.7f}",
                         f"{tel.alt_msl:.2f}", f"{tel.alt_rel:.2f}", "" if agl is None else f"{agl:.2f}",
                         f"{tel.roll:.2f}", f"{tel.pitch:.2f}", f"{tel.yaw:.2f}", f"{course:.2f}",
                         f"{tel.groundspeed:.2f}", f"{tel.airspeed:.2f}", f"{tel.climb:.2f}", tel.throttle,
                         "" if tel.voltage is None else f"{tel.voltage:.3f}", tel.servo.get(self.ch[0], ""),
                         tel.servo.get(self.ch[1], ""), tel.landed_state,
                         "" if tel.wind_dir is None else f"{tel.wind_dir:.1f}",
                         "" if tel.wind_speed is None else f"{tel.wind_speed:.2f}"])
        self.rows += 1
        if self.rows % 10 == 0:
            self.f.flush()
        return True

    def close(self):
        try:
            self.f.flush()
            self.f.close()
        except Exception:
            pass
