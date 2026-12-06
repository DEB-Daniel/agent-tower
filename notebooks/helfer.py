"""Kleine Helfer für die Notebooks: Farben anzeigen und Aufgaben prüfen."""
from __future__ import annotations

import sys
from pathlib import Path

# Damit "import agent_light" aus dem Ordner notebooks/ heraus funktioniert
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bridge"))

from agent_light.states import LOOKS  # noqa: E402


def zeige(states: list[str]) -> None:
    """Zeigt Zustände als farbige Punkte (im Notebook) oder als Text."""
    try:
        from IPython.display import HTML, display
        dots = "".join(
            f'<span style="display:inline-flex;align-items:center;gap:6px;margin:4px 12px 4px 0">'
            f'<span style="width:18px;height:18px;border-radius:50%;background:{LOOKS[s].color};'
            f'opacity:{max(.25, LOOKS[s].brightness)}"></span>{s}</span>' for s in states)
        display(HTML(dots))
    except ImportError:
        print(", ".join(states))


def pruefe(name: str, bedingung: bool, tipp: str = "") -> None:
    if bedingung:
        print(f"✓ {name}")
    else:
        raise AssertionError(f"✗ {name}. {tipp}")


def kurve(fn, titel: str = "", farbe: str = "#8B2BE2", schritte: int = 200) -> None:
    """Zeichnet fn(p) für p von 0 bis 1 (eine Periode) als kleines Diagramm."""
    w, h = 420, 120
    werte = [max(0.0, min(1.0, float(fn(i / schritte)))) for i in range(schritte + 1)]
    pts = " ".join(f"{8 + i * (w - 16) / schritte:.1f},{h - 8 - v * (h - 16):.1f}" for i, v in enumerate(werte))
    svg = (f'<svg width="{w}" height="{h}" style="background:#111;border-radius:8px">'
           f'<line x1="8" y1="{h - 8}" x2="{w - 8}" y2="{h - 8}" stroke="#444"/>'
           f'<polyline points="{pts}" fill="none" stroke="{farbe}" stroke-width="2.5"/>'
           f'<text x="10" y="16" fill="#aaa" font-size="12" font-family="monospace">{titel}</text></svg>')
    try:
        from IPython.display import HTML, display
        display(HTML(svg))
    except ImportError:
        print(titel, " ".join(f"{v:.2f}" for v in werte[::20]))


def vorschau(fn, farbe: str = "#8B2BE2", periode_ms: int = 1500, schritte: int = 40) -> None:
    """Zeigt eine leuchtende LED, die fn(p) als Animation abspielt (CSS, läuft ohne Python weiter)."""
    import uuid
    name = "a" + uuid.uuid4().hex[:8]
    frames = " ".join(
        f"{100 * i / schritte:.1f}% {{opacity:{max(0.03, min(1.0, float(fn(i / schritte)))):.3f}}}"
        for i in range(schritte + 1))
    html = (f"<style>@keyframes {name} {{{frames}}}</style>"
            f'<div style="background:#111;padding:18px;border-radius:8px;display:inline-block">'
            f'<div style="width:56px;height:56px;border-radius:50%;background:{farbe};'
            f'box-shadow:0 0 28px {farbe};animation:{name} {periode_ms}ms linear infinite"></div></div>')
    try:
        from IPython.display import HTML, display
        display(HTML(html))
    except ImportError:
        pass
