"""Model ruchu ładunku po zwolnieniu.

Model 3D (N, E, D) punktu materialnego z oporem kwadratowym względem powietrza:
    dv/dt = g*e_D - (rho*Cd*A / (2m)) * |v - w| * (v - w)
    dx/dt = v
gdzie w - wiatr (N, E, 0). Całkowanie RK4 ze stałym krokiem dt, koniec przy przecięciu z ziemią
(interpolacja liniowa ostatniego kroku). Opóźnienie zwolnienia: przez `release_delay_s` ładunek
leci z samolotem (ruch jednostajny z prędkością samolotu), dopiero potem spada.
Rzut w próżni (Cd=0): t = sqrt(2h/g), zasięg = V*t - rozwiązanie analityczne do porównania.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .logger import get_logger

log = get_logger("ballistics")


@dataclass
class Payload:
    mass_kg: float = 0.5
    cd: float = 0.47
    area_m2: float = 0.0079
    air_density: float = 1.2
    release_delay_s: float = 0.2
    dt_s: float = 0.001
    wind_ne_ms: tuple = (0.0, 0.0)
    g: float = 9.80665

    @classmethod
    def from_cfg(cls, c: dict) -> "Payload":
        return cls(c["mass_kg"], c["cd"], c["area_m2"], c["air_density"], c["release_delay_s"], c["dt_s"],
                   tuple(c["wind_ne_ms"]), c["g"])

    @property
    def k(self) -> float:
        """Współczynnik oporu na jednostkę masy [1/m]."""
        return self.air_density * self.cd * self.area_m2 / (2 * self.mass_kg)

    @property
    def v_terminal(self) -> float:
        return float(np.sqrt(self.g / self.k)) if self.k > 0 else float("inf")


@dataclass
class DropResult:
    time_fall_s: float        # czas od fizycznego oddzielenia do uderzenia
    time_total_s: float       # czas od komendy zwolnienia (z opóźnieniem)
    along_m: float            # przesunięcie wzdłuż kursu od punktu KOMENDY do uderzenia
    cross_m: float            # przesunięcie w prawo od kursu
    impact_speed_ms: float
    trajectory: np.ndarray    # (K, 4): t, along, cross, height


def simulate(p: Payload, speed_ms: float, height_m: float, heading_deg: float = 0.0,
             keep_traj: bool = False) -> DropResult:
    """Symulacja zrzutu przy locie poziomym z prędkością `speed_ms` (względem ziemi) i kursem heading."""
    h = np.radians(heading_deg)
    ux = np.array([np.cos(h), np.sin(h), 0.0])          # jednostkowy wektor kursu w NED
    uy = np.array([-np.sin(h), np.cos(h), 0.0])         # w prawo od kursu
    w = np.array([p.wind_ne_ms[0], p.wind_ne_ms[1], 0.0])
    v = speed_ms * ux
    x = v * p.release_delay_s                           # opóźnienie mechanizmu: lot razem z samolotem
    x[2] = -height_m                                    # D = -wysokość (ziemia w D=0)
    k, g = p.k, p.g

    def acc(vel):
        rel = vel - w
        return np.array([0.0, 0.0, g]) - k * np.linalg.norm(rel) * rel

    t, dt = 0.0, p.dt_s
    traj = [(0.0, x.copy())] if keep_traj else None
    while True:
        # RK4 dla stanu (x, v)
        a1 = acc(v)
        k1x, k1v = v, a1
        k2x, k2v = v + 0.5 * dt * k1v, acc(v + 0.5 * dt * k1v)
        k3x, k3v = v + 0.5 * dt * k2v, acc(v + 0.5 * dt * k2v)
        k4x, k4v = v + dt * k3v, acc(v + dt * k3v)
        xn = x + dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        vn = v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        if xn[2] >= 0:                                   # przecięcie z ziemią w tym kroku
            f = -x[2] / (xn[2] - x[2])
            x = x + f * (xn - x)
            v = v + f * (vn - v)
            t += f * dt
            if keep_traj:
                traj.append((t, x.copy()))
            break
        x, v, t = xn, vn, t + dt
        if keep_traj and int(round(t / dt)) % 20 == 0:
            traj.append((t, x.copy()))
        if t > 120:
            raise RuntimeError("Symulacja nie zbiegła (t>120 s)")
    tr = np.array([(tt, xx @ ux, xx @ uy, -xx[2]) for tt, xx in traj]) if keep_traj else np.empty((0, 4))
    return DropResult(t, t + p.release_delay_s, float(x @ ux), float(x @ uy), float(np.linalg.norm(v)), tr)


def vacuum(speed_ms: float, height_m: float, g: float = 9.80665, delay_s: float = 0.0) -> tuple[float, float]:
    """Rzut poziomy w próżni: (czas spadania, zasięg od punktu komendy)."""
    t = float(np.sqrt(2 * height_m / g))
    return t, speed_ms * (t + delay_s)


def range_table(p: Payload, speeds, height_m: float) -> list[dict]:
    rows = []
    for V in speeds:
        r = simulate(p, V, height_m)
        tv, xv = vacuum(V, height_m, p.g)
        rows.append({"speed_ms": V, "t_fall_s": r.time_fall_s, "range_m": r.along_m,
                     "t_vac_s": tv, "range_vac_m": xv, "range_vac_delay_m": xv + V * p.release_delay_s,
                     "impact_speed_ms": r.impact_speed_ms})
    return rows


def sensitivity(p: Payload, speed_ms: float, height_m: float) -> list[dict]:
    """Wpływ zaburzeń na punkt uderzenia (przy niezmienionym punkcie zwolnienia)."""
    from dataclasses import replace
    base = simulate(p, speed_ms, height_m)
    cases = [
        ("prędkość -1 m/s", replace(p), speed_ms - 1, height_m),
        ("prędkość +1 m/s", replace(p), speed_ms + 1, height_m),
        ("wysokość -5 m", replace(p), speed_ms, height_m - 5),
        ("wysokość +5 m", replace(p), speed_ms, height_m + 5),
        ("Cd x0.5", replace(p, cd=p.cd * 0.5), speed_ms, height_m),
        ("Cd x2", replace(p, cd=p.cd * 2), speed_ms, height_m),
        ("masa x0.5", replace(p, mass_kg=p.mass_kg * 0.5), speed_ms, height_m),
        ("opóźnienie +0.1 s", replace(p, release_delay_s=p.release_delay_s + 0.1), speed_ms, height_m),
        ("wiatr czołowy 5 m/s", replace(p, wind_ne_ms=(-5.0, 0.0)), speed_ms, height_m),
        ("wiatr w plecy 5 m/s", replace(p, wind_ne_ms=(5.0, 0.0)), speed_ms, height_m),
        ("wiatr boczny 5 m/s (z lewej)", replace(p, wind_ne_ms=(0.0, 5.0)), speed_ms, height_m),
    ]
    out = []
    for name, pp, V, H in cases:
        r = simulate(pp, V, H, heading_deg=0.0)
        out.append({"case": name, "d_along_m": r.along_m - base.along_m, "d_cross_m": r.cross_m - base.cross_m,
                    "t_fall_s": r.time_fall_s, "miss_m": float(np.hypot(r.along_m - base.along_m,
                                                                       r.cross_m - base.cross_m))})
    return out


def release_offset(p: Payload, speed_ms: float, height_m: float, heading_deg: float) -> tuple[float, float, DropResult]:
    """Przesunięcie (N, E) od punktu KOMENDY zwolnienia do punktu uderzenia - z wiatrem.
    Punkt zwolnienia = cel - to przesunięcie."""
    r = simulate(p, speed_ms, height_m, heading_deg)
    h = np.radians(heading_deg)
    dn = r.along_m * np.cos(h) - r.cross_m * np.sin(h)
    de = r.along_m * np.sin(h) + r.cross_m * np.cos(h)
    return float(dn), float(de), r


def log_params(p: Payload) -> None:
    log.info(f"Parametry ładunku: m={p.mass_kg} kg Cd={p.cd} A={p.area_m2} m^2 rho={p.air_density} kg/m^3 "
             f"k={p.k:.5f} 1/m v_term={p.v_terminal:.1f} m/s opóźnienie={p.release_delay_s} s dt={p.dt_s} s "
             f"wiatr NE={p.wind_ne_ms} m/s")


# ============================================================================ raport
def report(cfg: dict, out_dir) -> str:
    """results/ballistics.md + ballistics.png: tabela zasięgów, porównanie z próżnią, wrażliwość."""
    from dataclasses import replace
    from pathlib import Path

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out_dir = Path(out_dir)
    p = Payload.from_cfg(cfg["payload"])
    H = cfg["drop"]["agl_m"]
    V0 = cfg["drop"]["speed_ms"]
    log_params(p)
    md = ["# Model ruchu ładunku - raport\n",
          f"Parametry (config.yaml): m = {p.mass_kg} kg, Cd = {p.cd}, A = {p.area_m2} m² "
          f"(k = ρCdA/2m = {p.k:.5f} 1/m, prędkość graniczna {p.v_terminal:.1f} m/s), ρ = {p.air_density} kg/m³, "
          f"opóźnienie zwolnienia {p.release_delay_s} s, wiatr {p.wind_ne_ms} m/s, RK4 dt = {p.dt_s} s, "
          f"wysokość zrzutu {H} m AGL.\n",
          "## Zasięg i czas spadania\n",
          "Zasięg liczony od punktu KOMENDY zwolnienia (z opóźnieniem mechanizmu) do uderzenia.\n",
          "| V [m/s] | t spadania [s] | zasięg z oporem [m] | t próżnia [s] | zasięg próżnia [m] "
          "| próżnia + opóźnienie [m] | różnica opór vs próżnia+opóźn. [m] | V uderzenia [m/s] |",
          "|---|---|---|---|---|---|---|---|"]
    for r in range_table(p, cfg["drop"]["speeds_table_ms"], H):
        md.append(f"| {r['speed_ms']} | {r['t_fall_s']:.3f} | {r['range_m']:.2f} | {r['t_vac_s']:.3f} | "
                  f"{r['range_vac_m']:.2f} | {r['range_vac_delay_m']:.2f} | "
                  f"{r['range_m'] - r['range_vac_delay_m']:+.2f} | {r['impact_speed_ms']:.1f} |")
    md += [f"\n## Wrażliwość (V = {V0} m/s, H = {H} m; przesunięcie punktu uderzenia przy niezmienionym "
           "punkcie zwolnienia)\n",
           "| zaburzenie | Δ wzdłuż kursu [m] | Δ w bok [m] | chybienie [m] | t spadania [s] |", "|---|---|---|---|---|"]
    for s in sensitivity(p, V0, H):
        md.append(f"| {s['case']} | {s['d_along_m']:+.2f} | {s['d_cross_m']:+.2f} | {s['miss_m']:.2f} | "
                  f"{s['t_fall_s']:.3f} |")
    md += ["\n## Wrażliwość na parametry ładunku (zasięg przy V = 14 m/s)\n",
           "| wariant ładunku | k [1/m] | zasięg [m] | t [s] |", "|---|---|---|---|"]
    variants = [("kula 0.5 kg fi 10 cm (domyślny)", p),
                ("butelka 0.5 l (0.55 kg, Cd 0.8, A 0.0050)", replace(p, mass_kg=0.55, cd=0.8, area_m2=0.0050)),
                ("woreczek 0.2 kg (Cd 1.0, A 0.02)", replace(p, mass_kg=0.2, cd=1.0, area_m2=0.02)),
                ("próżnia (Cd = 0)", replace(p, cd=0.0))]
    for name, pp in variants:
        r = simulate(pp, V0, H)
        md.append(f"| {name} | {pp.k:.5f} | {r.along_m:.2f} | {r.time_fall_s:.3f} |")
    # wykres
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for V in cfg["drop"]["speeds_table_ms"]:
        r = simulate(p, V, H, keep_traj=True)
        ax.plot(r.trajectory[:, 1], r.trajectory[:, 3], label=f"{V} m/s (opór)")
        t = np.linspace(0, np.sqrt(2 * H / p.g), 50)
        ax.plot(V * (t + p.release_delay_s), H - 0.5 * p.g * t ** 2, "k:", lw=0.8)
    ax.set_xlabel("odległość od punktu komendy zwolnienia [m]")
    ax.set_ylabel("wysokość [m]")
    ax.set_title("Tor ładunku: RK4 z oporem kwadratowym (linie ciągłe) vs próżnia (kropki)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_dir / "ballistics.png", dpi=120)
    plt.close(fig)
    txt = "\n".join(md) + "\n\n![tory](ballistics.png)\n"
    (out_dir / "ballistics.md").write_text(txt)
    return txt


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    import yaml

    from .logger import setup_logging
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = yaml.safe_load(open(cfg_path))
    setup_logging(cfg_path.parent / cfg["logging"]["dir"], run_name="ballistics")
    print(report(cfg, cfg_path.parent / cfg["paths"]["results"]))
