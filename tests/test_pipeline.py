"""End-to-end pipeline test with mocked LLM.

We monkey-patch `call_json` in each step module so no network call happens.
This validates: orchestration order, ctx wiring, trace assembly, and the
optional skipping of Step 6 when cultural_context is `none`.
"""

from __future__ import annotations

import pytest

from src.models import (
    ActionItem,
    ActionItemList,
    CommunicationArtifacts,
    CulturalContext,
    CulturalNote,
    CulturalNoteList,
    MeetingMeta,
    MeetingType,
    OpenQuestion,
    PerspectiveSummary,
    PerspectiveSummaryList,
    Priority,
    Risk,
    RisksAndQuestions,
    StructuredMeeting,
    TopicSegment,
)
from src.pipeline import (
    step01_structure,
    step02_perspectives,
    step03_actions,
    step04_risks,
    step05_communications,
    step06_cultural,
)
from src.pipeline.orchestrator import run_pipeline


def _trace(name: str) -> dict:
    return {
        "model_used": "mock",
        "duration_ms": 1,
        "prompt_preview": f"prompt for {name}",
        "raw_output_preview": f"output for {name}",
    }


@pytest.fixture(autouse=True)
def patch_llm(monkeypatch):
    structured = StructuredMeeting(
        segments=[
            TopicSegment(topic="OTA pipeline", type="decision", raw_quotes=["lock down OTA"])
        ],
        confidence=0.9,
    )
    perspectives = PerspectiveSummaryList(
        summaries=[
            PerspectiveSummary(perspective="stakeholder", headline="h1", bullets=["b1", "b2", "b3"]),
            PerspectiveSummary(perspective="engineering", headline="h2", bullets=["b1", "b2", "b3"]),
            PerspectiveSummary(perspective="pm", headline="h3", bullets=["b1", "b2", "b3"]),
        ]
    )
    actions = ActionItemList(
        items=[
            ActionItem(
                id="AI-001",
                description="upgrade build server",
                owner="Ming",
                due_date="2026-02-19",
                priority=Priority.P1,
                source_quote="upgrade build server to new HSM key",
            )
        ]
    )
    risks = RisksAndQuestions(
        risks=[Risk(description="legal delay", severity="medium", mitigation="chase Anna")],
        open_questions=[OpenQuestion(question="customer pilot go/no-go?", why_it_matters="march launch")],
    )
    comms = CommunicationArtifacts(
        follow_up_email_en="Hi all,\n...EN...",
        follow_up_email_zh="各位好,\n...ZH...",
        slack_announcement="📌 Decision: ...",
        jira_tickets_md="### AI-001 — Upgrade build server\nbody",
    )
    cultural = CulturalNoteList(
        notes=[CulturalNote(observation="obs", suggestion="sug", confidence=0.7)]
    )

    monkeypatch.setattr(step01_structure, "call_json", lambda **kw: (structured, _trace("structure")))
    monkeypatch.setattr(step02_perspectives, "call_json", lambda **kw: (perspectives, _trace("perspectives")))
    monkeypatch.setattr(step03_actions, "call_json", lambda **kw: (actions, _trace("actions")))
    monkeypatch.setattr(step04_risks, "call_json", lambda **kw: (risks, _trace("risks")))
    monkeypatch.setattr(step05_communications, "call_json", lambda **kw: (comms, _trace("comms")))
    monkeypatch.setattr(step06_cultural, "call_json", lambda **kw: (cultural, _trace("cultural")))
    yield


def test_pipeline_full_run_with_culture():
    meta = MeetingMeta(
        meeting_type=MeetingType.SPRINT_PLANNING,
        participants=["Lukas", "Yifan", "Ming"],
        language="bilingual",
        cultural_context=CulturalContext.ZH_DE,
        title="t",
        meeting_date="2026-02-12",
    )

    calls: list[tuple[int, int, str]] = []

    analysis = run_pipeline("transcript text", meta, progress_cb=lambda *a: calls.append(a))

    assert len(analysis.trace) == 6
    assert [t.step for t in analysis.trace] == [1, 2, 3, 4, 5, 6]
    assert len(analysis.summaries) == 3
    assert analysis.action_items[0].id == "AI-001"
    assert analysis.risks[0].severity == "medium"
    assert analysis.open_questions[0].question.startswith("customer pilot")
    assert analysis.communications.follow_up_email_en.startswith("Hi all")
    assert len(analysis.cultural_notes) == 1
    assert len(calls) == 6


def test_pipeline_skips_cultural_when_context_none():
    meta = MeetingMeta(
        meeting_type=MeetingType.DAILY,
        participants=["A", "B"],
        language="en",
        cultural_context=CulturalContext.NONE,
    )
    analysis = run_pipeline("t", meta)
    assert analysis.cultural_notes == []
    assert any("skipped" in t.prompt_preview for t in analysis.trace)
    assert len(analysis.trace) == 6
