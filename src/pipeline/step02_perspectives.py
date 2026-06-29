"""Step 2 · Multi-Perspective Summary — same meeting, three role hats."""

from __future__ import annotations

from ..llm import call_json, schema_hint
from ..models import PerspectiveSummaryList
from ._common import load_prompt

_PROMPT = load_prompt("02_perspectives.md")
_SYSTEM = (
    "You are a skilled meeting summarizer who adapts tone and focus to the "
    "reader's role. Always return valid JSON."
)


def run(ctx: dict) -> tuple[PerspectiveSummaryList, dict]:
    meta = ctx["meta"]
    user = _PROMPT.format(
        json_schema=schema_hint(PerspectiveSummaryList),
        language=meta.language,
        structured_json=ctx["structure"].model_dump_json(indent=2),
    )
    return call_json(
        system=_SYSTEM,
        user=user,
        schema_model=PerspectiveSummaryList,
    )
