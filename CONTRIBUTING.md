# Mitarbeiten

Jede Hilfe ist willkommen, auch von dir, wenn du nicht im Team bist. So arbeiten wir, wie in echten Software-Teams:

1. **Issue zuerst.** Jede Änderung hat ein Issue mit Label und Meilenstein.
2. **Branch pro Issue.** `feat/3-mcp-server`, `fix/7-esp8266-reset`, `docs/14-architektur`.
3. **Kleine Commits** im Stil [Conventional Commits](https://www.conventionalcommits.org/de/): `feat(bridge): MCP-Server`, `fix(firmware): Entprellung`.
4. **Pull Request** mit Vorlage, `Closes #<nr>` verknüpft das Issue.
5. **CI muss grün sein:** Lint (ruff), Tests (pytest), Firmware-Build für ESP32-C3 und ESP8266.
6. **Review** durch jemanden aus dem Team, dann Squash-Merge nach `main`.

Dein erster Beitrag? Such dir ein Issue mit dem Label [`good first issue`](https://github.com/DEB-Daniel/agent-tower/labels/good%20first%20issue) aus, schreib „Ich mach das“ als Kommentar und leg los. Forken, Branch, Pull Request: mehr braucht es nicht.

## Lokal entwickeln

Wir nutzen [uv](https://docs.astral.sh/uv/), wie an der Hochschule:

```bash
uv sync                          # alles installieren (Pakete stehen in pyproject.toml, fest in uv.lock)
uv run ruff check . && uv run pytest -q
cd bridge && uv run agent-light  # Simulator: http://localhost:8787
uv add paketname                 # neues Paket, dann auch in bridge/requirements.txt eintragen
```

## Tests schreiben

Neue Logik bekommt einen Test in `bridge/tests/`. Zeit wird über eine Fake-Uhr gesteuert (`test_engine.py`), Netzwerk über `httpx.MockTransport` (`test_github.py`), KI über den `Fake`-Provider (`test_ai.py`). So laufen alle Tests in unter einer Sekunde, ohne Internet und ohne API-Key.
