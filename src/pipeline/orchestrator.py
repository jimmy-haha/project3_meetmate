"""6-step pipeline orchestrator.

Each step is a `run(ctx) -> (result, trace)` function. The orchestrator keeps a
shared `ctx` dict so each step sees the outputs of previous steps — that's the
"intermediate state passing" pattern the README highlights.

Adding a new step is intentionally a one-liner: append to `STEPS`.
"""

from __future__ import annotations

from typing import Callable

from ..models import (
    CulturalContext,
    MeetingAnalysis,
    MeetingMeta,
    PipelineTraceStep,
)
from .step01_structure import run as run_structure
from .step02_perspectives import run as run_perspectives
from .step03_actions import run as run_actions
from .step04_risks import run as run_risks
from .step05_communications import run as run_communications
from .step06_cultural import run as run_cultural

# Step names also double as ctx keys — keep them stable, downstream steps read
# from these keys.
STEP_STRUCTURE = "structure"
STEP_PERSPECTIVES = "perspectives"
STEP_ACTIONS = "actions"
STEP_RISKS = "risks"
STEP_COMMUNICATIONS = "communications"
STEP_CULTURAL = "cultural"

StepFn = Callable[[dict], tuple[object, dict]]

STEPS: list[tuple[str, str, StepFn]] = [
    (STEP_STRUCTURE,       "Structuring",                run_structure),
    (STEP_PERSPECTIVES,    "Multi-Perspective Summary",  run_perspectives),
    (STEP_ACTIONS,         "Action Items",               run_actions),
    (STEP_RISKS,           "Risks & Open Questions",     run_risks),
    (STEP_COMMUNICATIONS,  "Communications",             run_communications),
    (STEP_CULTURAL,        "Cultural Bridge",            run_cultural),
]


ProgressCallback = Callable[[int, int, str], None]


def _noop(step: int, total: int, name: str) -> None:  # pragma: no cover - trivial
    return None


def run_pipeline(
    transcript: str,
    meta: MeetingMeta,
    progress_cb: ProgressCallback = _noop,
) -> MeetingAnalysis:
    """Run all 6 steps and return a fully-populated `MeetingAnalysis`."""
    ctx: dict = {"transcript": transcript, "meta": meta}
    traces: list[PipelineTraceStep] = []
    total = len(STEPS)

    for i, (key, display_name, fn) in enumerate(STEPS, start=1):
        # Step 6 only runs when a cultural context is set; otherwise we still
        # emit a trace entry so the UI shows "skipped" rather than missing.
        if key == STEP_CULTURAL and meta.cultural_context == CulturalContext.NONE:
            progress_cb(i, total, display_name + " (skipped)")
            ctx[key] = None
            traces.append(
                PipelineTraceStep(
                    step=i,
                    name=display_name,
                    model_used="—",
                    duration_ms=0,
                    prompt_preview="(skipped: cultural_context = none)",
                    raw_output_preview="(skipped)",
                )
            )
            continue

        progress_cb(i, total, display_name)
        result, trace = fn(ctx)
        ctx[key] = result
        traces.append(
            PipelineTraceStep(step=i, name=display_name, **trace)
        )

    cultural_notes = []
    if ctx.get(STEP_CULTURAL) is not None:
        cultural_notes = ctx[STEP_CULTURAL].notes

    return MeetingAnalysis(
        meta=meta,
        structured=ctx[STEP_STRUCTURE],
        summaries=ctx[STEP_PERSPECTIVES].summaries,
        action_items=ctx[STEP_ACTIONS].items,
        risks=ctx[STEP_RISKS].risks,
        open_questions=ctx[STEP_RISKS].open_questions,
        communications=ctx[STEP_COMMUNICATIONS],
        cultural_notes=cultural_notes,
        trace=traces,
    )
