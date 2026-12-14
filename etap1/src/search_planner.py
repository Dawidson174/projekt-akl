"""Planer trasy przeszukiwania strefy dla stałopłata.

python -m src.search_planner --config config.yaml      ->  results/search_plan/

Dane z Etapu 1 nagrał dron wielowirnikowy (pasy z zawrotami w miejscu). Stałopłat nie zawróci w miejscu:
minimalny promień zakrętu R = V^2 / (g tan(phi_max)) (34,6 m przy 14 m/s i 30 deg), więc zawrót na sąsiedni
pas wymaga odstępu >= 2R (69 m), a odstęp pasów z kamery to ok. 18 m.

Wzorzec domyślny: ROZSZERZAJĄCA SIĘ SPIRALA PROSTOKĄTNA ("stadionowa", racetrack) od środka strefy,
wyrównana z dłuższym bokiem strefy (jak expanding square / expanding spiral w procedurach SAR):
  - pas 0 = przelot wzdłuż osi strefy przez jej środek (najbardziej prawdopodobne położenie celu
    obejrzane najwcześniej),
  - dalej pasy na przemian po obu stronach osi w odległości k * s, s = pas_pokrycia * (1 - nakładanie),
    zawsze z zakrętem w tę samą stronę (spirala), ostatni pas po każdej stronie dociągnięty do krawędzi strefy,
  - proste (jedyne odcinki z użytecznymi, pionowymi zdjęciami) wzdłuż dłuższego boku, zakręty poza strefą
    (proste przedłużone o turn_margin_m za krawędź),
  - każde połączenie pasów = najkrótsza ścieżka Dubinsa (moduł drop_planner) o promieniu R. Tam, gdzie
    odstęp pasów < 2R (wnętrze spirali), Dubins daje zakręt typu "łza"/omega (> 180 deg skrętu) - jest
    dłuższy, ale wykonalny; planer raportuje każdy taki zakręt.

Ocena trasy (evaluate): kamera wyzwalana ze stałą częstotliwością na całej trasie; do pokrycia liczą się
tylko kadry z przechyleniem <= max_useful_bank_deg (w zakręcie 30 deg środek kadru ucieka o H tan(30) = 29 m).
Pokrycie liczone na siatce (1 m) wewnątrz wielokąta strefy. Porównanie z przeszukiwaniem pasami
(lawnmower, lawnmower_skip = co drugi pas) na tym samym zestawie pasów.

Układ strefy: x wzdłuż dłuższej osi, y w lewo od niej (prawoskrętny, jak E/N), początek w środku
ciężkości wielokąta strefy. Kąty theta matematyczne (od osi x, przeciwnie do wskazówek zegara).
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

from .drop_planner import dubins_shortest, turn_radius
from .geo import LocalFrame
from .logger import get_logger, run_dir, setup_logging

log = get_logger("search_planner")
G0 = 9.80665
PATTERN_PL = {"spiral": "spirala od środka (racetrack)", "lawnmower_skip": "pasy z przeskokiem (co drugi)",
              "lawnmower": "pasy kolejno (kosiarka)", "lanes_optimal": "pasy, optymalna kolejność (odniesienie)"}


# ============================================================================ strefa
class Zone:
    """Wielokąt strefy w lokalnym układzie metrycznym + układ wyrównany z dłuższą osią."""

    def __init__(self, corners_latlon, first_leg_heading_deg="auto"):
        c = np.asarray(corners_latlon, float)
        self.corners_latlon = c
        self.frame = LocalFrame(float(c[:, 0].mean()), float(c[:, 1].mean()))
        n, e = self.frame.to_ne(c[:, 0], c[:, 1])
        P = np.c_[e, n]
        x, y = P[:, 0], P[:, 1]
        x1, y1 = np.roll(x, -1), np.roll(y, -1)
        cr = x * y1 - x1 * y
        A = cr.sum() / 2
        self.area_m2 = float(abs(A))
        self.center_en = np.array([((x + x1) * cr).sum() / (6 * A), ((y + y1) * cr).sum() / (6 * A)])
        d = np.roll(P, -1, axis=0) - P
        k = int(np.argmax(np.hypot(d[:, 0], d[:, 1])))
        a = math.atan2(d[k, 1], d[k, 0])                      # kąt dłuższego boku (od E, CCW)
        psi = (90.0 - math.degrees(a)) % 360                  # ten sam kierunek jako kurs lotniczy
        if first_leg_heading_deg in (None, "auto"):
            flip = psi >= 180.0                               # zwrot osi z kursem w [0, 180)
        else:
            diff = (psi - float(first_leg_heading_deg) + 180) % 360 - 180
            flip = abs(diff) > 90
        self.axis = a + math.pi if flip else a
        self.ex = np.array([math.cos(self.axis), math.sin(self.axis)])
        self.ey = np.array([-math.sin(self.axis), math.cos(self.axis)])
        self.poly = self.to_zone(P[:, 0], P[:, 1])
        self.x_min, self.y_min = self.poly.min(axis=0)
        self.x_max, self.y_max = self.poly.max(axis=0)

    # (E, N) <-> (x, y) strefy
    def to_zone(self, e, n):
        v = np.c_[np.asarray(e, float) - self.center_en[0], np.asarray(n, float) - self.center_en[1]]
        return np.c_[v @ self.ex, v @ self.ey]

    def to_en(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        return (self.center_en[0] + x * self.ex[0] + y * self.ey[0],
                self.center_en[1] + x * self.ex[1] + y * self.ey[1])

    def to_latlon(self, x, y):
        e, n = self.to_en(x, y)
        return self.frame.to_latlon(n, e)

    def heading_deg(self, theta):
        """Kąt theta w układzie strefy -> kurs lotniczy [deg]."""
        return (90.0 - np.degrees(np.asarray(theta) + self.axis)) % 360

    @property
    def length_m(self):
        return float(self.x_max - self.x_min)

    @property
    def width_m(self):
        return float(self.y_max - self.y_min)

    def contains(self, x, y):
        from matplotlib.path import Path as MPath
        return MPath(self.poly).contains_points(np.c_[np.ravel(x), np.ravel(y)]).reshape(np.shape(x))

    def strip_x_range(self, y_lo, y_hi):
        """Zakres x części strefy leżącej w pasie y_lo <= y <= y_hi (obcinanie Sutherlanda-Hodgmana)."""
        def clip(poly, keep, inter):
            out = []
            for i in range(len(poly)):
                p, q = poly[i], poly[(i + 1) % len(poly)]
                if keep(q):
                    if not keep(p):
                        out.append(inter(p, q))
                    out.append(q)
                elif keep(p):
                    out.append(inter(p, q))
            return out

        def at_y(yv):
            return lambda p, q: (p[0] + (q[0] - p[0]) * (yv - p[1]) / (q[1] - p[1]), yv)

        poly = [tuple(p) for p in self.poly]
        poly = clip(poly, lambda p: p[1] >= y_lo, at_y(y_lo))
        poly = clip(poly, lambda p: p[1] <= y_hi, at_y(y_hi)) if poly else []
        if not poly:
            return None
        xs = [p[0] for p in poly]
        return min(xs), max(xs)


# ============================================================================ parametry
@dataclass
class SearchParams:
    speed_ms: float = 14.0
    agl_m: float = 50.0
    turn_bank_deg: float = 30.0
    footprint_along_m: float = 36.0
    footprint_cross_m: float = 22.5
    overlap_cross: float = 0.20
    overlap_along: float = 0.60
    photo_rate_hz: float | None = None
    max_useful_bank_deg: float = 10.0
    roll_rate_deg_s: float = 45.0
    turn_margin_m: float = 10.0
    spiral_turn: str = "left"
    # Etap 2 (pokrycie z rzeczywistego śladu SITL); wartości domyślne = zachowanie z Etapu 1
    edge_margin_m: float = 0.0              # kadr skrajnych pasów sięga tyle poza długą krawędź strefy
    loop_bank_deg: float | None = None      # przechylenie dla połączeń-pętli (odstęp pasów < 2R); None = turn_bank_deg
    turn_margin_entry_m: float | None = None  # prosta przed wejściem nad strefę; None = turn_margin_m (wyjście bez zmian)
    wind_speed_ms: float = 0.0              # siła wiatru: promień łuków i proste poza strefą dla prędkości nad ziemią V + w
    skip_lanes: int = 2
    coverage_grid_m: float = 1.0
    sample_step_m: float = 1.0
    camera_long_side: str = "along_track"

    @property
    def turn_speed_ms(self):
        """Największa prędkość nad ziemią w zakręcie (lot z wiatrem): V + w. Trasa jest zadana nad ziemią, więc promień
        wykonalny przy danym przechyleniu rośnie z kwadratem tej prędkości. Zależy tylko od siły wiatru, nie od kierunku."""
        return self.speed_ms + self.wind_speed_ms

    @property
    def radius_m(self):
        return turn_radius(self.turn_speed_ms, self.turn_bank_deg, G0)

    @property
    def loop_radius_m(self):
        """Promień łuków w połączeniach wymagających pętli (odstęp pasów < 2R)."""
        if self.loop_bank_deg is None:
            return self.radius_m
        return turn_radius(self.turn_speed_ms, self.loop_bank_deg, G0)

    @property
    def entry_margin_m(self):
        """Prosta przed wejściem nad strefę: odpowiada czasowi wyprowadzenia z zakrętu, więc rośnie z prędkością."""
        m = self.turn_margin_m if self.turn_margin_entry_m is None else self.turn_margin_entry_m
        return m * self.turn_speed_ms / self.speed_ms

    @property
    def exit_margin_m(self):
        return self.turn_margin_m * self.turn_speed_ms / self.speed_ms

    @property
    def lane_spacing_m(self):
        return self.footprint_cross_m * (1 - self.overlap_cross)

    @property
    def rate_hz(self):
        if self.photo_rate_hz:
            return float(self.photo_rate_hz)
        return self.speed_ms / (self.footprint_along_m * (1 - self.overlap_along))

    @property
    def photo_spacing_m(self):
        return self.speed_ms / self.rate_hz

    @property
    def roll_ramp_m(self):
        """Droga przebyta podczas wejścia w przechylenie zakrętu (0 -> turn_bank)."""
        return self.turn_speed_ms * self.turn_bank_deg / self.roll_rate_deg_s

    @classmethod
    def from_cfg(cls, cfg: dict, cfg_dir: Path | None = None) -> "SearchParams":
        s, cam = cfg["search"], cfg["camera"]
        H = float(s["agl_m"])
        long_m = H * cam["width_px"] * cam["pixel_size_um"] * 1e-3 / cam["focal_mm"]
        short_m = H * cam["height_px"] * cam["pixel_size_um"] * 1e-3 / cam["focal_mm"]
        side = camera_long_side(cfg, cfg_dir)
        along, cross = (long_m, short_m) if side == "along_track" else (short_m, long_m)
        rate = s.get("photo_rate_hz", "auto")
        opt = lambda k: None if s.get(k) in (None, "none") else float(s[k])
        return cls(speed_ms=float(s["speed_ms"]), agl_m=H, turn_bank_deg=float(s["turn_bank_deg"]),
                   footprint_along_m=along, footprint_cross_m=cross, overlap_cross=float(s["overlap_cross"]),
                   overlap_along=float(s["overlap_along"]), photo_rate_hz=None if rate in (None, "auto") else float(rate),
                   max_useful_bank_deg=float(s["max_useful_bank_deg"]), roll_rate_deg_s=float(s["roll_rate_deg_s"]),
                   turn_margin_m=float(s["turn_margin_m"]), spiral_turn=s.get("spiral_turn", "left"),
                   skip_lanes=int(s.get("skip_lanes", 2)), coverage_grid_m=float(s["coverage_grid_m"]),
                   sample_step_m=float(s["sample_step_m"]), camera_long_side=side,
                   edge_margin_m=float(s.get("edge_margin_m", 0.0)), loop_bank_deg=opt("loop_bank_deg"),
                   turn_margin_entry_m=opt("turn_margin_entry_m"))


def camera_long_side(cfg: dict, cfg_dir: Path | None) -> str:
    """Orientacja kadru względem kierunku lotu. auto = z wariantu montażu (rot90/rot270: dłuższy bok
    kadru wzdłuż osi kadłuba)."""
    side = cfg["search"].get("camera_long_side", "auto")
    if side != "auto":
        return side
    variant = cfg["camera"]["mount"]["variant"]
    if variant == "auto" and cfg_dir is not None:
        p = Path(cfg_dir) / "data" / "mount_calibration.json"
        variant = json.loads(p.read_text())["variant"] if p.exists() else "rot0"
    return "along_track" if ("rot90" in variant or "rot270" in variant) else "cross_track"


# ============================================================================ geometria trasy
@dataclass
class Seg:
    kind: str           # 'S' | 'L' | 'R'
    x: float
    y: float
    th: float
    length: float
    role: str           # 'leg' (pas przeszukiwania) | 'turn' (połączenie Dubinsa)
    idx: int            # numer pasa (leg) albo połączenia (turn: połączenie przed pasem idx)
    s0: float = 0.0     # odległość od początku trasy
    r: float = 0.0      # promień łuku, jeśli inny niż R trasy (pętla z loop_bank_deg); 0 = R trasy

    def point(self, d, R):
        R = self.r or R
        if self.kind == "S":
            return self.x + d * math.cos(self.th), self.y + d * math.sin(self.th), self.th
        k = 1.0 if self.kind == "L" else -1.0
        th = self.th + k * d / R
        return (self.x + R / k * (math.sin(th) - math.sin(self.th)),
                self.y - R / k * (math.cos(th) - math.cos(self.th)), th)


@dataclass
class Route:
    pattern: str
    params: SearchParams
    zone: Zone
    legs: list
    conns: list
    segs: list
    length_m: float = 0.0
    metrics: dict = field(default_factory=dict)

    @property
    def R(self):
        return self.params.radius_m

    def seg_at(self, s):
        i = int(np.searchsorted([g.s0 for g in self.segs], s, side="right") - 1)
        return max(0, min(i, len(self.segs) - 1))

    def roll_at(self, i, d):
        """Przechylenie [deg] (dodatnie = prawe skrzydło w dół) w punkcie d segmentu i, z rampą
        wejścia/wyjścia z zakrętu na prostych."""
        g, p = self.segs[i], self.params
        bank = lambda seg: p.loop_bank_deg if (seg.r and p.loop_bank_deg is not None) else p.turn_bank_deg
        if g.kind == "L":
            return -bank(g)
        if g.kind == "R":
            return bank(g)
        roll, ramp = 0.0, p.roll_ramp_m
        for j, dist in ((i - 1, d), (i + 1, g.length - d)):
            if 0 <= j < len(self.segs) and self.segs[j].kind != "S" and dist < ramp:
                r = (bank(self.segs[j]) if self.segs[j].kind == "R" else -bank(self.segs[j])) * (1 - dist / ramp)
                if abs(r) > abs(roll):
                    roll = r
        return roll

    def pose_at(self, s):
        i = self.seg_at(s)
        g = self.segs[i]
        d = min(max(s - g.s0, 0.0), g.length)
        x, y, th = g.point(d, self.R)
        return x, y, th, self.roll_at(i, d), g

    def sample(self, step=None):
        """Próbki trasy: dict tablic x, y, th, roll, role, s."""
        step = step or self.params.sample_step_m
        out = {k: [] for k in ("x", "y", "th", "roll", "role", "s", "seg")}
        for i, g in enumerate(self.segs):
            n = max(1, int(math.ceil(g.length / step)))
            for d in np.linspace(0, g.length, n + 1)[(0 if i == 0 else 1):]:
                x, y, th = g.point(d, self.R)
                for k, v in zip(("x", "y", "th", "roll", "role", "s", "seg"),
                                (x, y, th, self.roll_at(i, d), g.role, g.s0 + d, i)):
                    out[k].append(v)
        return {k: np.array(v) for k, v in out.items()}

    def start_pose(self):
        g = self.segs[0]
        return g.x, g.y, g.th

    def end_pose(self):
        g = self.segs[-1]
        return g.point(g.length, self.R)

    def latlon(self, x, y):
        la, lo = self.zone.to_latlon(x, y)
        return np.asarray(la), np.asarray(lo)


def lane_offsets(zone: Zone, p: SearchParams):
    """Offsety pasów: 0 (oś przez środek), +-k*s; ostatni pas dociągnięty tak, by pas pokrycia sięgał
    krawędzi strefy + edge_margin_m (mniejszy odstęp = większe nakładanie). Zwraca (dodatnie, ujemne) od środka
    na zewnątrz. Zapas przy krawędzi nie dokłada pasa, dopóki mieści się w luzie ostatniego odstępu."""
    s, half = p.lane_spacing_m, p.footprint_cross_m / 2
    m = p.edge_margin_m

    def side(lim):
        out, k = [], 1
        while lim > 1e-6:
            y = k * s
            if y >= lim - 1e-6:
                out.append(lim)
                break
            if m > 0 and y >= lim - m - 1e-6 and lim - y < 0.1 * s:
                out.append(y)       # kadr sięga już krawędzi, brakuje < 10% odstępu do pełnego zapasu: bez pasa 0,x m obok
                break
            out.append(y)
            k += 1
        return out
    return side(zone.y_max - half + m), [-v for v in side(-(zone.y_min + half) + m)]


def make_leg(zone: Zone, p: SearchParams, y: float, direction: int, idx: int) -> dict:
    half = p.footprint_cross_m / 2
    rng = zone.strip_x_range(y - half, y + half)
    if rng is None:
        raise ValueError(f"Pas y={y:.1f} m nie przecina strefy")
    m_in, m_out = p.entry_margin_m, p.exit_margin_m
    xa, xb = (rng[0] - m_in, rng[1] + m_out) if direction > 0 else (rng[0] - m_out, rng[1] + m_in)
    if direction > 0:
        start, end = (xa, y, 0.0), (xb, y, 0.0)
    else:
        start, end = (xb, y, math.pi), (xa, y, math.pi)
    return {"idx": idx, "y": float(y), "dir": direction, "start": start, "end": end, "length": xb - xa,
            "zone_x": (float(rng[0]), float(rng[1]))}


def lane_order(zone: Zone, p: SearchParams, pattern: str):
    """Kolejność (offset y, kierunek) pasów dla wzorca."""
    pos, neg = lane_offsets(zone, p)
    if pattern == "spiral":
        first, second = (pos, neg) if p.spiral_turn == "left" else (neg, pos)
        ys = [0.0]
        for k in range(max(len(first), len(second))):
            ys += first[k:k + 1] + second[k:k + 1]
    else:
        lanes = sorted([0.0] + pos + neg)
        if pattern == "lawnmower":
            ys = lanes
        elif pattern == "lawnmower_skip":
            k = max(1, p.skip_lanes)
            ys = []
            for r in range(k):
                grp = lanes[r::k]
                ys += grp if r % 2 == 0 else grp[::-1]
        elif pattern == "lanes_optimal":
            return optimal_lane_order(zone, p, lanes)
        else:
            raise ValueError(f"Nieznany wzorzec {pattern}")
    return [(y, 1 if i % 2 == 0 else -1) for i, y in enumerate(ys)]


def optimal_lane_order(zone: Zone, p: SearchParams, lanes: list):
    """Wariant odniesienia: kolejność pasów minimalizująca łączną długość połączeń Dubinsa (przegląd zupełny,
    <= 8 pasów). Nie zaczyna od środka - służy tylko do uczciwego porównania długości trasy."""
    import itertools
    if len(lanes) > 8:
        log.warning(f"lanes_optimal: {len(lanes)} pasów - przegląd zupełny za drogi, używam lawnmower_skip")
        return lane_order(zone, p, "lawnmower_skip")
    legs = {(y, d): make_leg(zone, p, y, d, 0) for y in lanes for d in (1, -1)}
    best = None
    for perm in itertools.permutations(lanes):
        for d0 in (1, -1):
            L, d = 0.0, d0
            for a, b in zip(perm, perm[1:]):
                L += dubins_shortest(legs[(a, d)]["end"], legs[(b, -d)]["start"], p.radius_m)[0]
                d = -d
                if best is not None and L >= best[0]:
                    break
            if best is None or L < best[0]:
                best = (L, perm, d0)
    _, perm, d0 = best
    return [(y, d0 if i % 2 == 0 else -d0) for i, y in enumerate(perm)]


def plan_route(zone: Zone, p: SearchParams, pattern: str = "spiral") -> Route:
    R = p.radius_m
    legs = [make_leg(zone, p, y, d, i) for i, (y, d) in enumerate(lane_order(zone, p, pattern))]
    segs, conns, s = [], [], 0.0
    for i, leg in enumerate(legs):
        if i > 0:
            q0, q1 = legs[i - 1]["end"], leg["start"]
            jump = abs(leg["y"] - legs[i - 1]["y"])
            Rc = p.loop_radius_m if jump < 2 * R - 1e-6 else R          # pętla: promień z loop_bank_deg
            L, word, prm = dubins_shortest(q0, q1, Rc)
            x, y, th = q0
            for ch, a in zip(word, prm):
                ln = a * Rc
                if ln < 1e-9:
                    continue
                g = Seg(ch, x, y, th, ln, "turn", i, s, r=0.0 if Rc == R else Rc)
                segs.append(g)
                s += ln
                x, y, th = g.point(ln, R)
            turning = math.degrees(sum(a for ch, a in zip(word, prm) if ch != "S"))
            kind = "zawrót" if turning <= 200 else "pętla (łza/omega)"
            conns.append({"to_leg": i, "word": word, "length_m": L, "turning_deg": turning, "lateral_m": jump,
                          "kind": kind, "u_turn_ok": jump >= 2 * R - 1e-6, "radius_m": Rc})
        g = Seg("S", *leg["start"], leg["length"], "leg", i, s)
        segs.append(g)
        s += leg["length"]
    r = Route(pattern, p, zone, legs, conns, segs, s)
    n_omega = sum(c["kind"] != "zawrót" for c in conns)
    log.info(f"Trasa {pattern}: {len(legs)} pasów, offsety y = "
             f"{', '.join('%+.1f' % l['y'] for l in legs)} m, długość {s:.0f} m, zakręty: {len(conns)} "
             f"(w tym {n_omega} pętli łza/omega, gdzie odstęp pasów < 2R = {2 * R:.1f} m)")
    for c in conns:
        log.debug(f"  połączenie -> pas {c['to_leg']}: Dubins {c['word']}, odstęp {c['lateral_m']:.1f} m, "
                  f"skręt {c['turning_deg']:.0f} deg, {c['length_m']:.0f} m [{c['kind']}]")
    return r


# ============================================================================ ocena
def photos(route: Route):
    """Kadry wyzwalane co V/f metrów na całej trasie: tablice s, t, x, y, th, roll, useful, cx, cy."""
    p = route.params
    ds = p.photo_spacing_m
    s = np.arange(0.0, route.length_m + 1e-9, ds)
    rows = [route.pose_at(v) for v in s]
    x = np.array([r[0] for r in rows])
    y = np.array([r[1] for r in rows])
    th = np.array([r[2] for r in rows])
    roll = np.array([r[3] for r in rows])
    # sztywna kamera: przechylenie w prawo (roll > 0) przesuwa środek kadru w lewo o H tan(roll)
    sh = p.agl_m * np.tan(np.radians(roll))
    cx, cy = x - sh * np.sin(th), y + sh * np.cos(th)
    useful = np.abs(roll) <= p.max_useful_bank_deg + 1e-9
    return {"s": s, "t": s / p.speed_ms, "x": x, "y": y, "th": th, "roll": roll, "useful": useful,
            "cx": cx, "cy": cy, "role": [r[4].role for r in rows]}


def coverage_grid(route: Route, ph: dict | None = None):
    """Siatka pokrycia: (gx, gy, inside, covered, first_time)."""
    from matplotlib.path import Path as MPath
    z, p = route.zone, route.params
    ph = ph if ph is not None else photos(route)
    g = p.coverage_grid_m
    xs = np.arange(z.x_min + g / 2, z.x_max, g)
    ys = np.arange(z.y_min + g / 2, z.y_max, g)
    gx, gy = np.meshgrid(xs, ys)
    inside = MPath(z.poly).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    first = np.full(gx.shape, np.inf)
    La, Lc = p.footprint_along_m / 2, p.footprint_cross_m / 2
    for k in np.flatnonzero(ph["useful"]):
        c, sn = math.cos(ph["th"][k]), math.sin(ph["th"][k])
        dx, dy = gx - ph["cx"][k], gy - ph["cy"][k]
        hit = (np.abs(dx * c + dy * sn) <= La) & (np.abs(-dx * sn + dy * c) <= Lc)
        first = np.where(hit & (first == np.inf), ph["t"][k], first)
    return gx, gy, inside, np.isfinite(first), first


def evaluate(route: Route) -> dict:
    from scipy.ndimage import distance_transform_edt
    p, z = route.params, route.zone
    ph = photos(route)
    gx, gy, inside, cov, first = coverage_grid(route, ph)
    n_in = int(inside.sum())
    pct = 100.0 * (cov & inside).sum() / n_in
    hole = inside & ~cov
    gap = float((2 * distance_transform_edt(hole).max() - 1) * p.coverage_grid_m) if hole.any() else 0.0
    t_in = np.sort(first[inside & cov])
    t50 = float(t_in[int(math.ceil(0.5 * n_in)) - 1]) if len(t_in) >= 0.5 * n_in else float("nan")
    t95 = float(t_in[int(math.ceil(0.95 * n_in)) - 1]) if len(t_in) >= 0.95 * n_in else float("nan")
    ci = np.unravel_index(np.argmin(gx ** 2 + gy ** 2), gx.shape)
    smp = route.sample()
    turn_pts = smp["role"] == "turn"
    in_zone = z.contains(smp["x"], smp["y"])
    step = p.sample_step_m
    legs_len = sum(l["length"] for l in route.legs)
    m = {
        "pattern": route.pattern,
        "lanes": len(route.legs),
        "lane_offsets_m": [round(l["y"], 2) for l in route.legs],
        "length_m": route.length_m,
        "legs_length_m": legs_len,
        "turns_length_m": route.length_m - legs_len,
        "flight_time_s": route.length_m / p.speed_ms,
        "photos_total": int(len(ph["s"])),
        "photos_useful": int(ph["useful"].sum()),
        "coverage_pct": float(pct),
        "max_gap_m": gap,
        "t_center_s": float(first[ci]),
        "t50_s": t50,
        "t95_s": t95,
        "turns": len(route.conns),
        "turns_omega": int(sum(c["kind"] != "zawrót" for c in route.conns)),
        "turns_tight": int(sum(not c["u_turn_ok"] for c in route.conns)),
        "turn_in_zone_m": float((turn_pts & in_zone).sum() * step),
        "min_radius_m": min_radius(smp, route.R),
        "start_dist_from_center_m": float(abs(route.legs[0]["y"])),
    }
    route.metrics = m
    log.info(f"Ocena {route.pattern}: pokrycie {pct:.2f}% (kadry z przechyleniem <= {p.max_useful_bank_deg:.0f} deg), "
             f"długość {m['length_m']:.0f} m (pasy {legs_len:.0f} m, zakręty {m['turns_length_m']:.0f} m), "
             f"czas {m['flight_time_s']:.0f} s przy {p.speed_ms} m/s, zdjęcia {m['photos_total']} "
             f"(użyteczne {m['photos_useful']}) przy {p.rate_hz:.2f} Hz, maks. luka {gap:.1f} m, "
             f"środek pokryty po {m['t_center_s']:.0f} s, 50% po {t50:.0f} s, zakręty w strefie "
             f"{m['turn_in_zone_m']:.0f} m, min. promień {m['min_radius_m']:.1f} m")
    return m


def min_radius(smp: dict, R: float) -> float:
    """Najmniejszy promień krzywizny trasy z próbek (okrąg przez 3 kolejne punkty, odstęp ~3 próbki)."""
    x, y = smp["x"], smp["y"]
    k = 3
    a = np.c_[x[:-2 * k], y[:-2 * k]]
    b = np.c_[x[k:-k], y[k:-k]]
    c = np.c_[x[2 * k:], y[2 * k:]]
    ab, bc, ca = (np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1))
    cross = np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])
    ok = (cross > 1e-6) & (ab > 1e-6) & (bc > 1e-6)
    rad = ab[ok] * bc[ok] * ca[ok] / (2 * cross[ok])
    return float(rad.min()) if len(rad) else float("inf")


# ============================================================================ eksport
def mission_points(route: Route, spacing: float):
    """Punkty trasy do misji: (x, y, rola) - początek i koniec każdego pasa + punkty pośrednie na zakrętach."""
    pts = []
    for g in route.segs:
        if g.role == "leg":
            pts.append((g.x, g.y, f"pas {g.idx} start"))
            x, y, _ = g.point(g.length, route.R)
            pts.append((x, y, f"pas {g.idx} koniec"))
        else:
            n = int(g.length // spacing)
            for j in range(1, n + 1):
                d = j * g.length / (n + 1)
                x, y, _ = g.point(d, route.R)
                pts.append((x, y, f"zakręt -> pas {g.idx}"))
    return pts


def export_waypoints(route: Route, path: Path, home: tuple, cfg_mission: dict) -> list:
    """Plik misji QGC WPL 110 (Mission Planner / QGroundControl / MAVProxy, ArduPlane).
    Kolumny: INDEX CURRENT FRAME COMMAND P1 P2 P3 P4 LAT LON ALT AUTOCONTINUE.
    Wiersz 0 = home (FRAME 0, wysokość MSL); pozostałe FRAME 3 = MAV_FRAME_GLOBAL_RELATIVE_ALT (AGL względem home)."""
    p = route.params
    H = p.agl_m
    rows = [(0, 1, 0, 16, 0, 0, 0, 0, home[0], home[1], home[2], 1)]

    def add(cmd, p1=0.0, p2=0.0, p3=0.0, p4=0.0, lat=0.0, lon=0.0, alt=0.0, frame=3):
        rows.append((len(rows), 0, frame, cmd, p1, p2, p3, p4, lat, lon, alt, 1))

    if cfg_mission.get("takeoff", True):
        add(22, p1=float(cfg_mission.get("takeoff_pitch_deg", 15.0)), alt=H)          # MAV_CMD_NAV_TAKEOFF
    pts = mission_points(route, float(cfg_mission.get("turn_wp_spacing_m", 25.0)))
    la, lo = route.latlon([q[0] for q in pts], [q[1] for q in pts])
    labels = []
    for k, (q, a, b) in enumerate(zip(pts, la, lo)):
        add(16, lat=float(a), lon=float(b), alt=H)                                       # MAV_CMD_NAV_WAYPOINT
        labels.append(q[2])
        if k == 0 and cfg_mission.get("camera_trigger", True):
            add(206, p1=round(p.photo_spacing_m, 2), p3=1)                               # DO_SET_CAM_TRIGG_DIST
    if cfg_mission.get("camera_trigger", True):
        add(206, p1=0.0)                                                                 # wyłącz wyzwalanie
    lines = ["QGC WPL 110"]
    for r in rows:
        lines.append("\t".join([str(r[0]), str(r[1]), str(r[2]), str(r[3])] +
                               [f"{v:.8f}" for v in r[4:8]] + [f"{r[8]:.8f}", f"{r[9]:.8f}", f"{r[10]:.6f}",
                                                                 str(r[11])]))
    path.write_text("\n".join(lines) + "\n")
    log.info(f"Misja ArduPilot (QGC WPL 110): {path} - {len(rows)} wierszy ({len(pts)} punktów trasy na "
             f"{H:.0f} m względem home, home {home[0]:.7f} {home[1]:.7f} {home[2]:.1f} m MSL)")
    return labels


def route_json(route: Route) -> dict:
    z, p = route.zone, route.params
    smp = route.sample(2.0)
    la, lo = route.latlon(smp["x"], smp["y"])
    ex, ey, eth = route.end_pose()
    sx, sy, sth = route.start_pose()
    (ela,), (elo,) = route.latlon([ex], [ey])
    (sla,), (slo,) = route.latlon([sx], [sy])
    (cla,), (clo,) = route.latlon([0.0], [0.0])
    legs = []
    for l in route.legs:
        a, b = route.latlon([l["start"][0], l["end"][0]], [l["start"][1], l["end"][1]])
        legs.append({"idx": l["idx"], "offset_m": l["y"], "heading_deg": float(z.heading_deg(l["start"][2])),
                     "length_m": l["length"], "start": [float(a[0]), float(b[0])], "end": [float(a[1]), float(b[1])]})
    return {
        "pattern": route.pattern,
        "zone": {"corners": z.corners_latlon.tolist(), "center": [float(cla), float(clo)],
                 "length_m": z.length_m, "width_m": z.width_m, "area_m2": z.area_m2,
                 "axis_heading_deg": float(z.heading_deg(0.0))},
        "params": {"speed_ms": p.speed_ms, "agl_m": p.agl_m, "turn_bank_deg": p.turn_bank_deg,
                   "turn_radius_m": p.radius_m, "camera_long_side": p.camera_long_side,
                   "footprint_along_m": p.footprint_along_m, "footprint_cross_m": p.footprint_cross_m,
                   "overlap_cross": p.overlap_cross, "overlap_along": p.overlap_along,
                   "lane_spacing_m": p.lane_spacing_m, "photo_rate_hz": p.rate_hz,
                   "photo_spacing_m": p.photo_spacing_m, "max_useful_bank_deg": p.max_useful_bank_deg,
                   "turn_bank_image_shift_m": p.agl_m * math.tan(math.radians(p.turn_bank_deg)),
                   "wind_speed_ms": p.wind_speed_ms, "roll_ramp_m": p.roll_ramp_m, "turn_margin_m": p.exit_margin_m,
                   "turn_margin_entry_m": p.entry_margin_m, "edge_margin_m": p.edge_margin_m,
                   "loop_bank_deg": p.loop_bank_deg, "loop_radius_m": p.loop_radius_m},
        "start": [float(sla), float(slo)], "start_heading_deg": float(z.heading_deg(sth)),
        "end": [float(ela), float(elo)], "end_heading_deg": float(z.heading_deg(eth)),
        "legs": legs, "connections": route.conns, "metrics": route.metrics,
        "path_lat": np.round(la, 8).tolist(), "path_lon": np.round(lo, 8).tolist(),
        "path_useful": (np.abs(smp["roll"]) <= p.max_useful_bank_deg).tolist(),
    }


# ============================================================================ API dla pipeline'u
def plan_from_cfg(cfg: dict, cfg_dir: Path, pattern: str | None = None, evaluate_route: bool = True) -> Route:
    zone = Zone(cfg["search_zone"], cfg["search"].get("first_leg_heading_deg", "auto"))
    p = SearchParams.from_cfg(cfg, cfg_dir)
    r = plan_route(zone, p, pattern or cfg["search"]["pattern"])
    if evaluate_route:
        evaluate(r)
    return r


def comparison_md(routes: list, p: SearchParams, zone: Zone) -> str:
    rows = [("pokrycie strefy [%]", "coverage_pct", "{:.2f}"), ("maks. luka w pokryciu [m]", "max_gap_m", "{:.1f}"),
            ("długość trasy [m]", "length_m", "{:.0f}"), ("  w tym proste (pasy) [m]", "legs_length_m", "{:.0f}"),
            ("  w tym zakręty [m]", "turns_length_m", "{:.0f}"), ("czas lotu [s]", "flight_time_s", "{:.0f}"),
            ("liczba pasów", "lanes", "{}"), ("zakręty / w tym pętle łza-omega", None, None),
            ("zdjęcia razem / użyteczne", None, None), ("czas do pokrycia środka strefy [s]", "t_center_s", "{:.0f}"),
            ("czas do 50% pokrycia [s]", "t50_s", "{:.0f}"), ("czas do 95% pokrycia [s]", "t95_s", "{:.0f}"),
            ("zakręty nad strefą [m]", "turn_in_zone_m", "{:.0f}"), ("min. promień krzywizny [m]", "min_radius_m", "{:.1f}")]
    hdr = "| miara | " + " | ".join(PATTERN_PL.get(r.pattern, r.pattern) for r in routes) + " |"
    out = [hdr, "|---|" + "---|" * len(routes)]
    for name, key, fmt in rows:
        if key:
            vals = [fmt.format(r.metrics[key]) for r in routes]
        elif name.startswith("zakręty"):
            vals = [f"{r.metrics['turns']} / {r.metrics['turns_omega']}" for r in routes]
        else:
            vals = [f"{r.metrics['photos_total']} / {r.metrics['photos_useful']}" for r in routes]
        out.append(f"| {name} | " + " | ".join(vals) + " |")
    return "\n".join(out)


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Planer trasy przeszukiwania dla stałopłata + eksport misji ArduPilot")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--overlay", action="append", default=[], metavar="YAML",
                    help="nakładka na config (np. config_overlays/etap2_sitl.yaml: ustawienia z lotów SITL Etapu 2)")
    ap.add_argument("--no-map-bg", action="store_true")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg_dir = cfg_path.parent
    cfg = yaml.safe_load(open(cfg_path))
    for o in a.overlay:
        cfg = _merge(cfg, yaml.safe_load(open(o)) or {})
    setup_logging(cfg_dir / cfg["logging"]["dir"], run_name="search_plan")
    out = cfg_dir / cfg["search"].get("out_dir", "results/search_plan")
    out.mkdir(parents=True, exist_ok=True)
    zone = Zone(cfg["search_zone"], cfg["search"].get("first_leg_heading_deg", "auto"))
    p = SearchParams.from_cfg(cfg, cfg_dir)
    log.info(f"Strefa: {zone.length_m:.1f} x {zone.width_m:.1f} m, pole {zone.area_m2:.0f} m^2, oś (kurs) "
             f"{float(zone.heading_deg(0.0)):.1f} deg")
    log.info(f"Platforma: V={p.speed_ms} m/s, H={p.agl_m} m AGL, przechylenie w zakręcie {p.turn_bank_deg} deg -> "
             f"R={p.radius_m:.1f} m (zawrót na sąsiedni pas wymaga odstępu >= 2R = {2 * p.radius_m:.1f} m)")
    log.info(f"Kamera: dłuższy bok kadru {p.camera_long_side}, kadr {p.footprint_along_m:.1f} m wzdłuż x "
             f"{p.footprint_cross_m:.1f} m w poprzek trasy; odstęp pasów {p.lane_spacing_m:.1f} m "
             f"(nakładanie {p.overlap_cross:.0%}), zdjęcia co {p.photo_spacing_m:.1f} m = {p.rate_hz:.2f} Hz "
             f"(nakładanie {p.overlap_along:.0%}); w zakręcie {p.turn_bank_deg:.0f} deg środek kadru przesuwa się o "
             f"{p.agl_m * math.tan(math.radians(p.turn_bank_deg)):.1f} m -> do pokrycia tylko kadry z przechyleniem "
             f"<= {p.max_useful_bank_deg:.0f} deg")
    patterns = list(dict.fromkeys([cfg["search"]["pattern"]] + list(cfg["search"].get("compare_patterns", []))))
    routes = [plan_route(zone, p, pt) for pt in patterns]
    for r in routes:
        evaluate(r)
    main_r = routes[0]
    data = route_json(main_r)
    data["comparison"] = {r.pattern: r.metrics for r in routes}
    if cfg["mission"].get("home"):
        home = tuple(cfg["mission"]["home"])
    else:
        from .calibrate import context
        frame, terrain, _ = context(cfg, cfg_dir)
        (cla,), (clo,) = main_r.latlon([0.0], [0.0])
        cn, ce = frame.to_ne(cla, clo)
        home = (float(cla), float(clo), float(terrain.height(cn, ce)))
        log.info(f"Home misji = środek strefy, wysokość terenu z NMT {home[2]:.1f} m MSL (ustaw mission.home dla "
                 f"rzeczywistego lotniska)")
    wp = out / cfg["mission"].get("file", "search_mission.waypoints")
    export_waypoints(main_r, wp, home, cfg["mission"])
    data["mission_file"] = str(wp.relative_to(cfg_dir))
    data["home"] = list(home)
    (out / "search_route.json").write_text(json.dumps(data, indent=2, ensure_ascii=False, default=float))
    table = comparison_md(routes, p, zone)
    overlays = a.overlay
    md = [f"# Trasa przeszukiwania dla stałopłata - porównanie wzorców\n",
          f"Strefa {zone.length_m:.1f} × {zone.width_m:.1f} m (oś wzdłuż kursu {float(zone.heading_deg(0.0)):.1f}°). "
          f"V = {p.speed_ms} m/s, H = {p.agl_m} m AGL, R = {p.radius_m:.1f} m (2R = {2 * p.radius_m:.1f} m), "
          f"kadr {p.footprint_along_m:.1f} m wzdłuż × {p.footprint_cross_m:.1f} m w poprzek trasy, odstęp pasów "
          f"{p.lane_spacing_m:.1f} m, zdjęcia {p.rate_hz:.2f} Hz (co {p.photo_spacing_m:.1f} m). Do pokrycia liczą "
          f"się tylko kadry z przechyleniem ≤ {p.max_useful_bank_deg:.0f}°. Prosta poza strefą: {p.entry_margin_m:.0f} m "
          f"przed wejściem, {p.turn_margin_m:.0f} m za wyjściem; kadr skrajnych pasów {p.edge_margin_m:.1f} m poza "
          f"krawędzią" + (f"; pętle przy {p.loop_bank_deg:.0f}° (R = {p.loop_radius_m:.1f} m)" if p.loop_bank_deg else "")
          + ". Wszystkie wzorce używają tego samego zestawu pasów, różnią się kolejnością i zakrętami."
          + (f" Nakładki: {', '.join(Path(o).name for o in overlays)}." if overlays else "") + "\n", table, ""]
    for r in routes:
        md.append(f"\n**{PATTERN_PL.get(r.pattern, r.pattern)}** - kolejność offsetów pasów [m]: "
                  + ", ".join(f"{v:+.1f}" for v in r.metrics["lane_offsets_m"]) + "\n")
        md.append("| → pas | odstęp [m] | Dubins | skręt [°] | długość [m] | typ |\n|---|---|---|---|---|---|")
        for c in r.conns:
            md.append(f"| {c['to_leg']} | {c['lateral_m']:.1f} | {c['word']} | {c['turning_deg']:.0f} | "
                      f"{c['length_m']:.0f} | {c['kind']} |")
    (out / "comparison.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    try:
        from . import viz
        viz.search_plan_png(out / "search_plan.png", main_r, cache_dir=None if a.no_map_bg else cfg_dir / "data" / "tiles")
        viz.search_compare_png(out / "search_compare.png", routes)
    except Exception as e:
        log.error(f"Błąd rysowania trasy przeszukiwania: {e!r}")
    log.info(f"Wyniki planera przeszukiwania: {out}")
    print(f"\nWyniki: {out}\nLog: {run_dir()}")


if __name__ == "__main__":
    main()
