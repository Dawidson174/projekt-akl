"""Wykrywanie białych znaków na trawie wokół pasa asfaltowego (ortofoto GUGiK, EPSG:2180).
argv: overpass.json out_dir. Wynik: markers.json (środki znaków w układzie pasa s/t i EPSG:2180) + podgląd."""
import io, json, sys
import numpy as np, requests
from pyproj import Transformer
from PIL import Image
from scipy import ndimage
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
osm = json.load(open(sys.argv[1])); out = sys.argv[2]
T = Transformer.from_crs("EPSG:4326", "EPSG:2180", always_xy=True)
xy = lambda la, lo: np.array(T.transform(lo, la))
ways = {e["id"]: e for e in osm["elements"] if e["type"] == "way"}
line = np.array([xy(p["lat"], p["lon"]) for p in ways[191827720]["geometry"]])
W = line[-1]; u = (line[0] - W) / np.linalg.norm(line[0] - W); v = np.array([-u[1], u[0]])   # s wzdłuż (W->E), t w lewo (N)
Lrw = float(np.linalg.norm(line[0] - W))
asph = [np.array([xy(p["lat"], p["lon"]) for p in ways[k]["geometry"]]) for k in (1214398086, 839820213)]
res = 0.3
xs = np.arange(310600, 313100, 800.0)
recs = []
for x0 in xs:
    x1, y0, y1 = x0 + 800, 488350.0, 489550.0
    p = {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "Raster", "STYLES": "", "SRS": "EPSG:2180",
         "BBOX": f"{x0},{y0},{x1},{y1}", "WIDTH": int(800/res), "HEIGHT": int((y1-y0)/res), "FORMAT": "image/jpeg"}
    r = requests.get("https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/HighResolution", params=p,
                     headers={"User-Agent": "student-uav-project-runway-check/1.0"}, timeout=180)
    open(f"{out}/band_{int(x0)}.jpg", "wb").write(r.content)
    img = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB")).astype(int)
    H, Wd = img.shape[:2]
    X = x0 + (np.arange(Wd) + 0.5) * res; Y = y1 - (np.arange(H) + 0.5) * res
    XX, YY = np.meshgrid(X, Y)
    S = (XX - W[0]) * u[0] + (YY - W[1]) * u[1]; Tt = (XX - W[0]) * v[0] + (YY - W[1]) * v[1]
    band = (S > -150) & (S < Lrw + 150) & (np.abs(Tt) < 300) & (np.abs(Tt) > 20)
    white = (img.min(axis=2) > 185) & ((img.max(axis=2) - img.min(axis=2)) < 45) & band
    lab, n = ndimage.label(white)
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        m = lab[sl] == k
        area = m.sum() * res * res
        if not (0.3 <= area <= 20):
            continue
        yy, xx = np.nonzero(m)
        cx = x0 + (sl[1].start + xx.mean() + 0.5) * res; cy = y1 - (sl[0].start + yy.mean() + 0.5) * res
        ext = max((xx.max() - xx.min() + 1), (yy.max() - yy.min() + 1)) * res
        s = float((cx - W[0]) * u[0] + (cy - W[1]) * u[1]); t = float((cx - W[0]) * v[0] + (cy - W[1]) * v[1])
        recs.append({"x": float(cx), "y": float(cy), "s": s, "t": t, "area_m2": float(area), "extent_m": float(ext)})
json.dump({"W": W.tolist(), "u": u.tolist(), "v": v.tolist(), "runway_len": Lrw, "markers": recs}, open(f"{out}/markers.json", "w"), indent=1)
print("znaczników:", len(recs))
# histogram odsunięć t (szukanie linii równoległych do pasa)
t = np.array([m["t"] for m in recs]); s = np.array([m["s"] for m in recs])
hist, edges = np.histogram(t, bins=np.arange(-300, 301, 5))
for c, e in sorted(zip(hist, edges), reverse=True)[:12]:
    sel = (t >= e) & (t < e + 5)
    print(f"  t {e:+5.0f}..{e+5:+5.0f} m: {c:3d} znaków, s {s[sel].min():7.1f}..{s[sel].max():7.1f} m")
fig, ax = plt.subplots(figsize=(18, 5))
ax.scatter(s, t, s=8, c="k"); ax.axhline(15, color="gray"); ax.axhline(-15, color="gray")
ax.set_xlabel("s wzdłuż pasa od zach. końca [m]"); ax.set_ylabel("t (+N) od osi asfaltu [m]"); ax.grid(alpha=.3)
ax.set_title("Białe znaki na trawie w układzie pasa asfaltowego (linie szare = krawędzie asfaltu)")
fig.tight_layout(); fig.savefig(f"{out}/markers_st.png", dpi=80)
