# Architecture Communication Canvas: Agent Light

Nach dem [Architecture Communication Canvas](https://canvas.arc42.org/) (arc42). Eine Seite, die das ganze System erklärt.

| | |
|---|---|
| **Wertversprechen** | Du merkst sofort, wenn dein KI-Agent dich braucht oder dein Build kaputt ist, ohne ständig auf den Bildschirm zu schauen. Bei rotem Build sagt dir eine lokale KI, warum. |
| **Stakeholder** | Linus (Hobby-Entwickler, nutzt Claude Code und GitHub), DEB-Team (baut und betreut den Bausatz), Studieninteressierte, die den Bausatz allein zu Hause nachbauen, Hochschule (will DEB bekannter machen) |
| **Kernfunktionen** | Agent-Status anzeigen (arbeitet, wartet, fertig) · Build-Status anzeigen (läuft, grün, rot, flaky) · KI-Fehleranalyse mit festem Antwortformat · Quittieren per Taster, Fokus-Modus · Nachricht auf Discord |
| **Qualitätsziele** | 1. Einfach: erstes Leuchten in 5 Minuten, ohne Hardware und ohne API-Key · 2. Kostenlos: Standard ist Ollama lokal · 3. Verständlich: eindeutige Lichtsprache, auch bei Rot-Grün-Schwäche · 4. Sicher: keine Schlüssel auf dem Mikrocontroller, Bridge greift nie in Claude Code ein |
| **Kontext** | Eingänge: Claude Code (HTTP-Hooks), GitHub Actions (REST-API), Taster. Ausgänge: LED am ESP, Web-Simulator, Discord-Webhook. KI: Ollama / Gemini / OpenAI / Claude |
| **Kernentscheidungen** | Logik auf dem PC, ESP zeigt nur an (ESP8266 hat zu wenig Speicher für HTTPS) · GitHub per Polling statt Webhook (funktioniert hinter jedem Router) · WebSocket im Heimnetz · Bridge schickt Zustände, das Gerät rendert die Animation selbst · KI-Anbieter austauschbar |
| **Technologien** | Python 3.12, FastAPI, httpx, pydantic, pytest, ruff · C++ mit Arduino-Framework, PlatformIO, ArduinoJson, WebSockets, Adafruit NeoPixel · ESP32-C3 (Ziel), ESP8266 (Fallback) · GitHub Actions |
| **Bausteine** | `engine` (Prioritäten, Ablaufzeiten, Taster) · `sources` (Claude-Hooks, GitHub) · `ai` (Log-Filter, Analyse, Anbieter) · `sinks` (Discord) · `server` (HTTP + WebSocket) · `simulator` · `firmware` (LED-Treiber, Animationen) · `protocol` (JSON-Schema) |
| **Risiken / offen** | Firmware noch nicht auf echter Hardware getestet (#6, #7) · Hürden beim Selbermachen zu Hause: Flashen, WLAN, feste IP der Bridge · kleine lokale Modelle treffen nicht immer (Laptop-Test: 10 von 15 mit qwen2.5:7b, #5) · WS2812 am ESP8266 kann bei WLAN-Last flackern |

## Überblick

```mermaid
flowchart LR
  CC[Claude Code] -- HTTP-Hook --> B
  GH[GitHub Actions] -- Polling --> B
  subgraph PC
    B[Bridge<br/>Python] --> AI[KI-Analyse<br/>Ollama lokal]
  end
  B -- Webhook --> DC[Discord]
  B -- WebSocket --> ESP[ESP32-C3 + LED]
  B -- WebSocket --> SIM[Web-Simulator]
  ESP -- Taster --> B
```

## Ablauf: Build wird rot

```mermaid
sequenceDiagram
  participant GH as GitHub
  participant B as Bridge
  participant AI as Ollama
  participant L as LED
  participant D as Discord
  B->>GH: Läuft ein Build? (alle 30–90 s)
  GH-->>B: failure
  B->>L: rot, Doppelblitz
  B->>GH: Logs holen
  B->>AI: gefilterter Log + Verlauf
  AI-->>B: JSON {Kategorie, Ursache, Fix}
  B->>L: rot oder orange (flaky)
  B->>D: Erklärung
```
