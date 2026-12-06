# Agent Light

[![CI](https://github.com/DEB-Daniel/agent-tower/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/agent-tower/actions/workflows/ci.yml)

**Eine LED neben deinem Monitor, die dir sagt, wann dein KI-Agent dich braucht.**
Lila atmet sie, wenn Claude Code auf deine Freigabe wartet. Rot blitzt sie, wenn dein Build kaputt ist, und eine lokale KI erklärt dir auf Discord, warum.

Ein Bausatz-Projekt aus dem Studiengang **Digital Engineering (DEB)** der Hochschule Esslingen: Elektronik, Embedded-Programmierung, Web-Schnittstellen und KI in einem Projekt, das man wirklich jeden Tag benutzt.

Gebaut mit KI: Das Projekt entsteht zusammen mit Claude Code, sichtbar in den Commits. Wie wir es gestalten: [Richtlinien](docs/GUIDELINES.md) · [Architektur-Canvas](docs/ARCHITECTURE_CANVAS.md).

## Lichtsprache

| Licht | Bedeutung | Quelle |
|---|---|---|
| 🟣 Lila, atmend | Agent wartet auf dich (Frage / Freigabe) | Claude-Code-Hook |
| 🟣 Lila, gedimmt | Agent arbeitet | Claude-Code-Hook |
| 🟢 Grün, kurz hell | Agent fertig bzw. Tests bestanden | Hook / GitHub |
| 🟡 Gelb, pulsierend | Build läuft | GitHub Actions |
| 🔴 Rot, Doppelblitz | Build fehlgeschlagen | GitHub + KI |
| 🟠 Orange | Test ist „flaky“ (schlägt nur manchmal fehl) | KI-Analyse |
| 🔵 Blau, 5 % | nichts los | – |

Gestaltungsregeln: Lila ist exklusiv für den Agent. Bewegung heißt „läuft“, ruhiges Licht heißt „Ergebnis“. Blinken nur, wenn du handeln musst. Muster statt nur Farbe, damit es auch bei Rot-Grün-Schwäche funktioniert.

## Architektur

```
Claude Code ─(HTTP-Hook)─┐
GitHub Actions ─(Poll)───┤─► bridge/  (Python, läuft auf dem PC) ─WebSocket─► ESP32-C3 / ESP8266 + LED
Taster am Gerät ─────────┘      ├─► KI-Analyse: Ollama lokal (kostenlos) / Gemini / OpenAI / Claude
                                ├─► Discord-Webhook (optional)
                                └─► simulator/  (Browser, gleiches Protokoll)
```

Der Mikrocontroller zeigt nur an. Logik, Schlüssel und KI bleiben auf dem PC: Das hält die Firmware klein und das Projekt sicher.

| Ordner | Inhalt |
|---|---|
| [`protocol/`](protocol/schema.json) | Nachrichtenformat (JSON-Schema) |
| [`bridge/`](bridge/) | Statusmaschine, Hooks, GitHub-Polling, KI-Analyse, Discord, Tests |
| [`simulator/`](simulator/index.html) | Web-Vorschau der LED, ersetzt die Hardware beim Entwickeln |
| [`firmware/`](firmware/) | PlatformIO, ESP32-C3 (Ziel) und ESP8266, RGB-LED oder WS2812-Streifen |
| [`examples/`](examples/claude-settings.json) | Hook-Konfiguration für Claude Code |

## Schnellstart

```bash
cd bridge
pip install -r requirements.txt
cp .env.example .env            # optional: Repos, Token, KI-Anbieter
python -m agent_light           # http://localhost:8787 öffnet den Simulator
```

Claude Code verbinden: Inhalt von [`examples/claude-settings.json`](examples/claude-settings.json) in `~/.claude/settings.json` übernehmen. Ab jetzt leuchtet der Simulator, sobald Claude arbeitet oder dich fragt.

Mit ESP-Gerät im WLAN: in `.env` ein `AGENT_LIGHT_TOKEN` setzen (nur Buchstaben und Ziffern). Ohne Token ist die Bridge aus Sicherheitsgründen nur auf deinem PC erreichbar. Das Token muss auch in der Shell gesetzt sein, aus der du Claude Code startest (`export AGENT_LIGHT_TOKEN=...`), und im Simulator hängst du `?token=...` an die Adresse.

Bonus: Claude kann das Licht auch selbst steuern (MCP). Einmal `claude mcp add agent-light -- python -m agent_light.mcp_server` im Ordner `bridge/`, dann kann Claude dich mit lila Licht rufen, wenn es eine Entscheidung braucht.

Wie gut ist die KI? `python -m agent_light.eval` prüft 15 typische Build-Fehler und zeigt die Trefferquote. So lassen sich Modelle ehrlich vergleichen.

Kostenlose KI: [Ollama](https://ollama.com) installieren, `ollama pull qwen2.5:7b`, fertig. Kein API-Key nötig.

Hardware: `firmware/src/config.example.h` nach `config.h` kopieren, WLAN und PC-IP eintragen, dann `pio run -e esp32c3 -t upload`.

## Entwicklung

Issues, Branches, Pull Requests und CI: siehe [CONTRIBUTING.md](CONTRIBUTING.md). Der Fahrplan steht in den [Meilensteinen](https://github.com/DEB-Daniel/agent-tower/milestones).
