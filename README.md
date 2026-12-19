# zh-subtitle-maker

[![tests](https://github.com/fuhaow76-ux/zh-subtitle-maker/actions/workflows/test.yml/badge.svg)](https://github.com/fuhaow76-ux/zh-subtitle-maker/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/python-%3E%3D3.9-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

把中文口播稿一键切成字幕行，生成带时间轴、带样式的 SRT / ASS 字幕文件。

做短视频（抖音 / 快手 / 视频号）时，口播稿写好了，手动一句句切字幕、对时间轴是最磨人的重复活。这个工具按中文标点和每行字数自动切行，按语速估算每条字幕的时长；知道配音总时长时，还能把整条时间轴等比缩放到和配音严丝合缝。生成的字幕可以直接导入剪映、Premiere 等剪辑软件，再微调即可。

> Turn a Chinese voice-over script into styled SRT/ASS subtitles with
> estimated timing, ready to import into a video editor. Built for
> vertical short video (1080×1920).

## 功能

- **智能切行**：按句末标点切句，长句再按软标点切分，每行字数可控（默认最多 18 字，适合竖屏）
- **时间轴估算**：按语速（默认 5 字/秒）估算每条字幕时长
- **配音对齐**：填入配音总时长，整条时间轴等比缩放，结尾和配音对齐
- **ASS 样式预设**：四种竖屏样式，开箱即用
  - `premium`：大字号、字距拉开、柔和投影（默认）
  - `classic`：白字黑边，最稳妥
  - `box`：半透明黑底白字，复杂画面最清楚
  - `minimal`：小字号细描边，克制干净
- **零依赖**：只用 Python 标准库；也可以只输出切好的纯文本字幕行

## 用法

不需要安装，直接运行：

```bash
PYTHONPATH=src python3 -m zh_subtitle_maker examples/sample.txt -o sample.srt
```

或者安装后用命令：

```bash
pip install .
zh-subtitle-maker examples/sample.txt -o sample.srt
```

常用参数：

```bash
# 带样式的 ASS 字幕（premium 预设）
zh-subtitle-maker script.txt -o out.ass --format ass

# 换样式、改字号
zh-subtitle-maker script.txt -o out.ass --format ass --style box --font-size 66

# 配音一共 32 秒，时间轴自动对齐
zh-subtitle-maker script.txt -o out.srt --duration 32

# 每行最多 14 字，语速 4.5 字/秒
zh-subtitle-maker script.txt -o out.srt --max-chars 14 --chars-per-second 4.5

# 只看切好的字幕行，不带时间轴
zh-subtitle-maker script.txt --plain

# 从标准输入读取
echo "今天聊一个词。什么叫 Token？" | zh-subtitle-maker
```

也可以当库用：

```python
from zh_subtitle_maker import make_ass, make_srt, split_script

lines = split_script("今天聊一个词。什么叫 Token？")
srt = make_srt("今天聊一个词。什么叫 Token？", total_duration=30)
ass = make_ass("今天聊一个词。什么叫 Token？", style="premium")
```

`examples/` 里有示例口播稿和它生成的 `sample.srt` / `sample.ass`，可以直接对照效果。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

每次推送都会在 GitHub Actions 上自动跑测试（Python 3.10–3.13）。

## 路线图

- [x] 支持 ASS 字幕格式和样式预设
- [x] 按真实配音时长等比缩放时间轴
- [ ] 繁体中文和中英混排的切分优化
- [ ] 逐句时长输入，精确对齐每句配音

## License

MIT
