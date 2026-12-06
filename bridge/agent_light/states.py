"""Lichtsprache: jeder Zustand hat Priorität, Farbe, Animation und Lebensdauer.

Gestaltungsregeln (Fach Nutzerverhalten):
- Lila ist exklusiv für "Agent braucht dich" bzw. "Agent arbeitet".
- Bewegung = läuft, ruhiges Licht = Ergebnis, Blinken nur bei Handlungsbedarf.
- Muster unterscheiden sich nicht nur in der Farbe (Rot-Grün-Schwäche).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Look:
    priority: int
    color: str
    anim: str
    period_ms: int
    brightness: float
    ttl_s: float | None  # None = bleibt bis zum nächsten Event / Quittieren
    kind: str            # "agent" oder "ci"
    sound: str = "none"
    critical: bool = False  # bleibt im Fokus-Modus sichtbar


LILA = "#8B2BE2"

LOOKS: dict[str, Look] = {
    "agent_waiting": Look(100, LILA, "breathe", 1500, 0.9, None, "agent", "chirp", True),
    "ci_failed":     Look(90, "#FF1E1E", "double_flash", 3000, 0.9, None, "ci", "alarm", True),
    "agent_error":   Look(85, "#E0218A", "blink", 1000, 0.8, 600, "agent", "none", True),
    "ci_flaky":      Look(80, "#FF7A00", "breathe", 2500, 0.7, None, "ci"),  # bleibt, bis der nächste Build kommt
    "ci_running":    Look(60, "#FFB000", "chase", 1600, 0.6, 3600, "ci"),
    "agent_working": Look(50, LILA, "chase", 2000, 0.25, 900, "agent"),
    "agent_done":    Look(40, "#00E676", "flash_then_dim", 2000, 0.8, 8, "agent"),
    "ci_passed":     Look(40, "#00E676", "flash_then_dim", 2000, 0.8, 20, "ci"),
    "idle":          Look(0, "#2F6FD6", "solid", 1000, 0.05, None, "none"),
    "offline":       Look(-1, "#FFFFFF", "blink", 5000, 0.3, None, "none"),
}


def light_dict(state: str) -> dict:
    lk = LOOKS[state]
    return {"state": state, "color": lk.color, "anim": lk.anim,
            "period_ms": lk.period_ms, "brightness": lk.brightness}
