"""Core text-splitting and SRT/ASS generation for Chinese voice-over scripts."""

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


def _timed_lines(
    text: str,
    max_chars: int,
    chars_per_second: float,
    min_seconds: float,
    gap_seconds: float,
    total_duration: float | None = None,
) -> list[tuple[float, float, str]]:
    if chars_per_second <= 0:
        raise ValueError("chars_per_second must be positive")
    if total_duration is not None and total_duration <= 0:
        raise ValueError("total_duration must be positive")
    timed: list[tuple[float, float, str]] = []
    cursor = 0.0
    for line in split_script(text, max_chars=max_chars):
        duration = max(min_seconds, len(line) / chars_per_second)
        timed.append((cursor, cursor + duration, line))
        cursor += duration + gap_seconds
    if total_duration is not None and timed:
        # Rescale the estimated track so it ends exactly at the real
        # voice-over length, keeping each line's share of the time.
        scale = total_duration / timed[-1][1]
        timed = [(start * scale, end * scale, line) for start, end, line in timed]
    return timed


def make_srt(
    text: str,
    max_chars: int = 18,
    chars_per_second: float = 5.0,
    min_seconds: float = 1.2,
    gap_seconds: float = 0.08,
    total_duration: float | None = None,
) -> str:
    """Turn a script into an SRT subtitle track with estimated timing.

    Timing is estimated from reading speed (``chars_per_second``), which
    matches how short-video creators draft subtitles before fine-tuning
    them against the actual voice-over in an editor.
    """
    timed = _timed_lines(
        text, max_chars, chars_per_second, min_seconds, gap_seconds, total_duration
    )
    blocks = [
        f"{number}\n{_timestamp(start)} --> {_timestamp(end)}\n{line}"
        for number, (start, end, line) in enumerate(timed, start=1)
    ]
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def _ass_timestamp(seconds: float) -> str:
    total_cs = int(round(seconds * 100))
    hours, remainder = divmod(total_cs, 360_000)
    minutes, remainder = divmod(remainder, 6_000)
    secs, centis = divmod(remainder, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


# Style presets for vertical video. Colours are ASS &HAABBGGRR.
ASS_STYLES: dict[str, dict[str, object]] = {
    # 白字黑边，短视频最常见的稳妥款
    "classic": {
        "font_size": 64, "primary": "&H00FFFFFF", "outline_colour": "&H00000000",
        "back_colour": "&H64000000", "spacing": 0, "border_style": 1,
        "outline": 3, "shadow": 1, "margin_v": 180,
    },
    # 更大字号、字距拉开、柔和投影，画面更精致
    "premium": {
        "font_size": 72, "primary": "&H00FFFFFF", "outline_colour": "&H00202020",
        "back_colour": "&H80000000", "spacing": 2, "border_style": 1,
        "outline": 4, "shadow": 2, "margin_v": 220,
    },
    # 半透明黑底白字，复杂画面上最清楚
    "box": {
        "font_size": 60, "primary": "&H00FFFFFF", "outline_colour": "&H80000000",
        "back_colour": "&H80000000", "spacing": 1, "border_style": 3,
        "outline": 14, "shadow": 0, "margin_v": 200,
    },
    # 小字号、细描边，克制干净
    "minimal": {
        "font_size": 54, "primary": "&H00F5F5F5", "outline_colour": "&H00000000",
        "back_colour": "&H64000000", "spacing": 1, "border_style": 1,
        "outline": 2, "shadow": 0, "margin_v": 140,
    },
}


def _ass_header(style: str, font_size: int | None) -> str:
    preset = ASS_STYLES[style]
    size = font_size if font_size is not None else preset["font_size"]
    return f"""[Script Info]
Title: zh-subtitle-maker
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,{size},{preset["primary"]},&H000000FF,{preset["outline_colour"]},{preset["back_colour"]},-1,0,0,0,100,100,{preset["spacing"]},0,{preset["border_style"]},{preset["outline"]},{preset["shadow"]},2,60,60,{preset["margin_v"]},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def make_ass(
    text: str,
    max_chars: int = 18,
    chars_per_second: float = 5.0,
    min_seconds: float = 1.2,
    gap_seconds: float = 0.08,
    total_duration: float | None = None,
    style: str = "premium",
    font_size: int | None = None,
) -> str:
    """Turn a script into an ASS subtitle track for vertical (1080x1920) video.

    ASS carries its own style, so the styled text shows up the same in
    players and editors that support ASS, unlike SRT which leaves styling
    to the player. ``style`` picks a preset from ``ASS_STYLES``
    (classic / premium / box / minimal).
    """
    if style not in ASS_STYLES:
        raise ValueError(f"unknown style {style!r}, choose from {sorted(ASS_STYLES)}")
    timed = _timed_lines(
        text, max_chars, chars_per_second, min_seconds, gap_seconds, total_duration
    )
    events = []
    for start, end, line in timed:
        safe = line.replace("{", "｛").replace("}", "｝")
        events.append(
            f"Dialogue: 0,{_ass_timestamp(start)},{_ass_timestamp(end)},"
            f"Default,,0,0,0,,{safe}"
        )
    return _ass_header(style, font_size) + "\n".join(events) + ("\n" if events else "")
