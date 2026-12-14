"""Zbliżenie ortofoto GUGiK wokół punktu (EPSG:2180). argv: out_dir name x y half res"""
import io, sys
import numpy as np, requests
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
out, name, x, y, h, res = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:7])
p = {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "Raster", "STYLES": "", "SRS": "EPSG:2180",
     "BBOX": f"{x-h},{y-h},{x+h},{y+h}", "WIDTH": int(2*h/res), "HEIGHT": int(2*h/res), "FORMAT": "image/jpeg"}
r = requests.get("https://mapy.geoportal.gov.pl/wss/service/PZGIK/ORTO/WMS/HighResolution", params=p,
                 headers={"User-Agent": "student-uav-project-runway-check/1.0"}, timeout=120)
open(f"{out}/{name}.jpg", "wb").write(r.content)
img = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"))
fig, ax = plt.subplots(figsize=(10, 10)); ax.imshow(img, extent=(x-h, x+h, y-h, y+h))
ax.set_title(f"{name} ({res} m/px)"); fig.tight_layout(); fig.savefig(f"{out}/{name}_view.png", dpi=80)
