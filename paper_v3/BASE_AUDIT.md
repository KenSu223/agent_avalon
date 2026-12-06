# 底稿对照写作约定的检查（2026-12-01）

底稿：Opus 5.5 写的 emami 稿，`paper_scratch/emami/main.tex`（[PDF](../paper_scratch/emami/main.pdf)）。行号指这个文件。对照的是 `WRITING_CONTRACT.md` v0.1。

这份检查只列问题，没有改动底稿。

## 1 总览

正文约 4,400 词，8 页。

| 约定 | 底稿现状 |
|---|---|
| 正文不写版本号 | 4 处（129、172 行） |
| 正文不写 commit、平台、费用 | "pinned commits" 2 处（129 行）；Bedrock 和花费金额（132 行） |
| 正文不写预登记的记账 | "pre-registered" 18 处：摘要 1、引言 2、设置 4、结果 10、结论 1 |
| | 假设编号 H1、H2、H4 共 4 处（182、186、188 行） |
| | "预测失败、未获支持、没有重复出来"6 处 |
| 摘要、引言、结论不写局限 | 摘要末句（42 行）、结论末句（255 行）都是"顺序检查尚未运行" |
| caption 约 30 词以内 | 表 1 82 词；表 2 80 词；图 3 61 词；图 2 38 词；图 1 34 词 |
| 主结果最先出现 | 受控研究是 4.6 节，在第 7 页 |

各节篇幅：

| 节 | 词数 | 占比 |
|---|---|---|
| 1 Introduction | 833 | 19% |
| 2 Measuring memory apart from the prior | 714 | 16% |
| 3 Experimental setup | 589 | 13% |
| 4 Results，七个小节 | 1,891 | 43% |
| 5 Reporting recommendations | 81 | 2% |
| 6 Related work | 246 | 6% |
| 7 Conclusion | 80 | 2% |

## 2 逐处清单

### 摘要、引言、结论

| 行 | 现在写的 | 建议 |
|---|---|---|
| 42 | 摘要末句：顺序检查尚未运行 | 删。顺序复测跑完后不需要 |
| 77 | "We pre-registered hypotheses and decision rules and report every outcome, including failed predictions." | 删，或按约定第 7 节第 5 问处理 |
| 81 | "(with one small exploratory exception)" | 删，例外放结果或附录 |
| 83 | "The corrected scores pass pre-registered checks" | 改成直接说结果 |
| 255 | 结论末句：信念差的大小有待顺序检查 | 删 |

### 第 2 节 方法

| 行 | 现在写的 | 建议 |
|---|---|---|
| 101 | 猜测率的估计配方：温度 1 下三次作答；七个参照答案由三种 prompt 措辞、三次采样和 Llama 一次作答组成 | 正文一句话说"用评测 prompt 加空记忆估计"，配方放附录 |
| 104 | 两种作答协议的 prompt 差别 | 保留一句，prompt 原文已在附录 |
| 115 | PCS、J、CA、FA 在一段里连续定义 | 拆开，每个符号定义后紧跟用途；看能否少设 CA、FA 两个符号 |
| 119 | 受控配对的设计，连同 R、F、K、ΔR、ΔF、ΔK 六个符号 | 设计保留；符号只留正文图表用得到的 |

### 第 3 节 实验设置（589 词，大半是工程细节）

| 行 | 现在写的 | 建议 |
|---|---|---|
| 126 | 判分用哪个模型和哪套 prompt；LoCoMo 第 5 类和官方评测代码的差别；许可说明 | 判分一句话；其余放附录和 Ethics |
| 129 | 系统清单：版本号、"默认 50 条事实"、pinned commits、每 1,000 词压缩一次 | 正文只留系统的类别和名字；配置放附录 |
| 132 | 模型全称、拒答标注的 κ、Bedrock 和花费金额 | 模型写简称；κ 和费用放附录 |
| 135 | 候选对数、三道门槛的数值、五类条目的条数、三个模型各自的强先验条数、干扰会话池 | 正文留设计本身：多少对、多少用户、几个系统；其余放附录 |
| 138 | bootstrap 次数、名次反转的判定规则、Holm 校正 | 缩成两句 |

### 第 4 节 结果

| 行 | 现在写的 | 建议 |
|---|---|---|
| 152、168 | 表 1 和表 2 的 caption 各约 80 词，逐列解释 | 列的含义在正文定义，caption 缩到两行 |
| 172 | "Mem0 1.0.11 is the clearest case"，附带它的默认抽取 prompt 的细节 | 改称呼；细节缩成半句 |
| 186 | "As pre-registered (H1)" | 删，直接给相关系数 |
| 188 | "One prediction failed. We expected … (H2) … (H4 …) … Our post hoc reading …" | 按发现来写："强制作答不能恢复按记忆的排名"；H4 的三组数字放附录 |
| 190 | "a change made after seeing these results" | 放附录 |
| 197–204 | 4.5 节整节（296 词）：性质检验逐项叙述，含"第一版没过、换了估计方式后通过" | 压成正文两三句，其余放附录 |
| 212 | 图 3 caption 61 词 | 缩短 |
| 216 | "the pre-registered equivalence bound of ±0.05 held for X of N systems" | 放附录 |
| 216 | 传话实验（serial retelling）的结果夹在同一段里 | 单独一句，或放附录 |
| 220 | 整段：LlamaIndex 的例外、无先验对照失败、顺序问题 | 顺序复测跑完后重写；对照失败放 Limitations 或附录 |
| 225 | 64k 阈值、压缩次数等 | 结论留一句，数字放附录 |
| 227 | "This pre-registered test did not replicate an earlier exploratory signal" | 一句话说结果 |

## 3 结构上的问题

- 结果一节有七个小节，前五个都在讲现有基准，受控研究排第六。读者要到第 7 页才看到最核心的机制结果。
- 4.5 节（指标检验）夹在基准结果和受控研究之间，打断了叙述。
- Related work 在第 6 节，结论之前。是否提前，见约定第 7 节第 2 问。
- 第 5 节"报告建议"只有 81 词，是一段编号列表。可以并入结论，或扩成一个正式的讨论。

## 4 已经符合约定、建议保留的

- 图 1 用一个真实条目讲清了整个现象。
- 引言第三段提出三个问题，后面三条发现一一对应。
- 结果小节的标题直接是发现。

## 5 篇幅

上面标了"放附录"或"删"的内容，我粗估合计约 800 词，接近一页。这页可以用来放受控研究的机制图，并把主结果提前。
