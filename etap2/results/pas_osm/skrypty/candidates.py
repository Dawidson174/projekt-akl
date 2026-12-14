"""Kandydaci pasa (narożniki WGS84) + mapy porównawcze. argv: overpass.json ortho_dir out_dir"""
import io, json, math, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))  # Projekt_AKL/
import numpy as np, requests
from pyproj import Transformer
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
osm = json.load(open(sys.argv[1])); od, out = sys.argv[2], sys.argv[3]
M = json.load(open(f"{od}/markers.json")); ME = json.load(open(f"{od}/measure.json"))
F = Transformer.from_crs("EPSG:4326", "EPSG:2180", always_xy=True); B = Transformer.from_crs("EPSG:2180", "EPSG:4326", always_xy=True)
xy = lambda la, lo: np.array(F.transform(lo, la))
def ll(p): lo, la = B.transform(p[0], p[1]); return [round(la, 7), round(lo, 7)]
W, u, v = (np.array(M[k]) for k in ("W", "u", "v"))
P = lambda s, t: W + s * u + t * v
ways = {e["id"]: e for e in osm["elements"] if e["type"] == "way"}
line = np.array([xy(p["lat"], p["lon"]) for p in ways[191827720]["geometry"]])
# --- A: oś OSM + width (cała nawierzchnia, dawny pas wojskowy) - dokładnie wg metody "oś + szerokość"
uA = (line[0] - line[-1]) / np.linalg.norm(line[0] - line[-1]); vA = np.array([-uA[1], uA[0]])
A = [line[-1] + 15 * vA, line[0] + 15 * vA, line[0] - 15 * vA, line[-1] - 15 * vA]
# --- B: ten sam asfalt między progami 10L i 28R (pasy poprzeczne na ortofoto); oś = długi odcinek osi OSM (węzły 2-3)
a, b = line[3], line[2]; uB = (b - a) / np.linalg.norm(b - a); vB = np.array([-uB[1], uB[0]])
def on_axis(s):                                   # punkt osi OSM (odcinek 2-3) o rzucie s w układzie W/u
    q = P(s, 0.0); return a + ((q - a) @ uB) * uB
s10, s28 = ME["bars"][0], ME["bars"][1]
T10, T28 = on_axis(s10), on_axis(s28)
Bc = [T10 + 15 * vB, T28 + 15 * vB, T28 - 15 * vB, T10 - 15 * vB]
# --- C: trawiasty 10R/28L ze znaków brzegowych (nie ma go w OSM)
g = ME["grass"]; tN = lambda s: np.polyval(g["north"], s); tS = lambda s: np.polyval(g["south"], s)
C = [P(g["s_west"], tN(g["s_west"])), P(g["s_east"], tN(g["s_east"])), P(g["s_east"], tS(g["s_east"])), P(g["s_west"], tS(g["s_west"]))]
arp = xy(52 + 14 / 60 + 6.33 / 3600, 16 + 14 / 60 + 27.51 / 3600)
def desc(c):
    c = np.array(c); L = (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[3])) / 2; Wd = (np.linalg.norm(c[3] - c[0]) + np.linalg.norm(c[2] - c[1])) / 2
    d = c[1] - c[0]; hd = (math.degrees(math.atan2(d[0], d[1])) + 0) % 360   # kurs w EPSG:2180 (x=E, y=N) ~ kurs geograficzny (zbieżność < 0.5 deg)
    cen = c.mean(0); return {"length_m": round(L, 1), "width_m": round(Wd, 1), "axis_deg_2180": round(hd % 180, 2),
                            "center": ll(cen), "center_to_ARP_m": round(float(np.linalg.norm(cen - arp)), 1)}
cands = {
  "A": {"name": "asfalt 10L/28R - cała nawierzchnia (dawny pas wojskowy)", "corners": [ll(p) for p in A],
        "source": "OSM way 191827720 (aeroway=runway, ref=10/28, width=30, length=2250): końce osi +- 15 m",
        "note": "obejmuje przesunięte progi: 372 m na zachodzie (OSM way 839820213) i ~736 m na wschodzie (tylko ortofoto)"},
  "B": {"name": "asfalt 10L/28R - obecna droga startowa (między progami)", "corners": [ll(p) for p in Bc],
        "source": "oś i szerokość: OSM way 191827720 (width=30); progi 10L i 28R: poprzeczne pasy progów na ortofotomapie GUGiK "
                  "(próg 10L zgodny z granicą OSM way 839820213 displaced_threshold)",
        "note": "środek = ARP z rejestru lotnisk cywilnych ULC (poz. 63, kod 2A)"},
  "C": {"name": "trawiasty 10R/28L", "corners": [ll(p) for p in C],
        "source": "nie ma w OSM - narożniki z białych znaków brzegowych na ortofotomapie GUGiK (48 znaków krawędzi, odstęp ~49 m)",
        "note": "równoległy do asfaltu, oś ~105 m na południe"}}
for k, c in cands.items():
    c.update(desc({"A": A, "B": Bc, "C": C}[k]))
    print(k, c["name"], c["length_m"], "x", c["width_m"], "m; środek", c["center"], "do ARP", c["center_to_ARP_m"], "m"); print("   ", c["corners"])
zone = [[52.2385992, 16.2327826], [52.2379620, 16.2361719], [52.2389828, 16.2366769], [52.2396200, 16.2332876]]
targets = {"mannequin": [52.2384917, 16.2358389], "tent": [52.2386840, 16.2342993]}
fallback = {"mannequin": [52.2389503, 16.2338824], "tent": [52.2386317, 16.2355771]}
json.dump({"candidates": cands, "ARP": ll(arp), "measure": ME, "osm_timestamp": osm["osm3s"]["timestamp_osm_base"],
           "attribution": "dane OSM (c) OpenStreetMap contributors, ODbL; ortofotomapa (c) GUGiK"},
          open(f"{out}/runway_candidates.json", "w"), indent=1, ensure_ascii=False)
# ------------------------------------------------------------------ mapa statyczna na ortofoto
allp = np.vstack(A + Bc + C + [xy(*p) for p in zone])
x0, y0 = allp.min(0) - 120; x1, y1 = allp.max(0) + 120; res = 1.0
prm = {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "Raster", "STYLES": "", "SRS": "EPSG:2180",
       "BBOX": f"{x0},{y0},{x1},{y1}", "WIDTH": int((x1 - x0) / res), "HEIGHT": int((y1 - y0) / res), "FORMAT": "image/jpeg"}
r = requests.get("https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/HighResolution", params=prm,
                 headers={"User-Agent": "student-uav-project-runway-check/1.0"}, timeout=180)
img = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"))
fig, ax = plt.subplots(figsize=(18, 18 * (y1 - y0) / (x1 - x0) + 1.2))
ax.imshow(img, extent=(x0, x1, y0, y1))
sty = {"A": ("yellow", "--", 1.6), "B": ("lime", "-", 2.6), "C": ("deepskyblue", "-", 2.0)}
for k, cc in (("A", A), ("B", Bc), ("C", C)):
    Q = np.vstack(cc + [cc[0]]); col, ls, lw = sty[k]
    ax.plot(Q[:, 0], Q[:, 1], color=col, ls=ls, lw=lw, label=f"{k}: {cands[k]['name']} ({cands[k]['length_m']:.0f} x {cands[k]['width_m']:.0f} m)")
Z = np.array([xy(*p) for p in zone + zone[:1]]); ax.plot(Z[:, 0], Z[:, 1], color="orange", lw=2, label="strefa przeszukiwania")
for k, p in targets.items():
    q = xy(*p); ax.plot(*q, marker="*", ms=14, color="red" if k == "mannequin" else "dodgerblue", mec="k",
                        label="manekin (od prowadzącego)" if k == "mannequin" else "namiot (Etap 1, zdjecia2)")
for k, p in fallback.items():
    q = xy(*p); ax.plot(*q, marker="o", ms=8, mfc="none", mec="orange", mew=2)
ax.plot(*arp, marker="P", ms=13, color="white", mec="k", label="ARP z rejestru ULC (52°14'06,33\"N 16°14'27,51\"E)")
mk = np.array([[m["x"], m["y"]] for m in M["markers"] if -175 < m["t"] < -40 and 300 < m["s"] < 1650 and m["area_m2"] < 8])
ax.plot(mk[:, 0], mk[:, 1], "w.", ms=3, label="wykryte znaki brzegowe pasa trawiastego")
for s, lab in ((s10, "próg 10L"), (s28, "próg 28R")):
    q = P(s, 22); ax.annotate(lab, q, color="white", fontsize=10, ha="center", fontweight="bold")
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.legend(loc="lower left", fontsize=9, framealpha=0.9)
ax.set_title("Lotnisko Kąkolewo (EPPG): kandydaci pasa na ortofotomapie GUGiK (EPSG:2180, 1 m/px). "
             "Dane OSM © OpenStreetMap contributors (ODbL)", fontsize=11)
ax.set_xlabel("x PUWG 1992 [m]"); ax.set_ylabel("y PUWG 1992 [m]")
fig.tight_layout(); fig.savefig(f"{out}/runway_candidates.png", dpi=85); plt.close(fig)
# ------------------------------------------------------------------ mapa interaktywna (folium)
import folium
c0 = np.mean([ll(p) for p in allp], axis=0)
m = folium.Map(location=c0.tolist(), zoom_start=16, max_zoom=21, tiles=None)
folium.raster_layers.WmsTileLayer(url="https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/StandardResolution",
    layers="Raster", fmt="image/jpeg", transparent=False, version="1.3.0", name="Ortofotomapa GUGiK (WMS)",
    attr="Ortofotomapa © GUGiK", overlay=False, control=True, max_zoom=21).add_to(m)
folium.TileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                 attr="Esri World Imagery", name="Esri World Imagery", max_zoom=21, max_native_zoom=19).add_to(m)
folium.TileLayer("OpenStreetMap", name="OpenStreetMap", max_zoom=21, max_native_zoom=19).add_to(m)
for k, cc in (("A", A), ("B", Bc), ("C", C)):
    c = cands[k]; col = {"A": "yellow", "B": "lime", "C": "deepskyblue"}[k]
    fg = folium.FeatureGroup(f"{k}: {c['name']}", show=True).add_to(m)
    tip = (f"<b>{k}: {c['name']}</b><br>{c['length_m']:.0f} x {c['width_m']:.0f} m, oś {c['axis_deg_2180']:.1f}°/"
           f"{(c['axis_deg_2180'] + 180) % 360:.1f}°<br>środek {c['center'][0]:.7f}, {c['center'][1]:.7f} "
           f"({c['center_to_ARP_m']:.0f} m od ARP)<br>źródło: {c['source']}<br>{c['note']}<br>narożniki: {c['corners']}")
    folium.Polygon([ll(p) for p in cc], color=col, weight=4 if k == "B" else 3, dash_array="8" if k == "A" else None,
                   fill=True, fill_opacity=0.12, tooltip=folium.Tooltip(tip, max_width=500)).add_to(fg)
    for i, p in enumerate(cc):
        folium.CircleMarker(ll(p), radius=4, color=col, fill=True, tooltip=f"{k} narożnik {i + 1}: {ll(p)}").add_to(fg)
fo = folium.FeatureGroup("OSM: obiekty pasa (oś, obrys, przesunięty próg)", show=False).add_to(m)
for wid, col in ((191827720, "red"), (1214398086, "cyan"), (839820213, "magenta")):
    folium.PolyLine([[p["lat"], p["lon"]] for p in ways[wid]["geometry"]], color=col, weight=2,
                    tooltip=f"OSM way {wid}: {ways[wid]['tags']}").add_to(fo)
fz = folium.FeatureGroup("Strefa przeszukiwania, cele, punkty zapasowe", show=True).add_to(m)
folium.Polygon(zone, color="orange", weight=3, fill=True, fill_opacity=0.08, tooltip="Strefa przeszukiwania (od prowadzącego)").add_to(fz)
folium.Marker(targets["mannequin"], icon=folium.Icon(color="red", icon="user"), tooltip=f"Manekin (od prowadzącego): {targets['mannequin']}").add_to(fz)
folium.Marker(targets["tent"], icon=folium.Icon(color="blue", icon="home"),
              tooltip=f"Namiot: Etap 1, przelot zdjecia2 (etap1/results/zdjecia2/targets.json): {targets['tent']}, R95 5,0 m").add_to(fz)
for k, p in fallback.items():
    folium.CircleMarker(p, radius=6, color="orange", fill=False, tooltip=f"Punkt zapasowy ({k})").add_to(fz)
fa = folium.FeatureGroup("ARP (rejestr ULC) i znaki pasa trawiastego", show=True).add_to(m)
folium.Marker(ll(arp), icon=folium.Icon(color="white", icon_color="black", icon="plus"),
              tooltip=f"ARP z rejestru lotnisk cywilnych ULC: {ll(arp)}").add_to(fa)
for q in mk:
    folium.CircleMarker(ll(q), radius=2, color="white", fill=True, fill_opacity=1).add_to(fa)
folium.LayerControl(collapsed=False).add_to(m)
m.get_root().html.add_child(folium.Element(
    "<div style='position:fixed;top:10px;left:50px;z-index:9999;background:white;padding:6px 10px;border-radius:4px;"
    "font:13px sans-serif;max-width:60%'><b>EPPG Kąkolewo - kandydaci pasa do mission_input.yaml</b> "
    "(najedź na obrys: wymiary, źródło, narożniki). Dane OSM © OpenStreetMap contributors (ODbL), ortofoto © GUGiK.</div>"))
m.save(f"{out}/runway_candidates.html")
# sprawdzenie, czy warstwa WMS EPSG:3857 zwraca obraz (taka sama prośba jak z Leaflet)
mx = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
bx0, by0 = mx.transform(16.238, 52.233); bx1, by1 = mx.transform(16.242, 52.236)
r = requests.get("https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/StandardResolution", headers={"User-Agent": "student-uav-project-runway-check/1.0"},
                 params={"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": "Raster", "STYLES": "", "CRS": "EPSG:3857",
                         "BBOX": f"{bx0},{by0},{bx1},{by1}", "WIDTH": 256, "HEIGHT": 256, "FORMAT": "image/jpeg"}, timeout=60)
print("WMS 3857 test:", r.status_code, r.headers.get("Content-Type"), len(r.content), "B")
