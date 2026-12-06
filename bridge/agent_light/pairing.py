"""Geräte koppeln, ohne ein Token abzutippen.

Ein ESP, der im Browser geflasht wurde, kennt das Token der Bridge nicht. Er erzeugt
beim ersten Start einen zufälligen Schlüssel und meldet sich damit. Die Bridge merkt
sich unbekannte Geräte als "wartend". Du klickst im Simulator auf "Erlauben", ab dann
kommt dieses Gerät (mit genau diesem Schlüssel) immer rein. Wie Bluetooth-Koppeln.

Gespeichert wird nur ein Hash des Schlüssels.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from pathlib import Path


def _h(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


class Pairing:
    def __init__(self, path: str | None = None, clock=time.time):
        self.path = Path(path) if path else None
        self.clock = clock
        self.paired: dict[str, str] = {}      # Gerät -> Hash des Schlüssels
        self.pending: dict[str, dict] = {}    # Gerät -> {hash, ip, seit}
        if self.path and self.path.exists():
            self.paired = json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        if self.path:
            self.path.write_text(json.dumps(self.paired, indent=2), encoding="utf-8")

    def check(self, device: str, key: str, ip: str = "") -> bool:
        """True, wenn das Gerät gekoppelt ist. Sonst wird es als wartend vorgemerkt."""
        if not device or len(key) < 16 or len(device) > 40:
            return False
        known = self.paired.get(device)
        if known is not None:
            return hmac.compare_digest(known, _h(key))
        # alte Anfragen (älter als 10 min) vergessen
        for d in [d for d, p in self.pending.items() if self.clock() - p["since"] > 600]:
            del self.pending[d]
        if device not in self.pending and len(self.pending) >= 5:
            return False  # nicht beliebig viele Anfragen sammeln
        self.pending[device] = {"hash": _h(key), "ip": ip, "since": self.clock()}
        return False

    def allow(self, device: str) -> bool:
        p = self.pending.pop(device, None)
        if not p:
            return False
        self.paired[device] = p["hash"]
        self._save()
        return True

    def forget(self, device: str) -> None:
        self.paired.pop(device, None)
        self.pending.pop(device, None)
        self._save()

    def overview(self) -> dict:
        return {"paired": sorted(self.paired),
                "pending": [{"device": d, "ip": p["ip"]} for d, p in self.pending.items()]}
