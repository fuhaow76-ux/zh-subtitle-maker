"""Command-line interface: script text in, SRT subtitles out."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import make_srt, split_script


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zh-subtitle-maker",
        description="把中文口播稿切成字幕行，并生成 SRT 字幕文件。",
    )
    parser.add_argument("input", nargs="?", help="口播稿文本文件；省略则从标准输入读取")
    parser.add_argument("-o", "--output", help="输出 SRT 文件；省略则打印到终端")
    parser.add_argument("--max-chars", type=int, default=18, help="每行字幕最多字数（默认 18）")
    parser.add_argument(
        "--chars-per-second", type=float, default=5.0, help="估算语速，字/秒（默认 5）"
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
    else:
        result = make_srt(
            text, max_chars=args.max_chars, chars_per_second=args.chars_per_second
        )

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
