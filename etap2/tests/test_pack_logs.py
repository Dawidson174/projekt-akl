"""Paczka logów: zawartość zip i INDEX.md, odmowa przy braku .BIN."""
from __future__ import annotations

import hashlib
import json
import zipfile

from etap2 import pack_logs


def _run_dir(root, name, with_bin=True):
    r = root / name
    (r / "autopilot").mkdir(parents=True)
    for f in pack_logs.PROGRAM_FILES:
        (r / f).write_text("x")
    (r / "run_meta.json").write_text(json.dumps({"input": "/x/01.yaml", "autopilot_version": "ArduPlane T", "result": {
        "status": "SUKCES", "exit": 0, "armed_t": 10.0, "releases": [{"payload": 1, "t_boot_s": 42.5}],
        "sitl_wind": {"sim": {"SIM_WIND_SPD": 4.0, "SIM_WIND_DIR": 191.5, "SIM_WIND_TURB": 2.0}}}}))
    (r / "report_summary.json").write_text(json.dumps({"coverage_ok": True, "search_time_ok": False}))
    (r / "events.jsonl").write_text(json.dumps({"kind": "test_injection", "what": "link_loss"}) + "\n")
    (r / "autopilot" / "mav.tlog").write_bytes(b"t")
    if with_bin:
        (r / "autopilot" / "00000007.BIN").write_bytes(name.encode())
    return r


def test_zip_has_all_files_and_index(tmp_path):
    a, b = _run_dir(tmp_path, "lot_a"), _run_dir(tmp_path, "lot_b")
    out = tmp_path / "d" / "logs.zip"
    assert pack_logs.main([str(a), str(b), str(a), "--out", str(out)]) == 0      # powtórzony przebieg pakowany raz
    with zipfile.ZipFile(out) as z:
        names, idx = z.namelist(), z.read("INDEX.md").decode()
    assert len(names) == len(set(names)) and {"lot_a/autopilot/00000007.BIN", "lot_b/autopilot/mav.tlog", "lot_a/report.md"} <= set(names)
    assert hashlib.sha256(b"lot_b").hexdigest() in idx and "link_loss" in idx and "zwolnienie 1 42.50" in idx
    assert "NIESPEŁNIONE: czas przeszukiwania" in idx and "turbulencja 2 m/s" in idx


def test_missing_bin_refused(tmp_path, capsys):
    r, out = _run_dir(tmp_path, "lot", with_bin=False), tmp_path / "logs.zip"
    assert pack_logs.main([str(r), "--out", str(out)]) == 1
    assert "*.BIN" in capsys.readouterr().err and not out.exists()
