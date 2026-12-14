"""Testy przelotu zrzutowego: oba zrzuty na jednej prostej, w jednym przelocie (src.drop_planner.plan)."""
import math

import numpy as np
import pytest

from src import ballistics as B
from src import drop_planner as DP

CFG = {"speed_ms": 14.0, "agl_m": 50.0, "straight_min_m": 50.0, "straight_after_m": 30.0, "bank_max_deg": 30.0,
       "min_release_interval_s": 1.0, "approach_headings_step_deg": 15.0, "speed_min_ms": 12.0, "speed_max_ms": 20.0}
FLAT = lambda n, e: 90.0                                   # noqa: E731
TG = {"mannequin": (40.0, 80.0), "tent": (-20.0, 170.0)}


def dist_to_line(p, a, u):
    v = np.asarray(p, float) - np.asarray(a, float)
    return abs(u[0] * v[1] - u[1] * v[0])


def pass_pts(plan):
    D = [np.array([d["release_n"], d["release_e"]]) for d in plan["drops"]]
    T = [np.array([d["target_n"], d["target_e"]]) for d in plan["drops"]]
    h = math.radians(plan["course_deg"])
    return D, T, np.array([math.cos(h), math.sin(h)])


def test_collinear_without_wind():
    plan = DP.plan(TG, (0.0, -150.0), 90.0, B.Payload(), CFG, FLAT)
    D, T, u = pass_pts(plan)
    E = np.array([plan["entry_n"], plan["entry_e"]])
    X = np.array([plan["exit_n"], plan["exit_e"]])
    for p in D + T + [X]:
        assert dist_to_line(p, E, u) < 0.1
    # kurs = kierunek prostej T1 -> T2
    t1, t2 = (np.array(TG[n]) for n in plan["order"])
    assert plan["course_deg"] == pytest.approx(math.degrees(math.atan2(*(t2 - t1)[::-1])) % 360, abs=1e-6)


def test_order_along_course_and_ballistic_offset():
    p = B.Payload()
    plan = DP.plan(TG, (0.0, -150.0), 90.0, p, CFG, FLAT)
    D, T, u = pass_pts(plan)
    E = np.array([plan["entry_n"], plan["entry_e"]])
    s = [float(np.dot(q - E, u)) for q in (D[0], T[0], D[1], T[1])]
    assert s[0] == pytest.approx(CFG["straight_min_m"])       # prosta przed D1
    assert s[0] < s[1] and s[0] < s[2] < s[3]                   # E -> D1 -> (T1) ... D2 -> T2
    rng = B.simulate(p, CFG["speed_ms"], CFG["agl_m"]).along_m
    for d, t in zip(D, T):                                      # D = T - s * u
        assert np.allclose(d, t - rng * u, atol=1e-6)
    assert plan["release_interval_s"] == pytest.approx((s[2] - s[0]) / CFG["speed_ms"])
    assert plan["release_interval_ok"] and plan["order_ok"]
    for d in plan["drops"]:
        assert d["impact_target_dist_m"] < 0.01


def test_wind_keeps_straight_ground_track_and_hits_targets():
    p = B.Payload(wind_ne_ms=(3.0, -2.0))
    plan = DP.plan(TG, (0.0, -150.0), 90.0, p, CFG, FLAT)
    D, T, u = pass_pts(plan)
    E = np.array([plan["entry_n"], plan["entry_e"]])
    assert dist_to_line(D[0], E, u) < 1e-6 and dist_to_line(D[1], E, u) < 1e-6   # jedna prosta przez D1, D2
    for d in plan["drops"]:
        assert d["impact_target_dist_m"] < 0.01
    # dryf boczny: oba cele w tej samej odległości od prostej (prosta || T1T2), niezerowej przy wietrze
    dev = [d["target_cross_track_m"] for d in plan["drops"]]
    assert dev[0] == pytest.approx(dev[1], abs=1e-6) and abs(dev[0]) > 0.05
    assert abs(plan["crab_deg"]) > 1.0                           # samolot leci z kątem znoszenia


def test_direction_chosen_by_shortest_route_from_search_end():
    tg = {"mannequin": (0.0, 0.0), "tent": (0.0, 100.0)}
    # koniec przeszukiwania na wschód od celów, lot na zachód -> najpierw namiot (wschodni), kurs 270
    plan = DP.plan(tg, (0.0, 400.0), 270.0, B.Payload(), CFG, FLAT)
    assert plan["order"] == ["tent", "mannequin"] and plan["course_deg"] == pytest.approx(270.0)
    assert plan["maneuver"].startswith("prosto")
    # odwrotnie: na zachód od celów, lot na wschód
    plan = DP.plan(tg, (0.0, -300.0), 90.0, B.Payload(), CFG, FLAT)
    assert plan["order"] == ["mannequin", "tent"] and plan["course_deg"] == pytest.approx(90.0)
    assert len(plan["alternatives"]) == 2


def test_forced_order_overrides_shortest_route():
    """orders: wywołujący (Etap 2) wymusza kierunek przelotu - plan tylko dla tej kolejności."""
    tg = {"mannequin": (0.0, 0.0), "tent": (0.0, 100.0)}
    free = DP.plan(tg, (0.0, 400.0), 270.0, B.Payload(), CFG, FLAT)
    assert free["order"] == ["tent", "mannequin"]
    forced = DP.plan(tg, (0.0, 400.0), 270.0, B.Payload(), CFG, FLAT, orders=[("mannequin", "tent")])
    assert forced["order"] == ["mannequin", "tent"] and forced["course_deg"] == pytest.approx(90.0)
    assert len(forced["alternatives"]) == 1 and forced["length_m"] > free["length_m"]
    for d in forced["drops"]:
        assert d["impact_target_dist_m"] < 0.01
    with pytest.raises(ValueError):
        DP.plan(tg, (0.0, 400.0), 270.0, B.Payload(), CFG, FLAT, orders=[("tent", "tent")])


def test_turn_speed_and_straight_fn():
    """Etap 2 przy wietrze: promień dojścia z turn_speed_ms, prosta przed D1 zależna od kursu; domyślnie bez zmian."""
    tg = {"mannequin": (0.0, 0.0), "tent": (0.0, 100.0)}
    base = DP.plan(tg, (0.0, 400.0), 0.0, B.Payload(), CFG, FLAT)
    assert base["turn_radius_m"] == pytest.approx(DP.turn_radius(CFG["speed_ms"], CFG["bank_max_deg"]))
    assert base["straight_before_m"] == CFG["straight_min_m"]
    p = DP.plan(tg, (0.0, 400.0), 0.0, B.Payload(), dict(CFG, turn_speed_ms=21.0), FLAT,
                straight_fn=lambda psi: 250.0 if psi > 180 else 5000.0)
    assert p["turn_radius_m"] == pytest.approx(DP.turn_radius(21.0, CFG["bank_max_deg"]))
    assert p["course_deg"] == pytest.approx(270.0) and p["straight_before_m"] == 250.0
    assert p["drops"][0]["dist_from_entry_m"] == pytest.approx(250.0)


def test_targets_too_close_along_course_reported():
    tg = {"mannequin": (0.0, 0.0), "tent": (0.0, 10.0)}           # 10 m przy 14 m/s = 0,71 s < 1 s
    plan = DP.plan(tg, (0.0, -300.0), 90.0, B.Payload(), CFG, FLAT)
    assert plan["release_interval_s"] == pytest.approx(10.0 / 14.0)
    assert not plan["release_interval_ok"]


def test_one_target_detected_uses_fallback_for_other():
    fb = {"mannequin": (10.0, -60.0), "tent": (-15.0, 90.0)}
    tg, used = DP.targets_with_fallback({"mannequin": (30.0, 20.0)}, fb)
    assert tg == {"mannequin": (30.0, 20.0), "tent": (-15.0, 90.0)} and used == {"mannequin": False, "tent": True}
    plan = DP.plan(tg, (0.0, -200.0), 90.0, B.Payload(), CFG, FLAT)
    D, T, u = pass_pts(plan)
    E = np.array([plan["entry_n"], plan["entry_e"]])
    assert {d["target"] for d in plan["drops"]} == {"mannequin", "tent"}
    for q in D + T:
        assert dist_to_line(q, E, u) < 0.1                        # prosta przez cel i punkt zapasowy


def test_no_targets_detected_uses_two_fallbacks():
    fb = {"mannequin": (10.0, -60.0), "tent": (-15.0, 90.0)}
    tg, used = DP.targets_with_fallback({}, fb)
    assert tg == fb and all(used.values())
    plan = DP.plan(tg, (0.0, -200.0), 90.0, B.Payload(), CFG, FLAT)
    D, T, u = pass_pts(plan)
    E = np.array([plan["entry_n"], plan["entry_e"]])
    for q in D + T:
        assert dist_to_line(q, E, u) < 0.1
    assert plan["release_interval_ok"]


def test_single_drop_point_plan():
    plan = DP.plan({"tent": (50.0, 50.0)}, (0.0, -200.0), 90.0, B.Payload(), CFG, FLAT)
    assert len(plan["drops"]) == 1 and plan["drops"][0]["impact_target_dist_m"] < 0.01
    assert math.isnan(plan["release_interval_s"])
