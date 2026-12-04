# 西安交通大学试卷 LaTeX 逆向重建稿

基准：IonProduct/XJTU_exam_paper_remake，提交 `3a87df770ea496089aada856c0b3669eaf92a99e`（用户提供的 ZIP）。

**这不是原作者遗失的源码。** 仓库历史只保留了 PDF，本文档根据 PDF 字符、字体、基线坐标和矢量路径重新生成。未实施答案勘误或原题修订。原 PDF 仍是校对基准。

## 如何修改

每一份试题与参考答案各自位于一个目录。例如：

```text
离散数学/2023-2024学年_参考答案/
  flow.tex            # 推荐维护入口：正文自然分页
  flow/p01.tex        # 对应原 PDF 第 1 页的正文
  flow/block-01-01.tex # 局部图、表、复杂公式的矢量源码
  layout.tex          # 保留原页尺寸及坐标的校对入口
  layout/p01.tex       # 原 PDF 第 1 页的可编辑定位稿
```

`exam-common.tex` 定义共享字体、画布、文字定位与段落样式。维护版普通正文与简单数学表达式使用 LaTeX 文本和行内数学命令，段落可以自然换行。复杂分式、矩阵、表格、图论图形与电路图保留为独立的局部坐标块。块内仍为可编辑的文字命令及 TikZ 路径，并没有嵌入原始整页 PDF 或截图。由于 PDF 没有保存原始数学结构、语义标题或电路元件定义，这些块并非已经还原为 `\frac`、`tabular`、`circuitikz` 等手写结构；修改其中内容之后可能需要调整局部坐标。建议后续逐题重写为更高层的语义化源码。

保留版则以原 PDF 页码、位置和尺寸为基准重建，适合逐页比对并确认内容。修改长句或大幅调整布局时，应优先在维护版进行，而不是直接修改保留版。

## 编译

需要 XeLaTeX（TeX Live，包含 `xeCJK`、`fontspec`、`amsmath`、`amssymb`、`graphicx`、`xcolor`、`tikz`），以及系统字体 STIXGeneral、STIXSizeOneSym、Noto Serif CJK SC/JP、DejaVu Sans/Serif。Fandol 与 Latin Modern 字体通常随 TeX Live 安装。压缩包没有分发字体文件。

在任一试卷/答案目录下执行：

```bash
xelatex -interaction=nonstopmode -halt-on-error flow.tex
xelatex -interaction=nonstopmode -halt-on-error layout.tex
```

也可以在本目录运行 `python build.py flow` 或 `python build.py layout` 批量编译。

## 校验范围及限制

- 20 份原始 PDF，81 个原页；重建出 20 份保留版和 20 份维护版，共 40 个编译目标。
- 40 个目标在当前环境中均通过 XeLaTeX 编译，无缺字警告；保留版总页数为 81，维护版自然分页为 63 页。
- 保留版进行逐页灰度图像差异检查，并人工查看首屏缩略图与若干细节；差异数字仅用于定位排版变化，不能证明公式或图形等价。
- 维护版采用启发式方式合并正文、恢复上下标和识别图表范围。仍可能有断句、上下标/分式语义、图文顺序、选择题空格或分页差异；尤其不要直接将其作为正式真题发布。
- 原 PDF 未提供扫描原卷，因此无法检查原试卷转录真实性。源码中的原有答案和修订尚未进行纠错。
- `manifest.json` 对应各个文件、原始页数、编译结果及保留版逐页灰度差异（0–1，数值越小仅表示像素差异越小）。
