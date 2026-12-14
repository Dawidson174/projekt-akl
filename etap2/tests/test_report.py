"""Raport po locie na syntetycznym przebiegu (ślad = zaplanowana trasa, teren płaski) - bez SITL."""
import copy
import csv
import json

import numpy as np
import yaml

from etap2.mission_builder import MissionBuilder
from etap2.report import make_report
from etap2.tests.fixtures import cfg_for_tests, make_input
from etap2.tracklog import TRACK_FIELDS
from etap2.world import build_world


def _write_run(tmp_path):
    cfg = cfg_for_tests()
    cfg["terrain"].update(source="flat", flat_msl_m=90.0)
    inp = make_input()
    w = build_world(cfg, inp)
    m = MissionBuilder(w).build(1, "input")
    m.save(tmp_path)
    (tmp_path / "mission_input.yaml").write_text(yaml.safe_dump(
        {"runway": inp["runway"].tolist(), "search_zone": inp["search_zone"].tolist(),
         "targets": {k: list(v) for k, v in inp["targets"].items()},
         "fallback_targets": {k: list(v) for k, v in inp["fallback_targets"].items()}}))
    # ślad: punkty NAV misji zagęszczone co 7 m (2 Hz przy 14 m/s), stan z fazy
    nav = [(i, it) for i, it in enumerate(m.items) if it.is_nav and it.n is not None and it.phase != "home"]
    st_of = {"climb": "TAKEOFF", "transit": "TRANSIT", "search": "SEARCH", "drop_approach": "DROP_PASS",
             "drop_pass": "DROP_PASS", "return": "DROP_PASS", "landing": "LANDING"}
    rows, t = [], 100.0
    for (i0, a), (i1, b) in zip(nav, nav[1:]):
        pa, pb = np.array([a.n, a.e]), np.array([b.n, b.e])
        k = max(1, int(np.linalg.norm(pb - pa) / 7.0))
        for j in range(k):
            p = pa + (pb - pa) * j / k
            la, lo = w.ll(*p)
            rows.append([f"{t:.3f}", "", st_of.get(b.phase, "TRANSIT"), b.phase, i1, "AUTO", 1, f"{la:.7f}", f"{lo:.7f}",
                         f"{90 + b.alt:.2f}", f"{b.alt:.2f}", f"{b.alt:.2f}", "0.0", "0.0", "0.0", "0.0", "14.0", "14.0",
                         "0.0", 40, "12.6", 1100, 1100, 2, "", ""])
            t += 0.5
    with open(tmp_path / "track.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(TRACK_FIELDS)
        wr.writerows(rows)
    ev = []
    for k, (st, tt) in enumerate((("CONNECT", 0), ("TAKEOFF", 100), ("TRANSIT", 130), ("SEARCH", 160),
                                  ("DROP_PASS", 380), ("LANDING", 470), ("LANDED", 560))):
        ev.append({"kind": "state", "new": st, "old": "", "reason": "test", "tel": {"t_boot_s": tt},
                   "utc": f"2026-12-03T10:{int(tt) // 60:02d}:{tt % 60:06.3f}+00:00"})
    ev.append({"kind": "moment", "key": "disarmed", "what": "rozbrojenie", "tel": {"t_boot_s": 565}})
    (tmp_path / "events.jsonl").write_text("\n".join(json.dumps(e) for e in ev) + "\n")
    r0 = m.info["releases"][0]
    rel = [{"payload": 1, "target": r0["target"], "target_source": r0["source"], "t_boot_s": 400.0, "lat": r0["lat"],
            "lon": r0["lon"], "along_err_m": 0.3, "cross_err_m": -0.2, "agl_release_nmt": 50.0, "groundspeed": 14.0,
            "course_deg": m.info["drop"]["course_deg"], "roll": 0.5, "impact_miss_m": 0.4, "impact_along_m": 0.3,
            "impact_cross_m": -0.2, "impact_lat": r0["impact_lat"], "impact_lon": r0["impact_lon"]}]
    T = m.items[-1]
    land = {"touchdown": {"lat": T.lat, "lon": T.lon, "along_m": m.info["landing"]["touchdown_along_m"] + 5, "cross_m": 0.4,
                          "on_runway": True, "to_runway_end_m": 300.0},
            "stop": {"lat": T.lat, "lon": T.lon, "along_m": m.info["landing"]["touchdown_along_m"] + 80, "cross_m": 0.6,
                     "on_runway": True, "to_runway_end_m": 220.0}}
    cfg_snap = {k: v for k, v in copy.deepcopy(cfg).items() if not k.startswith("_")}
    meta = {"input": str(tmp_path / "mission_input.yaml"), "config": cfg_snap, "missions": {"1": "mission_v1.json"},
            "result": {"status": "SUKCES", "exit": 0, "final_state": "LANDED", "mission_version": 1, "releases": rel,
                       "takeoff": {"course_mean_deg": 95.2, "runway_heading_deg": 95.0, "dev_deg": 0.2, "dev_max_deg": 0.9,
                                   "samples": 20, "ok": True}, "landing": land, "failsafe": [], "armed_t": 100.0}}
    (tmp_path / "run_meta.json").write_text(json.dumps(meta, default=float))
    return m


def test_report_from_synthetic_run(tmp_path):
    _write_run(tmp_path)
    make_report(tmp_path)
    md = (tmp_path / "report.md").read_text()
    for sec in ("## Czasy faz", "## Start", "## Przeszukiwanie", "## Zrzuty", "## Lądowanie", "## Kryteria"):
        assert sec in md
    sm = json.loads((tmp_path / "report_summary.json").read_text())
    assert sm["coverage_pct"] > 95.0, sm["coverage_pct"]          # ślad = plan => pokrycie jak w planie
    assert sm["deviation"]["search"]["max_m"] < 1.0               # ślad na łamanej planu
    assert sm["takeoff_ok"] and sm["landing_ok"] and sm["disarmed"]
    html = (tmp_path / "map.html").read_text()
    assert "akl-legend" in html and (tmp_path / "profile.png").stat().st_size > 10000
