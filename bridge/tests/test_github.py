import asyncio

import httpx

from agent_light.sources.github_poll import GitHubPoller, Run, run_state


def mk_client(runs_seq):
    it = iter(runs_seq)

    def handler(req):
        return httpx.Response(200, json={"workflow_runs": [next(it)]})
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def wr(id, status, conclusion=None):
    return {"id": id, "status": status, "conclusion": conclusion, "name": "CI",
            "head_branch": "main", "head_sha": "abcdef123", "html_url": "u"}


def test_run_state():
    r = Run(1, "a/b", "in_progress", None, "", "", "", "")
    assert run_state(r) == "ci_running"
    r.status, r.conclusion = "completed", "failure"
    assert run_state(r) == "ci_failed"
    r.conclusion = "cancelled"
    assert run_state(r) is None


def test_poll_transitions_and_failure_callback():
    events, failures = [], []

    async def on_fail(run):
        failures.append(run.id)

    async def go():
        p = GitHubPoller(["a/b"], lambda *a: events.append(a), on_fail,
                         client=mk_client([wr(1, "completed", "success"),   # alt beim Start: still
                                           wr(2, "in_progress"),
                                           wr(2, "in_progress"),            # unverändert: still
                                           wr(2, "completed", "failure")]))
        for _ in range(4):
            await p.poll_once()
        await asyncio.sleep(0)
    asyncio.run(go())
    assert [e[1] for e in events] == ["ci_running", "ci_failed"]
    assert events[0][0] == "ci:a/b"
    assert failures == [2]
