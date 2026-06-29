"""Test the file parsers without hitting any network."""

from __future__ import annotations

import pytest

from src.parsers import parse_bytes


def test_txt_passthrough():
    assert parse_bytes(b"hello\nworld", "txt") == "hello\nworld"


def test_md_passthrough():
    assert parse_bytes(b"# hi\n\n- a", "md").startswith("# hi")


def test_unsupported_extension_raises():
    with pytest.raises(ValueError):
        parse_bytes(b"x", "pdf")


def test_srt_parse():
    srt = (
        "1\n00:00:01,000 --> 00:00:02,000\nHello\n\n"
        "2\n00:00:03,000 --> 00:00:04,000\nWorld\n"
    )
    text = parse_bytes(srt.encode("utf-8"), "srt")
    assert "Hello" in text and "World" in text


def test_vtt_parse():
    vtt = (
        "WEBVTT\n\n"
        "00:00:01.000 --> 00:00:02.000\nHello\n\n"
        "00:00:03.000 --> 00:00:04.000\nWorld\n"
    )
    text = parse_bytes(vtt.encode("utf-8"), "vtt")
    assert "Hello" in text and "World" in text
