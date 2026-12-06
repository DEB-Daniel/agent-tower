# Lern-Notebooks

Hier baust du Agent Light Schritt für Schritt selbst. Wir geben das Gerüst vor, an den Stellen mit `# TODO` ergänzt du den Code. Eine Prüfzelle sagt dir sofort, ob es passt.

| Notebook | Thema | Dauer |
|---|---|---|
| [01_lichtsprache](01_lichtsprache.ipynb) | Welcher Zustand gewinnt? Eigenen Zustand gestalten | 20 min |
| [02_animation](02_animation.ipynb) | Blinken, Atmen, eigener Herzschlag, Wahrnehmung | 25 min |
| [03_hooks](03_hooks.ipynb) | Wie Claude dem Licht Bescheid sagt, zwei Fenster, Alarmmüdigkeit | 25 min |
| [04_ki_analyse](04_ki_analyse.ipynb) | Log filtern, Regeln, JSON-Schema, KI messen | 35 min |

Starten:

```bash
uv sync              # einmal im Hauptordner, bringt Jupyter mit
cd notebooks
uv run jupyter lab
```

Ohne uv: `pip install jupyterlab`, dann `jupyter lab`.

Oder in VS Code die `.ipynb`-Datei öffnen. Lösungen liegen daneben als `*_loesung.ipynb`, erst selbst probieren.
