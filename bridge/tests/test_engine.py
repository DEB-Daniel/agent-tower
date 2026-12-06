from agent_light.engine import Engine


class Clock:
    def __init__(self): self.t = 1000.0
    def __call__(self): return self.t


def mk():
    c = Clock()
    return Engine(clock=c), c


def test_idle_by_default():
    e, _ = mk()
    assert e.frame()["light"]["state"] == "idle"


def test_waiting_beats_everything():
    e, c = mk()
    e.set("ci:repo", "ci_failed")
    e.set("agent:a", "agent_working")
    c.t += 1
    e.set("agent:b", "agent_waiting")
    f = e.frame()
    assert f["light"]["state"] == "agent_waiting"
    assert f["light"]["color"] == "#8B2BE2"
    assert f["zones"]["ci"]["state"] == "ci_failed"
    assert [a["state"] for a in f["agents"]] == ["agent_working", "agent_waiting"]
    assert f["sound"] == "chirp"


def test_ttl_expires_done():
    e, c = mk()
    e.set("agent:a", "agent_done")
    assert e.frame()["light"]["state"] == "agent_done"
    c.t += 9
    assert e.frame()["light"]["state"] == "idle"


def test_short_press_acks_waiting_then_failed():
    e, c = mk()
    e.set("ci:repo", "ci_failed")
    e.set("agent:a", "agent_waiting")
    assert e.button("short") == "ack:agent:a"
    f = e.frame()
    assert f["light"]["state"] == "ci_failed"  # Frage quittiert, jetzt gewinnt CI rot
    e.button("short")
    assert e.frame()["light"]["state"] == "idle"


def test_acked_waiting_is_silent():
    e, _ = mk()
    e.set("agent:a", "agent_waiting")
    e.button("short")
    e.set("agent:a", "agent_working")
    assert e.frame()["sound"] == "none"


def test_focus_mode_filters_agent_segments():
    e, _ = mk()
    e.set("agent:a", "agent_working")
    e.button("long")
    assert e.frame()["agents"] == []


def test_focus_mode_hides_noncritical():
    e, _ = mk()
    e.set("ci:repo", "ci_running")
    assert e.button("long") == "focus_on"
    assert e.frame()["light"]["state"] == "idle"
    e.set("agent:a", "agent_waiting")
    assert e.frame()["light"]["state"] == "agent_waiting"


def test_same_priority_newest_wins():
    e, c = mk()
    e.set("ci:repo", "ci_passed")
    c.t += 1
    e.set("agent:a", "agent_done")
    assert e.frame()["reason"].startswith("agent:a")


def test_flaky_stays_until_next_build():
    t = [0.0]
    e = Engine(clock=lambda: t[0])
    e.set("ci:a/b", "ci_flaky")
    t[0] = 24 * 3600
    assert e.frame()["light"]["state"] == "ci_flaky"
