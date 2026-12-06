"""Licht ohne eigenen ESP: vorhandene smarte Lampen ansteuern.

- WLED: freie Firmware für LED-Streifen und -Ringe (läuft selbst auf einem ESP). Viele Maker
  haben so etwas schon am Schreibtisch. JSON-API im WLAN, kein Konto, kein Schlüssel.
  https://kno.wled.ge/interfaces/json-api/
- Philips Hue: lokale API der Hue Bridge. Einmal koppeln mit
  `python -m agent_light.sinks_lamps hue <IP der Hue Bridge>` (vorher den Knopf auf der Bridge drücken).

Lampen bekommen nur Farbe, Helligkeit und eine grobe Animation (an, blinken, atmen),
und nur dann, wenn sich der Zustand ändert. Echo Dot & Co. gehen nicht: Amazon gibt
den Leuchtring nicht für eigene Programme frei.

Einstellungen in .env:
  AGENT_LIGHT_WLED=192.168.1.50            (mehrere mit Komma)
  AGENT_LIGHT_HUE_BRIDGE=192.168.1.20
  AGENT_LIGHT_HUE_USER=<Schlüssel aus dem Koppeln>
  AGENT_LIGHT_HUE_LIGHTS=1,3               (Nummern zeigt das Koppeln an)
  AGENT_LIGHT_LAMP_IDLE=off                (Ruhezustand: off = Lampe aus, dim = schwach blau;
                                            Standard: Hue aus, WLED schwach)
"""
from __future__ import annotations

import asyncio
import colorsys
import logging
import os
import sys

import httpx

log_ = logging.getLogger("agent_light.lamps")

# Unsere Animationen -> WLED-Effekte (0 = Solid, 1 = Blink, 2 = Breathe)
WLED_FX = {"solid": 0, "flash_then_dim": 0, "blink": 1, "double_flash": 1, "breathe": 2, "chase": 2}
# Agent arbeitet = ruhig lila, Agent wartet = lila atmen. Sonst sähen beide auf WLED gleich aus.
WLED_FX_STATE = {"agent_working": 0}
OFF = {"on": False}


def idle_off(light: dict, mode: str) -> bool:
    return light.get("state") == "idle" and mode == "off"


def rgb(hex_color: str) -> tuple[int, int, int]:
    v = int(hex_color.lstrip("#"), 16)
    return (v >> 16) & 255, (v >> 8) & 255, v & 255


def wled_state(light: dict) -> dict:
    fx = WLED_FX_STATE.get(light.get("state"), WLED_FX.get(light.get("anim", "solid"), 0))
    speed = max(0, min(255, 255 - int(light.get("period_ms", 1000)) // 20))  # langsamere Periode = kleiner
    return {"on": True, "bri": max(1, round(255 * light.get("brightness", 1))),
            "seg": [{"id": 0, "col": [list(rgb(light["color"]))], "fx": fx, "sx": speed}]}


def hue_state(light: dict) -> dict:
    r, g, b = (c / 255 for c in rgb(light["color"]))
    h, s, _ = colorsys.rgb_to_hsv(r, g, b)
    st = {"on": True, "hue": round(h * 65535), "sat": round(s * 254),
          "bri": max(1, round(254 * light.get("brightness", 1))), "transitiontime": 4}
    anim = light.get("anim")
    if anim in ("breathe", "blink", "double_flash"):
        st["alert"] = "lselect"  # Hue kann nur "15 s pulsieren", das reicht als "schau her"
    else:
        st["alert"] = "none"
    return st


class LampError(Exception):
    """Fehler ohne URL, damit der Hue-Schlüssel nicht im Log landet."""


async def _send(c: httpx.AsyncClient, method: str, url: str, body: dict) -> None:
    try:
        r = await c.request(method, url, json=body)
    except httpx.HTTPError as e:
        raise LampError(type(e).__name__) from None
    if r.status_code >= 400:
        raise LampError(f"HTTP {r.status_code}")
    try:
        ans = r.json()
    except ValueError:
        return
    # Hue meldet Fehler mit HTTP 200 und [{"error": {...}}]
    errs = [x["error"] for x in ans if isinstance(x, dict) and "error" in x] if isinstance(ans, list) else []
    if errs:
        raise LampError(errs[0].get("description", "Fehler"))


class WLED:
    idle = "dim"  # LED-Streifen am Schreibtisch: schwaches Blau ist okay

    def __init__(self, host: str):
        self.url = f"http://{host}/json/state"

    async def show(self, c: httpx.AsyncClient, light: dict, idle: str | None = None) -> None:
        body = OFF if idle_off(light, idle or self.idle) else wled_state(light)
        await _send(c, "POST", self.url, body)


class Hue:
    idle = "off"  # Zimmerlampe: in Ruhe nicht dauerhaft blau anlassen

    def __init__(self, bridge: str, user: str, lights: list[str]):
        self.base = f"http://{bridge}/api/{user}/lights"
        self.lights = lights

    async def show(self, c: httpx.AsyncClient, light: dict, idle: str | None = None) -> None:
        st = OFF if idle_off(light, idle or self.idle) else hue_state(light)
        for lid in self.lights:
            await _send(c, "PUT", f"{self.base}/{lid}/state", st)


class Lamps:
    """Schickt den Zustand an alle Lampen, nur bei Änderung und ohne die Bridge aufzuhalten."""

    def __init__(self, outputs: list, transport: httpx.AsyncBaseTransport | None = None, idle: str | None = None):
        self.outputs = outputs
        self.transport = transport
        self.idle = idle  # None = Standard je Lampe
        self._last: dict[int, str] = {}
        self._warned: set[str] = set()
        self._lock = asyncio.Lock()  # der Reihe nach, damit nie ein älterer Zustand zuletzt ankommt

    def __bool__(self) -> bool:
        return bool(self.outputs)

    async def update(self, light: dict) -> None:
        key = f"{light.get('state')}|{light.get('color')}|{light.get('anim')}"
        async with self._lock:
            todo = [o for o in self.outputs if self._last.get(id(o)) != key]
            if not todo:
                return
            async with httpx.AsyncClient(timeout=2, transport=self.transport) as c:
                res = await asyncio.gather(*(o.show(c, light, self.idle) for o in todo), return_exceptions=True)
            for o, r in zip(todo, res, strict=True):
                name = type(o).__name__
                if isinstance(r, Exception):
                    self._last.pop(id(o), None)  # beim nächsten Mal nochmal versuchen
                    if name not in self._warned:
                        self._warned.add(name)
                        log_.warning("%s nicht erreichbar: %s", name, r)
                else:
                    self._last[id(o)] = key
                    if name in self._warned:
                        self._warned.discard(name)
                        log_.info("%s wieder erreichbar", name)


def from_env() -> Lamps:
    outs: list = [WLED(h.strip()) for h in os.environ.get("AGENT_LIGHT_WLED", "").split(",") if h.strip()]
    bridge, user = os.environ.get("AGENT_LIGHT_HUE_BRIDGE", ""), os.environ.get("AGENT_LIGHT_HUE_USER", "")
    lights = [x.strip() for x in os.environ.get("AGENT_LIGHT_HUE_LIGHTS", "").split(",") if x.strip()]
    if bridge and user and lights:
        outs.append(Hue(bridge, user, lights))
    idle = os.environ.get("AGENT_LIGHT_LAMP_IDLE", "").strip().lower() or None
    return Lamps(outs, idle=idle if idle in ("off", "dim") else None)


def pair_hue(bridge: str, transport: httpx.BaseTransport | None = None) -> str:
    """Neuen Hue-Schlüssel holen. Vorher den runden Knopf auf der Hue Bridge drücken."""
    with httpx.Client(timeout=5, transport=transport) as c:
        r = c.post(f"http://{bridge}/api", json={"devicetype": "agent_light#pc"})
    r.raise_for_status()
    ans = r.json()[0]
    if "error" in ans:
        raise RuntimeError(ans["error"].get("description", "unbekannter Fehler"))
    return ans["success"]["username"]


def hue_lights(bridge: str, user: str, transport: httpx.BaseTransport | None = None) -> dict[str, str]:
    """Nummer -> Name aller Lampen. Die Hue-App zeigt die Nummern nicht an."""
    with httpx.Client(timeout=5, transport=transport) as c:
        r = c.get(f"http://{bridge}/api/{user}/lights")
    r.raise_for_status()
    ans = r.json()
    return {k: v.get("name", "?") for k, v in ans.items()} if isinstance(ans, dict) else {}


def main(argv: list[str] | None = None) -> None:
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 2 or a[0] != "hue":
        raise SystemExit("Aufruf: python -m agent_light.sinks_lamps hue <IP der Hue Bridge>")
    try:
        user = pair_hue(a[1])
    except Exception as e:
        raise SystemExit(f"Koppeln fehlgeschlagen: {e}. Knopf auf der Hue Bridge gedrückt? Dann innerhalb "
                         "von 30 s nochmal.") from e
    try:
        lights = hue_lights(a[1], user)
    except Exception:
        lights = {}
    print("Gekoppelt. Deine Lampen:")
    for k, name in lights.items():
        print(f"  {k}: {name}")
    first = next(iter(lights), "1")
    print(f"In bridge/.env eintragen (Lampen-Nummern mit Komma) und die Bridge neu starten:\n"
          f"  AGENT_LIGHT_HUE_BRIDGE={a[1]}\n  AGENT_LIGHT_HUE_USER={user}\n  AGENT_LIGHT_HUE_LIGHTS={first}")


if __name__ == "__main__":
    main()
