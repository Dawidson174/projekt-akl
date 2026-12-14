"""Geolokalizacja: piksel -> WGS84.

Łańcuch przekształceń (wszystkie wektory kolumnowe):
    r_cam  = [(u-cx)/fx, (v-cy)/fy, 1]                       kamera: x w prawo, y w dół, z wzdłuż osi optycznej
    r_body = R_mount(wariant, offsety) @ r_cam                kadłub FRD: x do przodu, y w prawo, z w dół
    r_ned  = Rz(yaw) Ry(pitch) Rx(roll) @ r_body              NED (rotacja ZYX z telemetrii)
    t      = AGL / r_ned[z]   ;   (dN, dE) = t * (r_ned[N], r_ned[E])
    (lat, lon) = lokalny układ metryczny (pyproj AEQD wokół środka strefy) + (dN, dE)
AGL = alt_msl - wysokość terenu z NMT (GUGiK) w punkcie przecięcia (iteracyjnie, 3 kroki).

Wariant montażu kamery: obrót kadru o 0/90/180/270 stopni wokół osi optycznej x ewentualne
odbicie lustrzane (8 wariantów) + opcjonalnie "gimbal" (kamera stabilizowana w nadirze,
roll/pitch ignorowane). Wariant i małe offsety roll/pitch wybiera `calibrate()`.
"""
from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

from .logger import get_logger

log = get_logger("geo")


# ============================================================================ kamera
@dataclass
class Camera:
    width: int = 1920
    height: int = 1200
    pixel_um: float = 3.0
    focal_mm: float = 8.0

    @property
    def f_px(self) -> float:
        return self.focal_mm / (self.pixel_um * 1e-3)

    @property
    def cx(self) -> float:
        return self.width / 2.0

    @property
    def cy(self) -> float:
        return self.height / 2.0

    @classmethod
    def from_cfg(cls, c: dict) -> "Camera":
        return cls(c["width_px"], c["height_px"], c["pixel_size_um"], c["focal_mm"])

    def rays(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        """Promienie w układzie kamery, kształt (N,3)."""
        u = np.asarray(u, float)
        v = np.asarray(v, float)
        return np.stack([(u - self.cx) / self.f_px, (v - self.cy) / self.f_px, np.ones_like(u)], axis=-1)


# ============================================================================ rotacje
def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def R_ned_body(roll_deg, pitch_deg, yaw_deg) -> np.ndarray:
    """Macierze body->NED dla wektorów kątów, kształt (N,3,3). Konwencja ZYX (yaw, pitch, roll)."""
    r, p, y = (np.radians(np.atleast_1d(np.asarray(a, float))) for a in (roll_deg, pitch_deg, yaw_deg))
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    R = np.empty((len(r), 3, 3))
    R[:, 0, 0] = cy * cp
    R[:, 0, 1] = cy * sp * sr - sy * cr
    R[:, 0, 2] = cy * sp * cr + sy * sr
    R[:, 1, 0] = sy * cp
    R[:, 1, 1] = sy * sp * sr + cy * cr
    R[:, 1, 2] = sy * sp * cr - cy * sr
    R[:, 2, 0] = -sp
    R[:, 2, 1] = cp * sr
    R[:, 2, 2] = cp * cr
    return R


# Bazowy montaż: kamera w nadirze, góra kadru (-y_cam) = przód samolotu (+x_body),
# prawa strona kadru (+x_cam) = prawe skrzydło (+y_body), oś optyczna (+z_cam) = dół (+z_body).
_R_BASE = np.array([[0.0, -1.0, 0.0],
                    [1.0, 0.0, 0.0],
                    [0.0, 0.0, 1.0]])
MIRROR = np.diag([-1.0, 1.0, 1.0])  # odbicie poziome kadru (x_cam -> -x_cam)


def mount_variants() -> dict[str, dict]:
    """8 wariantów sztywnego montażu + 'gimbal' (nadir stabilizowany, obrót kadru jak rot0)."""
    out = {}
    for k in (0, 90, 180, 270):
        for mir in (False, True):
            name = f"rot{k}" + ("_mirror" if mir else "")
            R = _R_BASE @ rot_z(np.radians(k)) @ (MIRROR if mir else np.eye(3))
            out[name] = {"R": R, "gimbal": False}
    for k in (0, 90, 180, 270):
        out[f"gimbal_rot{k}"] = {"R": _R_BASE @ rot_z(np.radians(k)), "gimbal": True}
    return out


@dataclass
class Mount:
    variant: str = "rot0"
    roll_off: float = 0.0   # [deg] odejmowany od roll z telemetrii (np. trym AHRS/krzywy montaż)
    pitch_off: float = 0.0
    yaw_off: float = 0.0
    latency_scale: float = 1.0  # pozycja ekstrapolowana o latency_scale * zmierzone opóźnienie zdjęcia

    @property
    def R(self) -> np.ndarray:
        return mount_variants()[self.variant]["R"]

    @property
    def gimbal(self) -> bool:
        return mount_variants()[self.variant]["gimbal"]


# ============================================================================ układ lokalny
class LocalFrame:
    """Lokalny układ metryczny (azymutalny równoodległościowy) wokół punktu odniesienia."""

    def __init__(self, lat0: float, lon0: float):
        self.lat0, self.lon0 = lat0, lon0
        proj = f"+proj=aeqd +lat_0={lat0} +lon_0={lon0} +x_0=0 +y_0=0 +ellps=WGS84 +units=m"
        self._fwd = Transformer.from_crs("EPSG:4326", proj, always_xy=True)
        self._inv = Transformer.from_crs(proj, "EPSG:4326", always_xy=True)

    def to_ne(self, lat, lon):
        e, n = self._fwd.transform(np.asarray(lon, float), np.asarray(lat, float))
        return np.asarray(n), np.asarray(e)

    def to_latlon(self, n, e):
        lon, lat = self._inv.transform(np.asarray(e, float), np.asarray(n, float))
        return np.asarray(lat), np.asarray(lon)


# ============================================================================ teren (NMT)
class Terrain:
    """Siatka wysokości terenu z NMT GUGiK (cache w JSON), interpolacja dwuliniowa w układzie lokalnym."""

    URL = "https://services.gugik.gov.pl/nmt/?request=GetHByXY&x={x:.2f}&y={y:.2f}"

    def __init__(self, frame: LocalFrame, cache: Path, n_range=(-250, 250), e_range=(-300, 300), step=25.0,
                 fixed_msl: float | None = None):
        self.frame = frame
        self.fixed = fixed_msl
        if fixed_msl is not None:
            log.info(f"Teren: stała wysokość {fixed_msl:.2f} m n.p.m. (z configu)")
            return
        self.ns = np.arange(n_range[0], n_range[1] + 1e-6, step)
        self.es = np.arange(e_range[0], e_range[1] + 1e-6, step)
        key = {"lat0": frame.lat0, "lon0": frame.lon0, "n": list(n_range), "e": list(e_range), "step": step}
        if cache.exists():
            data = json.loads(cache.read_text())
            if data.get("key") == key:
                self.H = np.array(data["H"])
                log.info(f"Teren: siatka NMT z cache {cache} ({self.H.shape}), "
                         f"zakres {self.H.min():.2f}-{self.H.max():.2f} m")
                return
        self.H = self._download()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"key": key, "source": "GUGiK NMT GetHByXY (PL-EVRF2007-NH)",
                                     "H": self.H.tolist()}))
        log.info(f"Teren: pobrano siatkę NMT {self.H.shape}, zakres {self.H.min():.2f}-{self.H.max():.2f} m")

    def _download(self) -> np.ndarray:
        import requests
        from concurrent.futures import ThreadPoolExecutor
        to92 = Transformer.from_crs("EPSG:4326", "EPSG:2180", always_xy=True)
        NN, EE = np.meshgrid(self.ns, self.es, indexing="ij")
        lat, lon = self.frame.to_latlon(NN.ravel(), EE.ravel())
        X92e, Y92n = to92.transform(lon, lat)  # EPSG:2180: easting, northing

        def q(i):
            for _ in range(3):
                try:
                    r = requests.get(self.URL.format(x=Y92n[i], y=X92e[i]), timeout=20)
                    return float(r.text.strip())
                except Exception as e:  # noqa
                    err = e
            log.warning(f"NMT: brak wysokości dla punktu {i}: {err}")
            return np.nan

        with ThreadPoolExecutor(8) as ex:
            h = np.array(list(ex.map(q, range(len(lat)))))
        if np.isnan(h).any():
            h[np.isnan(h)] = np.nanmedian(h)
        return h.reshape(NN.shape)

    def height(self, n, e) -> np.ndarray:
        n = np.asarray(n, float)
        if self.fixed is not None:
            return np.full_like(n, self.fixed)
        e = np.asarray(e, float)
        fi = np.clip((n - self.ns[0]) / (self.ns[1] - self.ns[0]), 0, len(self.ns) - 1.001)
        fj = np.clip((e - self.es[0]) / (self.es[1] - self.es[0]), 0, len(self.es) - 1.001)
        i0, j0 = fi.astype(int), fj.astype(int)
        di, dj = fi - i0, fj - j0
        H = self.H
        return (H[i0, j0] * (1 - di) * (1 - dj) + H[i0 + 1, j0] * di * (1 - dj)
                + H[i0, j0 + 1] * (1 - di) * dj + H[i0 + 1, j0 + 1] * di * dj)


# ============================================================================ telemetria
def _file_time(name: str) -> float:
    p = name.split("_")
    return dt.datetime.strptime(p[1] + p[2] + p[3], "%Y%m%d%H%M%S%f").timestamp()


def load_telemetry(dataset: Path, frame: LocalFrame, terrain: Terrain, latency_scale: float = 1.0) -> pd.DataFrame:
    """Wczytuje telemetry.jsonl; pozycja ekstrapolowana na chwilę zdjęcia, AGL z NMT pod samolotem.

    Opóźnienie zdjęcia względem pozycji: latency = t_zdjęcia (z nazwy pliku) - pi_time + position_age.
    Pozycja użyta do geolokalizacji: p = p_EKF + latency_scale * v * latency (latency_scale z kalibracji).
    Kolumny *_raw zachowują pozycję bez korekty (kalibracja przelicza ją dla różnych latency_scale).
    """
    rows = [json.loads(l) for l in open(dataset / "telemetry.jsonl") if l.strip()]
    df = pd.DataFrame(rows)
    df["n_raw"], df["e_raw"] = frame.to_ne(df.lat.values, df.lon.values)
    df["alt_raw"] = df.alt_msl_m
    try:
        df["latency_s"] = df.file.map(_file_time) - df.pi_time + df.position_age
    except Exception:  # nazwa pliku w innym formacie
        df["latency_s"] = df.position_age
    df["latency_s"] = df.latency_s.clip(0, 0.5)
    apply_latency(df, latency_scale)
    df["terrain_msl_m"] = terrain.height(df.n.values, df.e.values)
    df["agl_m"] = df.alt_msl_m - df.terrain_msl_m
    return df


def apply_latency(df: pd.DataFrame, scale: float) -> pd.DataFrame:
    """Ustawia n, e, alt_msl_m = surowa pozycja + scale * v * latency (w miejscu)."""
    t = scale * df.latency_s
    df["n"] = df.n_raw + df.vn_ms * t
    df["e"] = df.e_raw + df.ve_ms * t
    df["alt_msl_m"] = df.alt_raw - df.vd_ms * t
    return df


def filter_images(tel: pd.DataFrame, f: dict) -> pd.DataFrame:
    """Dodaje kolumny usable/reject_reason. Odrzucenie loguje funkcja wywołująca."""
    med = tel.agl_m.median()
    reasons = []
    for _, r in tel.iterrows():
        rs = []
        if abs(r.agl_m - med) > f["agl_tolerance_m"]:
            rs.append(f"AGL {r.agl_m:.1f} m odbiega od mediany {med:.1f} m")
        if abs(r.roll_deg) > f["max_abs_roll_deg"]:
            rs.append(f"|roll|={abs(r.roll_deg):.1f}>{f['max_abs_roll_deg']}")
        if abs(r.pitch_deg) > f["max_abs_pitch_deg"]:
            rs.append(f"|pitch|={abs(r.pitch_deg):.1f}>{f['max_abs_pitch_deg']}")
        if r.position_age > f["max_position_age_s"] or bool(r.get("position_stale", False)):
            rs.append(f"pozycja nieświeża (age={r.position_age:.2f}s)")
        if f.get("require_fix", True) and not bool(r.get("has_fix", True)):
            rs.append("brak fixa GPS")
        if r.groundspeed_ms < f.get("min_groundspeed_ms", 0):
            rs.append(f"prędkość {r.groundspeed_ms:.1f} m/s")
        reasons.append("; ".join(rs))
    tel = tel.copy()
    tel["reject_reason"] = reasons
    tel["usable"] = tel.reject_reason == ""
    return tel


# ============================================================================ projekcja
def project(cam: Camera, mount: Mount, u, v, roll, pitch, yaw, alt_msl, n0, e0, terrain: Terrain,
            n_iter: int = 3):
    """Wektorowo: piksele (u,v) + stan samolotu -> (N, E, AGL_w_punkcie, valid). Wszystkie argumenty (N,)."""
    u = np.atleast_1d(np.asarray(u, float))
    r_cam = cam.rays(u, v)                                     # (N,3)
    r_body = r_cam @ mount.R.T                                 # (N,3)
    roll = np.atleast_1d(np.asarray(roll, float)) - mount.roll_off
    pitch = np.atleast_1d(np.asarray(pitch, float)) - mount.pitch_off
    yaw = np.atleast_1d(np.asarray(yaw, float)) + mount.yaw_off
    if mount.gimbal:
        roll = np.zeros_like(roll)
        pitch = np.zeros_like(pitch)
    R = R_ned_body(roll, pitch, yaw)
    r_ned = np.einsum("nij,nj->ni", R, r_body)
    down = r_ned[:, 2]
    valid = down > 0.05                                        # promień musi iść w dół
    down = np.where(valid, down, np.nan)
    n0 = np.asarray(n0, float)
    e0 = np.asarray(e0, float)
    alt = np.asarray(alt_msl, float)
    h = terrain.height(n0, e0)
    for _ in range(n_iter):                                     # teren pod punktem przecięcia
        agl = alt - h
        t = agl / down
        n = n0 + t * r_ned[:, 0]
        e = e0 + t * r_ned[:, 1]
        h = terrain.height(np.nan_to_num(n), np.nan_to_num(e))
    return n, e, alt - h, valid


def geolocate_detections(dets: pd.DataFrame, tel: pd.DataFrame, cam: Camera, mount: Mount,
                         terrain: Terrain) -> pd.DataFrame:
    """Łączy detekcje z telemetrią (po polu file) i liczy położenie N/E każdej detekcji."""
    m = dets.merge(tel[["file", "n", "e", "alt_msl_m", "agl_m", "roll_deg", "pitch_deg", "yaw_deg",
                        "gps_h_acc_m", "gps_v_acc_m", "usable", "reject_reason", "groundspeed_ms"]],
                   on="file", how="left")
    if m.n.isna().any():
        log.warning(f"{int(m.n.isna().sum())} detekcji bez telemetrii - pomijam")
        m = m[~m.n.isna()].copy()
    n, e, agl_t, valid = project(cam, mount, m.cx.values, m.cy.values, m.roll_deg.values, m.pitch_deg.values,
                                 m.yaw_deg.values, m.alt_msl_m.values, m.n.values, m.e.values, terrain)
    m["tn"], m["te"], m["agl_target_m"], m["ray_valid"] = n, e, agl_t, valid
    return m


# ============================================================================ niepewność
def mc_uncertainty(cam: Camera, mount: Mount, row, terrain: Terrain, sigma_att_deg: float, sigma_agl: float,
                   sigma_px: float, n: int, rng: np.random.Generator) -> tuple[float, float, np.ndarray]:
    """Monte Carlo: GPS (gps_h_acc_m jako 1 sigma na oś), AGL, orientacja, piksel -> kowariancja N/E [m^2]."""
    sh = float(row.gps_h_acc_m) / np.sqrt(2)  # h_acc to błąd poziomy (radialny) -> na oś
    u = row.cx + rng.normal(0, sigma_px, n)
    v = row.cy + rng.normal(0, sigma_px, n)
    roll = row.roll_deg + rng.normal(0, sigma_att_deg, n)
    pitch = row.pitch_deg + rng.normal(0, sigma_att_deg, n)
    yaw = row.yaw_deg + rng.normal(0, sigma_att_deg, n)
    alt = row.alt_msl_m + rng.normal(0, sigma_agl, n)
    n0 = row.n + rng.normal(0, sh, n)
    e0 = row.e + rng.normal(0, sh, n)
    N, E, _, ok = project(cam, mount, u, v, roll, pitch, yaw, alt, n0, e0, terrain, n_iter=1)
    P = np.stack([N[ok], E[ok]])
    cov = np.cov(P)
    return float(np.sqrt(cov[0, 0])), float(np.sqrt(cov[1, 1])), cov


# ============================================================================ kalibracja montażu
def concentration_score(n: np.ndarray, e: np.ndarray, w: np.ndarray, sigma: float = 3.0) -> tuple[float, int]:
    """Wysokość maksimum gęstości jądrowej (ważonej pewnością) - im bardziej skupione położenia
    tego samego obiektu, tym wyższa. Odporne na fałszywe alarmy (leżą daleko od maksimum)."""
    if len(n) == 0:
        return 0.0, -1
    d2 = (n[:, None] - n[None, :]) ** 2 + (e[:, None] - e[None, :]) ** 2
    dens = (np.exp(-d2 / (2 * sigma ** 2)) * w[None, :]).sum(1)
    i = int(np.argmax(dens))
    return float(dens[i]), i


def spread_stats(n, e, center_idx: int, radius: float = 15.0) -> dict:
    """Rozrzut wokół najgęstszego punktu: liczba inlierów (r<radius), RMS, std N/E, mediana odl."""
    if center_idx < 0:
        return {"inliers": 0}
    d = np.hypot(n - n[center_idx], e - e[center_idx])
    m = d < radius
    cn, ce = n[m].mean(), e[m].mean()
    dd = np.hypot(n[m] - cn, e[m] - ce)
    return {"inliers": int(m.sum()), "total": int(len(n)), "rms_m": float(np.sqrt((dd ** 2).mean())),
            "median_m": float(np.median(dd)), "std_n": float(n[m].std()), "std_e": float(e[m].std()),
            "max_m": float(dd.max())}


def calibrate(sets: list[tuple[pd.DataFrame, pd.DataFrame]], cam: Camera, terrain: Terrain,
              coarse=np.arange(-14, 14.01, 2.0), fine_step: float = 0.5, min_conf: float = 0.4,
              kernel_m: float = 3.0, latency_scales=(0.0, 0.5, 1.0), gcp: list | None = None,
              variants: list[str] | None = None) -> tuple[Mount, pd.DataFrame]:
    """Wybór wariantu montażu, offsetów roll/pitch i skali korekty opóźnienia.

    sets: lista (detekcje, telemetria) dla przelotów (ten sam zestaw kamera+autopilot).
    Wynik = suma po (przelot, klasa) maksimum gęstości jądrowej położeń detekcji (jądro Gaussa kernel_m,
    wagi = pewność) - "ile detekcji się pokrywa" - plus opcjonalnie składnik punktu kontrolnego (GCP):
    gcp = lista (obserwacje: DataFrame z u, v i telemetrią, (n, e) z ortofoto); dla GCP położenie
    prawdziwe jest znane, więc składnik = suma exp(-d^2/2s^2) odległości od niego (ta sama jednostka).
    Przeszukanie: warianty x offsety co 2° (±14°) x latency_scale, potem co 0.5° (±2°) wokół najlepszego.
    """
    variants = variants or list(mount_variants())
    cols = ["file", "n_raw", "e_raw", "alt_raw", "vn_ms", "ve_ms", "vd_ms", "latency_s", "roll_deg",
            "pitch_deg", "yaw_deg", "usable"]
    prepared = []
    for d, t in sets:
        g = d[d.conf >= min_conf].merge(t[cols], on="file")
        prepared.append(g[g.usable.astype(bool)].reset_index(drop=True))
    gcp = gcp or []

    def pos(g, ls):
        tt = ls * g.latency_s.values
        return (g.n_raw.values + g.vn_ms.values * tt, g.e_raw.values + g.ve_ms.values * tt,
                g.alt_raw.values - g.vd_ms.values * tt)

    def score(mount: Mount) -> tuple[float, dict]:
        tot, det = 0.0, {}
        for k, g in enumerate(prepared):
            n0, e0, alt = pos(g, mount.latency_scale)
            n, e, _, ok = project(cam, mount, g.cx.values, g.cy.values, g.roll_deg.values, g.pitch_deg.values,
                                  g.yaw_deg.values, alt, n0, e0, terrain, n_iter=1)
            for c in (0, 1):
                m = ok & (g.cls.values == c)
                s, i = concentration_score(n[m], e[m], g.conf.values[m], kernel_m)
                tot += s
                det[f"{k}_{c}"] = spread_stats(n[m], e[m], i)
        for j, (obs, (gn, ge)) in enumerate(gcp):
            n0, e0, alt = pos(obs, mount.latency_scale)
            n, e, _, ok = project(cam, mount, obs.u.values, obs.v.values, obs.roll_deg.values,
                                  obs.pitch_deg.values, obs.yaw_deg.values, alt, n0, e0, terrain, n_iter=1)
            d2 = (n[ok] - gn) ** 2 + (e[ok] - ge) ** 2
            tot += float(np.exp(-d2 / (2 * kernel_m ** 2)).sum())
            det[f"gcp{j}"] = {"rms_m": float(np.sqrt(d2.mean())), "n": int(ok.sum())}
        return tot, det

    rows = []

    def add(mount):
        s, det = score(mount)
        rows.append({"variant": mount.variant, "roll_off": mount.roll_off, "pitch_off": mount.pitch_off,
                     "latency_scale": mount.latency_scale, "score": s, "detail": json.dumps(det)})

    for name in variants:
        for ls in latency_scales:
            if mount_variants()[name]["gimbal"]:
                add(Mount(name, latency_scale=ls))
                continue
            for ro in coarse:
                for po in coarse:
                    add(Mount(name, float(ro), float(po), latency_scale=ls))
    res = pd.DataFrame(rows)
    best = res.sort_values("score", ascending=False).iloc[0]
    if not mount_variants()[best.variant]["gimbal"]:
        fine = np.arange(-2.0, 2.01, fine_step)
        for dr in fine:
            for dp in fine:
                add(Mount(best.variant, float(best.roll_off + dr), float(best.pitch_off + dp),
                          latency_scale=float(best.latency_scale)))
        res = pd.DataFrame(rows)
    res = res.sort_values("score", ascending=False).reset_index(drop=True)
    for name in variants:
        r = res[res.variant == name].iloc[0]
        log.info(f"Kalibracja: wariant {name:<14s} najlepszy score={r.score:7.2f} (roll_off={r.roll_off:+.1f}, "
                 f"pitch_off={r.pitch_off:+.1f}, latency_scale={r.latency_scale:.1f})")
    b = res.iloc[0]
    log.info(f"Kalibracja: WYBRANO {b.variant} roll_off={b.roll_off:+.2f} pitch_off={b.pitch_off:+.2f} "
             f"latency_scale={b.latency_scale:.1f} score={b.score:.2f}")
    return Mount(b.variant, float(b.roll_off), float(b.pitch_off), latency_scale=float(b.latency_scale)), res


def evaluate_mount(sets, cam, terrain, mount: Mount, min_conf: float = 0.4) -> dict:
    """Rozrzut położeń (wokół najgęstszego punktu, r<15 m) dla danego montażu - do raportu przed/po."""
    out = {}
    for k, (d, t) in enumerate(sets):
        t = apply_latency(t.copy(), mount.latency_scale)
        g = geolocate_detections(d[d.conf >= min_conf], t, cam, mount, terrain)
        g = g[g.usable.astype(bool) & g.ray_valid]
        for c in (0, 1):
            gc = g[g.cls == c]
            _, i = concentration_score(gc.tn.values, gc.te.values, gc.conf.values)
            out[f"{k}_{c}"] = spread_stats(gc.tn.values, gc.te.values, i)
    return out
