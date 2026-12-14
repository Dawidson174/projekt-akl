"""Przebieg misji Etapu 2: maszyna stanów z limitami czasu.

    python -m etap2.mission_runner [--input mission_input.yaml] [--name NAZWA] [--speedup N]
                                   [--inject-battery-fail-s S] [--no-program-battery] [--no-report]

Stany: CONNECT -> PREFLIGHT -> UPLOAD -> ARM -> TAKEOFF -> TRANSIT -> SEARCH -> DROP_UPDATE -> DROP_PASS
       -> LANDING -> LANDED,  oraz ABORT_RTL_LAND (failsafe) i FAILED (błąd przed startem / nieodwracalny).
Każde przejście (z przyczyną i stanem samolotu) trafia do logu i events.jsonl. Fazy lotu mają limity czasu
w sekundach czasu autopilota (niezależne od --speedup SITL), komunikacja - w sekundach rzeczywistych.

Kody wyjścia: 0 misja zakończona (przyziemienie na pasie, rozbrojenie), 2 lądowanie po failsafe (misja przerwana),
3 błąd przed startem, 4 lądowanie poza pasem / brak rozbrojenia, 5 przekroczony limit czasu w locie,
6 trwała utrata łącza (autopilot kończy misję sam).
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
import traceback
from pathlib import Path

import numpy as np

from .drop_monitor import DropMonitor
from .e1 import get_logger, run_dir, setup_logging
from .failsafe import BatteryMonitor
from .geometry import along_cross, wrap180
from .mavlink_link import ML, Link, LinkError
from .mission_builder import DO_LAND_START, DO_SET_SERVO, MissionBuilder, PlanError
from .tracklog import EventLog, TrackWriter
from .wind import Wind, WindEstimator, config_wind, sitl_true_wind, sitl_wind_cfg
from .world import InputError, MissingInputError, build_world, cfg_path, load_config, load_input, validate

log = get_logger("runner")
FLIGHT_STATES = ("TAKEOFF", "TRANSIT", "SEARCH", "DROP_UPDATE", "DROP_PASS")
EXIT = {"OK": 0, "FAILSAFE_LANDED": 2, "PREFLIGHT": 3, "LANDING": 4, "TIMEOUT": 5, "LINK": 6}


class Abort(Exception):
    """Przerwanie misji (failsafe) - przejście do ABORT_RTL_LAND."""


class Fatal(Exception):
    def __init__(self, code: str, msg: str):
        self.code = code
        super().__init__(msg)


class Runner:
    def __init__(self, cfg: dict, input_path: Path, rdir: Path, a, targets_provider=None):
        self.cfg, self.input_path, self.rdir, self.a = cfg, input_path, rdir, a
        # Etap 3: dostawca celów zrzutu (wizja + nadzór). None = cele z mission_input.yaml (zachowanie Etapu 2).
        self.targets_provider = targets_provider
        self.events = EventLog(rdir / "events.jsonl")
        self.link = Link(cfg)
        self.state = "INIT"
        self.state_t = (time.monotonic(), 0.0)
        self.result = {"status": "w toku", "exit": None, "key_moments": {}, "failsafe": []}
        self.mission = None
        self.missions = {}
        self.track = None
        self.drop = None
        self.batt = BatteryMonitor(cfg, enabled=not a.no_program_battery)
        self.in_zone = False
        self.takeoff_courses = []
        self.touchdown = None
        self.inject_done = False
        self.search_t0 = None
        self.autopilot_version = None
        self.world = None
        self._prev_seq = -1
        self._landing_seq_fixed = False
        self.wind_est = WindEstimator(cfg, clock=lambda: self.link.tel.t_boot_s)
        self.wind_pre = config_wind(cfg)          # wiatr przed startem (w SITL: SIM_WIND_* - tryb testowy)
        self.sim_wind = None                      # SIM_WIND_* odczytane z autopilota (tylko SITL)
        self.wind_held = None                     # SIM_WIND_* do włączenia przed uzbrojeniem (sitl.wind.hold_until_arm)
        self.true_wind = None                     # prawdziwy wiatr symulatora na wysokości zrzutu (tylko do oceny)

    # ------------------------------------------------------------------ pomocnicze
    @property
    def tel(self):
        return self.link.tel

    def transition(self, new: str, reason: str):
        old = self.state
        self.state = new
        self.state_t = (time.monotonic(), self.tel.t_boot_s)
        log.info(f"STAN: {old} -> {new} | przyczyna: {reason} | {self.tel.state_str()}")
        self.events.write("state", old=old, new=new, reason=reason, tel=self.tel.snapshot())

    def moment(self, key: str, what: str, **extra):
        """Kluczowy moment lotu: pełny stan samolotu do logu i events.jsonl."""
        snap = self.tel.snapshot()
        agl = self.agl_now()
        snap["agl_nmt"] = agl
        if self.tel.lat is not None:
            n, e = self.world.ne(self.tel.lat, self.tel.lon)
            snap["n"], snap["e"] = float(n), float(e)
        self.result["key_moments"][key] = {"what": what, **snap, **extra}
        log.info(f"MOMENT [{what}]: {self.tel.state_str()}" + (f", AGL (NMT) {agl:.1f} m" if agl is not None else "")
                 + (f" | {extra}" if extra else ""))
        self.events.write("moment", key=key, what=what, tel=snap, **extra)

    def agl_now(self):
        t = self.tel
        if t.lat is None:
            return None
        n, e = self.world.ne(t.lat, t.lon)
        return float(t.alt_msl - self.world.ground(n, e))

    def phase(self, seq=None) -> str:
        seq = self.tel.mission_seq if seq is None else seq
        return self.mission.phase_of(seq) if self.mission else ""

    def elapsed_sim(self) -> float:
        return self.tel.t_boot_s - self.state_t[1]

    def step(self, timeout=0.05):
        """Jeden krok pętli: odbiór, heartbeat, ślad, kontrola łącza i failsafe baterii."""
        self.link.heartbeat()
        self.link.recv(timeout)
        if self.track is not None:
            self.track.maybe_write(self.tel, self.state, self.phase(), self.agl_now())
        st = self.link.check_link()
        if st == "lost":
            self.result["failsafe"].append({"type": "link_lost", "t_boot_s": self.tel.t_boot_s, "state": self.state})
            self.events.write("failsafe", type="link_lost", state=self.state, decision="autopilot kontynuuje misję; "
                              "ponowne łączenie", tel=self.tel.snapshot())
        elif st == "down" and time.monotonic() - self.link.lost_since > self.cfg["failsafe"]["link_lost_max_s"]:
            raise Fatal("LINK", f"brak łącza z autopilotem przez {self.cfg['failsafe']['link_lost_max_s']} s - "
                                f"program kończy pracę (misja w autopilocie kompletna)")
        seq = self.tel.mission_seq
        jumped = False
        if self.mission and seq != self._prev_seq:
            # przeskok do sekwencji lądowania z fazy innej niż dolot do pasa = decyzja autopilota (failsafe)
            jumped = (self.phase(seq) == "landing" and self._prev_seq >= 0
                      and self.phase(self._prev_seq) not in ("return", "landing"))
            self._prev_seq = seq
        if self.state in FLIGHT_STATES:
            self._battery_checks()
            if jumped:
                self.result["failsafe"].append({"type": "autopilot_landing", "t_boot_s": self.tel.t_boot_s})
                log.warning(f"Autopilot przeskoczył do sekwencji lądowania (punkt {seq}) w stanie {self.state} - "
                            f"failsafe autopilota (np. BATT_FS_LOW_ACT) albo komenda z innej stacji")
                self.events.write("failsafe", type="autopilot_landing", state=self.state, tel=self.tel.snapshot(),
                                  decision="monitorowanie lądowania")
                raise Abort("autopilot rozpoczął lądowanie")
        if self.targets_provider is not None:
            self.targets_provider.tick(self)

    def _battery_checks(self):
        a = self.a
        if a.inject_link_loss and not getattr(self, "_link_inject_done", False) and self.search_t0 is not None \
                and self.tel.t_boot_s - self.search_t0 >= a.inject_link_loss[0]:
            self._link_inject_done = True
            self.events.write("test_injection", what="link_loss", seconds=a.inject_link_loss[1], tel=self.tel.snapshot())
            self.link.simulate_outage(a.inject_link_loss[1])
        if a.inject_battery_fail_s is not None and not self.inject_done and self.search_t0 is not None \
                and self.tel.t_boot_s - self.search_t0 >= a.inject_battery_fail_s:
            self.inject_done = True
            v = float(self.cfg["sitl_tests"]["battery_fail_volt"])
            get_logger("sitl").warning(f"TEST (wstrzyknięcie awarii): SIM_BATT_VOLTAGE = {v} V po "
                                       f"{a.inject_battery_fail_s} s przeszukiwania")
            self.events.write("test_injection", what="SIM_BATT_VOLTAGE", value=v, tel=self.tel.snapshot())
            self.link.param_set("SIM_BATT_VOLTAGE", v)
        if self.batt.update(self.tel.t_boot_s, self.tel.voltage):
            self.result["failsafe"].append({"type": "battery_low", "t_boot_s": self.tel.t_boot_s,
                                            "voltage": self.tel.voltage, "state": self.state})
            self.events.write("failsafe", type="battery_low", voltage=self.tel.voltage, state=self.state,
                              decision="MAV_CMD_DO_LAND_START", tel=self.tel.snapshot())
            raise Abort(f"niski poziom baterii {self.tel.voltage:.2f} V")

    def wait(self, cond, timeout_s: float, what: str, sim=True, code="TIMEOUT"):
        """Czeka na warunek; limit czasu w czasie autopilota (sim=True) albo rzeczywistym."""
        t0w, t0s = time.monotonic(), self.tel.t_boot_s
        while True:
            self.step()
            if cond():
                return
            el = (self.tel.t_boot_s - t0s) if sim else (time.monotonic() - t0w)
            if el > timeout_s or (sim and time.monotonic() - t0w > timeout_s * 20 + 60):
                raise Fatal(code, f"limit czasu {timeout_s:.0f} s ({'czas autopilota' if sim else 'rzeczywisty'}): {what}")

    # ------------------------------------------------------------------ plan
    def plan(self):
        inp = load_input(self.input_path)
        self.world = build_world(self.cfg, inp)
        validate(self.world)
        self.builder = MissionBuilder(self.world)
        m = self.builder.build_circuit(1) if self.a.mission == "circuit" else self.builder.build(1, "fallback")
        self.missions[1] = m
        m.save(self.rdir)
        self.events.write("mission", version=1, label=m.label, items=len(m.items), prefix_len=m.prefix_len,
                          phases=m.phase_ranges(), file="mission_v1.waypoints")
        self.drop = DropMonitor(self.cfg, self.world, self.events)
        self.link.observers.append(self.drop.observe)
        self.link.observers.append(self.wind_est.observe)
        self.track = TrackWriter(self.rdir / "track.csv", self.cfg["logging"]["track_hz"],
                                 self.cfg["drop"]["payload_servos"])
        return m

    # ------------------------------------------------------------------ stany
    def st_connect(self):
        self.link.connect(self.cfg["timeouts"]["connect_s"])
        self.transition("PREFLIGHT", "HEARTBEAT autopilota, typ FIXED_WING")

    def st_preflight(self):
        c, to = self.cfg, self.cfg["timeouts"]
        self.link.request_streams()
        self.link.request_message("AUTOPILOT_VERSION")
        av = self.link.wait_msg("AUTOPILOT_VERSION", 3.0)
        if av is not None:
            v = av.flight_sw_version
            gh = bytes(av.flight_custom_version).decode("ascii", "replace").strip("\x00")
            self.autopilot_version = f"ArduPlane {v >> 24}.{(v >> 16) & 255}.{(v >> 8) & 255} (typ {v & 255}, git {gh})"
            log.info(f"Wersja autopilota: {self.autopilot_version}")
        self.link.request_message("HOME_POSITION")

        def ready():
            t = self.tel
            return t.gps_fix >= 3 and (t.ekf_flags & 0x37) == 0x37 and t.home is not None and t.lat is not None
        log.info("PREFLIGHT: oczekiwanie na fix GPS 3D, gotowość EKF (attitude/velocity/position) i pozycję home")
        t0 = time.monotonic()
        while not ready():
            self.step()
            if time.monotonic() - t0 > to["preflight_s"]:
                raise Fatal("PREFLIGHT", f"brak gotowości nawigacji po {to['preflight_s']} s: fix {self.tel.gps_fix}, "
                                         f"EKF 0x{self.tel.ekf_flags:x}, home {self.tel.home}")
            if self.tel.home is None and int(time.monotonic() - t0) % 5 == 0:
                self.link.request_message("HOME_POSITION")
        log.info(f"Nawigacja gotowa: GPS fix {self.tel.gps_fix} ({self.tel.gps_sats} sat.), EKF 0x{self.tel.ekf_flags:x}, "
                 f"home autopilota {self.tel.home}")
        is_sitl = self.link.param_get("SIM_SPEEDUP") is not None
        self._preflight_wind(is_sitl)
        # stan po poprzednim locie (autopilot bez restartu): sekwencja lądowania
        self._clear_landing_sequence()
        # pozycja startowa: środek pasa i kurs startu (misja liczona dla home = środek pasa)
        w, pf = self.world, self.cfg["preflight"]
        pos = w.ne(self.tel.lat, self.tel.lon)
        dpos = float(np.hypot(*(pos - w.home_ne)))
        psi = self.missions[1].info["prefix"]["takeoff"]["takeoff_deg"]
        dyaw = wrap180(self.tel.yaw - psi)
        h = self.tel.home
        dh = float(np.hypot(*(w.ne(h[0], h[1]) - w.home_ne)))
        log.info(f"Pozycja samolotu vs środek pasa: {dpos:.2f} m, odchylenie {self.tel.yaw:.1f} deg vs kurs startu "
                 f"{psi:.1f} deg ({dyaw:+.1f} deg); home autopilota {dh:.2f} m od środka pasa, {h[2]:.2f} vs "
                 f"{w.home_msl:.2f} m n.p.m. (home ustawiany przy uzbrojeniu: Plane::update_home)")
        if dpos > pf["start_pos_tol_m"] or abs(dyaw) > pf["start_yaw_tol_deg"]:
            self._start_where_stopped(pos, is_sitl, dpos, dyaw)
        if is_sitl:
            v = self.link.param_get("SIM_BATT_VOLTAGE")
            nominal = float(self.cfg["sitl_tests"]["battery_nominal_volt"])
            if v is not None and v < nominal - 0.05:
                log.warning(f"SITL: SIM_BATT_VOLTAGE = {v:.2f} V po wcześniejszym teście - przywracam {nominal} V")
                self.link.param_set("SIM_BATT_VOLTAGE", nominal)
        # kluczowe parametry
        exp = {"AIRSPEED_CRUISE": c["platform"]["speed_nominal_ms"], "ROLL_LIMIT_DEG": c["platform"]["bank_max_deg"],
               "AIRSPEED_MIN": c["platform"]["speed_min_ms"], "AIRSPEED_MAX": c["platform"]["speed_max_ms"],
               "BATT_FS_LOW_ACT": 2, "FS_GCS_ENABL": 0, "RTL_AUTOLAND": 2}
        exp.update(c["sitl"].get("extra_params") or {})          # parametry wariantu (sitl_launch: extra.parm)
        for ch in c["drop"]["payload_servos"]:
            exp[f"SERVO{ch}_FUNCTION"] = 0
        bad = []
        persist = {k: float(v) for k, v in (self.cfg["preflight"].get("persist_params") or {}).items()}
        for name, val in persist.items():
            got = self.link.param_get(name)
            if got is not None and abs(got - val) >= 1e-3:
                log.warning(f"Parametr {name} = {got:g} zamiast {val:g} - po poprzednim lądowaniu AP_Landing_Slope "
                            f"przeładował go z EEPROM (wartość domyślna modelu); DECYZJA: zapis {val:g} do EEPROM")
                self.events.write("preflight_fix", what="param_reloaded_after_landing", param=name, got=got, set=val)
            if not self.link.param_set(name, val):
                bad.append(f"{name}: zapis {val:g} nieudany")
        if persist:
            log.info(f"Zapisane do EEPROM (odporne na przeładowanie po przyziemieniu): "
                     + ", ".join(f"{k}={v:g}" for k, v in persist.items()))
        for name, val in exp.items():
            got = self.link.param_get(name)
            ok = got is not None and abs(got - float(val)) < 1e-3
            log.info(f"Parametr {name} = {got} (oczekiwane {val}) {'OK' if ok else 'NIEZGODNY'}")
            if not ok:
                bad.append(f"{name}={got} (oczekiwane {val})")
        blv = self.link.param_get("BATT_LOW_VOLT")
        log.info(f"BATT_LOW_VOLT = {blv} V (autopilot), próg programu {c['failsafe']['battery_low_volt']} V")
        if blv is None or blv >= c["failsafe"]["battery_low_volt"]:
            bad.append(f"BATT_LOW_VOLT {blv} >= próg programu")
        if bad:
            raise Fatal("PREFLIGHT", "niezgodne parametry autopilota: " + ", ".join(bad))
        self._sitl_terrain_check()
        # zaczepy ładunku zamknięte (kanał z FUNCTION=0 nie ma wyjścia, dopóki DO_SET_SERVO go nie ustawi)
        d = c["drop"]
        for ch in d["payload_servos"]:
            self.link.command(DO_SET_SERVO, (ch, d["servo_hold_pwm"]), f"zaczep SERVO{ch} zamknięty")
        self.wait(lambda: all(abs(self.tel.servo.get(ch, 0) - d["servo_hold_pwm"]) < 5 for ch in d["payload_servos"]),
                  5.0, "zaczepy ładunku zamknięte (SERVO_OUTPUT_RAW)", sim=False, code="PREFLIGHT")
        log.info(f"Zaczepy ładunku zamknięte: " + ", ".join(f"SERVO{ch}={self.tel.servo.get(ch)}" for ch in d["payload_servos"]))
        # pre-arm (bit MAV_SYS_STATUS_PREARM_CHECK w SYS_STATUS)
        self.link.command(ML.MAV_CMD_RUN_PREARM_CHECKS, (), "pre-arm", quiet=True)
        self.transition("UPLOAD", "nawigacja gotowa, parametry zgodne, zaczepy zamknięte")

    def _preflight_wind(self, is_sitl: bool):
        """Wiatr przed startem (kierunek startu, misja v1). Na sprzęcie: config.yaml wind (prognoza / pomiar na
        lotnisku) - szacunek EKF autopilota na ziemi nic nie znaczy (brak przepływu powietrza). Tylko w SITL (tryb
        testowy): SIM_WIND_* z autopilota, czyli prawdziwy wiatr symulatora, znany przed startem wyłącznie dlatego,
        że to symulacja; ta sama wartość służy potem do OCENY zrzutu, nigdy do planu przelotu zrzutowego."""
        cw = config_wind(self.cfg)
        if not is_sitl:
            log.info(f"Wiatr przed startem: {cw.label()} - kierunek startu i misja v1 (szacunek autopilota przed "
                     f"startem niewiarygodny)")
            self.events.write("wind", what="preflight", used=cw.to_dict())
            return
        names = ("SIM_WIND_SPD", "SIM_WIND_DIR", "SIM_WIND_TURB", "SIM_WIND_T", "SIM_WIND_T_ALT", "SIM_WIND_T_COEF")
        sim = {k: self.link.param_get(k) for k in names}
        if sim["SIM_WIND_SPD"] is None or sim["SIM_WIND_DIR"] is None:
            log.warning("SITL: brak SIM_WIND_SPD/DIR - wiatr przed startem z config.yaml")
            return
        sim = {k: float(v) for k, v in sim.items() if v is not None}
        sw = sitl_wind_cfg(self.cfg)
        if sw["hold_until_arm"] and sim["SIM_WIND_SPD"] == 0 and sim.get("SIM_WIND_TURB", 0) == 0 \
                and (sw["speed_ms"] > 0 or sw["turbulence"] > 0):
            self.wind_held = {"SIM_WIND_DIR": sw["from_deg"], "SIM_WIND_TURB": sw["turbulence"], "SIM_WIND_SPD": sw["speed_ms"]}
            sim.update(self.wind_held)
            log.info(f"SITL: samolot trzymany na osi pasa - wiatr symulatora {sw['speed_ms']:g} m/s z {sw['from_deg']:g} deg "
                     f"zostanie włączony {sw['settle_s']:g} s przed uzbrojeniem (sitl.wind.hold_until_arm)")
        self.sim_wind = sim
        self.true_wind = sitl_true_wind(sim, float(self.cfg["drop"]["agl_m"]))
        self.drop.true_wind = self.true_wind
        pre = Wind(sim["SIM_WIND_SPD"], sim["SIM_WIND_DIR"] % 360, "SITL SIM_WIND_* odczytane z autopilota (tryb "
                   "testowy: wiatr symulatora znany przed startem)", {"sim": sim})
        self.result["sitl_wind"] = {"sim": sim, "true_at_drop_agl": self.true_wind.to_dict()}
        log.info(f"SITL: wiatr symulatora SIM_WIND_SPD {sim['SIM_WIND_SPD']:g} m/s z SIM_WIND_DIR "
                 f"{sim['SIM_WIND_DIR']:g} deg, turbulencja {sim.get('SIM_WIND_TURB', 0):g} m/s, profil SIM_WIND_T "
                 f"{sim.get('SIM_WIND_T', float('nan')):g} -> na {self.cfg['drop']['agl_m']:g} m AGL "
                 f"{self.true_wind.speed_ms:.2f} m/s. Użycie: kierunek startu (tryb testowy) i ocena zrzutu; plan przelotu "
                 f"zrzutowego - wyłącznie z szacunku autopilota (WIND) albo z config.yaml")
        self.events.write("wind", what="sitl_true", sim=sim, true_at_drop_agl=self.true_wind.to_dict())
        old = self.builder.wind_pre
        self.wind_pre = pre
        same = abs(old.speed_ms - pre.speed_ms) < 0.05 and (pre.speed_ms < 0.05 or
                                                            abs(wrap180(old.from_deg - pre.from_deg)) < 0.5)
        if same:
            self.builder.wind_pre = pre
            log.info(f"Wiatr przed startem: {pre.label()} - zgodny z planem misji v1 ({old.label()})")
            return
        log.warning(f"Wiatr przed startem: {pre.label()} różni się od użytego w planie v1 ({old.label()}) - DECYZJA: "
                    f"misja v1 przeliczona z wiatrem symulatora (kierunek startu i lądowania, tylko SITL)")
        b = MissionBuilder(self.world)
        b.wind_pre = pre
        b.force_takeoff_deg = self.builder.force_takeoff_deg
        self.builder = b
        m = b.build_circuit(1) if self.a.mission == "circuit" else b.build(1, "fallback")
        self.missions[1] = m
        m.save(self.rdir)
        self.events.write("mission", version=1, label=m.label + " (przeliczona z wiatrem SITL)", items=len(m.items),
                          prefix_len=m.prefix_len, phases=m.phase_ranges(), file="mission_v1.waypoints",
                          wind=pre.to_dict())

    def _clear_landing_sequence(self):
        """Po poprzednim locie na tym samym autopilocie (bez restartu) ArduPlane 4.8 zostaje w sekwencji lądowania:
        AP_Mission::_flags.in_landing_sequence i bieżąca komenda NAV_LAND. AP_Arming_Plane blokuje uzbrojenie
        ("PreArm: In landing sequence"), gdy flaga jest ustawiona i !starts_with_takeoff_cmd(), a ta funkcja sprawdza
        BIEŻĄCY element misji, więc wgranie nowej misji nie pomaga. AP_Mission::set_current_cmd(1), wywołane przez
        MAV_CMD_DO_SET_MISSION_CURRENT, czyści flagę i ustawia NAV_TAKEOFF jako bieżący element. Zmiana trybu na
        nieautomatyczny (mode.cpp: "mission reset") też by ją wyczyściła, ale wymaga przejścia przez MANUAL."""
        wait = float(self.cfg["preflight"]["prearm_wait_s"])
        n0 = len(self.tel.statustext)
        self.link.command(ML.MAV_CMD_RUN_PREARM_CHECKS, (), "pre-arm", quiet=True)
        self.link.pump(wait)
        pre = sorted({s[2] for s in self.tel.statustext[n0:] if s[2].startswith("PreArm")})
        landing = any("In landing sequence" in t for t in pre)
        seq = self.tel.mission_seq
        if not landing:
            log.info(f"Stan misji przed startem: bieżący element {seq}, brak 'In landing sequence'"
                     + (f"; komunikaty pre-arm: {pre}" if pre else ""))
            return
        log.warning(f"Autopilot po poprzednim locie: PreArm 'In landing sequence', bieżący element misji {seq} - "
                    f"DECYZJA: MAV_CMD_DO_SET_MISSION_CURRENT 1 (AP_Mission::set_current_cmd czyści in_landing_sequence, "
                    f"bieżący = NAV_TAKEOFF)")
        r = self.link.command(ML.MAV_CMD_DO_SET_MISSION_CURRENT, (1, 1), "bieżący element misji = 1 (NAV_TAKEOFF)")
        ok = r == ML.MAV_RESULT_ACCEPTED and \
            self.link.wait_msg("MISSION_CURRENT", 5.0, lambda mm: mm.seq == 1) is not None
        n1 = len(self.tel.statustext)
        self.link.command(ML.MAV_CMD_RUN_PREARM_CHECKS, (), "pre-arm", quiet=True)
        self.link.pump(wait)
        still = any("In landing sequence" in s[2] for s in self.tel.statustext[n1:])
        self.events.write("preflight_fix", what="landing_sequence", seq_before=seq, ack=r, ok=bool(ok and not still))
        if not ok or still:
            raise Fatal("PREFLIGHT", "nie udało się wyjść ze stanu sekwencji lądowania (MAV_CMD_DO_SET_MISSION_CURRENT)")
        self._landing_seq_fixed = True
        log.info("Stan sekwencji lądowania wyczyszczony: bieżący element 1 (NAV_TAKEOFF), pre-arm bez 'In landing sequence'")

    def _start_where_stopped(self, pos, is_sitl: bool, dpos: float, dyaw: float):
        """Samolot nie stoi na środku pasa w kierunku startu (np. po poprzednim locie na tym samym SITL: stoi przy
        progu kursem lądowania). Tylko SITL: start z bieżącego miejsca, jeśli stoi na pasie, kursem wzdłuż osi i ma
        przed sobą >= min_takeoff_run_m pasa - misja przeliczona z home w tym miejscu (Plane::update_home ustawi tam
        home przy uzbrojeniu, więc wysokości względne są spójne) i kierunkiem startu = kurs samolotu.
        Na sprzęcie: błąd (karta: start ze środka pasa)."""
        pf, w = self.cfg["preflight"], self.world
        rw = w.runway
        h = min(rw.headings(), key=lambda x: abs(wrap180(self.tel.yaw - x)))
        ahead = rw.along(rw.end(h), h) - rw.along(pos, h)
        ok = (is_sitl and pf.get("sitl_start_where_stopped", True) and rw.contains(pos)
              and abs(wrap180(self.tel.yaw - h)) <= pf["start_yaw_tol_deg"] and ahead >= pf["min_takeoff_run_m"])
        if not ok:
            raise Fatal("PREFLIGHT", f"samolot {dpos:.0f} m od środka pasa / odchylenie {dyaw:+.0f} deg od kursu startu"
                        + (f" (na pasie: {rw.contains(pos)}, pas przed samolotem {ahead:.0f} m)" if is_sitl else "")
                        + " - ustaw samolot na środku pasa w kierunku startu")
        log.warning(f"Samolot nie stoi na środku pasa ({dpos:.0f} m od środka, kurs {self.tel.yaw:.1f} deg; np. po "
                    f"poprzednim locie na tym samym SITL) - DECYZJA (tylko SITL): start z bieżącego miejsca na pasie, "
                    f"kierunek {h:.1f} deg, przed samolotem {ahead:.0f} m pasa (>= {pf['min_takeoff_run_m']:.0f} m); "
                    f"misja przeliczana z home w tym miejscu")
        self.events.write("preflight_fix", what="start_where_stopped", dist_m=dpos, heading_deg=h, runway_ahead_m=ahead,
                          tel=self.tel.snapshot())
        self.world = build_world(self.cfg, self.world.inp, terrain=self.world.terrain, start_ne=pos)
        validate(self.world)
        self.builder = MissionBuilder(self.world)
        self.builder.force_takeoff_deg = h
        self.builder.wind_pre = self.wind_pre
        m = self.builder.build(1, "fallback")
        self.missions[1] = m
        m.save(self.rdir)
        self.drop.w = self.world
        self.events.write("mission", version=1, label=m.label + " (start z bieżącego miejsca)", items=len(m.items),
                          prefix_len=m.prefix_len, phases=m.phase_ranges(), file="mission_v1.waypoints")

    def _sitl_terrain_check(self):
        """Tylko SITL (parametr SIM_TERRAIN istnieje): teren symulatora w punkcie przyziemienia vs NMT programu."""
        if self.link.param_get("SIM_TERRAIN") != 1.0 or self.link.param_get("TERRAIN_ENABLE") != 1.0:
            return
        T = self.missions[1].items[-1]
        la, lo = int(round(T.lat * 1e7)), int(round(T.lon * 1e7))
        rep = None
        for _ in range(5):
            self.link.m.mav.terrain_check_send(la, lo)
            rep = self.link.wait_msg("TERRAIN_REPORT", 1.0, lambda mm: abs(mm.lat - la) < 100 and abs(mm.lon - lo) < 100
                                     and mm.spacing > 0)
            if rep is not None:
                break
        nmt = self.world.ground(T.n, T.e)
        if rep is None:
            log.warning("SITL: brak TERRAIN_REPORT dla punktu przyziemienia - świat symulatora może być płaski")
            return
        d = rep.terrain_height - nmt
        tol = self.cfg["sitl"]["terrain_check_tol_m"]
        (log.info if abs(d) <= tol else log.error)(
            f"SITL: teren symulatora w punkcie przyziemienia {rep.terrain_height:.2f} m vs NMT {nmt:.2f} m ({d:+.2f} m, "
            f"tolerancja {tol} m); bloki terenu załadowane {rep.loaded}, oczekujące {rep.pending}")

    def st_upload(self):
        m = self.missions[1]
        if not self.link.upload_verified(m.items, "v1"):
            raise Fatal("PREFLIGHT", "nie udało się wgrać i zweryfikować misji v1")
        self.mission = m
        self.drop.set_plan(m)
        self.events.write("mission_uploaded", version=1, items=len(m.items))
        if self._landing_seq_fixed:                     # element 1 w pamięci autopilota pochodzi ze starej misji
            self.link.command(ML.MAV_CMD_DO_SET_MISSION_CURRENT, (1, 1), "bieżący element = 1 nowej misji")
        self.transition("ARM", f"misja v1 wgrana i zweryfikowana ({len(m.items)} elementów, ogon zapasowy)")

    def st_arm(self):
        to, pf = self.cfg["timeouts"], self.cfg["preflight"]
        # ArduPlane (NAV_TAKEOFF, verify_takeoff) trzyma kurs, w którym samolot stoi na początku rozbiegu - nie kurs
        # pasa z misji. Samolot mógł się obrócić od kontroli w PREFLIGHT (np. pod wiatr), więc kontrola tuż przed
        # uzbrojeniem; poza tolerancją start byłby ukośny względem osi pasa => przerwanie przed startem.
        if self.wind_held:
            for k, v in self.wind_held.items():
                if not self.link.param_set(k, v):
                    raise Fatal("PREFLIGHT", f"SITL: nie udało się włączyć wiatru symulatora ({k} = {v:g})")
            t_on, settle = self.tel.t_boot_s, sitl_wind_cfg(self.cfg)["settle_s"]
            self.wait(lambda: self.tel.t_boot_s >= t_on + settle, 30.0 + settle, "wiatr symulatora ustalony", code="PREFLIGHT")
            log.info(f"SITL: wiatr symulatora włączony przed uzbrojeniem, prędkość względem powietrza na postoju "
                     f"{self.tel.airspeed:.1f} m/s")
            self.events.write("wind", what="sitl_wind_on", sim=self.wind_held, airspeed_ms=self.tel.airspeed)
            self.wind_held = None
        psi = self.mission.info["prefix"]["takeoff"]["takeoff_deg"]
        dyaw = wrap180(self.tel.yaw - psi)
        msg = (f"Odchylenie przed uzbrojeniem {self.tel.yaw:.1f} deg vs kurs startu {psi:.1f} deg ({dyaw:+.1f} deg, "
               f"tolerancja {pf['start_yaw_tol_deg']} deg; ArduPlane trzyma kurs z początku rozbiegu)")
        self.result["prearm_yaw"] = {"yaw_deg": self.tel.yaw, "takeoff_deg": psi, "dev_deg": dyaw}
        if abs(dyaw) > pf["start_yaw_tol_deg"]:
            log.error(msg)
            raise Fatal("PREFLIGHT", f"samolot nie stoi w osi pasa: {dyaw:+.1f} deg od kursu startu - start przerwany przed "
                               f"uzbrojeniem (ustawić samolot na osi pasa)")
        (log.warning if abs(dyaw) > 0.5 * pf["start_yaw_tol_deg"] else log.info)(msg)
        t0 = time.monotonic()
        while True:
            if self.tel.mode != "AUTO" and not self.link.set_mode("AUTO"):
                log.warning("Tryb AUTO nie został ustawiony - ponawiam")
            elif self.link.arm(True):
                break
            if time.monotonic() - t0 > to["arm_s"]:
                pre = [s[2] for s in self.tel.statustext if "PreArm" in s[2] or "Arm" in s[2]][-5:]
                raise Fatal("PREFLIGHT", f"nie udało się uzbroić w trybie AUTO w {to['arm_s']} s; ostatnie komunikaty: {pre}")
            self.link.pump(2.0)
        self.result["armed_t"] = self.tel.t_boot_s
        self.transition("TAKEOFF", "uzbrojony w trybie AUTO - start (NAV_TAKEOFF)")

    def st_takeoff(self):
        c = self.cfg["takeoff"]
        psi = self.mission.info["prefix"]["takeoff"]["takeoff_deg"]
        confirmed = False

        def cond():
            nonlocal confirmed
            t = self.tel
            if t.groundspeed > c["roll_speed_min_ms"] and t.alt_rel is not None and t.alt_rel < c["roll_alt_max_m"]:
                self.takeoff_courses.append(math.degrees(math.atan2(t.ve, t.vn)) % 360)
            if not confirmed and t.alt_rel is not None and t.alt_rel >= c["confirm_alt_m"] and t.airspeed >= c["confirm_speed_ms"]:
                confirmed = True
                self._takeoff_report(psi)
                self.moment("takeoff", "start potwierdzony")
            return confirmed and self.tel.mission_seq >= 2
        self.wait(cond, self.cfg["timeouts"]["takeoff_s"], "start (wysokość, prędkość)")
        self.transition("TRANSIT", f"start zakończony (NAV_TAKEOFF osiągnięty), przelot do strefy")

    def _takeoff_report(self, psi):
        if not self.takeoff_courses:
            log.warning("Brak próbek kursu na rozbiegu")
            return
        a = np.radians(self.takeoff_courses)
        mean = math.degrees(math.atan2(np.sin(a).mean(), np.cos(a).mean())) % 360
        dev = wrap180(mean - psi)
        mx = max(abs(wrap180(x - psi)) for x in self.takeoff_courses)
        ok = abs(dev) <= self.cfg["takeoff"]["heading_tol_deg"]
        self.result["takeoff"] = {"course_mean_deg": mean, "runway_heading_deg": psi, "dev_deg": dev, "dev_max_deg": mx,
                                  "samples": len(self.takeoff_courses), "ok": ok}
        (log.info if ok else log.error)(
            f"Kurs na rozbiegu (GPS, {len(self.takeoff_courses)} próbek): średnio {mean:.2f} deg vs oś pasa {psi:.2f} deg "
            f"-> odchyłka {dev:+.2f} deg (maks. {mx:.2f}), kryterium +-{self.cfg['takeoff']['heading_tol_deg']} deg: "
            f"{'OK' if ok else 'PRZEKROCZONE'}")

    def st_transit(self):
        first_search = self.mission.seqs("search", nav=True)[0]

        def cond():
            if not self.in_zone and self.tel.lat is not None and self.world.zone_contains(self.world.ne(self.tel.lat, self.tel.lon)):
                self.in_zone = True
                self.moment("zone_entry", "wejście do strefy przeszukiwania")
            return self.tel.mission_seq >= first_search
        self.wait(cond, self.cfg["timeouts"]["transit_s"], "przelot do strefy")
        self.search_t0 = self.tel.t_boot_s
        self.transition("SEARCH", f"początek spirali (punkt {first_search})")

    def st_circuit(self):
        land_seq = [i for i, it in enumerate(self.mission.items) if it.command == DO_LAND_START][0]
        self.wait(lambda: self.tel.mission_seq >= land_seq, self.cfg["timeouts"]["transit_s"] + self.cfg["timeouts"]["search_s"],
                  "krąg nadlotniskowy")
        self.transition("LANDING", f"sekwencja lądowania (DO_LAND_START, punkt {land_seq})")

    def st_search(self):
        nav = self.mission.seqs("search", nav=True)
        k = int(self.cfg["drop"]["update_items_before_end"])
        trig = nav[-k]
        self.wait(lambda: self.tel.mission_seq >= trig, self.cfg["timeouts"]["search_s"], "przeszukiwanie")
        self.transition("DROP_UPDATE", f"bieżący punkt {self.tel.mission_seq} >= {trig} (punkt spirali nr {k} od końca) "
                                       f"- liczenie przelotu zrzutowego na cele")

    def _time_left_search(self) -> float:
        """Szacowany czas lotu do końca prefiksu (ostatni punkt spirali)."""
        m = self.mission
        nav = [i for i in m.seqs("search", nav=True) if i >= self.tel.mission_seq]
        if not nav or self.tel.lat is None:
            return 0.0
        p = self.world.ne(self.tel.lat, self.tel.lon)
        dist, prev = 0.0, p
        for i in nav:
            q = np.array([m.items[i].n, m.items[i].e])
            dist += float(np.linalg.norm(q - prev))
            prev = q
        return dist / max(self.tel.groundspeed, 5.0)

    def st_drop_update(self):
        c = self.cfg["drop"]
        v1 = self.mission
        src_txt = "cele z mission_input.yaml" if self.targets_provider is None else "cele z nadzoru wizji"
        self.moment("drop_decision", "decyzja o zrzucie: przeliczenie przelotu zrzutowego na "
                    + ("cele z mission_input" if self.targets_provider is None else src_txt))
        detected, label = None, None
        if self.targets_provider is not None:
            td = self.targets_provider.decide(self)        # TargetDecision: zawsze oba cele
            detected = {k: self.world.ne(*td.drop_targets[k]) for k in td.drop_targets if td.source[k] == "vision"}
            label = "cel z wizji"
            self.result["vision_decision"] = {"source": td.source, "drop_targets": td.drop_targets,
                                              "failsafe": td.failsafe}
        wind = self._drop_wind()
        t0 = time.monotonic()
        decision = None
        try:
            v2 = self.builder.replace_tail(v1, 2, wind=wind, detected=detected, detected_label=label)
            self._wind_vs_true(wind, v2)
            dt = time.monotonic() - t0
            if dt > self.cfg["timeouts"]["drop_update_compute_s"]:
                raise PlanError(f"liczenie trwało {dt:.1f} s > limit {self.cfg['timeouts']['drop_update_compute_s']} s")
            left = self._time_left_search()
            log.info(f"Przelot zrzutowy policzony w {dt:.2f} s; do końca przeszukiwania ~{left:.1f} s lotu")
            if left < c["update_min_time_left_s"]:
                raise PlanError(f"za mało czasu do końca przeszukiwania ({left:.1f} s < {c['update_min_time_left_s']} s)")
            v2.save(self.rdir)
            ok = self.link.upload_verified(v2.items, "v2")
            if not ok:
                raise PlanError("upload lub weryfikacja misji v2 nieudane")
            if self.tel.mission_seq >= v1.prefix_len:
                log.error("Upload v2 zakończył się po wejściu w ogon misji - wersja ogona niepewna")
            self.mission = v2
            self.missions[2] = v2
            self.drop.set_plan(v2)
            diff = self._tail_diff(v1, v2)
            decision = f"ogon misji podmieniony na v2 ({src_txt}); {diff}"
            log.info("DECYZJA: " + decision)
            self.events.write("mission", version=2, label=v2.label, items=len(v2.items), prefix_len=v2.prefix_len,
                              phases=v2.phase_ranges(), file="mission_v2.waypoints", update_s=time.monotonic() - t0)
        except (PlanError, LinkError) as e:
            decision = f"FAILSAFE: zostaje ogon zapasowy v1 (zrzut na punkty zapasowe) - {e}"
            log.warning("DECYZJA: " + decision)
            self.result["failsafe"].append({"type": "drop_update_failed", "reason": str(e), "t_boot_s": self.tel.t_boot_s})
            self.events.write("failsafe", type="drop_update_failed", reason=str(e), decision="ogon zapasowy v1")
            if self.mission is v1:
                try:
                    got = self.link.download_mission()
                    if got is None or Link.compare_mission(v1.items, got):
                        log.error("Misja w autopilocie nie jest zgodna z v1 po nieudanej podmianie - ponowny upload v1")
                        if self._time_left_search() > 2.0:
                            self.link.upload_verified(v1.items, "v1 (przywrócenie)")
                except LinkError as e2:
                    log.warning(f"Kontrola misji v1 niemożliwa ({e2}) - autopilot wykonuje wgraną wcześniej v1")
        self.result["drop_update"] = decision
        self.wait(lambda: self.tel.mission_seq >= self.mission.prefix_len, self.cfg["timeouts"]["search_s"],
                  "koniec przeszukiwania")
        self.moment("search_end", "koniec przeszukiwania")
        self.transition("DROP_PASS", f"ogon misji v{self.mission.version}: dojście i przelot zrzutowy")

    def _drop_wind(self) -> Wind:
        """Wiatr do planu przelotu zrzutowego i lądowania (v2): szacunek autopilota (WIND, średnia z okna
        przeszukiwania) albo - gdy niedostępny / niewiarygodny / wyłączony - config.yaml wind. Nigdy wiatr SITL."""
        ce = self.cfg["wind_estimate"]
        fb = config_wind(self.cfg)
        st = self.wind_est.stats(self.tel.t_boot_s, self.search_t0)
        if ce.get("use_autopilot", True):
            wind = self.wind_est.decide(self.tel.t_boot_s, self.search_t0, fb)
        else:
            wind = Wind(fb.speed_ms, fb.from_deg, fb.source + " (wind_estimate.use_autopilot = false)", {"estimate": st})
        est = (f"szacunek autopilota: {st['speed_ms']:.2f} m/s z {st['from_deg']:.0f} deg, {st['n']} próbek "
               f"(t {st['window_s'][0]:.0f}-{st['window_s'][1]:.0f} s), rozrzut RMS {st['rms_ms']:.2f} m/s, chwilowo "
               f"{st['speed_min_ms']:.2f}-{st['speed_max_ms']:.2f} m/s" if st["n"] else "szacunek autopilota: brak próbek WIND")
        reliable = (wind.detail or {}).get("reliable", False)
        (log.info if reliable else log.warning)(f"WIATR do planu przelotu zrzutowego i lądowania: {wind.label()}; {est}; "
                                                f"prognoza (config.yaml wind): {fb.label()}")
        self.result["wind"] = {"used": wind.to_dict(), "estimate": st, "forecast": fb.to_dict(), "reliable": reliable}
        self.events.write("wind", what="drop_update", used=wind.to_dict(), estimate=st, forecast=fb.to_dict(),
                          tel=self.tel.snapshot())
        return wind

    def _wind_vs_true(self, wind: Wind, m):
        """Tylko SITL: błąd szacunku wiatru względem prawdziwego wiatru symulatora (do raportu; plan już policzony)."""
        tw = self.true_wind
        if tw is None:
            return
        psi = m.info["drop"]["course_deg"]
        dn, de = wind.ne[0] - tw.ne[0], wind.ne[1] - tw.ne[1]
        u = np.array([math.cos(math.radians(psi)), math.sin(math.radians(psi))])
        along, cross = float(dn * u[0] + de * u[1]), float(u[0] * de - u[1] * dn)
        err = {"vector_ms": float(math.hypot(dn, de)), "along_ms": along, "cross_ms": cross, "course_deg": psi,
               "true": tw.to_dict()}
        self.result.setdefault("wind", {})["error_vs_true"] = err
        log.info(f"SITL (ocena, nie plan): wiatr rzeczywisty {tw.label()}; błąd wiatru użytego w planie "
                 f"{err['vector_ms']:.2f} m/s (wzdłuż kursu zrzutu {along:+.2f}, w poprzek {cross:+.2f} m/s)")
        self.events.write("wind", what="error_vs_true", **err)

    @staticmethod
    def _tail_diff(a, b) -> str:
        ra, rb = a.info["releases"], b.info["releases"]
        return ("v1: " + ", ".join(f"D{k + 1} {r['target']} ({r['source']})" for k, r in enumerate(ra)) +
                f", kurs {a.info['drop']['course_deg']:.1f} deg, {len(a.items)} elem.; v2: " +
                ", ".join(f"D{k + 1} {r['target']} ({r['source']})" for k, r in enumerate(rb)) +
                f", kurs {b.info['drop']['course_deg']:.1f} deg, {len(b.items)} elem.")

    def st_drop_pass(self):
        m = self.mission
        rel = m.info["releases"]
        land_seq = [i for i, it in enumerate(m.items) if it.command == DO_LAND_START][0]
        backup_sent = set()
        straight = set(m.info.get("drop_straight_seqs") or [])
        samples = []                                  # (t, prędkość wzgl. powietrza, nad ziemią, odchylenie, kurs, przechylenie)

        def cond():
            t = self.tel
            if t.mission_seq in straight and t.groundspeed > 3.0 and (not samples or t.t_boot_s > samples[-1][0]):
                samples.append((t.t_boot_s, t.airspeed, math.hypot(t.vn, t.ve), t.yaw,
                                math.degrees(math.atan2(t.ve, t.vn)) % 360, t.roll))
            for k, r in enumerate(rel):
                no = k + 1
                # zwolnienie w czasie przerwy łącza: wyjście już otwarte, chwili nie zaobserwowano
                if self.tel.mission_seq > r["seq_servo"] + 1 and not self.drop.released(no) and no not in backup_sent \
                        and self.tel.servo.get(r["servo"], 0) >= self.drop.thr:
                    backup_sent.add(no)
                    log.warning(f"Zwolnienie {no} nastąpiło bez obserwacji (przerwa łącza): SERVO{r['servo']} = "
                                f"{self.tel.servo.get(r['servo'])} us - autopilot wykonał je z misji; brak pomiaru chwili")
                    self.events.write("release_unobserved", payload=no, servo=r["servo"], tel=self.tel.snapshot())
                # failsafe: autopilot minął komendę zwolnienia, a wyjście się nie zmieniło => zwolnienie komendą
                if self.tel.mission_seq > r["seq_servo"] + 1 and not self.drop.released(no) and no not in backup_sent:
                    backup_sent.add(no)
                    log.error(f"FAILSAFE: brak zmiany SERVO{r['servo']} po minięciu D{no} - zwolnienie komendą programu "
                              f"(karta 4.1: ładunki muszą zostać zrzucone)")
                    self.result["failsafe"].append({"type": "release_backup", "payload": no, "t_boot_s": self.tel.t_boot_s})
                    self.events.write("failsafe", type="release_backup", payload=no, tel=self.tel.snapshot())
                    try:
                        self.link.command(DO_SET_SERVO, (r["servo"], self.cfg["drop"]["servo_release_pwm"]), f"zwolnienie {no}")
                    except LinkError as e:
                        log.error(f"Zwolnienie komendą niemożliwe: {e}")
            return self.tel.mission_seq >= land_seq
        self.wait(cond, self.cfg["timeouts"]["drop_pass_s"], "przelot zrzutowy")
        self.link.pump(0.5)
        self._drop_pass_stats(samples)
        n = len(self.drop.releases)
        (log.info if n == len(rel) else log.error)(f"Zwolnienia: {n}/{len(rel)}")
        self.transition("LANDING", f"sekwencja lądowania (DO_LAND_START, punkt {land_seq})")

    def _drop_pass_stats(self, samples):
        """Prosta zrzutowa (E -> D1 -> D2 -> X): prędkość względem powietrza vs zakres platformy, prędkość nad ziemią
        i kąt znoszenia (odchylenie - kurs nad ziemią) vs plan."""
        if len(samples) < 3:
            log.warning(f"Prosta zrzutowa: za mało próbek telemetrii ({len(samples)}) do oceny prędkości i znoszenia")
            return
        S = np.array(samples, float)
        crab = np.array([wrap180(y - c) for y, c in zip(S[:, 3], S[:, 4])])
        d, info = self.cfg["drop"], self.mission.info["drop"]
        lo, hi, tol = float(d["speed_min_ms"]), float(d["speed_max_ms"]), float(d.get("airspeed_warn_tol_ms", 0.5))
        st = {"samples": len(S), "airspeed_mean_ms": float(S[:, 1].mean()), "airspeed_min_ms": float(S[:, 1].min()),
              "airspeed_max_ms": float(S[:, 1].max()), "groundspeed_mean_ms": float(S[:, 2].mean()),
              "groundspeed_min_ms": float(S[:, 2].min()), "groundspeed_max_ms": float(S[:, 2].max()),
              "crab_mean_deg": float(crab.mean()), "crab_abs_max_deg": float(np.abs(crab).max()),
              "roll_abs_max_deg": float(np.abs(S[:, 5]).max()),
              "planned": {"airspeed_ms": info["airspeed_ms"], "groundspeed_ms": info["speed_ms"],
                          "crab_deg": info["crab_deg"], "course_deg": info["course_deg"]}}
        st["airspeed_in_range"] = bool(st["airspeed_min_ms"] >= lo - tol and st["airspeed_max_ms"] <= hi + tol)
        self.result["drop_pass"] = st
        msg = (f"Prosta zrzutowa ({len(S)} próbek): prędkość względem powietrza {st['airspeed_mean_ms']:.2f} m/s "
               f"({st['airspeed_min_ms']:.2f}-{st['airspeed_max_ms']:.2f}; plan {info['airspeed_ms']:.2f}, zakres "
               f"{lo:g}-{hi:g} m/s), nad ziemią {st['groundspeed_mean_ms']:.2f} m/s (plan {info['speed_ms']:g}), kąt "
               f"znoszenia {st['crab_mean_deg']:+.1f} deg (plan {info['crab_deg']:+.1f}, maks. |{st['crab_abs_max_deg']:.1f}|)")
        if st["airspeed_in_range"]:
            log.info(msg)
        else:
            log.warning(msg + f" - PRĘDKOŚĆ WZGLĘDEM POWIETRZA POZA ZAKRESEM {lo:g}-{hi:g} m/s (tolerancja {tol:g} m/s)")
        self.events.write("drop_pass", **st)

    def st_landing(self, failsafe=False):
        c = self.cfg["landing"]
        self.moment("landing_start", "początek lądowania")
        st = {"stopped_since": None, "was_high": False}

        def cond():
            t = self.tel
            agl = self.agl_now()                      # nad terenem NMT (pas może mieć spadek - nie wysokość względem home)
            if agl is None:
                return False
            if agl > 3.0:
                st["was_high"] = True
            if self.touchdown is None and st["was_high"] and agl < c["touchdown_agl_m"] and t.vd < c["touchdown_sink_ms"]:
                self.touchdown = self._ground_point("touchdown")
                self.moment("touchdown", "przyziemienie", **self.touchdown)
            if self.touchdown is not None and t.groundspeed < c["stopped_speed_ms"] and t.landed_state == 1:
                st["stopped_since"] = st["stopped_since"] or t.t_boot_s
                return t.t_boot_s - st["stopped_since"] >= 1.0
            st["stopped_since"] = None
            return False
        self.wait(cond, self.cfg["timeouts"]["landing_s"], "przyziemienie i zatrzymanie (landed_state ON_GROUND)")
        stop = self._ground_point("stop")
        self.moment("stopped", "zatrzymanie na ziemi", **stop)
        self.wait(lambda: not self.tel.armed, self.cfg["timeouts"]["landed_confirm_s"], "rozbrojenie po lądowaniu",
                  code="LANDING")
        self.moment("disarmed", "rozbrojenie")
        self.result["landing"] = {"touchdown": self.touchdown, "stop": stop}
        ok = stop["on_runway"] and (self.touchdown or {}).get("on_runway", False)
        if not ok:
            raise Fatal("LANDING", f"przyziemienie/zatrzymanie POZA PASEM: {self.touchdown} / {stop}")
        self.transition("LANDED", "przyziemienie na pasie, zatrzymanie i rozbrojenie potwierdzone")
        return "FAILSAFE_LANDED" if failsafe else "OK"

    def _ground_point(self, what):
        t = self.tel
        p = self.world.ne(t.lat, t.lon)
        rw = self.world.runway
        psi = self.mission.info["landing"]["heading_deg"]
        along, cross = along_cross(p, rw.center, psi)
        end = rw.along(rw.end(psi), psi)
        return {"lat": t.lat, "lon": t.lon, "n": float(p[0]), "e": float(p[1]), "along_m": along, "cross_m": cross,
                "agl_nmt": self.agl_now(), "vd": t.vd,
                "to_runway_end_m": end - along, "on_runway": bool(rw.contains(p)), "groundspeed": t.groundspeed,
                "landed_state": t.landed_state, "t_boot_s": t.t_boot_s}

    def st_abort(self, reason: str):
        self.transition("ABORT_RTL_LAND", reason)
        if self.phase() != "landing":
            r = self.link.command(DO_LAND_START, (), "skok do sekwencji lądowania")
            if r != ML.MAV_RESULT_ACCEPTED:
                log.error("MAV_CMD_DO_LAND_START odrzucone - tryb RTL (RTL_AUTOLAND=2 => sekwencja lądowania)")
                self.link.set_mode("RTL")
            self.events.write("failsafe", type="abort", reason=reason, decision="DO_LAND_START", ack=r,
                              tel=self.tel.snapshot())
        return self.st_landing(failsafe=True)

    # ------------------------------------------------------------------ główna pętla
    def run(self) -> int:
        code = "OK"
        try:
            self.plan()
            if self.targets_provider is not None:
                self.targets_provider.start(self)
            self.transition("CONNECT", f"plan gotowy, łączenie z {self.cfg['connection']['url']}")
            self.st_connect()
            self.st_preflight()
            self.st_upload()
            if self.a.stop_before_arm:
                log.warning("--stop-before-arm: koniec przed uzbrojeniem (test łącza, bez lotu)")
                code = "PREFLIGHT"
                self.transition("FAILED", "zatrzymanie przed uzbrojeniem na życzenie (test)")
                return EXIT[code]                                # finally -> finish(code)
            self.st_arm()
            try:
                if self.a.mission == "circuit":
                    self.st_takeoff()
                    self.st_circuit()
                    code = self.st_landing()
                    return EXIT[code]                            # finally -> finish(code)
                self.st_takeoff()
                self.st_transit()
                self.st_search()
                self.st_drop_update()
                self.st_drop_pass()
                code = self.st_landing()
            except Abort as e:
                code = self.st_abort(str(e))
        except (MissingInputError, InputError, PlanError) as e:
            log.error(f"Misja przerwana przed startem: {e}")
            code = "PREFLIGHT"
            self.transition("FAILED", str(e))
        except Fatal as e:
            log.error(f"BŁĄD ({e.code}): {e}")
            code = e.code
            self.transition("FAILED", str(e))
        except LinkError as e:
            log.error(f"Błąd łącza: {e}")
            code = "PREFLIGHT" if self.state in ("CONNECT", "PREFLIGHT", "UPLOAD", "ARM") else "LINK"
            self.transition("FAILED", str(e))
        except KeyboardInterrupt:
            log.error("Przerwane przez użytkownika (Ctrl+C) - autopilot kontynuuje wgraną misję")
            code = "LINK"
            self.transition("FAILED", "przerwanie programu")
        except Exception as e:
            log.error(f"Nieoczekiwany wyjątek: {e!r}\n{traceback.format_exc()}")
            code = "LINK"
            self.transition("FAILED", repr(e))
        finally:
            self.finish(code)
        return EXIT[code]

    def finish(self, code: str):
        self.result["status"] = {"OK": "SUKCES", "FAILSAFE_LANDED": "przerwana przez failsafe, lądowanie na pasie"}.get(
            code, f"PORAŻKA ({code})")
        self.result["exit"] = EXIT[code]
        self.result["final_state"] = self.state
        self.result["releases"] = self.drop.releases if self.drop else []
        self.result["mission_version"] = self.mission.version if self.mission else None
        self.result["autopilot_version"] = self.autopilot_version
        self.result["battery_min_v"] = self.batt.min_v
        if self.targets_provider is not None:
            try:
                self.targets_provider.finish(self)
            except Exception as e:
                log.error(f"Zakończenie integracji wizji nieudane: {e!r}")
        self.result["link"] = dict(self.link.counts)
        if self.track:
            self.track.close()
        self.events.write("result", **self.result)
        self.copy_autopilot_logs()
        meta = {"input": str(self.input_path), "config": {k: v for k, v in self.cfg.items() if not k.startswith("_")},
                "result": self.result, "autopilot_version": self.autopilot_version,
                "missions": {v: f"mission_v{v}.json" for v in self.missions}}
        (self.rdir / "run_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False, default=str))
        shutil.copy(self.input_path, self.rdir / "mission_input.yaml")
        log.info(f"KONIEC: {self.result['status']} (kod {self.result['exit']}), stan {self.state}, katalog {self.rdir}")
        self.events.close()
        self.link.close()

    def copy_autopilot_logs(self):
        wd = cfg_path(self.cfg, self.cfg["sitl"]["work_dir"])
        dst = self.rdir / "autopilot"
        dst.mkdir(exist_ok=True)
        try:
            for f in ("launch.json",):
                if (wd / f).exists():
                    shutil.copy(wd / f, dst / f)
            last = wd / "logs" / "LASTLOG.TXT"
            if last.exists():
                n = int(last.read_text().strip())
                b = wd / "logs" / f"{n:08d}.BIN"
                if b.exists():
                    time.sleep(1.0)
                    shutil.copy(b, dst / b.name)
                    log.info(f"Skopiowano log autopilota {b.name} ({b.stat().st_size / 1e6:.1f} MB)")
            for t in ("mav.tlog", "mav.parm"):
                if (wd / t).exists():
                    shutil.copy(wd / t, dst / t)
            log.info(f"Logi autopilota w {dst}: {sorted(p.name for p in dst.iterdir())}")
        except Exception as e:
            log.error(f"Kopiowanie logów autopilota nieudane: {e!r}")


def build_parser(description="Etap 2: misja stałopłata w ArduPilot SITL") -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("--config", default=None)
    ap.add_argument("--overlay", action="append", default=[], metavar="YAML",
                    help="nakładka na config.yaml (wariant, np. variants/cov_*.yaml); można powtórzyć")
    ap.add_argument("--input", default=None)
    ap.add_argument("--name", default=None, help="sufiks katalogu przebiegu runs/<data>_<nazwa>")
    ap.add_argument("--inject-battery-fail-s", type=float, default=None,
                    help="TEST SITL: po S s przeszukiwania obniż SIM_BATT_VOLTAGE (sitl_tests.battery_fail_volt)")
    ap.add_argument("--inject-link-loss", type=float, nargs=2, metavar=("S", "D"), default=None,
                    help="TEST: po S s przeszukiwania przerwij łącze programu na D s (czas rzeczywisty)")
    ap.add_argument("--no-program-battery", action="store_true", help="wyłącz monitor baterii programu (test warstwy autopilota)")
    ap.add_argument("--no-report", action="store_true")
    ap.add_argument("--stop-before-arm", action="store_true", help="test: CONNECT..UPLOAD bez uzbrajania i lotu")
    ap.add_argument("--mission", choices=["full", "circuit"], default="full",
                    help="full = misja Etapu 2; circuit = lot testowy: start, krąg, lądowanie")
    return ap


def main(argv=None, provider_factory=None, parser=None) -> int:
    """provider_factory(a, cfg, rdir) -> targets_provider (Etap 3); None = misja Etapu 2."""
    a = (parser or build_parser()).parse_args(argv)
    cfg = load_config(a.config, a.overlay)
    inp = Path(a.input) if a.input else cfg_path(cfg, cfg["paths"]["input"])
    import logging
    rdir = setup_logging(cfg_path(cfg, cfg["paths"]["runs_dir"]), getattr(logging, cfg["logging"]["console_level"]),
                         run_name=a.name, log_name="etap2.log")
    log.info(f"Etap 2 - przebieg {rdir.name}; wejście {inp}; konfiguracja {cfg['_dir']}/config.yaml"
             + (f" + nakładki {cfg['overlays']}" if cfg.get("overlays") else ""))
    provider = provider_factory(a, cfg, rdir) if provider_factory is not None else None
    code = Runner(cfg, inp.resolve(), rdir, a, targets_provider=provider).run()
    if not a.no_report:
        try:
            from . import report
            report.make_report(rdir)
        except Exception as e:
            log.error(f"Raport po locie nieudany: {e!r}\n{traceback.format_exc()}")
    print(f"\nWynik: kod {code}; katalog przebiegu: {rdir}")
    return code


if __name__ == "__main__":
    sys.exit(main())
