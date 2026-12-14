"""Scenariusze testu integracyjnego (ten sam kod, inne pliki wejściowe): python -m etap2.make_scenarios [--seed N]

  scenarios/01_dane_wejsciowe.yaml     - kopia mission_input.yaml (dane od prowadzącego / tymczasowe źródła)
  scenarios/02_cele_zamienione.yaml    - człowiek i namiot zamienione miejscami
  scenarios/03_cele_losowe_seedN.yaml  - oba cele losowo w strefie (równomiernie, margines od krawędzi, min. odstęp)
  scenarios/04_cele_blisko_*.yaml      - cele blisko siebie na linii przelotu (obniżenie prędkości nad ziemią)
  scenarios/05_cele_bardzo_blisko_*.yaml - jeszcze bliżej (drugi przelot)
  scenarios/06_cel_przy_krawedzi.yaml  - namiot tuż przy dłuższym boku strefy
  scenarios/07_prosta_prostopadla.yaml - cele na prostej prostopadłej do dłuższego boku strefy
  scenarios/08_jeden_cel.yaml          - w danych tylko jeden cel (drugi: null) => cel + punkt zapasowy (karta 4.1)
      (parametry: config.yaml sitl_tests.geometry_scenarios)
  scenarios/1N_wiatr_*.yaml + scenarios/overlays/1N_wiatr_*.yaml - wejście jak 01, wiatr rzeczywisty SITL z nakładki
      (config.yaml sitl_tests.wind_scenarios: prędkość i kierunek względem kursu przelotu zrzutowego 01 bez wiatru)
Pas, strefa i punkty zapasowe - zawsze z mission_input.yaml. Nakładka scenariusza (scenarios/overlays/<nazwa>.yaml)
trafia do sitl_launch i mission_runner (run_scenarios.sh), jej nazwa - do run_meta.json przebiegu.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import yaml

from .e1 import ETAP2_DIR, LocalFrame
from .geometry import dist_point_segment, point_in_polygon

HDR = "# Scenariusz testu integracyjnego Etapu 2 (wygenerowany: python -m etap2.make_scenarios)\n"


def _dump(path: Path, raw: dict, note: str):
    body = yaml.safe_dump({k: raw[k] for k in ("runway", "search_zone", "targets", "fallback_targets")},
                          sort_keys=False, allow_unicode=True, default_flow_style=None)
    path.write_text(HDR + "".join(f"# {l}\n" for l in note.splitlines()) + body)
    print(f"{path.name}: {note.splitlines()[0]}")


def random_targets(zone_ll, rng, margin=15.0, min_sep=30.0):
    """Dwa punkty losowe (równomiernie) w strefie, >= margin od krawędzi i >= min_sep od siebie."""
    z = np.asarray(zone_ll, float)
    f = LocalFrame(float(z[:, 0].mean()), float(z[:, 1].mean()))
    P = np.array([[float(v) for v in f.to_ne(a, b)] for a, b in z])
    lo, hi = P.min(0), P.max(0)
    pts = []
    while len(pts) < 2:
        q = lo + rng.random(2) * (hi - lo)
        if not point_in_polygon(q, P):
            continue
        if min(dist_point_segment(q, P[i], P[(i + 1) % 4]) for i in range(4)) < margin:
            continue
        if pts and np.linalg.norm(q - pts[0]) < min_sep:
            continue
        pts.append(q)
    out = []
    for q in pts:
        la, lo_ = f.to_latlon(q[0], q[1])
        out.append([round(float(la), 7), round(float(lo_), 7)])
    return out


def _ll(lat_lon) -> list:
    return [round(float(lat_lon[0]), 7), round(float(lat_lon[1]), 7)]


def geometry_scenarios(out: Path, raw: dict):
    """Scenariusze pkt 5: położenie celów względem siebie i strefy (reszta danych jak w 01)."""
    from .e1 import sp
    from .world import CLASS_PL, load_config
    g = load_config()["sitl_tests"]["geometry_scenarios"]
    m_ll, t_ll = np.array(raw["targets"]["mannequin"], float), np.array(raw["targets"]["tent"], float)
    f = LocalFrame(float(m_ll[0]), float(m_ll[1]))
    t_ne = np.array([float(v) for v in f.to_ne(*t_ll)])
    u = t_ne / np.linalg.norm(t_ne)                               # kierunek manekin -> namiot z 01
    brg = float(np.degrees(np.arctan2(u[1], u[0])) % 360)
    for key, name, what in (("close_targets_m", "04_cele_blisko", "obniżenie prędkości nad ziemią"),
                            ("very_close_targets_m", "05_cele_bardzo_blisko", "drugi przelot")):
        d = float(g[key])
        tent = _ll(f.to_latlon(*(d * u)))
        _dump(out / f"{name}_{d:g}m.yaml", dict(raw, targets={"mannequin": raw["targets"]["mannequin"], "tent": tent}),
              f"Cele {d:g} m od siebie: manekin jak w 01, namiot na linii manekin-namiot z 01 (namiar {brg:.1f}°).\n"
              f"Oczekiwane: odstęp zwolnień przy 14 m/s {d / 14:.2f} s < min_release_interval_s => {what} "
              f"(decyzja w logu)")
    zone = sp.Zone(np.array(raw["search_zone"], float), "auto")
    poly = zone.poly
    sides = [(poly[i], poly[(i + 1) % 4]) for i in range(4)]
    longs = sorted(range(4), key=lambda i: -np.linalg.norm(sides[i][1] - sides[i][0]))[:2]
    n_t, e_t = zone.frame.to_ne(*t_ll)
    q = zone.to_zone(float(e_t), float(n_t))[0]
    best = None
    for i in longs:
        a_, b_ = sides[i]
        ab = b_ - a_
        s_ = float(np.clip((q - a_) @ ab / (ab @ ab), 0.0, 1.0))
        foot = a_ + s_ * ab
        nrm = np.array([-ab[1], ab[0]]) / np.linalg.norm(ab)
        if nrm @ (np.zeros(2) - foot) < 0:                      # normalna do środka strefy (środek = (0, 0))
            nrm = -nrm
        dist = float(np.linalg.norm(q - foot))
        if best is None or dist < best[0]:
            best = (dist, foot + float(g["edge_inset_m"]) * nrm)
    tent = _ll(zone.to_latlon(*best[1]))
    _dump(out / "06_cel_przy_krawedzi.yaml", dict(raw, targets={"mannequin": raw["targets"]["mannequin"], "tent": tent}),
          f"Namiot {g['edge_inset_m']:g} m od dłuższego boku strefy (rzut pozycji z 01, przesunięty o {best[0]:.1f} m); "
          f"manekin jak w 01")
    h = float(g["perpendicular_sep_m"]) / 2
    _dump(out / "07_prosta_prostopadla.yaml",
          dict(raw, targets={"mannequin": _ll(zone.to_latlon(0.0, -h)), "tent": _ll(zone.to_latlon(0.0, h))}),
          f"Cele na prostej prostopadłej do dłuższego boku strefy (kurs {zone.heading_deg(0.0):.1f}°), przez środek "
          f"strefy, {2 * h:g} m od siebie: przelot zrzutowy w poprzek pasów przeszukiwania")
    miss = g["missing_target"]
    keep = [c for c in ("mannequin", "tent") if c != miss][0]
    _dump(out / "08_jeden_cel.yaml", dict(raw, targets={keep: raw["targets"][keep], miss: None}),
          f"W danych tylko {CLASS_PL[keep]} (targets.{miss}: null - cel niewykryty): zrzut na cel i na punkt zapasowy "
          f"fallback_targets.{miss} (karta 4.1)")


def drop_course_calm(input_path: Path) -> float:
    """Kurs przelotu zrzutowego na cele z danych wejściowych bez wiatru (ta sama decyzja co w locie)."""
    from .mission_builder import MissionBuilder
    from .wind import Wind
    from .world import build_world, load_config, load_input
    b = MissionBuilder(build_world(load_config(), load_input(input_path)))
    b.wind_pre = Wind(0.0, 0.0, "bez wiatru (make_scenarios)")
    return float(b.build(2, "input").info["drop"]["course_deg"])


def wind_scenarios(out: Path, raw: dict, input_path: Path):
    from .world import load_config
    ws = load_config()["sitl_tests"].get("wind_scenarios") or []
    if not ws:
        return
    psi0 = drop_course_calm(input_path)
    (out / "overlays").mkdir(exist_ok=True)
    for w in ws:
        frm = round((psi0 + float(w["rel_deg"])) % 360, 1)
        note = (f"Wiatr rzeczywisty SITL {w['speed_ms']:g} m/s z {frm:g}° (kurs przelotu zrzutowego 01 bez wiatru "
                f"{psi0:.1f}° + {w['rel_deg']:g}°), turbulencja {w['turbulence']:g} m/s; wejście jak 01.\n"
                f"Nakładka: overlays/{w['name']}.yaml (prognoza w config.yaml bez zmian)")
        _dump(out / f"{w['name']}.yaml", raw, note)
        ov = {"sitl": {"wind": {"speed_ms": float(w["speed_ms"]), "from_deg": frm, "turbulence": float(w["turbulence"])}}}
        (out / "overlays" / f"{w['name']}.yaml").write_text(
            f"# Nakładka scenariusza {w['name']} (wygenerowana: python -m etap2.make_scenarios; config.yaml "
            f"sitl_tests.wind_scenarios)\n# {note.splitlines()[0]}\n"
            + yaml.safe_dump(ov, sort_keys=False, default_flow_style=None))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generator scenariuszy SITL")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--input", default=str(ETAP2_DIR / "mission_input.yaml"))
    a = ap.parse_args(argv)
    raw = yaml.safe_load(Path(a.input).read_text())
    out = ETAP2_DIR / "scenarios"
    out.mkdir(exist_ok=True)
    _dump(out / "01_dane_wejsciowe.yaml", raw, f"Kopia {Path(a.input).name} (pas: OSM + ortofoto GUGiK, manekin: prowadzący,\n"
                                               "namiot: Etap 1 zdjecia2 - szczegóły w komentarzach mission_input.yaml)")
    sw = dict(raw, targets={"mannequin": raw["targets"]["tent"], "tent": raw["targets"]["mannequin"]})
    _dump(out / "02_cele_zamienione.yaml", sw, "Cele zamienione miejscami: manekin w pozycji namiotu i odwrotnie")
    rng = np.random.default_rng(a.seed)
    t = random_targets(raw["search_zone"], rng)
    rd = dict(raw, targets={"mannequin": t[0], "tent": t[1]})
    _dump(out / f"03_cele_losowe_seed{a.seed}.yaml", rd,
          f"Cele losowe w strefie: numpy default_rng({a.seed}), rozkład równomierny, >= 15 m od krawędzi, >= 30 m od siebie")
    geometry_scenarios(out, raw)
    wind_scenarios(out, raw, Path(a.input))


if __name__ == "__main__":
    main()
