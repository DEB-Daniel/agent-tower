"""Übersetzt Claude-Code-Hook-Events in Agent-Zustände.

Claude Code schickt bei jedem Hook ein JSON mit u.a. `hook_event_name`,
`session_id` und `cwd`. Wir tragen in den Hook-Einstellungen einen HTTP-Hook
ein, der dieses JSON an POST /hooks/claude schickt (examples/claude-settings.json).
"""
from __future__ import annotations

import os

# Hook-Event -> neuer Zustand (None = Agent aus der Liste entfernen)
MAP: dict[str, str | None] = {
    "SessionStart": "agent_working",
    "UserPromptSubmit": "agent_working",
    "PreToolUse": "agent_working",
    "PostToolUse": "agent_working",
    "PostToolUseFailure": "agent_working",
    "SubagentStart": "agent_working",
    "PostToolBatch": "agent_working",
    "PermissionDenied": "agent_working",
    "PermissionRequest": "agent_waiting",
    "Elicitation": "agent_waiting",
    "ElicitationResult": "agent_working",
    "Stop": "agent_done",
    "StopFailure": "agent_error",
    "SessionEnd": None,
}

WAITING_NOTIFICATIONS = {"permission_prompt", "idle_prompt", "elicitation_dialog",
                         "elicitation_url_dialog", "agent_needs_input"}


def source_id(payload: dict, tool: str = "claude") -> str:
    sid = str(payload.get("session_id") or "default")
    return f"agent:{tool}:{sid[:8]}"


def label(payload: dict) -> str:
    cwd = payload.get("cwd") or ""
    return os.path.basename(cwd.rstrip("/\\")) if cwd else ""


def to_state(payload: dict) -> tuple[str | None, bool]:
    """Gibt (zustand, bekannt) zurück. bekannt=False -> Event ignorieren."""
    ev = payload.get("hook_event_name", "")
    if ev == "Notification":
        ntype = payload.get("notification_type", "")
        msg = str(payload.get("message", "")).lower()
        if ntype in WAITING_NOTIFICATIONS or "permission" in msg or "waiting for your input" in msg:
            return "agent_waiting", True
        return None, False
    if ev in MAP:
        return MAP[ev], True
    return None, False
