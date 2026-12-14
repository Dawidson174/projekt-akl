"""Pomiary na ortofoto (obrazy band_*.jpg 0.3 m/px z grass_markers.py): szerokość i oś asfaltu (przekroje),
końce nawierzchni, poprzeczne pasy progów, narożniki pasa trawiastego ze znaków. argv: dir(obrazy+markers.json) overpass.json"""
import glob, json, re, sys
import numpy as np
from PIL import Image
d, osmf = sys.argv[1], sys.argv[2]
M = json.load(open(f"{d}/markers.json")); W = np.array(M["W"]); u = np.array(M["u"]); v = np.array(M["v"]); L = M["runway_len"]
res = 0.3; tiles = []
for f in sorted(glob.glob(f"{d}/band_*.jpg")):
    x0 = float(re.search(r"band_(\d+)", f).group(1)); img = np.asarray(Image.open(f).convert("RGB")).astype(float)
    tiles.append((x0, x0 + 800, 488350.0, 489550.0, img))
def px(x, y):
    for x0, x1, y0, y1, img in tiles:
        if x0 <= x < x1 and y0 <= y < y1:
            return img[min(int((y1 - y) / res), img.shape[0] - 1), min(int((x - x0) / res), img.shape[1] - 1)]
    return np.array([np.nan] * 3)
def at(s, t): p = W + s * u + t * v; return px(*p)
gi = lambda c: c[1] - (c[0] + c[2]) / 2            # "zieloność": trawa > 0, asfalt/biel ~ 0
# --- przekroje poprzeczne co 50 m
rows = []
for s in np.arange(40, L - 30, 50.0):
    ts = np.arange(-30, 30.01, 0.15)
    g = np.array([gi(at(s, t)) for t in ts])
    core = np.nanmedian(g[np.abs(ts) < 8]); grass = np.nanmedian(g[np.abs(ts) > 24])
    thr = (core + grass) / 2
    def edge(sign):
        """Pierwsze położenie (od |t| = 8 m na zewnątrz), od którego 1 m (7 próbek) to trawa."""
        order = np.where(sign * ts > 8)[0]
        order = order if sign > 0 else order[::-1]
        for j, k in enumerate(order):
            win = order[j:j + 7]
            if len(win) == 7 and np.all(g[win] > thr):
                return ts[k]
        return np.nan
    tn, tsd = edge(1), edge(-1)
    rows.append((s, tn, tsd, tn - tsd, (tn + tsd) / 2, grass - core))
R = np.array(rows)
ok = np.isfinite(R[:, 3]) & (R[:, 5] > 4)
print(f"Przekroje asfaltu: {ok.sum()}/{len(R)} ważnych; szerokość mediana {np.median(R[ok,3]):.2f} m "
      f"(5-95%: {np.percentile(R[ok,3],5):.2f}-{np.percentile(R[ok,3],95):.2f}); środek nawierzchni względem osi OSM: "
      f"mediana {np.median(R[ok,4]):+.2f} m, maks |.| {np.max(np.abs(R[ok,4])):.2f} m (+ = na północ)")
for r in R[ok][::6]:
    print(f"   s={r[0]:6.0f} m: krawędź N {r[1]:+6.2f}, S {r[2]:+6.2f}, szer. {r[3]:5.2f}, środek {r[4]:+5.2f}")
# --- końce nawierzchni (linie t = -8 i +8, z dala od dróg kołowania/żwirówki w osi)
for name in ("zachód", "wschód"):
    for t in (-8.0, 8.0):
        if name == "zachód":
            rng = np.arange(-40, 40, 0.15); core_m = (rng > 10) & (rng < 35); grass_m = rng < -20
        else:
            rng = np.arange(L + 40, L - 40, -0.15); core_m = (rng < L - 10) & (rng > L - 35); grass_m = rng > L + 20
        g = np.array([gi(at(s, t)) for s in rng]); thr = (np.nanmedian(g[core_m]) + np.nanmedian(g[grass_m])) / 2
        k = next((i for i in range(len(rng) - 7) if np.all(g[i:i + 7] < thr)), None)
        ref = 0.0 if name == "zachód" else L
        print(f"Koniec nawierzchni {name}, t={t:+.0f} m: s = {rng[k]:.2f} m (koniec osi OSM: {ref:.2f}, różnica {rng[k] - ref:+.2f} m)"
              if k is not None else f"Koniec {name} t={t}: nie wykryto")
# --- poprzeczne białe pasy (próg): udział bieli w przekroju |t| < 12 m
ss = np.arange(-10, L + 10, 0.3)
wf = np.array([np.mean([np.nanmin(at(s, t)) > 185 for t in np.arange(-12, 12.01, 0.6)]) for s in ss])
bars = ss[wf > 0.75]
groups = np.split(bars, np.where(np.diff(bars) > 2)[0] + 1) if len(bars) else []
print("Poprzeczne białe pasy (>75% szerokości):", ", ".join(f"s={g.mean():.1f} m (dł. {g.max()-g.min()+0.3:.1f})" for g in groups if len(g)))
# --- pas trawiasty ze znaków
mk = [m for m in M["markers"] if -175 < m["t"] < -40 and 300 < m["s"] < 1650 and m["area_m2"] < 8]
S = np.array([m["s"] for m in mk]); T = np.array([m["t"] for m in mk]); X = np.array([[m["x"], m["y"]] for m in mk])
north = np.abs(T - np.median(T[T > -70])) < 4; south = np.abs(T - np.median(T[T < -140])) < 4
west = np.abs(S - S.min()) < 5; east = np.abs(S - S.max()) < 5
pn = np.polyfit(S[north], T[north], 1); ps = np.polyfit(S[south], T[south], 1)
print(f"Pas trawiasty: znaków {len(mk)} (krawędź N {north.sum()}, S {south.sum()}, koniec W {west.sum()}, E {east.sum()})")
print(f"   krawędź N: t = {pn[1]:.2f} + {pn[0]*1000:.3f}/km * s ; krawędź S: t = {ps[1]:.2f} + {ps[0]*1000:.3f}/km * s")
print(f"   koniec W: s = {S[west].mean():.2f} (rozrzut {np.ptp(S[west]):.2f}); koniec E: s = {S[east].mean():.2f} (rozrzut {np.ptp(S[east]):.2f})")
print(f"   odstęp znaków na krawędzi N: {np.median(np.diff(np.sort(S[north]))):.1f} m; reszty dopasowania N/S: "
      f"{np.std(T[north]-np.polyval(pn,S[north])):.2f}/{np.std(T[south]-np.polyval(ps,S[south])):.2f} m")
json.dump({"grass": {"north": pn.tolist(), "south": ps.tolist(), "s_west": float(S[west].mean()), "s_east": float(S[east].mean())},
           "bars": [float(g.mean()) for g in groups if len(g)], "asphalt_width_median": float(np.median(R[ok, 3])),
           "asphalt_center_offset_median": float(np.median(R[ok, 4]))}, open(f"{d}/measure.json", "w"), indent=1)
