"""Parse uploaded files into plain transcript text.

Supports: .txt / .md / .docx / .srt / .vtt
Subtitle formats are flattened to one cue per line, timestamps stripped — the
LLM gets cleaner input that way.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import BinaryIO, Protocol


class _UploadedLike(Protocol):
    name: str
    def read(self) -> bytes: ...  # noqa: E704
    def getvalue(self) -> bytes: ...  # noqa: E704


# ---------------------------------------------------------------------------

def parse_uploaded(uploaded) -> str:
    """Dispatch on file extension. `uploaded` is a Streamlit UploadedFile or
    anything with `.name` and `.getvalue()` returning bytes.
    """
    name = getattr(uploaded, "name", "uploaded.txt")
    suffix = Path(name).suffix.lower().lstrip(".")
    data: bytes = (
        uploaded.getvalue() if hasattr(uploaded, "getvalue") else uploaded.read()
    )
    return parse_bytes(data, suffix)


def parse_bytes(data: bytes, suffix: str) -> str:
    suffix = suffix.lower().lstrip(".")
    if suffix in ("txt", "md"):
        return data.decode("utf-8", errors="replace").strip()
    if suffix == "docx":
        return _parse_docx(io.BytesIO(data))
    if suffix == "srt":
        return _parse_srt(data)
    if suffix == "vtt":
        return _parse_vtt(data)
    raise ValueError(f"Unsupported file type: .{suffix}")


# ---------------------------------------------------------------------------
# Format-specific helpers
# ---------------------------------------------------------------------------

def _parse_docx(fp: BinaryIO) -> str:
    from docx import Document  # local import keeps cold-start cheap

    doc = Document(fp)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def _parse_srt(data: bytes) -> str:
    import pysrt

    subs = pysrt.from_string(data.decode("utf-8", errors="replace"))
    return "\n".join(s.text.replace("\n", " ").strip() for s in subs if s.text.strip())


def _parse_vtt(data: bytes) -> str:
    import webvtt

    text = data.decode("utf-8", errors="replace")
    buffer = io.StringIO(text)
    captions = webvtt.from_buffer(buffer)
    return "\n".join(c.text.replace("\n", " ").strip() for c in captions if c.text.strip())
