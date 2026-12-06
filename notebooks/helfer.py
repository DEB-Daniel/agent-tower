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
