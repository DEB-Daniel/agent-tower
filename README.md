<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo/logo-dunkel.svg">
  <img alt="Agent Light · Digital Engineering · DEB" src="docs/brand/logo/logo-hell.svg" width="360">
</picture>

[![CI](https://github.com/DEB-Daniel/Agent-Light/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/Agent-Light/actions/workflows/ci.yml)

**Die Lampe neben deinem Monitor, die zeigt, wann dein KI-Agent dich braucht.**
Ein Bausatz zum Selbermachen, gebaut von Studierenden im Studiengang **[Digital Engineering (DEB)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)** der Hochschule Esslingen, Campus Göppingen.

<a href="https://deb-daniel.github.io/Agent-Light/"><img src="docs/img/lampe.webp" width="720" alt="Die Lampe leuchtet lila, solange der Agent arbeitet, und wird grün, wenn er fertig ist."></a>

Lila atmet sie, wenn Claude Code auf deine Freigabe wartet. Rot blitzt sie, wenn auf GitHub ein automatischer Test deines Codes fehlschlägt (der „Build“), und eine KI auf deinem eigenen Rechner erklärt dir, warum (im Simulator).

**[▶ Im Browser ausprobieren](https://deb-daniel.github.io/Agent-Light/simulator/)** (ohne Installation) · **[Projektseite](https://deb-daniel.github.io/Agent-Light/)** · **[Bauanleitung](docs/ANLEITUNG.md)** · **[Lern-Bausatz in 3 Stufen](https://github.com/DEB-Daniel/DEB-Agent-Light)** · [Notebooks](notebooks/)

Elektronik, Firmware, Web-Schnittstellen und KI in einem Projekt für zu Hause. Du brauchst kein Vorwissen: Der Lern-Bausatz erklärt alles Schritt für Schritt.

| Was du vorhast | Kosten | Zeit |
|---|---|---|
| Nur ausprobieren (Simulator, Notebooks) | 0 € | 2 bis 30 min |
| Lokale KI-Fehleranalyse mit [Ollama](https://ollama.com) | 0 € | 15 min, ca. 2 bis 5 GB Download |
| Echtes Licht: ESP32 + LED-Ring, [im Browser flashen](https://deb-daniel.github.io/Agent-Light/flash/) | ca. 15 bis 30 € | ein Abend + Lieferzeit |
| Ein KI-Agent im Terminal: Claude Code, Codex (ChatGPT) oder Antigravity (Gemini) | Claude/ChatGPT: Abo, Antigravity: kostenlos, **optional** | 5 min |

Ohne Claude Code funktioniert alles andere trotzdem: Demo, Builds von GitHub, KI-Analyse, und jedes eigene Skript kann das Licht über `POST /events` steuern.

Gebaut mit KI: Das Projekt entsteht zusammen mit Claude Code, sichtbar in den Commits. Wie wir es gestalten: [Richtlinien](docs/GUIDELINES.md) · [Farben und Schrift](docs/brand/BRAND.md) · [Architektur-Canvas](docs/ARCHITECTURE_CANVAS.md).

## Lichtsprache

| Licht | Muster | Bedeutung | Quelle |
|---|---|---|---|
| Lila | atmet | Agent wartet auf dich (Frage / Freigabe) | Hook des Agenten |
| Rot | blitzt doppelt | Build kaputt | GitHub + KI |
| Grün | blitzt einmal, dann ruhig | Fertig (Agent fertig oder Build grün) | Hook / GitHub |
| Gelb | Lauflicht | Build läuft | GitHub Actions |
| Lila | dunkles Lauflicht | Agent arbeitet | Hook des Agenten |
| Blau | steht still, ganz schwach | Ruhe, nichts zu tun | – |
| Weiß | blinkt / atmet | Keine Verbindung: blinkt = kein WLAN, atmet = PC nicht gefunden | Lampe |

Leuchten mehrere Dinge gleichzeitig, gewinnt das oberste. Lila ist immer der Agent. Warum es genau diese Farben sind, steht im [Farbplan](docs/FARBPLAN.md). Vergessen, was eine Farbe heißt? Handy seitlich an die Lampe halten: Der NFC-Tag öffnet die [Farbübersicht](https://deb-daniel.github.io/Agent-Light/nfc/). Zum Ausprobieren gibt es die [Lichtsprache auf der Projektseite](https://deb-daniel.github.io/Agent-Light/#h-licht) und den [Simulator](https://deb-daniel.github.io/Agent-Light/simulator/). Bleibt Lila nach einem Absturz stehen: im Simulator „Licht zurücksetzen“ (Taste 0), sonst geht es nach zwei Stunden von selbst aus.

Gestaltungsregeln: Lila gehört nur dem Agenten. Bewegung heißt „läuft“, ruhiges Licht heißt „Ergebnis“. Blinken nur, wenn du handeln musst. Muster statt nur Farbe, damit es auch bei Rot-Grün-Schwäche funktioniert.

## Architektur

```
Claude Code ─(Hook)──────┐
Codex/Gemini ─(Hook)─────┤─► bridge/  (Python, läuft auf dem PC) ─WebSocket─► ESP32 + LED-Ring
GitHub Actions ─(Poll)───┘      ├─► KI-Analyse: Ollama lokal (kostenlos) / Gemini / OpenAI / Claude
                                └─► simulator/  (Browser, gleiches Protokoll, zeigt die Erklärung)
```

Der Mikrocontroller zeigt nur an. Logik, Schlüssel und KI bleiben auf dem PC: Das hält die Firmware klein und das Projekt sicher.

| Ordner | Inhalt |
|---|---|
| [`protocol/`](protocol/schema.json) | Nachrichtenformat (JSON-Schema) |
| [`bridge/`](bridge/) | Statusmaschine, Hooks, GitHub-Polling, KI-Analyse, Tests |
| [`simulator/`](simulator/index.html) | Web-Vorschau der LED, ersetzt die Hardware beim Entwickeln |
| [`firmware/`](firmware/) | PlatformIO, für ESP32 (Standard), ESP32-C3 und ESP8266, mit LED-Ring (Standard), LED-Band oder einzelner RGB-LED |
| [`examples/`](examples/claude-settings.json) | Hook-Konfiguration für Claude Code |

## Schnellstart

Repo herunterladen ([ZIP](https://github.com/DEB-Daniel/Agent-Light/archive/refs/heads/main.zip) oder `git clone`), dann:

- **Windows:** `start.bat` doppelklicken
- **Linux/macOS:** `sh start.sh`

Beim ersten Mal richtet das Skript alles ein (1 bis 2 Minuten), danach öffnet sich der Simulator im Browser. Nötig ist [uv](https://docs.astral.sh/uv/getting-started/installation/) (holt sich Python selbst) oder [Python 3.11+](https://www.python.org/downloads/).

Für Fortgeschrittene, von Hand mit uv (so arbeiten wir auch im Studium):

```bash
uv sync                          # Python, Bridge, Tests und Jupyter in .venv
cd bridge && uv run agent-light  # http://localhost:8787 öffnet den Simulator
uv run pytest                    # alle Tests
```

Ohne uv geht auch `pip install -r bridge/requirements.txt` und `python -m agent_light` im Ordner `bridge/`.

KI-Tool verbinden: `verbinden.bat` doppelklicken (Linux/macOS: `sh verbinden.sh`). Das findet Claude Code, Codex (ChatGPT) und Antigravity (Gemini) auf deinem PC und trägt die Hooks ein, deine Einstellungen bleiben erhalten. Ab jetzt leuchtet der Simulator, sobald dein Agent arbeitet oder dich fragt. Schritt für Schritt für jedes Tool: [Bauanleitung, Schritt 2](docs/ANLEITUNG.md#2-einen-agenten-verbinden-optional).

Mit Lampe im WLAN: Firmware [im Browser flashen](https://deb-daniel.github.io/Agent-Light/flash/), WLAN dort eintragen, im Simulator auf „Erlauben“ klicken. Die Lampe findet die Bridge von selbst, kein Token abtippen. Einstellungen wie Repos und KI-Anbieter stehen in `bridge/.env` (Vorlage: `.env.example`).

Bonus: Claude kann das Licht auch selbst steuern, über MCP, eine Art Steckdose, mit der KI-Assistenten Werkzeuge benutzen. Den Befehl dafür (`claude mcp add …`) gibt `verbinden.bat` am Ende fertig aus, dann kann Claude dich mit lila Licht rufen, wenn es eine Entscheidung braucht.

Wie gut ist die KI? `uv run python -m agent_light.eval` legt ihr 20 typische Build-Fehler vor und zählt, wie oft sie die Ursache richtig erkennt. So lassen sich Modelle ehrlich vergleichen.

Kostenlose KI: [Ollama](https://ollama.com) installieren, `ollama pull qwen2.5:3b` (stärkerer PC: `qwen2.5:7b`, meist genauer), fertig. Kein API-Key (Zugangsschlüssel für einen Online-Dienst) nötig.

Hardware mit Schaltplänen für LED-Ring (Standard) und RGB-LED: siehe [Bauanleitung](docs/ANLEITUNG.md).

## Was hat das mit einem Studium zu tun?

Du programmierst gern, willst aber auch, dass am Ende etwas auf dem Tisch steht? Dafür ist **[Digital Engineering (B.Eng.)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)** da: Informatik, Elektrotechnik und Mechatronik in einem Studium. Vieles, was in Agent Light steckt, kommt dort dran:

| Im Bausatz | Im Studium | Fächer |
|---|---|---|
| 20 LEDs, Widerstände, Schaltplan | Strom und Spannung berechnen, Schaltungen verstehen | Elektrotechnik 1 und 2 (1. und 2. Semester) |
| Bridge in Python, Tests, Pull Requests | Programmieren, testen, mit GitHub im Team arbeiten | Informatik 1 und 2, Produktentwicklung 1 (ab dem 1. Semester) |
| ESP32 spricht über WLAN mit dem PC | Geräte vernetzen, Daten austauschen | Technische Informatik (3. Semester) |
| Gehäuse in CAD, 3D-Druck | Bauteile konstruieren | Konstruieren und Entwerfen 1 und 2 (2. und 3. Semester) |
| KI erklärt Build-Fehler, 20 Testfälle | KI einsetzen, testen und überwachen | KI & Data Analytics 1, KI-Systeme (5. und 6. Semester) |
| Lichtsprache, Farben, Bedienung | Technik so gestalten, dass Menschen sie verstehen | NutzerInnenverhalten (5. Semester) |

Mathe und Physik gehören auch dazu, das sagen wir lieber gleich. Dafür gibt es im 5. und 6. Semester eigene digitale Projekte und davor ein ganzes Praxissemester.

**Eckdaten:** 7 Semester, Hochschule Esslingen, Campus Göppingen, Vertiefung in Informatik, Robotik oder Medizintechnik. Kein NC, kein Auswahlverfahren: Du schreibst dich direkt ein, fürs Wintersemester ab Ende April. Die genauen Fristen stehen auf der [Studiengangsseite](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng).

**Neugierig?** Bring deine Lampe zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) mit, frag die [Studienberatung](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/studienorientierung/studienberatung) oder schreib uns ein [Issue](https://github.com/DEB-Daniel/Agent-Light/issues), gern mit dem Link zu deinem Repo. Ein Issue ist ein Beitrag auf GitHub (kostenloses Konto nötig), wir antworten.

## Entwicklung

Issues, Branches, Pull Requests und CI: siehe [CONTRIBUTING.md](CONTRIBUTING.md). Der Fahrplan steht in den [Meilensteinen](https://github.com/DEB-Daniel/Agent-Light/milestones).

Lizenz: [MIT](LICENSE). Du darfst alles benutzen, ändern und weitergeben.
