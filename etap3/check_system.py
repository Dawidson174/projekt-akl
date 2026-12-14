"""Kontrola środowiska przed lotami Etapu 3 (macOS, Linux/WSL, Windows).

    python -m etap3.check_system            # z katalogu repo, interpreterem etap2/.venv

Sprawdza: system, Python, venvy, pakiety, model, dane przelotów, ArduPilot SITL (sim_vehicle.py, arduplane),
MAVProxy, wolne porty UDP 14550/14551, działający SITL, miejsce na dysku, gałąź gita.
Wynik: OK / UWAGA / BŁĄD dla każdego punktu i kod wyjścia 0 (można lecieć) albo 1.
"""
from __future__ import annotations

import importlib
import os
import platform
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES: list[tuple[str, str, str]] = []


def rep(level: str, what: str, detail: str = ""):
    RES.append((level, what, detail))
    mark = {"OK": "OK   ", "WARN": "UWAGA", "FAIL": "BŁĄD "}[level]
    print(f"[{mark}] {what}" + (f": {detail}" if detail else ""))


def is_wsl() -> bool:
    return "microsoft" in platform.release().lower() or bool(os.environ.get("WSL_DISTRO_NAME"))


def venv_python(stage: str) -> Path:
    v = ROOT / stage / ".venv"
    return v / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def check_platform():
    sysname = platform.system()
    kind = "WSL " + os.environ.get("WSL_DISTRO_NAME", "") if is_wsl() else sysname
    rep("OK", "system", f"{kind} {platform.release()} ({platform.machine()})")
    v = sys.version_info
    rep("OK" if (v.major, v.minor) == (3, 10) else "WARN", "Python", f"{platform.python_version()} "
        f"({sys.executable}){'' if (v.major, v.minor) == (3, 10) else ' - zespół używa 3.10'}")


def check_venvs():
    for st in ("etap1", "etap2"):
        p = venv_python(st)
        rep("OK" if p.exists() else "FAIL", f"venv {st}", str(p) if p.exists() else f"brak {p} (README_ZESPOL.md, rozdz. 3)")


def check_packages():
    mods = {"numpy": "numpy", "yaml": "PyYAML", "pymavlink": "pymavlink", "pyproj": "pyproj", "scipy": "scipy",
            "cv2": "opencv-python", "sklearn": "scikit-learn", "onnxruntime": "onnxruntime",
            "ultralytics": "ultralytics", "torch": "torch", "PIL": "pillow"}
    for m, pkg in mods.items():
        try:
            mod = importlib.import_module(m)
            rep("OK", f"pakiet {pkg}", getattr(mod, "__version__", ""))
        except Exception as e:
            rep("FAIL", f"pakiet {pkg}", f"{e.__class__.__name__}: pip install -r etap3/requirements.txt")


def check_data():
    import yaml
    cfg1 = yaml.safe_load((ROOT / "etap1/config.yaml").read_text(encoding="utf-8"))
    for key in ("model",):
        p = ROOT / "etap1" / cfg1["paths"][key]
        rep("OK" if p.exists() else "FAIL", "model detektora", str(p.relative_to(ROOT)))
    dev = cfg1["detector"].get("device")
    if dev == "mps" and platform.system() != "Darwin":
        rep("OK", "urządzenie detektora", "mps (macOS) - proces wizji przejdzie automatycznie na CPU")
    for d in ("zdjecia2", "zdjecia3"):
        p = ROOT / d
        n = len(list(p.glob("*.jpg"))) if p.is_dir() else 0
        ok = (p / "telemetry.jsonl").exists() and n > 0
        rep("OK" if ok else "FAIL", f"dane {d}", f"{n} zdjęć + telemetry.jsonl" if ok else
            f"brak {p} (dane od prowadzącego: rozpakuj do katalogu repo)")
    ref = ROOT / "etap1/results/zdjecia2/targets.json"
    rep("OK" if ref.exists() else "WARN", "referencja Etapu 1", str(ref.relative_to(ROOT)))


def check_sitl():
    if os.name == "nt":
        rep("WARN", "SITL", "na Windows SITL działa w WSL: powershell -ExecutionPolicy Bypass -File "
                            "etap3\\wsl\\setup_wsl.ps1 (raz), potem loty w WSL (~/projekt-akl)")
        w = shutil.which("wsl")
        if w:
            r = subprocess.run(["wsl", "-l", "-q"], capture_output=True)
            names = r.stdout.decode("utf-16-le", errors="ignore").replace("\x00", "").split()
            rep("OK" if names else "WARN", "WSL", ", ".join(names) if names else "brak dystrybucji")
        return
    ap = Path(os.environ.get("ARDUPILOT_DIR", Path.home() / "Documents/ArduPilot"))
    rep("OK" if ap.is_dir() else "FAIL", "ArduPilot", f"{ap}" + ("" if ap.is_dir() else " - ustaw ARDUPILOT_DIR"))
    binp = ap / "build/sitl/bin/arduplane"
    rep("OK" if binp.exists() else "FAIL", "SITL ArduPlane", str(binp) if binp.exists() else
        "./waf configure --board sitl && ./waf plane")
    sv = ap / "Tools/autotest/sim_vehicle.py"
    rep("OK" if sv.exists() else "FAIL", "sim_vehicle.py", str(sv))
    py_ap = Path.home() / "venv-ardupilot/bin/python"
    for py in ([py_ap] if py_ap.exists() else []) + [Path(shutil.which("python3") or "python3")]:
        r = subprocess.run([str(py), "-c", "import MAVProxy, pymavlink; print(MAVProxy.__file__)"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            rep("OK", "MAVProxy", f"w {py}")
            break
    else:
        rep("FAIL", "MAVProxy", "pip install MAVProxy (w interpreterze sim_vehicle.py)")
    try:
        r = subprocess.run(["pgrep", "-f", "arduplane|sim_vehicle.py|mavproxy.py"], capture_output=True, text=True)
        pids = r.stdout.split()
        rep("WARN" if pids else "OK", "działający SITL", f"PID {pids} - zatrzyma go run_integrated.sh" if pids else "brak")
    except FileNotFoundError:
        pass


def check_ports():
    for port in (14550, 14551):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.bind(("127.0.0.1", port))
            rep("OK", f"port UDP {port}", "wolny")
        except OSError:
            rep("WARN", f"port UDP {port}", "zajęty (działa SITL/MAVProxy/QGC?)")
        finally:
            s.close()


def check_misc():
    free = shutil.disk_usage(ROOT).free / 1e9
    rep("OK" if free > 5 else "WARN", "miejsce na dysku", f"{free:.0f} GB")
    try:
        br = subprocess.run(["git", "-C", str(ROOT), "branch", "--show-current"], capture_output=True, text=True)
        rep("OK", "gałąź gita", br.stdout.strip())
    except FileNotFoundError:
        rep("WARN", "git", "brak polecenia git")


def main() -> int:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    print(f"Kontrola środowiska projektu ({ROOT})")
    for f in (check_platform, check_venvs, check_packages, check_data, check_sitl, check_ports, check_misc):
        try:
            f()
        except Exception as e:
            rep("FAIL", f.__name__, repr(e))
    n_fail = sum(1 for r in RES if r[0] == "FAIL")
    n_warn = sum(1 for r in RES if r[0] == "WARN")
    print(f"\nPodsumowanie: {len(RES) - n_fail - n_warn} OK, {n_warn} uwag, {n_fail} błędów - "
          + ("można lecieć" if n_fail == 0 else "popraw błędy przed lotem"))
    if os.name == "nt":
        print("Windows: kod, testy i wizja działają tutaj; loty SITL w WSL (~/projekt-akl).")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
