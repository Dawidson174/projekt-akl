"""Testy jednostkowe: geometria kamery, przeliczenia współrzędnych, balistyka, Dubins, planowanie."""
import math

import numpy as np
import pytest
from pyproj import Geod

from src import ballistics as B
from src import drop_planner as DP
from src import geo as G

CAM = G.Camera()
LAT0, LON0 = 52.2388, 16.2347
FRAME = G.LocalFrame(LAT0, LON0)


class FlatTerrain:
    def __init__(self, h=0.0):
        self.h = h

    def height(self, n, e):
        return np.full_like(np.asarray(n, float), self.h)


def proj(u, v, roll=0.0, pitch=0.0, yaw=0.0, alt=50.0, mount=None, terrain=None):
    n, e, agl, ok = G.project(CAM, mount or G.Mount("rot0"), [u], [v], [roll], [pitch], [yaw], [alt],
                              [0.0], [0.0], terrain or FlatTerrain())
    return float(n[0]), float(e[0]), float(agl[0]), bool(ok[0])


# ------------------------------------------------------------------ kamera
def test_camera_intrinsics():
    assert CAM.f_px == pytest.approx(2666.67, abs=0.01)
    assert (CAM.cx, CAM.cy) == (960, 600)
    hfov = 2 * math.degrees(math.atan(960 / CAM.f_px))
    assert hfov == pytest.approx(39.6, abs=0.1)


def test_center_pixel_zero_attitude_is_below_aircraft():
    n, e, agl, ok = proj(960, 600)
    assert ok and abs(n) < 1e-9 and abs(e) < 1e-9 and agl == pytest.approx(50.0)


def test_footprint_at_50m():
    # krawędź kadru (u=1920) przy 50 m -> 50 * 960/f = 18.0 m w prawo (wschód przy yaw=0)
    n, e, _, _ = proj(1920, 600)
    assert e == pytest.approx(50 * 960 / CAM.f_px, rel=1e-9) and abs(n) < 1e-9
    # górna krawędź kadru = przód (północ)
    n, e, _, _ = proj(960, 0)
    assert n == pytest.approx(50 * 600 / CAM.f_px)


def test_pitch_10deg_shifts_forward():
    n, e, _, _ = proj(960, 600, pitch=10.0)
    assert n == pytest.approx(50 * math.tan(math.radians(10)), rel=1e-9)
    assert abs(e) < 1e-9


def test_roll_10deg_shifts_left():
    n, e, _, _ = proj(960, 600, roll=10.0)  # prawe skrzydło w dół -> oś kamery w lewo
    assert e == pytest.approx(-50 * math.tan(math.radians(10)), rel=1e-9)


def test_yaw_rotates_image_axes():
    n, e, _, _ = proj(960, 0, yaw=90.0)  # góra kadru = przód = wschód
    assert e == pytest.approx(50 * 600 / CAM.f_px) and abs(n) < 1e-9


def test_gimbal_ignores_roll_pitch():
    a = proj(1200, 300, roll=15, pitch=-20, yaw=33, mount=G.Mount("gimbal_rot0"))
    b = proj(1200, 300, roll=0, pitch=0, yaw=33, mount=G.Mount("rot0"))
    assert a[0] == pytest.approx(b[0]) and a[1] == pytest.approx(b[1])


def test_mount_offsets_cancel_attitude_bias():
    a = proj(960, 600, roll=9.0, pitch=-4.0, mount=G.Mount("rot0", roll_off=9.0, pitch_off=-4.0))
    assert abs(a[0]) < 1e-9 and abs(a[1]) < 1e-9


def test_mount_variants_are_rotations():
    for name, v in G.mount_variants().items():
        R = v["R"]
        assert np.allclose(R @ R.T, np.eye(3))
        assert R[2, 2] == pytest.approx(1.0)  # oś optyczna zawsze w dół kadłuba


def test_rotation_matrix_orthonormal():
    R = G.R_ned_body([12.0], [-7.0], [250.0])[0]
    assert np.allclose(R @ R.T, np.eye(3)) and np.linalg.det(R) == pytest.approx(1.0)


def test_terrain_height_used():
    n, e, agl, _ = proj(960, 600, pitch=10.0, alt=140.0, terrain=FlatTerrain(90.0))
    assert agl == pytest.approx(50.0) and n == pytest.approx(50 * math.tan(math.radians(10)))


# ------------------------------------------------------------------ współrzędne
def test_local_frame_roundtrip_and_distance():
    lat, lon = FRAME.to_latlon(np.array([100.0]), np.array([-250.0]))
    n, e = FRAME.to_ne(lat, lon)
    assert n[0] == pytest.approx(100.0, abs=1e-6) and e[0] == pytest.approx(-250.0, abs=1e-6)
    az, _, dist = Geod(ellps="WGS84").inv(LON0, LAT0, lon[0], lat[0])
    assert dist == pytest.approx(math.hypot(100, 250), abs=0.01)
    assert (az % 360) == pytest.approx(math.degrees(math.atan2(-250, 100)) % 360, abs=0.01)


# ------------------------------------------------------------------ balistyka
def test_vacuum_matches_parabola():
    p = B.Payload(cd=0.0, release_delay_s=0.0, dt_s=0.001)
    for V in (12, 16, 20):
        r = B.simulate(p, V, 50.0)
        t, x = B.vacuum(V, 50.0)
        assert t == pytest.approx(3.193, abs=1e-3)
        assert r.time_fall_s == pytest.approx(t, abs=1e-6)
        assert r.along_m == pytest.approx(x, abs=1e-4)


def test_release_delay_adds_distance():
    p0 = B.Payload(cd=0.0, release_delay_s=0.0)
    p1 = B.Payload(cd=0.0, release_delay_s=0.2)
    assert B.simulate(p1, 14, 50).along_m - B.simulate(p0, 14, 50).along_m == pytest.approx(2.8, abs=1e-6)


def test_drag_shortens_range_and_lengthens_fall():
    p0 = B.Payload(cd=0.0, release_delay_s=0.0)
    p1 = B.Payload(cd=1.0, release_delay_s=0.0)
    r0, r1 = B.simulate(p0, 16, 50), B.simulate(p1, 16, 50)
    assert r1.along_m < r0.along_m and r1.time_fall_s > r0.time_fall_s


def test_tailwind_increases_range_crosswind_drifts():
    p = B.Payload(release_delay_s=0.0)
    base = B.simulate(p, 14, 50, heading_deg=0)
    tail = B.simulate(B.Payload(release_delay_s=0.0, wind_ne_ms=(5.0, 0.0)), 14, 50, heading_deg=0)
    cross = B.simulate(B.Payload(release_delay_s=0.0, wind_ne_ms=(0.0, 5.0)), 14, 50, heading_deg=0)
    assert tail.along_m > base.along_m and cross.cross_m > 0.1


# ------------------------------------------------------------------ Dubins / planowanie
@pytest.mark.parametrize("seed", range(20))
def test_dubins_reaches_goal(seed):
    rng = np.random.default_rng(seed)
    q0 = (0.0, 0.0, rng.uniform(0, 2 * math.pi))
    q1 = (rng.uniform(-150, 150), rng.uniform(-150, 150), rng.uniform(0, 2 * math.pi))
    L, word, prm = DP.dubins_shortest(q0, q1, 30.0)
    pts = DP.dubins_sample(q0, word, prm, 30.0, step=0.5)
    assert math.hypot(pts[-1][0] - q1[0], pts[-1][1] - q1[1]) < 0.05
    assert L >= math.hypot(q1[0], q1[1]) - 1e-6


def test_dubins_straight_line():
    L, word, prm = DP.dubins_shortest((0, 0, 0.3), (100 * math.cos(0.3), 100 * math.sin(0.3), 0.3), 30)
    assert L == pytest.approx(100.0, abs=1e-6)


def test_turn_radius():
    assert DP.turn_radius(14, 30) == pytest.approx(14 ** 2 / (9.80665 * math.tan(math.radians(30))))


def test_planned_release_hits_target_with_wind():
    p = B.Payload(wind_ne_ms=(3.0, -2.0))
    cfg = {"speed_ms": 14.0, "agl_m": 50.0, "straight_min_m": 50.0, "bank_max_deg": 30.0,
           "approach_headings_step_deg": 15.0}
    tg = {"mannequin": (40.0, 80.0), "tent": (-60.0, 150.0)}
    plan = DP.plan(tg, (0.0, 0.0), 270.0, p, cfg, lambda n, e: 90.0)
    for d in plan["drops"]:
        assert d["impact_n"] == pytest.approx(tg[d["target"]][0], abs=1e-6)
        assert d["impact_e"] == pytest.approx(tg[d["target"]][1], abs=1e-6)
        assert d["alt_msl_m"] == pytest.approx(140.0)


# ------------------------------------------------------------------ korekta opóźnienia i kalibracja
def test_apply_latency_extrapolates_position():
    import pandas as pd
    df = pd.DataFrame({"n_raw": [0.0], "e_raw": [0.0], "alt_raw": [140.0], "vn_ms": [0.0], "ve_ms": [12.0],
                       "vd_ms": [-1.0], "latency_s": [0.2]})
    G.apply_latency(df, 1.0)
    assert df.e[0] == pytest.approx(2.4) and df.n[0] == 0 and df.alt_msl_m[0] == pytest.approx(140.2)
    G.apply_latency(df, 0.0)
    assert df.e[0] == 0 and df.alt_msl_m[0] == 140.0


def test_concentration_prefers_tight_cluster_and_ignores_outlier():
    n = np.array([0.0, 0.5, -0.3, 40.0])
    e = np.array([0.0, 0.2, 0.4, -30.0])
    s_tight, i = G.concentration_score(n, e, np.ones(4))
    s_loose, _ = G.concentration_score(n * 5, e * 5, np.ones(4))
    assert s_tight > s_loose and i in (0, 1, 2)
