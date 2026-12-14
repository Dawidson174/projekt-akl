"""Testy planera trasy przeszukiwania dla stałopłata (src.search_planner)."""
import math

import numpy as np
import pytest

from src import geo as G
from src import search_planner as S

LAT0, LON0 = 52.2388, 16.2347
FRAME = G.LocalFrame(LAT0, LON0)


def rect_zone(length=200.0, width=100.0, heading_deg=60.0):
    """Prostokąt length x width wokół (LAT0, LON0), dłuższy bok wzdłuż kursu heading_deg."""
    h = math.radians(heading_deg)
    ua = np.array([math.cos(h), math.sin(h)])            # (N, E) wzdłuż
    uc = np.array([-math.sin(h), math.cos(h)])           # (N, E) w poprzek
    pts = [s * length / 2 * ua + t * width / 2 * uc for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    la, lo = FRAME.to_latlon(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
    return [[float(a), float(b)] for a, b in zip(la, lo)]


PARAMS = S.SearchParams()      # domyślne: 14 m/s, 50 m, 30 deg, kadr 36 x 22,5 m, nakładanie 20/60 %


@pytest.fixture(scope="module")
def spiral():
    zone = S.Zone(rect_zone())
    r = S.plan_route(zone, PARAMS, "spiral")
    S.evaluate(r)
    return r


def test_params_from_platform():
    assert PARAMS.radius_m == pytest.approx(14 ** 2 / (9.80665 * math.tan(math.radians(30))))
    assert PARAMS.radius_m == pytest.approx(34.6, abs=0.05)
    assert PARAMS.lane_spacing_m == pytest.approx(18.0)
    assert PARAMS.photo_spacing_m == pytest.approx(14.4)


def test_zone_axis_and_size():
    z = S.Zone(rect_zone(200, 100, 60.0))
    assert z.length_m == pytest.approx(200, abs=0.1) and z.width_m == pytest.approx(100, abs=0.1)
    assert float(z.heading_deg(0.0)) == pytest.approx(60.0, abs=0.05)


def test_coverage_of_test_rectangle_above_threshold(spiral):
    assert spiral.metrics["coverage_pct"] >= 99.0
    assert spiral.metrics["max_gap_m"] <= 2.0


@pytest.mark.parametrize("pattern", ["spiral", "lawnmower_skip", "lawnmower", "lanes_optimal"])
def test_all_turns_respect_min_radius(pattern):
    r = S.plan_route(S.Zone(rect_zone()), PARAMS, pattern)
    R = PARAMS.radius_m
    for g in r.segs:
        assert g.kind in "SLR"
    # łuki mają promień dokładnie R (z konstrukcji), a krzywizna próbek trasy nigdzie nie przekracza 1/R
    assert S.min_radius(r.sample(0.5), R) >= R * 0.99
    # trasa ciągła: koniec każdego segmentu = początek następnego
    for a, b in zip(r.segs, r.segs[1:]):
        x, y, th = a.point(a.length, R)
        assert math.hypot(x - b.x, y - b.y) < 1e-6 and abs(math.remainder(th - b.th, 2 * math.pi)) < 1e-6


def test_spiral_starts_in_zone_center(spiral):
    first = spiral.legs[0]
    assert first["y"] == 0.0                              # pierwszy pas na osi strefy
    xs = sorted([first["start"][0], first["end"][0]])
    assert xs[0] < 0.0 < xs[1]                            # ... i przechodzi nad środkiem strefy
    assert spiral.segs[0].role == "leg" and spiral.segs[0].idx == 0
    assert spiral.metrics["t_center_s"] < 15.0            # środek obejrzany na samym początku
    # dalsze pasy oddalają się od środka (spirala rozszerzająca się)
    d = [abs(l["y"]) for l in spiral.legs]
    assert all(b >= a - 1e-6 for a, b in zip(d, d[1:]))


def test_turns_outside_zone_and_only_level_photos_count(spiral):
    assert spiral.metrics["turn_in_zone_m"] == 0.0
    ph = S.photos(spiral)
    assert np.all(np.abs(ph["roll"][ph["useful"]]) <= PARAMS.max_useful_bank_deg)
    assert np.any(~ph["useful"])                          # w zakrętach są kadry ukośne - nie liczą się


def test_tight_lane_jumps_get_loop_turns(spiral):
    for c in spiral.conns:
        if c["lateral_m"] < 2 * PARAMS.radius_m - 1e-6:
            assert c["turning_deg"] > 200                 # łza/omega zamiast zwykłego zawrotu
        assert c["length_m"] >= math.pi * PARAMS.radius_m - 1e-6


def test_waypoints_file_format(tmp_path, spiral):
    f = tmp_path / "m.waypoints"
    home = (LAT0, LON0, 90.0)
    S.export_waypoints(spiral, f, home, {"takeoff": True, "camera_trigger": True, "turn_wp_spacing_m": 25.0})
    lines = f.read_text().splitlines()
    assert lines[0] == "QGC WPL 110"
    rows = [l.split("\t") for l in lines[1:]]
    assert all(len(r) == 12 for r in rows)
    assert [int(r[0]) for r in rows] == list(range(len(rows)))
    assert rows[0][1] == "1" and rows[0][2] == "0" and rows[0][3] == "16"       # home, ramka absolutna
    assert float(rows[0][8]) == pytest.approx(LAT0) and float(rows[0][10]) == pytest.approx(90.0)
    assert rows[1][3] == "22"                                                    # NAV_TAKEOFF
    nav = [r for r in rows[1:] if r[3] == "16"]
    assert len(nav) >= 2 * len(spiral.legs)
    for r in rows[1:]:
        assert r[1] == "0" and r[2] == "3" and r[11] == "1"                    # ramka względna do home
    for r in nav:
        assert float(r[10]) == pytest.approx(50.0)
        n, e = FRAME.to_ne(float(r[8]), float(r[9]))
        assert math.hypot(float(n), float(e)) < 400
    trig = [r for r in rows if r[3] == "206"]
    assert float(trig[0][4]) == pytest.approx(14.4) and float(trig[-1][4]) == 0.0
    # pierwszy punkt nawigacyjny = początek pasa 0 (oś przez środek strefy)
    (la,), (lo,) = spiral.latlon([spiral.legs[0]["start"][0]], [spiral.legs[0]["start"][1]])
    assert float(nav[0][8]) == pytest.approx(la, abs=1e-7) and float(nav[0][9]) == pytest.approx(lo, abs=1e-7)


def test_any_zone_corners_without_code_changes():
    for L, W, h in ((300, 60, 10.0), (150, 140, 135.0), (90, 40, 250.0)):
        r = S.plan_route(S.Zone(rect_zone(L, W, h)), PARAMS, "spiral")
        S.evaluate(r)
        assert r.metrics["coverage_pct"] >= 99.0 and r.legs[0]["y"] == 0.0
