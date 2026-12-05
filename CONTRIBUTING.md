# Mitarbeiten

So arbeiten wir, wie in echten Software-Teams:

1. **Issue zuerst.** Jede Änderung hat ein Issue mit Label und Meilenstein.
2. **Branch pro Issue.** `feat/3-mcp-server`, `fix/7-esp8266-reset`, `docs/14-architektur`.
3. **Kleine Commits** im Stil [Conventional Commits](https://www.conventionalcommits.org/de/): `feat(bridge): MCP-Server`, `fix(firmware): Entprellung`.
4. **Pull Request** mit Vorlage, `Closes #<nr>` verknüpft das Issue.
5. **CI muss grün sein:** Lint (ruff), Tests (pytest), Firmware-Build für ESP32-C3 und ESP8266.
6. **Review** durch ein anderes Teammitglied, dann Squash-Merge nach `main`.

## Lokal entwickeln

```bash
cd bridge
pip install -r requirements.txt ruff
ruff check . && python -m pytest -q
python -m agent_light            # Simulator: http://localhost:8787
```

## Tests schreiben

Neue Logik bekommt einen Test in `bridge/tests/`. Zeit wird über eine Fake-Uhr gesteuert (`test_engine.py`), Netzwerk über `httpx.MockTransport` (`test_github.py`), KI über den `Fake`-Provider (`test_ai.py`). So laufen alle Tests in unter einer Sekunde, ohne Internet und ohne API-Key.
