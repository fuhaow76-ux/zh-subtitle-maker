"""Command-line interface: script text in, SRT subtitles out."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import make_ass, make_srt, split_script


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zh-subtitle-maker",
        description="把中文口播稿切成字幕行，并生成 SRT/ASS 字幕文件。",
    )
    parser.add_argument("input", nargs="?", help="口播稿文本文件；省略则从标准输入读取")
    parser.add_argument("-o", "--output", help="输出字幕文件；省略则打印到终端")
    parser.add_argument(
        "--format", choices=["srt", "ass"], default="srt", help="字幕格式（默认 srt）"
    )
    parser.add_argument("--max-chars", type=int, default=18, help="每行字幕最多字数（默认 18）")
    parser.add_argument(
        "--chars-per-second", type=float, default=5.0, help="估算语速，字/秒（默认 5）"
    )
    parser.add_argument(
        "--style",
        choices=["classic", "premium", "box", "minimal"],
        default="premium",
        help="ASS 样式预设（默认 premium）",
    )
    parser.add_argument("--font-size", type=int, help="ASS 字号，覆盖样式预设")
    parser.add_argument(
        "--duration",
        type=float,
        help="配音总时长（秒），填了就把时间轴等比缩放到这个长度",
    )
    parser.add_argument("--plain", action="store_true", help="只输出切好的字幕行，不带时间轴")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.input:
        text = Path(args.input).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    if args.plain:
        result = "\n".join(split_script(text, max_chars=args.max_chars)) + "\n"
    elif args.format == "ass":
        result = make_ass(
            text,
            max_chars=args.max_chars,
            chars_per_second=args.chars_per_second,
            total_duration=args.duration,
            style=args.style,
            font_size=args.font_size,
        )
    else:
        result = make_srt(
            text,
            max_chars=args.max_chars,
            chars_per_second=args.chars_per_second,
            total_duration=args.duration,
        )

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
