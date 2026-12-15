# 《408 预测研究》制作记录

全片 11 分 04 秒，28 个镜头，127 句。讲述研究设计、滚动回测和模型比较。画面由程序绘制，所有年份按招生年计。视频、字幕和配音以同一套整数帧时间轴为准。

[中文版成片](https://raw.githubusercontent.com/uinaqx/408-Oracle/main/research-video/408-captioned.mp4) · [无旁白字幕母版](https://raw.githubusercontent.com/uinaqx/408-Oracle/main/research-video/408-master.mp4) · [逐句配音稿](../research-video/voice/408-voice-job.txt) · [可打印的方法附录](../research-video/evidence/408-methods.pdf)

| 起点 | 内容 |
| --- | --- |
| 00:00 | 同一模型和不同基线 |
| 00:20 | 源文件、双路径提取、主码与一致性 |
| 01:54 | 多重集匹配与 12 次滚动回测 |
| 02:41 | 尾概率、指数衰减、条件估计与名额分配 |
| 04:38 | 七种基线、绝对差与相对差 |
| 06:34 | 配对年度差、循环分块抽样、敏感性 |
| 08:30 | Brier 分数、收缩估计、带惩罚的逻辑回归 |
| 10:12 | 独立复算及证据边界 |

精确时间见 [章节文件](../research-video/voice/408-chapters.vtt)。视频为静音 H.264、BT.709、25 fps、16,600 帧。下方约五分之一预留给字幕。编辑时使用母版和独立字幕。逐句稿已经把数字按中文读法展开。

## 复算与重新渲染

只验证统计结果时，在项目根目录执行以下命令，仅依赖 Python 标准库。

```bash
python3 research-video/evidence/recompute.py
```

重新制作视频需要 Python 3.12、支持 libass 与 libx264 的 FFmpeg、FFprobe、Chromium、Noto Sans 和 Serif CJK SC、DejaVu Sans Condensed 与 Liberation 字体。默认字体路径见 [studio.py](methods/studio.py)。以下命令会重新生成本地输出，保留自行编辑的文件后再运行。

```bash
python3 -m pip install -r film/requirements.txt
python3 film/methods/evidence.py
python3 film/methods/anonymize.py
python3 film/methods/appendix.py
python3 film/methods/timeline.py
python3 film/methods/render.py
python3 film/methods/versions.py
python3 film/methods/review.py
python3 film/methods/verify.py master captioned proxy
python3 film/methods/test_attach.py
python3 film/methods/test_review.py
python3 film/methods/package.py
```

`story.py` 是台词和时码来源。`scenes.py` 定义逐帧动画。`evidence.py` 从研究表重建实际示例、模型排名和 20,000 次重抽分布。入点含本帧，出点不含本帧，每帧 40 毫秒。离线时间轴页面读取同目录的小样，不上传音频。
