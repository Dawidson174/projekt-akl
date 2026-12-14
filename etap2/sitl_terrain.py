"""Baza terenu ArduPilota (terrain/NxxEyyy.DAT) z NMT GUGiK - świat SITL zgodny z terenem używanym przez program.

Dlaczego: misja jest liczona dla rzeczywistego terenu (NMT, np. punkt przyziemienia 5 m niżej niż home), a SITL
z SIM_TERRAIN=0 ma płaską ziemię na wysokości home - samolot uderzał w "płaską ziemię" przed punktem NAV_LAND.
Z SIM_TERRAIN=1 SITL bierze wysokość ziemi z bazy terenu autopilota (SIM_Aircraft::ground_height_difference ->
AP_Terrain::height_amsl), więc wystarczy zapisać tę bazę z NMT (TERRAIN_OPTIONS=1: bez pobierania SRTM przez MAVLink).

Format (ArduPilot libraries/AP_Terrain): bloki 28 x 32 punkty (N x E) w odstępie TERRAIN_SPACING, kolejne bloki co
24 x 28 punktów (zakładka), indeksy od narożnika pełnego stopnia; blok = struktura grid_block (1822 B, little endian,
CRC16-CCITT bez pola version_minor) w rekordzie 2048 B; numer rekordu = east_blocks * grid_idx_x + grid_idx_y.
Wysokości int16 [m] (kwantyzacja 1 m; dwuliniowa interpolacja w autopilocie). Geometria jak Location::offset_latlng
i Location::get_distance_NE (zgodność położenia bloków co do 1e-7 deg, TERRAIN_LATLON_EQUAL).
"""
from __future__ import annotations

import math
import struct
from pathlib import Path

import numpy as np

from .e1 import get_logger

log = get_logger("sitl")
LSF = 0.011131884502145034                   # LATLON_TO_M: m na 1e-7 deg
LSF_INV = 89.83204953368922                  # LATLON_TO_M_INV
SPX, SPY = 24, 28                            # TERRAIN_GRID_BLOCK_SPACING_X/Y (N, E)
SZX, SZY = 28, 32                            # TERRAIN_GRID_BLOCK_SIZE_X/Y
FMT = "<QiiHHH" + "h" * (SZX * SZY) + "HHhbB"  # grid_block (PACKED)
IO_BLOCK = 2048
VERSION, VERSION_MINOR = 1, 1                # TERRAIN_GRID_FORMAT_VERSION, TERRAIN_VERSION_MINOR_MIN
BITMAP_ALL = (1 << (7 * 8)) - 1              # 7 x 8 pod-siatek 4 x 4 wypełnionych


def _crc16_table():
    t = []
    for i in range(256):
        c = i << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) if c & 0x8000 else (c << 1)
        t.append(c & 0xFFFF)
    return t


_T = _crc16_table()


def crc16_ccitt(buf: bytes, crc: int = 0) -> int:
    for b in buf:
        crc = ((crc << 8) & 0xFFFF) ^ _T[((crc >> 8) ^ b) & 0xFF]
    return crc


def lon_scale(lat_e7) -> float:
    return max(math.cos(lat_e7 * 1.0e-7 * math.pi / 180.0), 0.01)


def _trunc(x) -> int:
    return int(math.trunc(x))


def offset_latlng(lat: int, lng: int, n: float, e: float) -> tuple[int, int]:
    dlat = _trunc(n * LSF_INV)
    dlng = _trunc((e * LSF_INV) / lon_scale(lat + _trunc(dlat / 2)))
    return lat + dlat, lng + dlng


def distance_ne(lat1, lng1, lat2, lng2) -> tuple[float, float]:
    return (lat2 - lat1) * LSF, (lng2 - lng1) * LSF * lon_scale(_trunc((lat2 + lat1) / 2))


def east_blocks(lat_deg: int, lon_deg: int, spacing: float) -> int:
    lat1, lng1 = lat_deg * 10_000_000, lon_deg * 10_000_000
    lat2, lng2 = offset_latlng(lat1, (lon_deg + 1) * 10_000_000, 0, 2 * spacing * SZY)
    return _trunc(distance_ne(lat1, lng1, lat2, lng2)[1] / (spacing * SPY))


def grid_index(lat: float, lon: float, spacing: float):
    """(lat_deg, lon_deg, grid_idx_x, grid_idx_y) bloku zawierającego punkt (jak calculate_grid_info)."""
    la, lo = _trunc(lat * 1e7), _trunc(lon * 1e7)
    lat_deg, lon_deg = la // 10_000_000, lo // 10_000_000
    n, e = distance_ne(lat_deg * 10_000_000, lon_deg * 10_000_000, la, lo)
    return lat_deg, lon_deg, _trunc(n / spacing) // SPX, _trunc(e / spacing) // SPY


def point_latlon(lat_deg: int, lon_deg: int, n: float, e: float) -> tuple[float, float]:
    """Punkt w odległości (n, e) od narożnika stopnia - odwrotność distance_ne (jak odczyt w autopilocie)."""
    ref_lat, ref_lng = lat_deg * 10_000_000, lon_deg * 10_000_000
    lat = ref_lat + n * LSF_INV
    lng = ref_lng + e * LSF_INV / lon_scale(_trunc((lat + ref_lat) / 2))
    return lat * 1e-7, lng * 1e-7


def make_block(lat_deg, lon_deg, gx, gy, spacing, height_fn) -> bytes:
    blat, blon = offset_latlng(lat_deg * 10_000_000, lon_deg * 10_000_000, gx * SPX * spacing, gy * SPY * spacing)
    h = []
    for i in range(SZX):                      # północ
        for j in range(SZY):                  # wschód
            la, lo = point_latlon(lat_deg, lon_deg, (gx * SPX + i) * spacing, (gy * SPY + j) * spacing)
            h.append(int(round(float(height_fn(la, lo)))))
    vals = [BITMAP_ALL, blat, blon, 0, VERSION, int(spacing)] + h + [gx, gy, lon_deg, lat_deg, VERSION_MINOR]
    raw = struct.pack(FMT, *vals)
    crc = crc16_ccitt(raw[:-1])               # bez version_minor, pole crc = 0
    vals[3] = crc
    return struct.pack(FMT, *vals)


def write_terrain(out_dir: Path, world, spacing: float, margin_m: float = 300.0) -> dict:
    """Bloki pokrywające siatkę NMT świata (+ margines); wysokość z world.terrain (poza siatką - wartość brzegowa)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t = world.terrain
    ns, es = t.ns, t.es
    corners = [world.ll(n, e) for n in (ns[0] - margin_m, ns[-1] + margin_m) for e in (es[0] - margin_m, es[-1] + margin_m)]
    idx = [grid_index(la, lo, spacing) for la, lo in corners]
    degs = {(i[0], i[1]) for i in idx}
    if len(degs) != 1:
        raise RuntimeError(f"obszar na granicy stopni {degs} - nieobsługiwane")
    lat_deg, lon_deg = degs.pop()
    gxs = range(min(i[2] for i in idx), max(i[2] for i in idx) + 1)
    gys = range(min(i[3] for i in idx), max(i[3] for i in idx) + 1)

    def height(la, lo):
        n, e = world.frame.to_ne(la, lo)
        return t.height(float(n), float(e))

    eb = east_blocks(lat_deg, lon_deg, spacing)
    path = out_dir / f"{'N' if lat_deg >= 0 else 'S'}{abs(lat_deg):02d}{'E' if lon_deg >= 0 else 'W'}{abs(lon_deg):03d}.DAT"
    n_blocks = 0
    with open(path, "wb") as f:
        for gx in gxs:
            for gy in gys:
                f.seek((eb * gx + gy) * IO_BLOCK)
                blk = make_block(lat_deg, lon_deg, gx, gy, spacing, height)
                f.write(blk + bytes(IO_BLOCK - len(blk)))
                n_blocks += 1
    info = {"file": str(path), "blocks": n_blocks, "spacing_m": spacing, "grid_idx_x": [gxs[0], gxs[-1]],
            "grid_idx_y": [gys[0], gys[-1]], "east_blocks": eb}
    log.info(f"Baza terenu SITL z NMT: {path.name}, {n_blocks} bloków {SZX}x{SZY} co {spacing:.0f} m "
             f"(indeksy N {gxs[0]}-{gxs[-1]}, E {gys[0]}-{gys[-1]}), kwantyzacja wysokości 1 m")
    return info


def read_height(path: Path, lat: float, lon: float, spacing: float) -> float | None:
    """Odczyt wysokości z pliku .DAT tak jak autopilot (blok, indeksy, interpolacja dwuliniowa) - do weryfikacji."""
    lat_deg, lon_deg, gx, gy = grid_index(lat, lon, spacing)
    la, lo = _trunc(lat * 1e7), _trunc(lon * 1e7)
    n, e = distance_ne(lat_deg * 10_000_000, lon_deg * 10_000_000, la, lo)
    ix, iy = _trunc(n / spacing), _trunc(e / spacing)
    fx, fy = (n - ix * spacing) / spacing, (e - iy * spacing) / spacing
    ix, iy = ix % SPX, iy % SPY
    eb = east_blocks(lat_deg, lon_deg, spacing)
    with open(path, "rb") as f:
        f.seek((eb * gx + gy) * IO_BLOCK)
        raw = f.read(struct.calcsize(FMT))
    v = struct.unpack(FMT, raw)
    if v[0] == 0 or v[3] != crc16_ccitt(struct.pack(FMT, *(v[:3] + (0,) + v[4:]))[:-1]):
        return None
    H = np.array(v[6:6 + SZX * SZY]).reshape(SZX, SZY)
    h00, h01, h10, h11 = H[ix, iy], H[ix, iy + 1], H[ix + 1, iy], H[ix + 1, iy + 1]
    return float(h00 * (1 - fx) * (1 - fy) + h10 * fx * (1 - fy) + h01 * (1 - fx) * fy + h11 * fx * fy)
