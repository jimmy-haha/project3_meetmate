"""Step 3 · Action Items — owner / due / priority / dependencies + source quote."""

from __future__ import annotations

from ..llm import call_json, schema_hint
from ..models import ActionItemList
from ._common import load_prompt

_PROMPT = load_prompt("03_actions.md")
_SYSTEM = (
    "You extract Action Items conservatively. You never invent owners or "
    "dates. Always return valid JSON."
)


def run(ctx: dict) -> tuple[ActionItemList, dict]:
    meta = ctx["meta"]
    user = _PROMPT.format(
        json_schema=schema_hint(ActionItemList),
        participants=", ".join(meta.participants) or "(none provided)",
        meeting_date=meta.meeting_date or "unknown",
        structured_json=ctx["structure"].model_dump_json(indent=2),
    )
    return call_json(
        system=_SYSTEM,
        user=user,
        schema_model=ActionItemList,
    )
