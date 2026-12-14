"""Kamera w SITL: zdjęcia testowe powiązane z pozycją samolotu (karta projektu, Etap 3).

ReplayFrameSource zastępuje kamerę w locie symulowanym. W fazie przeszukiwania, co `camera.period_s` sekund czasu
autopilota, bierze pozycję samolotu z SITL i podaje najbliższe zdjęcie z przelotu testowego (`--dataset`), jeśli jego
pozycja jest najdalej `camera.replay_max_dist_m` od samolotu; każde zdjęcie najwyżej raz. Gdy w pobliżu nie ma
zdjęcia, kamera nadal „działa” (klatka bez obrazu: liczy się do nadzoru kamery, nie trafia do detekcji).

Geolokalizacja celów używa pozy z METADANYCH ZDJĘCIA (telemetry.jsonl przelotu), a nie pozy SITL: piksel celu na
zdjęciu wynika z tego, gdzie i jak było ustawione urządzenie, które je zrobiło. Poza SITL w chwili klatki i jej
odległość od pozycji zdjęcia trafiają tylko do logu (ocena, jak dobrze odtworzenie oddaje lot).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

from etap2.e1 import get_logger

from .contracts import Frame, Pose

log = get_logger("camera")
R_EARTH = 6371000.0


def load_photo_index(dataset: Path) -> list[dict]:
    """Pozycje zdjęć z telemetry.jsonl przelotu (tylko pliki, które istnieją w katalogu)."""
    dataset = Path(dataset)
    p = dataset / "telemetry.jsonl"
    if not p.exists():
        raise FileNotFoundError(f"brak {p} - katalog przelotu testowego (dane od prowadzącego) nie jest kompletny")
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        f = r.get("file")
        if not f or r.get("lat") is None or not (dataset / f).exists():
            continue
        out.append({"file": f, "lat": float(r["lat"]), "lon": float(r["lon"]),
                    "alt_msl_m": float(r.get("alt_msl_m") or 0.0),
                    "agl": r.get("height_above_terrain_m"),
                    "roll_deg": float(r.get("roll_deg") or 0.0), "pitch_deg": float(r.get("pitch_deg") or 0.0),
                    "yaw_deg": float(r.get("yaw_deg") or 0.0), "t": r.get("pi_time")})
    if not out:
        raise ValueError(f"{p}: brak zdjęć z pozycją")
    return out


def dist_m(lat1, lon1, lat2, lon2):
    """Odległość pozioma (przybliżenie równoodległościowe, dokładne na odległościach strefy)."""
    lat1, lon1, lat2, lon2 = (np.asarray(v, float) for v in (lat1, lon1, lat2, lon2))
    dn = np.radians(lat2 - lat1) * R_EARTH
    de = np.radians(lon2 - lon1) * R_EARTH * np.cos(np.radians((lat1 + lat2) / 2))
    return np.hypot(dn, de)


class ReplayFrameSource:
    def __init__(self, dataset: Path, cfg_cam: dict, injector=None, photos: list[dict] | None = None,
                 clock=time.time):
        self.dataset = Path(dataset)
        self.period = float(cfg_cam["period_s"])
        self.max_dist = float(cfg_cam["replay_max_dist_m"])
        self.once = bool(cfg_cam.get("each_photo_once", True))
        self.inj = injector
        self.clock = clock
        self.photos = photos if photos is not None else load_photo_index(self.dataset)
        self._lat = np.array([p["lat"] for p in self.photos])
        self._lon = np.array([p["lon"] for p in self.photos])
        self.used: set[int] = set()
        self.next_id = 1
        self.last_sim_t: float | None = None
        self.last_frame_t: float | None = None      # time.time() ostatniej klatki (z obrazem albo bez)
        self.stats = {"ticks": 0, "frames_photo": 0, "frames_empty": 0, "frames_lost": 0, "frames_corrupt": 0}
        self.dists: list[float] = []
        log.info(f"Kamera (odtworzenie): {len(self.photos)} zdjęć z {self.dataset}, okres {self.period} s czasu "
                 f"autopilota, promień {self.max_dist} m, każde zdjęcie {'raz' if self.once else 'wielokrotnie'}")

    def zone_report(self, center_ll) -> dict:
        """Odległości pozycji zdjęć od środka strefy (sprawdzenie, czy przelot testowy leży w strefie misji)."""
        d = dist_m(center_ll[0], center_ll[1], self._lat, self._lon)
        return {"n": len(d), "min_m": float(d.min()), "median_m": float(np.median(d)), "max_m": float(d.max())}

    def nearest(self, lat: float, lon: float) -> tuple[int | None, float | None]:
        d = dist_m(lat, lon, self._lat, self._lon)
        if self.once and self.used:
            d = d.copy()
            d[list(self.used)] = np.inf
        i = int(np.argmin(d))
        if not math.isfinite(d[i]):
            return None, None
        return i, float(d[i])

    def tick(self, sim_t: float, pose_sitl: Pose) -> Frame | None:
        """Wołane w pętli programu misji. Zwraca klatkę, gdy minął okres kamery (czas autopilota), inaczej None."""
        if self.last_sim_t is not None and sim_t - self.last_sim_t < self.period:
            return None
        self.last_sim_t = sim_t
        self.stats["ticks"] += 1
        now = self.clock()
        if self.inj is not None and self.inj.stream_hung():
            self.stats["frames_lost"] += 1
            return None
        i, d = self.nearest(pose_sitl.lat, pose_sitl.lon)
        if i is not None and d <= self.max_dist:
            p = self.photos[i]
            if self.once:
                self.used.add(i)
            fr = Frame(frame_id=self.next_id, image_path=str(self.dataset / p["file"]), file=p["file"],
                       pose_photo=Pose(p["lat"], p["lon"], p["alt_msl_m"], p["agl"], p["roll_deg"], p["pitch_deg"],
                                       p["yaw_deg"], p["t"]),
                       pose_sitl=pose_sitl, dist_m=d, t=now)
        else:
            fr = Frame(frame_id=self.next_id, image_path=None, file=None, pose_photo=None, pose_sitl=pose_sitl,
                       dist_m=d, t=now)
        self.next_id += 1
        if self.inj is not None:
            orig = fr
            fr = self.inj.filter_frame(fr)
            if fr is None:
                self.stats["frames_lost"] += 1
                return None
            if fr.image_path != orig.image_path:
                self.stats["frames_corrupt"] += 1
        self.last_frame_t = now
        if fr.image_path:
            self.stats["frames_photo"] += 1
            self.dists.append(d)
            log.info(f"KLATKA {fr.frame_id}: {fr.file} odległość zdjęcie-samolot {d:.1f} m | SITL lat="
                     f"{pose_sitl.lat:.7f} lon={pose_sitl.lon:.7f} alt={pose_sitl.alt_msl_m:.1f} yaw="
                     f"{pose_sitl.yaw_deg:.0f} | zdjęcie lat={fr.pose_photo.lat:.7f} lon={fr.pose_photo.lon:.7f} "
                     f"alt={fr.pose_photo.alt_msl_m:.1f} yaw={fr.pose_photo.yaw_deg:.0f}")
        else:
            self.stats["frames_empty"] += 1
            log.debug(f"KLATKA {fr.frame_id}: brak zdjęcia w promieniu {self.max_dist} m "
                      f"(najbliższe {'-' if d is None else f'{d:.0f} m'})")
        return fr

    def summary(self) -> dict:
        s = dict(self.stats)
        if self.dists:
            s["dist_median_m"] = float(np.median(self.dists))
            s["dist_max_m"] = float(np.max(self.dists))
        s["photos_total"] = len(self.photos)
        return s
