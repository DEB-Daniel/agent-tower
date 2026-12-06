"""Übersetzt Codex-CLI-Hook-Events in Agent-Zustände.

Codex kennt (Stand Dez. 2026) wie Gemini nur Befehls-Hooks: Es startet ein Programm
und gibt ihm das Ereignis als JSON auf stdin. Dafür nutzen wir dasselbe Relay wie bei
Gemini (gemini_relay.py), es leitet an POST /hooks/codex weiter. Die Felder heißen wie
bei Claude (hook_event_name, session_id, cwd), auch die meisten Ereignisse.
Doku: https://developers.openai.com/codex/hooks
"""
from __future__ import annotations

# Hook-Event -> neuer Zustand (None = Agent aus der Liste entfernen)
MAP: dict[str, str | None] = {
    "SessionStart": "agent_working",
    "UserPromptSubmit": "agent_working",
    "PreToolUse": "agent_working",
    "PostToolUse": "agent_working",
    "SubagentStart": "agent_working",
    "SubagentStop": "agent_working",     # Hilfsagent fertig, der Hauptagent macht weiter
    "PermissionRequest": "agent_waiting",  # Codex fragt gleich um Erlaubnis
    "Stop": "agent_done",
    "Interrupt": "agent_done",           # du hast mit Esc abgebrochen: Codex wartet auf dich
    "SessionEnd": None,
}
# PreModelRequest, PostModelRequest, PreCompact usw. kommen oft und ändern nichts am Licht: nicht abonniert.

EVENTS = list(MAP)


def to_state(payload: dict) -> tuple[str | None, bool]:
    """Gibt (zustand, bekannt) zurück. bekannt=False -> Event ignorieren."""
    ev = payload.get("hook_event_name", "")
    if ev in MAP:
        return MAP[ev], True
    return None, False
