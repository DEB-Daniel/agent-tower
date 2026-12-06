import json
import subprocess
import sys

from fastapi.testclient import TestClient

from agent_light import gemini_relay
from agent_light.engine import Engine
from agent_light.server import create_app
from agent_light.sources import gemini_hooks


def test_gemini_events_map_to_states():
    st = lambda ev, **kw: gemini_hooks.to_state({"hook_event_name": ev, **kw})  # noqa: E731
    assert st("BeforeTool") == ("agent_working", True)
    assert st("Notification", notification_type="ToolPermission") == ("agent_waiting", True)
    assert st("AfterAgent") == ("agent_done", True)
    assert st("SessionEnd") == (None, True)
    assert st("BeforeModel") == (None, False)


def test_gemini_hook_endpoint_sets_own_source():
    eng = Engine()
    c = TestClient(create_app(eng, token="", tick_s=0, provider=None, repos=[]), base_url="http://localhost:8787")
    ev = {"hook_event_name": "Notification", "notification_type": "ToolPermission",
          "session_id": "g1234567-x", "cwd": "/home/linus/bot"}
    r = c.post("/hooks/gemini", json=ev)
    assert r.status_code == 200 and r.content == b""
    assert eng.snapshot()[0]["source"] == "agent:gemini:g1234567"
    assert eng.frame()["light"]["state"] == "agent_waiting"
    assert c.post("/hooks/quatsch", json=ev).status_code == 404


def test_relay_prints_json_even_without_bridge(monkeypatch):
    r = subprocess.run([sys.executable, gemini_relay.__file__], input=b'{"hook_event_name":"BeforeTool"}',
                       capture_output=True, timeout=10,
                       env={"AGENT_LIGHT_GEMINI_URL": "http://127.0.0.1:9/hooks/gemini"})
    assert r.returncode == 0 and json.loads(r.stdout) == {}
