"""Geometria pasa i walidacja wejścia (bez SITL)."""
import itertools
import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from etap2.geometry import Runway, point_in_polygon, quad_check, sort_corners, wrap180
from etap2.tests.fixtures import ZONE, flat_terrain, make_input, rect_ll, cfg_for_tests
from etap2.world import InputError, MissingInputError, build_world, load_input, missing_fields, validate
from etap2.e1 import LocalFrame


def _runway_ne(heading, L=400.0, W=30.0, order=(0, 1, 2, 3)):
    f = LocalFrame(52.2, 16.2)
    ll = rect_ll((52.2, 16.2), heading, L, W, f)[list(order)]
    ne = np.array([[float(v) for v in f.to_ne(p[0], p[1])] for p in ll])
    return ne


@pytest.mark.parametrize("order", list(itertools.permutations(range(4))))
def test_runway_any_corner_order(order):
    rw = Runway(_runway_ne(70.0, order=order))
    assert np.linalg.norm(rw.center) < 0.01                     # środek geometryczny = punkt odniesienia
    assert abs(wrap180(rw.axis_deg - 70.0)) < 0.01             # oś dłuższego boku
    assert rw.length_m == pytest.approx(400.0, abs=0.01)
    assert rw.width_m == pytest.approx(30.0, abs=0.01)
    assert rw.check["convex"] and rw.check["angle_dev_max_deg"] < 0.01


@pytest.mark.parametrize("heading", [0.0, 37.0, 90.0, 135.0, 179.0, 200.0, 315.0])
def test_runway_both_directions(heading):
    rw = Runway(_runway_ne(heading))
    h0, h1 = rw.headings()
    assert 0 <= h0 < 180 and h1 == pytest.approx((h0 + 180) % 360)
    assert min(abs(wrap180(h - heading)) for h in (h0, h1)) < 0.01
    for h in (h0, h1):
        thr, end = rw.threshold(h), rw.end(h)
        assert rw.along(thr, h) == pytest.approx(-200.0, abs=0.01)   # próg: wejście na pas
        assert rw.along(end, h) == pytest.approx(200.0, abs=0.01)
        assert rw.contains(rw.center) and not rw.contains(end + 5 * (end - rw.center) / 200)
    assert np.allclose(rw.threshold(h0), rw.end(h1)) and np.allclose(rw.threshold(h1), rw.end(h0))


def test_quad_check_nonconvex_and_skew():
    dart = np.array([[0, 0], [10, 50], [0, 100], [50, 50]], float)    # wklęsły (punkt wewnątrz)
    P, _ = sort_corners(dart)
    assert not quad_check(P)["convex"]
    rhomb = np.array([[0, 0], [0, 100], [30, 130], [30, 30]], float)  # równoległobok 45 deg
    q = quad_check(sort_corners(rhomb)[0])
    assert q["convex"] and q["angle_dev_max_deg"] == pytest.approx(45.0, abs=0.1)


def test_point_in_polygon():
    sq = np.array([[0, 0], [0, 10], [10, 10], [10, 0]], float)
    assert point_in_polygon((5, 5), sq) and not point_in_polygon((15, 5), sq) and not point_in_polygon((5, -1), sq)


def test_validate_ok_and_target_outside_zone_is_warning():
    cfg = cfg_for_tests()
    inp = make_input()
    w = build_world(cfg, inp, terrain=flat_terrain())
    rep = validate(w)
    assert not rep["errors"]
    inp2 = make_input(tent=(52.2350, 16.2300))                      # namiot poza strefą
    w2 = build_world(cfg, inp2, terrain=flat_terrain())
    rep2 = validate(w2)
    assert any("POZA STREFĄ" in m for m in rep2["warnings"])


def test_validate_errors():
    cfg = cfg_for_tests()
    with pytest.raises(InputError, match="za daleko"):
        validate(build_world(cfg, make_input(runway_offset_ne=(-6000.0, 0.0)), terrain=flat_terrain()))
    with pytest.raises(InputError, match="za krótki"):
        validate(build_world(cfg, make_input(length=50.0, width=20.0), terrain=flat_terrain()))
    inp = make_input()
    inp["runway"] = inp["runway"][[0, 1, 2, 3]].copy()
    inp["runway"][0] = inp["runway"][0] + (inp["runway"][2] - inp["runway"][0]) * 0.8   # wklęsły / zniekształcony
    with pytest.raises(InputError):
        validate(build_world(cfg, inp, terrain=flat_terrain()))


def test_missing_fields(tmp_path):
    raw = {"runway": [[None, None]] * 4, "search_zone": ZONE, "targets": {"mannequin": [52.2, 16.2], "tent": [None, None]},
           "fallback_targets": {"mannequin": [52.2, 16.2], "tent": None}}
    miss = missing_fields(raw)
    # cel jest opcjonalny (niewykryty => punkt zapasowy), punkt zapasowy - wymagany
    assert "runway[0]" in miss and "fallback_targets.tent" in miss and len(miss) == 5
    assert not any(m.startswith("targets.") for m in miss)
    p = tmp_path / "in.yaml"
    p.write_text(yaml.safe_dump(raw))
    with pytest.raises(MissingInputError):
        load_input(p)


def test_one_target_missing_uses_fallback(tmp_path):
    """Karta 4.1: w danych tylko jeden cel => zrzut na cel i na punkt zapasowy brakującej klasy."""
    from etap2.mission_builder import MissionBuilder
    from etap2.world import missing_targets
    raw = yaml.safe_load((Path(__file__).resolve().parents[1] / "mission_input.yaml").read_text())
    for tent in (None, [None, None], [52.2]):
        raw["targets"]["tent"] = tent
        assert missing_targets(raw) == ["tent"] and missing_fields(raw) == []
    del raw["targets"]["tent"]
    p = tmp_path / "jeden_cel.yaml"
    p.write_text(yaml.safe_dump(raw))
    inp = load_input(p)
    assert list(inp["targets"]) == ["mannequin"] and inp["missing_targets"] == ["tent"]
    w = build_world(cfg_for_tests(), inp, terrain=flat_terrain())
    assert "tent" in validate(w)["missing_targets"]
    m = MissionBuilder(w).build(2, "input")
    src = m.info["targets_source"]
    assert src == {"mannequin": "cel z mission_input.yaml", "tent": "punkt zapasowy"}
    tgt = {r["target"]: (r["target_n"], r["target_e"]) for r in m.info["releases"]}
    assert np.allclose(tgt["tent"], w.fallback_ne["tent"]) and np.allclose(tgt["mannequin"], w.targets_ne["mannequin"])


def test_home_is_runway_center_with_terrain():
    cfg = cfg_for_tests()
    inp = make_input()
    w = build_world(cfg, inp, terrain=flat_terrain(87.5))
    assert w.home[2] == pytest.approx(87.5)
    la, lo = np.array(inp["runway"]).mean(axis=0)
    assert math.hypot(*(w.ne(la, lo) - w.home_ne)) < 0.05          # prostokąt: centroid = średnia narożników
