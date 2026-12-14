"""Dane wejściowe misji i model świata: wczytanie mission_input.yaml, walidacja, układ lokalny, teren, pas.

Układ lokalny misji: LocalFrame (etap1.src.geo) w średniej narożników pasa. Home = środek geometryczny pasa
(środek ciężkości czworokąta), wysokość MSL z NMT (etap1.src.geo.Terrain). Strefa w planerze Etapu 1 ma
własny układ (środek strefy) - przejście zawsze przez WGS84.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

from .e1 import ETAP2_DIR, LocalFrame, Terrain, get_logger
from .geometry import Runway, point_in_polygon, polygon_centroid, polygon_distance, quad_check, sort_corners

log = get_logger("input")
CLASSES = ("mannequin", "tent")
CLASS_PL = {"mannequin": "człowiek (manekin)", "tent": "namiot"}


class InputError(Exception):
    """Błąd danych wejściowych - misja nie może się rozpocząć."""


class MissingInputError(InputError):
    def __init__(self, fields: list[str]):
        self.fields = fields
        super().__init__("Brak danych wejściowych: " + ", ".join(fields))


def deep_merge(base: dict, over: dict) -> dict:
    """Scalenie słowników: wartości z `over` zastępują `base`, słowniki scalane rekurencyjnie."""
    out = dict(base)
    for k, v in (over or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: str | Path | None = None, overlays=()) -> dict:
    """config.yaml (+ nakładki YAML z wariantami, np. variants/*.yaml; scalane w podanej kolejności).
    Ścieżki względne w configu liczone od katalogu config.yaml; lista nakładek w cfg['overlays'] (trafia do
    run_meta.json, więc przebieg da się odtworzyć)."""
    path = Path(path) if path else ETAP2_DIR / "config.yaml"
    cfg = yaml.safe_load(path.read_text())
    names = []
    for o in overlays or ():
        op = Path(o)
        cfg = deep_merge(cfg, yaml.safe_load(op.read_text()) or {})
        names.append(op.name)
    if names:
        cfg["overlays"] = names
    cfg["_dir"] = str(path.resolve().parent)
    return cfg


def cfg_path(cfg: dict, rel: str) -> Path:
    p = Path(rel).expanduser()
    return p if p.is_absolute() else Path(cfg["_dir"]) / p


def _is_null(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v))


def _valid_point(p) -> bool:
    return isinstance(p, (list, tuple)) and len(p) == 2 and not any(_is_null(v) for v in p)


def missing_fields(raw: dict) -> list[str]:
    """Pola wymagane, które są puste (null) albo nie istnieją: pas, strefa i punkty zapasowe obu klas. Cele są
    opcjonalne - cel nieobecny w danych (null, brak klucza, niepełne współrzędne) to cel niewykryty, a ładunek tej
    klasy spada na punkt zapasowy (karta 4.1); lista: missing_targets()."""
    miss = []
    for key, n in (("runway", 4), ("search_zone", 4)):
        pts = raw.get(key) or []
        if len(pts) != n:
            miss.append(f"{key} ({len(pts)} punktów zamiast {n})")
            continue
        for i, p in enumerate(pts):
            if not _valid_point(p):
                miss.append(f"{key}[{i}]")
    d = raw.get("fallback_targets") or {}
    for c in CLASSES:
        if not _valid_point(d.get(c)):
            miss.append(f"fallback_targets.{c}")
    return miss


def missing_targets(raw: dict) -> list[str]:
    """Klasy celów bez poprawnych współrzędnych w danych wejściowych (cel niewykryty / brak w danych)."""
    d = raw.get("targets") or {}
    return [c for c in CLASSES if not _valid_point(d.get(c))]


def load_input(path: str | Path) -> dict:
    raw = yaml.safe_load(Path(path).read_text())
    miss = missing_fields(raw)
    if miss:
        raise MissingInputError(miss)
    mt = missing_targets(raw)
    for c in mt:
        log.warning(f"Dane wejściowe: brak celu targets.{c} ({CLASS_PL[c]}): {(raw.get('targets') or {}).get(c)!r} - "
                    f"cel niewykryty, ładunek tej klasy zostanie zrzucony na punkt zapasowy fallback_targets.{c} "
                    f"(karta 4.1)")
    return {"runway": np.array(raw["runway"], float), "search_zone": np.array(raw["search_zone"], float),
            "targets": {c: tuple(map(float, raw["targets"][c])) for c in CLASSES if c not in mt},
            "missing_targets": mt,
            "fallback_targets": {c: tuple(map(float, raw["fallback_targets"][c])) for c in CLASSES},
            "path": str(Path(path).resolve())}


def terrain_ranges(points_ne, margin: float, step: float):
    """Zakres siatki NMT (N, E) pokrywający punkty z marginesem, wyrównany do kroku."""
    P = np.asarray(points_ne, float)
    lo = np.floor((P.min(axis=0) - margin) / step) * step
    hi = np.ceil((P.max(axis=0) + margin) / step) * step
    return (float(lo[0]), float(hi[0])), (float(lo[1]), float(hi[1]))


def terrain_cache_file(cfg, frame, nr, er, step) -> Path:
    """Osobny plik cache NMT dla każdej siatki (układ + zakres + krok): zmiana danych wejściowych nie kasuje
    wcześniej pobranych siatek (pobranie ~5000 punktów z GUGiK trwa kilka minut)."""
    import hashlib
    key = json.dumps({"lat0": frame.lat0, "lon0": frame.lon0, "n": list(nr), "e": list(er), "step": step})
    base = cfg_path(cfg, cfg["paths"]["terrain_cache"])
    return base.with_name(f"{base.stem}_{hashlib.sha1(key.encode()).hexdigest()[:10]}{base.suffix}")


@dataclass
class World:
    cfg: dict
    inp: dict
    frame: LocalFrame
    runway: Runway
    terrain: object
    zone_ne: np.ndarray
    zone_ll: np.ndarray
    targets_ne: dict
    fallback_ne: dict
    home: tuple                       # (lat, lon, alt_msl)
    validation: dict = field(default_factory=dict)
    start_ne: np.ndarray | None = None    # punkt startu = home misji (domyślnie środek geometryczny pasa)

    # --- konwersje
    def ne(self, lat, lon) -> np.ndarray:
        n, e = self.frame.to_ne(lat, lon)
        return np.array([float(n), float(e)])

    def ll(self, n, e) -> tuple[float, float]:
        la, lo = self.frame.to_latlon(n, e)
        return float(la), float(lo)

    def ground(self, n, e) -> float:
        return float(self.terrain.height(n, e))

    @property
    def home_ne(self) -> np.ndarray:
        return self.runway.center if self.start_ne is None else self.start_ne

    @property
    def home_msl(self) -> float:
        return float(self.home[2])

    def rel_alt(self, n, e, agl: float) -> tuple[float, float]:
        """Wysokość względna (MAV_FRAME_GLOBAL_RELATIVE_ALT, względem home) dająca `agl` nad terenem w punkcie.
        Zwraca (alt_rel, korekta); korekta = teren(punkt) - teren(home), gdy |.| > progu, inaczej 0."""
        dz = self.ground(n, e) - self.home_msl
        if abs(dz) <= self.cfg["terrain"]["correction_threshold_m"]:
            dz = 0.0
        return agl + dz, dz

    def zone_contains(self, p_ne) -> bool:
        return point_in_polygon(p_ne, self.zone_ne)


def build_world(cfg: dict, inp: dict, terrain=None, start_ne=None) -> World:
    """Układ lokalny, pas, strefa, cele, teren i home. `terrain` - opcjonalnie gotowy model (testy).
    `start_ne` - punkt startu inny niż środek pasa (tylko kolejny lot na tym samym SITL, patrz mission_runner)."""
    rw_ll = inp["runway"]
    frame = LocalFrame(float(rw_ll[:, 0].mean()), float(rw_ll[:, 1].mean()))

    def ne(p):
        n, e = frame.to_ne(p[0], p[1])
        return np.array([float(n), float(e)])

    runway = Runway(np.array([ne(p) for p in rw_ll]))
    zone_raw = np.array([ne(p) for p in inp["search_zone"]])
    zone_ne, zidx = sort_corners(zone_raw)
    zone_ll = np.asarray(inp["search_zone"])[zidx]
    if terrain is None:
        t = cfg["terrain"]
        if t["source"] == "flat":
            terrain = Terrain(frame, Path("/dev/null"), fixed_msl=float(t["flat_msl_m"]))
        else:
            nr, er = terrain_ranges(np.vstack([runway.ne, zone_ne]), t["margin_m"], t["step_m"])
            npts = (int((nr[1] - nr[0]) / t["step_m"]) + 1) * (int((er[1] - er[0]) / t["step_m"]) + 1)
            log.info(f"Teren: siatka NMT N {nr} E {er} m, krok {t['step_m']} m ({npts} punktów), "
                     f"cache {cfg_path(cfg, cfg['paths']['terrain_cache'])}")
            terrain = Terrain(frame, terrain_cache_file(cfg, frame, nr, er, float(t["step_m"])), n_range=nr,
                              e_range=er, step=float(t["step_m"]))
    st = runway.center if start_ne is None else np.asarray(start_ne, float)
    hla, hlo = frame.to_latlon(st[0], st[1])
    home = (float(hla), float(hlo), float(terrain.height(st[0], st[1])))
    w = World(cfg, inp, frame, runway, terrain, zone_ne, zone_ll,
              {c: ne(p) for c, p in inp["targets"].items()},
              {c: ne(p) for c, p in inp["fallback_targets"].items()}, home,
              start_ne=None if start_ne is None else st)
    return w


def validate(w: World) -> dict:
    """Walidacja wejścia (wynik do logu). Błąd krytyczny => InputError (przerwanie przed startem)."""
    v = w.cfg["validation"]
    errors, warnings = [], []
    rep = {}
    for name, ne in (("pas", w.runway.ne), ("strefa", w.zone_ne)):
        q = quad_check(ne)
        rep[name] = q
        log.info(f"Walidacja: {name} - narożniki posortowane po kącie, kąty {q['angles_deg']} deg "
                 f"(maks. odchyłka od 90 deg: {q['angle_dev_max_deg']:.2f}), boki {q['sides_m']} m "
                 f"(maks. różnica boków przeciwległych {q['side_diff_pct_max']:.2f}%), wypukły: {q['convex']}")
        if not q["convex"]:
            errors.append(f"{name}: czworokąt niewypukły")
        if q["angle_dev_max_deg"] > v["max_corner_angle_dev_deg"]:
            errors.append(f"{name}: odchyłka kąta {q['angle_dev_max_deg']:.1f} deg > {v['max_corner_angle_dev_deg']} deg")
        if q["side_diff_pct_max"] > v["max_side_diff_pct"]:
            errors.append(f"{name}: różnica boków {q['side_diff_pct_max']:.1f}% > {v['max_side_diff_pct']}%")
    rw = w.runway
    rep["runway"] = {"length_m": rw.length_m, "width_m": rw.width_m, "axis_deg": rw.axis_deg,
                     "headings_deg": list(rw.headings()), "home": list(w.home)}
    log.info(f"Pas: długość {rw.length_m:.1f} m, szerokość {rw.width_m:.1f} m, oś dłuższego boku "
             f"{rw.axis_deg:.2f} / {(rw.axis_deg + 180) % 360:.2f} deg; home = środek geometryczny "
             f"{w.home[0]:.7f}, {w.home[1]:.7f}, teren NMT {w.home[2]:.2f} m n.p.m.")
    if rw.length_m < v["min_runway_length_m"]:
        errors.append(f"pas za krótki: {rw.length_m:.1f} m < {v['min_runway_length_m']} m")
    if rw.width_m < v["min_runway_width_m"]:
        errors.append(f"pas za wąski: {rw.width_m:.1f} m < {v['min_runway_width_m']} m")
    dist = polygon_distance(rw.ne, w.zone_ne)
    zc, zarea = polygon_centroid(w.zone_ne)
    dc = float(np.linalg.norm(zc - rw.center))
    rep["runway_zone"] = {"min_dist_m": dist, "center_dist_m": dc, "zone_area_m2": zarea}
    log.info(f"Pas-strefa: najmniejsza odległość {dist:.1f} m, odległość środków {dc:.1f} m, pole strefy {zarea:.0f} m^2")
    if dist > v["max_runway_zone_dist_m"]:
        errors.append(f"strefa za daleko od pasa: {dist:.0f} m > {v['max_runway_zone_dist_m']} m")
    if dist <= v["min_runway_zone_dist_m"]:
        warnings.append(f"pas nachodzi na strefę przeszukiwania lub jej dotyka (odległość {dist:.1f} m)")
    rep["points"] = {}
    for grp, pts in (("targets", w.targets_ne), ("fallback_targets", w.fallback_ne)):
        for c, p in pts.items():
            inside = w.zone_contains(p)
            rep["points"][f"{grp}.{c}"] = {"n": float(p[0]), "e": float(p[1]), "in_zone": inside,
                                           "terrain_msl_m": w.ground(*p)}
            msg = (f"{grp}.{c} ({CLASS_PL[c]}): N/E=({p[0]:.1f}, {p[1]:.1f}) m, teren {w.ground(*p):.2f} m n.p.m., "
                   f"{'w strefie' if inside else 'POZA STREFĄ'}")
            if inside:
                log.info("Walidacja: " + msg)
            else:
                warnings.append(msg + " - misja kontynuowana (zrzut na podany punkt)")
    rep["missing_targets"] = [c for c in CLASSES if c not in w.targets_ne]
    for c in rep["missing_targets"]:
        warnings.append(f"brak celu targets.{c} ({CLASS_PL[c]}) - zrzut na punkt zapasowy (karta 4.1)")
    for wmsg in warnings:
        log.warning("Walidacja: " + wmsg)
    rep["errors"], rep["warnings"] = errors, warnings
    w.validation = rep
    if errors:
        for e in errors:
            log.error("Walidacja: " + e)
        raise InputError("; ".join(errors))
    log.info(f"Walidacja wejścia: OK ({len(warnings)} ostrzeżeń)")
    return rep
