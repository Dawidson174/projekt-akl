"""Łącze MAVLink programu z autopilotem (pymavlink): połączenie, HEARTBEAT, strumienie danych, komendy z ACK
i ponowieniem, parametry, protokół misji (upload z ponawianiem, pobranie i porównanie z planem), telemetria.

Wszystkie odebrane wiadomości przechodzą przez jedno miejsce (Link.recv), które aktualizuje telemetrię i woła
zarejestrowane obserwatory (np. detektor zwolnienia ładunku) - dzięki temu nic nie ginie, gdy program czeka
na konkretną odpowiedź (np. w trakcie uploadu misji). Limity czasu komunikacji liczone w czasie rzeczywistym.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

os.environ.setdefault("MAVLINK20", "1")                     # MAVLink 2 (pola rozszerzeń, mission_type)
from pymavlink import mavutil  # noqa: E402

from .e1 import get_logger  # noqa: E402
from .mission_builder import CMD_NAME, DO_LAND_START, NAV_CMDS, Item  # noqa: E402

log = get_logger("mavlink")
ML = mavutil.mavlink
RESULT = {v.name.removeprefix("MAV_RESULT_"): k for k, v in ML.enums["MAV_RESULT"].items()}
RESULT_NAME = {k: v.name.removeprefix("MAV_RESULT_") for k, v in ML.enums["MAV_RESULT"].items()}
MISSION_RESULT_NAME = {k: v.name.removeprefix("MAV_MISSION_") for k, v in ML.enums["MAV_MISSION_RESULT"].items()}
LANDED_STATE = {0: "UNDEFINED", 1: "ON_GROUND", 2: "IN_AIR", 3: "TAKEOFF", 4: "LANDING"}
CMD_LONG_NAME = {v.name: k for k, v in ML.enums["MAV_CMD"].items()}
# parametry porównywane po odczycie misji (pozostałe ArduPilot przechowuje w innej postaci albo pomija)
CHECK_PARAMS = {16: (2,), 21: (), 22: (1,), 178: (1, 2), 183: (1, 2), 189: (), 206: (1,)}


class LinkError(Exception):
    pass


@dataclass
class Telemetry:
    t_boot_s: float = 0.0               # czas autopilota (time_boot_ms) - fazy lotu, synchronizacja zdarzeń
    mode: str = ""
    armed: bool = False
    vehicle_type: int = -1
    lat: float | None = None
    lon: float | None = None
    alt_msl: float | None = None
    alt_rel: float | None = None
    vn: float = 0.0
    ve: float = 0.0
    vd: float = 0.0
    hdg: float = 0.0
    roll: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0
    airspeed: float = 0.0
    groundspeed: float = 0.0
    throttle: float = 0.0
    climb: float = 0.0
    voltage: float | None = None
    current: float | None = None
    battery_remaining: int | None = None
    servo: dict = field(default_factory=dict)
    servo_t_us: int = 0
    mission_seq: int = -1
    mission_total: int = 0
    landed_state: int = 0
    gps_fix: int = 0
    gps_sats: int = 0
    ekf_flags: int = 0
    wind_dir: float | None = None       # skąd wieje [deg]
    wind_speed: float | None = None
    home: tuple | None = None
    last_hb_wall: float = 0.0
    statustext: list = field(default_factory=list)

    def snapshot(self) -> dict:
        return {"t_boot_s": round(self.t_boot_s, 3), "mode": self.mode, "armed": self.armed, "lat": self.lat,
                "lon": self.lon, "alt_msl": self.alt_msl, "alt_rel": self.alt_rel, "roll": round(self.roll, 2),
                "pitch": round(self.pitch, 2), "yaw": round(self.yaw, 2), "hdg": round(self.hdg, 2),
                "airspeed": round(self.airspeed, 2), "groundspeed": round(self.groundspeed, 2),
                "climb": round(self.climb, 2), "throttle": self.throttle, "voltage": self.voltage,
                "mission_seq": self.mission_seq, "landed_state": LANDED_STATE.get(self.landed_state, self.landed_state)}

    def state_str(self) -> str:
        if self.lat is None:
            return f"t={self.t_boot_s:.1f}s tryb {self.mode} uzbrojony={self.armed} (brak pozycji)"
        return (f"t={self.t_boot_s:.1f}s {self.lat:.7f},{self.lon:.7f} alt {self.alt_msl:.1f} m MSL / "
                f"{self.alt_rel:.1f} m wzgl., kurs {self.hdg:.1f} deg, przechylenie {self.roll:+.1f} pochylenie "
                f"{self.pitch:+.1f} odchylenie {self.yaw:.1f} deg, V {self.groundspeed:.1f} m/s nad ziemią / "
                f"{self.airspeed:.1f} m/s IAS, wznoszenie {self.climb:+.1f} m/s, tryb {self.mode}, "
                f"uzbrojony={self.armed}, pkt misji {self.mission_seq}")


class Link:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.c = cfg["connection"]
        self.to = cfg["timeouts"]
        self.m = None
        self.tel = Telemetry()
        self.observers = []
        self._last_hb_sent = 0.0
        self.target_system = 1
        self.target_component = 1
        self.lost = False
        self.lost_since = 0.0
        self._last_reconnect = 0.0
        self.counts = {"rx": 0, "tx_cmd": 0}
        self.blocked_until = 0.0              # TEST: symulowana awaria łącza (gniazdo zamknięte do tej chwili)

    # ------------------------------------------------------------------ połączenie
    def open(self):
        if time.monotonic() < self.blocked_until:
            raise LinkError("łącze zablokowane (test awarii łącza)")
        self.m = mavutil.mavlink_connection(self.c["url"], source_system=int(self.c["source_system"]),
                                            source_component=int(self.c["source_component"]), autoreconnect=True)
        log.info(f"Gniazdo MAVLink otwarte: {self.c['url']} (system {self.c['source_system']}, komponent "
                 f"{self.c['source_component']})")

    def close(self):
        if self.m is not None:
            try:
                self.m.close()
            except Exception:
                pass
            self.m = None

    def connect(self, timeout: float) -> None:
        """Czeka na HEARTBEAT autopilota (stałopłat, ArduPilot), ustala adres docelowy."""
        if self.m is None:
            self.open()
        t0 = time.monotonic()
        while time.monotonic() - t0 < timeout:
            self.heartbeat()
            msg = self.recv(0.5)
            if msg is not None and msg.get_type() == "HEARTBEAT" and msg.get_srcComponent() == 1 \
                    and msg.type != ML.MAV_TYPE_GCS and msg.autopilot == ML.MAV_AUTOPILOT_ARDUPILOTMEGA:
                self.target_system, self.target_component = msg.get_srcSystem(), msg.get_srcComponent()
                vt = ML.enums["MAV_TYPE"][msg.type].name
                log.info(f"HEARTBEAT autopilota: system {self.target_system}, komponent {self.target_component}, "
                         f"typ {vt}, autopilot ArduPilot, tryb {self.tel.mode} (po {time.monotonic() - t0:.1f} s)")
                if msg.type != ML.MAV_TYPE_FIXED_WING:
                    raise LinkError(f"Typ pojazdu {vt} - oczekiwano MAV_TYPE_FIXED_WING")
                return
        raise LinkError(f"Brak HEARTBEAT autopilota przez {timeout:.0f} s na {self.c['url']}")

    def simulate_outage(self, seconds: float):
        """TEST: zamknięcie gniazda i blokada ponownego otwarcia na `seconds` s (odłączenie kabla telemetrii)."""
        log.warning(f"TEST (wstrzyknięcie awarii): łącze programu przerwane na {seconds:.0f} s")
        self.blocked_until = time.monotonic() + seconds
        self.close()

    def heartbeat(self, force=False):
        if self.m is None:
            return
        now = time.monotonic()
        if force or now - self._last_hb_sent >= 1.0 / float(self.c["heartbeat_hz"]):
            self.m.mav.heartbeat_send(ML.MAV_TYPE_ONBOARD_CONTROLLER, ML.MAV_AUTOPILOT_INVALID, 0, 0, ML.MAV_STATE_ACTIVE)
            self._last_hb_sent = now

    def check_link(self) -> str:
        """'ok' | 'lost' (nowa utrata) | 'down' (trwa) | 'restored'. Przy utracie - okresowe ponowne łączenie."""
        now = time.monotonic()
        age = now - self.tel.last_hb_wall if self.tel.last_hb_wall else 0.0
        fs = self.cfg["failsafe"]
        if not self.lost and age > fs["link_timeout_s"]:
            self.lost, self.lost_since = True, now
            log.warning(f"UTRATA ŁĄCZA z autopilotem: brak HEARTBEAT od {age:.1f} s (próg {fs['link_timeout_s']} s). "
                        f"Misja w autopilocie jest kompletna - samolot kontynuuje ją sam; ponawiam połączenie co "
                        f"{fs['link_reconnect_period_s']} s")
            return "lost"
        if self.lost:
            if age <= fs["link_timeout_s"]:
                self.lost = False
                log.warning(f"Łącze odzyskane po {now - self.lost_since:.1f} s; odnawiam strumienie danych")
                self.request_streams()
                return "restored"
            if now - self._last_reconnect >= fs["link_reconnect_period_s"]:
                self._last_reconnect = now
                log.info(f"Ponowne łączenie ({now - self.lost_since:.0f} s bez łącza): zamknięcie i otwarcie gniazda")
                self.close()
                try:
                    self.open()
                except Exception as e:
                    log.warning(f"Nie udało się otworzyć gniazda: {e}")
            return "down"
        return "ok"

    # ------------------------------------------------------------------ odbiór
    def recv(self, timeout: float = 0.05):
        if self.m is None:
            time.sleep(timeout)
            return None
        try:
            msg = self.m.recv_match(blocking=True, timeout=timeout)
        except (OSError, ConnectionError) as e:
            log.error(f"Błąd odbioru MAVLink: {e!r}")
            return None
        if msg is None:
            return None
        t = msg.get_type()
        if t == "BAD_DATA":
            return None
        self.counts["rx"] += 1
        self._update(msg, t)
        for ob in self.observers:
            ob(msg, t)
        return msg

    def _update(self, msg, t):
        tel = self.tel
        if hasattr(msg, "time_boot_ms") and msg.get_srcSystem() == self.target_system:
            tel.t_boot_s = max(tel.t_boot_s, msg.time_boot_ms / 1000.0)
        if t == "HEARTBEAT":
            if msg.get_srcSystem() != self.target_system or msg.get_srcComponent() != 1:
                return
            tel.last_hb_wall = time.monotonic()
            tel.vehicle_type = msg.type
            mode = mavutil.mode_string_v10(msg)
            armed = bool(msg.base_mode & ML.MAV_MODE_FLAG_SAFETY_ARMED)
            if mode != tel.mode:
                log.info(f"TRYB: {tel.mode or '-'} -> {mode}")
                tel.mode = mode
            if armed != tel.armed:
                log.info(f"{'UZBROJONY' if armed else 'ROZBROJONY'} (HEARTBEAT) t={tel.t_boot_s:.1f}s")
                tel.armed = armed
        elif t == "GLOBAL_POSITION_INT":
            tel.lat, tel.lon = msg.lat / 1e7, msg.lon / 1e7
            tel.alt_msl, tel.alt_rel = msg.alt / 1000.0, msg.relative_alt / 1000.0
            tel.vn, tel.ve, tel.vd = msg.vx / 100.0, msg.vy / 100.0, msg.vz / 100.0
            if msg.hdg != 65535:
                tel.hdg = msg.hdg / 100.0
        elif t == "ATTITUDE":
            import math
            tel.roll, tel.pitch, tel.yaw = (math.degrees(msg.roll), math.degrees(msg.pitch), math.degrees(msg.yaw) % 360)
        elif t == "VFR_HUD":
            tel.airspeed, tel.groundspeed, tel.throttle, tel.climb = msg.airspeed, msg.groundspeed, msg.throttle, msg.climb
        elif t == "SYS_STATUS":
            tel.voltage = msg.voltage_battery / 1000.0 if msg.voltage_battery != 65535 else None
            tel.current = msg.current_battery / 100.0 if msg.current_battery >= 0 else None
            tel.battery_remaining = msg.battery_remaining
        elif t == "SERVO_OUTPUT_RAW":
            if getattr(msg, "port", 0) == 0:
                tel.servo = {i: getattr(msg, f"servo{i}_raw", 0) for i in range(1, 17)}
                tel.servo_t_us = msg.time_usec
        elif t == "MISSION_CURRENT":
            if msg.seq != tel.mission_seq:
                log.info(f"MISSION_CURRENT: {tel.mission_seq} -> {msg.seq}" +
                         (f" / {msg.total}" if getattr(msg, "total", 0) not in (0, 65535) else ""))
                tel.mission_seq = msg.seq
            tel.mission_total = getattr(msg, "total", 0)
        elif t == "MISSION_ITEM_REACHED":
            log.info(f"MISSION_ITEM_REACHED: {msg.seq} ({tel.state_str()})")
        elif t == "EXTENDED_SYS_STATE":
            if msg.landed_state != tel.landed_state:
                log.info(f"EXTENDED_SYS_STATE.landed_state: {LANDED_STATE.get(tel.landed_state)} -> "
                         f"{LANDED_STATE.get(msg.landed_state)}")
            tel.landed_state = msg.landed_state
        elif t == "GPS_RAW_INT":
            tel.gps_fix, tel.gps_sats = msg.fix_type, msg.satellites_visible
        elif t == "EKF_STATUS_REPORT":
            tel.ekf_flags = msg.flags
        elif t == "WIND":
            tel.wind_dir, tel.wind_speed = msg.direction % 360, msg.speed
        elif t == "HOME_POSITION":
            tel.home = (msg.latitude / 1e7, msg.longitude / 1e7, msg.altitude / 1000.0)
        elif t == "STATUSTEXT":
            sev = ML.enums["MAV_SEVERITY"][msg.severity].name.removeprefix("MAV_SEVERITY_")
            txt = msg.text
            tel.statustext.append((tel.t_boot_s, sev, txt))
            lvl = log.warning if msg.severity <= ML.MAV_SEVERITY_WARNING else log.info
            lvl(f"STATUSTEXT [{sev}]: {txt}")
        elif t == "COMMAND_ACK":
            name = ML.enums["MAV_CMD"].get(msg.command)
            log.debug(f"COMMAND_ACK {name.name if name else msg.command}: {RESULT_NAME.get(msg.result, msg.result)}")

    def pump(self, duration: float):
        t0 = time.monotonic()
        while time.monotonic() - t0 < duration:
            self.heartbeat()
            self.recv(min(0.05, max(0.0, duration - (time.monotonic() - t0))))

    def wait_msg(self, types, timeout: float, cond=None):
        types = {types} if isinstance(types, str) else set(types)
        t0 = time.monotonic()
        while time.monotonic() - t0 < timeout:
            self.heartbeat()
            msg = self.recv(0.05)
            if msg is not None and msg.get_type() in types and (cond is None or cond(msg)):
                return msg
        return None

    def _need_link(self, what: str):
        if self.m is None or self.lost:
            raise LinkError(f"brak łącza z autopilotem - {what} niemożliwe")

    # ------------------------------------------------------------------ komendy
    def command(self, cmd: int, params=(0, 0, 0, 0, 0, 0, 0), what: str = "", timeout=None, retries=None,
                quiet=False) -> int:
        """COMMAND_LONG z oczekiwaniem na COMMAND_ACK i ponowieniem (pole confirmation rośnie)."""
        self._need_link("komenda")
        timeout = timeout or self.to["command_ack_s"]
        retries = retries if retries is not None else self.to["command_retries"]
        name = ML.enums["MAV_CMD"][cmd].name if cmd in ML.enums["MAV_CMD"] else str(cmd)
        p = list(params) + [0] * (7 - len(params))
        for conf in range(retries + 1):
            self.counts["tx_cmd"] += 1
            (log.debug if quiet else log.info)(f"-> COMMAND_LONG {name} {[round(float(x), 4) for x in p]}"
                                               f"{' (' + what + ')' if what else ''}{' ponowienie ' + str(conf) if conf else ''}")
            self.m.mav.command_long_send(self.target_system, self.target_component, cmd, conf, *p)
            ack = self.wait_msg("COMMAND_ACK", timeout, lambda mm: mm.command == cmd)
            if ack is None:
                log.warning(f"Brak COMMAND_ACK dla {name} w {timeout} s (próba {conf + 1}/{retries + 1})")
                continue
            res = RESULT_NAME.get(ack.result, ack.result)
            if ack.result == ML.MAV_RESULT_IN_PROGRESS:
                ack = self.wait_msg("COMMAND_ACK", timeout * 3, lambda mm: mm.command == cmd and mm.result != ML.MAV_RESULT_IN_PROGRESS)
                if ack is None:
                    continue
                res = RESULT_NAME.get(ack.result, ack.result)
            if ack.result == ML.MAV_RESULT_ACCEPTED:
                (log.debug if quiet else log.info)(f"<- COMMAND_ACK {name}: ACCEPTED")
            else:
                log.warning(f"<- COMMAND_ACK {name}: {res} (komenda odrzucona{', ' + what if what else ''})")
                if ack.result in (ML.MAV_RESULT_TEMPORARILY_REJECTED,) and conf < retries:
                    time.sleep(0.5)
                    continue
            return ack.result
        log.error(f"Komenda {name} bez potwierdzenia po {retries + 1} próbach")
        return -1

    def set_message_interval(self, name: str, hz: float) -> int:
        mid = getattr(ML, f"MAVLINK_MSG_ID_{name}")
        us = int(1e6 / hz) if hz > 0 else -1
        return self.command(ML.MAV_CMD_SET_MESSAGE_INTERVAL, (mid, us), f"{name} {hz} Hz", quiet=True)

    def request_streams(self):
        res = {}
        for name, hz in self.cfg["streams"].items():
            res[name] = RESULT_NAME.get(self.set_message_interval(name, float(hz)), "NO_ACK")
        bad = {k: v for k, v in res.items() if v != "ACCEPTED"}
        log.info(f"Strumienie danych (SET_MESSAGE_INTERVAL): {len(res) - len(bad)}/{len(res)} przyjęte"
                 + (f"; ODRZUCONE: {bad}" if bad else "") + f" - {dict(self.cfg['streams'])} Hz")
        return res

    def request_message(self, name: str) -> int:
        return self.command(ML.MAV_CMD_REQUEST_MESSAGE, (getattr(ML, f"MAVLINK_MSG_ID_{name}"),), name, quiet=True)

    def set_mode(self, mode: str) -> bool:
        mapping = mavutil.mode_mapping_bynumber(ML.MAV_TYPE_FIXED_WING)
        num = {v: k for k, v in mapping.items()}[mode]
        r = self.command(ML.MAV_CMD_DO_SET_MODE, (ML.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, num), f"tryb {mode}")
        if r != ML.MAV_RESULT_ACCEPTED:
            return False
        ok = self.wait_msg("HEARTBEAT", 3.0, lambda mm: mm.get_srcSystem() == self.target_system and
                           mm.get_srcComponent() == 1 and mm.custom_mode == num) is not None
        if not ok:
            log.warning(f"Tryb {mode} potwierdzony ACK, ale HEARTBEAT nie pokazuje zmiany")
        return ok

    def arm(self, arm=True) -> bool:
        r = self.command(ML.MAV_CMD_COMPONENT_ARM_DISARM, (1 if arm else 0,), "uzbrojenie" if arm else "rozbrojenie")
        if r != ML.MAV_RESULT_ACCEPTED:
            return False
        ok = self.wait_msg("HEARTBEAT", 3.0, lambda mm: mm.get_srcSystem() == self.target_system and
                           mm.get_srcComponent() == 1 and bool(mm.base_mode & ML.MAV_MODE_FLAG_SAFETY_ARMED) == arm)
        return ok is not None

    # ------------------------------------------------------------------ parametry
    def param_get(self, name: str):
        self._need_link("odczyt parametru")
        for k in range(int(self.to["param_retries"]) + 1):
            self.m.mav.param_request_read_send(self.target_system, self.target_component, name.encode(), -1)
            msg = self.wait_msg("PARAM_VALUE", self.to["param_s"], lambda mm: mm.param_id == name)
            if msg is not None:
                return float(msg.param_value)
        log.warning(f"Brak PARAM_VALUE dla {name}")
        return None

    def param_set(self, name: str, value: float) -> bool:
        self._need_link("zapis parametru")
        for k in range(int(self.to["param_retries"]) + 1):
            log.info(f"-> PARAM_SET {name} = {value}")
            self.m.mav.param_set_send(self.target_system, self.target_component, name.encode(), float(value),
                                      ML.MAV_PARAM_TYPE_REAL32)
            msg = self.wait_msg("PARAM_VALUE", self.to["param_s"], lambda mm: mm.param_id == name)
            if msg is not None and abs(msg.param_value - value) < 1e-3 * max(1.0, abs(value)):
                log.info(f"<- PARAM_VALUE {name} = {msg.param_value:g} (potwierdzone)")
                return True
        log.error(f"Nie udało się ustawić {name} = {value}")
        return False

    # ------------------------------------------------------------------ misja
    @staticmethod
    def _item_msg(seq: int, it: Item, ts, tc):
        loc = it.is_nav or it.command == DO_LAND_START or seq == 0
        return ML.MAVLink_mission_item_int_message(
            ts, tc, seq, it.frame, it.command, 0, it.autocontinue, float(it.p1), float(it.p2), float(it.p3),
            float(it.p4), int(round(it.lat * 1e7)) if loc else 0, int(round(it.lon * 1e7)) if loc else 0,
            float(it.alt) if loc else 0.0, ML.MAV_MISSION_TYPE_MISSION)

    def upload_mission(self, items: list, label: str = "") -> bool:
        self._need_link("upload misji")
        n = len(items)
        retries = int(self.to["upload_retries"])
        for attempt in range(retries + 1):
            t0 = time.monotonic()
            log.info(f"-> MISSION_COUNT {n} {label} (próba {attempt + 1}/{retries + 1})")
            self.m.mav.mission_count_send(self.target_system, self.target_component, n, ML.MAV_MISSION_TYPE_MISSION)
            sent, last = set(), time.monotonic()
            while True:
                self.heartbeat()
                msg = self.recv(0.05)
                if msg is None:
                    if time.monotonic() - last > self.to["upload_item_s"]:
                        log.warning(f"Upload: brak MISSION_REQUEST od {self.to['upload_item_s']} s "
                                    f"(wysłano {len(sent)}/{n}) - ponawiam cały upload")
                        break
                    continue
                t = msg.get_type()
                if t in ("MISSION_REQUEST_INT", "MISSION_REQUEST") and getattr(msg, "mission_type", 0) == 0:
                    seq = msg.seq
                    if seq >= n:
                        log.error(f"Upload: żądanie elementu {seq} >= {n}")
                        continue
                    self.m.mav.send(self._item_msg(seq, items[seq], self.target_system, self.target_component))
                    if seq in sent:
                        log.debug(f"Upload: ponowne żądanie elementu {seq}")
                    sent.add(seq)
                    last = time.monotonic()
                    log.debug(f"   MISSION_ITEM_INT {seq} {CMD_NAME.get(items[seq].command, items[seq].command)} "
                              f"{items[seq].lat:.7f} {items[seq].lon:.7f} {items[seq].alt:.2f}")
                elif t == "MISSION_ACK" and getattr(msg, "mission_type", 0) == 0:
                    res = MISSION_RESULT_NAME.get(msg.type, msg.type)
                    if msg.type == ML.MAV_MISSION_ACCEPTED and len(sent) == n:
                        log.info(f"<- MISSION_ACK ACCEPTED: wgrano {n} elementów {label} w {time.monotonic() - t0:.2f} s")
                        return True
                    log.warning(f"<- MISSION_ACK {res} po {len(sent)}/{n} elementach - ponawiam")
                    break
        log.error(f"Upload misji {label} nieudany po {retries + 1} próbach")
        return False

    def download_mission(self) -> list | None:
        self._need_link("odczyt misji")
        for attempt in range(int(self.to["upload_retries"]) + 1):
            self.m.mav.mission_request_list_send(self.target_system, self.target_component, ML.MAV_MISSION_TYPE_MISSION)
            cnt = self.wait_msg("MISSION_COUNT", self.to["download_item_s"],
                                lambda mm: getattr(mm, "mission_type", 0) == 0)
            if cnt is None:
                log.warning("Pobieranie misji: brak MISSION_COUNT - ponawiam")
                continue
            out = []
            ok = True
            for seq in range(cnt.count):
                got = None
                for _ in range(3):
                    self.m.mav.mission_request_int_send(self.target_system, self.target_component, seq,
                                                        ML.MAV_MISSION_TYPE_MISSION)
                    got = self.wait_msg("MISSION_ITEM_INT", self.to["download_item_s"], lambda mm, s=seq: mm.seq == s)
                    if got is not None:
                        break
                if got is None:
                    log.warning(f"Pobieranie misji: brak elementu {seq}")
                    ok = False
                    break
                out.append(got)
            if ok:
                self.m.mav.mission_ack_send(self.target_system, self.target_component, ML.MAV_MISSION_ACCEPTED,
                                            ML.MAV_MISSION_TYPE_MISSION)
                log.info(f"Pobrano misję z autopilota: {len(out)} elementów")
                return out
        log.error("Nie udało się pobrać misji z autopilota")
        return None

    @staticmethod
    def compare_mission(items: list, got: list, tol_alt=0.02) -> list[str]:
        """Porównanie misji wgranej z planem. Element 0 (home) autopilot zastępuje własnym - pomijany."""
        diffs = []
        if len(got) != len(items):
            return [f"liczba elementów: autopilot {len(got)}, plan {len(items)}"]
        for seq in range(1, len(items)):
            it, g = items[seq], got[seq]
            if g.command != it.command:
                diffs.append(f"{seq}: komenda {g.command} != {it.command}")
                continue
            if it.command in NAV_CMDS or it.command == DO_LAND_START:
                if it.command != 22:          # NAV_TAKEOFF: pozycję ArduPlane ignoruje (bieżące położenie)
                    if abs(g.x - round(it.lat * 1e7)) > 1 or abs(g.y - round(it.lon * 1e7)) > 1:
                        diffs.append(f"{seq}: pozycja {g.x / 1e7:.7f},{g.y / 1e7:.7f} != {it.lat:.7f},{it.lon:.7f}")
                if abs(g.z - it.alt) > tol_alt:
                    diffs.append(f"{seq}: wysokość {g.z:.2f} != {it.alt:.2f}")
                if g.frame != it.frame:
                    diffs.append(f"{seq}: ramka {g.frame} != {it.frame}")
            for k in CHECK_PARAMS.get(it.command, ()):
                a, b = getattr(g, f"param{k}"), getattr(it, f"p{k}")
                if abs(a - b) > 0.01:
                    diffs.append(f"{seq}: {CMD_NAME.get(it.command)} param{k} {a:g} != {b:g}")
        return diffs

    def upload_verified(self, items: list, label: str) -> bool:
        if not self.upload_mission(items, label):
            return False
        got = self.download_mission()
        if got is None:
            return False
        diffs = self.compare_mission(items, got)
        if diffs:
            log.error(f"Misja {label} w autopilocie RÓŻNI SIĘ od planu ({len(diffs)} różnic): " + "; ".join(diffs[:10]))
            return False
        log.info(f"Weryfikacja misji {label}: odczyt z autopilota zgodny z planem ({len(items)} elementów, "
                 f"pozycje +-1e-7 deg, wysokości +-0.02 m, parametry komend)")
        return True
