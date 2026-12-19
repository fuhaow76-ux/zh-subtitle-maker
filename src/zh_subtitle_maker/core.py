"""Core text-splitting and SRT generation for Chinese voice-over scripts."""

from __future__ import annotations

import re

_SENTENCE_END = "。！？!?；;"
_SOFT_BREAK = "，、,:："
_WHITESPACE = re.compile(r"\s+")


def _clean(text: str) -> str:
    return _WHITESPACE.sub(" ", text).strip()


def _split_long(chunk: str, max_chars: int) -> list[str]:
    """Split an over-long chunk at soft punctuation, then by length."""
    pieces: list[str] = []
    rest = chunk
    while len(rest) > max_chars:
        window = rest[: max_chars + 1]
        cut = max(window.rfind(mark) for mark in _SOFT_BREAK)
        if cut < max_chars // 2:
            cut = max_chars
            pieces.append(rest[:cut].strip())
            rest = rest[cut:].strip()
        else:
            pieces.append(rest[: cut + 1].strip())
            rest = rest[cut + 1 :].strip()
    if rest:
        pieces.append(rest)
    return [piece for piece in pieces if piece]


def split_script(text: str, max_chars: int = 18) -> list[str]:
    """Split a Chinese voice-over script into subtitle-sized lines.

    Lines break first at sentence punctuation, then at soft punctuation,
    and finally by length, so no line exceeds ``max_chars`` characters
    (a single unbreakable token may still be longer).
    """
    if max_chars < 4:
        raise ValueError("max_chars must be at least 4")
    cleaned = _clean(text)
    if not cleaned:
        return []

    sentences: list[str] = []
    start = 0
    for index, char in enumerate(cleaned):
        if char in _SENTENCE_END:
            sentences.append(cleaned[start : index + 1].strip())
            start = index + 1
    if start < len(cleaned):
        sentences.append(cleaned[start:].strip())

    lines: list[str] = []
    for sentence in sentences:
        if not sentence:
            continue
        if len(sentence) <= max_chars:
            lines.append(sentence)
        else:
            lines.extend(_split_long(sentence, max_chars))
    return lines


def _timestamp(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def make_srt(
    text: str,
    max_chars: int = 18,
    chars_per_second: float = 5.0,
    min_seconds: float = 1.2,
    gap_seconds: float = 0.08,
) -> str:
    """Turn a script into an SRT subtitle track with estimated timing.

    Timing is estimated from reading speed (``chars_per_second``), which
    matches how short-video creators draft subtitles before fine-tuning
    them against the actual voice-over in an editor.
    """
    if chars_per_second <= 0:
        raise ValueError("chars_per_second must be positive")
    lines = split_script(text, max_chars=max_chars)
    blocks: list[str] = []
    cursor = 0.0
    for number, line in enumerate(lines, start=1):
        duration = max(min_seconds, len(line) / chars_per_second)
        blocks.append(
            f"{number}\n{_timestamp(cursor)} --> {_timestamp(cursor + duration)}\n{line}"
        )
        cursor += duration + gap_seconds
    return "\n\n".join(blocks) + ("\n" if blocks else "")
