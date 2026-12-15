"""Budowa misji (bez SITL): kolejność komend, zwolnienia, lądowanie, wysokości, format .waypoints, podmiana ogona."""
import copy

import numpy as np
import pytest

from etap2.geometry import along_cross, wrap180
from etap2.mission_builder import (DO_CHANGE_SPEED, DO_LAND_START, DO_SET_CAM_TRIGG_DIST, DO_SET_SERVO, NAV_LAND,
                                   NAV_TAKEOFF, NAV_WAYPOINT, MissionBuilder, PlanError, same_prefix)
from etap2.tests.fixtures import SlopeTerrain, cfg_for_tests, flat_terrain, make_input
from etap2.world import build_world

PHASE_ORDER = ["home", "takeoff", "climb", "transit", "search", "drop_approach", "drop_pass", "return", "landing"]


@pytest.fixture(scope="module")
def built():
    cfg = cfg_for_tests()
    # teren nachylony 1 m / 100 m na wschód: korekta wysokości względnej musi utrzymać 50 m AGL
    w = build_world(cfg, make_input(), terrain=SlopeTerrain(90.0, 0.0, 0.01))
    b = MissionBuilder(w)
    v1 = b.build(1, "fallback")
    v2 = b.replace_tail(v1, 2)
    return cfg, w, b, v1, v2


def test_phase_order_and_takeoff(built):
    cfg, w, b, v1, _ = built
    it = v1.items
    assert it[0].frame == 0 and it[0].phase == "home"
    assert it[1].command == NAV_TAKEOFF and it[1].alt == cfg["takeoff"]["alt_m"]
    ph = [PHASE_ORDER.index(x.phase) for x in it]
    assert ph == sorted(ph), "fazy misji w złej kolejności"
    # punkt wznoszenia na przedłużeniu osi pasa, w kierunku startu
    psi = v1.info["prefix"]["takeoff"]["takeoff_deg"]
    a, c = along_cross((it[2].n, it[2].e), w.home_ne, psi)
    assert a == pytest.approx(cfg["takeoff"]["climb_point_dist_m"], abs=0.1) and abs(c) < 0.1
    assert min(abs(wrap180(psi - h)) for h in w.runway.headings()) < 1e-6


def test_camera_trigger_around_search(built):
    _, _, _, v1, _ = built
    s = v1.seqs("search")
    cam = [i for i in s if v1.items[i].command == DO_SET_CAM_TRIGG_DIST]
    nav = [i for i in s if v1.items[i].command == NAV_WAYPOINT]
    assert len(cam) == 2 and cam[0] == nav[0] + 1 and v1.items[cam[0]].p1 > 0
    assert cam[1] == nav[-1] + 1 and v1.items[cam[1]].p1 == 0
    assert v1.prefix_len == cam[1] + 1                            # prefiks kończy się wyłączeniem kamery


@pytest.mark.parametrize("ver", [0, 1])
def test_servo_right_after_release_points(built, ver):
    cfg, w, b, *ms = built
    m = ms[ver]
    rel = m.info["releases"]
    assert len(rel) == 2
    for k, r in enumerate(rel):
        D, S = m.items[r["seq_D"]], m.items[r["seq_servo"]]
        assert D.command == NAV_WAYPOINT and S.command == DO_SET_SERVO and r["seq_servo"] == r["seq_D"] + 1
        assert D.p2 == cfg["drop"]["accept_radius_m"] and D.p2 <= 1, "mały promień akceptacji D1/D2 (param2)"
        assert S.p1 == cfg["drop"]["payload_servos"][k] and S.p2 == cfg["drop"]["servo_release_pwm"]
    # E, D1, D2, X na jednej prostej o kursie przelotu zrzutowego
    psi = m.info["drop"]["course_deg"]
    E, spd = m.items[rel[0]["seq_D"] - 2], m.items[rel[0]["seq_D"] - 1]
    assert spd.command == DO_CHANGE_SPEED and spd.p2 == pytest.approx(m.info["drop"]["airspeed_ms"], abs=0.01)   # zadawana w E
    X = m.items[rel[1]["seq_servo"] + 1]
    assert E.role.startswith("E:") and X.role.startswith("X:")
    for it in (m.items[rel[0]["seq_D"]], m.items[rel[1]["seq_D"]], X):
        a, c = along_cross((it.n, it.e), (E.n, E.e), psi)
        assert a > 0 and abs(c) < 0.01
    assert all(m.items[i].command == NAV_WAYPOINT for i in (rel[0]["seq_D"] - 2, rel[1]["seq_servo"] + 1))
    # dojście do prostej zrzutowej prędkością przelotową: zmiana prędkości dopiero w E
    assert not any(it.command == DO_CHANGE_SPEED for it in m.items[m.prefix_len:rel[0]["seq_D"] - 1])


@pytest.mark.parametrize("ver", [0, 1])
def test_landing_sequence(built, ver):
    cfg, w, b, *ms = built
    m = ms[ver]
    it = m.items
    assert it[-1].command == NAV_LAND
    ls = [i for i, x in enumerate(it) if x.command == DO_LAND_START]
    assert len(ls) == 1 and ls[0] < len(it) - 1
    assert all(x.phase == "landing" for x in it[ls[0]:])
    T = np.array([it[-1].n, it[-1].e])
    psi = m.info["landing"]["heading_deg"]
    assert w.runway.contains(T)
    _, c = along_cross(T, w.runway.center, psi)
    assert abs(c) < 0.01                                          # przyziemienie na osi pasa
    for x in it[ls[0] + 1:-1]:                                    # A1, A2 na przedłużeniu osi, przed progiem
        a, c = along_cross((x.n, x.e), w.runway.center, psi)
        assert abs(c) < 0.01 and a < w.runway.along(w.runway.threshold(psi), psi)
    assert m.info["landing"]["margin_m"] >= cfg["landing"]["end_margin_m"]


def test_agl_50_over_zone_and_targets(built):
    cfg, w, b, v1, v2 = built
    for m in (v1, v2):
        nav = [x for x in m.items if x.is_nav and x.phase in ("climb", "transit", "search")]
        thr = cfg["terrain"]["correction_threshold_m"]          # korekta dopiero powyżej progu (założenie: > 1 m)
        assert all(abs(x.agl - 50.0) <= thr + 0.02 for x in nav), "50 m AGL na przelocie i przeszukiwaniu"
        assert all(abs(x.agl - 50.0) < 0.02 for x in nav if x.alt_corr), "po korekcie dokładnie 50 m AGL"
        assert any(abs(x.alt_corr) > 1.0 for x in nav), "teren nachylony: korekta wysokości musi wystąpić"
        for r in m.info["releases"]:
            assert r["alt_agl_m"] == pytest.approx(50.0, abs=1.5)  # AGL nad celem (wspólna wysokość MSL przelotu)
        drops = [m.items[r["seq_D"]] for r in m.info["releases"]]
        assert drops[0].alt == drops[1].alt                       # przelot zrzutowy na stałej wysokości


def test_waypoints_format(built, tmp_path):
    _, _, _, v1, _ = built
    p = v1.save(tmp_path)
    lines = p["waypoints"].read_text().strip().split("\n")
    assert lines[0] == "QGC WPL 110" and len(lines) == len(v1.items) + 1
    for i, ln in enumerate(lines[1:]):
        f = ln.split("\t")
        assert len(f) == 12 and int(f[0]) == i and int(f[3]) == v1.items[i].command
        assert float(f[8]) == pytest.approx(v1.items[i].lat, abs=1e-8) and float(f[10]) == pytest.approx(v1.items[i].alt, abs=1e-6)
    assert "| nr | komenda |" in p["md"].read_text()


def test_tail_replacement_keeps_prefix(built):
    _, w, b, v1, v2 = built
    assert same_prefix(v1, v2) and v1.prefix_len == v2.prefix_len
    assert v1.info["targets_source"] == {"mannequin": "punkt zapasowy", "tent": "punkt zapasowy"}
    assert set(v2.info["targets_source"].values()) == {"cel z mission_input.yaml"}
    t1 = {r["target"]: (r["target_n"], r["target_e"]) for r in v2.info["releases"]}
    for k, v in t1.items():
        assert np.allclose(v, w.targets_ne[k], atol=1e-6)
    # zmieniony prefiks => odmowa podmiany
    v3 = copy.deepcopy(v2)
    v3.items[5].lat += 1e-5
    assert not same_prefix(v1, v3)


def test_tail_partial_detection_uses_fallback(built):
    _, w, b, v1, _ = built
    m = b.replace_tail(v1, 3, detected={"tent": w.targets_ne["tent"]})
    assert m.info["targets_source"]["mannequin"] == "punkt zapasowy"
    assert m.info["targets_source"]["tent"] == "cel z mission_input.yaml"


def test_both_takeoff_directions():
    cfg = cfg_for_tests()
    picks = set()
    for off in ((-450.0, -350.0), (450.0, 350.0)):          # pas po przeciwnych stronach strefy
        w = build_world(cfg, make_input(runway_offset_ne=off, runway_heading=95.0), terrain=flat_terrain())
        ch = MissionBuilder(w).choose_takeoff_and_search()
        picks.add(round(ch["takeoff_deg"], 3))
    assert len(picks) == 2, "zwrot startu musi zależeć od położenia strefy względem pasa"


def test_wind_forces_takeoff_into_wind():
    cfg = cfg_for_tests()
    w = build_world(cfg, make_input(runway_offset_ne=(-450.0, -350.0)), terrain=flat_terrain())
    geo = MissionBuilder(w).choose_takeoff_and_search()["takeoff_deg"]
    cfg2 = copy.deepcopy(cfg)
    cfg2["wind"].update(speed_ms=6.0, from_deg=(geo + 180) % 360)         # wiatr w plecy przy wyborze geometrycznym
    w2 = build_world(cfg2, make_input(runway_offset_ne=(-450.0, -350.0)), terrain=flat_terrain())
    ch = MissionBuilder(w2).choose_takeoff_and_search()
    assert abs(wrap180(ch["takeoff_deg"] - (geo + 180))) < 1e-6 and ch["headwind_ms"] > 0


def test_short_runway_reported():
    cfg = cfg_for_tests()
    L = cfg["landing"]                                         # pas krótszy o 5 m od potrzebnego
    need = L["touchdown_from_threshold_m"] + L["rollout_m"] + L["end_margin_m"]
    w = build_world(cfg, make_input(length=need - 5.0, width=20.0), terrain=flat_terrain())
    with pytest.raises(PlanError, match="PAS ZA KRÓTKI"):
        MissionBuilder(w).build(1)


def test_circuit_mission(built):
    cfg, w, b, v1, _ = built
    m = b.build_circuit(1)
    it = m.items
    assert it[1].command == NAV_TAKEOFF and it[2].phase == "climb"
    assert [x.command for x in it[-4:]] == [DO_LAND_START, NAV_WAYPOINT, NAV_WAYPOINT, NAV_LAND]
    for a, c in zip(it[-4:], v1.items[-4:]):                      # ta sama sekwencja lądowania co misja
        assert (a.command, a.lat, a.lon, a.alt) == (c.command, c.lat, c.lon, c.alt)
    ph = [PHASE_ORDER.index(x.phase) for x in it]
    assert ph == sorted(ph) and "search" not in m.phase_ranges()
    # odcinek równoległy po stronie strefy
    P1 = np.array(m.info["circuit"]["P1_ne"])
    zc = np.mean(w.zone_ne, axis=0)
    psi = m.info["landing"]["heading_deg"]
    assert np.sign(along_cross(P1, w.runway.center, psi)[1]) == np.sign(along_cross(zc, w.runway.center, psi)[1])


def test_start_where_stopped_forced_heading():
    """Kolejny lot na tym samym SITL: start z miejsca postoju na pasie, kurs startu = kurs samolotu."""
    from etap2.geometry import unit
    cfg = cfg_for_tests()
    inp = make_input()
    w0 = build_world(cfg, inp, terrain=SlopeTerrain(90.0, 0.0, 0.01))
    h0, h1 = w0.runway.headings()
    stop = w0.runway.center + 150.0 * unit(h1)                    # 150 m od środka, w stronę progu dla kursu h0
    w = build_world(cfg, inp, terrain=SlopeTerrain(90.0, 0.0, 0.01), start_ne=stop)
    assert np.allclose(w.home_ne, stop) and w.home[2] == pytest.approx(w.ground(*stop))
    b = MissionBuilder(w)
    b.force_takeoff_deg = h0
    m = b.build(1, "fallback")
    assert m.info["prefix"]["takeoff"]["takeoff_deg"] == pytest.approx(h0)
    a, c = along_cross((m.items[2].n, m.items[2].e), stop, h0)     # punkt wznoszenia przed samolotem, na osi
    assert a == pytest.approx(cfg["takeoff"]["climb_point_dist_m"], abs=0.1) and abs(c) < 0.1
    nav = [x for x in m.items if x.is_nav and x.phase == "search"]
    assert all(abs(x.agl - 50.0) <= cfg["terrain"]["correction_threshold_m"] + 0.02 for x in nav)
