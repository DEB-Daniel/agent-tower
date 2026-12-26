# Bauanleitung

In vier Schritten von „nichts“ zu „mein KI-Agent ruft mich mit Licht“, allein zu Hause. Schritt 1 bis 3 gehen ohne Hardware und ohne Geld, in Schritt 2 nimmst du dafür das kostenlose Antigravity von Google.

| Schritt | Was | Zeit |
|---|---|---|
| 1 | Simulator ausprobieren | 2 min |
| 2 | Einen Agenten verbinden: Claude, ChatGPT (Codex) oder Gemini (Antigravity), optional | 5 min |
| 3 | KI-Fehleranalyse mit Ollama | 15 min |
| 4 | Hardware: LED-Ring anschließen und flashen | ein Abend |

---

## 1. Simulator ausprobieren

Ohne Installation: die [Live-Demo](https://deb-daniel.github.io/Agent-Light/simulator/) öffnen und auf „Demo abspielen“ klicken.

Lokal mit Bridge: [uv](https://docs.astral.sh/uv/getting-started/installation/) installieren (Windows: `winget install astral-sh.uv`), es holt sich Python selbst. Alternativ [Python 3.11 oder neuer](https://www.python.org/downloads/) (Windows: „Add python.exe to PATH“ anhaken). Dann das Repo herunterladen, als [ZIP](https://github.com/DEB-Daniel/Agent-Light/archive/refs/heads/main.zip) oder mit `git clone https://github.com/DEB-Daniel/Agent-Light`, und starten:

- **Windows:** im entpackten Ordner auf `start.bat` doppelklicken
- **Linux/macOS:** im Terminal im Ordner `sh start.sh`

Beim ersten Mal wird eine Python-Umgebung eingerichtet (1 bis 2 Minuten), danach öffnet sich der Browser von selbst.

<details><summary>Lieber von Hand?</summary>

Mit uv:

```bash
cd Agent-Light
uv sync
cd bridge
uv run agent-light
```

Ohne uv:

```bash
cd Agent-Light/bridge
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m agent_light
```

Unter Windows heißt der Befehl manchmal `py` statt `python`.
</details>

Dann http://localhost:8787 öffnen. Oben rechts steht „mit Bridge verbunden“.

## 2. Einen Agenten verbinden (optional)

Dein KI-Tool kann bei jedem Schritt eine kleine Nachricht an die Bridge schicken (*Hooks*). Du musst dafür nichts programmieren: Ein Doppelklick trägt alles ein.

| Tool | Was es kostet (Stand Dezember 2026) | Anleitung |
|---|---|---|
| **Claude Code** | Claude-Abo ab Pro, im kostenlosen Konto nicht enthalten | [Claude](#claude-claude-code) |
| **Codex** (ChatGPT) | im Terminal ab ChatGPT Plus, in der Desktop-App nach und nach auch kostenlos | [ChatGPT](#chatgpt-codex) |
| **Antigravity** (Gemini) | kostenlos mit privatem Google-Konto | [Gemini](#gemini-antigravity) |

Kein KI-Tool? Überspring den Schritt, alles andere funktioniert trotzdem. Die normalen Chats auf claude.ai, chatgpt.com und gemini.google.com können keine Hooks, das Licht zeigt sie nicht an.

### So geht es, für alle drei gleich

1. **KI-Tool installieren** und einmal starten, damit du angemeldet bist. Die Befehle stehen unten beim jeweiligen Tool.
2. **Agent Light starten:** `start.bat` doppelklicken (Linux/macOS: `sh start.sh`). Lass das Fenster offen.
3. **Verbinden:** `verbinden.bat` doppelklicken (Linux/macOS: `sh verbinden.sh`). Das Skript sucht die Tools auf deinem PC, verbindet alle, die es findet, und sagt dir, was noch fehlt.
4. **KI-Tool neu starten**, denn Hooks werden nur beim Start gelesen.
5. **Testen:** Gib dem Tool eine Aufgabe, zum Beispiel „Leg eine Datei hallo.txt an“.

Das solltest du sehen, auf der Lampe und im Simulator auf http://localhost:8787:

| Moment | Licht |
|---|---|
| Das Tool arbeitet | läuft gedimmt lila |
| Es fragt dich um Erlaubnis | atmet hell lila |
| Es ist fertig | blitzt grün |

Alle Farben stehen im [Farbplan](FARBPLAN.md). Mehrere Tools gleichzeitig sind kein Problem, jede Sitzung zählt für sich.

Deine bisherigen Einstellungen bleiben erhalten, vorher wird eine Sicherung `.bak` angelegt. Läuft Agent Light nicht, arbeitet dein KI-Tool normal weiter. Es zählen nur Sitzungen auf diesem PC. Für Claude in der Cloud gibt es einen Umweg, siehe [Cloud-Sitzungen](CLOUD.md).

### Claude (Claude Code)

1. Installieren, im Terminal:
   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```
   Linux/macOS: `curl -fsSL https://claude.ai/install.sh | bash`
2. Nur Windows: [Git for Windows](https://git-scm.com/download/win) installieren. Unsere Hooks laufen in dessen Git Bash.
3. `claude` eintippen und mit deinem Claude-Konto anmelden.
4. Agent Light starten, `verbinden.bat` doppelklicken, Claude Code neu starten.

Das gilt im Terminal und in der Desktop-App. Hast du etwas erlaubt, atmet das Licht weiter, bis dieser Schritt fertig ist: Claude Code meldet das Erlauben selbst nicht.

**Bonus:** Claude soll dich selbst rufen können, wenn es eine Entscheidung braucht? `verbinden.bat` gibt dafür am Ende einen fertigen Befehl aus (`claude mcp add …`). Einfach ins Terminal kopieren.

### ChatGPT (Codex)

1. Installieren, im Terminal:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
   ```
   Linux/macOS: `curl -fsSL https://chatgpt.com/codex/install.sh | sh`
2. `codex` eintippen und „Sign in with ChatGPT“ wählen.
3. Agent Light starten, `verbinden.bat` doppelklicken, Codex neu starten.
4. **Wichtig:** In Codex `/hooks` eingeben und die Hooks von Agent Light freigeben. Vorher führt Codex sie nicht aus. In der Desktop-App findest du das unter „Settings“, „Hooks“. Nötig ist das nur einmal, und nochmal, wenn du den Ordner von Agent Light verschiebst.

### Gemini (Antigravity)

Antigravity ist der Nachfolger der Gemini CLI. Die [Gemini CLI](https://github.com/google-gemini/gemini-cli) selbst geht seit Juni 2026 nicht mehr mit einem privaten Google-Konto, nur noch mit bezahltem API-Schlüssel oder Firmenlizenz. Wer so etwas hat: `verbinden.bat` erkennt auch sie.

1. Installieren, im Terminal:
   ```powershell
   irm https://antigravity.google/cli/install.ps1 | iex
   ```
   Linux/macOS: `curl -fsSL https://antigravity.google/cli/install.sh | bash`
2. `agy` eintippen und mit deinem Google-Konto anmelden.
3. Agent Light starten, `verbinden.bat` doppelklicken, Antigravity neu starten.

Für offene Erlaubnis-Fragen hat Antigravity keinen Hook. Agent Light nutzt dafür die Statuszeile im Terminal, dort steht dann „Agent Light“. In der Antigravity-App gibt es diese Statuszeile nicht: Dort siehst du nur „arbeitet“ und „fertig“. Hast du schon eine eigene Statuszeile, bleibt sie, und das Licht meldet keine Erlaubnis-Fragen.

### Was wir getestet haben

| Tool | arbeitet, fertig | fragt um Erlaubnis | Wie geprüft |
|---|---|---|---|
| Claude Code | ✓ | ✓ | täglich im Einsatz unter Windows |
| Codex CLI | ✓ | ✓ | echtes Programm, Windows und Linux |
| Antigravity CLI | ✓ | noch nicht mit dem echten Programm | echtes Programm, Windows und Linux |
| Gemini CLI | ✓ | ✓ | echtes Programm, Windows und Linux |

Codex, Antigravity und Gemini CLI prüft ein [automatischer Test](../.github/workflows/ki-tools.yml) jede Woche. Das Programm, die Hooks und die Bridge sind dabei echt, nur das Sprachmodell ist nachgespielt. Noch nicht getestet: ein echtes ChatGPT- oder Google-Konto, die Freigabe über `/hooks` in Codex (der Test überspringt sie), die Desktop-Apps von Codex und Antigravity und alles unter macOS. Klappt etwas bei dir nicht? Schreib uns ein [Issue](https://github.com/DEB-Daniel/Agent-Light/issues).

### Es leuchtet nicht?

| Was du siehst | Was hilft |
|---|---|
| „Kein KI-Tool gefunden“ | Das Tool installieren, einmal starten, dann `verbinden.bat` nochmal |
| „Agent Light läuft gerade nicht“ | `start.bat` doppelklicken und das Fenster offen lassen |
| Nichts passiert | Das KI-Tool ganz beenden und neu starten. Bei Codex `/hooks` prüfen |
| Claude Code unter Windows: nichts passiert | Git for Windows fehlt. Installieren, dann Claude Code neu starten |
| Simulator leuchtet, Lampe nicht | Es liegt an der Lampe, weiter mit [Schritt 4](#4-hardware) |
| Atmet weiter lila, obwohl nichts offen ist | Eine abgebrochene Frage meldet nicht jedes Tool. Die nächste Aufgabe oder „Licht zurücksetzen“ im Simulator (Taste 0) räumt auf |
| Ordner von Agent Light verschoben | `verbinden.bat` nochmal doppelklicken |

### Wieder trennen

Im Ordner von Agent Light ein Terminal öffnen und `.\verbinden.bat --remove` eintippen (Linux/macOS: `sh verbinden.sh --remove`). Das entfernt nur unsere Einträge.

<details><summary>Lieber von Hand oder nur für ein Projekt?</summary>

`verbinden.bat` startet diesen Befehl im Ordner `bridge/` (ohne uv: venv aktivieren und `uv run` weglassen):

```bash
uv run python -m agent_light.install_hooks            # alle gefundenen Tools
uv run python -m agent_light.install_hooks --codex    # nur eins: --claude, --codex, --antigravity, --gemini
uv run python -m agent_light.install_hooks --dry-run  # nur zeigen, nichts ändern
uv run python -m agent_light.install_hooks --claude --project "C:\Pfad\zu\deinem\Projekt"
```

| Tool | Datei |
|---|---|
| Claude Code | `~/.claude/settings.json`, Beispiel: [`examples/claude-settings.json`](../examples/claude-settings.json) |
| Codex | `~/.codex/hooks.json` |
| Antigravity | `~/.gemini/config/hooks.json` und die Statuszeile in `~/.gemini/antigravity-cli/settings.json` |
| Gemini CLI | `~/.gemini/settings.json` |
</details>

### Eigene Skripte

Jedes Programm kann das Licht steuern, zum Beispiel ein eigenes Skript, ein anderer Agent oder ein zeitgesteuerter Auftrag (Cronjob):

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

## 3. KI-Fehleranalyse mit Ollama (kostenlos, lokal)

1. [Ollama](https://ollama.com) installieren, dann `ollama pull qwen2.5:3b` (ca. 2 GB).
2. In `bridge/` die Datei `.env.example` nach `.env` kopieren und eintragen:
   ```
   AGENT_LIGHT_REPOS=dein-name/dein-repo
   OLLAMA_MODEL=qwen2.5:3b
   ```
3. Bridge neu starten. Wird ein Build rot, holt die Bridge das Log, lässt es von der KI erklären und zeigt die Erklärung im Simulator.
4. Wie gut ist dein Modell? `uv run python -m agent_light.eval` prüft typische CI-Fehler und zeigt die Trefferquote.
   Zum Vergleich: `qwen2.5:7b` hat auf einem Laptop mit 4-GB-Grafikkarte 19 von 20 Fällen richtig erkannt (Dezember 2026) und braucht etwa 20 Sekunden pro Log, beim ersten Mal rund eine Minute. Für das kleinere `qwen2.5:3b` haben wir noch keine Messung.

> **Stärkerer PC?** `qwen2.5:7b` braucht ca. 5 GB, ist langsamer und sollte dafür öfter treffen. In `.env` `OLLAMA_MODEL=qwen2.5:7b` eintragen.
>
> **Laptop zu schwach oder zu wenig Platz?** Nimm das kostenlose Kontingent von Google Gemini: Schlüssel bei [Google AI Studio](https://aistudio.google.com/apikey) holen und in `.env` `AGENT_LIGHT_LLM=gemini` und `GEMINI_API_KEY=...` eintragen. Standard ist `gemini-3.5-flash-lite`, stärker und ebenfalls gratis ist `GEMINI_MODEL=gemini-helium`. Die Logs gehen dann allerdings an Google, und im kostenlosen Kontingent darf Google sie zum Verbessern seiner Produkte nutzen.
>
> **Kein eigenes Repo mit roten Builds?** Leg dir ein Test-Repo mit einem absichtlich kaputten Test an, oder probier die KI direkt mit `uv run python -m agent_light.eval` aus.

## 4. Hardware

### Teile

Standard ist der **Grove-LED-Ring** mit 20 LEDs: ein Stecker, kein Löten, er passt ins gedruckte Gehäuse. Die einzelne RGB-LED ist die Minimal-Variante ohne Gehäuse.

> **Zum Gehäuse:** Die Druckdateien sind noch nicht veröffentlicht. Bis dahin leuchtet der Ring auch ohne. Ein Blatt weißes Papier davor macht das Licht weich.

Hast du etwas schon zu Hause, musst du es nicht kaufen. Ein Board reicht, im Gehäuse sitzt es in einer passenden Kassette.

| Teil | Anzahl | Amazon | Sonst | Achte auf |
|---|---|---|---|---|
| **Board A (empfohlen):** ESP32 30-Pin, USB-C | 1 | [ESP32 USB-C](https://www.amazon.de/dp/B0DB8CYQBS) | | ESP-WROOM-32, CH340C. Kein 38-Pin-Board, das passt nicht in die Kassette |
| **Board B:** Bambu Lab Multi-Function Controller Core (ESP32-C3) | 1 | | [Bambu Store](https://eu.store.bambulab.com/de/products/multi-function-controller-core-1pcs) | |
| **Board C:** D1 mini ESP8266, USB-C | 1 | [AZDelivery D1 Mini V4](https://www.amazon.de/-/en/AZDelivery-D1-Mini-Connection-Compatible/dp/B0D8WHG48C) | [BerryBase](https://www.berrybase.de/en/d1-mini-esp8266-development-board-usb-c) | Stiftleisten müssen gelötet werden |
| Seeed Grove RGB LED Ring, 20× WS2813 Mini | 1 | | [BerryBase](https://www.berrybase.de/en/seeed-grove-rgb-led-ring-20x-ws2813) | Grove-Kabel liegt bei |
| *alternativ zum Ring:* LED-Band WS2812B, 60 LED/m, 10 mm breit | 1 m | [BTF-Lighting IP30](https://www.amazon.de/BTF-LIGHTING-WS2812B-adressierbare-Streifen-NichtWasserdicht/dp/B01CDTED80) | | für den Band-Träger, 10 LEDs abschneiden. Kabel selbst anlöten oder Jumperkabel nehmen (hat man meist zu Hause) |
| Adapterkabel Grove → 4× Dupont-Buchse | 1 (5er-Pack) | [Seeed 5er-Pack](https://www.amazon.de/Bluetooth-Grove-4-polige-Buchse-Konvertierungskabel/dp/B01AD62W56) | [BerryBase](https://www.berrybase.de/seeed-grove-adapterkabel-4-pin-dupont-female-4-pin-grove-stecker-5er-pack) | verbindet Ring und Board ohne Löten |
| USB-C-Kabel | 1 | hast du wahrscheinlich | | muss **Daten** übertragen, nicht nur laden |
| *optional:* NFC-Sticker NTAG215, Ø 25 mm | 1 | [11er-Pack](https://amazon.de/NFC-Tag-NFC-Tag-Aufkleber-Speicher-kompatibel-NFC-Telefonen/dp/B07Q3763MT) | [BerryBase](https://www.berrybase.de/en/rfid/nfc-tags-ntag215-25mm-selbstklebend-weiss-10-stueck?c=88) | klebt innen an der Sockelwand |
| Gummifüße, rund, selbstklebend, Ø 10 × 3 mm | 4 | [Delock 50er-Pack](https://www.amazon.de/Delock-Gummif%C3%BC%C3%9Fe-selbstklebend-St%C3%BCck-schwarz/dp/B084K36TCJ) | | statt gedruckter TPU-Füße, passen in die Mulden im Boden |

**Minimal-Variante ohne Gehäuse:** RGB-LED mit gemeinsamer Kathode, 3 Widerstände 220 Ω, Steckbrett und Jumper-Kabel.

> Der 20er-Ring ist für alle drei Boards fertig eingestellt, auch auf der Flash-Seite im Browser. Ein kleinerer Ring leuchtet auch, für saubere Bewegungen trägst du seine LED-Anzahl in `lampe.ini` ein.

### Standard: LED-Ring

![Schaltplan LED-Ring](img/schaltplan-streifen.svg)

| Signal | ESP32 (30-Pin) | ESP32-C3 | ESP8266 (D1 mini) |
|---|---|---|---|
| Daten (DIN) | GPIO 4 (D4) | GPIO 7 | D2 (GPIO 4) |
| 5 V | VIN (5 V vom USB) | 5V / VBUS | 5V |
| GND | GND | GND | GND |

Auf die Beschriftung achten: Daten gehen in **DIN** (oder IN), nicht in DOUT. Einen Kondensator brauchst du über USB nicht, denn die Firmware begrenzt den Strom der LEDs: auf 700 mA beim ESP32, auf 350 mA bei den anderen beiden (`strom_ma` in `lampe.ini`). Damit reicht ein USB-3-Anschluss für den 20er-Ring. Startet das Board bei hellem Licht neu, liefert der Anschluss zu wenig Strom: anderen Anschluss nehmen oder in `lampe.ini` `strom_ma = 350` eintragen.

> Der ESP liefert 3,3 V auf der Datenleitung, der Ring erwartet eigentlich mehr. Mit kurzen Kabeln klappt das fast immer. Flackert es, hilft der 330-Ω-Widerstand vor DIN oder ein Pegelwandler (74AHCT125).

### Minimal-Variante: eine RGB-LED

![Schaltplan RGB-LED](img/schaltplan-rgb-led.svg)

| Signal | ESP32 (30-Pin) | ESP32-C3 | ESP8266 (D1 mini) |
|---|---|---|---|
| Rot | GPIO 25 | GPIO 3 | D6 (GPIO 12) |
| Grün | GPIO 26 | GPIO 4 | D7 (GPIO 13) |
| Blau | GPIO 27 | GPIO 5 | D5 (GPIO 14) |

Das längste Bein der LED ist die gemeinsame Kathode und kommt an GND. Hast du eine LED mit gemeinsamer Anode (längstes Bein an 3,3 V), in `firmware/lampe.ini` `langes_bein = plus` eintragen.

### Flashen

**Am einfachsten: im Browser.** Auf der [Flash-Seite](https://deb-daniel.github.io/Agent-Light/flash/) Board einstecken, Variante wählen, auf „Auf das Board spielen“ klicken und danach WLAN-Name und Passwort eingeben. Dann die Bridge starten und im Simulator das neue Gerät **erlauben**. Keine Installation, kein `config.h`, keine IP.

**Selbst bauen** (wenn du die Firmware ändern willst):

1. Du brauchst nur [uv](https://docs.astral.sh/uv/getting-started/installation/), es holt PlatformIO beim ersten Aufruf selbst. Wer lieber klickt, nimmt die [VS-Code-Erweiterung von PlatformIO](https://platformio.org/install/ide?install=vscode).
2. In [`firmware/lampe.ini`](../firmware/lampe.ini) eintragen, was du gebaut hast. Nur diese eine Datei, jede Zeile ist dort erklärt:

   | Einstellung | Werte | Standard (`auto`) |
   |---|---|---|
   | `board` | `esp32`, `esp32c3`, `esp8266` | voreingestellt: `esp32` |
   | `licht` | `ring`, `band`, `rgb` | voreingestellt: `ring` |
   | `led_anzahl` | 1 bis 300 | Ring 20, Band 10 |
   | `pin_daten` | GPIO-Nummer | ESP32 DevKit 4, ESP32-C3 7, ESP8266 4 (D2) |
   | `farbfolge` | `GRB`, `RGB` | voreingestellt: `GRB` |
   | `helligkeit` | 1 bis 255 | ESP32 DevKit 255, andere 128 |
   | `strom_ma` | Milliampere für alle LEDs | ESP32 DevKit 700, andere 350 |
   | `pin_rot`, `pin_gruen`, `pin_blau` | GPIO-Nummern, nur für `rgb` | siehe Tabelle zur RGB-LED |
   | `langes_bein` | `minus`, `plus`, nur für `rgb` | voreingestellt: `minus` |

   Geht ein Pin auf deinem Board nicht, sagt dir das schon der Build.
3. *Nur für WLAN, am USB-Kabel überspringen:* `firmware/src/config.example.h` nach `config.h` kopieren und WLAN-Name und Passwort eintragen.
4. *Nur für WLAN:* IP und Token des PCs. Beides zeigt die Bridge beim Start im Terminal an (`Im WLAN unter 192.168.… Lampe mit config.h: BRIDGE_TOKEN "…"`). Das Token erzeugt sie beim ersten Start selbst und merkt es sich in `bridge/.env`.
5. Hochladen:
   ```bash
   cd firmware
   uvx platformio run -t upload
   ```
   Ein anderes Board als in `lampe.ini` geht einmalig mit `-e esp32`, `-e esp32c3` oder `-e esp8266`.
6. `uvx platformio device monitor` zeigt, ob das WLAN verbunden ist. Ohne WLAN blinkt die LED weiß, mit WLAN aber ohne Bridge atmet sie weiß.

### Am USB-Kabel betreiben (ohne WLAN)

Steckt die Lampe am PC, auf dem die Bridge läuft, brauchst du kein WLAN, kein Token und kein „Erlauben“. Bridge starten (`start.bat` bzw. `start.sh`), nach ein paar Sekunden findet sie die Lampe selbst. Ohne Bridge blinkt oder atmet das Licht weiß.

- Solange die Bridge läuft, ist der USB-Anschluss belegt. Vor dem Flashen und vor `uvx platformio device monitor` die Bridge beenden, unter Windows zum Beispiel mit `stop.bat`.
- Mit `AGENT_LIGHT_SERIAL` in `bridge/.env` legst du den Anschluss fest (z. B. `COM6`), `off` schaltet das Kabel ab.

**Von selbst starten (Windows):** Ein Befehl im Ordner `bridge/`, dann startet die Bridge direkt bei jeder Anmeldung, ohne Fenster im Hintergrund:

```bash
uv run python -m agent_light.autostart
```

- Beenden: `stop.bat` doppelklicken. Wieder starten: `start.bat`, oder neu anmelden.
- Simulator öffnen: `start.bat` erkennt die laufende Bridge und öffnet nur die Seite.
- Autostart ausschalten: denselben Befehl mit `--remove`, oder die Aufgabe „Agent Light“ in der Windows-Aufgabenplanung deaktivieren.
- Beim Hochfahren atmet oder blinkt die Lampe kurz weiß, bis du angemeldet bist und die Bridge läuft.
- Früher eingerichtet? Den Befehl einmal neu ausführen, dann startet die Bridge schneller.
- Meldungen stehen in `bridge/agent_light.log`.

Wird das Board nicht gefunden:
- **Windows:** Beim ESP32 (Board A) und beim D1 mini (ESP8266) fehlt oft der CH340-Treiber. Beim ESP32-C3 reicht der eingebaute Treiber.
- **Linux:** Dich zur Gruppe `dialout` hinzufügen (`sudo usermod -aG dialout $USER`, dann neu anmelden).
- **Upload hängt:** BOOT-Taste gedrückt halten, kurz RESET drücken, BOOT loslassen, nochmal hochladen.
- Manche USB-Kabel laden nur und übertragen keine Daten. Anderes Kabel probieren.

### Helligkeit und Nachtmodus einstellen

Öffne bei laufender Bridge [localhost:8787/einstellen](http://localhost:8787/einstellen) (im Simulator unten: „Helligkeit & Handy“). Dort stellst du die Helligkeit ein und einen Nachtmodus, der die Lampe zu einer Uhrzeit automatisch dimmt. Die Lampe übernimmt es sofort, gespeichert wird in `bridge/settings.json`.

**Am Handy:** Auf derselben Seite steht am PC ein QR-Code. Mit der Handy-Kamera scannen, fertig. Keine App, kein Konto.

- Handy und PC müssen im selben WLAN sein. Aus dem Internet ist die Seite nicht erreichbar.
- Der QR-Code enthält einen Schlüssel, der **nur** Helligkeit und Nachtmodus ändern darf, nicht das Licht steuern. Neues `AGENT_LIGHT_TOKEN` in `bridge/.env` macht alte QR-Codes ungültig.
- Windows fragt beim ersten Mal nach der Firewall: „Private Netzwerke“ erlauben.

## Geschafft, und jetzt?

Auf deinem Tisch steht jetzt ein Gerät, in dem Elektronik, Software und KI zusammenarbeiten. Genau darum geht es in **Digital Engineering**.

- Eigene Animation bauen: [Notebook 2](../notebooks/02_animation.ipynb)
- Etwas verbessern: [Issues](https://github.com/DEB-Daniel/Agent-Light/issues); wie das geht, steht in [CONTRIBUTING](../CONTRIBUTING.md)
- Weiterlernen in drei Stufen: [Lern-Bausatz](https://github.com/DEB-Daniel/DEB-Agent-Light)
- Neugierig aufs Studium? [Digital Engineering an der Hochschule Esslingen](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng), Campus Göppingen

## Häufige Probleme

| Problem | Lösung |
|---|---|
| Lampe am USB-Kabel blinkt oder atmet weiß | Die Bridge läuft nicht: `start.bat` bzw. `start.sh` starten und bis zu einer Minute warten. Läuft sie, steht im Fenster der Bridge, ob der Anschluss belegt ist, zum Beispiel durch einen seriellen Monitor. |
| LED blinkt dauerhaft weiß (Betrieb im WLAN) | Kein WLAN. Name und Passwort nochmal über die Flash-Seite (oder `config.h`) eingeben. Der ESP kann nur 2,4-GHz-WLAN. |
| LED atmet dauerhaft weiß (Betrieb im WLAN) | WLAN ok, aber keine Bridge. Läuft die Bridge (`start.bat`)? Windows fragt beim ersten Start nach der Firewall: „Private Netzwerke“ erlauben. Mit fester IP in `config.h`: PC-IP prüfen (sie kann sich nach einem Router-Neustart ändern). |
| „Erlauben“ erscheint nicht im Simulator | Simulator unter `http://localhost:8787` öffnen. Findet der ESP die Bridge nicht (mDNS wird von manchen Routern blockiert), die PC-IP als `BRIDGE_HOST` in `config.h` eintragen. |
| Nach dem Neu-Flashen kommt die Lampe nicht mehr rein | Normal: Sie hat einen neuen Schlüssel. Im Simulator erscheint sie wieder mit „Erlauben“. Vergleiche den Code mit dem im seriellen Monitor. |
| Lampe hängt auf einer Farbe fest | Im Simulator „Licht zurücksetzen“ (Taste 0). Die Bridge vergisst dann alle Zustände. |
| Simulator bleibt im „Browser-Modus“ | Bridge läuft nicht oder unter anderem Port. `start.bat` bzw. `start.sh` starten. |
| Claude Code ändert das Licht nicht | Läuft die Bridge überhaupt? Sonst Claude Code nach `verbinden.bat` neu starten. Läuft sie auf einem anderen Port? Dann `--url` angeben. |
| Farben vertauscht | In `firmware/lampe.ini` ändern und neu hochladen. Ring oder Band: `farbfolge = RGB`. RGB-LED: `pin_rot`, `pin_gruen` und `pin_blau` passend eintragen. |
| LED leuchtet gar nicht | Gemeinsame Anode statt Kathode? In `lampe.ini` `langes_bein = plus` eintragen und neu hochladen. |
| KI-Analyse sehr langsam | Mit `qwen2.5:7b` in `.env` auf `qwen2.5:3b` wechseln oder Gemini-Gratiskontingent nutzen (`AGENT_LIGHT_LLM=gemini`). |
