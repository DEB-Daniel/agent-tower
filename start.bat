@echo off
rem Agent Light starten (Windows): Doppelklick genügt. Richtet beim ersten Mal alles ein.
chcp 65001 >nul
cd /d "%~dp0bridge"

set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python 3.11 oder neuer fehlt.
  echo Bitte von https://www.python.org/downloads/ installieren und "Add python.exe to PATH" anhaken.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Erster Start: Python-Umgebung wird eingerichtet, dauert 1 bis 2 Minuten ...
  %PY% -m venv .venv || (pause & exit /b 1)
)
.venv\Scripts\python.exe -m pip install -q --disable-pip-version-check -r requirements.txt || echo Pakete konnten nicht aktualisiert werden (offline?). Starte trotzdem.

echo Zum Beenden dieses Fenster schliessen oder Strg+C druecken.
.venv\Scripts\python.exe -m agent_light --open
pause
