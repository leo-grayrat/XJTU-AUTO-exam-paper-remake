# 西安交通大学试卷 LaTeX 重建稿

基准：IonProduct/XJTU_exam_paper_remake，提交 `3a87df770ea496089aada856c0b3669eaf92a99e`（用户提供的 ZIP）。

这不是原作者遗失的源码，而是从存留 PDF 重建并人工整理的 LaTeX。保留版用于与原 PDF 校对，维护版用于阅读、打印和继续编辑。参考答案中已经记录部分勘误与解题修订，尚不代表全部题目均已完成学术复核。

## 目录及维护方式

每套试题和参考答案各有目录：

```text
flow.tex         # 维护入口
flow/p01.tex     # 对应原 PDF 页的正文分片
flow/native-*.tex # 原生图形源码（少量电路文件沿用 circuit-*.tex 名称）
layout.tex       # 原始页尺寸与坐标校对入口
layout/p01.tex   # 定位重建稿
```

维护版正文、公式、表格、封面和标题使用原生 LaTeX；电路使用 CircuiTikZ 标准元件，图论和波形采用 TikZ。图中必要的几何坐标保留；元件参考方向尽量绑定到端点，通用样式由共享宏统一。维护版不再引用旧式坐标文字块，废弃中间文件可从 Git 历史恢复。保留版的定位命令和源码仍完整保留。

共享文件：
- `exam-common.tex`：字体、数学与基础排版。
- `flow-header.tex`：封面、页眉页脚、页框、留白及标题。
- `flow-figures.tex`：图论与波形样式。
- `flow-circuits.tex`：电路样式及电压标注。

试题保留原卷页序，并将可用留白分配到相应题目；明确要求另纸作答的试卷仅增加阅读间距。答案按内容组织分页。修改时优先编辑 flow 目录，避免改变用于校对的 layout 目录。

## 编译

使用 XeLaTeX（TeX Live，包含 xeCJK、fontspec、amsmath、amssymb、graphicx、xcolor、TikZ、CircuiTikZ）及 STIXGeneral、STIXSizeOneSym、Noto Serif CJK SC/JP、DejaVu Sans/Serif 字体。Fandol 与 Latin Modern 通常随 TeX Live 安装。仓库不分发字体。

在任一试卷/答案目录下执行：

```bash
xelatex -interaction=nonstopmode -halt-on-error flow.tex
xelatex -interaction=nonstopmode -halt-on-error layout.tex
```

也可在本目录执行 `python build.py flow` 或 `python build.py layout`。GitHub Actions 提供两种版本的 PDF 与日志。

## 校验范围及限制

- 20 份原 PDF，81 个原页；20 份保留版和 20 份维护版，共 40 个编译目标。
- 当前排版基线：保留版 81 页、维护版 75 页（试题 44 页、答案 31 页）。
- `manifest.json` 中原始页数、定位稿灰度差异等保留为历史校对基线，维护版页数随排版更新。灰度差异不能证明数学或电路等价。
- 原扫描卷未提供；转录真实性及每道题的学术正确性仍需复核。编译成功不等于答案正确。
