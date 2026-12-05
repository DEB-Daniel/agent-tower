"""Start: python -m agent_light  (Umgebungsvariablen: AGENT_LIGHT_HOST, AGENT_LIGHT_PORT, AGENT_LIGHT_TOKEN)"""
import os

import uvicorn

from .server import create_app


def main() -> None:
    uvicorn.run(create_app(),
                host=os.environ.get("AGENT_LIGHT_HOST", "0.0.0.0"),
                port=int(os.environ.get("AGENT_LIGHT_PORT", "8787")))


if __name__ == "__main__":
    main()
