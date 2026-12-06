# Bau-Anleitung

In vier Schritten von „nichts“ zu „mein KI-Agent ruft mich mit Licht“, allein zu Hause. Schritt 1 bis 3 gehen ohne Hardware und ohne Geld.

| Schritt | Was | Zeit |
|---|---|---|
| 1 | Simulator ausprobieren | 2 min |
| 2 | Claude Code verbinden (optional) | 5 min |
| 3 | KI-Fehleranalyse mit Ollama | 15 min |
| 4 | Hardware: LED-Ring anschließen und flashen | ein Abend |

---

## 1. Simulator ausprobieren

Ohne Installation: die [Live-Demo](https://deb-daniel.github.io/agent-tower/simulator/) öffnen und auf „Demo abspielen“ klicken.

Lokal mit Bridge: [uv](https://docs.astral.sh/uv/getting-started/installation/) installieren (Windows: `winget install astral-sh.uv`), es holt sich Python selbst. Alternativ [Python 3.11 oder neuer](https://www.python.org/downloads/) (Windows: „Add python.exe to PATH“ anhaken). Dann das Repo herunterladen, als [ZIP](https://github.com/DEB-Daniel/agent-tower/archive/refs/heads/main.zip) oder mit `git clone https://github.com/DEB-Daniel/agent-tower`, und starten:

- **Windows:** im entpackten Ordner auf `start.bat` doppelklicken
- **Linux/macOS:** im Terminal im Ordner `sh start.sh`

Beim ersten Mal wird eine Python-Umgebung eingerichtet (1 bis 2 Minuten), danach öffnet sich der Browser von selbst.

<details><summary>Lieber von Hand?</summary>

Mit uv:

```bash
cd agent-tower
uv sync
cd bridge
uv run agent-light
```

Ohne uv:

```bash
cd agent-tower/bridge
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m agent_light
```

Unter Windows heißt der Befehl manchmal `py` statt `python`.
</details>

Dann http://localhost:8787 öffnen. Oben rechts steht „mit Bridge verbunden“.

## 2. Claude Code verbinden (optional)

[Claude Code](https://claude.com/claude-code) braucht ein kostenpflichtiges Claude-Abo. Hast du keins, überspring diesen Schritt: Alles andere funktioniert trotzdem, und unten steht, wie du das Licht aus eigenen Skripten steuerst.

Claude Code kann bei jedem Schritt eine kleine Nachricht an die Bridge schicken (*Hooks*). Ein Befehl trägt sie ein (im Ordner `bridge/`; ohne uv: venv aktivieren und `uv run` weglassen):

```bash
uv run python -m agent_light.install_hooks             # für alle Projekte
uv run python -m agent_light.install_hooks --project . # oder nur für ein Projekt
```

Deine bisherigen Einstellungen bleiben erhalten, vorher wird eine Sicherung `.bak` angelegt. Austragen geht mit `--remove`. Wer lieber selbst schaut: [`examples/claude-settings.json`](../examples/claude-settings.json) zeigt, was eingetragen wird.

Test: Claude Code starten, eine Aufgabe geben. Der Simulator wird lila gedimmt. Fragt Claude nach einer Erlaubnis, atmet das Licht lila.

**Gemini CLI statt Claude?** Geht auch, und [Gemini CLI](https://github.com/google-gemini/gemini-cli) ist mit Google-Konto kostenlos:

```bash
uv run python -m agent_light.install_hooks --gemini
```

Lila atmet dann, wenn Gemini um Erlaubnis für ein Werkzeug fragt. Brichst du die Frage mit Esc ab, meldet Gemini das nicht: Dann atmet das Licht weiter, bis du die nächste Aufgabe gibst oder kurz den Taster drückst. Beide Agenten gleichzeitig sind kein Problem, jeder bekommt eine eigene Quelle.

**Bonus:** Claude soll dich selbst rufen können, wenn es eine Entscheidung braucht:

```bash
claude mcp add --scope user agent-light -- "<Pfad zu Python>" -m agent_light.mcp_server
```

Den fertigen Befehl mit dem richtigen Python-Pfad gibt `install_hooks` am Ende aus: einfach kopieren. `--scope user` macht das Werkzeug in allen deinen Projekten verfügbar.

**Ohne Claude Code:** Jedes Programm kann das Licht steuern, zum Beispiel ein eigenes Skript, ein anderer Agent oder ein Cronjob:

```bash
curl -X POST localhost:8787/events -H "Content-Type: application/json" \
     -d '{"source":"mein-skript","state":"agent_waiting","detail":"Kaffee ist fertig"}'
```

Unter Windows (PowerShell):

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8787/events -ContentType application/json `
  -Body '{"source":"mein-skript","state":"agent_waiting","detail":"Kaffee ist fertig"}'
```

Mit `"state":"idle"` geht es wieder aus. Alle Zustände stehen in [`states.py`](../bridge/agent_light/states.py).

### Sprachansage

Der ESP hat keinen Lautsprecher, dein PC schon. Wartet ein Agent auf dich, ist er fertig oder ist ein Build kaputt, sagt der PC das an („fertig“ nur nach mindestens 30 Sekunden Arbeit, damit nicht jede kurze Antwort angesagt wird), zum Beispiel „Claude wartet auf dich, agent-tower.“ Das ist ab Werk an und nutzt die Stimme deines Betriebssystems (Windows und macOS haben eine eingebaut, unter Linux `sudo apt install speech-dispatcher`). Ausprobieren:

```bash
uv run python -m agent_light.sinks_voice
```

Ausschalten mit `AGENT_LIGHT_VOICE=off` in `bridge/.env`. Im Fokus-Modus (Taster lang drücken) sagt er nur noch „wartet“ und „Build kaputt“.

**Amazon Echo:** Am einfachsten koppelst du den Echo per Bluetooth mit dem PC („Alexa, koppeln“, dann am PC verbinden). Dann kommt die Ansage aus dem Echo. Den Leuchtring kann man leider nicht ansteuern, Amazon gibt ihn nicht frei. Ohne Bluetooth geht es nur über den Fremddienst [Voice Monkey](https://voicemonkey.io) (Konto nötig, je nach Tarif kostenpflichtig): Skill aktivieren, Gerät anlegen und `VOICEMONKEY_TOKEN` und `VOICEMONKEY_DEVICE` eintragen.

## 3. KI-Fehleranalyse mit Ollama (kostenlos, lokal)

1. [Ollama](https://ollama.com) installieren, dann `ollama pull qwen2.5:7b` (ca. 5 GB; schwächerer Rechner: `qwen2.5:3b`).
2. In `bridge/` die Datei `.env.example` nach `.env` kopieren und eintragen:
   ```
   AGENT_LIGHT_REPOS=dein-name/dein-repo
   OLLAMA_MODEL=qwen2.5:7b
   ```
3. Bridge neu starten. Wird ein Build rot, holt die Bridge das Log, lässt es von der KI erklären und färbt das Licht rot (oder orange, wenn der Test nur manchmal fehlschlägt).
4. Wie gut ist dein Modell? `uv run python -m agent_light.eval` prüft typische CI-Fehler und zeigt die Trefferquote.
   Zum Vergleich, gemessen im Dezember 2026 auf einem Laptop mit 4-GB-Grafikkarte (RTX 3050 Ti): `qwen2.5:7b` erkennt 19 von 20 Fällen richtig und braucht etwa 20 Sekunden pro Log, beim ersten Mal rund eine Minute, weil das Modell erst geladen wird. Daneben lag es nur bei einer Race-Condition: Die hielt es für einen normalen Testfehler statt für „flaky“.

> **Laptop zu schwach oder zu wenig Platz?** `qwen2.5:3b` braucht nur ca. 2 GB und ist schneller, trifft aber seltener. Oder du nimmst das kostenlose Kontingent von Google Gemini: Schlüssel bei [Google AI Studio](https://aistudio.google.com/apikey) holen und in `.env` `AGENT_LIGHT_LLM=gemini` und `GEMINI_API_KEY=...` eintragen. Standard ist `gemini-3.5-flash-lite`, mit `GEMINI_MODEL=gemini-3.8-flash` nimmst du das stärkere Modell (gratis nur bis Ende 2026). Dann gehen die Logs allerdings an Google, und im kostenlosen Kontingent darf Google sie zum Verbessern seiner Produkte nutzen.
>
> **Kein eigenes Repo mit roten Builds?** Leg dir ein Test-Repo mit einem absichtlich kaputten Test an, oder probier die KI direkt mit `uv run python -m agent_light.eval` aus.

Optional: Erklärung auch auf Discord. Im Discord-Kanal unter *Integrationen → Webhooks* eine URL erstellen und als `DISCORD_WEBHOOK_URL` in `.env` eintragen.

## 4. Hardware

### Teile

Standard ist ein **LED-Ring**: drei Kabel, kein Widerstand, und er zeigt Agent und Build gleichzeitig (eine Hälfte Agent, die andere Build). Die einzelne RGB-LED ist die Minimal-Variante, sie zeigt immer nur das Wichtigste.

| Teil | Anzahl | Hinweis |
|---|---|---|
| ESP32-C3 (empfohlen) oder ESP8266 (z. B. D1 mini) | 1 | auf **„Stiftleisten angelötet“** achten, sonst sind 2 × 8 Lötpunkte nötig. Dazu ein USB-Kabel, das Daten überträgt |
| **WS2812-Ring** (Standard) | 1 Ring, 8 LEDs | mit angelöteten Kabeln kaufen. Zusammen mit vorgelöteten Stiftleisten ist alles **lötfrei** |
| Widerstand 330 Ω | 1 | optional, schützt die Datenleitung |
| Taster | 1 | optional, die BOOT-Taste am Board geht auch |
| Steckbrett, Jumper-Kabel | | |
| *Minimal-Variante:* RGB-LED, gemeinsame Kathode | 1 | + 3 Widerstände 220 Ω |

Kosten: etwa 5 € bei Bestellung aus China (2 bis 4 Wochen Lieferzeit), etwa 10 bis 15 € bei schnellen Händlern. Ein Gehäuse mit Diffusor zum Drucken ist in Arbeit ([#10](https://github.com/DEB-Daniel/agent-tower/issues/10)).

**Einkaufsliste** (Suchlinks, weil sich Angebote ständig ändern):

| Was | Suchbegriff | Achte auf |
|---|---|---|
| ESP32-C3 Super Mini | [eBay](https://www.ebay.de/sch/i.html?_nkw=ESP32-C3+Super+Mini) · [Amazon](https://www.amazon.de/s?k=ESP32-C3+Super+Mini) · [AliExpress](https://de.aliexpress.com/w/wholesale-ESP32-C3-Super-Mini.html) | USB-C, „Stiftleisten gelötet“ (sonst selbst löten), 4 MB Flash |
| LED-Ring 8 LEDs | [eBay](https://www.ebay.de/sch/i.html?_nkw=WS2812B+Ring+8+LED) · [Amazon](https://www.amazon.de/s?k=WS2812B+Ring+8+LED) · [AliExpress](https://de.aliexpress.com/w/wholesale-WS2812B-ring-8.html) | WS2812B oder SK6812, 5 V. Lötfrei nur mit **angelöteten Kabeln mit Dupont-Steckern** (Suchbegriff „mit Kabel“ ergänzen). Sonst 3 Drähte anlöten, die einfachste Lötarbeit, die es gibt |
| Jumper-Kabel Buchse–Buchse | [eBay](https://www.ebay.de/sch/i.html?_nkw=Jumper+Kabel+female+female) | 3 Stück reichen, ohne Steckbrett direkt Board an Ring |
| USB-C-Kabel | hast du wahrscheinlich | muss **Daten** übertragen, nicht nur laden |
| *optional:* Widerstand 330 Ω | [eBay](https://www.ebay.de/sch/i.html?_nkw=Widerstand+330+Ohm) | nur, falls der Ring flackert (vor DIN) |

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

**Am einfachsten: im Browser.** Auf der [Flash-Seite](https://deb-daniel.github.io/agent-tower/flash/) Board einstecken, Variante wählen, auf „Auf das Board spielen“ klicken und danach WLAN-Name und Passwort eingeben. Dann die Bridge starten und im Simulator das neue Gerät **erlauben**. Keine Installation, kein `config.h`, keine IP.

**Selbst bauen** (wenn du die Firmware ändern willst):

1. [PlatformIO](https://platformio.org/install/cli) installieren (oder die VS-Code-Erweiterung).
2. `firmware/src/config.example.h` nach `config.h` kopieren und WLAN-Name und Passwort eintragen.
3. IP und Token des PCs: Beides zeigt die Bridge beim Start im Terminal an (`Im WLAN unter 192.168.… Gerät mit config.h: BRIDGE_TOKEN "…"`). Das Token erzeugt sie beim ersten Start selbst und merkt es sich in `bridge/.env`.
4. Flashen:
   ```bash
   cd firmware
   pio run -e esp32c3 -t upload
   ```
   Für die einzelne RGB-LED in `platformio.ini` bei `build_flags` die Zeile `-DLED_RGB` einkommentieren, für einen größeren Ring `-DLED_COUNT=12`. Für den ESP8266 `-e esp8266` statt `-e esp32c3`.
5. `pio device monitor` zeigt, ob das WLAN verbunden ist. Ohne WLAN blinkt die LED weiß, mit WLAN aber ohne Bridge atmet sie weiß.

Wird das Board nicht gefunden:
- **Windows:** Beim D1 mini (ESP8266) fehlt oft der CH340-Treiber. Beim ESP32-C3 reicht der eingebaute Treiber.
- **Linux:** Dich zur Gruppe `dialout` hinzufügen (`sudo usermod -aG dialout $USER`, dann neu anmelden).
- **Upload hängt:** BOOT-Taste gedrückt halten, kurz RESET drücken, BOOT loslassen, nochmal hochladen.
- Manche USB-Kabel laden nur und übertragen keine Daten. Anderes Kabel probieren.

## Geschafft, und jetzt?

Du hast gerade Elektronik, Firmware, eine Web-Schnittstelle, CI und KI zu einem Gerät verbunden. Genau das ist **Digital Engineering**.

- Eigene Animation bauen: [Notebook 2](../notebooks/02_animation.ipynb)
- Etwas verbessern: [Issues](https://github.com/DEB-Daniel/agent-tower/issues), wie es geht steht in [CONTRIBUTING](../CONTRIBUTING.md)
- Neugierig aufs Studium? [Digital Engineering an der Hochschule Esslingen](https://www.hs-esslingen.de/digital-engineering), Campus Göppingen

## Häufige Probleme

| Problem | Lösung |
|---|---|
| LED blinkt dauerhaft weiß | Kein WLAN. Name und Passwort nochmal über die Flash-Seite (oder `config.h`) eingeben. Der ESP kann nur 2,4-GHz-WLAN. |
| LED atmet dauerhaft weiß | WLAN ok, aber keine Bridge. Läuft die Bridge (`start.bat`)? Windows fragt beim ersten Start nach der Firewall: „Private Netzwerke“ erlauben. Mit fester IP in `config.h`: PC-IP prüfen (sie kann sich nach einem Router-Neustart ändern). |
| „Erlauben“ erscheint nicht im Simulator | Simulator unter `http://localhost:8787` öffnen. Findet der ESP die Bridge nicht (mDNS wird von manchen Routern blockiert), die PC-IP als `BRIDGE_HOST` in `config.h` eintragen. |
| Nach dem Neu-Flashen kommt das Gerät nicht mehr rein | Normal: Es hat einen neuen Schlüssel. Im Simulator erscheint es wieder mit „Erlauben“. Vergleiche den Code mit dem im seriellen Monitor. |
| Simulator bleibt im „Browser-Modus“ | Bridge läuft nicht oder unter anderem Port. `start.bat` bzw. `start.sh` starten. |
| Claude Code ändert das Licht nicht | Claude Code nach `install_hooks` neu starten. Läuft die Bridge auf einem anderen Port? Dann `--url` angeben. |
| Farben vertauscht | RGB-LED anders belegt: Pins in `config.h` tauschen. Ring: `NEO_GRB` in `led_driver.h` auf `NEO_RGB` ändern. |
| LED leuchtet gar nicht | Gemeinsame Anode statt Kathode? `RGB_COMMON_ANODE 1` setzen. |
| KI-Analyse sehr langsam | Kleineres Modell nehmen (`qwen2.5:3b`) oder Gemini-Gratiskontingent nutzen (`AGENT_LIGHT_LLM=gemini`). |
