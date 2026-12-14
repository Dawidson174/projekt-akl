"""Paczka logów do oddania (karta: logi autopilota razem z logami programu): python -m etap2.pack_logs runs/<przebieg> ... [--out plik.zip]

Pakuje całe katalogi przebiegów (logi programu, raport, mapa, wersje misji, .BIN i .tlog autopilota) oraz INDEX.md: co jest
w paczce, który .BIN należy do którego przebiegu (z sumą SHA-256), jak otworzyć logi i odtworzyć misję z obu źródeł.
Wszystkie liczby w INDEX.md z plików przebiegu. Przebieg bez .BIN albo .tlog => błąd (paczka byłaby niekompletna).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import zipfile
from pathlib import Path

from .e1 import ETAP2_DIR
from .scenarios_table import CRIT_PL

PROGRAM_FILES = ("etap2.log", "events.jsonl", "track.csv", "report.md", "map.html", "run_meta.json", "mission_input.yaml",
                 "mission_v1.waypoints")


def check(rdir: Path) -> list[str]:
    """Braki w przebiegu: pliki programu i logi autopilota."""
    miss = [f for f in PROGRAM_FILES if not (rdir / f).is_file()]
    for pat in ("*.BIN", "*.tlog"):
        n = len(list((rdir / "autopilot").glob(pat)))
        if n != 1:
            miss.append(f"autopilot/{pat} (jest {n}, ma być 1)")
    return miss


def describe(rdir: Path) -> dict:
    meta = json.loads((rdir / "run_meta.json").read_text())
    sm = json.loads((rdir / "report_summary.json").read_text()) if (rdir / "report_summary.json").exists() else {}
    bs = json.loads((rdir / "bin_summary.json").read_text()) if (rdir / "bin_summary.json").exists() else {}
    res = meta["result"]
    ev = [json.loads(x) for x in (rdir / "events.jsonl").read_text().splitlines() if x.strip()]
    sim = (res.get("sitl_wind") or {}).get("sim") or {}
    keys = ("takeoff_ok", "landing_ok", "disarmed") if sm.get("failsafe_landed") else tuple(CRIT_PL)
    failed = [CRIT_PL[k] for k in keys if sm.get(k) is False]
    b, t = next((rdir / "autopilot").glob("*.BIN")), next((rdir / "autopilot").glob("*.tlog"))
    return {"run": rdir.name, "scenario": Path(meta["input"]).name, "status": res.get("status"), "exit": res.get("exit"),
            "version": meta.get("autopilot_version") or res.get("autopilot_version"), "armed_t": res.get("armed_t"),
            "wind": (f"{sim['SIM_WIND_SPD']:g} m/s z {sim['SIM_WIND_DIR']:g}°, turbulencja {sim.get('SIM_WIND_TURB', 0):g} m/s"
                     if sim.get("SIM_WIND_SPD") else "brak"),
            "criteria": "nie oceniono" if not sm else ("spełnione" if not failed else "NIESPEŁNIONE: " + ", ".join(failed)),
            "injected": [e.get("what") for e in ev if e.get("kind") == "test_injection"],
            "releases": [(r["payload"], r["t"]) for r in bs["releases"]] if bs.get("releases") else
            [(r["payload"], r["t_boot_s"]) for r in res.get("releases") or []],
            "versions": sorted(p.name for p in rdir.glob("mission_v*.waypoints")),
            "bin": b.name, "bin_mb": b.stat().st_size / 1e6, "sha": hashlib.sha256(b.read_bytes()).hexdigest(), "tlog": t.name,
            "tlog_mb": t.stat().st_size / 1e6}


def index_md(rows: list[dict]) -> str:
    L = ["# Logi lotów SITL - Etap 2", "", f"Paczka utworzona {time.strftime('%Y-%m-%d %H:%M')} skryptem `etap2/pack_logs.sh`. Każdy "
         "katalog to jeden lot w symulatorze ArduPilot SITL.", "", "## Przebiegi i ich logi autopilota", "",
         "| katalog | scenariusz | wiatr symulatora | wynik programu (kod) | kryteria | log autopilota | telemetria | misje |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        inj = f" (wstrzyknięta awaria: {', '.join(map(str, r['injected']))})" if r["injected"] else ""
        L.append(f"| `{r['run']}` | `{r['scenario']}`{inj} | {r['wind']} | {r['status']} ({r['exit']}) | {r['criteria']} | "
                 f"`autopilot/{r['bin']}` ({r['bin_mb']:.1f} MB) | `autopilot/{r['tlog']}` ({r['tlog_mb']:.1f} MB) | "
                 f"{', '.join(r['versions'])} |")
    L += ["", "Kod 0 = pełna misja, 2 = misja przerwana przez failsafe i lądowanie na pasie. Autopilot: "
          + ", ".join(sorted({str(r["version"]) for r in rows})) + ".", "", "Sumy SHA-256 plików `.BIN`:", ""]
    L += [f"- `{r['run']}/autopilot/{r['bin']}`: `{r['sha']}`" for r in rows]
    L += ["", "## Co jest w katalogu przebiegu", "",
          "- `report.md`, `map.html`, `*.png` - raport, mapa (przeglądarka) i wykresy;",
          "- `etap2.log` - log programu: decyzje, komendy MAVLink i odpowiedzi, STATUSTEXT autopilota;",
          "- `events.jsonl` - zdarzenia programu (zmiany stanów, misje, wiatr, zwolnienia), `track.csv` - ślad z telemetrii;",
          "- `mission_v1.*` - misja wgrana przed startem (zrzut na punkty zapasowe), `mission_v2.*` - po podmianie ogona w locie "
          "(brak v2: lot zakończony na v1); `.waypoints` otwiera Mission Planner i QGroundControl, `.md` ma opis elementów;",
          "- `mission_input.yaml`, `run_meta.json` - dane wejściowe, pełna konfiguracja i wyniki programu;",
          "- `autopilot/*.BIN` - log pokładowy ArduPilota (od uzbrojenia), `autopilot/mav.tlog` - telemetria MAVLink z MAVProxy, "
          "`autopilot/mav.parm` - parametry autopilota, `autopilot/launch.json` - polecenie startu SITL.", "",
          "## Jak otworzyć", "",
          "- **UAV Log Viewer** (https://plot.ardupilot.org): przeciągnij `.BIN` albo `.tlog`; trasa 3D, tryby, wykresy. Plik jest "
          "otwierany w przeglądarce.", "- **Mission Planner**: zakładka DATA, DataFlash Logs, „Review a Log” (`.BIN`); Telemetry Logs, „Load "
          "Log” (`.tlog`, odtwarzanie lotu na mapie).", "- **MAVExplorer**: `MAVExplorer.py autopilot/<nr>.BIN`, potem np. "
          "`graph RCOU.C6 RCOU.C7` (zaczepy), `graph ATT.Roll ATT.DesRoll`, `map POS`.", "",
          "## Odtworzenie misji z obu źródeł", "",
          "Wspólna oś czasu: `t_boot_s` w `events.jsonl` i `track.csv` oraz `t=...s` w `etap2.log` to czas autopilota, czyli "
          "`TimeUS / 1e6` w `.BIN`. Czas UTC w `etap2.log` płynie wolniej niż czas lotu (symulacja przyspieszona).", "",
          "1. **Program:** w `etap2.log` wiersze `STAN:` dają kolejne stany z przyczyną, a `DECYZJA` i `FAILSAFE` - decyzje.",
          "2. **Autopilot:** w `.BIN` komunikaty `MODE` (tryby), `CMD` i `MSG` (wykonywane elementy misji), `POS`/`ATT` (tor i "
          "przechylenie), `RCOU.C6`/`C7` (zaczepy 1100 → 1900 us).",
          "3. **Porównanie:** numer elementu w `CMD.CNum` odpowiada wierszowi w `mission_v*.md`; chwile zwolnień z obu źródeł "
          "zestawia sekcja „Kontrola z logu autopilota” w `report.md`.", "", "Chwile do znalezienia (czas autopilota [s], zwolnienia z RCOU w `.BIN`):", ""]
    for r in rows:
        rel = ", ".join(f"zwolnienie {k} {t:.2f}" for k, t in r["releases"]) or "bez zwolnień"
        L.append(f"- `{r['run']}`: uzbrojenie {r['armed_t']:.1f}, {rel}")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Paczka logów programu i autopilota")
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, default=None, help="domyślnie etap2/deliverables/logs_<data>.zip")
    a = ap.parse_args(argv)
    runs = list(dict.fromkeys(r.resolve() for r in a.runs))
    bad = {r.name: (check(r) if r.is_dir() else ["brak katalogu"]) for r in runs}
    if any(bad.values()):
        for k, v in bad.items():
            if v:
                print(f"BŁĄD {k}: brakuje {', '.join(v)}", file=sys.stderr)
        return 1
    out = a.out or ETAP2_DIR / "deliverables" / f"logs_{time.strftime('%Y%m%d')}.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    idx = index_md([describe(r) for r in runs])
    tmp = out.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("INDEX.md", idx)
        for r in runs:
            for f in sorted(r.rglob("*")):
                if f.is_file() and f.name != ".DS_Store" and not f.name.endswith(".tlog.raw"):
                    z.write(f, f"{r.name}/{f.relative_to(r)}")
    tmp.replace(out)
    print(f"{out} ({out.stat().st_size / 1e6:.1f} MB, {len(runs)} przebiegów)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
