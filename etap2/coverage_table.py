"""Tabela wariantów pokrycia z przebiegów SITL (pkt 3): python -m etap2.coverage_table runs/<A> runs/<B> ... [--out plik.md]

Wszystkie liczby z plików przebiegu (report_summary.json, coverage_diag.json, run_meta.json, mission_v1.json),
kryteria z configu przebiegu (criteria.coverage_min_pct, search_time_base_s, search_time_increase_max_pct).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def autopilot_param(rdir: Path, name: str):
    """Wartość parametru odczytana przez MAVProxy z autopilota w tym przebiegu (autopilot/mav.parm, tylko lokalnie)."""
    f = rdir / "autopilot" / "mav.parm"
    if not f.exists():
        return None
    for line in f.read_text().splitlines():
        a = line.split()
        if len(a) >= 2 and a[0] == name:
            return float(a[1])
    return None


def row(rdir: Path) -> dict:
    meta = json.loads((rdir / "run_meta.json").read_text())
    summ = json.loads((rdir / "report_summary.json").read_text())
    diag = json.loads((rdir / "coverage_diag.json").read_text()) if (rdir / "coverage_diag.json").exists() else {}
    m1 = json.loads((rdir / "mission_v1.json").read_text())
    s = m1["info"]["prefix"]["search"]
    rp = s["route"]["params"]
    crit = meta["config"]["criteria"]
    base = crit.get("search_time_base_s", 283.5)
    lim_pct = crit.get("search_time_increase_max_pct", 20.0)
    t = summ.get("search_time_s")
    cov = summ.get("coverage_pct")
    return {"run": rdir.name, "overlays": ", ".join(meta["config"].get("overlays", [])) or "(config.yaml)",
            "status": meta["result"].get("status"), "lanes": s["metrics"]["lanes"], "length_m": s["metrics"]["length_m"],
            "loop_R": rp.get("loop_radius_m", rp["turn_radius_m"]), "edge_m": rp.get("edge_margin_m", 0.0),
            "entry_m": rp.get("turn_margin_entry_m", rp["turn_margin_m"]), "overlap": rp["overlap_cross"],
            "extra": meta["config"]["sitl"].get("extra_params") or {}, "l1d": autopilot_param(rdir, "NAVL1_DAMPING"),
            "coverage": cov, "holes": diag.get("holes_m2"), "cat": diag.get("by_category_m2", {}),
            "cause": diag.get("by_cause_m2", {}), "t": t, "t_pct": None if t is None else 100 * (t / base - 1),
            "dev": diag.get("deviation", {}), "banked": diag.get("in_zone_banked_pct"),
            "ok": (cov is not None and cov >= crit.get("coverage_min_pct", 99.0)) and (t is not None and t <= base * (1 + lim_pct / 100)),
            "mission_ok": all(summ.get(k) for k in ("takeoff_ok", "releases_ok", "miss_ok", "landing_ok", "disarmed"))}


def _l1(r):
    return "-" if r["l1d"] is None else f"{r['l1d']:.2f}"


def table(rows: list[dict]) -> str:
    L = ["| przebieg | nakładki | pasy (nakładanie poprz.) | trasa planu [m] | R pętli [m] | zapas krawędzi / prosta wejścia [m] | NAVL1_DAMPING w autopilocie | "
         "pokrycie [%] | dziury [m²]: brzeg długi / krótki / środek | czas przeszukiwania [s] (Δ) | odchyłka w pętlach śr./maks. [m] | "
         "odchyłka nad strefą 95% / maks. [m] | ślad nad strefą z przechyleniem > 10° [%] | misja | kryteria pkt 3 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        c, d = r["cat"], r["dev"]
        L.append(f"| `{r['run']}` | {r['overlays']} | {r['lanes']} ({100 * r['overlap']:.0f}%) | {r['length_m']:.0f} | {r['loop_R']:.1f} | "
                 f"{r['edge_m']:.1f} / {r['entry_m']:.0f} | {_l1(r)} | "
                 f"**{r['coverage']:.2f}** | {r['holes']:.0f}: {c.get('long', 0):.0f} / {c.get('short', 0):.0f} / {c.get('inner', 0):.0f} | "
                 f"{r['t']:.1f} ({r['t_pct']:+.1f}%) | {d.get('turns_mean_m', float('nan')):.1f} / {d.get('turns_max_m', float('nan')):.1f} | "
                 f"{d.get('legs_in_zone_p95_m', float('nan')):.1f} / {d.get('legs_in_zone_max_m', float('nan')):.1f} | "
                 f"{r['banked']:.1f} | {'OK' if r['mission_ok'] else 'NIE'} ({r['status']}) | {'✅' if r['ok'] else '❌'} |")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tabela wariantów pokrycia z przebiegów SITL")
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    md = table([row(Path(r)) for r in a.run_dirs])
    if a.out:
        Path(a.out).write_text(md + "\n")
    print(md)


if __name__ == "__main__":
    main()
