import pytest


@pytest.fixture(autouse=True)
def _quiet(monkeypatch):
    # Tests sollen am Laptop nicht laut losreden
    monkeypatch.setenv("AGENT_LIGHT_VOICE", "off")
    monkeypatch.delenv("VOICEMONKEY_TOKEN", raising=False)
