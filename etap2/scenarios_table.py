"""Tabela wyników scenariuszy SITL: python -m etap2.scenarios_table [--out PLIK] [--title TYTUŁ] runs/<p1> runs/<p2> ...
(domyślnie results/SCENARIOS.md).

Wiersz na przebieg; liczby wyłącznie z plików przebiegu (run_meta.json, report_summary.json, mission_v*.json,
bin_summary.json). Wynik: status programu i kryteria z config.yaml (sekcja criteria) - wypisane z nazwy te, które
nie są spełnione; kryteria nieoceniane w danym locie (np. zrzut po failsafe) pominięte.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .e1 import ETAP2_DIR

CRIT_PL = {"takeoff_ok": "start", "releases_ok": "zwolnienia", "miss_ok": "trafienie", "landing_ok": "lądowanie",
           "disarmed": "rozbrojenie", "coverage_ok": "pokrycie", "search_time_ok": "czas przeszukiwania"}

HEADER = ("| scenariusz (przebieg) | wynik | pokrycie | wiatr rzeczywisty / oszacowany (użyty) | przelot zrzutowy | "
          "błędy zwolnień wzdłuż / w poprzek [m] | przewidywane błędy trafienia [m]: wiatr rzeczywisty (oszacowany) | "
          "przyziemienie vs NAV_LAND; zatrzymanie | czas misji (przeszukiwania) |")


def _wind(d: dict | None) -> str:
    return "-" if not d else f"{d['speed_ms']:.1f} m/s z {d['from_deg']:.0f}°"


def _f(v, fmt="{:.2f}"):
    return "-" if v is None else fmt.format(v)


def row(rdir: Path) -> str:
    meta = json.loads((rdir / "run_meta.json").read_text())
    res = meta["result"]
    sm = json.loads((rdir / "report_summary.json").read_text()) if (rdir / "report_summary.json").exists() else {}
    ver = res.get("mission_version") or max(int(k) for k in meta.get("missions", {"1": 0}))
    mp = rdir / f"mission_v{ver}.json"
    info = json.loads(mp.read_text())["info"] if mp.exists() else {}
    rels = sm.get("releases") or res.get("releases") or []
    # wynik: status + kryteria
    # report_summary.json: False = kryterium niespełnione, None = nie dotyczy tego lotu (np. zrzut
    # po failsafe)
    keys = ("takeoff_ok", "landing_ok", "disarmed") if sm.get("failsafe_landed") else tuple(CRIT_PL)
    failed = [CRIT_PL[k] for k in keys if sm.get(k) is False]
    fs = ", ".join(f["type"] for f in res.get("failsafe") or [])
    verdict = "brak raportu" if not sm else ("✅ kryteria" if not failed else "❌ " + ", ".join(failed))
    wynik = f"{res.get('status')}; {verdict}" + (f"; failsafe: {fs}" if fs else "")
    cov = "-" if sm.get("coverage_pct") is None else f"{sm['coverage_pct']:.1f}%"
    # wiatr
    sw = (res.get("sitl_wind") or {}).get("true_at_drop_agl")
    wu = (res.get("wind") or {}).get("used")
    est = (res.get("wind") or {}).get("estimate") or {}
    est_s = f"{est['speed_ms']:.1f} m/s z {est['from_deg']:.0f}°" if est.get("n") else "-"
    used_src = "" if not wu else (" (autopilot)" if "autopilot" in wu.get("source", "") else " (config)")
    wind_s = f"{_wind(sw)} / {est_s}; użyty {_wind(wu)}{used_src}"
    # przelot zrzutowy
    d = info.get("drop") or {}
    if d:
        drop_s = (f"{' → '.join(d['order'])}, {d['course_deg']:.0f}°, {d['speed_ms']:g} m/s n.z. / {d['airspeed_ms']:.1f} m/s "
                  f"wzgl. pow." + (", 2 przeloty" if d.get("passes") == 2 else "")
                  + (f" (zmiana z {d['speed_nominal_ms']:g})" if d.get("speed_changed") else "")
                  + ("; zapasowy: " + ", ".join(k for k, v in (info.get("targets_source") or {}).items()
                                                if v == "punkt zapasowy")
                     if any(v == "punkt zapasowy" for v in (info.get("targets_source") or {}).values()) else ""))
    else:
        drop_s = "-"
    rel_s = "; ".join(f"{r.get('target', '?')}: {_f(r.get('along_err_m'), '{:+.2f}')} / {_f(r.get('cross_err_m'), '{:+.2f}')}"
                      for r in rels) or "brak"
    miss_s = "; ".join(f"{r.get('target', '?')}: {_f(r.get('impact_miss_m'))}"
                       + (f" ({r['impact_est']['miss_m']:.2f})" if r.get("impact_est") and r.get("impact_true") else "")
                       for r in rels) or "-"
    # przyziemienie (log autopilota .BIN, a gdy brak - wykrycie programu)
    bs = json.loads((rdir / "bin_summary.json").read_text()) if (rdir / "bin_summary.json").exists() else {}
    if bs.get("touchdown"):
        td, stp = bs["touchdown"], bs.get("stop") or {}
        land_s = (f"{td['vs_navland_along_m']:+.1f} m, oś {td['cross_m']:+.1f} m; stop {stp.get('to_runway_end_m', 0):.0f} m "
                  f"przed końcem")
    else:
        lg = res.get("landing") or {}
        td, stp = lg.get("touchdown") or {}, lg.get("stop") or {}
        tda = (info.get("landing") or {}).get("touchdown_along_m")
        land_s = "-" if not td else (f"{td['along_m'] - tda:+.1f} m, oś {td['cross_m']:+.1f} m" if tda is not None else
                                     f"oś {td['cross_m']:+.1f} m") + (f"; stop {stp['to_runway_end_m']:.0f} m przed końcem"
                                                                     if stp else "")
    t, ts = sm.get("mission_time_s"), sm.get("search_time_s")
    time_s = f"{_f(t, '{:.0f} s')} ({_f(ts, '{:.0f} s')})"
    return f"| {rdir.name} | {wynik} | {cov} | {wind_s} | {drop_s} | {rel_s} | {miss_s} | {land_s} | {time_s} |"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tabela wyników scenariuszy SITL")
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--out", default=str(ETAP2_DIR / "results" / "SCENARIOS.md"))
    ap.add_argument("--title", default="Wyniki scenariuszy SITL (Etap 2)")
    a = ap.parse_args(argv)
    runs = [Path(p) for p in a.runs if p]
    out = Path(a.out)
    out.parent.mkdir(exist_ok=True, parents=True)
    lines = [f"# {a.title}", "",
             "Ten sam kod, różne pliki wejściowe (`etap2/scenarios/`, nakładki `scenarios/overlays/`). Kryteria z "
             "`config.yaml` (sekcja criteria, ustalone przed lotami). Błąd zwolnienia: wzdłuż / w poprzek toru względem "
             "punktu D z planera. Przewidywany błąd trafienia: odległość punktu uderzenia (model balistyczny Etapu 1, "
             "rzeczywisty stan w chwili zwolnienia) od celu przy wietrze rzeczywistym symulatora (SIM_WIND_*), w nawiasie - "
             "przy wietrze oszacowanym, z którym policzono plan. Wiatr oszacowany: średnia wektorowa komunikatu WIND "
             "autopilota z ostatnich 60 s przeszukiwania. Przyziemienie: z logu autopilota (.BIN), wzdłuż osi względem "
             "punktu NAV_LAND i od osi pasa. Czas: od uzbrojenia do końca (w nawiasie przeszukiwanie, czas autopilota).",
             "", HEADER, "|" + "---|" * HEADER.count(" | ") + "---|"]
    for r in runs:
        try:
            lines.append(row(r))
        except Exception as e:
            lines.append(f"| {r.name} | błąd odczytu: {e!r} |" + " |" * (HEADER.count(" | ") - 1))
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nZapisano {out}")


if __name__ == "__main__":
    main()
