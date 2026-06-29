"""Shared helpers for pipeline step modules.

Keeping these tiny helpers in one place so the 6 step files stay structurally
identical — that uniformity is one of the project's calling cards.
"""

from __future__ import annotations

from pathlib import Path

_PROMPT_DIR = Path(__file__).resolve().parent.parent.parent / "prompts"


def load_prompt(filename: str) -> str:
    return (_PROMPT_DIR / filename).read_text(encoding="utf-8")
