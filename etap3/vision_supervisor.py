"""Nadzór procesu wizji i decyzja o celach zrzutu (karta projektu, rozdz. 4.1).

Czysta logika bez SITL i bez MAVLinka: program misji podaje bieżący czas, ostatni wynik wizji (`VisionResult`)
i stan procesu wizji (`VisionStatus`), a nadzór zwraca stan zdrowia wizji i decyzję `TargetDecision`.

Limity czasu (misja nie może czekać w nieskończoność):
  - brak klatek dłużej niż `frame_timeout_s` (awaria kamery / strumienia),
  - nieświeży heartbeat procesu wizji dłużej niż `heartbeat_timeout_s` (zawieszenie detekcji) => zabicie procesu
    i traktowanie jak awarii, bez restartu,
  - proces wizji nie żyje (wyjątek, exit != 0) => awaria, bez restartu,
  - termin decyzji: od wejścia w DROP_UPDATE nadzór czeka na wynik najwyżej `decision_max_wait_s` i nie dłużej, niż
    pozwala czas do końca przeszukiwania (rezerwa `update_min_time_left_s` + `plan_margin_s`, jak w Etapie 2).

Wiarygodność celu: `conf_max >= min_conf`, `r95_m <= max_r95_m`, `n_obs >= min_obs`, cel w strefie przeszukiwania
(z marginesem `zone_margin_m`).

Reguły decyzji (karta 4.1), ładunki są zrzucane ZAWSZE:
  - oba cele wiarygodne       => oba z wizji,
  - jeden wiarygodny          => ten z wizji + punkt zapasowy drugiego,
  - żaden / brak wyniku       => oba punkty zapasowe.

Każda decyzja awaryjna z przyczyną trafia do logu (`FAILSAFE ...`, WARNING albo ERROR) i do events.jsonl.
Czas `now` i czasy w `VisionStatus` muszą pochodzić z tego samego zegara (sekundy, np. time.time()).
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

from etap2.e1 import LocalFrame, get_logger
from etap2.geometry import dist_point_segment, point_in_polygon

try:  # kontrakt wspólny (etap3/contracts.py)
    from .contracts import TargetDecision, TargetEstimate, VisionResult, VisionStatus  # noqa: F401
except ImportError:  # pragma: no cover - do czasu scalenia kontraktu: te same pola
    @dataclass
    class TargetEstimate:
        cls: str
        lat: float
        lon: float
        sigma_m: float
        cep50_m: float
        r95_m: float
        conf_max: float
        conf_mean: float
        n_obs: int

    @dataclass
    class VisionStatus:
        heartbeat_t: float | None = None
        frames_in: int = 0
        frames_bad: int = 0
        detections: int = 0
        last_frame_t: float | None = None
        last_error: str | None = None
        alive: bool = True

    @dataclass
    class VisionResult:
        targets: dict
        status: VisionStatus
        t_utc: float | None = None

    @dataclass
    class TargetDecision:
        drop_targets: dict
        source: dict
        reasons: list = field(default_factory=list)
        failsafe: list = field(default_factory=list)

log = get_logger("supervisor")

CLASSES = ("mannequin", "tent")
CLASS_PL = {"mannequin": "manekin", "tent": "namiot"}

# Wartości domyślne; nadpisywane sekcją `supervisor:` w etap3/config.yaml. Uzasadnienia w docs/rozdzialy/failsafe.md.
DEFAULTS = {
    "frame_timeout_s": 10.0,        # kamera co ~1 s; 10 s bez klatki = awaria kamery / strumienia
    "heartbeat_timeout_s": 5.0,     # heartbeat co <= 1 s; 5 pominiętych = zawieszony proces
    "kill_timeout_s": 2.0,          # terminate -> czekanie -> kill
    "decision_max_wait_s": 10.0,    # najdłuższe czekanie na wynik w DROP_UPDATE
    "update_min_time_left_s": 6.0,  # jak drop.update_min_time_left_s w Etapie 2
    "plan_margin_s": 4.0,           # zapas na liczenie i wgranie ogona v2
    "min_conf": 0.5,                # max pewność w skupisku
    "max_r95_m": 10.0,              # promień 95% położenia celu
    "min_obs": 2,                   # jak fuse.min_observations w Etapie 1
    "zone_margin_m": 15.0,          # cel do 15 m poza strefą = nadal wiarygodny (błąd geolokalizacji)
    "use_result_after_failure": True,  # wynik sprzed awarii wizji jest nadal oceniany (cele się nie ruszają)
}


def supervisor_config(cfg: dict | None) -> dict:
    """DEFAULTS + sekcja `supervisor` z configu (cały config albo sama sekcja).
    Nieznany klucz w sekcji = błąd (bez cichych literówek)."""
    cfg = cfg or {}
    if "supervisor" in cfg:
        sec = dict(cfg["supervisor"] or {})
    elif set(cfg) <= set(DEFAULTS):
        sec = dict(cfg)
    else:
        log.warning("Brak sekcji 'supervisor' w configu - nadzór wizji z wartościami domyślnymi")
        sec = {}
    unknown = set(sec) - set(DEFAULTS)
    if unknown:
        raise ValueError(f"nieznane klucze konfiguracji nadzoru wizji: {sorted(unknown)}")
    out = dict(DEFAULTS)
    out.update(sec)
    return out


def kill_process(proc, timeout_s: float = 2.0) -> str:
    """Zabija proces wizji (multiprocessing.Process albo podobny): terminate, czekanie, kill. Zwraca opis."""
    if proc is None:
        return "brak procesu"
    if not proc.is_alive():
        return f"proces już zakończony (exitcode={proc.exitcode})"
    proc.terminate()
    proc.join(timeout_s)
    if proc.is_alive():
        proc.kill()
        proc.join(timeout_s)
        how = "kill"
    else:
        how = "terminate"
    return f"proces zabity ({how}, exitcode={proc.exitcode})"


class VisionSupervisor:
    """Nadzór wizji. Użycie w programie misji:

        sup = VisionSupervisor(cfg, zone_ll, fallback_ll, events=runner.events)
        sup.start(now)                                  # początek SEARCH (start liczenia limitów)
        w pętli:   sup.poll(now, status, proc)          # wykrywa timeouty, zabija zawieszony proces
        DROP_UPDATE:
            dl = sup.deadline(now, time_left_s)
            while not sup.ready(now, result, dl): ...   # czekanie najwyżej do terminu
            decision = sup.decide(now, result, status)  # TargetDecision, zawsze oba cele
    """

    def __init__(self, cfg: dict | None, zone_ll, fallback_ll: dict, events=None, clock=time.time):
        self.c = supervisor_config(cfg)
        self.events = events
        self.clock = clock
        missing = [k for k in CLASSES if k not in fallback_ll]
        if missing:
            raise ValueError(f"brak punktów zapasowych dla klas {missing} - nie da się zagwarantować zrzutu")
        self.fallback = {k: (float(fallback_ll[k][0]), float(fallback_ll[k][1])) for k in CLASSES}
        zl = [(float(a), float(b)) for a, b in zone_ll]
        self.frame = LocalFrame(sum(p[0] for p in zl) / len(zl), sum(p[1] for p in zl) / len(zl))
        self.zone_ne = [tuple(map(float, self.frame.to_ne(a, b))) for a, b in zl]
        self.t_start: float | None = None
        self.failure: str | None = None       # kod trwałej awarii wizji (po niej bez restartu)
        self.failure_t: float | None = None
        self.failure_reason: str | None = None
        self.flags: list[str] = []            # wszystkie zgłoszone zdarzenia failsafe (kody)
        self.last_result = None               # ostatni wynik sprzed awarii
        self.killed = False
        self.no_frames_since: float | None = None

    # ------------------------------------------------------------------ zdarzenia
    def _event(self, code: str, msg: str, level: str = "warning", **data):
        if code not in self.flags:
            self.flags.append(code)
        getattr(log, level)(f"FAILSAFE {code}: {msg}")
        if self.events is not None:
            self.events.write("failsafe", type=code, module="supervisor", reason=msg, **data)

    def _fail(self, now: float, code: str, msg: str):
        if self.failure is not None:
            return
        self.failure, self.failure_t, self.failure_reason = code, now, msg
        self._event(code, msg + " - wizja uznana za niesprawną (bez restartu), dalej punkty zapasowe dla celów "
                    "niewiarygodnych", level="error", t=now, since_start_s=self._since_start(now))

    def _since_start(self, now):
        return None if self.t_start is None else round(now - self.t_start, 3)

    # ------------------------------------------------------------------ limity czasu
    def start(self, now: float | None = None):
        """Początek liczenia limitów (wejście w SEARCH)."""
        self.t_start = self.clock() if now is None else now
        log.info(f"Nadzór wizji: start, limity: klatki {self.c['frame_timeout_s']} s, heartbeat "
                 f"{self.c['heartbeat_timeout_s']} s; wiarygodność: conf_max >= {self.c['min_conf']}, R95 <= "
                 f"{self.c['max_r95_m']} m, obserwacje >= {self.c['min_obs']}, strefa +{self.c['zone_margin_m']} m")

    def health(self, now: float, status) -> str:
        """'ok' | kod awarii. Bez efektów ubocznych."""
        if self.failure is not None:
            return self.failure
        if status is None:
            return "ok" if self.t_start is None or now - self.t_start <= self.c["heartbeat_timeout_s"] \
                else "VISION_NO_STATUS"
        if not status.alive:
            return "VISION_CRASH"
        ref = self.t_start if status.heartbeat_t is None else status.heartbeat_t
        if ref is not None and now - ref > self.c["heartbeat_timeout_s"]:
            return "VISION_HANG"
        ref = status.last_frame_t if status.last_frame_t is not None else self.t_start
        if ref is not None and now - ref > self.c["frame_timeout_s"]:
            return "CAMERA_NO_FRAMES"
        return "ok"

    def poll(self, now: float, status, proc=None, result=None) -> str:
        """Kontrola cykliczna: zapamiętuje wynik, wykrywa awarie, zabija zawieszony proces. Zwraca health()."""
        if result is not None and self.failure is None:
            self.last_result = result
        h = self.health(now, status)
        if h != "CAMERA_NO_FRAMES" and self.no_frames_since is not None and self.failure is None:
            log.info(f"Nadzór wizji: klatki znów docierają (przerwa od t={self.no_frames_since:.1f})")
            self.no_frames_since = None
        if h == "ok" or self.failure is not None:
            return h
        if h == "CAMERA_NO_FRAMES":
            if self.no_frames_since is None:      # jeden wpis na epizod, nie w każdym obiegu pętli
                self.no_frames_since = now
                last = None if status is None else status.last_frame_t
                self._event(h, f"brak klatek od {now - (last if last is not None else self.t_start):.1f} s "
                            f"(> {self.c['frame_timeout_s']} s) - awaria kamery lub strumienia; decyzja oprze się "
                            f"na tym, co wizja zdążyła wyznaczyć", t=now, since_start_s=self._since_start(now),
                            frames_in=getattr(status, "frames_in", None))
            # kamera może wrócić: to nie jest trwała awaria procesu, decyzja oceni to, co jest
            return h
        if h == "VISION_HANG":
            info = kill_process(proc, self.c["kill_timeout_s"]) if proc is not None else "brak uchwytu procesu"
            self.killed = proc is not None
            self._fail(now, h, f"heartbeat procesu wizji nieświeży "
                               f"{now - (status.heartbeat_t or self.t_start):.1f} s (> {self.c['heartbeat_timeout_s']} "
                               f"s) - zawieszenie detekcji; {info}")
        elif h == "VISION_CRASH":
            err = getattr(status, "last_error", None)
            code = getattr(proc, "exitcode", None) if proc is not None else None
            self._fail(now, h, f"proces wizji nie działa (exitcode={code}, błąd: {err})")
        elif h == "VISION_NO_STATUS":
            info = kill_process(proc, self.c["kill_timeout_s"]) if proc is not None else "brak uchwytu procesu"
            self._fail(now, h, f"brak stanu procesu wizji od {now - self.t_start:.1f} s; {info}")
        return h

    def deadline(self, now: float, time_left_s: float) -> float:
        """Termin decyzji (ten sam zegar co now): najwyżej decision_max_wait_s, i tak, by przed końcem
        przeszukiwania zostało update_min_time_left_s + plan_margin_s na liczenie i wgranie ogona."""
        spare = float(time_left_s) - self.c["update_min_time_left_s"] - self.c["plan_margin_s"]
        wait = max(0.0, min(self.c["decision_max_wait_s"], spare))
        log.info(f"Nadzór wizji: termin decyzji za {wait:.1f} s (do końca przeszukiwania ~{time_left_s:.1f} s)")
        return now + wait

    def ready(self, now: float, result, deadline: float) -> bool:
        """Czy kończyć czekanie na wynik: oba cele wiarygodne, wizja niesprawna albo minął termin."""
        if self.failure is not None or now >= deadline:
            return True
        if result is None:
            return False
        return all(self.reliable(k, (result.targets or {}).get(k))[0] for k in CLASSES)

    # ------------------------------------------------------------------ wiarygodność
    def _zone_dist(self, lat, lon) -> float:
        p = tuple(map(float, self.frame.to_ne(lat, lon)))
        if point_in_polygon(p, self.zone_ne):
            return 0.0
        z = self.zone_ne
        return min(dist_point_segment(p, z[i], z[(i + 1) % len(z)]) for i in range(len(z)))

    def reliable(self, cls: str, t) -> tuple[bool, str]:
        if t is None:
            return False, f"{CLASS_PL[cls]}: brak wykrycia"
        c = self.c
        bad = []
        vals = (t.lat, t.lon, t.r95_m, t.conf_max)
        if any(v is None or not math.isfinite(float(v)) for v in vals):
            return False, f"{CLASS_PL[cls]}: niepełne dane celu"
        if t.conf_max < c["min_conf"]:
            bad.append(f"pewność {t.conf_max:.2f} < {c['min_conf']}")
        if t.r95_m > c["max_r95_m"]:
            bad.append(f"R95 {t.r95_m:.1f} m > {c['max_r95_m']} m")
        if t.n_obs < c["min_obs"]:
            bad.append(f"obserwacje {t.n_obs} < {c['min_obs']}")
        d = self._zone_dist(t.lat, t.lon)
        if d > c["zone_margin_m"]:
            bad.append(f"{d:.0f} m poza strefą (> {c['zone_margin_m']} m)")
        if bad:
            return False, f"{CLASS_PL[cls]}: niewiarygodny ({', '.join(bad)})"
        return True, (f"{CLASS_PL[cls]}: wiarygodny (pewność {t.conf_max:.2f}, R95 {t.r95_m:.1f} m, "
                      f"obserwacje {t.n_obs})")

    # ------------------------------------------------------------------ decyzja
    def decide(self, now: float, result=None, status=None, fallback: dict | None = None) -> TargetDecision:
        """Decyzja o celach zrzutu. Zawsze zwraca oba cele (karta 4.1: ładunki zrzucone zawsze)."""
        fb = self.fallback if fallback is None else {k: tuple(map(float, fallback[k])) for k in CLASSES}
        if status is not None:
            self.poll(now, status, result=result)
        elif result is not None and self.failure is None:
            self.last_result = result
        reasons, fs = [], []
        res = result if self.failure is None else (self.last_result if self.c["use_result_after_failure"] else None)
        if self.failure is not None:
            reasons.append(f"wizja niesprawna od t={self.failure_t:.1f}: {self.failure_reason}")
            fs.append(self.failure)
            if res is not None:
                reasons.append("oceniany ostatni wynik sprzed awarii")
        for code in self.flags:
            if code not in fs:
                fs.append(code)
        targets = (res.targets or {}) if res is not None else {}
        if res is None:
            reasons.append("brak wyniku wizji przed terminem decyzji")
            if "NO_RESULT_BY_DEADLINE" not in fs:
                fs.append("NO_RESULT_BY_DEADLINE")
        drop, source = {}, {}
        for k in CLASSES:
            ok, why = self.reliable(k, targets.get(k))
            reasons.append(why)
            if ok:
                t = targets[k]
                drop[k], source[k] = (float(t.lat), float(t.lon)), "vision"
            else:
                drop[k], source[k] = fb[k], "fallback"
                fs.append(f"FALLBACK_{k.upper()}")
        n_fb = sum(v == "fallback" for v in source.values())
        if n_fb == 0:
            summary = "oba cele z wizji"
            log.info(f"DECYZJA NADZORU: {summary} | " + "; ".join(reasons))
        else:
            summary = ("oba punkty zapasowe" if n_fb == 2 else
                       "; ".join(f"{CLASS_PL[k]} z wizji" if source[k] == "vision" else f"{CLASS_PL[k]}: punkt zapasowy"
                                 for k in CLASSES))
            lvl = "error" if n_fb == 2 else "warning"
            getattr(log, lvl)(f"FAILSAFE DECYZJA: {summary} | " + "; ".join(reasons))
        if self.events is not None:
            self.events.write("vision_decision", t=now, since_start_s=self._since_start(now), summary=summary,
                              drop_targets={k: list(v) for k, v in drop.items()}, source=source, reasons=reasons,
                              failsafe=fs)
        return TargetDecision(drop_targets=drop, source=source, reasons=reasons, failsafe=fs)
