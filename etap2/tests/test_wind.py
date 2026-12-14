"""Wiatr (pkt 4 poprawek): konwencje, szacunek autopilota (WindEstimator), wiatr SITL, prędkość przelotu zrzutowego
w zakresie platformy (ArduPlane ignoruje DO_CHANGE_SPEED spoza AIRSPEED_MIN..MAX), wybór kierunku przelotu, obniżenie
prędkości i drugi przelot przy bliskich celach, lądowanie z wiatrem, kadry pokrycia obracane wg odchylenia, punkt
uderzenia przy wietrze oszacowanym i rzeczywistym."""
import copy
import math
from types import SimpleNamespace

import numpy as np
import pytest

from etap2 import coverage_diag as cd
from etap2 import wind as W
from etap2.e1 import sp
from etap2.geometry import along_cross, unit, wrap180
from etap2.mission_builder import DO_SET_SERVO, NAV_WAYPOINT, MissionBuilder, ground_speed_for_airspeed
from etap2.report import leg_time_factor
from etap2.tests.fixtures import ZONE, cfg_for_tests, flat_terrain, make_input
from etap2.tests.test_coverage import _synthetic_track
from etap2.tests.test_runtime import _fly_over
from etap2.world import build_world

CFG = cfg_for_tests()
CALM = W.Wind(0.0, 0.0, "test")


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def feed(est, clk, rows):
    for t, speed, frm in rows:
        clk.t = t
        est.observe(SimpleNamespace(speed=speed, direction=frm), "WIND")


@pytest.fixture(scope="module")
def world():
    return build_world(CFG, make_input(), terrain=flat_terrain())


def drop_for(w, wind, targets=None):
    b = MissionBuilder(w)
    _, pinfo = b.build_prefix()
    tg = targets if targets is not None else dict(w.targets_ne)
    return b.plan_drop(tg, pinfo["search"]["end_ne"], pinfo["search"]["end_heading_deg"], wind)


def close_targets(w, dist):
    t1 = np.asarray(w.targets_ne["mannequin"], float)
    return {"mannequin": t1, "tent": t1 + dist * unit(80.0)}


# ------------------------------------------------------------------------------------------------ konwencje, szacunek
def test_conventions():
    assert W.wind_ne(5.0, 0.0) == pytest.approx((-5.0, 0.0), abs=1e-12)        # z północy => powietrze na południe
    for frm in (0.0, 11.5, 101.5, 236.5, 359.0):
        s, f = W.from_ne(*W.wind_ne(3.0, frm))
        assert s == pytest.approx(3.0) and abs(wrap180(f - frm)) < 1e-9
    w = W.Wind(4.0, 101.5, "t")
    assert w.headwind(101.5) == pytest.approx(4.0)
    assert w.components(101.5) == pytest.approx((-4.0, 0.0), abs=1e-9)          # wzdłuż < 0 = czołowy
    assert w.components(281.5) == pytest.approx((4.0, 0.0), abs=1e-9)           # w plecy
    along, cross = W.Wind(4.0, 191.5, "t").components(101.5)                     # z prawej burty => wieje w lewo
    assert along == pytest.approx(0.0, abs=1e-9) and cross == pytest.approx(-4.0)


def test_estimator_window_and_reliability():
    fb = W.config_wind(CFG)
    clk, est = Clock(), W.WindEstimator(CFG, Clock())
    est.clock = clk
    feed(est, clk, [(100.0 + i, 4.0, 190.0) for i in range(10)])
    d = est.decide(clk.t, 100.0, fb)                                             # za mało próbek
    assert not d.detail["reliable"] and "niedostępny" in d.source and d.speed_ms == fb.speed_ms
    rng = np.random.default_rng(1)
    feed(est, clk, [(110.0 + i, 4.0 + rng.normal(0, 0.1), 190.0 + rng.normal(0, 2.0)) for i in range(60)])
    d = est.decide(clk.t, 100.0, fb)
    assert d.detail["reliable"] and d.speed_ms == pytest.approx(4.0, abs=0.1) and abs(wrap180(d.from_deg - 190)) < 2
    assert d.detail["estimate"]["n"] <= CFG["wind_estimate"]["avg_window_s"] + 1          # tylko ostatnie okno
    # rozrzut > max_rms_ms (wiatr skacze między północą i południem) => niewiarygodny => config
    clk2 = Clock()
    est2 = W.WindEstimator(CFG, clk2)
    feed(est2, clk2, [(float(i), 3.0, 0.0 if i % 2 else 180.0) for i in range(60)])
    d2 = est2.decide(clk2.t, None, fb)
    assert not d2.detail["reliable"] and "niewiarygodny" in d2.source and d2.speed_ms == fb.speed_ms
    # słaby wiatr < min_valid_ms => 0
    clk3 = Clock()
    est3 = W.WindEstimator(CFG, clk3)
    feed(est3, clk3, [(float(i), 0.05, 30.0) for i in range(60)])
    d3 = est3.decide(clk3.t, None, fb)
    assert d3.detail["reliable"] and d3.speed_ms == 0.0
    # okno od początku przeszukiwania: próbki wcześniejsze (wznoszenie, przelot) pominięte
    clk4 = Clock()
    est4 = W.WindEstimator(CFG, clk4)
    feed(est4, clk4, [(float(i), 8.0, 90.0) for i in range(40)] + [(40.0 + i, 4.0, 270.0) for i in range(40)])
    d4 = est4.decide(clk4.t, 40.0, fb)
    assert d4.speed_ms == pytest.approx(4.0) and d4.from_deg == pytest.approx(270.0)


def test_sitl_wind_profile_and_config():
    assert W.profile_factor({"SIM_WIND_T": 1, "SIM_WIND_SPD": 5.0}, 50.0) == 1.0
    assert W.profile_factor({"SIM_WIND_T": 0, "SIM_WIND_T_ALT": 60.0, "SIM_WIND_SPD": 5.0}, 50.0) == \
        pytest.approx(math.sqrt(50 / 60))
    tw = W.sitl_true_wind({"SIM_WIND_SPD": 4.0, "SIM_WIND_DIR": 191.5, "SIM_WIND_T": 1}, 50.0)
    assert (tw.speed_ms, tw.from_deg) == (4.0, 191.5)
    c = copy.deepcopy(CFG)
    c["wind"].update(speed_ms=2.0, from_deg=45.0)
    c["sitl"]["wind"].update(speed_ms=None, from_deg=None, turbulence=0.0)                     # null => sekcja wind
    assert W.sitl_wind_cfg(c) == {"speed_ms": 2.0, "from_deg": 45.0, "turbulence": 0.0, "hold_until_arm": True,
                                  "settle_s": 4.0}
    c["sitl"]["wind"] = {"speed_ms": 4.0, "from_deg": 191.5, "turbulence": 0.5}                # bez trzymania na pasie
    assert W.sitl_wind_cfg(c) == {"speed_ms": 4.0, "from_deg": 191.5, "turbulence": 0.5, "hold_until_arm": False,
                                  "settle_s": 0.0}


def test_ground_speed_for_airspeed_and_leg_time_factor():
    w = W.wind_ne(4.0, 90.0)                                                    # wiatr ze wschodu
    assert ground_speed_for_airspeed(14.0, 90.0, w) == pytest.approx(10.0)       # pod wiatr
    assert ground_speed_for_airspeed(14.0, 270.0, w) == pytest.approx(18.0)      # z wiatrem
    assert ground_speed_for_airspeed(14.0, 0.0, w) == pytest.approx(math.sqrt(14 ** 2 - 16))
    assert ground_speed_for_airspeed(3.0, 0.0, w) is None                        # boczny > prędkość względem powietrza
    assert leg_time_factor(14.0, 4.0, 90.0, 90.0) == pytest.approx(1 / (1 - (4 / 14) ** 2))
    assert leg_time_factor(14.0, 4.0, 0.0, 90.0) == pytest.approx(1 / math.sqrt(1 - (4 / 14) ** 2))
    assert leg_time_factor(14.0, 0.0, 0.0, 90.0) == pytest.approx(1.0)


# ------------------------------------------------------------------------------------------- przelot zrzutowy z wiatrem
def test_tailwind_reverses_drop_direction(world):
    p0 = drop_for(world, CALM)
    psi0, V0 = p0["course_deg"], CFG["drop"]["speed_ms"]
    p = drop_for(world, W.Wind(4.0, (psi0 + 180) % 360, "t"))                   # 4 m/s w plecy na kursie bez wiatru
    assert abs(wrap180(p["course_deg"] - psi0 - 180)) < 1.0                     # przelot w drugą stronę, pod wiatr
    assert p["speed_ms"] == V0 and not p["speed_changed"] and p["passes"] == 1
    assert p["airspeed_ms"] == pytest.approx(V0 + 4.0, abs=0.05)
    bad = [c for c in p["candidates"] if list(c["order"]) == list(p0["order"])][0]
    assert bad["feasible"] and bad["airspeed_nominal_ms"] == pytest.approx(V0 - 4.0, abs=0.05)
    assert bad["V"] > V0 and bad["airspeed_ms"] >= CFG["drop"]["speed_min_ms"] - 1e-6
    assert "odrzucone" in p["decision"] and "względem powietrza" in p["decision"]


def test_strong_wind_speed_adjusted_to_airspeed_limit(world):
    p0 = drop_for(world, CALM)
    psi0 = p0["course_deg"]
    p = drop_for(world, W.Wind(7.0, psi0, "t"))      # 7 m/s wzdłuż prostej: pod wiatr 21 > 20, z wiatrem 7 < 12 m/s
    hi = CFG["drop"]["speed_max_ms"]
    assert abs(wrap180(p["course_deg"] - psi0)) < 1.0                            # mniejsza zmiana: pod wiatr
    assert p["speed_changed"] and p["speed_ms"] == pytest.approx(hi - 7.0)
    assert p["airspeed_ms"] <= hi + 1e-6
    for d in p["drops"]:
        assert d["impact_target_dist_m"] < 0.05                                 # model trafia przy nowej prędkości


def test_crosswind_crab_and_payload_drift(world):
    p0 = drop_for(world, CALM)
    psi0 = p0["course_deg"]
    p = drop_for(world, W.Wind(4.0, (psi0 + 90) % 360, "t"))                    # z prawej burty
    assert p["speed_ms"] == CFG["drop"]["speed_ms"] and p["airspeed_ms"] == pytest.approx(math.hypot(14, 4), abs=0.01)
    assert p["crab_deg"] == pytest.approx(math.degrees(math.atan2(4, 14)), abs=0.1)   # nos w prawo, pod wiatr
    assert p["wind_cross_ms"] == pytest.approx(-4.0, abs=1e-6)
    for d in p["drops"]:
        assert d["impact_target_dist_m"] < 0.05


def test_close_targets_lower_speed(world):
    dist, dt = 13.04, CFG["drop"]["min_release_interval_s"]
    p = drop_for(world, CALM, close_targets(world, dist))
    assert p["passes"] == 1 and p["speed_changed"]
    assert p["speed_ms"] == pytest.approx(math.floor(dist / dt * 10) / 10)      # 13,0 m/s
    assert p["release_interval_s"] >= dt and "obniżenie prędkości" in p["decision"]
    assert p["airspeed_ms"] >= CFG["drop"]["speed_min_ms"] - 1e-6


def test_very_close_targets_second_pass(world):
    p = drop_for(world, CALM, close_targets(world, 8.0))
    assert p["passes"] == 2 and "DWA PRZELOTY" in p["decision"] and p["speed_ms"] == CFG["drop"]["speed_ms"]
    assert p["release_interval_single_pass_s"] == pytest.approx(8.0 / 14.0, abs=0.01)
    assert p["release_interval_s"] > 10.0 and p["second_pass"]["loop_m"] > 2 * math.pi * 30


def test_second_pass_mission_items(world):
    b = MissionBuilder(world)
    v1 = b.build(1, "fallback")
    v2 = b.replace_tail(v1, 2, wind=CALM, detected=close_targets(world, 8.0))
    d, rel = v2.info["drop"], v2.info["releases"]
    assert d["passes"] == 2
    s1, s2 = rel[0]["seq_servo"], rel[1]["seq_servo"]
    assert v2.items[s1].command == DO_SET_SERVO and v2.items[s2].command == DO_SET_SERVO
    between = v2.items[s1 + 1:rel[1]["seq_D"]]
    assert between[0].role.startswith("X1") and between[-1].role.startswith("E2") and len(between) > 4
    assert all(it.command == NAV_WAYPOINT for it in between)
    D1 = (rel[0]["wp_n"], rel[0]["wp_e"])
    for it in (between[0], between[-1]):                                        # X1 i E2 na prostej zrzutowej
        assert abs(along_cross((it.n, it.e), D1, d["course_deg"])[1]) < 0.5
    seqs = v2.info["drop_straight_seqs"]
    assert {rel[0]["seq_D"], rel[1]["seq_D"], s1 + 1} <= set(seqs)


def test_landing_into_estimated_wind(world):
    b = MissionBuilder(world)
    v1 = b.build(1, "fallback")
    psi_geo = v1.info["landing"]["heading_deg"]                                  # bez wiatru: krótszy dolot
    other = [o["heading_deg"] for o in v1.info["landing"]["options"] if abs(wrap180(o["heading_deg"] - psi_geo)) > 90][0]
    thr = CFG["wind"]["prefer_headwind_above_ms"]
    v2 = b.replace_tail(v1, 2, wind=W.Wind(thr + 2.0, other, "autopilot WIND"))
    assert abs(wrap180(v2.info["landing"]["heading_deg"] - other)) < 1e-6 and "pod wiatr" in v2.info["landing"]["reason"]
    v2b = b.replace_tail(v1, 2, wind=W.Wind(thr - 1.0, other, "autopilot WIND"))   # poniżej progu: geometria
    assert abs(wrap180(v2b.info["landing"]["heading_deg"] - psi_geo)) < 1e-6


def test_turn_radius_and_straights_from_wind(world):
    """platform.plan_wind_turns: łuki dla V + w, proste poza strefą x (V+w)/V, prędkość zrzutu zadawana dopiero w E,
    prosta przed D1 dłuższa o zmianę prędkości; bez wiatru trasa bez zmian."""
    V, bank = CFG["platform"]["speed_nominal_ms"], math.tan(math.radians(CFG["platform"]["plan_bank_deg"]))
    calm, windy = MissionBuilder(world), MissionBuilder(world)
    windy.wind_pre = W.Wind(7.0, 326.5, "t")
    p0, p7 = calm.search_params(), windy.search_params()
    assert calm.R == p0.radius_m == pytest.approx(V ** 2 / (9.80665 * bank))
    assert windy.R == p7.radius_m == pytest.approx((V + 7) ** 2 / (9.80665 * bank))
    assert p0.entry_margin_m == CFG["search"]["turn_margin_entry_m"]
    assert p7.entry_margin_m == pytest.approx(1.5 * p0.entry_margin_m) and p7.exit_margin_m == pytest.approx(1.5 * p0.exit_margin_m)
    assert p7.lane_spacing_m == p0.lane_spacing_m and p7.photo_spacing_m == p0.photo_spacing_m
    d = CFG["drop"]
    psi = drop_for(world, CALM)["course_deg"]
    m0 = calm.build(2, "input", wind=CALM)
    assert m0.info["drop"]["straight_before_m"] == pytest.approx(d["straight_min_m"])
    m = calm.build(2, "input", wind=W.Wind(4.0, psi, "t"))                       # czołowy: 18 m/s względem powietrza
    dr = m.info["drop"]
    assert dr["turn_radius_m"] == pytest.approx((V + 4) ** 2 / (9.80665 * bank))
    assert dr["straight_before_m"] == pytest.approx(d["straight_min_m"] + 14 * 4 / d["speed_change_ms2"], abs=1.0)
    iD1 = m.info["releases"][0]["seq_D"]
    assert m.items[iD1 - 2].role.startswith("E:") and m.items[iD1 - 1].role.startswith("prędkość zrzutu")
    assert m.items[iD1 - 1].p2 == pytest.approx(dr["airspeed_ms"], abs=0.01)


# ------------------------------------------------------------------------------------- pokrycie i ocena zrzutu z wiatrem
def test_frames_oriented_by_yaw_with_crab():
    w = build_world(CFG, make_input(), terrain=flat_terrain())
    p, zone = MissionBuilder(w).search_params(), sp.Zone(np.array(ZONE), "auto")
    r = sp.plan_route(zone, p, "spiral")
    track, x, y, _ = _synthetic_track(r, p, 0.0)
    ph0 = cd.frames_from_track(zone, p, track)                                   # bez kolumny yaw: kierunek śladu
    assert np.abs(ph0["crab_deg"]).max() < 1e-9
    hdg = zone.heading_deg(np.arctan2(np.gradient(y), np.gradient(x)))
    track["yaw"] = (hdg + 16.0) % 360                                            # wiatr z prawej: nos 16° w prawo
    ph = cd.frames_from_track(zone, p, track)
    legs = np.abs(ph["roll"]) < 1.0
    assert np.median(ph["crab_deg"][legs]) == pytest.approx(16.0, abs=0.5)
    # gęste kadry (co 14,4 m przy 36 m wzdłuż): obrót o kąt znoszenia nie zwęża gwarantowanego pasa pokrycia
    _, _, inside, cov0, _ = cd.coverage(zone, p, ph0)
    _, _, inside, cov, _ = cd.coverage(zone, p, ph)
    assert (cov & inside).sum() >= (cov0 & inside).sum() - 0.001 * inside.sum()


def test_impact_with_true_and_estimated_wind():
    cfg = cfg_for_tests()
    w = build_world(cfg, make_input(), terrain=flat_terrain(90.0))
    b = MissionBuilder(w)
    psi = drop_for(w, CALM)["course_deg"]
    est = W.Wind(4.0, (psi + 90) % 360, "autopilot WIND")                       # boczny z prawej
    m = b.build(2, "input", wind=est)
    r = _fly_over(cfg, w, m, 0.0, true_wind=est).releases[0]                     # wiatr rzeczywisty = oszacowany
    assert r["impact_wind"].startswith("rzeczywisty")
    assert r["impact_true"]["miss_m"] == pytest.approx(r["impact_est"]["miss_m"], abs=1e-9) and r["impact_miss_m"] < 0.7
    assert r["impact_true"]["drift_cross_m"] < -0.5                              # ładunek znoszony w lewo
    tw = W.Wind(4.0, (psi + 90) % 360, "SITL")
    tw.speed_ms, tw.from_deg = W.from_ne(*(np.array(est.ne) + np.array(W.wind_ne(1.0, (psi + 180) % 360))))
    r2 = _fly_over(cfg, w, m, 0.0, true_wind=tw).releases[0]                     # rzeczywisty: +1 m/s w plecy
    assert r2["impact_miss_m"] == pytest.approx(r2["impact_true"]["miss_m"])     # kryterium: wiatr rzeczywisty
    # ten sam stan w chwili zwolnienia (prędkość nad ziemią z planu): różnica = sam dryf ładunku, mniejsza niż droga
    # powietrza w czasie spadania (1 m/s x ~3,35 s); w locie dochodzi błąd prędkości nad ziemią (~3 m na 1 m/s)
    d_along = r2["impact_true"]["along_m"] - r2["impact_est"]["along_m"]
    assert d_along == pytest.approx(r2["impact_true"]["drift_along_m"] - r2["impact_est"]["drift_along_m"], abs=1e-6)
    assert 0.2 < d_along < 1.0 * r2["fall_time_s"]
