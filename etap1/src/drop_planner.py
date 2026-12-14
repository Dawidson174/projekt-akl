"""Planowanie przelotu zrzutowego: OBA zrzuty na jednej prostej, w jednym przelocie, bez zakrętu między nimi.

Kurs nad ziemią (course) psi = kierunek prostej przez oba cele (T1 -> T2). Dla każdego celu:
    D_i = T_i - d_i(psi),  d_i = przesunięcie komenda->uderzenie z modelu balistycznego (opóźnienie mechanizmu,
                                 opór, wiatr), liczone dla wysokości AGL nad danym celem
Bez wiatru d_i || u(psi), więc E, D1, T1, D2, T2 leżą na jednej prostej. Z wiatrem ładunek dryfuje w bok
(składowa cross), więc D1 i D2 przesuwają się o ten sam wektor dryfu: ścieżka nad ziemią nadal jest prostą
(przez D1 i D2, równoległą do T1T2), samolot leci na niej z kątem znoszenia (heading != course).
Kurs psi jest iterowany tak, by dokładnie pokrywał się z kierunkiem D1 -> D2.

Trasa: koniec przeszukiwania (pozycja, kurs) --Dubins (R_min)--> E = D1 - L_przed * u --prosto--> D1 --prosto-->
D2 --prosto--> X = D2 + L_za * u. Wybór kierunku przelotu (który cel pierwszy) = najkrótsza trasa od końca
przeszukiwania. Warunki brzegowe: odstęp czasu między zwolnieniami >= min_release_interval_s, poprawna
kolejność D1 przed D2 wzdłuż kursu, prędkość względem powietrza w zakresie platformy (przy wietrze).
Jeden punkt zrzutu (np. test) -> kurs wybierany przeglądem co approach_headings_step_deg.
"""
from __future__ import annotations

import itertools
import math

import numpy as np

from .ballistics import Payload, release_offset
from .logger import get_logger

log = get_logger("drop_planner")
TWO_PI = 2 * math.pi


# ============================================================================ Dubins
# Konwencja: układ (x=E, y=N) jak w matematyce, kąt theta od osi x przeciwnie do wskazówek zegara.
# Kurs lotniczy psi (od N zgodnie ze wskazówkami): theta = pi/2 - psi.

def _mod(a):
    return a % TWO_PI


def _dubins_words(alpha, beta, d):
    sa, sb, ca, cb = math.sin(alpha), math.sin(beta), math.cos(alpha), math.cos(beta)
    cab = math.cos(alpha - beta)
    out = {}
    # LSL
    p2 = 2 + d * d - 2 * cab + 2 * d * (sa - sb)
    if p2 >= 0:
        tmp = math.atan2(cb - ca, d + sa - sb)
        out["LSL"] = (_mod(-alpha + tmp), math.sqrt(p2), _mod(beta - tmp))
    # RSR
    p2 = 2 + d * d - 2 * cab + 2 * d * (sb - sa)
    if p2 >= 0:
        tmp = math.atan2(ca - cb, d - sa + sb)
        out["RSR"] = (_mod(alpha - tmp), math.sqrt(p2), _mod(-beta + tmp))
    # LSR
    p2 = -2 + d * d + 2 * cab + 2 * d * (sa + sb)
    if p2 >= 0:
        p = math.sqrt(p2)
        tmp = math.atan2(-ca - cb, d + sa + sb) - math.atan2(-2.0, p)
        out["LSR"] = (_mod(-alpha + tmp), p, _mod(-_mod(beta) + tmp))
    # RSL
    p2 = -2 + d * d + 2 * cab - 2 * d * (sa + sb)
    if p2 >= 0:
        p = math.sqrt(p2)
        tmp = math.atan2(ca + cb, d - sa - sb) - math.atan2(2.0, p)
        out["RSL"] = (_mod(alpha - tmp), p, _mod(beta - tmp))
    # RLR
    tmp = (6.0 - d * d + 2 * cab + 2 * d * (sa - sb)) / 8.0
    if abs(tmp) <= 1:
        p = _mod(TWO_PI - math.acos(tmp))
        t = _mod(alpha - math.atan2(ca - cb, d - sa + sb) + p / 2.0)
        out["RLR"] = (t, p, _mod(alpha - beta - t + p))
    # LRL
    tmp = (6.0 - d * d + 2 * cab + 2 * d * (sb - sa)) / 8.0
    if abs(tmp) <= 1:
        p = _mod(TWO_PI - math.acos(tmp))
        t = _mod(-alpha + math.atan2(-ca + cb, d + sa - sb) + p / 2.0)
        out["LRL"] = (t, p, _mod(_mod(beta) - alpha - t + p))
    return out


def dubins_shortest(q0, q1, r):
    """q = (x, y, theta). Zwraca (długość, typ, (t, p, q) znormalizowane)."""
    dx, dy = q1[0] - q0[0], q1[1] - q0[1]
    D = math.hypot(dx, dy)
    d = D / r
    th = _mod(math.atan2(dy, dx))
    alpha, beta = _mod(q0[2] - th), _mod(q1[2] - th)
    best = None
    for w, (t, p, q) in _dubins_words(alpha, beta, d).items():
        L = (t + p + q) * r
        if best is None or L < best[0]:
            best = (L, w, (t, p, q))
    return best


def dubins_sample(q0, word, params, r, step=2.0):
    """Punkty (x, y) wzdłuż ścieżki Dubinsa."""
    x, y, th = q0
    pts = [(x, y)]
    for seg, length in zip(word, params):
        L = length * r
        n = max(1, int(L / step))
        ds = L / n
        for _ in range(n):
            if seg == "S":
                x += ds * math.cos(th)
                y += ds * math.sin(th)
            else:
                k = 1.0 if seg == "L" else -1.0
                dth = k * ds / r
                x += r / k * (math.sin(th + dth) - math.sin(th))
                y += -r / k * (math.cos(th + dth) - math.cos(th))
                th += dth
            pts.append((x, y))
    return pts


def heading_to_theta(psi_deg):
    return _mod(math.pi / 2 - math.radians(psi_deg))


# ============================================================================ planowanie
def turn_radius(v, bank_deg, g=9.80665):
    return v * v / (g * math.tan(math.radians(bank_deg)))


def targets_with_fallback(detected: dict, fallback: dict, classes=("mannequin", "tent")):
    """Cele do planowania: wykryte + punkty zapasowe (config.fallback_targets) dla klas niewykrytych
    (failsafe, karta rozdz. 4.1). Zwraca (targets {klasa: (n, e)}, used_fallback {klasa: bool}).
    Dwa cele -> prosta przez cel i punkt zapasowy albo przez dwa punkty zapasowe - ta sama logika przelotu."""
    out, fb = {}, {}
    for c in classes:
        if c in detected:
            out[c], fb[c] = tuple(map(float, detected[c])), False
        elif c in fallback:
            out[c], fb[c] = tuple(map(float, fallback[c])), True
            log.warning(f"FAILSAFE: klasa {c} niewykryta -> punkt zapasowy z config.fallback_targets "
                        f"N/E=({out[c][0]:.1f}, {out[c][1]:.1f}) m")
    return out, fb


def _unit(psi_deg):
    h = math.radians(psi_deg)
    return np.array([math.cos(h), math.sin(h)])          # (N, E)


def _bearing(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360


def _offset(payload: Payload, V, agl, psi, cache):
    key = (round(agl, 3), round(psi, 6))
    if key not in cache:
        cache[key] = release_offset(payload, V, agl, psi)
    return cache[key]


def _pass_geometry(order, targets, V, alt_msl, payload, terrain_fn, cache, psi0=None):
    """Punkty zwolnienia dla kolejności celów; kurs iterowany do kierunku D1 -> D2 (zbieżny w 2-3 krokach)."""
    T = [np.asarray(targets[n], float) for n in order]
    psi = psi0 if psi0 is not None else _bearing(T[0], T[-1])
    for _ in range(6):
        D, offs = [], []
        for t in T:
            agl = alt_msl - float(terrain_fn(t[0], t[1]))
            dn, de, res = _offset(payload, V, agl, psi, cache)
            D.append(t - np.array([dn, de]))
            offs.append((dn, de, res, agl))
        if len(D) < 2:
            break
        new = _bearing(D[0], D[1])
        if abs((new - psi + 180) % 360 - 180) < 1e-6:
            break
        psi = new
    return psi, D, offs


def plan(targets: dict, start_ne: tuple, start_heading_deg: float, payload: Payload, cfg_drop: dict,
         terrain_fn, orders=None, straight_fn=None) -> dict:
    """targets: {'mannequin': (n, e), 'tent': (n, e)} (1 lub 2 cele); start = koniec przeszukiwania.
    orders: opcjonalnie lista dopuszczalnych kolejności celów (np. [('tent', 'mannequin')]) - wywołujący (Etap 2)
    może wymusić kierunek przelotu, np. gdy w przeciwnym prędkość względem powietrza wypada poza zakres platformy.
    straight_fn: opcjonalnie funkcja kurs [deg] -> długość prostej przed D1 [m] (Etap 2: zależna od wiatru na tym
    kursie); None = cfg_drop['straight_min_m'].
    cfg_drop['turn_speed_ms']: opcjonalnie prędkość do promienia łuków dojścia (Etap 2: największa prędkość nad ziemią
    w zakręcie przy wietrze); brak = speed_ms.
    Zwraca plan jednego przelotu zrzutowego: kurs, wejście, D1, D2, punkty uderzenia, trasa (N/E)."""
    V = cfg_drop["speed_ms"]
    H = cfg_drop["agl_m"]
    L = cfg_drop["straight_min_m"]
    L_after = cfg_drop.get("straight_after_m", L)
    dt_min = cfg_drop.get("min_release_interval_s", 1.0)
    Rmin = turn_radius(cfg_drop.get("turn_speed_ms") or V, cfg_drop["bank_max_deg"], payload.g)
    names = list(targets)
    alt_msl = H + float(np.mean([float(terrain_fn(*targets[n])) for n in names]))
    log.info(f"Planowanie przelotu zrzutowego: V={V} m/s (względem ziemi), H={H} m AGL ({alt_msl:.1f} m MSL), "
             f"Rmin={Rmin:.1f} m (phi_max={cfg_drop['bank_max_deg']} deg), prosta przed D1 >= {L} m, za D2 {L_after} m, "
             f"min. odstęp zwolnień {dt_min} s, wiatr NE={payload.wind_ne_ms} m/s, start N/E=({start_ne[0]:.1f},"
             f"{start_ne[1]:.1f}) kurs {start_heading_deg:.1f} deg")
    q0 = (start_ne[1], start_ne[0], heading_to_theta(start_heading_deg))
    cache = {}
    cands = []
    if len(names) >= 2:
        allowed = list(itertools.permutations(names[:2]))
        if orders is not None:
            allowed = [tuple(o) for o in orders if tuple(o) in allowed]
            if not allowed:
                raise ValueError(f"orders={orders}: brak dopuszczalnej kolejności dla celów {names[:2]}")
        cands = [(o, None) for o in allowed]
    else:
        cands = [((names[0],), float(psi)) for psi in np.arange(0, 360, cfg_drop.get("approach_headings_step_deg", 5.0))]
    best, considered = None, []
    for order, psi0 in cands:
        psi, D, offs = _pass_geometry(order, targets, V, alt_msl, payload, terrain_fn, cache, psi0)
        u = _unit(psi)
        if straight_fn is not None:
            L = float(straight_fn(psi))
        E = D[0] - L * u
        X = D[-1] + L_after * u
        dub = dubins_shortest(q0, (E[1], E[0], heading_to_theta(psi)), Rmin)
        span = float(np.dot(D[-1] - D[0], u))
        cost = dub[0] + L + span + L_after
        if len(order) == 2:
            considered.append((order, psi, dub[0], cost))
            log.info(f"  wariant {' -> '.join(order)}: kurs {psi:.1f} deg, dojście Dubinsa {dub[1]} {dub[0]:.0f} m, "
                     f"trasa do końca prostej {cost:.0f} m")
        if best is None or cost < best["length"]:
            best = {"length": cost, "order": order, "psi": psi, "D": D, "offs": offs, "E": E, "X": X, "dub": dub,
                    "span": span, "L": L}
    order, psi, D, offs, E, X = best["order"], best["psi"], best["D"], best["offs"], best["E"], best["X"]
    L = best["L"]
    L_d, word, params = best["dub"]
    u = _unit(psi)
    # --- warunki brzegowe
    span = best["span"]
    interval = span / V if len(D) == 2 else float("nan")
    order_ok = len(D) < 2 or span > 0
    interval_ok = len(D) < 2 or interval >= dt_min
    if not order_ok:
        log.error(f"Kolejność punktów zwolnienia niezgodna z kursem (D2 przed D1, {span:.2f} m)")
    if not interval_ok:
        log.error(f"Cele za blisko wzdłuż kursu: odstęp zwolnień {interval:.2f} s < {dt_min} s "
                  f"({span:.1f} m przy {V} m/s) - dwa zwolnienia w jednym przelocie niewykonalne; potrzebny drugi "
                  f"przelot albo mniejsza prędkość (przy {cfg_drop.get('speed_min_ms', 12.0)} m/s: "
                  f"{span / cfg_drop.get('speed_min_ms', 12.0):.2f} s)")
    # kurs samolotu (heading) i prędkość względem powietrza przy wietrze
    w = np.asarray(payload.wind_ne_ms, float)
    v_air = V * u - w
    heading = math.degrees(math.atan2(v_air[1], v_air[0])) % 360
    airspeed = float(np.linalg.norm(v_air))
    crab = (heading - psi + 180) % 360 - 180
    lim = (cfg_drop.get("speed_min_ms"), cfg_drop.get("speed_max_ms"))
    if lim[0] is not None and not (lim[0] <= airspeed <= lim[1]):
        log.warning(f"Prędkość względem powietrza {airspeed:.1f} m/s poza zakresem platformy {lim} m/s")
    # odległość celów od prostej przelotu (w prawo > 0): 0 bez wiatru, = dryf ładunku przy bocznym wietrze
    dev = []
    for n in order:
        v = np.asarray(targets[n], float) - D[0]
        dev.append(float(u[0] * v[1] - u[1] * v[0]))
    # --- trasa do wizualizacji (N, E)
    pts = dubins_sample(q0, word, params, Rmin)
    path = [(y, x) for x, y in pts] + [tuple(E)] + [tuple(d) for d in D] + [tuple(X)]
    direct = L_d - math.hypot(E[0] - start_ne[0], E[1] - start_ne[1]) < 1.0
    maneuver = ("prosto z końca przeszukiwania" if direct else
                f"Dubins {word}: łuki {params[0] * Rmin:.0f} m / {params[2] * Rmin:.0f} m, prosta {params[1] * Rmin:.0f} m"
                if word[1] == "S" else f"Dubins {word} (pętla/zawrót): {L_d:.0f} m")
    drops = []
    for i, name in enumerate(order):
        dn, de, res, agl = offs[i]
        tn, te = targets[name]
        rn, re_ = float(D[i][0]), float(D[i][1])
        # niezależne sprawdzenie: symulacja zrzutu z D_i przy kursie psi -> punkt uderzenia
        chk = release_offset(payload, V, agl, psi)
        imp_n, imp_e = rn + chk[0], re_ + chk[1]
        drops.append({
            "target": name, "seq": i + 1, "release_n": rn, "release_e": re_,
            "heading_deg": psi, "course_deg": psi, "aircraft_heading_deg": heading, "speed_ms": V,
            "airspeed_ms": airspeed, "alt_agl_m": float(agl), "alt_msl_m": float(alt_msl),
            "terrain_release_msl_m": float(terrain_fn(rn, re_)), "terrain_target_msl_m": float(terrain_fn(tn, te)),
            "time_fall_s": res.time_fall_s, "time_total_s": res.time_total_s,
            "range_along_m": res.along_m, "range_cross_m": res.cross_m,
            "dist_from_entry_m": float(np.dot(D[i] - E, u)), "time_from_entry_s": float(np.dot(D[i] - E, u)) / V,
            "impact_n": imp_n, "impact_e": imp_e, "target_n": tn, "target_e": te,
            "impact_target_dist_m": math.hypot(imp_n - tn, imp_e - te),
            "target_cross_track_m": dev[i],
            "entry_n": float(E[0]), "entry_e": float(E[1]),
            "dubins_word": word, "dubins_len_m": L_d, "maneuver": maneuver,
        })
        log.info(f"ZRZUT {i + 1} ({name}): D{i + 1} N/E=({rn:.2f},{re_:.2f}), {agl:.1f} m AGL, zasięg "
                 f"{res.along_m:.2f} m wzdłuż / {res.cross_m:.2f} m w bok, t_spadania {res.time_fall_s:.2f} s "
                 f"(+{payload.release_delay_s} s opóźnienia), {drops[-1]['dist_from_entry_m']:.1f} m od wejścia na "
                 f"prostą, uderzenie {drops[-1]['impact_target_dist_m']:.3f} m od celu")
    log.info(f"PRZELOT ZRZUTOWY: kolejność {' -> '.join(order)}, kurs nad ziemią {psi:.1f} deg, kurs samolotu "
             f"{heading:.1f} deg (znoszenie {crab:+.1f} deg), V={V} m/s względem ziemi / {airspeed:.1f} m/s względem "
             f"powietrza, odstęp zwolnień {interval:.2f} s ({span:.1f} m), prosta {L:.0f} + {span:.1f} + {L_after:.0f} m, "
             f"dojście {maneuver}; trasa od końca przeszukiwania {best['length']:.0f} m")
    if len(considered) == 2:
        other = [c for c in considered if c[0] != order][0]
        log.info(f"Decyzja kierunku: {' -> '.join(order)} ({best['length']:.0f} m) zamiast {' -> '.join(other[0])} "
                 f"({other[3]:.0f} m) - krótsza trasa od końca przeszukiwania")
    return {"order": list(order), "length_m": best["length"], "turn_radius_m": Rmin, "course_deg": psi,
            "aircraft_heading_deg": heading, "crab_deg": crab, "speed_ms": V, "airspeed_ms": airspeed,
            "alt_msl_m": float(alt_msl), "alt_agl_m": H, "entry_n": float(E[0]), "entry_e": float(E[1]),
            "exit_n": float(X[0]), "exit_e": float(X[1]), "straight_before_m": L, "straight_after_m": L_after,
            "release_interval_s": interval, "release_interval_ok": bool(interval_ok), "order_ok": bool(order_ok),
            "min_release_interval_s": dt_min, "approach_len_m": L_d, "dubins_word": word, "maneuver": maneuver,
            "alternatives": [{"order": list(c[0]), "course_deg": c[1], "approach_m": c[2], "length_m": c[3]}
                             for c in considered],
            "drops": drops, "path_ne": path, "approach_ne": [(y, x) for x, y in pts],
            "pass_ne": [tuple(E)] + [tuple(d) for d in D] + [tuple(X)]}
