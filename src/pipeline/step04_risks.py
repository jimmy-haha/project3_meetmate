"""Step 4 · Risks & Open Questions — uncertainty as a first-class output."""

from __future__ import annotations

from ..llm import call_json, schema_hint
from ..models import RisksAndQuestions
from ._common import load_prompt

_PROMPT = load_prompt("04_risks.md")
_SYSTEM = (
    "You surface risks and unresolved questions rather than glossing over "
    "them. Always return valid JSON."
)


def run(ctx: dict) -> tuple[RisksAndQuestions, dict]:
    user = _PROMPT.format(
        json_schema=schema_hint(RisksAndQuestions),
        structured_json=ctx["structure"].model_dump_json(indent=2),
        actions_json=ctx["actions"].model_dump_json(indent=2),
    )
    return call_json(
        system=_SYSTEM,
        user=user,
        schema_model=RisksAndQuestions,
    )
