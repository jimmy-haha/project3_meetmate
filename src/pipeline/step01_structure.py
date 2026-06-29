"""Step 1 · Structuring — segment raw transcript into typed topic blocks."""

from __future__ import annotations

from ..llm import call_json, schema_hint
from ..models import StructuredMeeting
from ._common import load_prompt

_PROMPT = load_prompt("01_structure.md")
_SYSTEM = "You are a meticulous meeting analyst. Always return valid JSON."


def run(ctx: dict) -> tuple[StructuredMeeting, dict]:
    meta = ctx["meta"]
    user = _PROMPT.format(
        json_schema=schema_hint(StructuredMeeting),
        participants=", ".join(meta.participants) or "(none provided)",
        transcript=ctx["transcript"],
    )
    return call_json(
        system=_SYSTEM,
        user=user,
        schema_model=StructuredMeeting,
    )
