import json
import time

import httpx
from fastapi.testclient import TestClient

from agent_light import sinks_voice as sv
from agent_light.engine import Engine
from agent_light.server import create_app


def test_texts():
    assert sv.text_for("agent:claude:ab12", "agent_waiting", "agent-tower") == "Claude wartet auf dich, agent-tower."
    assert sv.text_for("agent:gemini:x", "agent_done") == "Gemini ist fertig."
    assert sv.text_for("ci:DEB-Daniel/agent-tower", "ci_failed") == "Build fehlgeschlagen, agent-tower."
    assert sv.text_for("agent:claude:ab12", "agent_working") is None
    assert sv.text_for("agent:demo", "agent_waiting", "Claude möchte `pytest` ausführen. Erlauben?") \
        == "Claude wartet auf dich."


def test_pc_commands_never_use_a_shell():
    args, env = sv.pc_command("Claude ist fertig.", platform="win32")
    assert args[0] == "powershell" and "Claude" not in " ".join(args) and env["AGENT_LIGHT_SAY"] == "Claude ist fertig."
    assert sv.pc_command("x", platform="darwin")[0] == ["say", "x"]
    assert sv.pc_command("x", platform="linux", which=lambda p: p == "espeak-ng")[0][:3] == ["espeak-ng", "-v", "de"]
    assert sv.pc_command("x", platform="linux", which=lambda p: None) is None


def test_engine_calls_voice_only_on_real_changes():
    t = [0.0]
    said = []
    v = sv.Voice(pc=True, clock=lambda: t[0])
    v._q.put_nowait = said.append  # direkt mitschreiben statt Thread
    e = Engine()
    e.listeners.append(v.on_change)
    e.set("agent:claude:1", "agent_working", "proj")
    e.set("agent:claude:1", "agent_waiting", "proj")
    e.set("agent:claude:1", "agent_waiting", "proj")  # gleich: still
    e.set("agent:claude:1", "agent_working", "proj")
    t[0] = 60
    e.set("agent:claude:1", "agent_done", "proj")
    assert said == ["Claude wartet auf dich, proj.", "Claude ist fertig, proj."]


def test_short_answers_are_not_announced():
    t = [0.0]
    said = []
    v = sv.Voice(pc=True, clock=lambda: t[0])
    v._q.put_nowait = said.append
    v.on_change("agent:claude:1", "agent_working")
    t[0] = 5
    v.on_change("agent:claude:1", "agent_done")  # nur kurz gearbeitet: still
    v.on_change("agent:claude:2", "agent_done")  # nie gearbeitet gesehen: still
    assert said == []


def test_cooldown_and_focus():
    t = [0.0]
    said = []
    v = sv.Voice(pc=True, clock=lambda: t[0])
    v._q.put_nowait = said.append
    v.on_change("agent:claude:1", "agent_waiting", "p")
    v.on_change("agent:claude:1", "agent_waiting", "p")  # gleich, zu schnell
    t[0] = 30
    v.on_change("agent:claude:1", "agent_waiting", "p")
    v.on_change("agent:claude:2", "agent_working", "q")
    t[0] = 100
    v.on_change("agent:claude:2", "agent_done", "q", focus=True)  # Fokus: nur Wichtiges
    v.on_change("agent:claude:2", "agent_waiting", "q", focus=True)
    assert said == ["Claude wartet auf dich, p.", "Claude wartet auf dich, p.", "Claude wartet auf dich, q."]


def test_speaks_in_background_thread(monkeypatch):
    said = []
    monkeypatch.setattr(sv, "pc_command", lambda text: (["sprich", text], {}))
    v = sv.Voice(pc=True, run=lambda args, **kw: said.append(args))
    v.on_change("agent:claude:1", "agent_waiting", "")
    for _ in range(100):
        if said:
            break
        time.sleep(0.02)
    assert said == [["sprich", "Claude wartet auf dich."]]


def test_voicemonkey_gets_text_without_token_in_url():
    seen = []

    def handle(req):
        seen.append((str(req.url), json.loads(req.content)))
        return httpx.Response(200, json={"success": True})
    v = sv.Voice(pc=False, vm_token="geheim", vm_device="echo-buero",
                 http=httpx.Client(transport=httpx.MockTransport(handle)))
    v.say("Claude ist fertig.")
    url, body = seen[0]
    assert "geheim" not in url and body["speech"] == "Claude ist fertig." and body["device"] == "echo-buero"


def test_from_env(monkeypatch):
    monkeypatch.setenv("AGENT_LIGHT_VOICE", "off")
    assert not sv.from_env()
    monkeypatch.setenv("AGENT_LIGHT_VOICE", "on")
    assert sv.from_env()


def test_hook_triggers_voice():
    said = []
    v = sv.Voice(pc=True)
    v._q.put_nowait = said.append
    app = create_app(Engine(), token="", tick_s=0, provider=None, repos=[], voice=v)
    ev = {"hook_event_name": "Notification", "notification_type": "permission_prompt",
          "session_id": "abcdef12", "cwd": "/x/agent-tower"}
    with TestClient(app, base_url="http://localhost:8787") as c:
        c.post("/hooks/claude", json=ev)
    assert said == ["Claude wartet auf dich, agent-tower."]
