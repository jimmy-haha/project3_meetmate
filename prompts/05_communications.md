Draft four communication artifacts based on the meeting analysis.

1. `follow_up_email_en` : professional English email, ≤ 250 words.
   Sections (use these section headers):
   - TL;DR (2 lines)
   - Decisions
   - Action Items (with owners/dates)
   - Open Questions
   - Next Meeting (omit if unknown)
2. `follow_up_email_zh` : Chinese version, same structure, IDIOMATIC translation,
   not literal. Keep technical English terms in English where natural
   (e.g. "OTA pipeline", "Kafka", "P1").
3. `slack_announcement` : ≤ 5 lines, casual tone, highlight 1 key decision +
   1 ask. Use 1–2 emojis maximum.
4. `jira_tickets_md`    : Markdown. One `### AI-XXX — <title>` heading per action item.
   Body of each ticket:
   - **Description**: 2–3 sentences
   - **Acceptance Criteria**: Given / When / Then format
   - **Source**: the original quote that triggered this action

Use the meta below to pick an appropriate greeting / sign-off:
{meta}

Return STRICT JSON matching this schema:
{json_schema}

## Inputs
### Summaries
{summaries_json}

### Action items
{actions_json}

### Risks & open questions
{risks_json}
