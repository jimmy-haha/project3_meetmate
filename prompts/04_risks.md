Identify two things from this meeting:
- `risks`          : things that could go wrong (technical, schedule, people, external).
                     Each risk has a `description`, `severity` (low | medium | high),
                     and a concrete `mitigation` if you can suggest one (else null).
- `open_questions` : explicit or implicit unresolved questions. Each has the
                     `question`, `why_it_matters`, and a `suggested_owner` if obvious.

Be honest about uncertainty. The point of this section is to PREVENT surprises,
not to gloss over them. It is better to flag a soft risk than to omit it.

Do NOT duplicate items that are already covered by the action items below — those
are already being handled. Focus on what is NOT yet owned.

Return STRICT JSON matching this schema:
{json_schema}

## Structured meeting
{structured_json}

## Action items already extracted
{actions_json}
