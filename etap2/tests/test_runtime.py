"""Części przebiegu bez SITL: detektor zwolnień (sztuczne wiadomości MAVLink), failsafe baterii, porównanie misji."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from etap2.drop_monitor import DropMonitor
from etap2.failsafe import BatteryMonitor
from etap2.geometry import unit
from etap2.mavlink_link import Link
from etap2.mission_builder import MissionBuilder
from etap2.tests.fixtures import cfg_for_tests, flat_terrain, make_input
from etap2.world import build_world


class _Ev:
    def __init__(self):
        self.rows = []

    def write(self, kind, **d):
        self.rows.append((kind, d))


@pytest.fixture(scope="module")
def setup():
    cfg = cfg_for_tests()
    w = build_world(cfg, make_input(), terrain=flat_terrain(90.0))
    m = MissionBuilder(w).build(2, "input")
    return cfg, w, m


def _fly_over(cfg, w, m, t_release_offset_m=0.0, true_wind=None):
    """Lot po prostej zrzutowej z V z planu; zmiana SERVO 1 po minięciu D1 + offset [m]. true_wind: wiatr
    rzeczywisty (jak SIM_WIND_* w SITL) do oceny punktu uderzenia."""
    info = m.info
    psi, V = info["drop"]["course_deg"], info["drop"]["speed_ms"]
    r = info["releases"][0]
    D = np.array([r["release_n"], r["release_e"]])
    u = unit(psi)
    alt_msl = info["drop"]["alt_msl_m"]
    mon = DropMonitor(cfg, w, _Ev())
    mon.true_wind = true_wind
    mon.set_plan(m)
    ch = cfg["drop"]["payload_servos"]
    t_rel = 10.0 + t_release_offset_m / V
    for k in range(0, 200):                                         # 20 s, GPI 10 Hz, SERVO 25 Hz
        t = k * 0.1
        p = D + (t - 10.0) * V * u
        la, lo = w.ll(*p)
        mon.observe(SimpleNamespace(time_boot_ms=int(t * 1000), lat=int(round(la * 1e7)), lon=int(round(lo * 1e7)),
                                    alt=int(alt_msl * 1000), relative_alt=int((alt_msl - w.home_msl) * 1000),
                                    vx=int(round(V * u[0] * 100)), vy=int(round(V * u[1] * 100)), vz=0), "GLOBAL_POSITION_INT")
        mon.observe(SimpleNamespace(time_boot_ms=int(t * 1000), roll=0.0, pitch=0.0, yaw=math.radians(psi)), "ATTITUDE")
        for j in range(4):
            ts = t + j * 0.04
            if ts >= t + 0.1 - 1e-9:
                break
            pwm = cfg["drop"]["servo_release_pwm"] if ts >= t_rel else cfg["drop"]["servo_hold_pwm"]
            kw = {f"servo{i}_raw": 1500 for i in range(1, 17)}
            kw[f"servo{ch[0]}_raw"] = pwm
            kw[f"servo{ch[1]}_raw"] = cfg["drop"]["servo_hold_pwm"]
            mon.observe(SimpleNamespace(time_usec=int(ts * 1e6), port=0, **kw), "SERVO_OUTPUT_RAW")
    return mon


def test_release_detected_at_planned_point(setup):
    cfg, w, m = setup
    mon = _fly_over(cfg, w, m, 0.0)
    assert len(mon.releases) == 1
    r = mon.releases[0]
    assert r["payload"] == 1 and r["target"] == m.info["releases"][0]["target"]
    assert abs(r["along_err_m"]) < 0.6 and abs(r["cross_err_m"]) < 0.05      # rozdzielczość 25 Hz: +-0.28 m
    assert r["impact_miss_m"] < 0.7                                            # zwolnienie w D => trafienie
    assert not mon.released(2)


def test_release_during_link_outage_evaluated_from_bin(setup):
    """Okno wykrycia 80 s (przerwa łącza): pozycja programu bezwartościowa -> stan z .BIN; bez .BIN brak oceny trafienia."""
    from etap2.report import from_bin_if_uncertain
    cfg, w, m = setup
    mon = _fly_over(cfg, w, m, 0.0)
    good = mon.releases[0]
    assert good["uncertain"] is False
    mission = {"info": m.info}
    assert from_bin_if_uncertain(good, cfg, w, mission, {}) is good                # zwykłe zwolnienie: bez zmian
    bad = {**good, "detect_window_s": 80.0, "impact_miss_m": 65.0, "along_err_m": 60.0}
    b = {"payload": 1, "servo": good["servo"], "t": 10.0, "window_s": 0.04, "att": None,
         **{k: good[k] for k in ("lat", "lon", "alt_msl", "vn", "ve", "vd")}}
    r = from_bin_if_uncertain(bad, cfg, w, mission, {"releases": [b]})
    assert r["impact_miss_m"] == pytest.approx(good["impact_miss_m"], abs=1e-6) and r["state_source"] == ".BIN" and r["uncertain"]
    r = from_bin_if_uncertain(bad, cfg, w, mission, {})
    assert "impact_miss_m" not in r and "along_err_m" not in r and r["uncertain"]


def test_release_late_shifts_impact(setup):
    cfg, w, m = setup
    mon = _fly_over(cfg, w, m, 3.0)                                            # 3 m za późno
    r = mon.releases[0]
    assert r["along_err_m"] == pytest.approx(3.0, abs=0.6)
    assert r["impact_along_m"] == pytest.approx(3.0, abs=0.7) and abs(r["impact_cross_m"]) < 0.1


def test_battery_monitor_debounce():
    cfg = cfg_for_tests()
    b = BatteryMonitor(cfg)
    thr, deb = cfg["failsafe"]["battery_low_volt"], cfg["failsafe"]["battery_debounce_s"]
    assert not b.update(0.0, 12.6)
    assert not b.update(1.0, thr - 0.1)
    assert not b.update(1.0 + deb * 0.5, 12.0)                                 # chwilowy spadek - bez decyzji
    assert not b.update(5.0, thr - 0.1)
    fired = [b.update(5.0 + k * 0.5, thr - 0.2) for k in range(int(2 * deb / 0.5) + 2)]
    assert sum(fired) == 1                                                     # decyzja dokładnie raz
    assert not BatteryMonitor(cfg, enabled=False).update(100.0, 9.0)


def test_compare_mission_detects_difference(setup):
    cfg, w, m = setup

    def as_msg(seq, it):
        loc = it.is_nav or it.command == 189 or seq == 0
        return SimpleNamespace(seq=seq, command=it.command, frame=it.frame, param1=it.p1, param2=it.p2, param3=it.p3,
                               param4=it.p4, x=int(round(it.lat * 1e7)) if loc else 0,
                               y=int(round(it.lon * 1e7)) if loc else 0, z=it.alt if loc else 0.0)
    got = [as_msg(i, it) for i, it in enumerate(m.items)]
    assert Link.compare_mission(m.items, got) == []
    nav = [i for i, it in enumerate(m.items) if it.is_nav and i > 1]
    got[nav[3]].z += 0.5
    got[nav[10]].x += 5
    r = m.info["releases"][0]["seq_servo"]
    got[r].param1 = 9
    d = Link.compare_mission(m.items, got)
    assert len(d) == 3
    assert "liczba" in Link.compare_mission(m.items, got[:-1])[0]


def test_persist_params_match_parm_file():
    """Parametry zapisywane w PREFLIGHT (odporne na przeładowanie po przyziemieniu) = wartości z plane_params.parm."""
    from pathlib import Path
    cfg = cfg_for_tests()
    parm = {}
    for line in (Path(cfg["_dir"]) / cfg["sitl"]["param_file"]).read_text().splitlines():
        f = line.split("#")[0].split()
        if len(f) >= 2:
            parm[f[0]] = float(f[1])
    for k, v in cfg["preflight"]["persist_params"].items():
        assert parm[k] == pytest.approx(float(v)), k
