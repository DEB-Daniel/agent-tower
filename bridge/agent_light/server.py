"""HTTP/WebSocket-Server der Bridge.

Endpunkte
  POST /hooks/claude   rohes Claude-Code-Hook-JSON
  POST /events         generisches Event {"source","state","detail"} (z.B. aus Skripten/CI)
  POST /button         Taster simulieren {"press":"short|long"}
  GET  /state          aktueller Frame + alle Quellen (Debug)
  WS   /ws             Geräte und Simulator: bekommen Frames, schicken hello/button
  GET  /               Web-Simulator
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .engine import Engine
from .sources import claude_hooks

log = logging.getLogger("agent_light")
SIM_DIR = Path(__file__).resolve().parents[2] / "simulator"


class EventIn(BaseModel):
    source: str
    state: str
    detail: str = ""


class ButtonIn(BaseModel):
    press: str = "short"


class Hub:
    """Verteilt Frames an alle verbundenen Geräte, aber nur bei Änderung."""

    def __init__(self, engine: Engine):
        self.engine = engine
        self.clients: set[WebSocket] = set()
        self.devices: dict[WebSocket, dict] = {}
        self._last: str = ""

    def _frame_key(self, f: dict) -> str:
        return json.dumps({k: v for k, v in f.items() if k != "seq"}, sort_keys=True)

    async def push(self, force: bool = False) -> dict:
        f = self.engine.frame()
        key = self._frame_key(f)
        if force or key != self._last:
            self._last = key
            msg = json.dumps(f)
            for ws in list(self.clients):
                try:
                    await ws.send_text(msg)
                except Exception:
                    self.clients.discard(ws)
        return f


def create_app(engine: Engine | None = None, token: str | None = None,
               tick_s: float = 0.5) -> FastAPI:
    engine = engine or Engine()
    token = token if token is not None else os.environ.get("AGENT_LIGHT_TOKEN", "")
    hub = Hub(engine)

    async def ticker():
        while True:
            await asyncio.sleep(tick_s)
            await hub.push()  # Ablauf von TTLs sichtbar machen

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        task = asyncio.create_task(ticker()) if tick_s > 0 else None
        yield
        if task:
            task.cancel()

    app = FastAPI(title="Agent Light Bridge", lifespan=lifespan)
    app.state.engine, app.state.hub = engine, hub

    def check(auth: str | None):
        if token and auth != f"Bearer {token}":
            raise HTTPException(401, "falsches oder fehlendes Token")

    @app.post("/hooks/claude")
    async def claude_hook(payload: dict, authorization: str | None = Header(None)):
        check(authorization)
        state, known = claude_hooks.to_state(payload)
        if not known:
            return {"ok": True, "ignored": payload.get("hook_event_name")}
        src = claude_hooks.source_id(payload)
        if state is None:
            engine.clear(src)
        else:
            engine.set(src, state, claude_hooks.label(payload))
        f = await hub.push()
        # Leere Antwort-Felder: Claude Code wird durch den Hook nicht beeinflusst
        return {"ok": True, "light": f["light"]["state"]}

    @app.post("/events")
    async def event(ev: EventIn, authorization: str | None = Header(None)):
        check(authorization)
        try:
            engine.set(ev.source, ev.state, ev.detail)
        except ValueError as e:
            raise HTTPException(422, str(e))
        f = await hub.push()
        return {"ok": True, "light": f["light"]["state"]}

    @app.post("/button")
    async def button(b: ButtonIn, authorization: str | None = Header(None)):
        check(authorization)
        res = engine.button(b.press)
        await hub.push()
        return {"ok": True, "result": res}

    @app.get("/state")
    async def state():
        return {"frame": engine.frame(), "sources": engine.snapshot(),
                "devices": list(hub.devices.values())}

    @app.websocket("/ws")
    async def ws(sock: WebSocket):
        if token and sock.query_params.get("token") != token:
            await sock.close(code=4401)
            return
        await sock.accept()
        hub.clients.add(sock)
        await sock.send_text(json.dumps(engine.frame()))
        try:
            while True:
                try:
                    msg = json.loads(await sock.receive_text())
                except json.JSONDecodeError:
                    continue
                if msg.get("type") == "hello":
                    hub.devices[sock] = {k: msg.get(k) for k in ("device", "fw", "leds", "mode")}
                elif msg.get("type") == "button" and msg.get("press") in ("short", "long"):
                    engine.button(msg["press"])
                    await hub.push()
        except WebSocketDisconnect:
            pass
        finally:
            hub.clients.discard(sock)
            hub.devices.pop(sock, None)

    @app.get("/")
    async def index():
        return FileResponse(SIM_DIR / "index.html")

    return app
