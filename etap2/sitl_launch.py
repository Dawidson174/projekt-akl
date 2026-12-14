"""Uruchomienie ArduPlane SITL dla danych z mission_input.yaml (home = środek pasa, kurs = wybrany zwrot startu).

    python -m etap2.sitl_launch [--input F] [--speedup N] [--no-wipe] [--map] [--console] [--headless]
    python -m etap2.sitl_launch --stop          # zatrzymanie SITL uruchomionego w tle (--headless)
    etap2/sitl/start_sitl.sh ...                # to samo z katalogu dowolnego

Polecenie:
  sim_vehicle.py -v ArduPlane -f plane -N --custom-location=LAT,LON,ALT,HDG
      --add-param-file=sitl/plane_params.parm [--add-param-file=sitl/work/wind.parm] [-w] [--speedup N]
      -A --serial1=udpclient:127.0.0.1:14551      # łącze programu (SITL SERIAL1, osobne od MAVProxy)
      --no-extra-ports --out=127.0.0.1:14550       # MAVProxy -> QGroundControl / drugi podgląd
Katalog roboczy SITL: sitl/work (eeprom.bin, logs/*.BIN, mav.tlog). Dane startu: sitl/work/launch.json.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from .e1 import get_logger, setup_logging
from .mission_builder import MissionBuilder
from .wind import Wind, sitl_wind_cfg
from .world import InputError, build_world, cfg_path, load_config, load_input, validate

log = get_logger("sitl")


def work_dir(cfg) -> Path:
    d = cfg_path(cfg, cfg["sitl"]["work_dir"])
    d.mkdir(parents=True, exist_ok=True)
    return d


def compute_start(cfg: dict, input_path: Path) -> dict:
    """Home (środek geometryczny pasa, MSL z NMT) i kurs startu (decyzja planera misji) przy wietrze symulatora -
    tym samym, który program odczyta z SIM_WIND_* w PREFLIGHT (tryb testowy), więc samolot stoi w kierunku startu."""
    w = build_world(cfg, load_input(input_path))
    validate(w)
    b = MissionBuilder(w)
    sw = sitl_wind_cfg(cfg)
    b.wind_pre = Wind(sw["speed_ms"], sw["from_deg"], "sitl.wind (wiatr symulatora, SIM_WIND_*)")
    ch = b.choose_takeoff_and_search()
    if cfg["sitl"].get("terrain_from_nmt") and cfg["terrain"]["source"] == "dem":
        terrain_for_sitl(cfg, w, b)
    return {"lat": w.home[0], "lon": w.home[1], "alt_msl": w.home[2], "heading_deg": ch["takeoff_deg"],
            "reason": ch["reason"], "input": str(Path(input_path).resolve()),
            "runway_axis_deg": w.runway.axis_deg, "runway_length_m": w.runway.length_m}


def terrain_for_sitl(cfg, w, builder) -> dict:
    """Baza terenu ArduPilota z NMT (świat SITL = teren programu) + kontrola odczytu w punktach misji."""
    from .geometry import unit
    from .sitl_terrain import read_height, write_terrain
    sp = float(cfg["sitl"]["terrain_spacing_m"])
    info = write_terrain(work_dir(cfg) / "terrain", w, sp)
    m = builder.build(1)
    pts = {"home": w.home_ne, "przyziemienie": (m.items[-1].n, m.items[-1].e),
           "środek strefy": np.mean(w.zone_ne, axis=0)}
    for k, p in w.targets_ne.items():
        pts[f"cel {k}"] = p
    worst = 0.0
    for name, p in pts.items():
        la, lo = w.ll(*p)
        h = read_height(Path(info["file"]), la, lo, sp)
        d = h - w.ground(*p)
        worst = max(worst, abs(d))
        log.info(f"Teren SITL (odczyt .DAT jak autopilot) vs NMT, {name}: {h:.2f} vs {w.ground(*p):.2f} m ({d:+.2f} m)")
    tol = float(cfg["sitl"]["terrain_check_tol_m"])
    (log.info if worst <= tol else log.error)(f"Zgodność bazy terenu SITL z NMT: maks. {worst:.2f} m (tolerancja {tol} m)")
    info["max_diff_m"] = worst
    return info


def program_port(cfg) -> tuple[str, int]:
    url = cfg["connection"]["url"]                        # udpin:127.0.0.1:14551
    _, host, port = url.split(":")
    return host, int(port)


def build_command(cfg: dict, start: dict, a) -> list[str]:
    s = cfg["sitl"]
    wd = work_dir(cfg)
    cmd = ["sim_vehicle.py", "-v", s["vehicle"], "-f", s["frame"], "-N",
           f"--custom-location={start['lat']:.8f},{start['lon']:.8f},{start['alt_msl']:.2f},{start['heading_deg']:.1f}",
           f"--add-param-file={cfg_path(cfg, s['param_file'])}"]
    wind = sitl_wind_cfg(cfg)
    if wind["speed_ms"] > 0 or wind["turbulence"] > 0:
        wp = wd / "wind.parm"
        hold = wind["hold_until_arm"]                     # samolot "trzymany": wiatr włącza program przed uzbrojeniem
        wp.write_text(f"# wiatr symulatora z config.yaml (sitl.wind; null = sekcja wind)"
                      + (f": {wind['speed_ms']:g} m/s włączy program przed uzbrojeniem (hold_until_arm)" if hold else "")
                      + f"\nSIM_WIND_SPD {0 if hold else wind['speed_ms']:g}\nSIM_WIND_DIR {wind['from_deg']:g}\n"
                        f"SIM_WIND_TURB {0 if hold else wind['turbulence']:g}\n")
        cmd.append(f"--add-param-file={wp}")
    extra = s.get("extra_params") or {}
    if extra:                                             # wariant z nakładki configu (np. strojenie NAVL1_*)
        xp = wd / "extra.parm"
        xp.write_text("# sitl.extra_params z configu (nakładka wariantu)\n" + "".join(f"{k} {v}\n" for k, v in extra.items()))
        cmd.append(f"--add-param-file={xp}")
    if not a.no_wipe and s.get("wipe_eeprom", True):
        cmd.append("-w")
    cmd += ["--speedup", str(a.speedup or s.get("speedup", 1))]
    host, port = program_port(cfg)
    cmd += ["-A", f"--{s['program_serial'].lower()}=udpclient:{host}:{port}", "--no-extra-ports",
            f"--out={s['gcs_out']}"]
    margs = []
    if a.headless:
        margs.append("--non-interactive")
    if a.map:
        cmd.append("--map")
    if a.console:
        cmd.append("--console")
    if margs:
        cmd += ["-m", " ".join(margs)]
    return cmd


def wait_heartbeat(cfg, timeout: float) -> bool:
    """Gotowość SITL: HEARTBEAT na porcie programu (gniazdo zamykane przed startem programu)."""
    from pymavlink import mavutil
    m = mavutil.mavlink_connection(cfg["connection"]["url"], source_system=cfg["connection"]["source_system"])
    try:
        return m.wait_heartbeat(timeout=timeout) is not None
    finally:
        m.close()


def running_pids() -> list[int]:
    out = subprocess.run(["pgrep", "-f", "arduplane|sim_vehicle.py|mavproxy.py"], capture_output=True, text=True).stdout
    return [int(p) for p in out.split() if int(p) != os.getpid()]


def stop(cfg) -> None:
    pids = running_pids()
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGKILL):
        for p in pids:
            try:
                os.kill(p, sig)
            except ProcessLookupError:
                pass
        time.sleep(1.5)
        pids = running_pids()
        if not pids:
            break
    log.info(f"SITL zatrzymany ({'pozostały procesy: ' + str(pids) if pids else 'brak procesów'})")
    print("SITL zatrzymany" if not pids else f"Pozostały procesy: {pids}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Uruchomienie ArduPlane SITL dla mission_input.yaml")
    ap.add_argument("--config", default=None)
    ap.add_argument("--overlay", action="append", default=[], metavar="YAML", help="nakładka na config.yaml (wariant)")
    ap.add_argument("--input", default=None, help="plik danych misji (domyślnie paths.input z configu)")
    ap.add_argument("--speedup", type=int, default=None)
    ap.add_argument("--no-wipe", action="store_true", help="bez -w (zachowaj EEPROM)")
    ap.add_argument("--map", action="store_true", help="MAVProxy: moduł mapy")
    ap.add_argument("--console", action="store_true", help="MAVProxy: konsola")
    ap.add_argument("--headless", action="store_true", help="w tle (scenariusze): log do sitl/work/sim_vehicle.log")
    ap.add_argument("--dry-run", action="store_true", help="tylko wypisz polecenie")
    ap.add_argument("--stop", action="store_true", help="zatrzymaj SITL")
    a = ap.parse_args(argv)
    cfg = load_config(a.config, a.overlay)
    if a.stop:                                               # bez katalogu przebiegu - tylko zatrzymanie procesów
        stop(cfg)
        return 0
    setup_logging(cfg_path(cfg, cfg["paths"]["runs_dir"]), run_name="sitl", log_name="sitl.log")
    inp = Path(a.input) if a.input else cfg_path(cfg, cfg["paths"]["input"])
    try:
        start = compute_start(cfg, inp)
    except InputError as e:
        log.error(f"SITL nie zostanie uruchomiony: {e}")
        print(f"BŁĄD danych wejściowych ({inp}): {e}", file=sys.stderr)
        return 2
    log.info(f"Start SITL: home {start['lat']:.7f}, {start['lon']:.7f}, {start['alt_msl']:.2f} m n.p.m., kurs "
             f"{start['heading_deg']:.1f} deg. {start['reason']}")
    if running_pids() and not a.dry_run:
        log.warning(f"SITL/MAVProxy już działa (PID {running_pids()}) - zatrzymuję przed nowym startem")
        stop(cfg)
    cmd = build_command(cfg, start, a)
    wd = work_dir(cfg)
    log.info(f"Polecenie (katalog {wd}): {shlex.join(cmd)}")
    start.update({"command": cmd, "work_dir": str(wd), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "speedup": a.speedup or cfg["sitl"].get("speedup", 1), "param_file": cfg["sitl"]["param_file"],
                  "wind": cfg["wind"], "sitl_wind": sitl_wind_cfg(cfg), "extra_params": cfg["sitl"].get("extra_params") or {},
                  "overlays": cfg.get("overlays", [])})
    (wd / "launch.json").write_text(json.dumps(start, indent=1, ensure_ascii=False))
    if a.dry_run:
        print(shlex.join(cmd))
        return 0
    if a.headless:
        lf = open(wd / "sim_vehicle.log", "w")
        p = subprocess.Popen(cmd, cwd=wd, stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             start_new_session=True)
        (wd / "sim_vehicle.pid").write_text(str(p.pid))
        ok = wait_heartbeat(cfg, float(cfg["sitl"]["start_timeout_s"]))
        log.info(f"SITL w tle (PID {p.pid}): {'gotowy (HEARTBEAT na porcie programu)' if ok else 'BRAK HEARTBEAT'}")
        print(f"SITL {'gotowy' if ok else 'NIE odpowiada'} (PID {p.pid}, log {wd / 'sim_vehicle.log'})")
        return 0 if ok else 1
    os.chdir(wd)
    os.execvp(cmd[0], cmd)                                   # tryb interaktywny: konsola MAVProxy w tym terminalu


if __name__ == "__main__":
    sys.exit(main())
