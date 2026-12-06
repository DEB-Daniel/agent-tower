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
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main() -> None:
    load_env()
    token = os.environ.get("AGENT_LIGHT_TOKEN", "")
    # Ohne Token nur auf diesem PC erreichbar. Fürs ESP-Gerät im WLAN braucht es ein Token.
    host = os.environ.get("AGENT_LIGHT_HOST", "0.0.0.0" if token else "127.0.0.1")
    if host != "127.0.0.1" and not token:
        print("WARNUNG: Bridge ist ohne AGENT_LIGHT_TOKEN im ganzen Netz offen!")
    elif not token:
        print("Hinweis: nur lokal erreichbar. Für das ESP-Gerät AGENT_LIGHT_TOKEN in .env setzen.")
    uvicorn.run(create_app(), host=host, port=int(os.environ.get("AGENT_LIGHT_PORT", "8787")))


if __name__ == "__main__":
    main()
