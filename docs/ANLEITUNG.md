# Bau-Anleitung

In vier Schritten von „nichts“ zu „mein KI-Agent ruft mich mit Licht“. Schritt 1 und 2 gehen ohne Hardware.

| Schritt | Was | Zeit |
|---|---|---|
| 1 | Simulator ausprobieren | 2 min |
| 2 | Claude Code verbinden | 10 min |
| 3 | KI-Fehleranalyse mit Ollama | 15 min |
| 4 | Hardware: LED-Ring anschließen und flashen | 30 min |

---

## 1. Simulator ausprobieren

Ohne Installation: die [Live-Demo](https://deb-daniel.github.io/agent-tower/simulator/) öffnen und auf „Demo abspielen“ klicken.

Lokal mit Bridge (Python 3.11 oder neuer):

```bash
git clone https://github.com/DEB-Daniel/agent-tower
cd agent-tower/bridge
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m agent_light
```

Dann http://localhost:8787 öffnen. Oben rechts steht „mit Bridge verbunden“.

## 2. Claude Code verbinden

Claude Code kann bei jedem Schritt eine kleine Nachricht an die Bridge schicken (*Hooks*). Ein Befehl trägt sie ein (im Ordner `bridge/`, venv aktiv):

```bash
python -m agent_light.install_hooks             # für alle Projekte
python -m agent_light.install_hooks --project . # oder nur für ein Projekt
```

Deine bisherigen Einstellungen bleiben erhalten, vorher wird eine Sicherung `.bak` angelegt. Austragen geht mit `--remove`. Wer lieber selbst schaut: [`examples/claude-settings.json`](../examples/claude-settings.json) zeigt, was eingetragen wird.

Test: Claude Code starten, eine Aufgabe geben. Der Simulator wird lila gedimmt. Fragt Claude nach einer Erlaubnis, atmet das Licht lila.

**Bonus:** Claude soll dich selbst rufen können, wenn es eine Entscheidung braucht:

```bash
claude mcp add agent-light -- python -m agent_light.mcp_server
```

## 3. KI-Fehleranalyse mit Ollama (kostenlos, lokal)

1. [Ollama](https://ollama.com) installieren, dann `ollama pull qwen2.5:7b` (ca. 5 GB; schwächerer Rechner: `qwen2.5:3b`).
2. In `bridge/` die Datei `.env.example` nach `.env` kopieren und eintragen:
   ```
   AGENT_LIGHT_REPOS=dein-name/dein-repo
   OLLAMA_MODEL=qwen2.5:7b
   ```
3. Bridge neu starten. Wird ein Build rot, holt die Bridge das Log, lässt es von der KI erklären und färbt das Licht rot (oder orange, wenn der Test nur manchmal fehlschlägt).
4. Wie gut ist dein Modell? `python -m agent_light.eval` prüft typische CI-Fehler und zeigt die Trefferquote.

> **Im Workshop:** Nicht jeder lädt 5 GB. Ein starker Rechner im Raum startet Ollama mit `OLLAMA_HOST=0.0.0.0 ollama serve`, alle anderen tragen in `.env` nur `OLLAMA_URL=http://<IP-des-Rechners>:11434` ein.

Optional: Erklärung auch auf Discord. Im Discord-Kanal unter *Integrationen → Webhooks* eine URL erstellen und als `DISCORD_WEBHOOK_URL` in `.env` eintragen.

## 4. Hardware

### Teile

Standard ist ein **LED-Ring**: drei Kabel, kein Widerstand, und er zeigt Agent und Build gleichzeitig (links Agent, rechts CI). Die einzelne RGB-LED ist die Minimal-Variante, sie zeigt immer nur das Wichtigste.

| Teil | Anzahl | Hinweis |
|---|---|---|
| ESP32-C3 (empfohlen) oder ESP8266 (z. B. D1 mini) | 1 | mit Stiftleisten, und ein USB-Kabel, das Daten überträgt |
| **WS2812-Ring** (Standard) | 1 Ring, 8 LEDs | am besten mit angelöteten Kabeln kaufen, dann ist alles **lötfrei** |
| Widerstand 330 Ω | 1 | optional, schützt die Datenleitung |
| Taster | 1 | optional, die BOOT-Taste am Board geht auch |
| Steckbrett, Jumper-Kabel | | |
| *Minimal-Variante:* RGB-LED, gemeinsame Kathode | 1 | + 3 Widerstände 220 Ω |

Kosten: etwa 5 € für Board und Ring. Ein Gehäuse mit Diffusor kann man drucken (siehe Issue #10).

### Standard: LED-Ring

![Schaltplan LED-Ring](img/schaltplan-streifen.svg)

| Signal | ESP32-C3 | ESP8266 (D1 mini) |
|---|---|---|
| Daten (DIN) | GPIO 7 | D2 (GPIO 4) |
| 5 V | 5V / VBUS | 5V |
| GND | GND | GND |

Auf die Beschriftung achten: Daten gehen in **DIN** (oder IN), nicht in DOUT. Bei 8 bis 12 LEDs über USB brauchst du keinen Kondensator. Die Firmware begrenzt die Helligkeit, damit USB reicht (`STRIP_MAX_BRIGHTNESS`). Mehr als 16 LEDs brauchen ein eigenes 5-V-Netzteil.

> Der ESP liefert 3,3 V auf der Datenleitung, der Ring erwartet eigentlich mehr. Mit kurzen Kabeln klappt das fast immer. Flackert es, hilft der 330-Ω-Widerstand vor DIN oder ein Pegelwandler (74AHCT125).

### Minimal-Variante: eine RGB-LED

![Schaltplan RGB-LED](img/schaltplan-rgb-led.svg)

| Signal | ESP32-C3 | ESP8266 (D1 mini) |
|---|---|---|
| Rot | GPIO 3 | D6 (GPIO 12) |
| Grün | GPIO 4 | D7 (GPIO 13) |
| Blau | GPIO 5 | D5 (GPIO 14) |
| Taster | GPIO 9 (BOOT-Taste) | D3 (GPIO 0, FLASH-Taste) |

Das längste Bein der LED ist die gemeinsame Kathode und kommt an GND. Hast du eine LED mit gemeinsamer Anode (längstes Bein an 3,3 V), in `config.h` `RGB_COMMON_ANODE 1` setzen.

### Flashen

1. [PlatformIO](https://platformio.org/install/cli) installieren (oder die VS-Code-Erweiterung).
2. `firmware/src/config.example.h` nach `config.h` kopieren. WLAN, die IP deines PCs und ein Token eintragen.
3. In `bridge/.env` dasselbe Token als `AGENT_LIGHT_TOKEN` setzen. Ohne Token ist die Bridge aus Sicherheitsgründen nur auf dem PC selbst erreichbar. Auf dem PC selbst (Claude-Hooks, Simulator, Skripte) brauchst du das Token nirgends einzutragen.
4. Flashen:
   ```bash
   cd firmware
   pio run -e esp32c3 -t upload
   ```
   Für die einzelne RGB-LED in `platformio.ini` bei `build_flags` die Zeile `-DLED_RGB` einkommentieren, für einen größeren Ring `-DLED_COUNT=12`. Für den ESP8266 `-e esp8266` statt `-e esp32c3`.
5. `pio device monitor` zeigt, ob das WLAN verbunden ist. Die LED blinkt weiß, bis die Bridge erreichbar ist.

## Häufige Probleme

| Problem | Lösung |
|---|---|
| LED blinkt dauerhaft weiß | Keine Verbindung zur Bridge. PC-IP in `config.h` prüfen, Token gleich? Firewall erlaubt Port 8787? |
| Simulator bleibt im „Browser-Modus“ | Bridge läuft nicht oder unter anderem Port. `python -m agent_light` im Ordner `bridge/` starten. |
| Claude Code ändert das Licht nicht | Hooks in der falschen Datei, oder Token gesetzt, aber nicht in der Shell exportiert, aus der Claude startet. |
| Farben vertauscht | RGB-LED anders belegt: Pins in `config.h` tauschen. Ring: `NEO_GRB` in `led_driver.h` auf `NEO_RGB` ändern. |
| LED leuchtet gar nicht | Gemeinsame Anode statt Kathode? `RGB_COMMON_ANODE 1` setzen. |
| KI-Analyse sehr langsam | Kleineres Modell nehmen (`qwen2.5:3b`) oder Gemini-Gratiskontingent nutzen (`AGENT_LIGHT_LLM=gemini`). |
