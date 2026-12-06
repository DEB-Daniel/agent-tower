"""Wird von Gemini CLI bei jedem Hook gestartet und meldet das Ereignis an die Bridge.

Nur Standardbibliothek und sehr kurz, weil es bei jedem Werkzeugaufruf läuft.
Es darf Gemini nie aufhalten: Läuft die Bridge nicht, passiert einfach nichts.
Auf stdout muss JSON stehen, darum am Ende "{}" (= keine Entscheidung, weitermachen).
"""
import os
import sys
import urllib.request

URL = os.environ.get("AGENT_LIGHT_GEMINI_URL", "http://localhost:8787/hooks/gemini")


def main() -> None:
    try:
        data = sys.stdin.buffer.read()
        req = urllib.request.Request(URL, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=1).close()
    except Exception:  # noqa: BLE001  Bridge aus, Netz weg: egal, Gemini soll weiterarbeiten
        pass
    sys.stdout.write("{}")


if __name__ == "__main__":
    main()
