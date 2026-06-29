# 🗂️ MeetMate

> From meeting noise to action — bilingual, role-aware, in 5 minutes.
> A **6-step LLM pipeline** that turns transcripts into role-specific summaries,
> grounded action items, communication drafts, and cross-cultural advisories.

## Why

Cross-border agile teams lose hours every week translating meetings into
follow-ups, Jira tickets, and stakeholder updates. MeetMate compresses that
work into a single click — and surfaces what English-only or
single-perspective summarizers miss: role-specific views, cultural
mismatches, and unresolved questions.

## What makes it different

This isn't "ChatGPT, summarize this meeting." It's a **6-step pipeline** with
typed intermediate state:

1. **Structure** — segment the transcript into typed blocks (decision / discussion / question / announcement) with verbatim evidence
2. **Multi-perspective summary** — three role hats (stakeholder / engineering / PM), each ruthlessly filtered to what *that* role cares about
3. **Action items** — owner / due / priority / dependencies, every item carrying the source quote that triggered it
4. **Risks & open questions** — uncertainty is a first-class output, not glossed over
5. **Communications** — bilingual follow-up email, Slack announcement, Jira ticket drafts
6. **Cultural bridge** (optional) — surfaces cross-cultural risk moments for zh↔de / zh↔en / zh↔jp meetings

Each step is a separate prompt, schema-validated by Pydantic, with state passed
through a typed orchestrator. The **Trace** tab in the UI shows exactly what
each step asked the model and what came back — engineering transparency baked in.

## Tech stack

- **Streamlit** — UI
- **DeepSeek** (`deepseek-chat`) via the OpenAI-compatible API — the only model dependency for the core pipeline
- **OpenAI Whisper** (optional) — audio transcription
- **Pydantic v2** — every step's input and output is typed and validated
- **pandas** — action items rendering

## Architecture

```text
[Transcript]
     │
     ▼
[orchestrator.run_pipeline(transcript, meta)]
     │
     ├─► step01_structure        ─► StructuredMeeting
     ├─► step02_perspectives     ─► PerspectiveSummaryList   (reads structure)
     ├─► step03_actions          ─► ActionItemList           (reads structure)
     ├─► step04_risks            ─► RisksAndQuestions        (reads structure + actions)
     ├─► step05_communications   ─► CommunicationArtifacts   (reads summaries + actions + risks)
     └─► step06_cultural         ─► CulturalNoteList         (reads transcript + structure)
     │
     ▼
[MeetingAnalysis]  ─► Markdown report / actions.csv / follow_up.eml
```

Adding a 7th step is intentionally a one-liner: append to `STEPS` in
`src/pipeline/orchestrator.py`.

## Prompt-engineering bets

Three deliberate decisions:

1. **Persona switching mid-pipeline.** Same content, three role-specific
   summaries. We let the model wear different hats instead of asking for one
   generic summary.
2. **Verbatim grounding.** Every action item carries the source quote that
   triggered it. This converts a black-box extraction into something a human
   can audit in seconds.
3. **Uncertainty as output.** Risks and open questions are required schema
   fields. We force the model to surface what it didn't know, instead of
   inventing.

## Run locally

```bash
git clone <repo-url> meetmate
cd meetmate
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then edit DEEPSEEK_API_KEY=...
streamlit run app.py
```

Optional: set `OPENAI_API_KEY` in `.env` to enable audio (`.mp3` / `.m4a` /
`.wav`) transcription via Whisper.

## Run tests

```bash
pip install pytest
pytest -q
```

Tests use `monkeypatch` to mock `call_json`, so no API key is needed.

## Deployment (Streamlit Community Cloud)

In your Streamlit Cloud app **Secrets**:

```toml
DEEPSEEK_API_KEY = "sk-..."
# OPENAI_API_KEY = "sk-..."   # optional, audio only
```

No `packages.txt` required — this project has no system dependencies.

## Roadmap

- [ ] Cross-meeting Q&A (integrate with DocFlow)
- [ ] Custom personas ("show me the CFO view")
- [ ] Meeting history with semantic search
- [ ] Automatic main-language detection

## Built with AI

Built in ~3 days with Cursor + DeepSeek. The orchestrator pattern emerged
after writing step 1 and step 2 by hand and noticing how much wiring was
duplicated — refactoring to a uniform `run(ctx) -> (result, trace)` interface
made adding steps 3–6 nearly mechanical.

## License

MIT
