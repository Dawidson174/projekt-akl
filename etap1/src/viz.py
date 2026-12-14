"""Wizualizacja: interaktywna mapa HTML (folium) + statyczny PNG (matplotlib, podkład z kafli
ortofoto Esri World Imagery, jeśli dostępny; bez sieci - sam rysunek wektorowy)."""
from __future__ import annotations

import io
import math
from pathlib import Path

import numpy as np

from .logger import get_logger

log = get_logger("viz")
CLS_COLOR = {"mannequin": "red", "tent": "dodgerblue"}
CLS_PL = {"mannequin": "człowiek (manekin)", "tent": "namiot"}
ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"


def _arrow(lat, lon, heading_deg, frame, length=12.0):
    n, e = frame.to_ne(lat, lon)
    h = math.radians(heading_deg)
    pts = []
    for a in (150, -150):
        hh = h + math.radians(a)
        pts.append(frame.to_latlon(n + length * math.cos(hh) * 0.6, e + length * math.sin(hh) * 0.6))
    return [[float(p[0]), float(p[1])] for p in (pts[0], (lat, lon), pts[1])]


LEGEND = [  # (klucz grupy, opis, rodzaj znacznika, kolor, styl linii, grubość)
    ("zone", "strefa przeszukiwania", "line", "yellow", "solid", 3),
    ("track", "przelot zarejestrowany (dron, Etap 1)", "line", "white", "solid", 5),
    ("search", "planowana trasa przeszukiwania (stałopłat)", "line", "deepskyblue", "solid", 3),
    ("turns", "zakręty trasy przeszukiwania (Dubins)", "line", "orange", "dashed", 2),
    ("end", "koniec przeszukiwania", "dot", "black", "", 0),
    ("dets", "detekcje (człowiek / namiot)", "dot", "", "", 0),
    ("targets", "cele z okręgami niepewności (R95, CEP50)", "ring", "crimson", "", 0),
    ("fallback", "punkty zapasowe (failsafe)", "ring", "orange", "", 0),
    ("approach", "planowane dojście (Dubins)", "line", "magenta", "dashed", 3),
    ("droppass", "przelot zrzutowy (jedna prosta)", "line", "lime", "solid", 8),
    ("drops", "punkty zwolnienia D1 / D2", "dot", "green", "", 0),
    ("impacts", "tor ładunku i punkt uderzenia", "line", "orange", "solid", 2)]


def _split(lat, lon, mask):
    """Odcinki ciągłe (lista list [lat, lon]) tam, gdzie mask == True."""
    out, cur = [], []
    for la, lo, m in zip(lat, lon, mask):
        if m:
            cur.append([float(la), float(lo)])
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [c for c in out if len(c) > 1]


def _swatch(kind, col, st, w):
    if kind == "line":
        shadow = "box-shadow:0 0 0 1px #333;" if col == "white" else ""
        return (f"<span style='display:inline-block;width:34px;height:0;vertical-align:middle;margin:0 6px;"
                f"border-top:{w}px {st} {col};{shadow}'></span>")
    if kind == "ring":
        return (f"<span style='display:inline-block;width:12px;height:12px;border:2px solid {col};"
                f"border-radius:50%;vertical-align:middle;margin:0 17px 0 13px;box-sizing:border-box'></span>")
    return (f"<span style='display:inline-block;width:12px;height:12px;background:{col};border-radius:50%;"
            f"vertical-align:middle;margin:0 17px 0 13px;box-shadow:0 0 0 1px #333'></span>")


def folium_map(out: Path, zone, track, search_end, geo_dets, targets, plan, frame, title: str,
               fallback: dict | None = None, search_route: dict | None = None):
    import folium
    c = np.mean(np.array(zone), axis=0)
    m = folium.Map(location=[float(c[0]), float(c[1])], zoom_start=18, max_zoom=21, tiles=None)
    folium.TileLayer(ESRI, attr="Esri World Imagery", name="Ortofoto (Esri)", max_zoom=21,
                     max_native_zoom=19).add_to(m)
    folium.TileLayer("OpenStreetMap", name="OSM", max_zoom=21, max_native_zoom=19).add_to(m)

    groups = {}  # klucz legendy -> FeatureGroup (włączana/wyłączana z legendy)

    def G(key, name):
        groups[key] = folium.FeatureGroup(name, overlay=True, control=False).add_to(m)
        return groups[key]

    folium.Polygon(zone, color="yellow", weight=3, fill=True, fill_opacity=0.05,
                   tooltip="Strefa przeszukiwania").add_to(G("zone", "Strefa przeszukiwania"))
    if search_route:
        fs = G("search", "Planowana trasa przeszukiwania (stałopłat)")
        ft = G("turns", "Zakręty trasy przeszukiwania (Dubins)")
        mt = search_route.get("metrics", {})
        tip = (f"Planowana trasa przeszukiwania stałopłata ({search_route['pattern']}): "
               f"{mt.get('length_m', 0):.0f} m, {mt.get('flight_time_s', 0):.0f} s, pokrycie {mt.get('coverage_pct', 0):.1f}%")
        leg = np.array(search_route["leg"])
        for seg in _split(search_route["lat"], search_route["lon"], leg):
            folium.PolyLine(seg, color="deepskyblue", weight=3, opacity=0.95, tooltip=tip).add_to(fs)
        for seg in _split(search_route["lat"], search_route["lon"], ~leg):
            folium.PolyLine(seg, color="orange", weight=2, dash_array="6", opacity=0.9,
                            tooltip="Zakręt trasy przeszukiwania (Dubins, zdjęcia ukośne)").add_to(ft)
    fg = G("track", "Przelot zarejestrowany (dron, Etap 1)")
    pts = track[["lat", "lon"]].values.tolist()
    folium.PolyLine(pts, color="black", weight=7, opacity=0.6).add_to(fg)
    folium.PolyLine(pts, color="white", weight=4, opacity=0.95,
                    tooltip="Przelot zarejestrowany (dron wielowirnikowy, Etap 1)").add_to(fg)
    for _, r in track.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=2, color="white" if r.usable else "gray", fill=True,
                            tooltip=f"{r.file} AGL {r.agl_m:.1f} m" +
                                    ("" if r.usable else f" ODRZUCONE: {r.reject_reason}")).add_to(fg)
    folium.Marker(search_end, tooltip="Koniec przeszukiwania (start dojścia do przelotu zrzutowego)",
                  icon=folium.Icon(color="black", icon="flag")).add_to(G("end", "Koniec przeszukiwania"))
    fd = G("dets", "Detekcje")
    for _, r in geo_dets.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=3, color=CLS_COLOR[r.class_name],
                            fill=True, fill_opacity=0.9 if r.get("status", "") == "target" else 0.3,
                            weight=1, tooltip=f"{r.class_name} {r.conf:.2f} {r.file} "
                                              f"sigma={r.sigma_m:.1f} m [{r.get('status', '')}]").add_to(fd)
    fc = G("targets", "Cele i niepewność")
    for t in targets:
        col = CLS_COLOR[t["class"]]
        folium.Circle([t["lat"], t["lon"]], radius=t["r95_m"], color=col, weight=2, fill=False,
                      tooltip=f"R95 {t['r95_m']:.1f} m").add_to(fc)
        folium.Circle([t["lat"], t["lon"]], radius=t["cep50_m"], color=col, weight=1, fill=True,
                      fill_opacity=0.2, tooltip=f"CEP50 {t['cep50_m']:.1f} m").add_to(fc)
        folium.Marker([t["lat"], t["lon"]], icon=folium.Icon(color="red" if t["class"] == "mannequin" else "blue",
                                                            icon="screenshot"),
                      tooltip=f"CEL {CLS_PL[t['class']]}: {t['lat']:.7f}, {t['lon']:.7f}; "
                              f"obs={t['n_obs']} conf_max={t['conf_max']:.2f}").add_to(fc)
    if fallback:
        ffb = G("fallback", "Punkty zapasowe")
        for k, v in fallback.items():
            folium.CircleMarker(v, radius=5, color="orange", fill=False,
                                tooltip=f"Punkt zapasowy ({k})").add_to(ffb)
    if plan:
        fa = G("approach", "Planowane dojście")
        folium.PolyLine(np.c_[plan["approach_lat"], plan["approach_lon"]].tolist(), color="magenta", weight=3,
                        dash_array="8", tooltip=f"Planowane dojście: {plan['maneuver']}").add_to(fa)
        fp = G("droppass", "Przelot zrzutowy")
        fdr = G("drops", "Punkty zwolnienia")
        fim = G("impacts", "Tor ładunku i punkt uderzenia")
        folium.PolyLine([[plan["entry_lat"], plan["entry_lon"]], [plan["exit_lat"], plan["exit_lon"]]],
                        color="lime", weight=8, opacity=0.9,
                        tooltip=f"Przelot zrzutowy: kurs {plan['course_deg']:.1f}°, V={plan['speed_ms']} m/s, "
                                f"odstęp zwolnień {plan['release_interval_s']:.2f} s").add_to(fp)
        folium.PolyLine(_arrow(plan["exit_lat"], plan["exit_lon"], plan["course_deg"], frame), color="lime",
                        weight=5).add_to(fp)
        folium.CircleMarker([plan["entry_lat"], plan["entry_lon"]], radius=6, color="black", fill=True,
                            fill_color="lime", tooltip=f"Wejście na prostą ({plan['straight_before_m']:.0f} m przed D1)"
                            ).add_to(fp)
        for d in plan["drops"]:
            folium.Marker([d["lat"], d["lon"]], icon=folium.Icon(color="green", icon="download"),
                          tooltip=f"D{d['seq']} - ZRZUT ({CLS_PL[d['target']]}): {d['lat']:.7f}, {d['lon']:.7f}, "
                                  f"{d['alt_agl_m']:.1f} m AGL / {d['alt_msl_m']:.1f} m MSL, kurs "
                                  f"{d['course_deg']:.1f}°, V={d['speed_ms']} m/s").add_to(fdr)
            folium.PolyLine([[d["lat"], d["lon"]], [d["impact_lat"], d["impact_lon"]]], color="orange",
                            weight=2, tooltip="Tor ładunku (rzut na ziemię)").add_to(fim)
            folium.CircleMarker([d["impact_lat"], d["impact_lon"]], radius=4, color="orange", fill=True,
                                tooltip=f"Punkt uderzenia D{d['seq']} ({d['impact_target_dist_m']:.2f} m od celu)"
                                ).add_to(fim)
    folium.LayerControl(collapsed=True).add_to(m)  # tylko podkład (ortofoto / OSM)

    dets_col = f"linear-gradient(90deg, {CLS_COLOR['mannequin']} 50%, {CLS_COLOR['tent']} 50%)"
    legend = [(k, lab, kind, dets_col if k == "dets" else col, st, w) for k, lab, kind, col, st, w in LEGEND]
    add_toggle_legend(m, groups, legend, f"<b>{title}</b> - czerwony: człowiek, niebieski: namiot")
    m.save(str(out))
    log.info(f"Mapa HTML: {out}")


def add_toggle_legend(m, groups: dict, legend: list, title_html: str | None = None) -> None:
    """Interaktywna legenda mapy folium: kliknięcie pozycji włącza/wyłącza warstwę (używana też w Etapie 2).

    groups - {klucz: FeatureGroup} dodane do mapy z control=False; legend - lista (klucz, opis, rodzaj znacznika
    'line'|'ring'|'dot', kolor CSS, styl linii, grubość) - pozycje bez warstwy w groups są pomijane;
    title_html - opcjonalny pasek tytułu u góry mapy."""
    import folium
    rows = ""
    for key, lab, kind, col, st, w in legend:
        if key not in groups:
            continue
        sw = _swatch(kind, col, st, w)
        rows += (f"<label style='display:block;cursor:pointer;white-space:nowrap'>"
                 f"<input type='checkbox' checked onchange=\"aklToggle('{key}', this.checked)\" "
                 f"style='vertical-align:middle;margin:0'>{sw}{lab}</label>")
    registry = ", ".join(f"'{k}': {g.get_name()}" for k, g in groups.items())
    # skrypt trafia do pliku PRZED definicją mapy i warstw, więc rejestr budujemy dopiero przy kliknięciu
    js = (f"function aklLayers() {{ return {{{registry}}}; }}\n"
          f"function aklToggle(k, on) {{ var l = aklLayers()[k]; if (!l) return; "
          f"if (on) {{ {m.get_name()}.addLayer(l); }} else {{ {m.get_name()}.removeLayer(l); }} }}\n"
          f"function aklAll(on) {{ var cb = document.querySelectorAll('#akl-legend input[type=checkbox]'); "
          f"cb.forEach(function(c) {{ if (c.checked !== on) {{ c.checked = on; c.dispatchEvent(new Event('change')); }} }}); }}\n")
    m.get_root().script.add_child(folium.Element(js))
    title = (f"<div style='position:fixed;top:10px;left:50px;z-index:9999;background:white;padding:6px 10px;"
             f"border-radius:4px;font:14px sans-serif'>{title_html}</div>") if title_html else ""
    m.get_root().html.add_child(folium.Element(
        title +
        f"<div id='akl-legend' style='position:fixed;bottom:24px;left:10px;z-index:9999;"
        f"background:rgba(255,255,255,0.94);padding:8px 10px;border-radius:4px;font:12px sans-serif;"
        f"line-height:1.75;box-shadow:0 1px 4px rgba(0,0,0,0.4)'>"
        f"<b>Legenda</b> <span style='font-size:11px;color:#555'>(kliknij, aby włączyć / wyłączyć)</span>"
        f"<div style='margin:2px 0 4px'><a href='#' onclick='aklAll(true);return false'>wszystko</a> · "
        f"<a href='#' onclick='aklAll(false);return false'>nic</a></div>{rows}</div>"))


# ----------------------------------------------------------------------------- PNG
def _tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def _fetch_background(lat_min, lat_max, lon_min, lon_max, z=19, cache_dir: Path | None = None):
    import requests
    from PIL import Image
    x0, y1 = _tile_xy(lat_min, lon_min, z)
    x1, y0 = _tile_xy(lat_max, lon_max, z)
    tx = range(int(x0), int(x1) + 1)
    ty = range(int(y0), int(y1) + 1)
    if len(tx) * len(ty) > 120:
        return None
    img = Image.new("RGB", (256 * len(tx), 256 * len(ty)))
    for i, x in enumerate(tx):
        for j, y in enumerate(ty):
            f = cache_dir / f"{z}_{x}_{y}.jpg" if cache_dir else None
            if f and f.exists():
                t = Image.open(f)
            else:
                r = requests.get(ESRI.format(z=z, x=x, y=y), timeout=15,
                                 headers={"User-Agent": "akl-etap1-student-project"})
                r.raise_for_status()
                t = Image.open(io.BytesIO(r.content))
                if f:
                    f.parent.mkdir(parents=True, exist_ok=True)
                    t.save(f)
            img.paste(t, (256 * i, 256 * j))

    def inv(x, y):
        n = 2 ** z
        lon = x / n * 360 - 180
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
        return lat, lon
    la_top, lo_left = inv(tx[0], ty[0])
    la_bot, lo_right = inv(tx[-1] + 1, ty[-1] + 1)
    return np.asarray(img), (lo_left, lo_right, la_bot, la_top)


def static_png(out: Path, zone, track, search_end, geo_dets, targets, plan, title: str,
               cache_dir: Path | None = None, search_route: dict | None = None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.patheffects as pe
    import matplotlib.pyplot as plt
    from matplotlib.patches import Ellipse

    lats = [p[0] for p in zone] + [search_end[0]] + list(track.lat)
    lons = [p[1] for p in zone] + [search_end[1]] + list(track.lon)
    if plan:
        lats += list(plan["path_lat"])
        lons += list(plan["path_lon"])
    if search_route:
        lats += list(search_route["lat"])
        lons += list(search_route["lon"])
    pad_lat, pad_lon = 0.00012, 0.0002
    la0, la1, lo0, lo1 = min(lats) - pad_lat, max(lats) + pad_lat, min(lons) - pad_lon, max(lons) + pad_lon
    coslat = math.cos(math.radians((la0 + la1) / 2))
    fig, ax = plt.subplots(figsize=(15, 15 * (la1 - la0) / ((lo1 - lo0) * coslat) + 1.2))
    try:
        bg = _fetch_background(la0, la1, lo0, lo1, cache_dir=cache_dir)
        if bg is not None:
            ax.imshow(bg[0], extent=bg[1], zorder=0)
    except Exception as e:  # brak sieci
        log.warning(f"Brak podkładu mapowego do PNG: {e}")
    z = np.array(zone + [zone[0]])
    ax.plot(z[:, 1], z[:, 0], "-", color="yellow", lw=2.5, label="strefa przeszukiwania", zorder=1)
    if search_route:
        leg = np.array(search_route["leg"])
        sla, slo = np.array(search_route["lat"]), np.array(search_route["lon"])
        ax.plot(np.where(leg, slo, np.nan), np.where(leg, sla, np.nan), "-", color="deepskyblue", lw=2.2,
                label="planowana trasa przeszukiwania (stałopłat)", zorder=2)
        ax.plot(np.where(~leg, slo, np.nan), np.where(~leg, sla, np.nan), "--", color="orange", lw=1.3,
                label="  zakręty trasy przeszukiwania (Dubins)", zorder=2)
    halo = [pe.Stroke(linewidth=5.5, foreground="black", alpha=0.7), pe.Normal()]
    ax.plot(track.lon, track.lat, "-", color="white", lw=3.2, path_effects=halo,
            label="przelot zarejestrowany (dron)", zorder=3)
    ax.plot(track[~track.usable].lon, track[~track.usable].lat, "x", color="gray", ms=4,
            label="zdjęcia odrzucone", zorder=3)
    ax.plot(search_end[1], search_end[0], "k*", ms=18, mec="white", label="koniec przeszukiwania", zorder=7)
    for cls, col in CLS_COLOR.items():
        g = geo_dets[geo_dets.class_name == cls]
        if len(g):
            st = g.get("status", "target")
            ax.scatter(g.lon, g.lat, s=14, c=col, alpha=np.where(st == "target", 0.9, 0.35), edgecolors="none",
                       label=f"detekcje: {CLS_PL[cls]}", zorder=4)
    mlat = 1 / 111320.0
    mlon = 1 / (111320.0 * coslat)
    for t in targets:
        col = CLS_COLOR[t["class"]]
        for r, ls in ((t["r95_m"], "-"), (t["cep50_m"], ":")):
            ax.add_patch(Ellipse((t["lon"], t["lat"]), 2 * r * mlon, 2 * r * mlat, fill=False, ec=col, lw=2,
                                 ls=ls, zorder=5))
        ax.plot(t["lon"], t["lat"], "P", color=col, ms=14, mec="white", zorder=8)
        ax.annotate(f"{CLS_PL[t['class']]}\n{t['lat']:.6f}, {t['lon']:.6f}\nR95={t['r95_m']:.1f} m",
                    (t["lon"], t["lat"]), xytext=(25, -85) if t["class"] == "mannequin" else (-200, -85),
                    textcoords="offset points", color="white", fontsize=8, bbox=dict(fc=col, alpha=0.75), zorder=9,
                    arrowprops=dict(arrowstyle="-", color=col, lw=1))
    if plan:
        ax.plot(plan["approach_lon"], plan["approach_lat"], "--", color="magenta", lw=2.4,
                label="planowane dojście", zorder=6)
        ax.plot([plan["entry_lon"], plan["exit_lon"]], [plan["entry_lat"], plan["exit_lat"]], "-", color="lime",
                lw=7, alpha=0.85, solid_capstyle="butt", label=f"przelot zrzutowy (kurs {plan['course_deg']:.0f}°)",
                zorder=6)
        ax.annotate("", xy=(plan["exit_lon"], plan["exit_lat"]),
                    xytext=(0.6 * plan["exit_lon"] + 0.4 * plan["entry_lon"], 0.6 * plan["exit_lat"] + 0.4 * plan["entry_lat"]),
                    arrowprops=dict(arrowstyle="-|>", color="darkgreen", lw=2.5, mutation_scale=25), zorder=7)
        ax.plot(plan["entry_lon"], plan["entry_lat"], "o", color="lime", ms=9, mec="black", zorder=8,
                label=f"wejście na prostą ({plan['straight_before_m']:.0f} m przed D1)")
        offsets = [(-90, 55), (-240, 45)]
        for k, d in enumerate(plan["drops"]):
            ax.annotate("", xy=(d["impact_lon"], d["impact_lat"]), xytext=(d["lon"], d["lat"]),
                        arrowprops=dict(arrowstyle="->", color="orange", lw=2), zorder=8)
            ax.plot(d["lon"], d["lat"], "v", color="lime", ms=13, mec="black", zorder=9,
                    label="punkty zwolnienia D1, D2" if k == 0 else None)
            ax.plot(d["impact_lon"], d["impact_lat"], "o", color="orange", ms=7, mec="black", zorder=9,
                    label="przewidywane punkty uderzenia" if k == 0 else None)
            ax.annotate(f"D{d['seq']} ({CLS_PL[d['target']]}{', ZAPASOWY' if d.get('fallback_target') else ''})\n"
                        f"{d['lat']:.6f}, {d['lon']:.6f}\n{d['alt_agl_m']:.0f} m AGL, kurs {d['course_deg']:.0f}°, "
                        f"{d['speed_ms']:.0f} m/s",
                        (d["lon"], d["lat"]), xytext=offsets[k % 2], textcoords="offset points", fontsize=8,
                        bbox=dict(fc="lime", alpha=0.8), zorder=10, arrowprops=dict(arrowstyle="-", color="lime", lw=1))
    ax.set_xlim(lo0, lo1)
    ax.set_ylim(la0, la1)
    ax.set_aspect(1 / coslat)
    ax.set_xlabel("długość geogr. [°]")
    ax.set_ylabel("szerokość geogr. [°]")
    sub = ""
    if plan:
        sub = (f"\nprzelot zrzutowy: kurs {plan['course_deg']:.1f}°, {plan['speed_ms']:.0f} m/s, odstęp zwolnień "
               f"{plan['release_interval_s']:.2f} s, kolejność {' → '.join(CLS_PL[o] for o in plan['order'])}")
    ax.set_title(title + sub)
    ax.legend(loc="lower right", fontsize=8, framealpha=0.85)
    ax.ticklabel_format(useOffset=False)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    log.info(f"Mapa PNG: {out}")


# ----------------------------------------------------------------------------- trasa przeszukiwania
def _footprint_xy(route, k, ph):
    p = route.params
    La, Lc = p.footprint_along_m / 2, p.footprint_cross_m / 2
    c, s = math.cos(ph["th"][k]), math.sin(ph["th"][k])
    pts = [(a, b) for a, b in ((La, Lc), (La, -Lc), (-La, -Lc), (-La, Lc))]
    return [(ph["cx"][k] + a * c - b * s, ph["cy"][k] + a * s + b * c) for a, b in pts]


def search_plan_png(out: Path, route, cache_dir: Path | None = None):
    """Trasa przeszukiwania stałopłata na ortofoto: pasy, zakręty, kadry użyteczne/ukośne, pokrycie."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly

    from .search_planner import PATTERN_PL, coverage_grid, photos
    z, p, m = route.zone, route.params, route.metrics
    ph = photos(route)
    gx, gy, inside, cov, _ = coverage_grid(route, ph)
    smp = route.sample(2.0)
    la, lo = route.latlon(smp["x"], smp["y"])
    zl = z.corners_latlon
    lats, lons = np.r_[la, zl[:, 0]], np.r_[lo, zl[:, 1]]
    pad_lat, pad_lon = 0.00015, 0.00025
    la0, la1, lo0, lo1 = lats.min() - pad_lat, lats.max() + pad_lat, lons.min() - pad_lon, lons.max() + pad_lon
    coslat = math.cos(math.radians((la0 + la1) / 2))
    fig, ax = plt.subplots(figsize=(14, 14 * (la1 - la0) / ((lo1 - lo0) * coslat) + 1.2))
    try:
        bg = _fetch_background(la0, la1, lo0, lo1, cache_dir=cache_dir)
        if bg is not None:
            ax.imshow(bg[0], extent=bg[1], zorder=0)
    except Exception as e:
        log.warning(f"Brak podkładu mapowego do PNG: {e}")
    for k in np.flatnonzero(ph["useful"]):
        xy = _footprint_xy(route, k, ph)
        a, b = route.latlon([q[0] for q in xy], [q[1] for q in xy])
        ax.add_patch(MPoly(np.c_[b, a], closed=True, fc="cyan", ec="cyan", alpha=0.07, lw=0.4, zorder=1))
    hole = inside & ~cov
    if hole.any():
        a, b = route.latlon(gx[hole], gy[hole])
        ax.plot(b, a, "s", color="red", ms=1.5, label="strefa niepokryta", zorder=2)
    zz = np.r_[zl, zl[:1]]
    ax.plot(zz[:, 1], zz[:, 0], "-", color="yellow", lw=2.5, label="strefa przeszukiwania", zorder=3)
    leg = smp["role"] == "leg"
    for mask, kw in ((~leg, dict(color="orange", lw=1.8, ls="--", label="zakręty Dubinsa (R = %.1f m)" % route.R)),
                     (leg, dict(color="deepskyblue", lw=3, label="proste pasy (zdjęcia użyteczne)"))):
        xs, ys = np.where(mask, lo, np.nan), np.where(mask, la, np.nan)
        ax.plot(xs, ys, zorder=4, **kw)
    pa, po = route.latlon(ph["x"], ph["y"])
    ax.plot(po[ph["useful"]], pa[ph["useful"]], "o", color="lime", ms=3.5, mec="black", mew=0.4, zorder=5,
            label=f"kadr użyteczny (przechylenie ≤ {p.max_useful_bank_deg:.0f}°): {int(ph['useful'].sum())}")
    ax.plot(po[~ph["useful"]], pa[~ph["useful"]], "x", color="red", ms=4, zorder=5,
            label=f"kadr ukośny w zakręcie (nie liczony): {int((~ph['useful']).sum())}")
    for l in route.legs:
        a, b = route.latlon([l["start"][0]], [l["start"][1]])
        ax.annotate(str(l["idx"]), (b[0], a[0]), color="white", fontsize=10, weight="bold", ha="center",
                    va="center", bbox=dict(boxstyle="circle", fc="navy", alpha=0.85), zorder=6)
    (sa,), (so,) = route.latlon([route.start_pose()[0]], [route.start_pose()[1]])
    ex, ey, _ = route.end_pose()
    (ea,), (eo,) = route.latlon([ex], [ey])
    (ca,), (co,) = route.latlon([0.0], [0.0])
    ax.plot(co, ca, "P", color="magenta", ms=14, mec="white", zorder=7, label="środek strefy (przelot pasa 0)")
    ax.plot(so, sa, "^", color="white", ms=12, mec="black", zorder=7, label="początek przeszukiwania")
    ax.plot(eo, ea, "*", color="black", ms=18, mec="white", zorder=7, label="koniec przeszukiwania")
    ax.set_xlim(lo0, lo1)
    ax.set_ylim(la0, la1)
    ax.set_aspect(1 / coslat)
    ax.ticklabel_format(useOffset=False)
    ax.set_xlabel("długość geogr. [°]")
    ax.set_ylabel("szerokość geogr. [°]")
    ax.set_title(f"Planowana trasa przeszukiwania (stałopłat): {PATTERN_PL.get(route.pattern, route.pattern)}\n"
                 f"pokrycie {m['coverage_pct']:.1f}%, trasa {m['length_m']:.0f} m, {m['flight_time_s']:.0f} s przy "
                 f"{p.speed_ms:.0f} m/s, {m['photos_total']} zdjęć ({m['photos_useful']} użytecznych), "
                 f"{m['turns_omega']} pętli łza/omega z {m['turns']} zakrętów")
    ax.legend(loc="lower right", fontsize=8, framealpha=0.85)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    log.info(f"Mapa trasy przeszukiwania: {out}")


def search_compare_png(out: Path, routes):
    """Porównanie wzorców w układzie strefy (x wzdłuż osi, y w poprzek) - bez podkładu."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .search_planner import PATTERN_PL
    n = len(routes)
    fig, axs = plt.subplots(n, 1, figsize=(11, 3.6 * n))
    axs = np.atleast_1d(axs)
    for ax, r in zip(axs, routes):
        z, m = r.zone, r.metrics
        zz = np.r_[z.poly, z.poly[:1]]
        ax.fill(zz[:, 0], zz[:, 1], color="khaki", alpha=0.5, label="strefa")
        smp = r.sample(1.0)
        leg = smp["role"] == "leg"
        ax.plot(np.where(~leg, smp["x"], np.nan), np.where(~leg, smp["y"], np.nan), "--", color="darkorange", lw=1.2,
                label="zakręty")
        ax.plot(np.where(leg, smp["x"], np.nan), np.where(leg, smp["y"], np.nan), "-", color="tab:blue", lw=2.2,
                label="pasy")
        for l in r.legs:
            ax.annotate(str(l["idx"]), l["start"][:2], color="white", fontsize=8, ha="center", va="center",
                        bbox=dict(boxstyle="circle", fc="navy"))
        ax.plot(0, 0, "P", color="magenta", ms=10)
        ax.set_aspect("equal")
        ax.set_title(f"{PATTERN_PL.get(r.pattern, r.pattern)}: {m['length_m']:.0f} m, {m['flight_time_s']:.0f} s, "
                     f"pokrycie {m['coverage_pct']:.1f}%, środek po {m['t_center_s']:.0f} s, pętle łza/omega "
                     f"{m['turns_omega']}/{m['turns']}", fontsize=10)
        ax.set_xlabel("x wzdłuż osi strefy [m]")
        ax.set_ylabel("y [m]")
        ax.grid(alpha=0.3)
    axs[0].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)
    log.info(f"Porównanie wzorców: {out}")
