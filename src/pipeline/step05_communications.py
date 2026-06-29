"""Step 5 · Communications — bilingual follow-up email, Slack, Jira tickets."""

from __future__ import annotations

from ..llm import call_json, schema_hint
from ..models import CommunicationArtifacts
from ._common import load_prompt

_PROMPT = load_prompt("05_communications.md")
_SYSTEM = (
    "You write crisp, professional internal communications. Match tone to "
    "the meeting type. Always return valid JSON."
)


def run(ctx: dict) -> tuple[CommunicationArtifacts, dict]:
    meta = ctx["meta"]
    user = _PROMPT.format(
        json_schema=schema_hint(CommunicationArtifacts),
        meta=meta.model_dump_json(indent=2),
        summaries_json=ctx["perspectives"].model_dump_json(indent=2),
        actions_json=ctx["actions"].model_dump_json(indent=2),
        risks_json=ctx["risks"].model_dump_json(indent=2),
    )
    return call_json(
        system=_SYSTEM,
        user=user,
        schema_model=CommunicationArtifacts,
    )
