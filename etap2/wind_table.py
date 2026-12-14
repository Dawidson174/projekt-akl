"""Tabela przed/po dla poprawek wiatru (pkt 4): python -m etap2.wind_table PRZED1 PO1 [PRZED2 PO2 ...] [--out plik.md]

Argumenty: pary katalogów przebiegów (przed, po). Wszystkie liczby z plików przebiegu (report_summary.json,
run_meta.json, mission_v1.json); kryteria z configu przebiegu, nigdy z tego skryptu.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def row(rdir: Path) -> dict:
    meta, summ, m1 = (json.loads((rdir / f).read_text()) for f in ("run_meta.json", "report_summary.json", "mission_v1.json"))
    res, crit, s = meta["result"], meta["config"]["criteria"], m1["info"]["prefix"]["search"]
    w = (res.get("sitl_wind") or {}).get("sim") or {}
    return {"run": rdir.name, "scenario": Path(meta["input"]).stem, "wind": (w.get("SIM_WIND_SPD", 0.0), w.get("SIM_WIND_DIR", 0.0)),
            "dev": res["takeoff"]["dev_deg"], "dev_max": res["takeoff"]["dev_max_deg"],
            "miss": [r["impact_miss_m"] for r in res["releases"]], "cov": summ["coverage_pct"], "t": summ["search_time_s"],
            "mission_t": summ["mission_time_s"], "R": s["route"]["params"]["turn_radius_m"], "len": s["metrics"]["length_m"],
            "ok": {"dev": summ["takeoff_ok"], "miss": summ["miss_ok"], "cov": summ["coverage_ok"], "t": summ["search_time_ok"]}, "crit": crit}


def table(pairs: list[tuple[dict, dict]]) -> str:
    c = pairs[0][1]["crit"]
    L = [f"| scenariusz | wiatr | | start: odchyłka śr. (maks.) [°], kryt. śr. ±{c['takeoff_heading_tol_deg']:g} | przewidywany błąd zrzutu 1 / 2 "
         f"[m], kryt. ≤ {c['predicted_miss_max_m']:g} | pokrycie [%], kryt. ≥ {c['coverage_min_pct']:g} | czas przeszukiwania [s], kryt. ≤ "
         f"{c['search_time_base_s'] * (1 + c['search_time_increase_max_pct'] / 100):.1f} | "
         f"trasa przeszukiwania [m] (R łuków) | czas misji [s] | przebieg |", "|---|---|---|---|---|---|---|---|---|---|"]
    mark = lambda ok: "" if ok else " ❌"
    for a, b in pairs:
        for tag, r in (("przed", a), ("po", b)):
            sp, fr = r["wind"]
            chg = f" ({100 * (b['t'] / a['t'] - 1):+.0f}%)" if tag == "po" else ""
            L.append(f"| {r['scenario'] if tag == 'przed' else ''} | {(f'{sp:g} m/s z {fr:g}°' if sp else '0') if tag == 'po' else ''} | "
                     f"{tag} | {r['dev']:+.1f} ({r['dev_max']:.1f}){mark(r['ok']['dev'])} | {' / '.join(f'{m:.2f}' for m in r['miss'])}"
                     f"{mark(r['ok']['miss'])} | {r['cov']:.2f}{mark(r['ok']['cov'])} | {r['t']:.1f}{chg}{mark(r['ok']['t'])} | {r['len']:.0f} "
                     f"({r['R']:.1f} m) | {r['mission_t']:.0f} | `{r['run']}` |")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tabela przed/po (wiatr)")
    ap.add_argument("runs", nargs="+", type=Path, help="pary: przed po przed po ...")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if len(a.runs) % 2:
        ap.error("podaj pary przebiegów (przed, po)")
    R = [row(r) for r in a.runs]
    txt = ("# Wiatr: wyniki przed i po poprawkach (pkt 4)\n\nWygenerowane: `python -m etap2.wind_table` z plików przebiegów. Przed: łuki "
           "R = 42,9 m niezależnie od wiatru. Po: `platform.plan_wind_turns` (R = (V+w)²/(g·tan 25°)). Trzymanie samolotu na osi do "
           "uzbrojenia (`sitl.wind.hold_until_arm`) obejmuje wszystkie loty „po” oraz loty „przed” 10-12; lot „przed” 13 był bez "
           "niego. ❌ = kryterium niespełnione.\n\n" + table(list(zip(R[::2], R[1::2]))) + "\n")
    if a.out:
        a.out.write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
