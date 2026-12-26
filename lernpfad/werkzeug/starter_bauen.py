"""Baut das Lern-Repo DEB-Agent-Light aus dem fertigen Projekt.

    python lernpfad/werkzeug/starter_bauen.py ZIEL [LOESUNGEN_ZIEL]

ZIEL bekommt: Code der fertigen Lösung (Bridge, Firmware, Simulator …), die Notebooks
in drei Stufen, Anleitungen und Workflows aus lernpfad/starter/. LOESUNGEN_ZIEL bekommt
die Lösungs-Notebooks (für den Branch "loesungen").

Alle Links auf andere Repos stehen nur hier in LINKS.
"""
from __future__ import annotations

import posixpath
import re
import shutil
import sys
from pathlib import Path

import bauen

LERNPFAD = Path(__file__).resolve().parents[1]
QUELLE = LERNPFAD.parent

LINKS = {
    "{{HAUPTREPO}}": "https://github.com/DEB-Daniel/Agent-Light",
    "{{SEITE}}": "https://deb-daniel.github.io/Agent-Light",
    "{{LERNREPO}}": "https://github.com/DEB-Daniel/DEB-Agent-Light",
}

UEBERNEHMEN = ["bridge", "firmware", "simulator", "protocol", "examples", "docs/brand", "docs/img",
               "docs/site", "docs/FARBPLAN.md", "docs/farbplan",
               "start.bat", "stop.bat", "start.sh", "verbinden.bat", "verbinden.sh",
               "pyproject.toml", "uv.lock", "LICENSE",
               ".gitattributes", ".gitignore", ".github/pull_request_template.md"]
# Dateien der fertigen Lösung, die es im Lern-Repo nicht geben soll
WEGLASSEN: list[str] = []

# Änderungen am übernommenen Code (Datei, alt, neu). Vor allem: Die Lernfassung kennt nur EINEN Agenten.
# Mehrere Agenten sind die Abschlussaufgabe (Notebook 8), die fertige Lösung im Hauptrepo ist die Musterlösung.
ANPASSEN = [
    ("bridge/agent_light/sources/claude_hooks.py",
     '''    """Unteragenten teilen sich die session_id. Jeder bekommt eine eigene Quelle, sonst
    überschreibt die Arbeit des einen die offene Frage des anderen."""
    sid = str(payload.get("session_id") or "default")
    sub = str(payload.get("agent_id") or "")
    return f"agent:{tool}:{sid[:8]}" + (f"/{sub[:12]}" if sub else "")''',
     '''    """Lernfassung: ein Agent, eine Quelle. Mehrere Fenster überschreiben sich gegenseitig.
    Das zu lösen ist deine Abschlussaufgabe in Notebook 8 (08_dein_projekt.ipynb)."""
    return f"agent:{tool}"'''),
    # Die Lichtsprache-Tabelle im Lern-README sieht anders aus als im Hauptrepo
    ("bridge/tests/test_reihenfolge.py",
     '"README.md": ["| Lila | atmet", "| Rot |", "| Grün |", "| Gelb |", "| Lila | dunkles", "| Blau |", "| Weiß |"],',
     '"README.md": [f\'alt="{a}\' for a in ("Lila, atmet", "Rot, blitzt", "Grün, blitzt", "Gelb, Lauflicht",\n'
     '                                           "Lila, Lauflicht", "Blau, steht", "Weiß, blinkt")],'),
    (".gitignore", "devices.json\n", "devices.json\n.ipynb_checkpoints/\n"),
]
# Alte Adressen des Hauptrepos, die im übernommenen Code noch stehen können
ALTE_ADRESSEN = {
    "https://deb-daniel.github.io/agent-tower": LINKS["{{SEITE}}"],
    "https://github.com/DEB-Daniel/agent-tower": LINKS["{{HAUPTREPO}}"],
    "https://github.com/deb-daniel/agent-tower": LINKS["{{HAUPTREPO}}"],
}
TEXT_ENDUNGEN = {".html", ".md", ".py", ".json", ".ini", ".h", ".cpp", ".toml"}
IGNORIEREN = shutil.ignore_patterns("__pycache__", ".pio", ".venv", "*.pyc", ".env", "devices.json", "*.db")


def links(text: str) -> str:
    for k, v in LINKS.items():
        text = text.replace(k, v)
    return text


def kopieren(von: Path, nach: Path) -> None:
    if von.is_dir():
        shutil.copytree(von, nach, ignore=IGNORIEREN, dirs_exist_ok=True)
    else:
        nach.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(von, nach)


def ki_anleitung(ziel: Path) -> None:
    """Übernimmt „Einen Agenten verbinden“ aus der Bauanleitung des Hauptrepos als eigene Seite."""
    text = (QUELLE / "docs" / "ANLEITUNG.md").read_text(encoding="utf-8")
    m = re.search(r"^## 2\. Einen Agenten verbinden.*?\n(.*?)(?=^## )", text, re.S | re.M)
    if not m:
        sys.exit("docs/ANLEITUNG.md hat sich geändert, ki_anleitung in starter_bauen.py nachziehen.")
    teil = re.sub(r"^### ", "## ", m.group(1).strip(), flags=re.M)

    def link(t: re.Match) -> str:
        ziel_datei = t.group(2).split("#")[0]
        if t.group(2).startswith(("http", "#")) or (ziel / "docs" / ziel_datei).exists():
            return t.group(0)
        return f"]({LINKS['{{HAUPTREPO}}']}/blob/main/{posixpath.normpath('docs/' + t.group(2))})"

    teil = re.sub(r"\]\((([^)]+))\)", link, teil)
    # Verweise auf andere Schritte der Bauanleitung zeigen auf die Hardware-Seite des Lern-Repos
    teil = re.sub(r"\]\(#\d-hardware\)", "](02_HARDWARE.md)", teil)
    kopf = ("# Dein KI-Tool verbinden\n\n"
            "Optional. Damit reagiert das Licht auf deinen echten Agenten statt nur auf den Simulator. "
            "Übernommen aus der [Bauanleitung]({HAUPTREPO}/blob/main/docs/ANLEITUNG.md) der fertigen Lösung.\n\n")
    fuss = ("\n\nHakt etwas? [Probleme und Lösungen](04_PROBLEME.md) · "
            "Zurück zu den [Ersten Schritten](01_ERSTE_SCHRITTE.md)\n")
    (ziel / "docs" / "05_KI_VERBINDEN.md").write_text(
        kopf.replace("{HAUPTREPO}", LINKS["{{HAUPTREPO}}"]) + teil + fuss, encoding="utf-8")


def bauen_starter(ziel: Path, loesungen: Path | None) -> None:
    for alt in ["notebooks", "docs", "werkzeug", "bridge", "firmware", "simulator"]:
        shutil.rmtree(ziel / alt, ignore_errors=True)
    for teil in UEBERNEHMEN:
        if (QUELLE / teil).exists():
            kopieren(QUELLE / teil, ziel / teil)
    for teil in WEGLASSEN:
        (ziel / teil).unlink(missing_ok=True)
    for datei in ziel.rglob("*"):
        if datei.is_file() and ".git" not in datei.parts and datei.suffix in TEXT_ENDUNGEN:
            text = datei.read_text(encoding="utf-8")
            neu_text = text
            for alt, neu in ALTE_ADRESSEN.items():
                neu_text = neu_text.replace(alt, neu)
            if neu_text != text:
                datei.write_text(neu_text, encoding="utf-8")
    # Tests, die eine Quelle pro Sitzung erwarten (agent:gemini:g1234567), prüfen nur noch den Anfang.
    # So laufen sie in der Lernfassung und nach der Abschlussaufgabe.
    for test in (ziel / "bridge" / "tests").glob("test_*.py"):
        text = test.read_text(encoding="utf-8")
        neu_text = re.sub(r'\["source"\] == "(agent:\w+):\w+"', r'["source"].startswith("\1")', text)
        if neu_text != text:
            test.write_text(neu_text, encoding="utf-8")
    for datei, alt, neu in ANPASSEN:
        text = (ziel / datei).read_text(encoding="utf-8")
        if alt not in text:
            sys.exit(f"{datei} hat sich geändert, ANPASSEN in starter_bauen.py nachziehen.")
        (ziel / datei).write_text(text.replace(alt, neu), encoding="utf-8")
    for datei in (LERNPFAD / "starter").rglob("*"):
        if datei.is_file():
            nach = ziel / datei.relative_to(LERNPFAD / "starter")
            nach.parent.mkdir(parents=True, exist_ok=True)
            if datei.suffix in {".md", ".yml", ".txt"}:
                nach.write_text(links(datei.read_text(encoding="utf-8")), encoding="utf-8")
            else:
                shutil.copy2(datei, nach)
    ki_anleitung(ziel)
    kopieren(LERNPFAD / "werkzeug" / "pruefen.py", ziel / "werkzeug" / "fortschritt.py")
    tmp = ziel / ".bau"
    bauen.bauen(tmp)
    shutil.move(str(tmp / "notebooks"), str(ziel / "notebooks_neu"))
    for stufe in bauen.STUFEN.values():
        shutil.move(str(ziel / "notebooks_neu" / stufe), str(ziel / "notebooks" / stufe))
    shutil.rmtree(ziel / "notebooks_neu")
    if loesungen:
        shutil.rmtree(loesungen / "loesungen", ignore_errors=True)
        shutil.move(str(tmp / "loesungen"), str(loesungen / "loesungen"))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    bauen_starter(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    print("fertig")
