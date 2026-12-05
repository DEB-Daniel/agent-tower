"""Start: python -m agent_light  (Umgebungsvariablen: AGENT_LIGHT_HOST, AGENT_LIGHT_PORT, AGENT_LIGHT_TOKEN)"""
import os

import uvicorn

from .server import create_app


def load_env(path: str = ".env") -> None:
    """Minimaler .env-Leser (KEY=wert, # Kommentare), überschreibt nichts Gesetztes."""
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.split(" #")[0].strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def main() -> None:
    load_env()
    uvicorn.run(create_app(),
                host=os.environ.get("AGENT_LIGHT_HOST", "0.0.0.0"),
                port=int(os.environ.get("AGENT_LIGHT_PORT", "8787")))


if __name__ == "__main__":
    main()
