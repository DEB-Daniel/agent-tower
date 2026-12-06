#!/usr/bin/env sh
# Agent Light starten (Linux/macOS): richtet beim ersten Mal alles ein, öffnet dann den Simulator.
cd "$(dirname "$0")/bridge" || exit 1
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ] || ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
  echo "Python 3.11 oder neuer fehlt: https://www.python.org/downloads/"
  exit 1
fi
if [ ! -x .venv/bin/python ]; then
  echo "Erster Start: Python-Umgebung wird eingerichtet (dauert 1 bis 2 Minuten) ..."
  "$PY" -m venv .venv || exit 1
fi
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt \
  || echo "Pakete konnten nicht aktualisiert werden (offline?). Starte trotzdem."
exec .venv/bin/python -m agent_light --open
