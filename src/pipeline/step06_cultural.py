"""Step 6 · Cultural Bridge — optional, only meaningful for cross-cultural meetings."""

from __future__ import annotations

from ..llm import call_json, schema_hint
from ..models import CulturalNoteList
from ._common import load_prompt

_PROMPT = load_prompt("06_cultural_bridge.md")
_SYSTEM = (
    "You are a careful cross-cultural advisor. Surface only high-signal "
    "observations, not generic stereotypes. Always return valid JSON."
)


def run(ctx: dict) -> tuple[CulturalNoteList, dict]:
    meta = ctx["meta"]
    user = _PROMPT.format(
        json_schema=schema_hint(CulturalNoteList),
        cultural_context=meta.cultural_context.value,
        transcript=ctx["transcript"],
        structured_json=ctx["structure"].model_dump_json(indent=2),
    )
    return call_json(
        system=_SYSTEM,
        user=user,
        schema_model=CulturalNoteList,
    )
