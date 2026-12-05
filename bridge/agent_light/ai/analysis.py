"""Strukturierte Fehleranalyse: das Modell muss in ein festes JSON-Schema antworten.

Ablauf: Log vorfiltern -> Prompt mit Verlauf (Flaky-Gedächtnis) -> Modell ->
JSON gegen Schema prüfen -> bei Fehler einmal mit Fehlermeldung nachfragen.
"""
from __future__ import annotations

import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from .logprep import extract
from .providers import Provider

Category = Literal["test_failure", "build_error", "lint", "flaky", "infra", "dependency", "unknown"]


class Analysis(BaseModel):
    category: Category
    confidence: float = Field(ge=0, le=1)
    summary: str = Field(description="Ein Satz auf Deutsch: was ist kaputt?")
    root_cause: str = Field(description="Wahrscheinliche Ursache, max. 2 Sätze")
    failing_test: str | None = None
    suspected_files: list[str] = []
    fix_suggestion: str = Field(description="Konkreter nächster Schritt")
    is_flaky: bool = False


SCHEMA = Analysis.model_json_schema()

SYSTEM = (
    "Du bist ein erfahrener CI-Ingenieur. Analysiere den fehlgeschlagenen Build. "
    "Antworte NUR mit JSON nach dem vorgegebenen Schema, Texte auf Deutsch, knapp. "
    "Kategorie 'flaky' bzw. is_flaky=true nur, wenn der Verlauf zeigt, dass derselbe "
    "Test ohne Codeänderung mal besteht und mal nicht, oder bei typischen Timing-/Netzwerkfehlern. "
    "Erfinde keine Dateinamen, die nicht im Log stehen."
)


def build_prompt(log_excerpt: str, meta: str, history: str) -> str:
    return (f"Build: {meta}\n\nVerlauf dieses Repos:\n{history or 'keiner'}\n\n"
            f"Log-Auszug (vorgefiltert):\n```\n{log_excerpt}\n```\n\n"
            f"JSON-Schema:\n{json.dumps(SCHEMA, ensure_ascii=False)}")


def parse(text: str) -> Analysis:
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`").split("\n", 1)[1] if "\n" in t else t
        t = t.rsplit("```", 1)[0]
    start, end = t.find("{"), t.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("keine JSON-Antwort")
    return Analysis.model_validate_json(t[start:end + 1])


async def analyze(provider: Provider, raw_log: str, meta: str = "", history: str = "",
                  retries: int = 1) -> Analysis:
    prompt = build_prompt(extract(raw_log), meta, history)
    last_err = ""
    for _ in range(retries + 1):
        p = prompt if not last_err else (
            prompt + f"\n\nDeine letzte Antwort war ungültig ({last_err}). Nur gültiges JSON!")
        text = await provider.complete(SYSTEM, p, SCHEMA)
        try:
            a = parse(text)
            if a.category == "flaky":
                a.is_flaky = True
            return a
        except (ValidationError, ValueError) as e:
            last_err = str(e)[:300]
    return Analysis(category="unknown", confidence=0, summary="KI-Antwort war nicht auswertbar.",
                    root_cause=last_err, fix_suggestion="Log selbst ansehen.")
