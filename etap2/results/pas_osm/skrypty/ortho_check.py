"""Ortofoto GUGiK (WMS, EPSG:2180) + nakładka: obiekty pasa z OSM, strefa, cele. argv: overpass.json out_dir"""
import io, json, math, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))  # Projekt_AKL/
import numpy as np, requests
from pyproj import Transformer
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

osm = json.load(open(sys.argv[1])); out = sys.argv[2]
T = Transformer.from_crs("EPSG:4326", "EPSG:2180", always_xy=True)
def xy(lat, lon): x, y = T.transform(lon, lat); return np.array([x, y])          # (E, N) PUWG 1992
URL = "https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/HighResolution"
UA = {"User-Agent": "student-uav-project-runway-check/1.0"}
def getmap(x0, y0, x1, y1, res, name):
    w, h = int(round((x1-x0)/res)), int(round((y1-y0)/res))
    p = {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "Raster", "STYLES": "", "SRS": "EPSG:2180",
         "BBOX": f"{x0},{y0},{x1},{y1}", "WIDTH": w, "HEIGHT": h, "FORMAT": "image/jpeg"}
    r = requests.get(URL, params=p, headers=UA, timeout=120)
    if not r.headers.get("Content-Type", "").startswith("image"):
        raise RuntimeError(f"{name}: {r.status_code} {r.headers.get('Content-Type')} {r.text[:300]}")
    open(f"{out}/{name}.jpg", "wb").write(r.content)
    return np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB")), (x0, x1, y0, y1)

ways = {e["id"]: e for e in osm["elements"] if e["type"] == "way"}
geo = {k: np.array([xy(p["lat"], p["lon"]) for p in e["geometry"]]) for k, e in ways.items()}
line = geo[191827720]
u = (line[0] - line[-1]) / np.linalg.norm(line[0] - line[-1]); v = np.array([-u[1], u[0]])
rect_line = np.array([line[-1] + 15*v, line[0] + 15*v, line[0] - 15*v, line[-1] - 15*v])
zone = np.array([xy(*p) for p in [[52.2385992, 16.2327826], [52.2379620, 16.2361719], [52.2389828, 16.2366769], [52.2396200, 16.2332876]]])
mann = xy(52.2384917, 16.2358389)
STY = {191827720: dict(color="red", lw=1.0, ls="--", label="OSM oś 191827720 (width=30)"),
       1214398086: dict(color="cyan", lw=1.2, label="OSM obrys pasa 1214398086"),
       839820213: dict(color="magenta", lw=1.2, label="OSM przesunięty próg 839820213")}
def overlay(ax, ext):
    for k, P in geo.items():
        ax.plot(P[:, 0], P[:, 1], **STY[k])
    R = np.vstack([rect_line, rect_line[:1]])
    ax.plot(R[:, 0], R[:, 1], color="yellow", lw=1.0, ls=":", label="prostokąt z osi + width (2290 x 30 m)")
    Z = np.vstack([zone, zone[:1]]); ax.plot(Z[:, 0], Z[:, 1], color="orange", lw=1.5, label="strefa przeszukiwania")
    ax.plot(*mann, "r*", ms=10, label="manekin")
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])

allp = np.vstack(list(geo.values()) + [zone])
x0, y0 = allp.min(0) - 150; x1, y1 = allp.max(0) + 150
img, ext = getmap(x0, y0, x1, y1, 1.0, "overview")
fig, ax = plt.subplots(figsize=(16, 16 * (y1-y0)/(x1-x0) + 1))
ax.imshow(img, extent=ext); overlay(ax, ext); ax.legend(loc="lower left", fontsize=8)
ax.set_title("Ortofotomapa GUGiK (WMS HighResolution, EPSG:2180, 1 m/px) + OSM: pas 10/28, strefa przeszukiwania")
fig.tight_layout(); fig.savefig(f"{out}/overview_check.png", dpi=90); plt.close(fig)
# zbliżenia 0.25 m/px: końce pasa, granica przesuniętego progu, środek, koniec wsch.
spots = {"west_end": line[-1], "displaced_thr": geo[1214398086][0] * 0.5 + geo[1214398086][5] * 0.5,
         "middle": (line[0] + line[-1]) / 2, "east_end": line[0]}
for name, c in spots.items():
    h = 90
    img, ext = getmap(c[0]-h, c[1]-h, c[0]+h, c[1]+h, 0.25, f"zoom_{name}")
    fig, ax = plt.subplots(figsize=(9, 9)); ax.imshow(img, extent=ext); overlay(ax, ext)
    ax.set_title(f"{name}: ortofoto GUGiK 0,25 m/px, siatka 10 m"); ax.legend(loc="lower left", fontsize=7)
    ax.set_xticks(np.arange(math.ceil((c[0]-h)/10)*10, c[0]+h, 10), minor=True); ax.set_yticks(np.arange(math.ceil((c[1]-h)/10)*10, c[1]+h, 10), minor=True)
    ax.grid(which="minor", alpha=0.25, color="white"); fig.tight_layout(); fig.savefig(f"{out}/zoom_{name}_check.png", dpi=90); plt.close(fig)
print("ok", ext)
