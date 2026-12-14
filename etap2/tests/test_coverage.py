"""Pokrycie strefy (pkt 3): parametry planera Etapu 1 (zapas przy krawędzi, promień pętli, prosta przed wejściem nad
strefę), nakładki configu i diagnoza dziur na syntetycznym śladzie."""
import dataclasses
import math

import numpy as np
import pandas as pd
import pytest

from etap2 import coverage_diag as cd
from etap2.e1 import sp
from etap2.mission_builder import MissionBuilder
from etap2.tests.fixtures import ZONE, cfg_for_tests, flat_terrain, make_input
from etap2.world import build_world, load_config


@pytest.fixture(scope="module")
def configured():
    """Parametry przeszukiwania z config.yaml Etapu 2 (po pkt 3: zapas przy krawędzi, dłuższa prosta wejścia)."""
    cfg = cfg_for_tests()
    w = build_world(cfg, make_input(), terrain=flat_terrain())
    return MissionBuilder(w).search_params(), sp.Zone(np.array(ZONE), "auto")


@pytest.fixture(scope="module")
def base(configured):
    """Te same parametry z nowymi polami planera ustawionymi na wartości domyślne dataclassy (= Etap 1)."""
    p, zone = configured
    d = sp.SearchParams()
    return dataclasses.replace(p, edge_margin_m=d.edge_margin_m, loop_bank_deg=d.loop_bank_deg,
                               turn_margin_entry_m=d.turn_margin_entry_m), zone


def test_overlay_merges_nested_keys(tmp_path):
    ov = tmp_path / "wariant.yaml"
    ov.write_text("search:\n  edge_margin_m: 4.0\nsitl:\n  extra_params:\n    NAVL1_PERIOD: 10\n")
    c0, c1 = load_config(), load_config(None, [ov])
    assert c1["search"]["edge_margin_m"] == 4.0 and c1["sitl"]["extra_params"] == {"NAVL1_PERIOD": 10}
    assert c1["search"]["turn_margin_m"] == c0["search"]["turn_margin_m"]          # reszta bez zmian
    assert c1["sitl"]["param_file"] == c0["sitl"]["param_file"]
    assert c1["overlays"] == ["wariant.yaml"] and "overlays" not in c0


def test_defaults_keep_etap1_route(base):
    """Nowe parametry z wartościami domyślnymi: skrajny kadr dokładnie do krawędzi, ten sam zapas po obu stronach
    pasa, jeden promień R we wszystkich połączeniach (zachowanie Etapu 1)."""
    p, zone = base
    assert p.edge_margin_m == 0.0 and p.loop_bank_deg is None and p.turn_margin_entry_m is None
    r = sp.plan_route(zone, p, "spiral")
    half = p.footprint_cross_m / 2
    ys = [l["y"] for l in r.legs]
    assert max(ys) + half == pytest.approx(zone.y_max) and min(ys) - half == pytest.approx(zone.y_min)
    assert all(c["radius_m"] == pytest.approx(p.radius_m) for c in r.conns)
    for l in r.legs:
        x0, x1 = sorted([l["start"][0], l["end"][0]])
        assert x0 == pytest.approx(l["zone_x"][0] - p.turn_margin_m)
        assert x1 == pytest.approx(l["zone_x"][1] + p.turn_margin_m)


def test_edge_margin_uses_slack_without_extra_lane(base):
    p, zone = base
    r0 = sp.plan_route(zone, p, "spiral")
    pos = sorted(l["y"] for l in r0.legs if l["y"] > 0)
    slack = p.lane_spacing_m - (pos[-1] - pos[-2])                 # luz ostatniego odstępu
    assert slack > 1.0
    m = 0.5 * slack
    r = sp.plan_route(zone, dataclasses.replace(p, edge_margin_m=m), "spiral")
    half = p.footprint_cross_m / 2
    assert len(r.legs) == len(r0.legs)
    assert max(l["y"] for l in r.legs) + half == pytest.approx(zone.y_max + m)
    assert min(l["y"] for l in r.legs) - half == pytest.approx(zone.y_min - m)
    big = sp.plan_route(zone, dataclasses.replace(p, edge_margin_m=slack + 2.0), "spiral")
    assert len(big.legs) == len(r0.legs) + 2                      # zapas większy niż luz: po pasie z każdej strony
    near = sp.plan_route(zone, dataclasses.replace(p, edge_margin_m=slack + 0.05), "spiral")
    assert len(near.legs) == len(r0.legs)                         # bez pasa 0,05 m obok: skrajny pas w odstępie s
    assert max(l["y"] for l in near.legs) == pytest.approx(pos[-2] + p.lane_spacing_m)


def test_loop_bank_only_for_loops(base):
    p, zone = base
    q = dataclasses.replace(p, loop_bank_deg=20.0)
    r = sp.plan_route(zone, q, "spiral")
    R, Rl = p.radius_m, q.loop_radius_m
    assert Rl == pytest.approx(p.speed_ms ** 2 / (9.80665 * math.tan(math.radians(20.0))))
    assert any(c["lateral_m"] < 2 * R for c in r.conns) and any(c["lateral_m"] >= 2 * R for c in r.conns)
    for c in r.conns:
        assert c["radius_m"] == pytest.approx(Rl if c["lateral_m"] < 2 * R - 1e-6 else R)
    for a, b in zip(r.segs, r.segs[1:]):                          # trasa ciągła (koniec segmentu = początek kolejnego)
        x, y, th = a.point(a.length, r.R)
        assert math.hypot(x - b.x, y - b.y) < 1e-6 and abs(math.remainder(th - b.th, 2 * math.pi)) < 1e-9
    loops = [i for i, g in enumerate(r.segs) if g.role == "turn" and g.r]
    assert loops and all(abs(r.roll_at(i, 0.5 * r.segs[i].length)) == pytest.approx(20.0) for i in loops)
    assert len(r.legs) == len(sp.plan_route(zone, p, "spiral").legs)


def test_entry_margin_extends_only_entry_side(base):
    p, zone = base
    m_in = p.turn_margin_m + 20.0
    r = sp.plan_route(zone, dataclasses.replace(p, turn_margin_entry_m=m_in), "spiral")
    for l in r.legs:
        lo, hi = l["zone_x"]
        if l["dir"] > 0:
            assert l["start"][0] == pytest.approx(lo - m_in) and l["end"][0] == pytest.approx(hi + p.turn_margin_m)
        else:
            assert l["start"][0] == pytest.approx(hi + m_in) and l["end"][0] == pytest.approx(lo - p.turn_margin_m)


def _synthetic_track(r, p, shift_outer_m):
    """Ślad = trasa planu (przechylenie z modelu planera), skrajne pasy przesunięte do środka strefy."""
    smp = r.sample(1.0)
    x, y = smp["x"].copy(), smp["y"].copy()
    ymax = max(abs(l["y"]) for l in r.legs)
    outer_legs = [i for i, g in enumerate(r.segs) if g.role == "leg" and abs(abs(g.y) - ymax) < 1e-6]
    outer = np.isin(smp["seg"], outer_legs)
    y[outer] -= shift_outer_m * np.sign(y[outer])
    la, lo = r.latlon(x, y)
    return pd.DataFrame({"lat": la, "lon": lo, "roll": smp["roll"], "agl_nmt": p.agl_m}), x, y, outer


def test_diagnosis_long_edge_holes_from_inward_offset(base):
    p, zone = base
    r = sp.plan_route(zone, p, "spiral")
    track, x, y, outer = _synthetic_track(r, p, 0.0)
    ph = cd.frames_from_track(zone, p, track)
    gx, gy, inside, cov, cov_all = cd.coverage(zone, p, ph)
    assert 100 * (cov & inside).sum() / inside.sum() > 99.9        # ślad = plan: pełne pokrycie
    track, x, y, outer = _synthetic_track(r, p, 4.0)
    ph = cd.frames_from_track(zone, p, track)
    gx, gy, inside, cov, cov_all = cd.coverage(zone, p, ph)
    res, holes = cd.hole_components(zone, r, p, gx, gy, inside, cov, cov_all)
    assert res["zone_area_m2"] > 0
    # pasma wzdłuż długich krawędzi; strefa to czworokąt (krawędzie nie są dokładnie równoległe do pasów), więc pasmo
    # nie ma stałych 4 m - na części długości kadr skrajnego pasa ma zapas do krawędzi
    assert res["holes_m2"] > 0.2 * 4.0 * 2 * zone.length_m
    assert res["by_category_m2"]["long"] > 0.9 * res["holes_m2"]
    assert res["by_cause_m2"]["position"] > 0.9 * res["holes_m2"]
    # odchyłka: dopasowanie monotoniczne do ciągłej trasy (bez przeskoku na sąsiedni pas 18 m obok)
    dev, j, smp = cd.deviation(r, x, y)
    assert np.all(np.diff(smp["s"][j]) > -1e-9)
    assert np.median(np.abs(dev[outer])) == pytest.approx(4.0, abs=0.3)
    assert np.percentile(np.abs(dev[~outer]), 95) < 0.5


def test_configured_edge_margin_absorbs_inward_offset(configured):
    """Konfiguracja Etapu 2 (zapas 5 m przy krawędzi): przesunięcie skrajnych pasów o 4 m do środka nie zostawia dziur."""
    p, zone = configured
    assert p.edge_margin_m >= 4.0 and p.entry_margin_m > p.turn_margin_m
    r = sp.plan_route(zone, p, "spiral")
    track, x, y, outer = _synthetic_track(r, p, 4.0)
    ph = cd.frames_from_track(zone, p, track)
    gx, gy, inside, cov, cov_all = cd.coverage(zone, p, ph)
    assert (inside & ~cov).sum() == 0
