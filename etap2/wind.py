"""Wiatr w planowaniu misji: skąd program go bierze, jak ocenia szacunek autopilota i której wartości używa.

Źródła, w kolejności użycia:
  1. W locie (DROP_UPDATE): szacunek autopilota z komunikatu WIND (ArduPlane: AP_AHRS::get_wind, przy EKF3 stan
     filtru z fuzji prędkości względem powietrza). Uśredniany wektorowo z ostatnich `avg_window_s` przeszukiwania.
     ArduPlane wysyła WIND także wtedy, gdy sam nie uznaje szacunku za ważny (GCS_MAVLink_Plane::send_wind:
     "send the estimate even if it is not marked valid"), więc o wiarygodności decyduje program: liczba próbek
     >= `min_samples` i rozrzut (RMS odchyłek wektorów od średniej) <= `max_rms_ms`.
  2. Przed startem, tylko w SITL (tryb testowy): SIM_WIND_SPD / SIM_WIND_DIR odczytane z autopilota, czyli
     prawdziwy wiatr symulatora. Na sprzęcie odpowiednika nie ma, a szacunek EKF na ziemi nic nie znaczy (brak
     przepływu powietrza), więc kierunek startu wybiera się z prognozy / pomiaru na lotnisku (źródło 3).
  3. config.yaml, sekcja `wind` (prognoza / pomiar na lotnisku): zapas, gdy 1 albo 2 niedostępne lub niewiarygodne.

Prawdziwy wiatr SITL służy też do OCENY zrzutu (przewidywany punkt uderzenia przy wietrze rzeczywistym), nigdy do
planowania przelotu zrzutowego - ten korzysta wyłącznie ze źródła 1 (albo 3).

Konwencje: kierunek wiatru = skąd wieje (meteorologiczna, jak SIM_WIND_DIR i WIND.direction); wektor (N, E) =
prędkość masy powietrza, czyli dokąd wieje.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field

import numpy as np

from .geometry import unit


def wind_ne(speed_ms: float, from_deg: float) -> tuple[float, float]:
    """Wiatr meteorologiczny (skąd wieje) -> wektor prędkości powietrza (N, E) [m/s] (dokąd wieje)."""
    u = unit(from_deg)
    return (-speed_ms * float(u[0]), -speed_ms * float(u[1]))


def headwind(speed_ms: float, from_deg: float, heading_deg: float) -> float:
    """Składowa wiatru czołowego dla kursu heading (dodatnia = pod wiatr)."""
    return speed_ms * math.cos(math.radians(from_deg - heading_deg))


def from_ne(vn: float, ve: float) -> tuple[float, float]:
    """Wektor (N, E) dokąd wieje -> (prędkość, skąd wieje [deg])."""
    sp = math.hypot(vn, ve)
    return sp, (math.degrees(math.atan2(-ve, -vn)) % 360 if sp > 1e-9 else 0.0)


@dataclass
class Wind:
    speed_ms: float
    from_deg: float
    source: str                                   # skąd wartość (do logu i raportu)
    detail: dict = field(default_factory=dict)    # statystyki szacunku, parametry SITL itp.

    @property
    def ne(self) -> tuple[float, float]:
        return wind_ne(self.speed_ms, self.from_deg)

    def headwind(self, heading_deg: float) -> float:
        return headwind(self.speed_ms, self.from_deg, heading_deg)

    def components(self, course_deg: float) -> tuple[float, float]:
        """(wzdłuż kursu, w poprzek) [m/s]: wzdłuż > 0 = wiatr w plecy, w poprzek > 0 = wieje w prawo od kursu."""
        w = np.array(self.ne)
        u = unit(course_deg)
        return float(w @ u), float(u[0] * w[1] - u[1] * w[0])

    def label(self) -> str:
        return f"{self.speed_ms:.2f} m/s z {self.from_deg:.0f}° ({self.source})"

    def to_dict(self) -> dict:
        n, e = self.ne
        return {"speed_ms": self.speed_ms, "from_deg": self.from_deg, "n_ms": n, "e_ms": e, "source": self.source,
                **({"detail": self.detail} if self.detail else {})}


def config_wind(cfg: dict) -> Wind:
    w = cfg["wind"]
    return Wind(float(w["speed_ms"]), float(w["from_deg"]) % 360, "config.yaml: wind (prognoza / pomiar na lotnisku)")


def sitl_wind_cfg(cfg: dict) -> dict:
    """Wiatr symulatora do zapisania w SIM_WIND_* (sitl_launch): sitl.wind z configu, null = jak sekcja wind."""
    s = (cfg.get("sitl") or {}).get("wind") or {}
    w = cfg["wind"]
    sp = s.get("speed_ms")
    return {"speed_ms": float(w["speed_ms"] if sp is None else sp),
            "from_deg": float((w["from_deg"] if s.get("from_deg") is None else s["from_deg"]) % 360),
            "turbulence": float(s.get("turbulence") or 0.0), "hold_until_arm": bool(s.get("hold_until_arm", False)),
            "settle_s": float(s.get("settle_s", 0.0))}


def profile_factor(sim: dict, agl_m: float) -> float:
    """Mnożnik prędkości wiatru SITL na wysokości agl_m (AP_HAL/SIMState.cpp update_simulated_wind):
    SIM_WIND_T 0 = sqrt(h / SIM_WIND_T_ALT) poniżej T_ALT, 1 = bez profilu, 2 = liniowo (T_COEF)."""
    t, alt = int(sim.get("SIM_WIND_T", 1)), float(sim.get("SIM_WIND_T_ALT", 60.0))
    sp = float(sim.get("SIM_WIND_SPD", 0.0))
    if t == 0:
        return math.sqrt(max(agl_m / alt, 0.0)) if agl_m < alt else 1.0
    if t == 2 and sp > 0:
        return max(sp + (agl_m - alt) * float(sim.get("SIM_WIND_T_COEF", 0.01)), 0.0) / sp
    return 1.0


def sitl_true_wind(sim: dict, agl_m: float) -> Wind:
    """Prawdziwy wiatr symulatora na wysokości agl_m z parametrów SIM_WIND_* odczytanych z autopilota."""
    f = profile_factor(sim, agl_m)
    return Wind(float(sim["SIM_WIND_SPD"]) * f, float(sim["SIM_WIND_DIR"]) % 360,
                f"SITL SIM_WIND_* (wiatr rzeczywisty symulatora{'' if f == 1.0 else f' na {agl_m:.0f} m AGL'})",
                {k: v for k, v in sim.items()})


class WindEstimator:
    """Próbki WIND autopilota (1 Hz) z czasem autopilota; średnia wektorowa z okna i ocena wiarygodności."""

    def __init__(self, cfg: dict, clock):
        c = cfg["wind_estimate"]
        self.window_s = float(c["avg_window_s"])
        self.min_samples = int(c["min_samples"])
        self.max_rms = float(c["max_rms_ms"])
        self.min_valid = float(c["min_valid_ms"])
        self.clock = clock                          # () -> czas autopilota [s] (WIND nie ma znacznika czasu)
        self.samples = deque(maxlen=7200)           # (t_boot_s, vn, ve)

    def observe(self, msg, t):
        if t == "WIND":
            vn, ve = wind_ne(float(msg.speed), float(msg.direction) % 360)
            self.samples.append((float(self.clock()), vn, ve))

    def stats(self, t_now: float, t_from: float | None = None) -> dict:
        lo = t_now - self.window_s if t_from is None else max(t_now - self.window_s, t_from)
        S = np.array([s for s in self.samples if lo <= s[0] <= t_now]) if self.samples else np.empty((0, 3))
        if len(S) == 0:
            return {"n": 0, "window_s": [lo, t_now]}
        mn, me = float(S[:, 1].mean()), float(S[:, 2].mean())
        sp, frm = from_ne(mn, me)
        rms = float(np.sqrt(((S[:, 1] - mn) ** 2 + (S[:, 2] - me) ** 2).mean()))
        inst = np.hypot(S[:, 1], S[:, 2])
        return {"n": int(len(S)), "window_s": [float(S[0, 0]), float(S[-1, 0])], "n_ms": mn, "e_ms": me,
                "speed_ms": sp, "from_deg": frm, "rms_ms": rms, "speed_min_ms": float(inst.min()),
                "speed_max_ms": float(inst.max()), "last": {"t": float(S[-1, 0]), **dict(zip(("speed_ms", "from_deg"),
                                                                                            from_ne(S[-1, 1], S[-1, 2])))}}

    def decide(self, t_now: float, t_from: float | None, fallback: Wind) -> Wind:
        """Wiatr do planowania przelotu zrzutowego i lądowania: szacunek autopilota albo zapas z configu."""
        st = self.stats(t_now, t_from)
        win = f"ostatnie {self.window_s:.0f} s przeszukiwania"
        if st["n"] < self.min_samples:
            return Wind(fallback.speed_ms, fallback.from_deg,
                        f"{fallback.source} - szacunek autopilota niedostępny ({st['n']} próbek WIND < "
                        f"{self.min_samples} w oknie: {win})", {"estimate": st, "reliable": False})
        if st["rms_ms"] > self.max_rms:
            return Wind(fallback.speed_ms, fallback.from_deg,
                        f"{fallback.source} - szacunek autopilota niewiarygodny (rozrzut RMS {st['rms_ms']:.2f} m/s > "
                        f"{self.max_rms} m/s, {win})", {"estimate": st, "reliable": False})
        if st["speed_ms"] < self.min_valid:
            return Wind(0.0, st["from_deg"], f"autopilot WIND, średnia z {st['n']} próbek ({win}) "
                        f"{st['speed_ms']:.2f} m/s < {self.min_valid} m/s -> przyjęto 0", {"estimate": st, "reliable": True})
        return Wind(st["speed_ms"], st["from_deg"], f"autopilot WIND, średnia wektorowa z {st['n']} próbek ({win}), "
                    f"rozrzut RMS {st['rms_ms']:.2f} m/s", {"estimate": st, "reliable": True})
