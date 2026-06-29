"""MeetMate · Streamlit entry point.

The UI is intentionally thin: gather inputs → run the typed 6-step pipeline →
render results across tabs, with a Trace tab exposing per-step prompt + output
for engineering transparency.
"""

from __future__ import annotations

import os
from typing import cast

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.examples import EXAMPLE_META, EXAMPLES
from src.exporters import to_actions_csv, to_eml, to_markdown_report
from src.models import CulturalContext, MeetingMeta, MeetingType
from src.parsers import parse_uploaded
from src.pipeline.orchestrator import run_pipeline

load_dotenv()

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------

st.set_page_config(page_title="MeetMate", page_icon="🗂️", layout="wide")

st.title("🗂️ MeetMate")
st.caption("From meeting noise to action — bilingual, role-aware, in 5 minutes.")

with st.sidebar:
    st.markdown("### About")
    st.markdown(
        "**6-step LLM pipeline** for cross-border agile teams:\n\n"
        "1. Structure\n"
        "2. Multi-perspective summary\n"
        "3. Action items\n"
        "4. Risks & open questions\n"
        "5. Communications (EN/ZH/Slack/Jira)\n"
        "6. Cultural bridge (optional)\n"
    )
    if not os.environ.get("DEEPSEEK_API_KEY"):
        st.error("`DEEPSEEK_API_KEY` not set. Add to `.env` or Streamlit secrets.")
    else:
        st.success("DeepSeek API key detected.")
    if os.environ.get("OPENAI_API_KEY"):
        st.success("Whisper (audio) available.")
    else:
        st.info("Set `OPENAI_API_KEY` to enable audio transcription (optional).")

# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------

st.markdown("## 1 · Input")

src = st.radio(
    "Input source",
    ["Paste text", "Upload text/subtitle", "Upload audio", "Use example"],
    horizontal=True,
)

transcript: str = st.session_state.get("transcript", "")
prefill_meta: MeetingMeta | None = None

if src == "Paste text":
    transcript = st.text_area(
        "Meeting transcript or notes",
        value=transcript if src == "Paste text" else "",
        height=240,
        placeholder="Paste raw transcript or rough notes here...",
    )
elif src == "Upload text/subtitle":
    up = st.file_uploader("File", type=["txt", "md", "docx", "srt", "vtt"])
    if up is not None:
        try:
            transcript = parse_uploaded(up)
            st.text_area("Parsed transcript", value=transcript, height=180)
        except Exception as e:
            st.error(f"Failed to parse file: {e}")
elif src == "Upload audio":
    up = st.file_uploader("Audio file", type=["mp3", "m4a", "wav"])
    if up is not None:
        from src.whisper import is_available, transcribe

        if not is_available():
            st.error("OPENAI_API_KEY not set — cannot transcribe audio.")
        else:
            with st.spinner("Transcribing with Whisper…"):
                transcript = transcribe(up.getvalue(), up.name)
            st.text_area("Transcript (auto)", value=transcript, height=180)
elif src == "Use example":
    name = st.selectbox("Example", list(EXAMPLES.keys()))
    transcript = EXAMPLES[name]
    prefill_meta = EXAMPLE_META[name]
    st.text_area("Transcript", value=transcript, height=200)

st.session_state["transcript"] = transcript

# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------

st.markdown("## 2 · Meeting metadata")

with st.container(border=True):
    c1, c2 = st.columns(2)
    with c1:
        mtype_default = prefill_meta.meeting_type.value if prefill_meta else MeetingType.SPRINT_PLANNING.value
        mtype = st.selectbox(
            "Type",
            [t.value for t in MeetingType],
            index=[t.value for t in MeetingType].index(mtype_default),
        )
        lang_default = prefill_meta.language if prefill_meta else "bilingual"
        lang = st.selectbox(
            "Output language",
            ["zh", "en", "bilingual"],
            index=["zh", "en", "bilingual"].index(lang_default),
        )
        title = st.text_input(
            "Title (optional)",
            value=prefill_meta.title if prefill_meta else "",
        )
    with c2:
        parts_default = ", ".join(prefill_meta.participants) if prefill_meta else ""
        parts = st.text_input(
            "Participants (comma-separated)",
            value=parts_default,
            help="Used to constrain action-item owners.",
        )
        culture_default = (
            prefill_meta.cultural_context.value if prefill_meta else CulturalContext.NONE.value
        )
        culture = st.selectbox(
            "Cultural context",
            [c.value for c in CulturalContext],
            index=[c.value for c in CulturalContext].index(culture_default),
        )
        meeting_date = st.text_input(
            "Meeting date (YYYY-MM-DD, optional)",
            value=prefill_meta.meeting_date if prefill_meta and prefill_meta.meeting_date else "",
        )

meta = MeetingMeta(
    meeting_type=MeetingType(mtype),
    participants=[p.strip() for p in parts.split(",") if p.strip()],
    language=cast("str", lang),  # validated by Pydantic
    cultural_context=CulturalContext(culture),
    title=title or None,
    meeting_date=meeting_date or None,
)

# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

st.markdown("## 3 · Run pipeline")

run_clicked = st.button(
    "✨ Run pipeline",
    type="primary",
    disabled=not transcript.strip(),
    use_container_width=True,
)

if run_clicked:
    progress = st.progress(0.0, text="Starting…")

    def cb(step: int, total: int, name: str) -> None:
        progress.progress(step / total, text=f"Step {step}/{total}: {name}…")

    try:
        analysis = run_pipeline(transcript, meta, progress_cb=cb)
        st.session_state["analysis"] = analysis
        progress.empty()
        st.success("Pipeline complete.")
    except Exception as e:
        progress.empty()
        st.error(f"Pipeline failed: {e}")

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------

a = st.session_state.get("analysis")
if a is not None:
    st.markdown("## 4 · Results")
    tabs = st.tabs(
        ["📋 Summary", "✅ Actions", "⚠️ Risks", "✉️ Comms", "🌏 Culture", "🔍 Trace"]
    )

    with tabs[0]:
        for s in a.summaries:
            st.subheader(f"{s.perspective.title()} view")
            st.markdown(f"**{s.headline}**")
            for b in s.bullets:
                st.markdown(f"- {b}")
            st.divider()

    with tabs[1]:
        if a.action_items:
            df = pd.DataFrame([ai.model_dump() for ai in a.action_items])
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "⬇️ actions.csv",
                to_actions_csv(a),
                file_name="actions.csv",
                mime="text/csv",
            )
        else:
            st.caption("No action items extracted.")

    with tabs[2]:
        st.markdown("### Risks")
        if not a.risks:
            st.caption("No risks identified.")
        for r in a.risks:
            color = {"high": "error", "medium": "warning", "low": "info"}[r.severity]
            getattr(st, color)(
                f"**[{r.severity.upper()}]** {r.description}\n\n"
                f"_Mitigation:_ {r.mitigation or '—'}"
            )
        st.markdown("### Open Questions")
        if not a.open_questions:
            st.caption("No open questions.")
        for q in a.open_questions:
            st.info(
                f"**{q.question}**\n\n"
                f"_Why it matters:_ {q.why_it_matters}\n\n"
                f"_Suggested owner:_ {q.suggested_owner or '—'}"
            )

    with tabs[3]:
        st.markdown("**Follow-up email (EN)**")
        st.code(a.communications.follow_up_email_en, language="text")
        st.markdown("**跟进邮件 (中文)**")
        st.code(a.communications.follow_up_email_zh, language="text")
        st.markdown("**Slack announcement**")
        st.code(a.communications.slack_announcement, language="text")
        st.download_button(
            "⬇️ follow_up.eml",
            to_eml(a),
            file_name="follow_up.eml",
            mime="message/rfc822",
        )
        with st.expander("Jira ticket drafts"):
            st.markdown(a.communications.jira_tickets_md)

    with tabs[4]:
        if not a.cultural_notes:
            st.caption(
                "No cultural notes (set a non-`none` cultural context to enable Step 6)."
            )
        for n in a.cultural_notes:
            st.markdown(f"**Observation**: {n.observation}")
            st.markdown(f"**Suggestion**: {n.suggestion}")
            st.caption(f"Confidence: {n.confidence:.0%}")
            st.divider()

    with tabs[5]:
        st.caption(
            "Engineering view — exactly what each step asked the LLM and got back."
        )
        for t in a.trace:
            with st.expander(
                f"Step {t.step} · {t.name} · {t.model_used} · {t.duration_ms} ms"
            ):
                st.markdown("**Prompt preview**")
                st.code(t.prompt_preview)
                st.markdown("**Raw output preview**")
                st.code(t.raw_output_preview)

    st.divider()
    st.download_button(
        "⬇️ Full report (Markdown)",
        to_markdown_report(a),
        file_name="report.md",
        mime="text/markdown",
        use_container_width=True,
    )
