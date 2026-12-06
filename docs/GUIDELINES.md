# Gestaltungsrichtlinien

Für wen bauen wir das? **Linus, 20**: Nerd, technisch fit, nutzt GitHub, Linux und Claude Code täglich, überall Dark Mode, zockt, hat 1000 angefangene Projekte und keins fertig. Er will Entwickler werden, weiß aber nicht, ob ein Studium etwas für ihn ist.

Daraus folgt: **professionell, aber nie abschreckend.** Er soll in 30 Sekunden etwas leuchten sehen und danach merken, dass mehr drinsteckt.

## 1. In 5 Minuten zum ersten Erfolg
- Der Simulator läuft ohne Hardware, ohne Konto, ohne API-Key.
- Jeder Schritt in der Anleitung hat genau einen Befehl zum Kopieren.
- Erst funktioniert es, dann kommt die Theorie.

## 2. Tiefe ist optional, nicht Pflicht
- Basis: LED leuchtet bei Claude Code. Fertig, Erfolgserlebnis.
- Stufe 2: GitHub-Builds. Stufe 3: KI-Analyse. Stufe 4: eigene Animation, MCP, Eval.
- Fortgeschrittenes steht in eigenen Abschnitten, nie im Weg des Einstiegs.

## 3. Kostenlos und offen
- Standard ist immer der kostenlose Weg (Ollama lokal). Bezahl-APIs nur als Option.
- Keine Pflicht-Accounts außer GitHub (hat Linus sowieso).

## 4. Sprache
- Deutsch, du-Form, kurz. Fachbegriffe beim ersten Mal in einem Halbsatz erklären.
- Kein Uni-Ton, keine Marketing-Floskeln. Wie ein guter README eines Open-Source-Projekts.
- Fehlermeldungen sagen, was zu tun ist („Bridge nicht erreichbar: läuft `python -m agent_light`?“).

## 5. Licht und Farbe (Fach Nutzerverhalten)
- **Lila gehört dem Agent.** Keine andere Bedeutung bekommt Lila.
- Bewegung = läuft, ruhiges Licht = Ergebnis, Blinken nur bei Handlungsbedarf.
- Muster statt nur Farbe (Rot-Grün-Schwäche): Rot blitzt doppelt, Grün blitzt einmal kurz und wird dann ruhig.
- Nachts nicht nerven: gedimmte Grundhelligkeit, Fokus-Modus per langem Tastendruck.

## 6. Oberflächen (Simulator, Doku-Seiten)
- Dark Mode als Standard, hoher Kontrast, Schrift mindestens 14 px.
- Eine Akzentfarbe (Lila `#8B2BE2`), Signalfarben nur für Zustände.
- Keine Spielerei ohne Funktion. Die LED ist das Bild.

## 7. Professionell arbeiten, sichtbar machen
- Issues, Branches, Pull Requests, CI mit Tests und Lint, wie im echten Team (siehe [CONTRIBUTING](../CONTRIBUTING.md)).
- Wir zeigen offen, dass das Projekt mit KI gebaut wurde (Co-Author „Claude“ in den Commits). Genau das ist der Punkt: KI als Werkzeug im Engineering.
- Code ist lesbar vor clever: kurze Funktionen, Kommentare erklären das *Warum*.

## 8. Issues, PRs und Commits
- Titel kurz und menschlich: „LED blinkt beim Start falsch“ statt Ticket-Kauderwelsch.
- Kein Zahlensalat: keine IDs, Hashes oder Messwerte im Titel, Details gehören in den Text.
- Jedes Issue hat eine kurze Checkliste. Erledigtes wird abgehakt, damit man den Fortschritt sieht.
- Wer anfängt, schreibt einen Satz ins Issue („Ich bin dran“).
- Jeder PR schließt sein Issue mit `Closes #…`. Das Board schiebt die Karte dann von selbst auf „Done“.
