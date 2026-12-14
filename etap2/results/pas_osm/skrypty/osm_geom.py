"""Geometria obiektów pasa z OSM (dane wejściowe: plik JSON z Overpass jako argument)."""
import json, math, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))  # Projekt_AKL/
import numpy as np
from etap2.e1 import LocalFrame
d = json.load(open(sys.argv[1]))
F = LocalFrame(52.235, 16.241)
def ne(p): n, e = F.to_ne(p["lat"], p["lon"]); return np.array([float(n), float(e)])
def brg(a, b): return math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 360
for el in d["elements"]:
    if el["type"] != "way": continue
    P = np.array([ne(p) for p in el["geometry"]])
    t = el["tags"]
    print(f"\n== way {el['id']} {t}")
    for i, p in enumerate(el["geometry"]):
        print(f"  {i}: {p['lat']:.7f} {p['lon']:.7f}  N/E=({P[i][0]:8.1f},{P[i][1]:8.1f})" + (f"  odcinek {np.linalg.norm(P[i]-P[i-1]):7.1f} m kurs {brg(P[i-1],P[i]):6.2f}" if i else ""))
    closed = np.allclose(P[0], P[-1])
    if not closed:
        L = sum(np.linalg.norm(P[i]-P[i-1]) for i in range(1, len(P)))
        u = (P[-1]-P[0]) / np.linalg.norm(P[-1]-P[0])
        dev = [abs(u[0]*(p-P[0])[1] - u[1]*(p-P[0])[0]) for p in P]
        print(f"  LINIA: długość {L:.1f} m (prosta koniec-koniec {np.linalg.norm(P[-1]-P[0]):.1f} m), kurs {brg(P[0],P[-1]):.2f}, maks. odchylenie węzłów od prostej {max(dev):.2f} m")
    else:
        Q = P[:-1]
        # prostokąt o minimalnym polu (kierunki krawędzi otoczki)
        best = None
        for i in range(len(Q)):
            a = Q[(i+1) % len(Q)] - Q[i]
            if np.linalg.norm(a) < 1e-6: continue
            u = a/np.linalg.norm(a); v = np.array([-u[1], u[0]])
            s, t2 = Q@u, Q@v
            A = (s.max()-s.min())*(t2.max()-t2.min())
            if best is None or A < best[0]: best = (A, u, v, s.min(), s.max(), t2.min(), t2.max())
        A, u, v, s0, s1, t0, t1 = best
        x, y = Q[:,1], Q[:,0]
        area = 0.5*abs(np.dot(x, np.roll(y,-1)) - np.dot(y, np.roll(x,-1)))
        print(f"  WIELOKĄT: {len(Q)} wierzchołków, pole {area:.0f} m^2; min. prostokąt {s1-s0:.1f} x {t1-t0:.1f} m, kurs osi {math.degrees(math.atan2(u[1],u[0]))%180:.2f}, wypełnienie {area/A:.3f}")
