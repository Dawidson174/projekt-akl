"""Kontrakt między modułami Etapu 3: kamera -> proces wizji -> nadzór -> program misji.

Przepływ: ReplayFrameSource (camera.py) -> Frame -> proces wizji (vision_worker.py) -> VisionResult + VisionStatus
-> VisionSupervisor.decide (vision_supervisor.py) -> TargetDecision -> program misji (etap2/mission_runner.py)
liczy ogon misji v2 dla drop_targets i go wgrywa.

Wszystkie czasy `*_t` to sekundy z zegara time.time() (wspólny dla obu procesów); `t_utc` - ten sam zegar.
Obiekty przechodzą przez multiprocessing.Queue, więc są zwykłymi dataclasses (picklowalne).
"""
from __future__ import annotations

from dataclasses import dataclass, field

CLASSES = ("mannequin", "tent")


@dataclass
class Pose:
    lat: float
    lon: float
    alt_msl_m: float
    alt_agl_m: float | None
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    t_utc: float | None = None


@dataclass
class Frame:
    frame_id: int
    image_path: str | None             # None: kamera działa, ale w zbiorze nie ma zdjęcia blisko samolotu
    pose_photo: Pose | None            # poza z metadanych zdjęcia (do geolokalizacji)
    pose_sitl: Pose | None             # poza samolotu w SITL w chwili klatki (do logu i porównania)
    dist_m: float | None               # odległość pozycji zdjęcia od pozycji samolotu w SITL
    ok: bool = True
    error: str | None = None
    t: float | None = None             # chwila wykonania klatki (time.time())
    file: str | None = None            # nazwa pliku zdjęcia (klucz telemetrii Etapu 1)


@dataclass
class TargetEstimate:
    cls: str                           # mannequin | tent
    lat: float
    lon: float
    sigma_m: float
    cep50_m: float
    r95_m: float
    conf_max: float
    conf_mean: float
    n_obs: int


@dataclass
class VisionStatus:
    heartbeat_t: float | None = None
    frames_in: int = 0                 # klatki przyjęte przez proces wizji
    frames_bad: int = 0                # klatki odrzucone (nie do wczytania, bez telemetrii, odrzucone przez filtr)
    detections: int = 0
    last_frame_t: float | None = None  # ostatnia klatka z kamery (ustawia program misji po stronie kamery)
    last_error: str | None = None
    alive: bool = True                 # ustawia program misji: proc.is_alive()
    frames_processed: int = 0


@dataclass
class VisionResult:
    targets: dict                      # {cls: TargetEstimate | None}
    status: VisionStatus
    t_utc: float | None = None


@dataclass
class TargetDecision:
    drop_targets: dict                 # {cls: (lat, lon)} - ZAWSZE oba cele
    source: dict                       # {cls: "vision" | "fallback"}
    reasons: list = field(default_factory=list)
    failsafe: list = field(default_factory=list)
