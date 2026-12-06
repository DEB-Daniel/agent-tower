# Agent Light

[![CI](https://github.com/DEB-Daniel/agent-tower/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/agent-tower/actions/workflows/ci.yml)

**Eine LED neben deinem Monitor, die dir sagt, wann dein KI-Agent dich braucht.**
Lila atmet sie, wenn Claude Code auf deine Freigabe wartet. Rot blitzt sie, wenn dein Build kaputt ist, und eine lokale KI erklärt dir auf Discord, warum.

**[▶ Im Browser ausprobieren](https://deb-daniel.github.io/agent-tower/simulator/)** (ohne Installation) · **[Bau-Anleitung](docs/ANLEITUNG.md)** · **[Lern-Notebooks](notebooks/)**

Ein Bausatz zum Selbermachen zu Hause, gebaut von Studierenden des Studiengangs **[Digital Engineering (DEB)](https://www.hs-esslingen.de/digital-engineering)** der Hochschule Esslingen, Campus Göppingen. Elektronik, Firmware, Web-Schnittstellen und KI in einem Projekt, das man wirklich jeden Tag benutzt.

| Was du brauchst | Kosten | Zeit |
|---|---|---|
| Nur ausprobieren (Simulator, Notebooks) | 0 € | 2 bis 30 min |
| Lokale KI-Fehleranalyse mit [Ollama](https://ollama.com) | 0 € | 15 min, ca. 2 bis 5 GB Download |
| Echtes Licht: ESP32-C3 + LED-Ring, [im Browser flashen](https://deb-daniel.github.io/agent-tower/flash/) | ca. 5 bis 15 € | ein Abend + Lieferzeit |
| Claude Code oder Gemini CLI (für „Agent wartet auf dich“) | Claude: Abo, Gemini CLI: kostenlos, **optional** | 2 min |

Ohne Claude Code funktioniert alles andere trotzdem: Demo, Builds von GitHub, KI-Analyse, und jedes eigene Skript kann das Licht über `POST /events` steuern.

Gebaut mit KI: Das Projekt entsteht zusammen mit Claude Code, sichtbar in den Commits. Wie wir es gestalten: [Richtlinien](docs/GUIDELINES.md) · [Architektur-Canvas](docs/ARCHITECTURE_CANVAS.md).

## Lichtsprache

Von oben nach unten nach Wichtigkeit: Laufen mehrere Dinge gleichzeitig, zeigt das Licht das oberste.

| Licht | Bedeutung | Quelle |
|---|---|---|
| 🟣 Lila, pulsiert langsam, piept | Agent wartet auf dich (Frage / Freigabe) | Agent-Hook |
| 🔴 Rot, blitzt doppelt, Alarmton | Build fehlgeschlagen | GitHub + KI |
| 🩷 Pink, blinkt | Agent abgestürzt (Sitzung mit Fehler beendet) | Claude-Code-Hook |
| 🟠 Orange, pulsiert langsam | Test ist „flaky“ (schlägt nur manchmal fehl) | KI-Analyse |
| 🟡 Gelb, Lauflicht | Build läuft | GitHub Actions |
| 🟣 Lila, gedimmt, Lauflicht | Agent arbeitet | Agent-Hook |
| 🟢 Grün, blitzt kurz, dann ruhig | Agent fertig (8 s) bzw. Tests bestanden (20 s) | Agent-Hook / GitHub |
| 🔵 Blau, 5 % | nichts los | – |
| ⚪ Weiß, blinkt langsam | LED erreicht die Bridge nicht | LED selbst |

Agent-Hook heißt: Claude Code oder Gemini CLI meldet sich. Im Fokus-Modus (Taster 2 s halten) leuchten nur noch die ersten drei Zeilen. Der Simulator zeigt dieselbe Tabelle mit animierten Mustern.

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
| [`firmware/`](firmware/) | PlatformIO, ESP32-C3 (Ziel) und ESP8266, WS2812-Ring (Standard) oder einzelne RGB-LED |
| [`examples/`](examples/claude-settings.json) | Hook-Konfiguration für Claude Code |

## Schnellstart

Repo herunterladen ([ZIP](https://github.com/DEB-Daniel/agent-tower/archive/refs/heads/main.zip) oder `git clone`), dann:

- **Windows:** `start.bat` doppelklicken
- **Linux/macOS:** `sh start.sh`

Beim ersten Mal richtet das Skript alles ein (1 bis 2 Minuten), danach öffnet sich der Simulator im Browser. Nötig ist [uv](https://docs.astral.sh/uv/getting-started/installation/) (holt sich Python selbst) oder [Python 3.11+](https://www.python.org/downloads/).

Mit uv, wie an der Hochschule:

```bash
uv sync                          # Python, Bridge, Tests und Jupyter in .venv
cd bridge && uv run agent-light  # http://localhost:8787 öffnet den Simulator
uv run pytest                    # alle Tests
```

Ohne uv geht auch `pip install -r bridge/requirements.txt` und `python -m agent_light` im Ordner `bridge/`.

Claude Code verbinden: `uv run python -m agent_light.install_hooks` (ohne uv: venv aktivieren, dann `python -m …`) trägt die Hooks ein (deine Einstellungen bleiben erhalten). Ab jetzt leuchtet der Simulator, sobald Claude arbeitet oder dich fragt. Für die kostenlose [Gemini CLI](https://github.com/google-gemini/gemini-cli): `--gemini` anhängen.

Mit ESP-Gerät im WLAN: Firmware [im Browser flashen](https://deb-daniel.github.io/agent-tower/flash/), WLAN dort eintragen, im Simulator auf „Erlauben“ klicken. Die Bridge findet das Gerät von selbst, kein Token abtippen. Einstellungen wie Repos und KI-Anbieter stehen in `bridge/.env` (Vorlage: `.env.example`).

Bonus: Claude kann das Licht auch selbst steuern (MCP). Den Befehl dafür (`claude mcp add …`) gibt `install_hooks` am Ende fertig aus, dann kann Claude dich mit lila Licht rufen, wenn es eine Entscheidung braucht.

Wie gut ist die KI? `uv run python -m agent_light.eval` prüft 20 typische Build-Fehler und zeigt die Trefferquote. So lassen sich Modelle ehrlich vergleichen.

Kostenlose KI: [Ollama](https://ollama.com) installieren, `ollama pull qwen2.5:7b` (schwächerer Laptop: `qwen2.5:3b`), fertig. Kein API-Key nötig.

Hardware mit Schaltplänen für LED-Ring (Standard) und RGB-LED: siehe [Bau-Anleitung](docs/ANLEITUNG.md).

## Was hat das mit einem Studium zu tun?

Wer Agent Light baut, hat ein bisschen von allem gemacht, was im Studiengang Digital Engineering vorkommt:

| Im Projekt | Im Studium |
|---|---|
| Firmware für den ESP32, LED-Ring, Schaltplan | Elektrotechnik, Informatik, IoT |
| Bridge in Python, WebSocket, Tests, CI | Programmieren, Software-Projekte im Team |
| KI-Fehleranalyse, Eval mit echten Zahlen | KI-Engineering |
| Lichtsprache, Farben, Wahrnehmung | Produktentwicklung, Nutzerverhalten |

**Digital Engineering (B.Eng.)** an der Hochschule Esslingen: 7 Semester mit Praxissemester, Campus Göppingen, Vertiefung in Informatik, Robotik oder Medizintechnik. Laut Hochschule ohne Zulassungsbeschränkung. Alles Aktuelle, Bewerbung und Studienberatung: **[hs-esslingen.de/digital-engineering](https://www.hs-esslingen.de/digital-engineering)**.

Fragen zum Projekt oder zum Studium? Mach ein [Issue](https://github.com/DEB-Daniel/agent-tower/issues) auf, wir antworten.

## Entwicklung

Issues, Branches, Pull Requests und CI: siehe [CONTRIBUTING.md](CONTRIBUTING.md). Der Fahrplan steht in den [Meilensteinen](https://github.com/DEB-Daniel/agent-tower/milestones).

Lizenz: [MIT](LICENSE). Du darfst alles benutzen, ändern und weitergeben.
