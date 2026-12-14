"""Geometria płaska w lokalnym układzie N/E [m]: czworokąty wejściowe, pas startowy, kursy.

Konwencje: punkty jako (N, E); kurs lotniczy psi [deg] od północy zgodnie ze wskazówkami zegara;
wektor jednostkowy kursu u(psi) = (cos psi, sin psi) w (N, E).
"""
from __future__ import annotations

import math

import numpy as np


def unit(psi_deg: float) -> np.ndarray:
    h = math.radians(psi_deg)
    return np.array([math.cos(h), math.sin(h)])


def bearing(a, b) -> float:
    """Kurs z a do b [deg, 0..360)."""
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360


def wrap180(a: float) -> float:
    return (a + 180.0) % 360.0 - 180.0


def along_cross(p, origin, psi_deg):
    """Współrzędne punktu względem prostej (origin, kurs psi): wzdłuż (+ do przodu), w poprzek (+ w prawo)."""
    u = unit(psi_deg)
    v = np.asarray(p, float) - np.asarray(origin, float)
    return float(v @ u), float(u[0] * v[1] - u[1] * v[0])


def sort_corners(ne) -> tuple[np.ndarray, np.ndarray]:
    """Narożniki w dowolnej kolejności -> posortowane po kącie wokół średniej (przeciwnie do wskazówek
    zegara w układzie E/N). Zwraca (punkty, indeksy oryginalne)."""
    P = np.asarray(ne, float)
    c = P.mean(axis=0)
    ang = np.arctan2(P[:, 0] - c[0], P[:, 1] - c[1])          # atan2(dN, dE): kąt matematyczny od osi E
    idx = np.argsort(ang)
    return P[idx], idx


def polygon_centroid(ne) -> tuple[np.ndarray, float]:
    """Środek ciężkości wielokąta (N, E) i jego pole [m^2]."""
    P = np.asarray(ne, float)
    x, y = P[:, 1], P[:, 0]                                    # (E, N) - układ prawoskrętny
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    A = cr.sum() / 2
    cx = ((x + x1) * cr).sum() / (6 * A)
    cy = ((y + y1) * cr).sum() / (6 * A)
    return np.array([cy, cx]), float(abs(A))


def quad_check(ne_sorted) -> dict:
    """Ocena czworokąta (narożniki posortowane): wypukłość, kąty wewnętrzne, boki, odchyłki od prostokąta."""
    P = np.asarray(ne_sorted, float)
    n = len(P)
    d = np.roll(P, -1, axis=0) - P                             # bok i: P[i] -> P[i+1]
    L = np.hypot(d[:, 0], d[:, 1])
    # iloczyn wektorowy kolejnych boków w (E, N): ten sam znak => wypukły
    z = np.array([d[i - 1, 1] * d[i, 0] - d[i - 1, 0] * d[i, 1] for i in range(n)])
    convex = bool(np.all(z > 0) or np.all(z < 0))
    ang = []
    for i in range(n):
        a, b = -d[i - 1], d[i]
        c = float(np.clip(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)), -1, 1))
        ang.append(math.degrees(math.acos(c)))
    side_diff = []
    if n == 4:
        for i, j in ((0, 2), (1, 3)):
            side_diff.append(100.0 * abs(L[i] - L[j]) / max(L[i], L[j]))
    return {"convex": convex, "angles_deg": [round(a, 3) for a in ang], "sides_m": [round(float(v), 3) for v in L],
            "angle_dev_max_deg": float(max(abs(a - 90.0) for a in ang)),
            "side_diff_pct_max": float(max(side_diff)) if side_diff else 0.0}


def point_in_polygon(p, poly) -> bool:
    """Test punktu w wielokącie (promień w kierunku +E), punkty jako (N, E)."""
    y, x = float(p[0]), float(p[1])
    P = np.asarray(poly, float)
    inside = False
    for i in range(len(P)):
        y1, x1 = P[i]
        y2, x2 = P[(i + 1) % len(P)]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside


def dist_point_segment(p, a, b) -> float:
    p, a, b = (np.asarray(v, float) for v in (p, a, b))
    ab = b - a
    t = float(np.clip((p - a) @ ab / max(ab @ ab, 1e-12), 0, 1))
    return float(np.linalg.norm(p - (a + t * ab)))


def polygon_distance(P, Q) -> float:
    """Najmniejsza odległość między wielokątami (0, gdy się przecinają lub jeden zawiera drugi)."""
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    if any(point_in_polygon(p, Q) for p in P) or any(point_in_polygon(q, P) for q in Q):
        return 0.0
    best = math.inf
    for A, B in ((P, Q), (Q, P)):
        for p in A:
            for i in range(len(B)):
                best = min(best, dist_point_segment(p, B[i], B[(i + 1) % len(B)]))
    return best


class Runway:
    """Pas startowy jako czworokąt w układzie N/E: środek geometryczny, oś dłuższego boku, progi."""

    def __init__(self, corners_ne):
        self.ne, self.order = sort_corners(corners_ne)
        self.check = quad_check(self.ne)
        self.center, self.area_m2 = polygon_centroid(self.ne)
        d = np.roll(self.ne, -1, axis=0) - self.ne
        L = np.hypot(d[:, 0], d[:, 1])
        pairs = [(0, 2), (1, 3)]
        k = int(np.argmax([L[i] + L[j] for i, j in pairs]))
        i, j = pairs[k]
        u = d[i] / L[i] - d[j] / L[j]                          # boki przeciwległe mają przeciwne zwroty
        u /= np.linalg.norm(u)
        self.axis_deg = math.degrees(math.atan2(u[1], u[0])) % 180.0   # zwrot osi z kursem w [0, 180)
        self.length_m = float((L[i] + L[j]) / 2)
        self.width_m = float((L[pairs[1 - k][0]] + L[pairs[1 - k][1]]) / 2)
        self.long_sides = (i, j)

    def headings(self) -> tuple[float, float]:
        """Dwa możliwe kursy startu/lądowania wzdłuż dłuższego boku."""
        return self.axis_deg, (self.axis_deg + 180.0) % 360.0

    def _axis_extent(self, psi_deg):
        """Przecięcia osi (środek, kurs psi) z obwodem pasa: (t_min, t_max) wzdłuż psi."""
        u = unit(psi_deg)
        ts = []
        for k in range(len(self.ne)):
            a, b = self.ne[k], self.ne[(k + 1) % len(self.ne)]
            e = b - a
            M = np.array([[u[0], -e[0]], [u[1], -e[1]]])
            if abs(np.linalg.det(M)) < 1e-9:
                continue
            t, s = np.linalg.solve(M, a - self.center)
            if -1e-9 <= s <= 1 + 1e-9:
                ts.append(float(t))
        return min(ts), max(ts)

    def threshold(self, psi_deg) -> np.ndarray:
        """Próg pasa dla ruchu z kursem psi (punkt wejścia na pas na osi)."""
        return self.center + self._axis_extent(psi_deg)[0] * unit(psi_deg)

    def end(self, psi_deg) -> np.ndarray:
        """Koniec pasa dla ruchu z kursem psi."""
        return self.center + self._axis_extent(psi_deg)[1] * unit(psi_deg)

    def along(self, p, psi_deg) -> float:
        return along_cross(p, self.center, psi_deg)[0]

    def contains(self, p) -> bool:
        return point_in_polygon(p, self.ne)
