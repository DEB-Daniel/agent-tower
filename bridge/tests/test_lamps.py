import asyncio
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from agent_light import sinks_lamps as sl
from agent_light.engine import Engine
from agent_light.server import create_app
from agent_light.states import light_dict


def recorder(status=200):
    calls = []

    def handle(req: httpx.Request) -> httpx.Response:
        calls.append((req.method, str(req.url), json.loads(req.content or b"null")))
        return httpx.Response(status, json=[{"success": {}}])
    return calls, httpx.MockTransport(handle)


def test_wled_and_hue_get_color_and_animation():
    calls, tr = recorder()
    lamps = sl.Lamps([sl.WLED("10.0.0.5"), sl.Hue("10.0.0.9", "abc", ["1", "3"])], transport=tr)
    asyncio.run(lamps.update(light_dict("agent_waiting")))
    wled = next(c for c in calls if "json/state" in c[1])
    assert wled[2]["seg"][0]["col"] == [[0x8B, 0x2B, 0xE2]] and wled[2]["seg"][0]["fx"] == 2  # lila, atmen
    hue = [c for c in calls if "/lights/" in c[1]]
    assert [c[1] for c in hue] == ["http://10.0.0.9/api/abc/lights/1/state", "http://10.0.0.9/api/abc/lights/3/state"]
    assert hue[0][0] == "PUT" and hue[0][2]["alert"] == "lselect" and 0 < hue[0][2]["bri"] <= 254


def test_only_changes_are_sent_and_errors_do_not_raise():
    calls, tr = recorder(status=500)
    lamps = sl.Lamps([sl.WLED("10.0.0.5")], transport=tr)
    asyncio.run(lamps.update(light_dict("ci_failed")))
    asyncio.run(lamps.update(light_dict("ci_failed")))
    assert len(calls) == 2  # Fehler nur geloggt, beim nächsten Mal nochmal versucht
    ok_calls, ok = recorder()
    lamps.transport = ok
    asyncio.run(lamps.update(light_dict("ci_failed")))
    asyncio.run(lamps.update(light_dict("ci_failed")))
    assert len(ok_calls) == 1  # nach Erfolg: gleicher Zustand wird nicht nochmal geschickt


def test_hue_error_with_http_200_counts_as_failure(caplog):
    err = [{"error": {"type": 1, "description": "unauthorized user"}}]
    tr = httpx.MockTransport(lambda r: httpx.Response(200, json=err))
    lamps = sl.Lamps([sl.Hue("10.0.0.9", "geheim123", ["1"])], transport=tr)
    with caplog.at_level("WARNING"):
        asyncio.run(lamps.update(light_dict("ci_failed")))
    assert "unauthorized user" in caplog.text and "geheim123" not in caplog.text
    assert lamps._last == {}


def test_idle_turns_hue_off_but_keeps_wled_dim():
    calls, tr = recorder()
    lamps = sl.Lamps([sl.WLED("10.0.0.5"), sl.Hue("10.0.0.9", "abc", ["1"])], transport=tr)
    asyncio.run(lamps.update(light_dict("idle")))
    wled = next(c[2] for c in calls if "json/state" in c[1])
    hue = next(c[2] for c in calls if "/lights/" in c[1])
    assert wled["on"] is True and hue == {"on": False}
    calls.clear()
    lamps.idle = "off"
    lamps._last.clear()
    asyncio.run(lamps.update(light_dict("idle")))
    assert all(c[2] == {"on": False} for c in calls)


def test_wled_working_differs_from_waiting():
    assert sl.wled_state(light_dict("agent_working"))["seg"][0]["fx"] == 0
    assert sl.wled_state(light_dict("agent_waiting"))["seg"][0]["fx"] == 2


def test_hue_lights_lists_numbers_and_names():
    lights = {"1": {"name": "Schreibtisch"}, "3": {"name": "Regal"}}
    tr = httpx.MockTransport(lambda r: httpx.Response(200, json=lights))
    assert sl.hue_lights("10.0.0.9", "abc", transport=tr) == {"1": "Schreibtisch", "3": "Regal"}


def test_from_env(monkeypatch):
    monkeypatch.setenv("AGENT_LIGHT_WLED", "10.0.0.5, 10.0.0.6")
    monkeypatch.setenv("AGENT_LIGHT_HUE_BRIDGE", "10.0.0.9")
    monkeypatch.setenv("AGENT_LIGHT_HUE_USER", "abc")
    monkeypatch.setenv("AGENT_LIGHT_HUE_LIGHTS", "2")
    assert [type(o).__name__ for o in sl.from_env().outputs] == ["WLED", "WLED", "Hue"]
    monkeypatch.delenv("AGENT_LIGHT_HUE_LIGHTS")
    assert len(sl.from_env().outputs) == 2
    monkeypatch.setenv("AGENT_LIGHT_LAMP_IDLE", "OFF")
    assert sl.from_env().idle == "off"


def test_hue_pairing_reports_button_error():
    err = [{"error": {"description": "link button not pressed"}}]
    tr = httpx.MockTransport(lambda r: httpx.Response(200, json=err))
    with pytest.raises(RuntimeError, match="link button"):
        sl.pair_hue("10.0.0.9", transport=tr)
    ok = httpx.MockTransport(lambda r: httpx.Response(200, json=[{"success": {"username": "neu123"}}]))
    assert sl.pair_hue("10.0.0.9", transport=ok) == "neu123"


def test_bridge_pushes_state_to_lamps():
    seen = []

    class Fake:
        def __bool__(self):
            return True

        async def update(self, light):
            seen.append(light["state"])

    app = create_app(Engine(), token="", tick_s=0, provider=None, repos=[], lamps=Fake())
    with TestClient(app, base_url="http://localhost:8787") as c:
        c.post("/events", json={"source": "ci:x", "state": "ci_failed"})
    assert "ci_failed" in seen
