"""Failsafe programu (karta rozdz. 4): niski poziom baterii, utrata łącza, brak zwolnienia ładunku.

Bateria - dwie warstwy:
  1. autopilot: BATT_LOW_VOLT / BATT_LOW_TIMER / BATT_FS_LOW_ACT=2 (Land => skok do DO_LAND_START),
  2. program: SYS_STATUS.voltage_battery < failsafe.battery_low_volt nieprzerwanie przez battery_debounce_s
     (czas autopilota) => MAV_CMD_DO_LAND_START (ArduPlane: skok do najbliższej sekwencji lądowania + AUTO);
     gdy odrzucone => tryb RTL (RTL_AUTOLAND=2 => też sekwencja lądowania).
Próg programu jest wyższy niż próg autopilota, więc program reaguje pierwszy; autopilot jest zabezpieczeniem,
gdy program nie działa.
"""
from __future__ import annotations

from .e1 import get_logger

log = get_logger("failsafe")


class BatteryMonitor:
    def __init__(self, cfg: dict, enabled: bool = True):
        fs = cfg["failsafe"]
        self.thr = float(fs["battery_low_volt"])
        self.debounce = float(fs["battery_debounce_s"])
        self.enabled = enabled
        self.below_since = None
        self.triggered = False
        self.min_v = None

    def update(self, t_boot: float, voltage: float | None) -> bool:
        """True dokładnie raz - w chwili decyzji failsafe."""
        if voltage is None or voltage <= 0.1:
            return False
        self.min_v = voltage if self.min_v is None else min(self.min_v, voltage)
        if not self.enabled or self.triggered:
            return False
        if voltage < self.thr:
            if self.below_since is None:
                self.below_since = t_boot
                log.warning(f"Napięcie baterii {voltage:.2f} V < próg programu {self.thr} V - obserwacja "
                            f"{self.debounce} s przed decyzją")
            elif t_boot - self.below_since >= self.debounce:
                self.triggered = True
                log.error(f"FAILSAFE BATERIA: {voltage:.2f} V < {self.thr} V przez {t_boot - self.below_since:.1f} s "
                          f"(t={t_boot:.1f} s) - DECYZJA: przerwanie misji, powrót nad pas i lądowanie (karta 4.2)")
                return True
        elif self.below_since is not None:
            log.info(f"Napięcie wróciło powyżej progu ({voltage:.2f} V) - bez failsafe")
            self.below_since = None
        return False
