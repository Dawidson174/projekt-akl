"""Łączenie zgeolokalizowanych detekcji w cele (osobno dla każdej klasy).

1. DBSCAN w lokalnym układzie N/E (promień eps_m), osobno dla klasy.
2. Pozycja skupiska = średnia ważona wagami w_i = conf_i / sigma_i^2 (sigma_i - niepewność MC detekcji).
3. Niepewność pozycji celu = max(błąd średniej z wag, rozrzut obserwacji / sqrt(n), systematyczny błąd GPS):
   CEP50 ~ 1.1774*sigma_r, R95 ~ 2.4477*sigma_r (rozkład 2D o równych wariancjach).
4. Jeden cel na klasę na przelot: wybieramy skupisko o największej sumie pewności (sum conf);
   pozostałe oznaczamy jako odrzucone z powodem.
5. Zagregowana pewność: 1 - prod(1 - conf_i) po obserwacjach (prawdopodobieństwo, że co najmniej jedna
   detekcja jest prawdziwa, przy założeniu niezależności) - raportowana razem z max i średnią.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

from .logger import get_logger

log = get_logger("fuse")
CLASS_NAMES = ["mannequin", "tent"]


def cluster_class(g: pd.DataFrame, eps_m: float, min_samples: int) -> pd.DataFrame:
    g = g.copy()
    if len(g) == 0:
        g["cluster"] = []
        return g
    lab = DBSCAN(eps=eps_m, min_samples=min_samples).fit_predict(np.c_[g.tn.values, g.te.values])
    g["cluster"] = lab
    return g


def summarize_cluster(c: pd.DataFrame, gps_sys_m: float) -> dict:
    s2 = (c.sigma_n ** 2 + c.sigma_e ** 2) / 2.0           # wariancja na oś dla każdej obserwacji
    w = c.conf / s2
    w = w / w.sum()
    n = float((w * c.tn).sum())
    e = float((w * c.te).sum())
    k = len(c)
    # błąd średniej z modelu niepewności (obserwacje niezależne - optymistyczne)
    sig_model = float(np.sqrt(1.0 / (1.0 / s2).sum()))
    # rozrzut empiryczny
    dn, de = c.tn - n, c.te - e
    std_r = float(np.sqrt(((dn ** 2 + de ** 2) / 2).mean())) if k > 1 else float(np.sqrt(s2.iloc[0]))
    sig_emp = std_r / np.sqrt(k)
    # błąd GPS jest w dużej mierze systematyczny w krótkim przelocie -> nie maleje z liczbą obserwacji
    sigma = float(np.sqrt(max(sig_model, sig_emp) ** 2 + gps_sys_m ** 2))
    cov = np.cov(np.c_[c.tn, c.te].T) if k > 2 else np.diag([std_r ** 2, std_r ** 2])
    ev, evec = np.linalg.eigh(cov)
    ang = float(np.degrees(np.arctan2(evec[1, 1], evec[0, 1])))  # kierunek osi głównej od N do E
    return {"n": n, "e": e, "n_obs": k, "n_images": int(c.file.nunique()),
            "std_obs_m": std_r, "sigma_m": sigma, "cep50_m": 1.1774 * sigma, "r95_m": 2.4477 * sigma,
            "ellipse_obs_m": [float(2.4477 * np.sqrt(max(ev[1], 0))), float(2.4477 * np.sqrt(max(ev[0], 0)))],
            "ellipse_angle_deg": ang,
            "conf_max": float(c.conf.max()), "conf_mean": float(c.conf.mean()),
            "conf_agg": float(1 - np.prod(1 - c.conf.clip(0, 0.999))),
            "conf_sum": float(c.conf.sum()),
            "files": sorted(c.file.unique().tolist())}


def fuse(geo: pd.DataFrame, frame, cfg_fuse: dict, gps_sys_m: float) -> tuple[list[dict], pd.DataFrame]:
    """Zwraca (lista celów - po jednym na klasę, jeśli wykryto; detekcje z kolumną cluster/status)."""
    targets = []
    parts = []
    for c in (0, 1):
        g = geo[(geo.cls == c) & (geo.conf >= cfg_fuse["min_conf"])]
        g = cluster_class(g, cfg_fuse["eps_m"], cfg_fuse["min_samples"])
        name = CLASS_NAMES[c]
        if len(g) == 0:
            log.warning(f"Klasa {name}: BRAK detekcji po filtrach - cel niewykryty (failsafe: punkt zapasowy)")
            continue
        summ = []
        for cid, cc in g[g.cluster >= 0].groupby("cluster"):
            s = summarize_cluster(cc, gps_sys_m)
            s["cluster"] = int(cid)
            summ.append(s)
        summ.sort(key=lambda s: s["conf_sum"], reverse=True)
        best = summ[0]
        g["status"] = np.where(g.cluster == best["cluster"], "target", "rejected")
        parts.append(g)
        lat, lon = frame.to_latlon(best["n"], best["e"])
        best.update({"class": name, "lat": float(lat), "lon": float(lon),
                     "reliable": best["n_obs"] >= cfg_fuse["min_observations"]})
        targets.append(best)
        log.info(f"CEL {name}: lat={float(lat):.7f} lon={float(lon):.7f} sigma={best['sigma_m']:.2f} m "
                 f"CEP50={best['cep50_m']:.2f} m R95={best['r95_m']:.2f} m obs={best['n_obs']} "
                 f"(zdjęć {best['n_images']}) std_obs={best['std_obs_m']:.2f} m conf_max={best['conf_max']:.3f} "
                 f"conf_agg={best['conf_agg']:.3f}")
        if not best["reliable"]:
            log.warning(f"Cel {name} oparty na {best['n_obs']} obserwacji(ach) < {cfg_fuse['min_observations']} "
                        f"- niska wiarygodność")
        for s in summ[1:]:
            la, lo = frame.to_latlon(s["n"], s["e"])
            d = float(np.hypot(s["n"] - best["n"], s["e"] - best["e"]))
            log.info(f"Odrzucone skupisko {name} #{s['cluster']}: lat={float(la):.7f} lon={float(lo):.7f} "
                     f"obs={s['n_obs']} conf_sum={s['conf_sum']:.2f} < {best['conf_sum']:.2f}, "
                     f"odległość od celu {d:.1f} m (założenie: jeden obiekt klasy na przelot)")
    out = pd.concat(parts) if parts else geo.iloc[0:0].assign(cluster=[], status=[])
    return targets, out
