"""Sanity tests for the Pydantic models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models import (
    ActionItem,
    CulturalContext,
    MeetingMeta,
    MeetingType,
    PerspectiveSummary,
    Priority,
    StructuredMeeting,
    TopicSegment,
)


def test_meeting_meta_defaults():
    m = MeetingMeta(meeting_type=MeetingType.DAILY)
    assert m.participants == []
    assert m.language == "bilingual"
    assert m.cultural_context == CulturalContext.NONE


def test_meeting_meta_rejects_bad_language():
    with pytest.raises(ValidationError):
        MeetingMeta(meeting_type=MeetingType.DAILY, language="fr")  # type: ignore[arg-type]


def test_structured_meeting_confidence_range():
    seg = TopicSegment(topic="t", type="decision", raw_quotes=["q"])
    with pytest.raises(ValidationError):
        StructuredMeeting(segments=[seg], confidence=1.5)
    sm = StructuredMeeting(segments=[seg], confidence=0.8)
    assert sm.confidence == 0.8


def test_action_item_priority_default():
    ai = ActionItem(id="AI-001", description="do thing")
    assert ai.priority == Priority.P2
    assert ai.owner is None
    assert ai.blocked_by == []


def test_perspective_summary_min_bullets():
    with pytest.raises(ValidationError):
        PerspectiveSummary(perspective="pm", headline="h", bullets=[])
