"""Integracja wizji z programem misji Etapu 2 (`targets_provider` w etap2/mission_runner.py).

Program misji woła:
  - `start(runner)`  przed połączeniem z autopilotem: proces wizji wczytuje model (przed startem samolotu),
  - `tick(runner)`   w każdym kroku pętli: w SEARCH kamera podaje klatki według pozycji samolotu, wyniki i heartbeat
                     wizji są odbierane, nadzór wykrywa awarie (nie blokuje pętli),
  - `decide(runner)` w DROP_UPDATE: czekanie na wynik najwyżej do terminu nadzoru (pętla programu misji działa dalej),
                     potem `TargetDecision` (zawsze oba cele),
  - `finish(runner)` na końcu: zatrzymanie procesu wizji, podsumowanie i ocena kryteriów (integration.md).
Bez `targets_provider` program misji działa dokładnie jak w Etapie 2.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import yaml

from etap2.e1 import get_logger

from .camera import ReplayFrameSource, dist_m
from .contracts import CLASSES, Pose
from .faults import FaultInjector
from .vision_supervisor import CLASS_PL, VisionSupervisor
from .vision_worker import VisionClient, WorkerArgs

log = get_logger("integration")
ETAP3 = Path(__file__).resolve().parent


def load_config(path: str | Path | None = None) -> dict:
    p = Path(path) if path else ETAP3 / "config.yaml"
    cfg = yaml.safe_load(p.read_text(encoding="utf-8"))
    cfg["_dir"] = str(p.resolve().parent)
    return cfg


def cfg_path(cfg: dict, rel: str) -> Path:
    return (Path(cfg["_dir"]) / rel).resolve()


class VisionTargets:
    def __init__(self, cfg3: dict, dataset: Path, faults_cfg=None, worker_factory=None, clock=time.time):
        self.c = cfg3
        self.dataset = Path(dataset).resolve()
        self.clock = clock
        self.inj = FaultInjector(faults_cfg)
        self.camera = ReplayFrameSource(self.dataset, cfg3["camera"], injector=self.inj)
        self.worker_factory = worker_factory
        self.client = None
        self.sup = None
        self.decision = None
        self.decision_info = {}
        self.search_started = False
        self.clock0 = None            # (time.time(), t_boot_s) na początku SEARCH - stosunek czasu autopilota
        self.start_state = cfg3["camera"].get("start_state", "SEARCH")
        self.test_scenario = cfg3.get("test_scenario")   # wariant konfiguracji testu (np. F9), bez wstrzykiwania
        self.ended = None                         # stan programu misji, w którym przeszukiwanie przerwano przed decyzją
        self.res = {"t": [], "cpu_pct": [], "rss_mb": []}     # zasoby procesu wizji w locie (profilowanie, karta rozdz. 6)
        self._res_last = 0.0
        self._ps = None

    # ------------------------------------------------------------------ cykl życia
    def start(self, runner):
        w = runner.world
        zc = (float(w.zone_ll[:, 0].mean()), float(w.zone_ll[:, 1].mean()))
        zr = self.camera.zone_report(zc)
        log.info(f"Zdjęcia przelotu {self.dataset.name}: odległość od środka strefy min {zr['min_m']:.0f} m, mediana "
                 f"{zr['median_m']:.0f} m, max {zr['max_m']:.0f} m ({zr['n']} zdjęć)")
        self.decision_info["photos_vs_zone"] = zr
        fb = runner.world.inp["fallback_targets"]
        self.sup = VisionSupervisor(self.c, w.zone_ll.tolist(), fb, events=runner.events, clock=self.clock)
        args = WorkerArgs(etap1_config=str(cfg_path(self.c, self.c["paths"]["etap1_config"])),
                          dataset=str(self.dataset), run_dir=str(runner.rdir), injector=self.inj,
                          heartbeat_period_s=float(self.c["vision"]["heartbeat_period_s"]))
        self.client = (self.worker_factory or VisionClient)(args, self.c["vision"])
        if self.inj.cfg.active:
            log.warning(f"Wstrzykiwanie awarii w tym przebiegu: {self.inj.cfg.describe()}")
            runner.events.write("test_injection", what="vision_faults", faults=self.inj.cfg.describe())
        self.client.start()

    def _rate(self, runner) -> float:
        """Stosunek czasu autopilota do rzeczywistego (SITL --speedup), szacowany od początku SEARCH."""
        if self.clock0 is None:
            return 1.0
        dr = self.clock() - self.clock0[0]
        ds = runner.tel.t_boot_s - self.clock0[1]
        if dr < 5.0 or ds <= 0:
            return 1.0
        return min(max(ds / dr, 0.5), 50.0)

    def tick(self, runner):
        if self.client is None or self.decision is not None or self.ended:
            return                                # po decyzji / przerwaniu wizja nie jest już potrzebna
        try:
            self.client.poll()
            if not self.search_started and runner.state == self.start_state:
                self.search_started = True
                now = self.clock()
                self.clock0 = (now, runner.tel.t_boot_s)
                self.inj.arm(now)
                self.client.arm_faults(now)       # ten sam t0 w procesie wizji
                self.sup.start(now)
            if not self.search_started:
                return
            if runner.state not in ("SEARCH", "DROP_UPDATE"):
                # misja przerwana przed decyzją (np. failsafe baterii, karta 4.2): zrzutu nie będzie, nadzór kończy
                self.ended = runner.state
                log.warning(f"Misja opuściła przeszukiwanie przed decyzją o celach (stan {runner.state}) - nadzór "
                            f"wizji kończy pracę, proces wizji zatrzymany")
                self.client.stop()
                return
            if runner.state in ("SEARCH", "DROP_UPDATE") and runner.tel.lat is not None and self.decision is None:
                t = runner.tel
                pose = Pose(t.lat, t.lon, t.alt_msl, runner.agl_now(), t.roll, t.pitch, t.yaw, self.clock())
                fr = self.camera.tick(t.t_boot_s, pose)
                if fr is not None and fr.image_path:
                    # kluczowy moment (karta rozdz. 5): wykonanie zdjęcia - pełny stan samolotu
                    log.info(f"ZDJĘCIE klatka {fr.frame_id} ({fr.file}): {t.state_str()}")
                    runner.events.write("photo", frame_id=fr.frame_id, file=fr.file, dist_m=fr.dist_m,
                                        tel=t.snapshot())
                    self.client.submit(fr)
            now = self.clock()
            self._sample_resources(now)
            self.sup.poll(now, self.client.current_status(self.camera.last_frame_t), proc=self.client.proc,
                          result=self.client.result)
        except Exception as e:  # wizja nie może zatrzymać misji
            log.error(f"Błąd integracji wizji (misja trwa dalej): {e!r}")

    def _sample_resources(self, now: float):
        """CPU (% jednego rdzenia) i RSS procesu wizji co 1 s rzeczywistą (psutil; bez psutil - pomijane)."""
        if now - self._res_last < 1.0 or self.client is None or self.client.proc is None:
            return
        self._res_last = now
        try:
            import psutil
            if self._ps is None or self._ps.pid != self.client.proc.pid:
                self._ps = psutil.Process(self.client.proc.pid)
                self._ps.cpu_percent(None)                  # pierwszy odczyt = punkt odniesienia
                return
            self.res["t"].append(now)
            self.res["cpu_pct"].append(float(self._ps.cpu_percent(None)))
            self.res["rss_mb"].append(self._ps.memory_info().rss / 1e6)
        except Exception:
            pass

    def resources(self) -> dict | None:
        c, r = self.res["cpu_pct"], self.res["rss_mb"]
        if not c:
            return None
        import numpy as np
        return {"samples": len(c), "cpu_mean_pct": float(np.mean(c)), "cpu_p95_pct": float(np.percentile(c, 95)),
                "cpu_max_pct": float(np.max(c)), "rss_mean_mb": float(np.mean(r)), "rss_max_mb": float(np.max(r)),
                "duration_s": float(self.res["t"][-1] - self.res["t"][0]) if len(c) > 1 else 0.0}

    def decide(self, runner):
        """Decyzja w DROP_UPDATE. Czekanie na wynik najwyżej do terminu nadzoru, z pętlą programu misji."""
        if self.sup is None:
            raise RuntimeError("integracja wizji nieuruchomiona")
        now = self.clock()
        rate = self._rate(runner)
        left_sim = runner._time_left_search()
        dl = self.sup.deadline(now, left_sim, rate)
        t0 = now
        while not self.sup.ready(self.clock(), self.client.result, dl):
            runner.step()
        now = self.clock()
        d = self.sup.decide(now, self.client.result, self.client.current_status(self.camera.last_frame_t))
        self.decision = d
        self.decision_info.update({
            "wait_s": now - t0, "deadline_s": dl - t0, "time_left_search_s": runner._time_left_search(),
            "t_boot_s": runner.tel.t_boot_s, "mission_seq": runner.tel.mission_seq,
            "prefix_len": runner.mission.prefix_len if runner.mission else None, "rate": rate,
            "since_search_s": now - self.clock0[0] if self.clock0 else None})
        # decyzja podjęta: nadzór kończy pracę, proces wizji zwalnia CPU na przelot zrzutowy i lądowanie
        try:
            self.client.stop()
        except Exception as e:
            log.error(f"Zatrzymanie procesu wizji po decyzji nieudane: {e!r}")
        return d

    def finish(self, runner) -> dict:
        if self.client is not None:
            self.client.stop()
        s = self.summary(runner)
        runner.result["vision"] = s
        try:
            (runner.rdir / "integration.json").write_text(json.dumps(s, indent=1, ensure_ascii=False, default=str),
                                                          encoding="utf-8")
            (runner.rdir / "integration.md").write_text(self.report_md(s), encoding="utf-8")
            log.info(f"Raport integracji: {runner.rdir / 'integration.md'}")
        except Exception as e:
            log.error(f"Zapis raportu integracji nieudany: {e!r}")
        return s

    # ------------------------------------------------------------------ podsumowanie i kryteria
    def summary(self, runner) -> dict:
        st = self.client.status if self.client else None
        res = self.client.result if self.client else None
        vis = {}
        if res is not None:
            for k, t in res.targets.items():
                vis[k] = None if t is None else {"lat": t.lat, "lon": t.lon, "r95_m": t.r95_m, "n_obs": t.n_obs,
                                                  "conf_max": t.conf_max, "sigma_m": t.sigma_m}
        ref = self._reference()
        inp = runner.world.inp if runner.world else {}
        comp = {}
        for k in CLASSES:
            row = {"vision": vis.get(k), "etap1": ref.get(k), "mission_input": None, "fallback": None}
            if inp:
                if k in inp.get("targets", {}):
                    row["mission_input"] = list(map(float, inp["targets"][k]))
                if k in inp.get("fallback_targets", {}):
                    row["fallback"] = list(map(float, inp["fallback_targets"][k]))
            v = vis.get(k)
            if v:
                if ref.get(k):
                    row["vision_vs_etap1_m"] = float(dist_m(v["lat"], v["lon"], ref[k]["lat"], ref[k]["lon"]))
                if row["mission_input"]:
                    row["vision_vs_mission_input_m"] = float(dist_m(v["lat"], v["lon"], *row["mission_input"]))
            if ref.get(k) and row["mission_input"]:
                row["etap1_vs_mission_input_m"] = float(dist_m(ref[k]["lat"], ref[k]["lon"], *row["mission_input"]))
            if self.decision:
                row["source"] = self.decision.source[k]
                row["drop_target"] = list(self.decision.drop_targets[k])
            comp[k] = row
        faults = self.inj.cfg.describe()
        if self.test_scenario:
            faults = self.test_scenario if faults == "brak" else f"{faults}; {self.test_scenario}"
        s = {"dataset": self.dataset.name, "faults": faults, "camera": self.camera.summary(),
             "vision_status": None if st is None else vars(st), "worker": {
                 "sent": getattr(self.client, "sent", 0), "dropped_queue": getattr(self.client, "dropped", 0),
                 "results": getattr(self.client, "n_results", 0), "error": getattr(self.client, "error", None),
                 "exitcode": getattr(getattr(self.client, "proc", None), "exitcode", None)},
             "vision_resources": self.resources(),
             "supervisor_flags": list(self.sup.flags) if self.sup else [],
             "decision": None if self.decision is None else {
                 "drop_targets": self.decision.drop_targets, "source": self.decision.source,
                 "reasons": self.decision.reasons, "failsafe": self.decision.failsafe, **self.decision_info},
             "targets": comp, "releases": [
                 {k: r.get(k) for k in ("payload", "target", "target_source", "impact_miss_m")}
                 for r in runner.result.get("releases", runner.drop.releases if runner.drop else [])],
             "exit": runner.result.get("exit"), "final_state": runner.state,
             "mission_failsafe": [f.get("type") for f in runner.result.get("failsafe", [])],
             "ended_before_decision": self.ended, "injected": self.inj.cfg.active or bool(self.test_scenario)}
        s["criteria"] = criteria(self.c, s)
        return s

    def _reference(self) -> dict:
        p = cfg_path(self.c, self.c["paths"]["reference_targets"].format(dataset=self.dataset.name))
        if not p.exists():
            return {}
        d = json.loads(p.read_text(encoding="utf-8"))
        return {t["class"]: {"lat": t["lat"], "lon": t["lon"], "r95_m": t.get("r95_m")} for t in d.get("targets", [])
                if not t.get("fallback")}

    @staticmethod
    def report_md(s: dict) -> str:
        L = [f"# Lot zintegrowany: {s['dataset']}", "", f"Wstrzyknięte awarie: {s['faults']}", ""]
        cam = s["camera"]
        L += ["## Klatki", "", "| podane (ze zdjęciem) | bez zdjęcia w pobliżu | utracone (awaria) | uszkodzone | "
              "przyjęte przez wizję | przetworzone | odrzucone | detekcje | pominięte (kolejka) |",
              "|---|---|---|---|---|---|---|---|---|"]
        vs = s["vision_status"] or {}
        L.append(f"| {cam['frames_photo']} | {cam['frames_empty']} | {cam['frames_lost']} | {cam['frames_corrupt']} | "
                 f"{vs.get('frames_in', '-')} | {vs.get('frames_processed', '-')} | {vs.get('frames_bad', '-')} | "
                 f"{vs.get('detections', '-')} | {s['worker']['dropped_queue']} |")
        if "dist_median_m" in cam:
            L += ["", f"Odległość pozycji zdjęcia od samolotu w SITL: mediana {cam['dist_median_m']:.1f} m, "
                      f"max {cam['dist_max_m']:.1f} m (z {cam['photos_total']} zdjęć przelotu)."]
        vr = s.get("vision_resources")
        if vr:
            L += ["", f"Proces wizji w locie (SEARCH, {vr['samples']} próbek co 1 s): CPU średnio {vr['cpu_mean_pct']:.0f}% "
                      f"jednego rdzenia (p95 {vr['cpu_p95_pct']:.0f}%, maks. {vr['cpu_max_pct']:.0f}%), RSS średnio "
                      f"{vr['rss_mean_mb']:.0f} MB (maks. {vr['rss_max_mb']:.0f} MB)."]
        L += ["", "## Cele", "", "| klasa | źródło | wizja (R95, obs.) | wizja vs Etap 1 | wizja vs mission_input | "
              "Etap 1 vs mission_input |", "|---|---|---|---|---|---|"]

        def f(v):
            return "-" if v is None else f"{v:.1f} m"
        for k, r in s["targets"].items():
            v = r["vision"]
            vt = "-" if not v else f"{v['lat']:.7f}, {v['lon']:.7f} (R95 {v['r95_m']:.1f} m, {v['n_obs']} obs.)"
            L.append(f"| {CLASS_PL[k]} | {r.get('source', '-')} | {vt} | {f(r.get('vision_vs_etap1_m'))} | "
                     f"{f(r.get('vision_vs_mission_input_m'))} | {f(r.get('etap1_vs_mission_input_m'))} |")
        d = s["decision"]
        if d:
            L += ["", "## Decyzja nadzoru", "", f"- czekanie na wynik {d['wait_s']:.1f} s (termin {d['deadline_s']:.1f} s), "
                  f"do końca przeszukiwania ~{d['time_left_search_s']:.1f} s",
                  f"- kody failsafe: {', '.join(d['failsafe']) or '-'}"] + [f"- {r}" for r in d["reasons"]]
        L += ["", "## Kryteria (etap3/config.yaml, ustalone przed lotami)", "", "| kryterium | wynik | szczegóły |",
              "|---|---|---|"]
        for c in s["criteria"]:
            L.append(f"| {c['criterion']} | {'✅' if c['ok'] else ('—' if c['ok'] is None else '❌ NIESPEŁNIONE')} | "
                     f"{c['detail']} |")
        return "\n".join(L) + "\n"


def criteria(cfg3: dict, s: dict) -> list[dict]:
    c = cfg3["criteria"]
    out = []

    def add(name, ok, detail):
        out.append({"criterion": name, "ok": ok, "detail": detail})

    aborted = s.get("exit") == 2 or bool(s.get("ended_before_decision"))
    if aborted:
        # przerwanie przez failsafe (karta 4.2): oceniane jest przerwanie i lądowanie, nie zrzut
        ok = s.get("exit") == 2 and s.get("final_state") == "LANDED"
        add("przerwanie misji przez failsafe i lądowanie na pasie (kod 2)", ok,
            f"kod {s.get('exit')}, stan {s.get('final_state')}, failsafe: {', '.join(s.get('mission_failsafe') or []) or '-'}")
        for name in ("oba cele z wizji", "przewidywany błąd trafienia", "decyzja przed końcem przeszukiwania"):
            add(name, None, "nie dotyczy: misja przerwana przed zrzutem")
        return out
    if c.get("mission_success"):
        add("misja zakończona sukcesem (kod 0)", s["exit"] == 0, f"kod {s['exit']}")
    injected = bool(s.get("injected"))
    dec = s["decision"]
    if c.get("vision_both_targets"):
        if injected:
            add("oba cele z wizji", None, "nie dotyczy: przebieg z wstrzykniętą awarią")
        else:
            ok = bool(dec) and all(dec["source"][k] == "vision" for k in CLASSES)
            add("oba cele z wizji", ok, "brak decyzji" if not dec else str(dec["source"]))
    tol = float(c.get("ref_tolerance_extra_m", 2.0))
    for k in CLASSES:
        row = s["targets"][k]
        if row.get("source") != "vision":
            if not injected:
                add(f"{CLASS_PL[k]}: cel z wizji <= R95 + {tol:g} m od Etapu 1", False,
                    "cel nie pochodzi z wizji")
            continue
        if "vision_vs_etap1_m" not in row:
            add(f"{CLASS_PL[k]}: cel z wizji <= R95 + {tol:g} m od Etapu 1", None, "brak referencji Etapu 1")
            continue
        lim = row["vision"]["r95_m"] + tol
        add(f"{CLASS_PL[k]}: cel z wizji <= R95 + {tol:g} m od Etapu 1", row["vision_vs_etap1_m"] <= lim,
            f"{row['vision_vs_etap1_m']:.1f} m (limit {lim:.1f} m)")
    lim = float(c.get("predicted_miss_max_m", 5.0))
    rel = s["releases"]
    if len(rel) < 2:
        add(f"przewidywany błąd trafienia <= {lim:g} m", False, f"zwolnień {len(rel)} < 2")
    else:
        miss = [r.get("impact_miss_m") for r in rel]
        ok = all(m is not None and m <= lim for m in miss)
        add(f"przewidywany błąd trafienia <= {lim:g} m", ok,
            ", ".join("-" if m is None else f"{m:.1f} m" for m in miss))
    if c.get("decision_before_search_end"):
        if not dec:
            add("decyzja przed końcem przeszukiwania", False, "brak decyzji")
        else:
            ok = dec.get("prefix_len") is not None and dec["mission_seq"] < dec["prefix_len"]
            add("decyzja przed końcem przeszukiwania", ok,
                f"punkt misji {dec['mission_seq']} (koniec przeszukiwania {dec.get('prefix_len')}), "
                f"do końca ~{dec['time_left_search_s']:.1f} s")
    return out



def finalize_report(rdir: Path, cfg3: dict | None = None) -> dict | None:
    """Po raporcie Etapu 2: oceny zrzutów z report_summary.json (dla zwolnień w przerwie danych - z logu .BIN)
    zamiast orientacyjnych ocen programu, ponowne kryteria i integration.md."""
    rdir = Path(rdir)
    pi, pr = rdir / "integration.json", rdir / "report_summary.json"
    if not pi.exists() or not pr.exists():
        return None
    s = json.loads(pi.read_text(encoding="utf-8"))
    rel = json.loads(pr.read_text(encoding="utf-8")).get("releases") or []
    if rel:
        s["releases"] = [{k: r.get(k) for k in ("payload", "target", "target_source", "impact_miss_m", "state_source")}
                         for r in rel]
    s["criteria"] = criteria(cfg3 or load_config(), s)
    pi.write_text(json.dumps(s, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    (rdir / "integration.md").write_text(VisionTargets.report_md(s), encoding="utf-8")
    log.info(f"Raport integracji uzupełniony ocenami zrzutów z raportu Etapu 2: {rdir / 'integration.md'}")
    return s
