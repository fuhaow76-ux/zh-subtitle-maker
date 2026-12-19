"""zh-subtitle-maker: Chinese voice-over scripts to SRT/ASS subtitles."""

from .core import ASS_STYLES, make_ass, make_srt, split_script

__all__ = ["ASS_STYLES", "make_ass", "make_srt", "split_script"]
__version__ = "0.2.0"
