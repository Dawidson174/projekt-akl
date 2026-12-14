"""Dane testowe: syntetyczny pas zbudowany w metrach wokół punktu odniesienia (NIE dane misji).
Strefa i cele - z mission_input.yaml (dane od prowadzącego), pas - prostokąt o zadanym położeniu względem strefy."""
from __future__ import annotations

import copy
import math

import numpy as np

from etap2.e1 import LocalFrame, Terrain
from etap2.world import load_config

ZONE = [[52.2385992, 16.2327826], [52.2379620, 16.2361719], [52.2389828, 16.2366769], [52.2396200, 16.2332876]]
MANNEQUIN = (52.2384917, 16.2358389)
FALLBACK = {"mannequin": (52.2389503, 16.2338824), "tent": (52.2386317, 16.2355771)}


def rect_ll(center_ll, heading_deg, length, width, frame=None):
    """Prostokąt (4 narożniki lat/lon) o środku center_ll, dłuższym boku wzdłuż heading_deg."""
    frame = frame or LocalFrame(*center_ll)
    cn, ce = frame.to_ne(*center_ll)
    h = math.radians(heading_deg)
    u = np.array([math.cos(h), math.sin(h)])
    v = np.array([-math.sin(h), math.cos(h)])
    c = np.array([float(cn), float(ce)])
    pts = [c + sa * length / 2 * u + sb * width / 2 * v for sa, sb in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    out = []
    for p in pts:
        la, lo = frame.to_latlon(p[0], p[1])
        out.append([float(la), float(lo)])
    return np.array(out)


def zone_frame():
    z = np.array(ZONE)
    return LocalFrame(float(z[:, 0].mean()), float(z[:, 1].mean()))


def offset_ll(ref_ll, dn, de):
    f = LocalFrame(*ref_ll)
    la, lo = f.to_latlon(dn, de)
    return (float(la), float(lo))


def make_input(runway_offset_ne=(-400.0, -300.0), runway_heading=95.0, length=400.0, width=30.0,
               tent=None, mannequin=MANNEQUIN):
    zc = tuple(np.array(ZONE).mean(axis=0))
    rc = offset_ll(zc, *runway_offset_ne)
    tent = tent or offset_ll(zc, -20.0, -60.0)
    return {"runway": rect_ll(rc, runway_heading, length, width), "search_zone": np.array(ZONE, float),
            "targets": {"mannequin": tuple(mannequin), "tent": tuple(tent)},
            "fallback_targets": copy.deepcopy(FALLBACK), "path": "<test>"}


def flat_terrain(msl=90.0):
    return Terrain(LocalFrame(52.0, 16.0), None, fixed_msl=msl)


class SlopeTerrain:
    """Teren nachylony: h = h0 + gn * n + ge * e (do testów korekty wysokości)."""

    def __init__(self, h0=90.0, gn=0.0, ge=0.01):
        self.h0, self.gn, self.ge = h0, gn, ge

    def height(self, n, e):
        return self.h0 + self.gn * np.asarray(n, float) + self.ge * np.asarray(e, float)


def cfg_for_tests():
    return load_config()
