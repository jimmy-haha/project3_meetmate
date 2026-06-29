"""DeepSeek client wrapper.

Uses the OpenAI SDK's compatibility layer against `https://api.deepseek.com`.
Returns `(parsed_pydantic_model, trace_dict)` so the orchestrator can record
exactly what was asked and what came back — surfaced in the UI's Trace tab.
"""

from __future__ import annotations

import json
import os
import time
from typing import TypeVar

from openai import OpenAI
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODEL = "deepseek-chat"
REASONER_MODEL = "deepseek-reasoner"

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    """Lazy-init so importing the module doesn't require the env var."""
    global _client
    if _client is None:
        api_key = os.environ.get("DEEPSEEK_API_KEY")
        if not api_key:
            raise RuntimeError(
                "DEEPSEEK_API_KEY not set. Add it to .env or Streamlit secrets."
            )
        _client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    return _client


def call_json(
    system: str,
    user: str,
    schema_model: type[T],
    model: str = DEFAULT_MODEL,
    max_retries: int = 2,
    temperature: float = 0.2,
) -> tuple[T, dict]:
    """Call DeepSeek with JSON-mode and validate the result against a Pydantic schema.

    Retries on JSON-parse or schema-validation failures up to `max_retries` times.
    Returns the parsed model plus a trace dict ready to feed into `PipelineTraceStep`.
    """
    client = _get_client()
    start = time.time()
    last_err: Exception | None = None
    raw_text = ""

    for _ in range(max_retries + 1):
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format={"type": "json_object"},
            temperature=temperature,
        )
        raw_text = resp.choices[0].message.content or ""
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

    raise RuntimeError(
        f"LLM output failed validation after {max_retries + 1} attempts: "
        f"{last_err}\nRaw: {raw_text[:500]}"
    )


def schema_hint(model_cls: type[BaseModel]) -> str:
    """Return a pretty-printed JSON schema snippet to inline in prompts."""
    return json.dumps(model_cls.model_json_schema(), ensure_ascii=False, indent=2)
