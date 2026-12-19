import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from zh_subtitle_maker import make_ass, make_srt, split_script


class SplitScriptTests(unittest.TestCase):
    def test_splits_at_sentence_punctuation(self):
        lines = split_script("今天聊一个词。什么叫 Token？简单说就是模型读文字的最小单位。")
        self.assertEqual(lines[0], "今天聊一个词。")
        self.assertEqual(lines[1], "什么叫 Token？")

    def test_no_line_exceeds_max_chars(self):
        text = "这是一个没有句号的很长的口播稿，" * 6
        for line in split_script(text, max_chars=18):
            self.assertLessEqual(len(line), 18)

    def test_empty_text(self):
        self.assertEqual(split_script("   "), [])
        self.assertEqual(make_srt(""), "")

    def test_rejects_tiny_max_chars(self):
        with self.assertRaises(ValueError):
            split_script("你好世界", max_chars=2)


class MakeSrtTests(unittest.TestCase):
    def test_srt_structure_and_timing(self):
        srt = make_srt("第一句。第二句稍微长一点点。", chars_per_second=5.0)
        blocks = srt.strip().split("\n\n")
        self.assertEqual(len(blocks), 2)
        self.assertTrue(blocks[0].startswith("1\n00:00:00,000 --> "))
        self.assertIn("第一句。", blocks[0])
        self.assertTrue(blocks[1].startswith("2\n"))

    def test_rejects_bad_speed(self):
        with self.assertRaises(ValueError):
            make_srt("你好。", chars_per_second=0)


class MakeAssTests(unittest.TestCase):
    def test_ass_structure(self):
        ass = make_ass("第一句。第二句稍微长一点点。")
        self.assertIn("[Script Info]", ass)
        self.assertIn("PlayResX: 1080", ass)
        self.assertIn("Style: Default,", ass)
        dialogues = [line for line in ass.splitlines() if line.startswith("Dialogue:")]
        self.assertEqual(len(dialogues), 2)
        self.assertIn("0:00:00.00", dialogues[0])
        self.assertTrue(dialogues[0].endswith("第一句。"))

    def test_ass_escapes_braces(self):
        ass = make_ass("这里有{花括号}。")
        self.assertNotIn("{花括号}", ass)

    def test_ass_style_presets(self):
        for style in ("classic", "premium", "box", "minimal"):
            self.assertIn("Style: Default,", make_ass("你好。", style=style))
        with self.assertRaises(ValueError):
            make_ass("你好。", style="nope")

    def test_total_duration_rescales_track(self):
        srt = make_srt("第一句。第二句。第三句。", total_duration=30.0)
        self.assertIn("--> 00:00:30,000", srt)
        ass = make_ass("第一句。第二句。", total_duration=12.5)
        self.assertIn(",0:00:12.50,", ass)
        with self.assertRaises(ValueError):
            make_srt("你好。", total_duration=0)


if __name__ == "__main__":
    unittest.main()
