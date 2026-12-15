# 2027 考研 408 预测与全样本研究

这套资料面向 2026 年底参加初试的考生。只有一套正式计入预测的模拟卷。资料版本为 1.0，编制日期为 2026 年 12 月 15 日。

## 研究视频与数据

[![408 预测研究的两个基线比较](research-video/408-cover.png)](https://raw.githubusercontent.com/uinaqx/408-Oracle/main/research-video/408-captioned.mp4)

**[下载 1080p 中文字幕成片](https://raw.githubusercontent.com/uinaqx/408-Oracle/main/research-video/408-captioned.mp4)**　·　[无旁白字幕母版](https://raw.githubusercontent.com/uinaqx/408-Oracle/main/research-video/408-master.mp4)　·　[全部下载](https://github.com/uinaqx/408-Oracle/releases/tag/research-v1.0)

11 分 04 秒，静音。影片从 846 道题的提取、双轮标注出发，推导匹配公式，比较八种方法，再用 20,000 次分块重抽评估波动。混合模型的历史细主题覆盖率为 48.94%，比照用上年高 9.75 个百分点，比全史频率低 1.42 个百分点。2027 年实际结果仍待验证。

- [六页方法附录](research-video/evidence/408-methods.pdf) · [匿名数据与复核说明](research-video/evidence/研究复核说明.md) · [视频制作记录](film/README.md)
- [逐句配音稿](research-video/voice/408-voice-job.txt) · [中文字幕](research-video/voice/408-zh.srt) · [JSON 时间轴](research-video/voice/408-timeline.json)
- [20 页研究论文](output/pdf/04-study.pdf) · [研究工作簿](outputs/408-2027/06-dataset.xlsx)

## 先做题，再看研究

1. 纸笔模考可打印 [试卷](output/pdf/01-paper.pdf) 和 [答题纸](output/pdf/02-response.pdf)。试卷 12 页，答题纸 6 页，均为 A4。闭卷 180 分钟，150 分，40 道单选和 7 道综合应用题。
2. 也可用浏览器直接打开 [离线自测与真题索引](output/07-408-lab.html)。选择限时或不限时。交卷后自动批改单选，大题逐问对照自评。可导出纯文本作答或复盘记录。键盘 A 至 D 选择，再按一次取消，左右方向键换题。写文字答案时快捷键停用。
3. [参考答案与评分指南](output/pdf/03-solutions.pdf) 含 13 页，首页速查，第 2～6 页解析单选，第 7～13 页解析综合题。分项评分由本卷自拟。
4. [研究论文](output/pdf/04-study.pdf) 共 20 页。第 6～9 页看回测和反例，第 10～13 页看四科依据，第 14～16 页看逐题清单，第 17 页看练习路径。包含预测与题意提示，建议模考后阅读。
5. [七道变式训练](output/pdf/05-practice.pdf) 共 14 页。前 7 页为新题，后 7 页为详解。共 70 分，可选做或独立练习，不计入主卷覆盖率。
6. [研究工作簿](outputs/408-2027/06-dataset.xlsx) 可筛选各题年份、题号、主题、分问、页码、标注分歧，另含年度结果和趋势图。

离线网页不请求远端数据。浏览器允许本地存储时会保存当前记录。限时模式离开页面不停表，时间用完后页面恢复时也会自动交卷。隐私模式、清除数据、更换浏览器或移动文件均可能使进度不可用。需要保留作答时请先导出。若要按页跳转原题，可在索引中选择本机原汇编，文件只在本机使用。原卷不是答题所需文件。

## 研究发现和范围

- 使用仓库中的 204 页汇编。2009—2026 年 18 份卷子共 846 道题，其中 720 道单选和 126 道综合题。按可见要求拆出 374 个任务。2027 年部分为大纲。
- 每年只能选择 47 个名额。同科、同题型、同一主主题才可抵扣，每道题至多抵扣一次。主题相同也可能考不同操作。原题重合、实际得分和考生提分都没有在此指标下测量。
- 2015—2026 年十二次回测，历史等权频率为 284/564（50.4%），预设混合为 276/564（48.9%），照用上一年为 221/564（39.2%）。全史法在七道大题上的细主题匹配只有 22/84（26.2%）。三者的结果都不能当作本卷实测成绩。
- 归类采用同源模型双轮独立标注和逐项裁决。编码框架使用了整个历史语料，所有历史检验均属回顾性分析。汇编第 194 页明示 2026 年为公开回忆整理版。分值、残文和跨题问题记录见 [原卷疑点表](research/data/issues.tsv)。
- 同样的细主题标准下，满覆盖相对于历史频率基线至多约为 1.99 倍。没有可支持“百倍提升”或全网排名的对比证据。考后可分别评估预先保留的三份清单，不用变式题补算。

## 如何复算

下列命令从项目根目录运行。环境实测为 Python 3.12。直接阅读资料或使用离线自测不需要安装任何依赖。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r research/requirements.txt
python3 research/run.py --verify
```

这会从两轮原始标注、坐标表和裁决表重新组装数据，重算每次预测，用另一套标准库算法核验 96 个结果，并运行统计测试。默认在临时目录重算，保留发布版。希望保留新结果时可追加 `--out new-results`，指定尚不存在的目录。若只需主指标，可不安装数值依赖。

```bash
python3 research/src/independent.py research/data/items.csv research/data/topics.tsv
```

原汇编已保存在仓库，交付压缩包中不重复附带它。验证源文件时，将指定版本的 `all-cs408-questions.pdf` 放在根目录，安装 Poppler 的 `pdftotext` 和 PyMuPDF 之后运行以下命令。原始题文仅供提取核验，不输入主题回测。

```bash
python3 -m pip install -r requirements-publish.txt
python3 research/run.py --verify --pdf all-cs408-questions.pdf
```

其余复现、考后打分格式与数据字段见 [研究资料说明](research/README.md)。版本核对使用 [研究方案](research/protocol.md)、[预测清单](research/results/registered.csv) 和 [本地内容摘要](research/results/registered.sha256)。哈希只能检测内容变化，不证明外部存证时间。

## 重新生成文档、运行验题

需要 Chromium，Noto Sans CJK SC、Noto Serif CJK SC 与常用等宽字体，以及上面的排版依赖。Chromium 没有位于常用路径时，可将 `CHROMIUM` 环境变量设为其可执行文件。试题的计算测试还需要支持 C11 的 `cc`。

```bash
python3 materials/build.py
python3 materials/tests/test_paper.py
python3 materials/tests/test_app.py
python3 materials/tests/test_delivery.py
```

排版脚本生成五份 PDF、对应的 HTML 排版源与离线练习文件。图和表为矢量或可选文字。数字、图、题号、分值和答案来自同一套题目定义。研究工作簿已有可直接使用的发布版。其重建脚本依赖带 `@oai/artifact-tool` 的 Codex 执行环境，独立统计回测不依赖该工具。

```bash
pwd -P
"$CODEX_PRIMARY_RUNTIME_NODE" materials/workbook/build.mjs
```

可用 [验证记录](verification.md) 核对范围。源码和数据在压缩包中保留同一目录结构，正式研究数据以 CSV 与 TSV 为准。
