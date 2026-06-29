"""Pydantic models for MeetMate's 6-step pipeline.

Each step has typed input/output, and the orchestrator passes state through a
typed `ctx` dict. The final `MeetingAnalysis` is the union of every step.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Meeting metadata
# ---------------------------------------------------------------------------

class MeetingType(str, Enum):
    SPRINT_PLANNING = "sprint_planning"
    DAILY = "daily"
    REVIEW = "review"
    RETRO = "retrospective"
    STAKEHOLDER = "stakeholder_sync"
    VENDOR = "vendor_call"
    OTHER = "other"


class CulturalContext(str, Enum):
    NONE = "none"
    ZH_EN = "chinese_english"
    ZH_DE = "chinese_german"
    ZH_JP = "chinese_japanese"
    OTHER = "other"


class MeetingMeta(BaseModel):
    meeting_type: MeetingType
    participants: list[str] = Field(default_factory=list)
    language: Literal["zh", "en", "bilingual"] = "bilingual"
    cultural_context: CulturalContext = CulturalContext.NONE
    title: str | None = None
    meeting_date: str | None = Field(
        default=None,
        description="ISO date of the meeting; used to resolve relative due dates.",
    )


# ---------------------------------------------------------------------------
# Step 1 — Structuring
# ---------------------------------------------------------------------------

class TopicSegment(BaseModel):
    topic: str
    type: Literal["discussion", "decision", "question", "announcement"]
    raw_quotes: list[str] = Field(
        default_factory=list,
        description="Verbatim excerpts supporting this segment, ≤ 3",
    )
    participants_involved: list[str] = Field(default_factory=list)


class StructuredMeeting(BaseModel):
    segments: list[TopicSegment]
    confidence: float = Field(
        ge=0, le=1, description="How confident the model is in segmentation"
    )


# ---------------------------------------------------------------------------
# Step 2 — Multi-perspective summaries
# ---------------------------------------------------------------------------

class PerspectiveSummary(BaseModel):
    perspective: Literal["stakeholder", "engineering", "pm"]
    headline: str = Field(description="One sentence TL;DR")
    bullets: list[str] = Field(min_length=1, max_length=10)


class PerspectiveSummaryList(BaseModel):
    """Container so the LLM returns a JSON object, not a top-level array."""

    summaries: list[PerspectiveSummary]


# ---------------------------------------------------------------------------
# Step 3 — Action items
# ---------------------------------------------------------------------------

class Priority(str, Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class ActionItem(BaseModel):
    id: str = Field(description="AI-001 style identifier")
    description: str
    owner: str | None = None
    due_date: str | None = None
    priority: Priority = Priority.P2
    blocked_by: list[str] = Field(
        default_factory=list, description="Other AI ids this depends on"
    )
    source_quote: str | None = Field(
        default=None, description="Verbatim line that triggered this action"
    )


class ActionItemList(BaseModel):
    items: list[ActionItem]


# ---------------------------------------------------------------------------
# Step 4 — Risks & open questions
# ---------------------------------------------------------------------------

class OpenQuestion(BaseModel):
    question: str
    why_it_matters: str
    suggested_owner: str | None = None


class Risk(BaseModel):
    description: str
    severity: Literal["low", "medium", "high"]
    mitigation: str | None = None


class RisksAndQuestions(BaseModel):
    risks: list[Risk] = Field(default_factory=list)
    open_questions: list[OpenQuestion] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Step 5 — Communications
# ---------------------------------------------------------------------------

class CommunicationArtifacts(BaseModel):
    follow_up_email_en: str
    follow_up_email_zh: str
    slack_announcement: str
    jira_tickets_md: str = Field(
        description="Markdown of N Jira-ready story drafts"
    )


# ---------------------------------------------------------------------------
# Step 6 — Cultural bridge
# ---------------------------------------------------------------------------

class CulturalNote(BaseModel):
    observation: str
    suggestion: str
    confidence: float = Field(ge=0, le=1)


class CulturalNoteList(BaseModel):
    notes: list[CulturalNote] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Pipeline trace + final result
# ---------------------------------------------------------------------------

class PipelineTraceStep(BaseModel):
    step: int
    name: str
    model_used: str
    duration_ms: int
    prompt_preview: str = Field(description="First 500 chars of the prompt")
    raw_output_preview: str = Field(description="First 500 chars of raw LLM output")


class MeetingAnalysis(BaseModel):
    meta: MeetingMeta
    structured: StructuredMeeting
    summaries: list[PerspectiveSummary]
    action_items: list[ActionItem]
    risks: list[Risk]
    open_questions: list[OpenQuestion]
    communications: CommunicationArtifacts
    cultural_notes: list[CulturalNote] = Field(default_factory=list)
    trace: list[PipelineTraceStep] = Field(default_factory=list)
