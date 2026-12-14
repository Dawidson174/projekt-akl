"""Budowa misji ArduPlane: start -> wznoszenie -> przelot -> spirala -> przelot zrzutowy -> lądowanie.

Struktura misji (MAV_FRAME_GLOBAL_RELATIVE_ALT względem home, wiersz 0 = home):
  PREFIKS (taki sam w każdej wersji misji):
    NAV_TAKEOFF -> punkt wznoszenia na przedłużeniu osi pasa -> dojście Dubinsa do początku spirali
    -> spirala racetrack z Etapu 1 (DO_SET_CAM_TRIGG_DIST po pierwszym punkcie, wyłączenie po ostatnim)
  OGON (wymieniany w locie):
    DO_CHANGE_SPEED (prędkość zrzutu) -> dojście Dubinsa z końca spirali -> E -> D1 [DO_SET_SERVO ładunek 1]
    -> D2 [DO_SET_SERVO ładunek 2] -> X -> DO_CHANGE_SPEED (przelotowa) -> dojście do osi pasa
    -> DO_LAND_START -> A1 (wyrównanie) -> A2 (początek ścieżki schodzenia) -> NAV_LAND (przyziemienie)

Semantyka ArduPilota (AP_Mission): komendy DO stojące za komendą NAV wykonują się w chwili OSIĄGNIĘCIA tej
komendy NAV (gdy autopilot przechodzi do następnej), więc DO_SET_SERVO zaraz po D1 zwalnia ładunek w D1.
Osiągnięcie D1/D2: param2 NAV_WAYPOINT = mały promień akceptacji, a E, D1, D2, X leżą na jednej prostej,
więc decyduje przecięcie prostej prostopadłej do toru w punkcie (Plane::verify_nav_wp).

Misja v1 (przed startem) ma ogon "zrzut na punkty zapasowe + lądowanie" - bezpieczny, kompletny plan, gdyby
program przestał działać. Misja v2 (w locie, przed końcem przeszukiwania) = ten sam prefiks + ogon na cele.
"""
from __future__ import annotations

import itertools
import json
import logging
import math
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from .e1 import Payload, dp, get_logger, log_params, sp
from .geometry import unit
from .wind import Wind, config_wind, headwind, wind_ne  # noqa: F401  (wind_ne, headwind - też dla importujących)
from .world import CLASS_PL, World, cfg_path

log = get_logger("mission")


@contextmanager
def _quiet(name="akl.drop_planner"):
    """Wyciszenie logu planera Etapu 1 na czas porównywania wariantów (do logu trafia zwięzłe porównanie
    z Etapu 2 i pełny log wybranego planu)."""
    lg = logging.getLogger(name)
    old = lg.level
    lg.setLevel(logging.CRITICAL)
    try:
        yield
    finally:
        lg.setLevel(old)


def ground_speed_for_airspeed(A: float, course_deg: float, wind_ne_ms) -> float | None:
    """Prędkość nad ziemią V na kursie course, przy której |V u - w| = A (prędkość względem powietrza).
    V = (u.w) + sqrt(A^2 - |w x u|^2); None, gdy składowa boczna wiatru > A."""
    u = unit(course_deg)
    w = np.asarray(wind_ne_ms, float)
    a = float(u @ w)
    disc = A * A - (float(w @ w) - a * a)
    if disc < 0:
        return None
    v = a + math.sqrt(disc)
    return v if v > 0 else None


def _round_to(v: float, step: float, up: bool) -> float:
    k = v / step
    return round((math.ceil(k - 1e-9) if up else math.floor(k + 1e-9)) * step, 6)

# MAV_CMD (common.xml)
NAV_WAYPOINT, NAV_LAND, NAV_TAKEOFF = 16, 21, 22
DO_CHANGE_SPEED, DO_SET_SERVO, DO_LAND_START, DO_SET_CAM_TRIGG_DIST = 178, 183, 189, 206
CMD_NAME = {16: "NAV_WAYPOINT", 21: "NAV_LAND", 22: "NAV_TAKEOFF", 178: "DO_CHANGE_SPEED", 183: "DO_SET_SERVO",
            189: "DO_LAND_START", 206: "DO_SET_CAM_TRIGG_DIST"}
NAV_CMDS = {NAV_WAYPOINT, NAV_LAND, NAV_TAKEOFF}
FRAME_GLOBAL, FRAME_REL = 0, 3
PHASE_PL = {"home": "home", "takeoff": "start", "climb": "wznoszenie", "transit": "przelot do strefy",
            "search": "przeszukiwanie", "drop_approach": "dojście do przelotu zrzutowego",
            "drop_pass": "przelot zrzutowy", "return": "powrót nad pas", "landing": "lądowanie"}


class PlanError(Exception):
    """Misji nie da się bezpiecznie zaplanować (np. pas za krótki dla modelu SITL)."""


@dataclass
class Item:
    command: int
    p1: float = 0.0
    p2: float = 0.0
    p3: float = 0.0
    p4: float = 0.0
    lat: float = 0.0
    lon: float = 0.0
    alt: float = 0.0
    frame: int = FRAME_REL
    phase: str = ""
    role: str = ""
    autocontinue: int = 1
    n: float | None = None            # położenie w układzie lokalnym misji (do kontroli i raportu)
    e: float | None = None
    agl: float | None = None          # planowana wysokość nad terenem w punkcie
    alt_corr: float = 0.0             # korekta wysokości względnej z NMT

    @property
    def is_nav(self) -> bool:
        return self.command in NAV_CMDS

    @property
    def name(self) -> str:
        return CMD_NAME.get(self.command, str(self.command))


@dataclass
class Mission:
    version: int
    label: str
    items: list
    prefix_len: int
    info: dict = field(default_factory=dict)

    def phase_of(self, seq: int) -> str:
        return self.items[seq].phase if 0 <= seq < len(self.items) else ""

    def seqs(self, phase=None, role_prefix=None, nav=None) -> list[int]:
        out = []
        for i, it in enumerate(self.items):
            if phase and it.phase != phase:
                continue
            if role_prefix and not it.role.startswith(role_prefix):
                continue
            if nav is not None and it.is_nav != nav:
                continue
            out.append(i)
        return out

    def phase_ranges(self) -> dict:
        r = {}
        for i, it in enumerate(self.items):
            a, b = r.get(it.phase, (i, i))
            r[it.phase] = (min(a, i), max(b, i))
        return r

    # --- zapis
    def to_qgc_wpl(self) -> str:
        """QGC WPL 110: INDEX CURRENT FRAME COMMAND P1 P2 P3 P4 LAT LON ALT AUTOCONTINUE (jak etap1 export)."""
        lines = ["QGC WPL 110"]
        for i, it in enumerate(self.items):
            lines.append("\t".join([str(i), "1" if i == 0 else "0", str(it.frame), str(it.command)] +
                                   [f"{v:.8f}" for v in (it.p1, it.p2, it.p3, it.p4)] +
                                   [f"{it.lat:.8f}", f"{it.lon:.8f}", f"{it.alt:.6f}", str(it.autocontinue)]))
        return "\n".join(lines) + "\n"

    def to_markdown(self) -> str:
        i0 = self.info
        out = [f"# Misja v{self.version}: {self.label}\n",
               f"Home (środek pasa): {i0['home'][0]:.7f}, {i0['home'][1]:.7f}, {i0['home'][2]:.2f} m n.p.m. "
               f"Wysokości (ALT) względem home (MAV_FRAME_GLOBAL_RELATIVE_ALT), AGL z NMT. "
               f"Prefiks (identyczny we wszystkich wersjach): elementy 0-{self.prefix_len - 1}, "
               f"ogon: {self.prefix_len}-{len(self.items) - 1}.\n",
               "| nr | komenda | p1 | p2 | p3 | p4 | lat | lon | ALT [m] | AGL [m] | korekta NMT [m] | faza | rola |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for i, it in enumerate(self.items):
            loc = it.is_nav or it.command == DO_LAND_START or i == 0
            out.append(f"| {i} | {it.name} | {it.p1:g} | {it.p2:g} | {it.p3:g} | {it.p4:g} | "
                       f"{f'{it.lat:.7f}' if loc else ''} | {f'{it.lon:.7f}' if loc else ''} | "
                       f"{f'{it.alt:.1f}' if loc else ''} | {'' if it.agl is None else f'{it.agl:.1f}'} | "
                       f"{f'{it.alt_corr:+.1f}' if it.alt_corr else ''} | {PHASE_PL.get(it.phase, it.phase)} | {it.role} |")
        out += ["", "## Decyzje planowania", ""]
        for line in i0.get("decisions", []):
            out.append(f"- {line}")
        return "\n".join(out) + "\n"

    def to_json(self) -> dict:
        return {"version": self.version, "label": self.label, "prefix_len": self.prefix_len,
                "items": [asdict(it) for it in self.items], "info": self.info}

    def save(self, out_dir: Path) -> dict:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        p = {"waypoints": out_dir / f"mission_v{self.version}.waypoints", "md": out_dir / f"mission_v{self.version}.md",
             "json": out_dir / f"mission_v{self.version}.json"}
        p["waypoints"].write_text(self.to_qgc_wpl())
        p["md"].write_text(self.to_markdown())
        p["json"].write_text(json.dumps(self.to_json(), indent=1, ensure_ascii=False, default=_json_default))
        log.info(f"Misja v{self.version} zapisana: {p['waypoints'].name}, {p['md'].name} ({len(self.items)} elementów)")
        return p


def _json_default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, tuple):
        return list(o)
    return str(o)


# ============================================================================ geometria Dubinsa -> punkty misji
def _q(ne, psi_deg):
    """(N, E, kurs) -> konfiguracja Dubinsa Etapu 1 (x=E, y=N, theta)."""
    return (float(ne[1]), float(ne[0]), dp.heading_to_theta(psi_deg))


def dubins_points(start_ne, start_psi, end_ne, end_psi, R, spacing):
    """Najkrótsza ścieżka Dubinsa (etap1 drop_planner) -> punkty misji jak w etap1 search_planner.mission_points:
    początek i koniec odcinków prostych + punkty pośrednie co ~spacing na łukach. Zwraca (punkty N/E, długość, słowo)."""
    q0, q1 = _q(start_ne, start_psi), _q(end_ne, end_psi)
    L, word, prm = dp.dubins_shortest(q0, q1, R)
    segs, (x, y, th), s = [], q0, 0.0
    for ch, a in zip(word, prm):
        ln = a * R
        if ln < 1e-6:
            continue
        g = sp.Seg(ch, x, y, th, ln, "leg" if ch == "S" else "turn", 0, s)
        segs.append(g)
        s += ln
        x, y, th = g.point(ln, R)
    pts = sp.mission_points(SimpleNamespace(segs=segs, R=R), spacing)
    out = []
    for px, py, _ in pts:
        p = np.array([py, px])
        if np.linalg.norm(p - np.asarray(start_ne)) < 2.0 or np.linalg.norm(p - np.asarray(end_ne)) < 2.0:
            continue                                         # końce ścieżki dodaje wywołujący
        if out and np.linalg.norm(p - out[-1]) < 2.0:
            continue
        out.append(p)
    return out, float(L), word


# ============================================================================ budowniczy
class MissionBuilder:
    def __init__(self, world: World):
        self.w = world
        self.cfg = world.cfg
        c = self.cfg
        self.V = float(c["platform"]["speed_nominal_ms"])
        self.agl = float(c["platform"]["agl_m"])
        self.spacing = float(c["takeoff"]["turn_wp_spacing_m"])
        self.payload_base = Payload.from_cfg(c["payload"])
        self._prefix = None
        self.force_takeoff_deg = None         # kurs startu narzucony (samolot stoi już na pasie w danym kierunku)
        self.wind_pre = config_wind(c)        # wiatr przed startem (start, misja v1); w SITL runner podstawia SIM_WIND_*

    # ---------------------------------------------------------------- pomocnicze
    def wind_turn_ms(self, wind: Wind | None = None) -> float:
        """Siła wiatru doliczana do prędkości przy promieniu łuków (platform.plan_wind_turns); 0 = wyłączone."""
        if not self.cfg["platform"].get("plan_wind_turns", False):
            return 0.0
        return float((wind or self.wind_pre).speed_ms)

    def turn_R(self, wind: Wind | None = None, airspeed: float | None = None) -> float:
        """Promień łuku nad ziemią przy plan_bank_deg dla największej prędkości nad ziemią w zakręcie: V + w."""
        return dp.turn_radius((airspeed or self.V) + self.wind_turn_ms(wind), float(self.cfg["platform"]["plan_bank_deg"]))

    @property
    def R(self) -> float:
        return self.turn_R()

    def _wp(self, ne, phase, role, agl=None, cmd=NAV_WAYPOINT, alt_rel=None, corr=0.0, **kw) -> Item:
        agl = self.agl if agl is None else agl
        if alt_rel is None:
            alt_rel, corr = self.w.rel_alt(ne[0], ne[1], agl)
        la, lo = self.w.ll(ne[0], ne[1])
        return Item(cmd, lat=la, lon=lo, alt=round(float(alt_rel), 2), phase=phase, role=role, n=float(ne[0]),
                    e=float(ne[1]), agl=float(alt_rel + self.w.home_msl - self.w.ground(ne[0], ne[1])),
                    alt_corr=round(float(corr), 2), **kw)

    def search_params(self) -> "sp.SearchParams":
        cfg1 = {"search": self.cfg["search"], "camera": self.cfg["camera"]}
        p = sp.SearchParams.from_cfg(cfg1, cfg_path(self.cfg, self.cfg["paths"]["etap1_dir"]))
        return replace(p, wind_speed_ms=self.wind_turn_ms())     # łuki i proste poza strefą dla V + w

    def _route(self, first_leg_heading):
        zone = sp.Zone(self.w.zone_ll, first_leg_heading)
        return sp.plan_route(zone, self.search_params(), self.cfg["search"]["pattern"])

    def route_pose(self, route, which="start"):
        """Początek/koniec trasy przeszukiwania: (N/E w układzie misji, kurs lotniczy)."""
        x, y, th = route.start_pose() if which == "start" else route.end_pose()
        (la,), (lo,) = route.latlon([x], [y])
        return self.w.ne(la, lo), float(route.zone.heading_deg(th))

    def climb_point(self, psi):
        return self.w.home_ne + float(self.cfg["takeoff"]["climb_point_dist_m"]) * unit(psi)

    # ---------------------------------------------------------------- start + wybór spirali
    def choose_takeoff_and_search(self) -> dict:
        """Zwrot startu (2 możliwości) x zwrot pierwszego pasa spirali (2 możliwości): najkrótszy przelot
        od punktu wznoszenia do początku spirali (dojście Dubinsa); przy wietrze >= progu start pod wiatr.
        Wiatr: self.wind_pre (config.yaml wind; w SITL - SIM_WIND_* odczytane z autopilota, tryb testowy)."""
        c = self.cfg
        rw = self.w.runway
        wnd = self.wind_pre
        thr = float(c["wind"]["prefer_headwind_above_ms"])
        fl = c["search"].get("first_leg_heading_deg", "auto")
        axis = float(sp.Zone(self.w.zone_ll, "auto").heading_deg(0.0))
        legs = [axis, (axis + 180) % 360] if fl in (None, "auto") else [float(fl)]
        routes = {h: self._route(h) for h in legs}
        zc = np.mean(self.w.zone_ne, axis=0)
        opts = []
        headings = rw.headings() if self.force_takeoff_deg is None else (float(self.force_takeoff_deg),)
        for psi in headings:
            C = self.climb_point(psi)
            for h, r in routes.items():
                S, spsi = self.route_pose(r, "start")
                _, L, word = dubins_points(C, psi, S, spsi, self.R, self.spacing)
                opts.append({"takeoff_deg": psi, "first_leg_deg": float(r.zone.heading_deg(0.0)), "leg_key": h,
                             "transit_m": L, "word": word, "climb_to_zone_center_m": float(np.linalg.norm(zc - C)),
                             "headwind_ms": wnd.headwind(psi)})
        for o in opts:
            log.info(f"Wariant: start kurs {o['takeoff_deg']:.1f} deg, pierwszy pas spirali {o['first_leg_deg']:.1f} deg "
                     f"-> przelot Dubinsa {o['word']} {o['transit_m']:.0f} m (punkt wznoszenia - środek strefy "
                     f"{o['climb_to_zone_center_m']:.0f} m), wiatr czołowy przy starcie {o['headwind_ms']:+.1f} m/s")
        strong = wnd.speed_ms >= thr
        if self.force_takeoff_deg is not None:
            cand = opts
            why = (f"kurs startu narzucony: samolot stoi na pasie kursem {self.force_takeoff_deg:.1f} deg "
                   f"(kolejny lot na tym samym SITL)")
        elif strong:
            best_hw = max(o["headwind_ms"] for o in opts)
            cand = [o for o in opts if o["headwind_ms"] >= best_hw - 1e-6]
            why = (f"wiatr {wnd.label()} >= {thr} m/s -> start pod wiatr, spośród nich najkrótszy przelot do strefy")
        else:
            cand = opts
            why = (f"wiatr {wnd.label()} < {thr} m/s -> o zwrocie decyduje geometria: najkrótszy przelot od punktu "
                   f"wznoszenia do początku spirali")
        best = min(cand, key=lambda o: o["transit_m"])
        alt = [o for o in opts if o["takeoff_deg"] != best["takeoff_deg"]]
        alt_best = min(alt, key=lambda o: o["transit_m"]) if alt else None
        msg = (f"DECYZJA start: kurs {best['takeoff_deg']:.1f} deg (oś pasa), pierwszy pas spirali "
               f"{best['first_leg_deg']:.1f} deg, przelot {best['transit_m']:.0f} m; {why}")
        if alt_best:
            msg += (f"; przeciwny zwrot startu ({alt_best['takeoff_deg']:.1f} deg) dałby najwyżej "
                    f"{alt_best['transit_m']:.0f} m")
        log.info(msg)
        best["route"] = routes[best["leg_key"]]
        best["reason"] = msg
        best["wind"] = wnd.to_dict()
        best["options"] = [{k: v for k, v in o.items() if k != "route"} for o in opts]
        return best

    # ---------------------------------------------------------------- prefiks
    def build_prefix(self) -> tuple[list, dict]:
        if self._prefix is not None:
            return self._prefix
        c = self.cfg
        w = self.w
        ch = self.choose_takeoff_and_search()
        psi0, route = ch["takeoff_deg"], ch["route"]
        m = sp.evaluate(route)
        items = [Item(16, lat=w.home[0], lon=w.home[1], alt=w.home_msl, frame=FRAME_GLOBAL, phase="home",
                      role="home = środek geometryczny pasa (wysokość MSL z NMT)", n=float(w.home_ne[0]),
                      e=float(w.home_ne[1]), agl=0.0)]
        t = c["takeoff"]
        items.append(Item(NAV_TAKEOFF, p1=float(round(t["pitch_deg"])), lat=0.0, lon=0.0, alt=float(t["alt_m"]),
                          phase="takeoff", role=f"start z pasa kursem {psi0:.1f} deg (kurs z ustawienia samolotu w SITL), "
                                                f"pochylenie min. {t['pitch_deg']:.0f} deg, do {t['alt_m']:.0f} m"))
        C = self.climb_point(psi0)
        items.append(self._wp(C, "climb", f"punkt wznoszenia na przedłużeniu osi pasa, {t['climb_point_dist_m']:.0f} m "
                                          f"od środka pasa - bez skrętu na małej wysokości"))
        S, spsi = self.route_pose(route, "start")
        pts, L_tr, word = dubins_points(C, psi0, S, spsi, self.R, self.spacing)
        for p in pts:
            items.append(self._wp(p, "transit", f"przelot do strefy: Dubins {word} (R={self.R:.1f} m)"))
        # spirala z Etapu 1
        spts = sp.mission_points(route, float(c["search"]["turn_wp_spacing_m"]))
        la, lo = route.latlon([q[0] for q in spts], [q[1] for q in spts])
        p = self.search_params()
        for k, (q, a, b) in enumerate(zip(spts, la, lo)):
            items.append(self._wp(self.w.ne(float(a), float(b)), "search", f"spirala: {q[2]}"))
            if k == 0 and c["search"].get("camera_trigger", True):
                items.append(Item(DO_SET_CAM_TRIGG_DIST, p1=round(p.photo_spacing_m, 2), p3=1, phase="search",
                                  role=f"włącz wyzwalanie kamery co {p.photo_spacing_m:.1f} m "
                                       f"({p.rate_hz:.2f} Hz przy {p.speed_ms} m/s)"))
        if c["search"].get("camera_trigger", True):
            items.append(Item(DO_SET_CAM_TRIGG_DIST, p1=0.0, phase="search", role="wyłącz wyzwalanie kamery (koniec przeszukiwania)"))
        E_ne, E_psi = self.route_pose(route, "end")
        corr = [it.alt_corr for it in items if it.alt_corr]
        info = {"takeoff": {k: v for k, v in ch.items() if k != "route"}, "climb_point_ne": C.tolist(),
                "transit": {"length_m": L_tr, "word": word, "radius_m": self.R},
                "search": {"metrics": m, "route": sp.route_json(route), "start_ne": S.tolist(), "start_heading_deg": spsi,
                           "end_ne": E_ne.tolist(), "end_heading_deg": E_psi,
                           "photo_spacing_m": p.photo_spacing_m, "rate_hz": p.rate_hz,
                           "footprint_along_m": p.footprint_along_m, "footprint_cross_m": p.footprint_cross_m,
                           "lane_spacing_m": p.lane_spacing_m},
                "alt_correction": {"n": len(corr), "min_m": min(corr) if corr else 0.0, "max_m": max(corr) if corr else 0.0}}
        log.info(f"Przeszukiwanie: spirala {len(route.legs)} pasów, {m['length_m']:.0f} m ({m['flight_time_s']:.0f} s), "
                 f"pokrycie strefy {m['coverage_pct']:.2f}% (kadry z przechyleniem <= {p.max_useful_bank_deg:.0f} deg), "
                 f"kadr {p.footprint_along_m:.1f} x {p.footprint_cross_m:.1f} m (wzdłuż x w poprzek), odstęp pasów "
                 f"{p.lane_spacing_m:.1f} m, zdjęcia co {p.photo_spacing_m:.1f} m ({p.rate_hz:.2f} Hz), koniec "
                 f"N/E=({E_ne[0]:.1f}, {E_ne[1]:.1f}) kurs {E_psi:.1f} deg")
        log.info(f"Korekta wysokości względnej z NMT (|teren - teren home| > {c['terrain']['correction_threshold_m']} m): "
                 f"{len(corr)} punktów prefiksu, zakres {info['alt_correction']['min_m']:+.2f} .. "
                 f"{info['alt_correction']['max_m']:+.2f} m (nad strefą {self.agl:.0f} m AGL)")
        self._prefix = (items, info)
        return self._prefix

    # ---------------------------------------------------------------- ogon: przelot zrzutowy + lądowanie
    def payload(self, wind: Wind | None = None) -> Payload:
        wn = (wind or self.wind_pre).ne
        return replace(self.payload_base, wind_ne_ms=tuple(float(v) for v in wn))

    def drop_straight_m(self, psi: float, V: float, wind_ne_ms) -> float:
        """Prosta przed D1. Dojście leci prędkością przelotową, a prędkość zrzutu |V u - w| zadawana jest dopiero w E,
        więc do prostej na ustabilizowanie toru (straight_min_m, przy większej V proporcjonalnie dłuższa) dochodzi
        droga na zmianę prędkości: V * |zmiana| / speed_change_ms2. Bez wiatru i przy V = 14 m/s: straight_min_m."""
        d = self.cfg["drop"]
        dA = abs(float(np.linalg.norm(V * unit(psi) - np.asarray(wind_ne_ms, float))) - self.V)
        return float(d["straight_min_m"]) * max(1.0, V / self.V) + V * dA / float(d.get("speed_change_ms2", 0.5))

    def _dp_plan(self, targets_ne, start_ne, start_psi, pl, V, order=None, dt_min=None):
        cd = dict(self.cfg["drop"], speed_ms=float(V))
        if dt_min is not None:
            cd["min_release_interval_s"] = float(dt_min)
        sf = None
        if self.cfg["platform"].get("plan_wind_turns", False):
            cd["turn_speed_ms"] = self.V + float(np.hypot(*pl.wind_ne_ms))       # dojście: prędkość przelotowa + wiatr
            sf = lambda psi: self.drop_straight_m(psi, float(V), pl.wind_ne_ms)
        return dp.plan({k: tuple(map(float, v)) for k, v in targets_ne.items()}, tuple(map(float, start_ne)),
                       float(start_psi), pl, cd, self.w.ground, orders=None if order is None else [order], straight_fn=sf)

    def _drop_candidate(self, targets_ne, start_ne, start_psi, pl, wind: Wind, order) -> dict:
        """Jeden kierunek przelotu (kolejność celów): prędkość nad ziemią V tak, by prędkość względem powietrza była
        w zakresie platformy (ArduPlane ignoruje DO_CHANGE_SPEED spoza AIRSPEED_MIN..MAX), i odstęp zwolnień
        >= min_release_interval_s (obniżenie V, a gdy to nie wystarcza - drugi przelot)."""
        d = self.cfg["drop"]
        V0, lo, hi = float(d["speed_ms"]), float(d["speed_min_ms"]), float(d["speed_max_ms"])
        dt_min, step = float(d["min_release_interval_s"]), float(d.get("speed_adjust_round_ms", 0.1))
        two = len(targets_ne) >= 2
        V, notes, problems, passes = V0, [], [], 1
        p = self._dp_plan(targets_ne, start_ne, start_psi, pl, V, order)
        A0 = p["airspeed_ms"]
        if not (lo - 1e-6 <= A0 <= hi + 1e-6):
            bound, up = (lo, True) if A0 < lo else (hi, False)       # A rośnie z V: dolna granica => V w górę
            problems.append(f"prędkość względem powietrza {A0:.2f} m/s poza zakresem {lo:g}-{hi:g} m/s")
            for _ in range(4):                                       # kurs zależy słabo od V (dryf) - iteracja
                Vn = ground_speed_for_airspeed(bound, p["course_deg"], wind.ne)
                if Vn is None:
                    return {"order": order, "feasible": False, "problems": problems + [
                        f"brak prędkości nad ziemią dającej {bound:g} m/s względem powietrza (wiatr boczny)"]}
                V = _round_to(Vn, step, up)
                p = self._dp_plan(targets_ne, start_ne, start_psi, pl, V, order)
                if lo - 1e-6 <= p["airspeed_ms"] <= hi + 1e-6:
                    break
            notes.append(f"prędkość nad ziemią {V0:g} -> {V:g} m/s (względem powietrza {p['airspeed_ms']:.2f} m/s, "
                         f"granica zakresu {bound:g})")
        if two and p["order_ok"] and not p["release_interval_ok"]:
            span = p["release_interval_s"] * V
            problems.append(f"odstęp zwolnień {p['release_interval_s']:.2f} s < {dt_min:g} s ({span:.1f} m przy "
                            f"{V:g} m/s)")
            v_req = _round_to(span / dt_min, step, up=False)
            v_lo = ground_speed_for_airspeed(lo, p["course_deg"], wind.ne)
            v_lo = None if v_lo is None else _round_to(v_lo, step, up=True)
            if v_lo is not None and v_req >= v_lo and v_req > 0:
                V = v_req
                p = self._dp_plan(targets_ne, start_ne, start_psi, pl, V, order)
                notes.append(f"obniżenie prędkości nad ziemią do {V:g} m/s (względem powietrza {p['airspeed_ms']:.2f} "
                             f"m/s): odstęp zwolnień {p['release_interval_s']:.2f} s >= {dt_min:g} s")
            elif d.get("second_pass", True):
                passes = 2
                p = self._dp_plan(targets_ne, start_ne, start_psi, pl, V, order, dt_min=0.0)
                notes.append(f"drugi przelot: nawet przy najmniejszej prędkości nad ziemią "
                             f"{'-' if v_lo is None else f'{v_lo:g} m/s'} (względem powietrza {lo:g} m/s) odstęp "
                             f"{span / (v_lo or V):.2f} s < {dt_min:g} s - pętla na tę samą prostą między zwolnieniami")
            else:
                return {"order": order, "feasible": False, "problems": problems + ["drugi przelot wyłączony (drop.second_pass)"]}
        if not p["order_ok"]:
            return {"order": order, "feasible": False, "problems": problems + ["D2 przed D1 wzdłuż kursu"]}
        length = p["length_m"]
        if passes == 2:
            u = unit(p["course_deg"])
            D1, D2 = (np.array([q["release_n"], q["release_e"]]) for q in p["drops"])
            X1, E2 = D1 + p["straight_after_m"] * u, D2 - p["straight_before_m"] * u
            R2 = self.turn_R(wind, p["airspeed_ms"])                 # pętla leci już prędkością zrzutu
            pts, L_loop, word = dubins_points(X1, p["course_deg"], E2, p["course_deg"], R2, self.spacing)
            gap = p["straight_after_m"] + L_loop + p["straight_before_m"]
            p["second_pass"] = {"X1_ne": X1.tolist(), "E2_ne": E2.tolist(), "loop_m": L_loop, "loop_word": word,
                                "loop_pts_ne": [q.tolist() for q in pts]}
            p["release_interval_single_pass_s"] = p["release_interval_s"]
            p["release_interval_s"], p["release_interval_ok"] = gap / V, True
            length = p["approach_len_m"] + 2 * (p["straight_before_m"] + p["straight_after_m"]) + L_loop
            p["length_m"] = length
        return {"order": order, "feasible": True, "plan": p, "V": V, "changed": abs(V - V0) > 1e-6, "passes": passes,
                "airspeed_nominal_ms": A0, "problems": problems, "notes": notes, "length_m": length}

    def plan_drop(self, targets_ne: dict, start_ne, start_psi, wind: Wind | None = None) -> dict:
        """Przelot zrzutowy z planera Etapu 1 dla obu kierunków (kolejności celów) przy wietrze `wind`; wybór:
        1) jeden przelot, 2) bez zmiany prędkości nad ziemią, 3) najmniejsza zmiana prędkości, 4) krótsza trasa."""
        wind = wind or self.wind_pre
        pl = self.payload(wind)
        log_params(pl)
        names = list(targets_ne)
        orders = list(itertools.permutations(names[:2])) if len(names) >= 2 else [None]
        d = self.cfg["drop"]
        V0 = float(d["speed_ms"])
        with _quiet():
            cands = [self._drop_candidate(targets_ne, start_ne, start_psi, pl, wind, o) for o in orders]
        for c in cands:
            name = " -> ".join(c["order"]) if c["order"] else "jeden punkt"
            if not c["feasible"]:
                log.warning(f"Przelot zrzutowy {name}: NIEWYKONALNY - " + "; ".join(c["problems"]))
                continue
            p = c["plan"]
            msg = (f"Przelot zrzutowy {name}: kurs {p['course_deg']:.1f} deg, trasa {c['length_m']:.0f} m, wiatr "
                   f"wzdłuż/w poprzek {wind.components(p['course_deg'])[0]:+.1f}/{wind.components(p['course_deg'])[1]:+.1f} "
                   f"m/s, przy {V0:g} m/s nad ziemią względem powietrza {c['airspeed_nominal_ms']:.2f} m/s")
            if c["problems"]:
                log.warning(msg + " - " + "; ".join(c["problems"]) + " => " + "; ".join(c["notes"]))
            else:
                log.info(msg + " - bez zmian")
        ok = [c for c in cands if c["feasible"]]
        if not ok:
            raise PlanError("Przelot zrzutowy niewykonalny w żadnym kierunku: " +
                            " | ".join("; ".join(c["problems"]) for c in cands))
        best = min(ok, key=lambda c: (c["passes"], c["changed"], round(abs(c["V"] - V0), 3), c["length_m"]))
        others = [c for c in cands if c is not best]
        name = " -> ".join(best["order"]) if best["order"] else "jeden punkt"
        why = []
        for o in others:
            oname = " -> ".join(o["order"]) if o["order"] else "-"
            if not o["feasible"]:
                why.append(f"{oname} niewykonalny")
            elif (o["passes"], o["changed"]) > (best["passes"], best["changed"]):
                why.append(f"{oname}: " + "; ".join(o["notes"]))
            elif round(abs(o["V"] - V0), 3) > round(abs(best["V"] - V0), 3):
                why.append(f"{oname}: większa zmiana prędkości ({o['V']:g} m/s)")
            else:
                why.append(f"{oname}: dłuższa trasa ({o['length_m']:.0f} m)")
        decision = (f"DECYZJA przelot zrzutowy: {name}, kurs {best['plan']['course_deg']:.1f} deg, {best['V']:g} m/s "
                    f"nad ziemią / {best['plan']['airspeed_ms']:.2f} m/s względem powietrza, "
                    f"{'DWA PRZELOTY' if best['passes'] == 2 else 'jeden przelot'}, trasa {best['length_m']:.0f} m; "
                    f"wiatr {wind.label()}"
                    + (f"; zmiany: {'; '.join(best['notes'])}" if best["notes"] else "")
                    + (f"; odrzucone: {'; '.join(why)}" if why else ""))
        (log.warning if best["notes"] else log.info)(decision)
        # pełny log wybranego planu (planer Etapu 1: punkty zwolnienia, balistyka)
        plan = self._dp_plan(targets_ne, start_ne, start_psi, pl, best["V"], best["order"],
                             dt_min=0.0 if best["passes"] == 2 else None)
        for k in ("second_pass", "release_interval_single_pass_s", "release_interval_s", "release_interval_ok", "length_m"):
            if k in best["plan"]:
                plan[k] = best["plan"][k]
        plan.update({"passes": best["passes"], "speed_nominal_ms": V0, "speed_changed": best["changed"],
                     "airspeed_nominal_ms": best["airspeed_nominal_ms"], "decision": decision,
                     "decision_notes": best["notes"], "wind": wind.to_dict(),
                     "wind_along_ms": wind.components(plan["course_deg"])[0],
                     "wind_cross_ms": wind.components(plan["course_deg"])[1],
                     "candidates": [{"order": c["order"], "feasible": c["feasible"], "problems": c["problems"],
                                     **({"V": c["V"], "passes": c["passes"], "length_m": c["length_m"],
                                         "course_deg": c["plan"]["course_deg"], "airspeed_ms": c["plan"]["airspeed_ms"],
                                         "airspeed_nominal_ms": c["airspeed_nominal_ms"], "notes": c["notes"]}
                                        if c["feasible"] else {})} for c in cands]})
        plan["payload"] = {"mass_kg": pl.mass_kg, "cd": pl.cd, "area_m2": pl.area_m2, "air_density": pl.air_density,
                           "release_delay_s": pl.release_delay_s, "wind_ne_ms": list(pl.wind_ne_ms), "g": pl.g}
        return plan

    def landing_options(self, X_ne, X_psi, wind: Wind | None = None) -> list:
        c, rw, w = self.cfg["landing"], self.w.runway, self.w
        wind = wind or self.wind_pre
        out = []
        for psi in rw.headings():
            u = unit(psi)
            thr = rw.threshold(psi)
            T = thr + c["touchdown_from_threshold_m"] * u
            d_glide = c["approach_alt_m"] / math.tan(math.radians(c["glide_slope_deg"]))
            A2 = T - d_glide * u
            A1 = A2 - c["lineup_m"] * u
            _, L, word = dubins_points(X_ne, X_psi, A1, psi, self.turn_R(wind), self.spacing)
            td =rw.along(T, psi)
            stop = td + c["rollout_m"]
            end = rw.along(rw.end(psi), psi)
            out.append({"heading_deg": psi, "threshold_ne": thr.tolist(), "touchdown_ne": T.tolist(), "A1_ne": A1.tolist(),
                        "A2_ne": A2.tolist(), "glide_len_m": d_glide, "return_m": L, "word": word,
                        "touchdown_along_m": td, "stop_along_m": stop, "end_along_m": end, "margin_m": end - stop,
                        "headwind_ms": wind.headwind(psi), "crosswind_ms": wind.components(psi)[1]})
        return out

    def choose_landing(self, X_ne, X_psi, wind: Wind | None = None) -> dict:
        c = self.cfg["landing"]
        wind = wind or self.wind_pre
        thr = float(self.cfg["wind"]["prefer_headwind_above_ms"])
        opts = self.landing_options(X_ne, X_psi, wind)
        for o in opts:
            log.info(f"Lądowanie kursem {o['heading_deg']:.1f} deg: dolot od X {o['word']} {o['return_m']:.0f} m, "
                     f"ścieżka {c['glide_slope_deg']} deg = {o['glide_len_m']:.0f} m + wyrównanie {c['lineup_m']:.0f} m, "
                     f"przyziemienie {c['touchdown_from_threshold_m']:.0f} m za progiem, zatrzymanie (dobieg "
                     f"{c['rollout_m']:.0f} m) {o['margin_m']:.1f} m przed końcem pasa, wiatr czołowy {o['headwind_ms']:+.1f} "
                     f"m/s, boczny {o['crosswind_ms']:+.1f} m/s")
        if wind.speed_ms >= thr:
            best = max(opts, key=lambda o: o["headwind_ms"])
            why = f"wiatr {wind.label()} >= {thr} m/s -> lądowanie pod wiatr"
        else:
            best = min(opts, key=lambda o: o["return_m"])
            why = f"wiatr {wind.label()} < {thr} m/s -> krótszy dolot od końca przelotu zrzutowego"
        best = dict(best)
        best["reason"] = f"DECYZJA lądowanie: kurs {best['heading_deg']:.1f} deg; {why}"
        best["options"] = opts
        best["wind"] = wind.to_dict()
        log.info(best["reason"])
        if best["margin_m"] < c["end_margin_m"]:
            msg = (f"PAS ZA KRÓTKI dla modelu SITL: przyziemienie {c['touchdown_from_threshold_m']:.0f} m za progiem + "
                   f"dobieg {c['rollout_m']:.0f} m kończy się {-best['margin_m']:.1f} m za końcem pasa "
                   f"(wymagany zapas {c['end_margin_m']} m, długość pasa {self.w.runway.length_m:.1f} m)"
                   if best["margin_m"] < 0 else
                   f"PAS ZA KRÓTKI dla modelu SITL: zapas do końca pasa {best['margin_m']:.1f} m < {c['end_margin_m']} m "
                   f"(długość pasa {self.w.runway.length_m:.1f} m)")
            log.error(msg)
            raise PlanError(msg)
        log.info(f"Zapas pasa: zatrzymanie {best['margin_m']:.1f} m przed końcem (wymagane >= {c['end_margin_m']} m)")
        return best

    def build_tail(self, targets_ne: dict, source: dict, wind: Wind | None = None) -> tuple[list, dict]:
        c, w = self.cfg, self.w
        wind = wind or self.wind_pre
        _, pinfo = self.build_prefix()
        S_ne, S_psi = np.array(pinfo["search"]["end_ne"]), pinfo["search"]["end_heading_deg"]
        plan = self.plan_drop(targets_ne, S_ne, S_psi, wind)
        d = c["drop"]
        psi = plan["course_deg"]
        E = np.array([plan["entry_n"], plan["entry_e"]])
        X = np.array([plan["exit_n"], plan["exit_e"]])
        alt_rel = plan["alt_msl_m"] - w.home_msl
        speed_item = Item(DO_CHANGE_SPEED, p1=0, p2=round(plan["airspeed_ms"], 2), p3=-1, phase="drop_approach",
                          role=f"prędkość zrzutu: {plan['speed_ms']:g} m/s nad ziemią = {plan['airspeed_ms']:.2f} m/s "
                               f"względem powietrza (wiatr {wind.label()})")
        late = bool(c["platform"].get("plan_wind_turns", False))      # prędkość zrzutu dopiero na prostej (w E): łuki
        items = [] if late else [speed_item]                          # dojścia przy prędkości przelotowej są ciaśniejsze
        pts, L_ap, word = dubins_points(S_ne, S_psi, E, psi, plan["turn_radius_m"], self.spacing)
        for p in pts:
            items.append(self._wp(p, "drop_approach", f"dojście do prostej zrzutowej: Dubins {word} "
                                                      f"(R={plan['turn_radius_m']:.1f} m)", alt_rel=alt_rel))
        items.append(self._wp(E, "drop_approach", f"E: wejście na prostą zrzutową, kurs {psi:.1f} deg, "
                                                  f"{plan['straight_before_m']:.0f} m przed D1", alt_rel=alt_rel))
        if late:
            items.append(speed_item)
        rel, straight = [], []                    # straight: punkty NAV, do których samolot leci po prostej zrzutowej
        lead = float(d.get("update_delay_comp_s", 0.0)) * float(plan["speed_ms"])
        u = unit(psi)
        if lead:
            log.info(f"Kompensacja opóźnienia mission.update() (10 Hz): D1/D2 w misji {lead:.2f} m przed punktami "
                     f"zwolnienia z planera (V {plan['speed_ms']:g} m/s x {d['update_delay_comp_s']} s)")
        sp2 = plan.get("second_pass")
        for k, dr in enumerate(plan["drops"]):
            if k == 1 and sp2:                    # drugi przelot: X1 -> pętla Dubinsa -> E2 na tej samej prostej
                items.append(self._wp(np.array(sp2["X1_ne"]), "drop_pass", f"X1: koniec pierwszego przelotu "
                                      f"({d['straight_after_m']:.0f} m za D1)", alt_rel=alt_rel))
                straight.append(len(items) - 1)
                for q in sp2["loop_pts_ne"]:
                    items.append(self._wp(np.array(q), "drop_pass", f"pętla na drugi przelot: Dubins {sp2['loop_word']} "
                                          f"({sp2['loop_m']:.0f} m)", alt_rel=alt_rel))
                items.append(self._wp(np.array(sp2["E2_ne"]), "drop_pass", f"E2: wejście na prostą drugiego przelotu, "
                                      f"kurs {psi:.1f} deg, {plan['straight_before_m']:.0f} m przed D2", alt_rel=alt_rel))
            D = np.array([dr["release_n"], dr["release_e"]]) - lead * u
            ch = int(d["payload_servos"][k])
            src = source.get(dr["target"], "?")
            items.append(self._wp(D, "drop_pass", f"D{k + 1}: punkt zwolnienia ładunku {k + 1} na {CLASS_PL[dr['target']]} "
                                                  f"({src})", alt_rel=alt_rel, p2=float(int(d["accept_radius_m"]))))
            items.append(Item(DO_SET_SERVO, p1=ch, p2=int(d["servo_release_pwm"]), phase="drop_pass",
                              role=f"ZWOLNIENIE ładunku {k + 1} (SERVO{ch} -> {d['servo_release_pwm']} us) w D{k + 1}"))
            la, lo = w.ll(dr["release_n"], dr["release_e"])
            ila, ilo = w.ll(dr["impact_n"], dr["impact_e"])
            tla, tlo = w.ll(dr["target_n"], dr["target_e"])
            rel.append({**dr, "seq_D": len(items) - 2, "seq_servo": len(items) - 1, "servo": ch, "source": src,
                        "wp_n": float(D[0]), "wp_e": float(D[1]), "lead_m": lead,
                        "lat": la, "lon": lo, "impact_lat": ila, "impact_lon": ilo, "target_lat": tla, "target_lon": tlo})
            straight.append(len(items) - 2)
        items.append(self._wp(X, "drop_pass", f"X: koniec prostej zrzutowej ({d['straight_after_m']:.0f} m za D2)",
                              alt_rel=alt_rel))
        straight.append(len(items) - 1)
        items.append(Item(DO_CHANGE_SPEED, p1=0, p2=float(self.V), p3=-1, phase="return",
                          role=f"powrót do prędkości przelotowej {self.V} m/s"))
        lnd = self.choose_landing(X, psi, wind)
        A1, A2, T = (np.array(lnd[k]) for k in ("A1_ne", "A2_ne", "touchdown_ne"))
        L = c["landing"]
        gT = w.ground(*T) - w.home_msl
        gT = gT if abs(gT) > c["terrain"]["correction_threshold_m"] else 0.0
        pts, L_ret, word_r = dubins_points(X, psi, A1, lnd["heading_deg"], self.turn_R(wind), self.spacing)
        for p in pts:
            items.append(self._wp(p, "return", f"dolot do osi pasa: Dubins {word_r}"))
        la, lo = w.ll(*A1)
        items.append(Item(DO_LAND_START, lat=la, lon=lo, alt=round(L["approach_alt_m"] + gT, 2), phase="landing",
                          role="początek sekwencji lądowania (cel skoku failsafe baterii i MAV_CMD_DO_LAND_START)",
                          n=float(A1[0]), e=float(A1[1])))
        items.append(self._wp(A1, "landing", f"A1: wyrównanie na osi pasa, {L['lineup_m']:.0f} m przed ścieżką schodzenia",
                              alt_rel=L["approach_alt_m"] + gT, corr=gT))
        items.append(self._wp(A2, "landing", f"A2: początek ścieżki schodzenia {L['glide_slope_deg']} deg "
                                             f"({lnd['glide_len_m']:.0f} m do przyziemienia)", alt_rel=L["approach_alt_m"] + gT,
                              corr=gT))
        items.append(self._wp(T, "landing", f"przyziemienie na osi pasa {L['touchdown_from_threshold_m']:.0f} m za progiem, "
                                            f"kurs {lnd['heading_deg']:.1f} deg, zapas po dobiegu {lnd['margin_m']:.1f} m",
                              alt_rel=gT, corr=gT, cmd=NAV_LAND))
        info = {"drop": {k: v for k, v in plan.items() if k not in ("path_ne",)}, "releases": rel, "landing": lnd,
                "drop_straight_seqs": straight,
                "targets_ne": {k: list(map(float, v)) for k, v in targets_ne.items()}, "targets_source": source,
                "approach": {"length_m": L_ap, "word": word}, "return": {"length_m": L_ret, "word": word_r}}
        info["drop"]["approach_ll"] = [w.ll(n, e) for n, e in plan["approach_ne"]]
        return items, info

    # ---------------------------------------------------------------- misja
    def build(self, version: int, targets: str = "fallback", wind: Wind | None = None,
              detected: dict | None = None, detected_label: str | None = None) -> Mission:
        """targets='fallback' => ogon na punkty zapasowe (misja startowa v1);
        'input' => cele z mission_input.yaml (z uzupełnieniem punktami zapasowymi dla brakujących - etap1).
        wind: wiatr do przelotu zrzutowego i lądowania (None = self.wind_pre); prefiks zależy tylko od wind_pre."""
        prefix, pinfo = self.build_prefix()
        if targets == "fallback":
            tg = dict(self.w.fallback_ne)
            source = {k: "punkt zapasowy" for k in tg}
            label = "ogon zapasowy: zrzut na punkty zapasowe + lądowanie"
        else:
            det = detected if detected is not None else self.w.targets_ne
            tg, fb = dp.targets_with_fallback(det, self.w.fallback_ne)
            tg = {k: np.asarray(v) for k, v in tg.items()}
            for k in tg:
                if fb[k]:
                    log.warning(f"FAILSAFE (karta 4.1): brak celu '{k}' ({CLASS_PL[k]}) w danych wejściowych -> zrzut "
                                f"ładunku na punkt zapasowy tej klasy N/E=({tg[k][0]:.1f}, {tg[k][1]:.1f}) m")
            det_label = detected_label or "cel z mission_input.yaml"
            source = {k: ("punkt zapasowy" if fb[k] else det_label) for k in tg}
            label = ("zrzut na cele z mission_input.yaml + lądowanie" if detected_label is None
                     else f"zrzut ({', '.join(f'{k}: {v}' for k, v in source.items())}) + lądowanie")
        tail, tinfo = self.build_tail(tg, source, wind)
        for r in tinfo["releases"]:                                  # numery elementów w całej misji
            r["seq_D"] += len(prefix)
            r["seq_servo"] += len(prefix)
        tinfo["drop_straight_seqs"] = [q + len(prefix) for q in tinfo["drop_straight_seqs"]]
        items = [Item(**asdict(it)) for it in prefix] + tail
        info = {"home": list(self.w.home), "prefix": pinfo, **tinfo, "decisions": [
            pinfo["takeoff"]["reason"],
            f"Przelot zrzutowy: {' -> '.join(tinfo['drop']['order'])}, kurs {tinfo['drop']['course_deg']:.1f} deg, "
            f"{tinfo['drop']['speed_ms']:g} m/s nad ziemią / {tinfo['drop']['airspeed_ms']:.2f} m/s względem powietrza, "
            f"odstęp zwolnień {tinfo['drop']['release_interval_s']:.2f} s"
            f"{' (DWA PRZELOTY)' if tinfo['drop'].get('passes') == 2 else ''}, dojście {tinfo['drop']['maneuver']}",
            tinfo["drop"]["decision"],
            tinfo["landing"]["reason"]]}
        m = Mission(version, label, items, len(prefix), info)
        log.info(f"Misja v{version} ({label}): {len(items)} elementów, prefiks 0-{len(prefix) - 1}, ogon "
                 f"{len(prefix)}-{len(items) - 1}; fazy: " +
                 ", ".join(f"{k} {a}-{b}" for k, (a, b) in m.phase_ranges().items()))
        return m

    def build_circuit(self, version: int = 1) -> Mission:
        """Lot testowy: start i wznoszenie jak w misji, krąg nadlotniskowy po stronie strefy (prosta równoległa do
        pasa), lądowanie tą samą sekwencją i w tym samym kierunku co misja (DO_LAND_START, A1, A2, NAV_LAND)."""
        full = self.build(version)                                      # te same decyzje: kurs startu i lądowania
        c, w = self.cfg, self.w
        psi0 = full.info["prefix"]["takeoff"]["takeoff_deg"]
        lnd = full.info["landing"]
        psiL = lnd["heading_deg"]
        rw = w.runway
        zc = np.mean(w.zone_ne, axis=0)
        n = unit(psiL + 90)
        if float((zc - rw.center) @ n) < 0:                             # strona strefy (z dala od innych przeszkód)
            n = -n
        off, ext = float(c["circuit"]["offset_m"]), float(c["circuit"]["extend_m"])
        P1 = rw.center + off * n
        P2 = rw.end(psiL) + ext * unit(psiL) + off * n
        items = [Item(**asdict(it)) for it in full.items[:3]]           # home, NAV_TAKEOFF, punkt wznoszenia
        C = np.array([items[2].n, items[2].e])
        pts, L1, w1 = dubins_points(C, psi0, P1, psiL, self.R, self.spacing)
        for p_ in pts:
            items.append(self._wp(p_, "transit", f"krąg: zakręt Dubinsa {w1} na odcinek równoległy do pasa"))
        items.append(self._wp(P1, "transit", f"krąg: początek odcinka równoległego, {off:.0f} m od osi pasa"))
        items.append(self._wp(P2, "transit", f"krąg: koniec odcinka równoległego, {ext:.0f} m za końcem pasa"))
        A1 = np.array(lnd["A1_ne"])
        pts, L2, w2 = dubins_points(P2, psiL, A1, psiL, self.R, self.spacing)
        for p_ in pts:
            items.append(self._wp(p_, "return", f"krąg: dolot do osi pasa, Dubins {w2}"))
        land = [i for i, it in enumerate(full.items) if it.command == DO_LAND_START][0]
        items += [Item(**asdict(it)) for it in full.items[land:]]
        info = {"kind": "circuit", "home": list(w.home), "prefix": {"takeoff": full.info["prefix"]["takeoff"]},
                "landing": lnd, "releases": [], "circuit": {"P1_ne": P1.tolist(), "P2_ne": P2.tolist(), "len_m": L1 + L2},
                "decisions": [full.info["prefix"]["takeoff"]["reason"], lnd["reason"],
                              f"Krąg po stronie strefy: odcinek równoległy {off:.0f} m od osi pasa"]}
        m = Mission(version, "lot testowy: start, krąg, lądowanie", items, 3, info)
        log.info(f"Misja testowa (krąg): {len(items)} elementów; start kursem {psi0:.1f} deg, krąg {L1 + L2:.0f} m, "
                 f"lądowanie kursem {psiL:.1f} deg; fazy: " + ", ".join(f"{k} {a}-{b}" for k, (a, b) in m.phase_ranges().items()))
        return m

    def replace_tail(self, old: Mission, version: int, wind=None, detected: dict | None = None,
                     detected_label: str | None = None) -> Mission:
        new = self.build(version, "input", wind, detected, detected_label)
        if not same_prefix(old, new):
            raise PlanError("Prefiks nowej misji różni się od wgranej - podmiana ogona niedozwolona")
        return new


def item_key(it: Item, seq: int):
    loc = it.is_nav or it.command == DO_LAND_START or seq == 0
    return (it.command, round(it.p1, 4), round(it.p2, 4), round(it.p3, 4), round(it.p4, 4),
            round(it.lat, 7) if loc else 0, round(it.lon, 7) if loc else 0, round(it.alt, 2) if loc else 0)


def same_prefix(a: Mission, b: Mission) -> bool:
    if a.prefix_len != b.prefix_len:
        return False
    return all(item_key(x, i) == item_key(y, i) for i, (x, y) in enumerate(zip(a.items[:a.prefix_len],
                                                                                b.items[:b.prefix_len])))
