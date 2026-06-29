Extract Action Items from the structured meeting.

Rules:
- `id`: assign sequential identifiers like AI-001, AI-002, ...
- `owner` MUST be drawn verbatim from this list: {participants}.
  If no clear owner in the meeting, set owner to null. Do NOT invent owners.
- `due_date` must be ISO 8601 (YYYY-MM-DD). Resolve relative dates
  (e.g. "next Friday", "周四前") against meeting date {meeting_date}.
  If a due date is genuinely unclear, use null.
- `priority`: infer from urgency cues (blocking other work → P0/P1; nice-to-have → P3).
  Default to P2 when unclear.
- `blocked_by`: list other AI-IDs this action depends on. Empty list if none.
- `source_quote`: include the verbatim line from the transcript that prompted this action.
  Keep the original language.
- Be conservative: do not invent actions. If unclear whether it's an action item, skip it.
- The top-level JSON object has one field `items`: a list of action item objects.

Return STRICT JSON matching this schema:
{json_schema}

## Structured meeting
{structured_json}
