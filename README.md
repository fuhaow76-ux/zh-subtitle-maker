# zh-subtitle-maker

把中文口播稿一键切成字幕行，并生成带时间轴的 SRT 字幕文件。

做短视频（抖音 / 快手 / 视频号）时，口播稿写好了，手动一句句切字幕、对时间轴是最磨人的重复活。这个小工具按中文标点和每行字数自动切行，再按语速估算每条字幕的时长，生成的 SRT 可以直接导入剪映、Premiere 等剪辑软件，再微调即可。

> Turn a Chinese voice-over script into subtitle lines and an SRT file with
> estimated timing, ready to import into a video editor.

## 功能

- 按句号、问号等句末标点切句，长句再按逗号等软标点切分
- 每行字数可控（默认最多 18 字，适合竖屏短视频）
- 按语速（默认 5 字/秒）估算时间轴，生成标准 SRT
- 零依赖，只用 Python 标准库；也可以只输出切好的纯文本字幕行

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
# 每行最多 14 字，语速 4.5 字/秒
zh-subtitle-maker script.txt -o out.srt --max-chars 14 --chars-per-second 4.5

# 只看切好的字幕行，不带时间轴
zh-subtitle-maker script.txt --plain

# 从标准输入读取
echo "今天聊一个词。什么叫 Token？" | zh-subtitle-maker
```

也可以当库用：

```python
from zh_subtitle_maker import make_srt, split_script

lines = split_script("今天聊一个词。什么叫 Token？")
srt = make_srt("今天聊一个词。什么叫 Token？", max_chars=18)
```

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 路线图

- [ ] 支持 ASS 字幕格式和样式预设
- [ ] 按真实配音时长等比缩放时间轴
- [ ] 繁体中文和中英混排的切分优化

## License

MIT
