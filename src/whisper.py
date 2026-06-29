"""Optional audio transcription via OpenAI Whisper.

Kept entirely optional: if `OPENAI_API_KEY` isn't set, callers should fall back
to text-only input. We deliberately *don't* import this at app startup so the
core app runs without an OpenAI key.
"""

from __future__ import annotations

import os

from openai import OpenAI


def is_available() -> bool:
    return bool(os.environ.get("OPENAI_API_KEY"))


def transcribe(audio_bytes: bytes, filename: str) -> str:
    """Transcribe audio bytes using OpenAI Whisper.

    Args:
        audio_bytes: raw bytes of the audio file
        filename:    original filename, used only for content-type sniffing
    """
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY not set; audio transcription unavailable. "
            "Either set the key or use text input instead."
        )
    client = OpenAI(api_key=key)
    resp = client.audio.transcriptions.create(
        model="whisper-1",
        file=(filename, audio_bytes),
    )
    return resp.text
