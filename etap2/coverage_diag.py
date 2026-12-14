"""Diagnoza pokrycia strefy z RZECZYWISTEGO śladu (log autopilota .BIN): gdzie są dziury i skąd się biorą.

    python -m etap2.coverage_diag runs/<przebieg> [runs/<przebieg> ...]

Wyjście w katalogu przebiegu: coverage_holes.png (mapa dziur w układzie strefy), deviation_along_path.png (odchyłka
od trasy wzdłuż drogi lotu z zaznaczonymi pętlami), coverage_diag.json (liczby). Wywoływane też z report.make_report;
warstwa dziur trafia wtedy na map.html.

Metoda (wszystko z rzeczywistego śladu, plan jest tylko odniesieniem):
- kadry jak w report.actual_coverage: co photo_spacing_m drogi wzdłuż śladu, środek kadru przesunięty o
  AGL*tan(przechylenie); do pokrycia liczą się tylko kadry z |przechyleniem| <= max_useful_bank_deg;
- dziura = komórka siatki strefy niepokryta żadnym takim kadrem. Przyczyna komórki:
  "przechylenie" - pokryłby ją kadr, gdyby liczyć też kadry z większym przechyleniem (samolot był nad nią, ale
  w zakręcie / korekcie), "położenie" - nie pokrywa jej żaden kadr (samolot nie przeleciał wystarczająco blisko);
- miejsce: brzeg długi (pasy skrajne, w odległości <= połowy szerokości kadru od krawędzi), brzeg krótki (końce
  pasów, <= długość kadru od krawędzi: wejście w strefę po pętli / wyjście ze strefy), środek;
- odchyłka: każdy punkt śladu dopasowany do CIĄGŁEJ trasy planu (łuki, nie łamana punktów misji) z postępem
  monotonicznym (okno wokół poprzedniego dopasowania), żeby punkt nie przeskakiwał na sąsiedni pas 18 m obok.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from .e1 import get_logger, sp

log = get_logger("coverage")

CAT_PL = {"long": "brzeg długi (pasy skrajne)", "short": "brzeg krótki (końce pasów)", "inner": "środek strefy"}


# ------------------------------------------------------------------------------------------------ ślad i kadry
def track_zone_xy(zone, track):
    """Ślad (lat/lon) -> układ strefy (x wzdłuż pasów, y w poprzek)."""
    n, e = zone.frame.to_ne(track["lat"].values, track["lon"].values)
    xy = zone.to_zone(np.asarray(e, float), np.asarray(n, float))
    return xy[:, 0], xy[:, 1]


def frames_from_track(zone, p, track):
    """Kadry co photo_spacing_m drogi wzdłuż śladu (interpolacja), jak report.actual_coverage. Kamera jest sztywno
    związana z kadłubem, więc kadr (dłuższy bok wzdłuż osi samolotu) i przesunięcie od przechylenia liczone są
    względem ODCHYLENIA (yaw), gdy ślad je zawiera; przy wietrze bocznym oś samolotu różni się od kierunku śladu
    o kąt znoszenia. Bez kolumny yaw - kierunek śladu (jak przed pkt 4)."""
    x, y = track_zone_xy(zone, track)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    sq = np.arange(0, s[-1], p.photo_spacing_m)
    xi, yi = np.interp(sq, s, x), np.interp(sq, s, y)
    th_trk = np.arctan2(np.gradient(yi), np.gradient(xi))
    if "yaw" in track.columns and track["yaw"].notna().all():
        yw = np.interp(sq, s, np.unwrap(np.radians(track["yaw"].astype(float).values)))
        th = (np.pi / 2 - yw) - zone.axis                       # kurs lotniczy -> kąt w układzie strefy
    else:
        th = th_trk
    crab = np.degrees(np.angle(np.exp(1j * (th_trk - th))))     # odchylenie - kurs nad ziemią [deg]
    roll = np.interp(sq, s, track["roll"].values)
    agl = np.interp(sq, s, track["agl_nmt"].astype(float).values)
    sh = agl * np.tan(np.radians(roll))
    return {"x": xi, "y": yi, "th": th, "th_track": th_trk, "crab_deg": crab, "roll": roll, "agl": agl, "s": sq,
            "t": sq / p.speed_ms, "useful": np.abs(roll) <= p.max_useful_bank_deg,
            "cx": xi - sh * np.sin(th), "cy": yi + sh * np.cos(th)}


def coverage(zone, p, ph):
    """Siatka pokrycia (etap1 coverage_grid): kadry użyteczne i - dla diagnozy - wszystkie kadry."""
    route = SimpleNamespace(zone=zone, params=p)
    gx, gy, inside, cov, _ = sp.coverage_grid(route, ph)
    _, _, _, cov_all, _ = sp.coverage_grid(route, dict(ph, useful=np.ones_like(ph["useful"])))
    return gx, gy, inside, cov, cov_all


# ------------------------------------------------------------------------------------------------ dziury
def _edges(zone):
    P = np.asarray(zone.poly, float)
    A, B = P, np.roll(P, -1, axis=0)
    d = B - A
    ang = np.arctan2(d[:, 1], d[:, 0])
    return A, B, np.abs(np.cos(ang)) >= math.cos(math.radians(45))      # True: krawędź równoległa do pasów (długa)


def _dist_to_edges(X, Y, A, B):
    """Odległość punktów (X, Y) od każdej krawędzi: (n_pkt, n_kraw)."""
    P = np.c_[X, Y][:, None, :]
    AB = (B - A)[None]
    t = np.clip(((P - A[None]) * AB).sum(-1) / np.maximum((AB ** 2).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(P - (A[None] + t[..., None] * AB), axis=-1)


def classify_cells(zone, p, X, Y):
    """Kategoria komórek: long / short / inner (patrz opis modułu)."""
    A, B, is_long = _edges(zone)
    D = _dist_to_edges(X, Y, A, B)
    k = np.argmin(D, axis=1)
    d = D[np.arange(len(X)), k]
    lg = is_long[k]
    cat = np.where(lg & (d <= p.footprint_cross_m / 2), "long",
                   np.where(~lg & (d <= p.footprint_along_m), "short", "inner"))
    return cat, d


def lane_context(route, x, y):
    """Najbliższy pas (po y) i - przy końcu pasa - połączenie (pętla/zawrót) na tym końcu: wejście albo wyjście."""
    legs = route.legs
    i = int(np.argmin([abs(l["y"] - y) for l in legs]))
    l = legs[i]
    xs, xe = l["start"][0], l["end"][0]
    at_start = abs(x - xs) < abs(x - xe)
    conn = None
    if at_start and i > 0:
        conn = ("wejście", route.conns[i - 1])
    elif not at_start and i < len(legs) - 1:
        conn = ("wyjście", route.conns[i])
    return i, conn


def conn_label(c):
    return f"{c['word']} {c['turning_deg']:.0f}° ({'pętla' if c['kind'] != 'zawrót' else 'zawrót'})"


def hole_components(zone, route, p, gx, gy, inside, cov, cov_all, min_area_m2=1.0):
    from scipy import ndimage
    g = p.coverage_grid_m
    holes = inside & ~cov
    lab, n = ndimage.label(holes, structure=np.ones((3, 3)))
    X, Y = gx[holes], gy[holes]
    cat, dist = classify_cells(zone, p, X, Y)
    catg = np.full(gx.shape, "", dtype=object)
    catg[holes] = cat
    comps = []
    for k in range(1, n + 1):
        m = lab == k
        area = float(m.sum() * g * g)
        if area < min_area_m2:
            continue
        cx, cy = float(gx[m].mean()), float(gy[m].mean())
        cats, cnt = np.unique(catg[m].astype(str), return_counts=True)
        main_cat = str(cats[np.argmax(cnt)])
        lane, conn = lane_context(route, cx, cy)
        comps.append({"area_m2": area, "x": cx, "y": cy, "x_range": [float(gx[m].min()), float(gx[m].max())],
                      "y_range": [float(gy[m].min()), float(gy[m].max())], "category": main_cat,
                      "cause_bank_m2": float((m & cov_all).sum() * g * g),
                      "cause_position_m2": float((m & ~cov_all).sum() * g * g),
                      "lane": lane, "lane_offset_m": float(route.legs[lane]["y"]),
                      "end": None if conn is None else conn[0],
                      "conn": None if conn is None else {"to_leg": conn[1]["to_leg"], "label": conn_label(conn[1])}})
    comps.sort(key=lambda c: -c["area_m2"])
    tot_in = float(inside.sum() * g * g)
    by_cat = {c: float((catg == c).sum() * g * g) for c in ("long", "short", "inner")}
    by_cause = {"bank": float((holes & cov_all).sum() * g * g), "position": float((holes & ~cov_all).sum() * g * g)}
    cross = {}
    for c in ("long", "short", "inner"):
        mc = catg == c
        cross[c] = {"bank": float((mc & cov_all).sum() * g * g), "position": float((mc & ~cov_all).sum() * g * g)}
    return {"zone_area_m2": tot_in, "holes_m2": float(holes.sum() * g * g), "by_category_m2": by_cat,
            "by_cause_m2": by_cause, "category_x_cause_m2": cross, "components": comps}, holes


def hole_outlines(gx, gy, holes):
    """Kontury dziur (układ strefy) do rysowania na mapie."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if not holes.any():
        return []
    fig, ax = plt.subplots()
    cs = ax.contour(gx, gy, holes.astype(float), levels=[0.5])
    polys = [poly for path in cs.get_paths() for poly in path.to_polygons() if len(poly) >= 3]
    plt.close(fig)
    return polys


# ------------------------------------------------------------------------------------------------ odchyłka
def match_to_route(smp, x, y, back_m=20.0, ahead_m=60.0, init_m=300.0):
    """Dopasowanie punktów śladu do ciągłej trasy z postępem monotonicznym. Zwraca indeksy próbek trasy."""
    S, X, Y = smp["s"], smp["x"], smp["y"]
    idx = np.empty(len(x), int)
    s_prev = None
    for k in range(len(x)):
        if s_prev is None:
            lo, hi = 0, max(1, int(np.searchsorted(S, init_m)))
        else:
            lo = int(np.searchsorted(S, s_prev - back_m))
            hi = max(lo + 1, int(np.searchsorted(S, s_prev + ahead_m)))
        j = lo + int(np.argmin((X[lo:hi] - x[k]) ** 2 + (Y[lo:hi] - y[k]) ** 2))
        idx[k] = j
        s_prev = S[j]
    return idx


def deviation(route, x, y):
    smp = route.sample(1.0)
    j = match_to_route(smp, x, y)
    dx, dy = x - smp["x"][j], y - smp["y"][j]
    th = smp["th"][j]
    dev = -np.sin(th) * dx + np.cos(th) * dy                       # + = na lewo od trasy
    return dev, j, smp


def turn_stats(route, smp, j, dev, roll, x, y, zone, p):
    """Statystyki odchyłki w każdym połączeniu (pętla/zawrót) i na początku następnego pasa (wejście w strefę)."""
    seg = smp["seg"][j]
    out = []
    inz = zone.contains(x, y)
    for ci, c in enumerate(route.conns):
        leg = c["to_leg"]
        tsegs = [i for i, g in enumerate(route.segs) if g.role == "turn" and g.idx == leg]
        lsegs = [i for i, g in enumerate(route.segs) if g.role == "leg" and g.idx == leg]
        mt = np.isin(seg, tsegs)
        ml = np.isin(seg, lsegs)
        if not mt.any():
            continue
        # początek pasa: od wejścia na pas do wejścia nad strefę (prosta entry_margin_m) + długość kadru
        l = route.legs[leg]
        s_leg0 = route.segs[lsegs[0]].s0
        s_zone = s_leg0 + p.entry_margin_m
        mz = ml & (smp["s"][j] <= s_zone + p.footprint_along_m)
        mzz = ml & inz & (np.abs(roll) > p.max_useful_bank_deg)
        out.append({"to_leg": leg, "label": conn_label(c), "kind": c["kind"], "length_m": c["length_m"],
                    "turn_dev_mean_m": float(np.abs(dev[mt]).mean()), "turn_dev_max_m": float(np.abs(dev[mt]).max()),
                    "turn_roll_abs_max_deg": float(np.abs(roll[mt]).max()),
                    "turn_roll_at_limit_pct": float(100 * (np.abs(roll[mt]) >= 29.0).mean()),
                    "entry_dev_max_m": float(np.abs(dev[mz]).max()) if mz.any() else None,
                    "entry_dev_at_zone_m": float(dev[ml][np.argmin(np.abs(smp["s"][j][ml] - s_zone))]) if ml.any() else None,
                    "entry_roll_at_zone_deg": float(roll[ml][np.argmin(np.abs(smp["s"][j][ml] - s_zone))]) if ml.any() else None,
                    "leg_samples_in_zone_banked": int(mzz.sum()),
                    "leg_offset_m": float(l["y"])})
    return out


# ------------------------------------------------------------------------------------------------ wykresy
def holes_png(out, zone, route, ph, gx, gy, inside, cov, cov_all, x, y, roll, res, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    p = route.params
    holes = inside & ~cov
    img = np.zeros(gx.shape)
    img[inside & cov] = 1
    img[holes & cov_all] = 2
    img[holes & ~cov_all] = 3
    img[~inside] = np.nan
    fig, ax = plt.subplots(figsize=(15, 6.8))
    cmap = ListedColormap(["#ffffff", "#cfe8c4", "#f4a261", "#d62828"])
    ax.imshow(img, origin="lower", extent=(gx.min() - .5, gx.max() + .5, gy.min() - .5, gy.max() + .5),
              cmap=cmap, vmin=-0.5, vmax=3.5, interpolation="nearest", zorder=1)
    P = np.vstack([zone.poly, zone.poly[:1]])
    ax.plot(P[:, 0], P[:, 1], color="goldenrod", lw=2, zorder=3)
    smp = route.sample(2.0)
    lbl = f"trasa planu (łuki R = {p.radius_m:.1f} m" + (f", pętle R = {p.loop_radius_m:.1f} m)" if p.loop_bank_deg else ")")
    ax.plot(smp["x"], smp["y"], color="#1d70b8", lw=1, ls="--", zorder=4, label=lbl)
    ax.plot(x, y, color="black", lw=0.9, zorder=5, label="ślad (.BIN), |przechylenie| ≤ %.0f°" % p.max_useful_bank_deg)
    b = np.abs(roll) > p.max_useful_bank_deg
    ax.scatter(x[b], y[b], s=2, color="#e76f51", zorder=6, label="ślad, |przechylenie| > %.0f°" % p.max_useful_bank_deg)
    for l in route.legs:
        ax.annotate(f"pas {l['idx']}", (l["start"][0], l["y"]), fontsize=8, color="#1d70b8", ha="center",
                    va="bottom", zorder=7)
    for c in res["components"][:8]:
        ax.annotate(f"{c['area_m2']:.0f} m²", (c["x"], c["y"]), xytext=(0, 9), textcoords="offset points",
                    fontsize=8, color="#7a0000", ha="center", zorder=8,
                    arrowprops=dict(arrowstyle="-", color="#7a0000", lw=0.6))
    from matplotlib.patches import Patch
    h, lbl = ax.get_legend_handles_labels()
    h += [Patch(color="#cfe8c4"), Patch(color="#f4a261"), Patch(color="#d62828")]
    lbl += ["pokryte", "dziura: samolot nad nią, ale |przechylenie| > %.0f°" % p.max_useful_bank_deg,
            "dziura: żaden kadr (położenie)"]
    ax.legend(h, lbl, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, fontsize=8, frameon=False)
    pad = 120
    ax.set_xlim(zone.x_min - pad, zone.x_max + pad)
    ax.set_ylim(zone.y_min - 75, zone.y_max + 75)
    ax.set_aspect("equal")
    ax.set_xlabel("x wzdłuż pasów [m]")
    ax.set_ylabel("y w poprzek [m]")
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


def deviation_png(out, route, smp, j, dev, roll, x, y, zone, p, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    seg = smp["seg"][j]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(15, 6.5), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    # tło: połączenia (pętle / zawroty) i przelot nad strefą
    inz = zone.contains(x, y)
    for ax in (a1, a2):
        ax.fill_between(d, 0, 1, where=inz, transform=ax.get_xaxis_transform(), color="#cfe8c4", alpha=0.5, lw=0)
    for c in route.conns:
        tsegs = [i for i, g in enumerate(route.segs) if g.role == "turn" and g.idx == c["to_leg"]]
        m = np.isin(seg, tsegs)
        if not m.any():
            continue
        d0, d1 = d[m].min(), d[m].max()
        col = "#f4a261" if c["kind"] != "zawrót" else "#e9c46a"
        for ax in (a1, a2):
            ax.axvspan(d0, d1, color=col, alpha=0.35, lw=0)
        a1.text((d0 + d1) / 2, 0.98, f"→ pas {c['to_leg']}\n{conn_label(c)}", transform=a1.get_xaxis_transform(),
                ha="center", va="top", fontsize=7)
    a1.plot(d, dev, color="black", lw=1)
    a1.axhline(0, color="grey", lw=0.6)
    for v in (p.footprint_cross_m / 2 - p.footprint_cross_m * p.overlap_cross / 2,):
        a1.axhline(v, color="#d62828", lw=0.6, ls=":")
        a1.axhline(-v, color="#d62828", lw=0.6, ls=":")
    a1.set_ylabel("odchyłka od trasy [m]\n(+ = na lewo)")
    a1.set_title(title, fontsize=10)
    a2.plot(d, roll, color="#1d70b8", lw=1)
    for v, ls in ((p.max_useful_bank_deg, ":"), (p.turn_bank_deg, "--"), (30.0, "-")):
        a2.axhline(v, color="grey", lw=0.6, ls=ls)
        a2.axhline(-v, color="grey", lw=0.6, ls=ls)
    a2.set_ylabel("przechylenie [°]")
    a2.set_xlabel("droga wzdłuż śladu od początku spirali [m]   (tło: zielone = nad strefą, pomarańczowe = pętla, "
                  "żółte = zawrót)")
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ całość
def search_route(world, info):
    """Trasa przeszukiwania użyta w misji (ta sama konfiguracja, wiatr przed startem i kierunek pierwszego pasa)."""
    return mission_builder_for(world, info)._route(info["prefix"]["search"]["start_heading_deg"])


def mission_builder_for(world, info):
    """Budowniczy z wiatrem przed startem zapisanym w misji (od niego zależy promień łuków i proste poza strefą)."""
    from .mission_builder import MissionBuilder
    from .wind import Wind
    b = MissionBuilder(world)
    w = ((info.get("prefix") or {}).get("takeoff") or {}).get("wind")
    if w:
        b.wind_pre = Wind(float(w["speed_ms"]), float(w["from_deg"]), w.get("source", "misja"))
    return b


def analyze(rdir, world, cfg, info, btrack, write=True) -> dict:
    """Pełna diagnoza dla przebiegu: liczby (dict) + pliki PNG/JSON. btrack - ślad z .BIN (report.track_from_bin)."""
    rdir = Path(rdir)
    route = search_route(world, info)
    zone, p = route.zone, route.params
    air = btrack[(btrack["state"].isin(["SEARCH", "DROP_UPDATE"])) & (btrack["alt_rel"] > 10)].reset_index(drop=True)
    if len(air) < 10:
        return {}
    x, y = track_zone_xy(zone, air)
    roll = air["roll"].values
    ph = frames_from_track(zone, p, air)
    gx, gy, inside, cov, cov_all = coverage(zone, p, ph)
    res, holes = hole_components(zone, route, p, gx, gy, inside, cov, cov_all)
    res["coverage_pct"] = float(100 * (cov & inside).sum() / inside.sum())
    res["coverage_all_frames_pct"] = float(100 * (cov_all & inside).sum() / inside.sum())
    dev, j, smp = deviation(route, x, y)
    seg_role = smp["role"][j]
    res["deviation"] = {
        "turns_mean_m": float(np.abs(dev[seg_role == "turn"]).mean()),
        "turns_max_m": float(np.abs(dev[seg_role == "turn"]).max()),
        "legs_mean_m": float(np.abs(dev[seg_role == "leg"]).mean()),
        "legs_max_m": float(np.abs(dev[seg_role == "leg"]).max()),
        "legs_in_zone_mean_m": float(np.abs(dev[(seg_role == "leg") & zone.contains(x, y)]).mean()),
        "legs_in_zone_p95_m": float(np.percentile(np.abs(dev[(seg_role == "leg") & zone.contains(x, y)]), 95)),
        "legs_in_zone_max_m": float(np.abs(dev[(seg_role == "leg") & zone.contains(x, y)]).max()),
    }
    inz = zone.contains(x, y)
    res["in_zone_banked_pct"] = float(100 * (np.abs(roll[inz]) > p.max_useful_bank_deg).mean())
    # znoszenie (pkt 4, wiatr): pasy nad strefą w każdym kierunku - kąt znoszenia (odchylenie - kurs nad ziemią),
    # prędkość nad ziemią, średnia odchyłka od pasa (+ = w lewo); kadry nad strefą - kąt znoszenia
    segs = smp["seg"][j]
    dirs = np.array([route.legs[route.segs[g].idx]["dir"] if route.segs[g].role == "leg" else 0 for g in segs])
    has = {c: (c in air.columns and air[c].notna().all()) for c in ("yaw", "course", "groundspeed")}
    crab_s = (((air["yaw"] - air["course"] + 180) % 360) - 180).values if has["yaw"] and has["course"] else None
    by_dir = []
    for dv in (1, -1):
        m = (seg_role == "leg") & inz & (dirs == dv)
        if not m.any():
            continue
        by_dir.append({"heading_deg": float(zone.heading_deg(0.0 if dv > 0 else math.pi)), "samples": int(m.sum()),
                       "dev_mean_m": float(dev[m].mean()), "dev_abs_p95_m": float(np.percentile(np.abs(dev[m]), 95)),
                       "crab_mean_deg": float(crab_s[m].mean()) if crab_s is not None else None,
                       "groundspeed_mean_ms": float(air["groundspeed"].values[m].mean()) if has["groundspeed"] else None,
                       "roll_abs_mean_deg": float(np.abs(roll[m]).mean())})
    fz = ph["useful"] & np.array([zone.contains(a, b) for a, b in zip(ph["x"], ph["y"])])
    res["drift"] = {"legs_by_direction": by_dir,
                    "frames_in_zone_crab_mean_deg": float(ph["crab_deg"][fz].mean()) if fz.any() else None,
                    "frames_in_zone_crab_abs_max_deg": float(np.abs(ph["crab_deg"][fz]).max()) if fz.any() else None,
                    "frames_oriented_by": "yaw" if has["yaw"] else "kierunek śladu"}
    res["turns"] = turn_stats(route, smp, j, dev, roll, x, y, zone, p)
    # skrajne pasy: odchyłka w poprzek na zewnątrz strefy / do środka (dziury przy brzegu długim)
    outer = []
    for l in route.legs:
        if abs(l["y"]) < max(abs(q["y"]) for q in route.legs) - 1e-6:
            continue
        lsegs = [i for i, g in enumerate(route.segs) if g.role == "leg" and g.idx == l["idx"]]
        m = np.isin(smp["seg"][j], lsegs) & inz
        if m.any():
            outward = dev[m] * np.sign(l["y"]) * (1 if l["dir"] > 0 else -1)   # + = na zewnątrz strefy
            edge_gap = (zone.y_max if l["y"] > 0 else -zone.y_min) - (abs(l["y"]) + p.footprint_cross_m / 2)
            outer.append({"lane": l["idx"], "offset_m": l["y"], "footprint_beyond_edge_m": float(-edge_gap),
                          "inward_dev_max_m": float(max(0.0, -outward.min())), "inward_dev_mean_m": float(np.mean(-outward))})
    res["outer_lanes"] = outer
    res["route"] = {"length_m": route.length_m, "lanes": len(route.legs), "radius_m": p.radius_m,
                    "turn_margin_m": p.turn_margin_m, "lane_offsets_m": [l["y"] for l in route.legs]}
    res["_outlines_latlon"] = [np.c_[zone.to_latlon(P[:, 0], P[:, 1])].tolist() for P in hole_outlines(gx, gy, holes)]
    if write:
        title = (f"{rdir.name}: pokrycie {res['coverage_pct']:.2f}% (wszystkie kadry: {res['coverage_all_frames_pct']:.2f}%), "
                 f"dziury {res['holes_m2']:.0f} m² z {res['zone_area_m2']:.0f} m² - brzeg długi "
                 f"{res['by_category_m2']['long']:.0f}, brzeg krótki {res['by_category_m2']['short']:.0f}, środek "
                 f"{res['by_category_m2']['inner']:.0f} m²; przyczyna: przechylenie {res['by_cause_m2']['bank']:.0f}, "
                 f"położenie {res['by_cause_m2']['position']:.0f} m²")
        holes_png(rdir / "coverage_holes.png", zone, route, ph, gx, gy, inside, cov, cov_all, x, y, roll, res, title)
        deviation_png(rdir / "deviation_along_path.png", route, smp, j, dev, roll, x, y, zone, p,
                      f"{rdir.name}: odchyłka śladu (.BIN) od ciągłej trasy planu i przechylenie wzdłuż drogi lotu "
                      f"(pętle: średnio {res['deviation']['turns_mean_m']:.1f} m, maks. {res['deviation']['turns_max_m']:.1f} m; "
                      f"pasy nad strefą: średnio {res['deviation']['legs_in_zone_mean_m']:.1f} m, maks. "
                      f"{res['deviation']['legs_in_zone_max_m']:.1f} m)")
        (rdir / "coverage_diag.json").write_text(json.dumps({k: v for k, v in res.items() if not k.startswith("_")},
                                                            indent=1, default=float))
    return res


def summary_lines(res: dict) -> list[str]:
    """Fragment raportu (markdown)."""
    if not res:
        return []
    c, b, cc = res["by_category_m2"], res["by_cause_m2"], res["category_x_cause_m2"]
    L = ["", "### Dziury w pokryciu (diagnoza: `coverage_holes.png`, `deviation_along_path.png`, `coverage_diag.json`)", "",
         f"Dziury: **{res['holes_m2']:.0f} m²** z {res['zone_area_m2']:.0f} m² strefy. Gdyby liczyć także kadry przy "
         f"większym przechyleniu, pokrycie wyniosłoby {res['coverage_all_frames_pct']:.2f}%.", "",
         "| miejsce | razem [m²] | przyczyna: przechylenie [m²] | przyczyna: położenie [m²] |", "|---|---|---|---|"]
    for k in ("long", "short", "inner"):
        L.append(f"| {CAT_PL[k]} | {c[k]:.0f} | {cc[k]['bank']:.0f} | {cc[k]['position']:.0f} |")
    L.append(f"| **razem** | **{res['holes_m2']:.0f}** | {b['bank']:.0f} | {b['position']:.0f} |")
    L += ["", "Największe dziury:", "", "| m² | miejsce | pas (offset) | koniec pasa / połączenie | przechylenie / położenie [m²] |",
          "|---|---|---|---|---|"]
    for h in res["components"][:8]:
        conn = f"{h['end']}: → pas {h['conn']['to_leg']} {h['conn']['label']}" if h["conn"] else "-"
        L.append(f"| {h['area_m2']:.0f} | {CAT_PL[h['category']]} | {h['lane']} ({h['lane_offset_m']:+.1f} m) | {conn} | "
                 f"{h['cause_bank_m2']:.0f} / {h['cause_position_m2']:.0f} |")
    d = res["deviation"]
    L += ["", f"Odchyłka od ciągłej trasy planu: połączenia (pętle, zawroty) średnio {d['turns_mean_m']:.1f} m, maks. "
          f"{d['turns_max_m']:.1f} m; pasy nad strefą średnio {d['legs_in_zone_mean_m']:.1f} m, 95% ≤ "
          f"{d['legs_in_zone_p95_m']:.1f} m, maks. {d['legs_in_zone_max_m']:.1f} m. Próbki śladu nad strefą z "
          f"|przechyleniem| > progu: {res['in_zone_banked_pct']:.1f}%.", "",
          "| połączenie → pas | odchyłka w połączeniu śr./maks. [m] | przechylenie na limicie [% czasu] | "
          "odchyłka / przechylenie na wejściu nad strefę [m / °] | maks. odchyłka do końca pierwszego kadru [m] |",
          "|---|---|---|---|---|"]
    for t in res["turns"]:
        e = "-" if t["entry_dev_at_zone_m"] is None else f"{t['entry_dev_at_zone_m']:+.1f} / {t['entry_roll_at_zone_deg']:+.1f}"
        L.append(f"| → {t['to_leg']} ({t['leg_offset_m']:+.1f} m): {t['label']} | {t['turn_dev_mean_m']:.1f} / "
                 f"{t['turn_dev_max_m']:.1f} | {t['turn_roll_at_limit_pct']:.0f} | {e} | "
                 f"{_f(t['entry_dev_max_m'])} |")
    dr = res.get("drift") or {}
    if dr.get("legs_by_direction"):
        L += ["", f"Znoszenie na pasach nad strefą (kadry obracane wg: {dr['frames_oriented_by']}; kąt znoszenia kadrów "
              f"nad strefą średnio {_f(dr['frames_in_zone_crab_mean_deg'], '{:+.1f}')}°, maks. "
              f"|{_f(dr['frames_in_zone_crab_abs_max_deg'])}|°):", "",
              "| pasy kursem | próbek | kąt znoszenia śr. [°] | V nad ziemią śr. [m/s] | odchyłka od pasa śr. [m] (+ = w lewo) | "
              "|odchyłka| 95% [m] | |przechylenie| śr. [°] |", "|---|---|---|---|---|---|---|"]
        for b in dr["legs_by_direction"]:
            L.append(f"| {b['heading_deg']:.0f}° | {b['samples']} | {_f(b['crab_mean_deg'], '{:+.1f}')} | "
                     f"{_f(b['groundspeed_mean_ms'])} | {b['dev_mean_m']:+.1f} | {b['dev_abs_p95_m']:.1f} | "
                     f"{b['roll_abs_mean_deg']:.1f} |")
    return L


def _f(v, f="{:.1f}"):
    return "-" if v is None else f.format(v)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Diagnoza pokrycia strefy z rzeczywistego śladu (.BIN)")
    ap.add_argument("run_dirs", nargs="+")
    a = ap.parse_args(argv)
    from .report import _load, track_from_bin
    from .world import build_world, load_input
    for rd in a.run_dirs:
        rdir = Path(rd)
        meta, events, track, mission = _load(rdir)
        cfg = meta["config"]
        cfg["_dir"] = str(Path(__file__).resolve().parent)
        world = build_world(cfg, load_input(rdir / "mission_input.yaml"))
        bt = track_from_bin(rdir, world, events)
        res = analyze(rdir, world, cfg, mission["info"], bt)
        print("\n".join([f"# {rdir.name}", f"pokrycie {res.get('coverage_pct', float('nan')):.2f}%"] + summary_lines(res)))


if __name__ == "__main__":
    main()
