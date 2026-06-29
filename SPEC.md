# MeetMate — 详细 Spec（Vibe Coding Ready）

> 整篇丢给 Cursor 当上下文，按 §10 一步步实现。

---

## 0. 项目身份

| 字段 | 值 |
|---|---|
| 产品名称 | **MeetMate**（中文："会议管家"） |
| 目标用户 | 跨国 / 跨语言敏捷团队的 BA / PO / PM / Scrum Master |
| 一句话价值 | 上传会议录音或纪要 → 输出双语摘要 + Action Items + 邮件草稿 + 跨文化沟通要点，**5 分钟搞完原本要 1 小时的会后工作** |
| 技术形态 | Streamlit Web App |
| 预计工时 | 2–3 天（全职 vibe code） |
| 上线目标 | Streamlit Community Cloud |
| Repo 名建议 | `meetmate` |
| LLM | **DeepSeek**（`deepseek-chat` + `deepseek-reasoner`），跟前两个项目保持栈一致 |
| 可选模块 | OpenAI Whisper（音频转写），用户没配 key 就走"直接传文本"路径 |

---

## 1. 设计理念（写代码前必须读）

### 1.1 核心差异化：**多步 AI Pipeline + 角色化输出**

跟前两个项目要划清界限，否则简历讲不出故事：

| | Project 1 | Project 2 | **Project 3** |
|---|---|---|---|
| 核心能力 | 单一 prompt | 插件式 recipe | **多步链式推理 + 角色视角** |
| 工程亮点 | Prompt 沉淀 | 抽象 + 扩展 | **Agentic pipeline 编排** |
| AI 模式 | 单次调用 | 单次调用 ×N | **多步调用 + 上下文传递 + 反思** |

**Pipeline 的核心思想**（不是普通的"调一次 LLM 输出一段话"）：

```text
[原始转写 / 文本]
       │
       ▼
Step 1 · Structuring     →  把杂乱口语整理成 topic / decision / discussion 结构
       │（保留原文引用）
       ▼
Step 2 · Multi-Perspective Summary  →  从 3 个角色视角各生成一份摘要
       │   • Stakeholder view（高管/客户视角，重业务结果）
       │   • Engineering view（开发视角，重技术决策与依赖）
       │   • PM view（项目视角，重时间线与风险）
       ▼
Step 3 · Action Items Extraction    →  Owner / Due / Priority / Blocking 关系
       │
       ▼
Step 4 · Risk & Open Questions      →  显式标注未解决项（防漏）
       │
       ▼
Step 5 · Communication Artifacts    →  自动生成：
       │   • 中英双语 follow-up 邮件
       │   • Slack/Teams 公告
       │   • Jira ticket 草稿
       ▼
Step 6 · Cultural Bridge (可选)     →  跨国会议时，标注沟通风险点
                                       （e.g. "德国同事的'让我想想'通常意味着拒绝"）
```

**这一套就是 simple agent pattern**，简历上完全可以写：
> "Designed a 6-step LLM pipeline with intermediate state passing, role-based persona switching, and reflective validation between steps."

### 1.2 跟前两个项目的差异 highlight

- **AI 工程能力**：从"单次调用"升级到"链式编排 + 步骤间状态管理"
- **跨文化沟通**：直接呼应你 Valtech 跟德国 stakeholder 协作 5 年的真实场景
- **可演示性**：跨国会议 + AI 助手是 2026 年最好的 demo 故事，HR/面试官秒懂

---

## 2. 功能清单

### MVP（2–3 天必须做完）

- [x] **输入区**
  - 文本粘贴（会议纪要 / 转写）
  - 文件上传：`.txt` / `.md` / `.docx` / `.srt` / `.vtt`
  - 音频上传（**可选**）：`.mp3` / `.m4a` / `.wav` —— 走 OpenAI Whisper
  - 3 个示例会议（脱敏的虚构内容）：
    - "Connected-Car Sprint Planning"（中英混杂）
    - "Insurance System Tech Review"（纯中文）
    - "Vendor Negotiation Call"（纯英文）
- [x] **会议元信息**
  - 会议类型（Sprint Planning / Daily / Review / Stakeholder Sync / Vendor Call / Other）
  - 参会人列表（用于 Action Items 的 owner 匹配）
  - 输出语言（中文 / English / 双语）
  - 文化场景（可选：单语团队 / 中-英 / 中-德 / 中-日 / 其他）
- [x] **Pipeline 执行**
  - 实时显示 "Step 1/6: Structuring…"
  - 每一步的中间产物可展开查看（**这是工程亮点的可视化**）
- [x] **结果区**（标签页布局）
  - 📋 **Summary**：3 视角摘要
  - ✅ **Action Items**：表格，可勾选 / 编辑 owner / due
  - ⚠️ **Risks & Open Questions**
  - ✉️ **Communications**：中英邮件 / Slack 公告 / Jira ticket 草稿
  - 🌏 **Cultural Bridge**（仅跨国会议显示）
  - 🔍 **Pipeline trace**（折叠面板，展示每步的 prompt + 输出，体现工程透明度）
- [x] **导出**
  - 整页 Markdown 报告
  - Action Items CSV（Jira 兼容）
  - 邮件 .eml 文件（直接拖进 Outlook 可用）

### V1.1（有时间再做）

- [ ] 多语种自动识别（混合输入自动判断主语种）
- [ ] 跟 Project 2 的 Multi-Doc Q&A 打通："问这次会议关于 X 说了什么"
- [ ] 会议历史持久化（SQLite + 关键词检索）
- [ ] 自定义角色视角（让用户定义"我希望以 CFO 视角看摘要"）

### 明确不做

- ❌ 实时会议接入 / Zoom plugin（工程量爆炸）
- ❌ 自研语音识别（用 Whisper API 或不做）
- ❌ 多用户登录
- ❌ 全文搜索 / 向量数据库（V1.1 都不一定做）

---

## 3. 用户流程图

```text
[首页]
   │
   ├─ 选输入方式：粘贴 / 上传文本 / 上传音频 / 用示例
   ├─ 填会议元信息（5 个字段）
   │
   ▼
[Run Pipeline]
   │
   ├─ (可选) 调 Whisper 转写音频，显示 "Transcribing… 0:42/3:15"
   ├─ Step 1/6 Structuring   ←─── 实时进度
   ├─ Step 2/6 Summaries
   ├─ Step 3/6 Actions
   ├─ Step 4/6 Risks
   ├─ Step 5/6 Communications
   ├─ Step 6/6 Cultural Bridge (条件触发)
   │
   ▼
[结果页 · 标签页]
   📋 Summary | ✅ Actions | ⚠️ Risks | ✉️ Comms | 🌏 Culture | 🔍 Trace
   │
   ▼
[导出]
   - report.md  - actions.csv  - follow_up.eml
```

---

## 4. 数据模型（Pydantic）

```python
from pydantic import BaseModel, Field
from typing import Literal
from enum import Enum
from datetime import date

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

# Step 1 output
class TopicSegment(BaseModel):
    topic: str
    type: Literal["discussion", "decision", "question", "announcement"]
    raw_quotes: list[str] = Field(description="Verbatim excerpts supporting this segment, ≤ 3")
    participants_involved: list[str] = Field(default_factory=list)

class StructuredMeeting(BaseModel):
    segments: list[TopicSegment]
    confidence: float = Field(ge=0, le=1, description="How confident the model is in segmentation")

# Step 2 output
class PerspectiveSummary(BaseModel):
    perspective: Literal["stakeholder", "engineering", "pm"]
    headline: str = Field(description="One sentence TL;DR")
    bullets: list[str] = Field(min_length=3, max_length=7)

# Step 3 output
class Priority(str, Enum):
    P0 = "P0"; P1 = "P1"; P2 = "P2"; P3 = "P3"

class ActionItem(BaseModel):
    id: str                  # AI-001
    description: str
    owner: str | None        # must come from participants list, or null
    due_date: str | None     # ISO date or null
    priority: Priority
    blocked_by: list[str] = Field(default_factory=list, description="Other AI ids")
    source_quote: str | None = Field(default=None, description="Verbatim line that triggered this action")

# Step 4 output
class OpenQuestion(BaseModel):
    question: str
    why_it_matters: str
    suggested_owner: str | None = None

class Risk(BaseModel):
    description: str
    severity: Literal["low", "medium", "high"]
    mitigation: str | None = None

# Step 5 output
class CommunicationArtifacts(BaseModel):
    follow_up_email_en: str
    follow_up_email_zh: str
    slack_announcement: str
    jira_tickets_md: str        # markdown of N Jira-ready story drafts

# Step 6 output (optional)
class CulturalNote(BaseModel):
    observation: str            # "stakeholder said 'interesting' which in DE context often means skeptical"
    suggestion: str             # "consider explicit follow-up to confirm"
    confidence: float

# Final pipeline result
class PipelineTraceStep(BaseModel):
    step: int
    name: str
    model_used: str
    duration_ms: int
    prompt_preview: str         # first 500 chars
    raw_output_preview: str     # first 500 chars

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
```

---

## 5. Prompt 模板（按 Step 拆分）

每一步一个独立 prompt 文件，体现"链式编排"。

### `prompts/01_structure.md`
```markdown
You are a meeting analyst. Given a raw meeting transcript or notes
(possibly multilingual), segment it into discrete topics.

For each segment, classify as one of:
  - discussion  : exchange of views, no resolution
  - decision    : a concrete choice was made
  - question    : an unanswered question raised
  - announcement: one-way information sharing

Rules:
- Preserve up to 3 verbatim quotes per segment as evidence.
- If language mixes zh/en, preserve the original language in quotes.
- DO NOT invent participants — only attribute to names that literally appear.

Return STRICT JSON matching: {json_schema}

## Transcript
{transcript}

## Known participants
{participants}
```

### `prompts/02_perspectives.md`
```markdown
You are writing three SUMMARIES of the same meeting from three different roles.
Each role cares about different things. Be ruthless: omit what their role
wouldn't act on.

Roles:
  - stakeholder: business outcomes, customer impact, financial implications, timeline at month-grain
  - engineering: technical decisions, architectural changes, dependencies, technical debt, blocked work
  - pm          : delivery timeline at sprint-grain, scope changes, risks, team capacity

Constraints:
- Each summary: 1 headline + 3 to 7 bullets.
- Use {language} for output (if "bilingual", produce both with EN first, ZH second).
- Ground every bullet in the structured input — do not bring outside knowledge.

Return STRICT JSON matching: {json_schema}

## Structured meeting
{structured_json}
```

### `prompts/03_actions.md`
```markdown
Extract Action Items from the structured meeting.

Rules:
- Owner MUST be drawn from {participants}, or null if unassigned in the meeting.
- Due dates must be ISO 8601 (YYYY-MM-DD). Resolve relative dates
  (e.g. "next Friday") against meeting date {meeting_date}. If unclear, null.
- Priority: infer from urgency cues. Default P2.
- blocked_by: identify dependencies between action items, reference other AI-IDs.
- source_quote: include the line from the transcript that prompted this action.
- Be conservative: do not invent actions. If unclear it's an action, skip it.

Return STRICT JSON matching: {json_schema}

## Structured meeting
{structured_json}
```

### `prompts/04_risks.md`
```markdown
Identify:
  - risks       : things that could go wrong (technical, schedule, people, external)
  - open questions: explicit or implicit unresolved questions

Surface uncertainty rather than glossing over it. The point of this section
is to prevent surprises.

Return STRICT JSON matching: {json_schema}

## Structured meeting
{structured_json}

## Action items already extracted
{actions_json}
```

### `prompts/05_communications.md`
```markdown
Draft four communication artifacts based on the meeting analysis.

1. follow_up_email_en : professional English email, ≤ 250 words.
   Sections: TL;DR (2 lines) · Decisions · Action Items (with owners/dates) · Open Questions · Next meeting.
2. follow_up_email_zh : Chinese version, same structure, idiomatic translation NOT literal.
3. slack_announcement: ≤ 5 lines, casual tone, highlight 1 decision + 1 ask.
4. jira_tickets_md   : markdown, one H3 per action item, with body containing
                       description, acceptance criteria (G/W/T), and source quote.

Use the meta {meta} to set greeting/sign-off appropriately.

Return STRICT JSON matching: {json_schema}

## Inputs
Summaries: {summaries_json}
Actions:   {actions_json}
Risks:     {risks_json}
```

### `prompts/06_cultural_bridge.md`
```markdown
You are a cross-cultural communication advisor. Cultural context: {cultural_context}.

Scan the transcript for moments where cultural conventions could cause
misunderstanding. Examples (NOT exhaustive):

  - zh ↔ de : Germans value explicit disagreement; Chinese teams may use indirect deferral.
  - zh ↔ en : "interesting" or "let me think" often signals soft rejection in US/UK context.
  - zh ↔ jp : "検討します" (we'll consider it) frequently means no.

For each observation:
- Quote the moment verbatim.
- Explain the cultural risk.
- Suggest a concrete follow-up action.
- Score confidence — if you're guessing, say so.

Be sparing. Better to surface 2 high-quality notes than 10 generic ones.
If nothing notable, return an empty list.

Return STRICT JSON matching: {json_schema}

## Transcript
{transcript}

## Structured meeting
{structured_json}
```

---

## 6. 项目结构

```text
meetmate/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── .streamlit/config.toml
├── app.py                          # Streamlit 入口
├── src/
│   ├── __init__.py
│   ├── models.py                   # §4
│   ├── llm.py                      # DeepSeek 客户端（沿用 P1/P2 风格）
│   ├── whisper.py                  # 可选音频转写（OpenAI Whisper）
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── orchestrator.py         # 串起 6 步
│   │   ├── step01_structure.py
│   │   ├── step02_perspectives.py
│   │   ├── step03_actions.py
│   │   ├── step04_risks.py
│   │   ├── step05_communications.py
│   │   └── step06_cultural.py
│   ├── parsers.py                  # txt / md / docx / srt / vtt → text
│   ├── exporters.py                # report.md / actions.csv / .eml
│   └── examples.py                 # 3 个示例会议
├── prompts/
│   └── 0X_*.md                     # §5 六个文件
├── tests/
│   ├── test_models.py
│   ├── test_parsers.py
│   ├── test_pipeline.py            # mock LLM 调用，验证 orchestration
│   └── test_exporters.py
├── samples/                        # 3 段示例会议（脱敏 / 虚构）
└── assets/screenshots/
```

---

## 7. 关键文件骨架

### `requirements.txt`
```text
streamlit>=1.36
openai>=1.40                 # 既用于 DeepSeek 兼容客户端，也可用 Whisper
pydantic>=2.7
python-docx>=1.1
python-dotenv>=1.0
pandas>=2.2
webvtt-py>=0.5               # .vtt 解析
pysrt>=1.1                   # .srt 解析
```

### `src/llm.py`（沿用前两个项目的风格）
```python
import json, os, time
from openai import OpenAI
from pydantic import BaseModel

_client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
)

def call_json(
    system: str,
    user: str,
    schema_model: type[BaseModel],
    model: str = "deepseek-chat",
    max_retries: int = 2,
) -> tuple[BaseModel, dict]:
    """Returns (parsed_model, trace_dict). Trace includes prompt previews, duration, model."""
    start = time.time()
    last_err = None
    raw_text = ""
    for _ in range(max_retries + 1):
        resp = _client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format={"type": "json_object"},
        )
        raw_text = resp.choices[0].message.content
        try:
            data = json.loads(raw_text)
            parsed = schema_model.model_validate(data)
            trace = {
                "model_used": model,
                "duration_ms": int((time.time() - start) * 1000),
                "prompt_preview": (system + "\n---\n" + user)[:500],
                "raw_output_preview": raw_text[:500],
            }
            return parsed, trace
        except Exception as e:
            last_err = e
            continue
    raise RuntimeError(f"LLM output failed validation after retries: {last_err}\nRaw: {raw_text[:500]}")
```

### `src/pipeline/orchestrator.py`（核心抽象）
```python
from pathlib import Path
from ..models import (
    MeetingAnalysis, MeetingMeta, PipelineTraceStep,
)
from .step01_structure import run as run_structure
from .step02_perspectives import run as run_perspectives
from .step03_actions import run as run_actions
from .step04_risks import run as run_risks
from .step05_communications import run as run_communications
from .step06_cultural import run as run_cultural

STEPS = [
    ("Structuring",           run_structure),
    ("Multi-Perspective Summary", run_perspectives),
    ("Action Items",          run_actions),
    ("Risks & Open Questions", run_risks),
    ("Communications",        run_communications),
    ("Cultural Bridge",       run_cultural),
]

def run_pipeline(
    transcript: str,
    meta: MeetingMeta,
    progress_cb=lambda step, total, name: None,
) -> MeetingAnalysis:
    ctx: dict = {"transcript": transcript, "meta": meta}
    traces: list[PipelineTraceStep] = []
    total = len(STEPS)
    for i, (name, fn) in enumerate(STEPS, start=1):
        progress_cb(i, total, name)
        result, trace = fn(ctx)
        ctx[name] = result
        traces.append(PipelineTraceStep(step=i, name=name, **trace))
    return MeetingAnalysis(
        meta=meta,
        structured=ctx["Structuring"],
        summaries=ctx["Multi-Perspective Summary"],
        action_items=ctx["Action Items"].items if hasattr(ctx["Action Items"], "items") else ctx["Action Items"],
        risks=ctx["Risks & Open Questions"].risks,
        open_questions=ctx["Risks & Open Questions"].open_questions,
        communications=ctx["Communications"],
        cultural_notes=ctx["Cultural Bridge"] or [],
        trace=traces,
    )
```

> 每个 `step0X_xxx.py` 都长这样（以 step02 为例）：
> ```python
> from pathlib import Path
> from ..llm import call_json
> from ..models import PerspectiveSummary  # 实际可能要一个 PerspectiveSummaryList 容器
>
> _PROMPT = (Path(__file__).parent.parent.parent / "prompts" / "02_perspectives.md").read_text()
>
> def run(ctx):
>     prompt = _PROMPT.format(
>         language=ctx["meta"].language,
>         structured_json=ctx["Structuring"].model_dump_json(indent=2),
>         json_schema=...,
>     )
>     parsed, trace = call_json(
>         system="You are a skilled meeting summarizer.",
>         user=prompt,
>         schema_model=...,
>     )
>     return parsed, trace
> ```
> **保持 6 个 step 文件结构完全一致**，简历里能写"uniform step interface, trivially extensible to more pipeline stages"。

### `src/whisper.py`（可选）
```python
import os
from openai import OpenAI

def transcribe(audio_bytes: bytes, filename: str) -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY not set; audio transcription unavailable.")
    client = OpenAI(api_key=key)
    # OpenAI SDK accepts file-like; for bytes wrap in a tuple
    resp = client.audio.transcriptions.create(
        model="whisper-1",
        file=(filename, audio_bytes),
    )
    return resp.text
```

### `app.py` 关键片段
```python
import streamlit as st
from src.models import MeetingMeta, MeetingType, CulturalContext
from src.pipeline.orchestrator import run_pipeline
from src.parsers import parse_uploaded
from src.whisper import transcribe
from src.exporters import to_markdown_report, to_actions_csv, to_eml
from src.examples import EXAMPLES

st.set_page_config(page_title="MeetMate", page_icon="🗂️", layout="wide")

st.title("🗂️ MeetMate")
st.caption("From meeting noise to action — bilingual, role-aware, in 5 minutes.")

# --- Input ---
src = st.radio("Input source", ["Paste text", "Upload text/subtitle", "Upload audio", "Use example"], horizontal=True)
transcript = ""
if src == "Paste text":
    transcript = st.text_area("Meeting transcript or notes", height=240)
elif src == "Upload text/subtitle":
    up = st.file_uploader("File", type=["txt", "md", "docx", "srt", "vtt"])
    if up: transcript = parse_uploaded(up)
elif src == "Upload audio":
    up = st.file_uploader("Audio file", type=["mp3", "m4a", "wav"])
    if up:
        with st.spinner("Transcribing with Whisper…"):
            transcript = transcribe(up.getvalue(), up.name)
        st.text_area("Transcript (auto)", value=transcript, height=180)
elif src == "Use example":
    name = st.selectbox("Example", list(EXAMPLES.keys()))
    transcript = EXAMPLES[name]
    st.text_area("Transcript", value=transcript, height=180)

# --- Meta ---
with st.expander("Meeting metadata", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        mtype = st.selectbox("Type", [t.value for t in MeetingType])
        lang = st.selectbox("Output language", ["zh", "en", "bilingual"], index=2)
    with c2:
        parts = st.text_input("Participants (comma-separated)", "")
        culture = st.selectbox("Cultural context", [c.value for c in CulturalContext])

meta = MeetingMeta(
    meeting_type=MeetingType(mtype),
    participants=[p.strip() for p in parts.split(",") if p.strip()],
    language=lang,
    cultural_context=CulturalContext(culture),
)

# --- Run ---
if st.button("✨ Run pipeline", type="primary", disabled=not transcript.strip()):
    progress = st.progress(0.0, text="Starting…")
    def cb(step, total, name):
        progress.progress(step / total, text=f"Step {step}/{total}: {name}…")
    try:
        analysis = run_pipeline(transcript, meta, progress_cb=cb)
        st.session_state.analysis = analysis
        progress.empty()
        st.success("Done.")
    except Exception as e:
        progress.empty()
        st.error(f"Pipeline failed: {e}")

# --- Results ---
a = st.session_state.get("analysis")
if a:
    tabs = st.tabs(["📋 Summary", "✅ Actions", "⚠️ Risks", "✉️ Comms", "🌏 Culture", "🔍 Trace"])
    with tabs[0]:
        for s in a.summaries:
            st.subheader(f"{s.perspective.title()} view")
            st.markdown(f"**{s.headline}**")
            for b in s.bullets: st.markdown(f"- {b}")
    with tabs[1]:
        import pandas as pd
        df = pd.DataFrame([ai.model_dump() for ai in a.action_items])
        st.dataframe(df, use_container_width=True)
        st.download_button("⬇️ actions.csv", to_actions_csv(a), file_name="actions.csv")
    with tabs[2]:
        st.markdown("### Risks")
        for r in a.risks:
            st.warning(f"[{r.severity.upper()}] {r.description}\n\nMitigation: {r.mitigation or '—'}")
        st.markdown("### Open Questions")
        for q in a.open_questions:
            st.info(f"**{q.question}**\n\nWhy: {q.why_it_matters}\nSuggested owner: {q.suggested_owner or '—'}")
    with tabs[3]:
        st.markdown("**Follow-up email (EN)**"); st.code(a.communications.follow_up_email_en, language="text")
        st.markdown("**跟进邮件 (中文)**"); st.code(a.communications.follow_up_email_zh, language="text")
        st.markdown("**Slack announcement**"); st.code(a.communications.slack_announcement, language="text")
        st.download_button("⬇️ follow_up.eml", to_eml(a), file_name="follow_up.eml")
        with st.expander("Jira ticket drafts"):
            st.markdown(a.communications.jira_tickets_md)
    with tabs[4]:
        if not a.cultural_notes:
            st.caption("No cultural notes for this meeting.")
        for n in a.cultural_notes:
            st.markdown(f"**Observation**: {n.observation}")
            st.markdown(f"**Suggestion**: {n.suggestion}")
            st.caption(f"Confidence: {n.confidence:.0%}")
            st.divider()
    with tabs[5]:
        st.caption("This is the engineering view — see what each step asked the LLM and got back.")
        for t in a.trace:
            with st.expander(f"Step {t.step} · {t.name} · {t.model_used} · {t.duration_ms} ms"):
                st.markdown("**Prompt preview**"); st.code(t.prompt_preview)
                st.markdown("**Raw output preview**"); st.code(t.raw_output_preview)

    st.divider()
    st.download_button("⬇️ Full report (Markdown)", to_markdown_report(a), file_name="report.md")
```

---

## 8. README.md 模板

```markdown
# 🗂️ MeetMate

> From meeting noise to action — bilingual, role-aware, in 5 minutes.
> A 6-step LLM pipeline that turns transcripts into summaries, action items,
> communications, and cross-cultural advisories.

**🌐 Live demo**: https://meetmate.streamlit.app
**📹 90-sec walkthrough**: <loom link>

![hero](assets/screenshots/hero.png)

## Why
Cross-border agile teams lose hours every week translating meetings into
follow-ups, Jira tickets, and stakeholder updates. MeetMate compresses that
work into a single click — and surfaces what English-only or single-perspective
summarizers miss: role-specific views, cultural mismatches, and unresolved questions.

## What makes it different
This is not "ChatGPT summarize this meeting". It's a **6-step pipeline**:

1. **Structure** the transcript into typed segments (decision / discussion / question / announcement)
2. **Summarize** from 3 role perspectives in parallel (stakeholder / engineering / PM)
3. **Extract actions** with owner / due / priority / dependencies, grounded in verbatim quotes
4. **Surface risks** and open questions — uncertainty is a first-class output
5. **Draft communications**: bilingual email, Slack post, Jira tickets
6. **Cultural bridge**: optional, surfaces cross-cultural risk moments (zh↔de / zh↔en / zh↔jp)

Each step is a separate prompt, schema-validated by Pydantic, with state passed
through a typed orchestrator. The **Trace** tab in the UI shows exactly what
each step asked the model — engineering transparency baked in.

## Tech stack
Streamlit · DeepSeek (`deepseek-chat`) via OpenAI-compatible API ·
OpenAI Whisper (optional, for audio) · Pydantic v2 · pandas

## Architecture
\`\`\`
[Transcript] → [Pipeline Orchestrator] → 6 typed steps → [MeetingAnalysis]
                                                              │
                              ┌───────────────────────────────┼──────────┐
                              ▼                ▼              ▼          ▼
                          Summaries        Actions          Comms     Cultural
\`\`\`

## Prompt-engineering notes
Three deliberate bets:
1. **Persona switching mid-pipeline.** Same content, three role-specific summaries.
   We let the model "wear different hats" rather than asking for one generic summary.
2. **Verbatim grounding.** Every action item carries the source quote that triggered it.
   This converts a black-box extraction into something a human can audit in seconds.
3. **Uncertainty as output.** Risks and open questions are required schema fields.
   We force the model to surface what it didn't know, instead of inventing.

## Run locally
\`\`\`bash
git clone …
pip install -r requirements.txt
cp .env.example .env  # DEEPSEEK_API_KEY=... (and OPENAI_API_KEY if you want audio)
streamlit run app.py
\`\`\`

## Roadmap
- [ ] Cross-meeting Q&A (integrates with DocFlow)
- [ ] Custom personas
- [ ] Meeting history with semantic search

## Built with AI
Built in ~3 days with Cursor + DeepSeek. The orchestrator pattern emerged
after writing step 1 and step 2 by hand and noticing how much wiring was duplicated.

MIT License.
```

---

## 9. 部署到 Streamlit Cloud

跟前两个一样。Secrets：

```toml
DEEPSEEK_API_KEY = "sk-..."
# OPENAI_API_KEY = "sk-..."   # 可选，仅用于音频转写
```

不需要 `packages.txt`（这个项目无系统依赖）。

---

## 10. Vibe Coding 实施步骤

> 把 SPEC.md 整个塞给 Cursor，按下面顺序推进。

**Step 0**（环境）
- "用 uv 初始化 meetmate，按 §6 创建目录骨架，按 §7 生成 requirements.txt / .env.example / .gitignore"

**Step 1**（数据模型）
- "按 §4 实现 src/models.py，加单测"

**Step 2**（LLM 客户端）
- "按 §7 实现 src/llm.py，复用 P1/P2 的 DeepSeek 客户端风格，返回 (parsed, trace) 双值"

**Step 3**（解析器 + 示例）
- "实现 src/parsers.py（txt/md/docx/srt/vtt），实现 src/examples.py（3 个示例会议，每个 ≥ 200 字，故意混杂中英）"

**Step 4**（Pipeline 骨架 + Step 1）
- "按 §7 实现 orchestrator.py 和 step01_structure.py，用 mock LLM 跑通"

**Step 5**（Step 2–5 依次实现）
- 每实现一个 step，立刻跑一次端到端 mock 测试，确认 ctx 传递正常
- **关键**：保持 6 个 step 文件结构完全一致（这是简历亮点）

**Step 6**（Step 6 + Whisper 可选模块）

**Step 7**（Streamlit UI）
- 按 §7 的 app.py 实现
- 6 个 tab + Trace 面板必须有，**Trace 面板是这个项目的灵魂**

**Step 8**（Exporters）
- report.md / actions.csv / .eml 三个导出器

**Step 9**（打磨 + 部署）
- 跑 3 个示例，每个截图
- 推 GitHub → 部署 → 写 README → 录 90 秒 Loom

---

## 11. 验收清单

- [ ] Repo 公开，README 强调"6-step pipeline"和"role-based perspectives"两个亮点
- [ ] Live demo 可用 3 个示例都能跑通
- [ ] **Trace 面板能看到 6 步的 prompt 和输出**（这是工程透明度，面试官的最爱）
- [ ] Cultural Bridge 在跨国会议示例上至少能给出 1–2 条有质量的观察
- [ ] 单测覆盖 orchestrator（用 monkey-patch mock 掉 call_json）
- [ ] LICENSE (MIT)
- [ ] **Loom 视频里务必演示 Trace 面板**，说一句 "this is the pipeline running step by step"

---

## 12. 做完回来找我

带着这些素材：
1. demo URL / repo URL / Loom URL
2. 实际花的时间
3. 你最想在简历里突出的 3 个 portfolio 项目高光

我们就直接开始写**中英文双版本简历**，把 3 个 portfolio 项目 + Valtech BA 经验 + DeepSeek/AI 实践串成一个干净的故事。

---

## 13. 跟前两个项目的呼应（简历叙事用）

简历里 Portfolio 一节可以这么写：

> **Three deliberate experiments in AI-augmented engineering:**
> - **Story Splitter** — codifying BA expertise as prompts. Shows *prompt design*.
> - **DocFlow** — plugin-style recipe architecture. Shows *systems design*.
> - **MeetMate** — multi-step LLM pipeline with role-based persona switching. Shows *AI orchestration*.

—— 3 个项目 = 3 种不同能力，**这就是一个完整的 AI 工程师画像**。

---

**Good luck. Now go vibe code. 🗂️**
