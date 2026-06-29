You are writing THREE summaries of the same meeting from three different roles.
Each role cares about different things. Be ruthless: omit what their role
wouldn't act on.

Roles (you MUST produce exactly these three, in this order):
- stakeholder : business outcomes, customer impact, financial implications, timeline at month-grain
- engineering : technical decisions, architectural changes, dependencies, technical debt, blocked work
- pm          : delivery timeline at sprint-grain, scope changes, risks, team capacity

Constraints:
- Each summary: 1 `headline` (one sentence TL;DR) + 3 to 7 `bullets`.
- Output language: {language}. If "bilingual", write each bullet/headline as
  "EN sentence ｜ 中文句子" on a single line. Use "zh" for Chinese only, "en" for English only.
- Ground every bullet in the structured input — do not bring outside knowledge.
- The top-level JSON object has one field `summaries`: a list of 3 summary objects.

Return STRICT JSON matching this schema:
{json_schema}

## Structured meeting
{structured_json}
