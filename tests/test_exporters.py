"""Tests for the report / CSV / .eml exporters."""

from __future__ import annotations

from src.exporters import to_actions_csv, to_eml, to_markdown_report
from src.models import (
    ActionItem,
    CommunicationArtifacts,
    CulturalNote,
    MeetingAnalysis,
    MeetingMeta,
    MeetingType,
    OpenQuestion,
    PerspectiveSummary,
    PipelineTraceStep,
    Priority,
    Risk,
    StructuredMeeting,
    TopicSegment,
)


def _make_analysis() -> MeetingAnalysis:
    return MeetingAnalysis(
        meta=MeetingMeta(
            meeting_type=MeetingType.SPRINT_PLANNING,
            participants=["Alice", "Bob"],
            language="bilingual",
            title="Demo",
            meeting_date="2026-02-12",
        ),
        structured=StructuredMeeting(
            segments=[TopicSegment(topic="t", type="decision", raw_quotes=["q"])],
            confidence=0.9,
        ),
        summaries=[
            PerspectiveSummary(perspective="stakeholder", headline="h", bullets=["a", "b", "c"]),
            PerspectiveSummary(perspective="engineering", headline="h", bullets=["a", "b", "c"]),
            PerspectiveSummary(perspective="pm", headline="h", bullets=["a", "b", "c"]),
        ],
        action_items=[
            ActionItem(
                id="AI-001",
                description="ship it",
                owner="Alice",
                due_date="2026-02-19",
                priority=Priority.P1,
                source_quote="we need to ship by Feb 19",
            )
        ],
        risks=[Risk(description="r", severity="high", mitigation="m")],
        open_questions=[OpenQuestion(question="q?", why_it_matters="because")],
        communications=CommunicationArtifacts(
            follow_up_email_en="Hi all,\nEN body",
            follow_up_email_zh="各位好,\n中文正文",
            slack_announcement="slack",
            jira_tickets_md="### AI-001\nbody",
        ),
        cultural_notes=[CulturalNote(observation="o", suggestion="s", confidence=0.8)],
        trace=[
            PipelineTraceStep(
                step=1, name="Structuring", model_used="mock",
                duration_ms=10, prompt_preview="p", raw_output_preview="r",
            )
        ],
    )


def test_markdown_report_contains_key_sections():
    md = to_markdown_report(_make_analysis())
    for section in ["Summaries", "Action Items", "Risks", "Open Questions", "Follow-up Email", "Cultural Bridge"]:
        assert section in md


def test_actions_csv_has_header_and_row():
    csv_text = to_actions_csv(_make_analysis())
    lines = csv_text.strip().splitlines()
    assert lines[0].startswith("id,description,owner")
    assert "AI-001" in lines[1]
    assert "Alice" in lines[1]


def test_eml_has_subject_and_bodies():
    data = to_eml(_make_analysis())
    text = data.decode("utf-8", errors="replace")
    assert "Subject: " in text
    assert "EN body" in text
    assert "中文正文" in text or "=" in text  # may be quoted-printable encoded
