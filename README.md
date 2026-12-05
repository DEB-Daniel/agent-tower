# Agent Light

Eine RGB-LED bzw. ein LED-Streifen zeigt, was deine KI-Agents und deine GitHub-Builds gerade tun.

| Licht | Bedeutung |
|---|---|
| Lila, atmend | Agent wartet auf dich (Frage / Freigabe) |
| Lila, gedimmt | Agent arbeitet |
| Grün, kurz hell | Agent fertig bzw. Tests bestanden |
| Gelb, langsam blinkend | Build läuft |
| Rot, Doppelblitz | Build fehlgeschlagen (KI-Erklärung auf Discord) |
| Orange | Test ist „flaky“ |
| Blau, 5 % | nichts los |

## Aufbau

```
Claude Code ─(HTTP-Hook)─┐
GitHub Actions ─(Poll)───┤─► bridge/ (Python, PC) ─WebSocket─► ESP32-C3 / ESP8266
Taster am Gerät ─────────┘         └─► simulator/ (Browser, gleiches Protokoll)
```

- `protocol/` Nachrichtenformat (JSON-Schema), gilt für Bridge, Firmware und Simulator
- `bridge/` Gehirn: Statusmaschine, Hook-Empfang, GitHub, KI-Analyse, Discord
- `simulator/` Web-Vorschau der LED, ersetzt die Hardware beim Entwickeln
- `firmware/` ESP32-C3 (Ziel) / ESP8266 (Fallback)
- `examples/` Claude-Code-Hook-Konfiguration

## Schnellstart

```bash
cd bridge
pip install -r requirements.txt
python -m agent_light          # startet auf http://localhost:8787
```

Simulator öffnen: http://localhost:8787/ , dann Claude-Code-Hooks aus `examples/claude-settings.json` eintragen.
