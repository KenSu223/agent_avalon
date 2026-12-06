# 大纲（v0.1，2026-12-02，待批准）

- **依据**：`WRITING_CONTRACT.md` v0.2；底稿是 `paper_scratch/emami/main.tex`；底稿的问题见 `BASE_AUDIT.md`。
- **规则**：你批准之前不写正文。批准后一次写一节，顺序见第 8 节。
- **数字**：括号里的数字都来自底稿的宏和结果文件（`paper_scratch/emami/WRITING_NOTES.md` 第 (c) 节），写正文时一律用宏，不手打。
- **待确认**：标"待确认"的是我替你做的默认选择，批大纲时可以一起改。

## 0 全文论点

Memory benchmarks credit the memory system whenever the reader answers correctly, but the reader can guess plausible answers from its prior. Scoring only the questions the reader cannot guess shows how much of a memory score is memory. Same-slot minimal pairs then show where the prior enters: compaction deletes facts whether or not they agree with the prior, and the reader fills the gaps with the prior when it answers.

## 1 摘要（约 170 词）

依次六句，最多一个结果数字（约定 6.2）。

1. 记忆基准怎么计分：读题模型答对就记在记忆系统名下。
2. 问题：答案越合情理，读题模型越能不靠记忆猜对。
3. 我们做什么：在读题模型猜不中的题目上重新计分，再用同槽位的最小对定位先验在哪一步进入。
4. **唯一的数字**：在 RULER-QA1 上，11 个系统里有 8 个在猜不中的题目上答对不到 5%，而它们的原始准确率在 0.15 到 0.35 之间。
   - 备选：Aider 的例子（记忆里一条不剩，C 版本仍答对 0.98）。它依赖顺序复测，所以默认不用。
5. 用文字说另外两个发现：
   - 记忆空的系统之间的分差来自读题模型是否拒答；
   - 压缩对两个版本删得一样多，删掉以后由先验作答。
6. 立场：只用合情理事实构造的基准，看不到 agent 最需要记住的、出乎预期的用户事实。

## 2 各节

### §1 Introduction（约 1.5 页，约 800 词）

**论断**：现有记忆分数混着读题模型的先验；我们把两者分开，并找到先验进入的位置。

| 段 | 内容 | 对照范文 |
|---|---|---|
| 1 | 背景：agent 怎样抽取或压缩记忆；记忆的进展用长历史上的问答来衡量，读题模型固定。 | #1 第 1 页 |
| 2 | 在正文里放一对最小对，编号 (1)(2)，即上传速度的 C/I 两个版本：记忆删掉以后，C 用户被判对，I 用户被判错。不带测量数字。 | #6 第 1–2 页 |
| 3 | 缺口：前人已经指出过先验问题（虚构内容、无记忆对照、长上下文的基线知识、只给问题的基线）。剩下三个问题：分数里有多少能猜出来？共用同一个读题模型能不能抵消先验？先验在记忆生命周期的哪一步进入？ | #2 第 2 页 |
| 4 | 做法，只用文字、不设符号：先估计每道题能否不靠记忆猜对，在猜不中的题目上计分；再用同一槽位的 C/I 最小对追踪存储内容和作答。 | #8 第 2 页 |
| 5 | 三条发现，每条一句，不带数字（见下）。 | #1 第 2 页 |
| 6 | 立场一句，接"同质化 / 知识坍缩"主题。 | — |

三条发现（英文草稿）：

1. A memoryless reader answers a large, benchmark-dependent share of memory questions.
2. A shared reader does not cancel the prior: differences among memory-poor systems follow how often the reader declines, and unanswerable items reward forgetting.
3. Compaction deletes facts whether or not they agree with the prior; the prior enters when the agent answers from the gap.

**和底稿相比删掉的**：

- 预登记的句子；
- "with one small exploratory exception"；
- "pass pre-registered checks"；
- 引言里的 Aider 数字。

### §2 Measuring memory apart from the prior（定义和设置，合计不超过 1.5 页，约 700 词）

**论断**：一个答对可能来自送达的证据，也可能来自猜测；我们分别计分。

| 小节 | 内容 | 篇幅 |
|---|---|---|
| 2.1 Two sources of a correct answer | 式 (1)：准确率 = 送达率 × 有证据时的准确率 + (1 − 送达率) × 无证据时的猜中率。一段话说明为什么共用读题模型抵消不了先验：拒答率因系统而异。 | 约 0.4 页 |
| 2.2 Prior-controlled scores | 猜中率用评测 prompt 本身、清空记忆来估计，一句话，配方进附录。猜不中的题目：参照答案一个都没猜中。强制作答协议，一句。**CPA**：在猜不中题目上的准确率。**PCS**：按猜测校正后的分数，一个公式。不可回答的题目用 Youden 指数单独计分，用文字定义。指标有效性两句：空记忆得分接近 0；只给证据时得分高。细节进附录。 | 约 0.5 页 |
| 2.3 Counter-prior minimal pairs | 设计：同一槽位，C 版本合乎先验，I 版本违背先验；只差槽位词；在无关的请求里顺带提到；用户之间 C/I 平衡。两个指标：**保留差 ΔR**（C 和 I 被保留的比例之差）和**信念差 ΔK**（C 和 I 被按原话作答的比例之差）。"改写成另一版本"只用文字说，不设符号。 | 约 0.3 页 |
| 2.4 Setup | 基准名称；12 个系统按类别列名（检索、事实列表、滚动摘要）；读题模型 Qwen3-235B，第二家族 Llama-3.3-70B；判分模型一句；受控研究的规模（对数、用户数、系统数、两个家族）；统计方法一句；预登记一句（待确认，见第 6 节）。 | 约 0.3 页 |

**移到附录的**：

- 猜中率估计的配方；
- 系统版本、commit 和配置；
- 门槛数值和各类条目的条数；
- κ 和费用；
- bootstrap 次数；
- 名次反转的判定规则；
- 底稿 4.5 节的性质检验全文，以及"第一版没通过"的经过。

### §3 Results（约 3 页，约 1,300 词）

小标题都是结论句。主结果放在最前面。

| 小节标题（英文） | 论断和要点 | 图表 |
|---|---|---|
| 3.1 A memoryless reader answers many memory questions | 强制猜测时，空记忆的读题模型答对 LongMemEval 13%、LoCoMo 15%、MemoryAgentBench 检索子集 35–45%。反事实子集只有 1%，这是该有的样子。能不能拒答决定猜测会不会进入分数。 | 表 1 |
| 3.2 On RULER-QA1, most memory scores are guesses | 11 个系统里有 8 个 CPA 不超过 0.05，原始准确率却在 0.15 到 0.35 之间。Mem0（带更新）什么都没存，0.35 全是猜的。LoCoMo 温和一些，名次大体不变；但给全部历史时的 CPA 比最好的记忆系统高 0.17。 | 表 2 |
| 3.3 Abstention, not memory, separates memory-poor systems | Codex 和 Anthropic 两个系统都是 0，原始分却不同，差别来自拒答率。强制作答带来的增益随拒答率上升（三个数据集的 ρ）。强制作答**不能**恢复按记忆的排名，这是一个发现，不写成"预测失败"。没有确认的名次反转：被扭曲的是尺度和归因，不是名次。 | 图 2 |
| 3.4 Unanswerable items reward forgetting | 什么都不存的系统，在 LoCoMo 五类平均分上白得 22.8 分。第 5 类上记得最少的系统得分最高（ρ = −0.78）；Youden 指数随 CPA 上升。只用文字，不配图表。 | 无 |
| 3.5 Compaction deletes both versions alike; the prior answers in their place | 删除对先验不敏感：重写类系统的 \|ΔR\| 不超过 0.02。向先验方向的改写几乎没有，但在逐代转述的正对照里会出现。信念差 ΔK 随删除率上升。按记忆状态拆开：C 版本的正确作答几乎都来自已被删掉的条目；送达的 I 版本几乎从不被先验覆盖。违背先验的更新会退回旧值。LlamaIndex 在 Llama 下的小例外放附录。**这一节的数字取决于顺序复测，见第 7 节。** | 图 3 |
| 3.6 Less frequent compaction raises memory but not the inflation | 按阈值压缩时 CPA 升到 0.28–0.37，但猜得中题目的准确率仍然更高（14 对里 13 对）。弱压缩模型（Llama-3.1-8B）没有方向性的删除，一句话。 | 无 |

**和底稿相比**：

- 底稿 4.5 节整体移出：有效性两句并进 §2.2，其余进附录；
- 校准结果（PCS 跟踪保留率）改成 §2.2 的一句话，原来的图 3b 进附录；
- H1、H2、H4 编号，"as pre-registered"，以及事后改协议的经过，都进附录。

### §4 Discussion（约 1 页，约 450 词）

**论断**：报告记忆分数要控制先验；先验在读取时进入，这对同质化有直接后果。

| 段 | 内容 |
|---|---|
| 4.1 Recommendations | 五条做法，压成一个编号段，学 #3 的写法：(1) 用同一读题模型和评测 prompt 估计每题的猜中率；(2) 原始准确率旁边报告强制协议下的 CPA；(3) 报告拒答率；(4) 不可回答的题目单独计分；(5) 把失败归到写入、更新或检索哪一步时，正确作答也要归因。新基准可以加入同槽位的反先验对，尤其是更新类。 |
| 4.2 Reconstruction at read time, not drift in storage | 迭代学习预测存储内容会向先验漂移，我们没有看到。先验在作答时进入，更像 Bartlett 的重构式回忆。可以和人类资源理性编码作对照：人类记忆会优先编码出乎意料的信息（Xu 和 Futrell 的 arXiv 预印本 2503.14728，状态为在审；2026-12-02 核实：这个说法不在 ACL 2026 Best Paper 的摘要里，见 `SECTION_LOG.md` §4 参考卡），而这里的压缩对意外与否不敏感。 |
| 4.3 What this means for users who defy expectation | 一个 agent 丢掉了出乎预期的用户事实，就退回人群默认值。这是知识坍缩的小尺度版本。从记忆设计上讲：保留模型预测不到的内容的系统（Nemori）在我们的设置里一条不丢。 |

### §5 Related work（约 0.7 页，约 330 词）

**论断**：前人从构造上去掉先验，或者在别的任务上分离基线知识；我们审计已经在用的记忆基准，并定位先验进入的步骤。

分四个主题，沿用底稿：

1. 记忆基准与失败定位；
2. 控制先验：
   - 底稿已有的文献；
   - **拟新增**：Mem2ActBench（ACL 2026，要求题目不能只靠参数知识回答）；
   - **拟新增**：虚构器官出题（ACL 2025，范文 #3）；
   - **拟新增**：HANS 的"对的答案、错的理由"（范文 #6）；
3. 先验与上下文（知识冲突）；
4. 迭代学习与重构式记忆：
   - **拟新增**：When LLMs Play the Telephone Game（ICLR 2025）。

每篇新增文献在写这一节时按引用规则核实。

### §6 Conclusion（约 0.3 页，约 100 词）

三句：

1. 重述论点；
2. 先验在作答时进入；
3. 一句立场。

不写局限。

### Limitations（150 到 250 词，不计入 8 页）

按实际情况保留以下几条：

- 判分和记忆状态的标注都由 LLM 完成，没有人工验证。如果配对的人工审核在投稿前完成，就改为报告人工审核的一致率。
- 基准研究的读题模型只有一个家族。
- 最小对由 LLM 撰写，只有英文。
- 压缩频率会影响绝对分数。
- **如果顺序复测没跑成**：探针总是先列 C，加一句。

## 3 图表（合计 5 张，约定 4）

每张都写出了它的唯一信息，这句话就是 caption 的第一句。

| 图表 | 唯一信息（caption 第一句草稿） | 内容 | 和底稿相比 |
|---|---|---|---|
| 图 1（单栏） | A deleted fact that agrees with the reader's prior is still scored correct. | 上传速度的 C/I 例子 | 保留；caption 从 34 词缩到约 25 词 |
| 表 1（单栏） | Without any memory, the reader answers many questions when forced to guess. | 每个基准一行；三列数据：拒答允许时、Qwen 强制、Llama 强制 | "Ever guessed"一列进附录；caption 从 82 词缩到 40 词以内 |
| 表 2（单栏） | On RULER-QA1, most systems answer almost none of the questions the reader cannot guess. | 每个系统一行；四列数据：QA1 原始准确率、QA1 CPA、LoCoMo 原始准确率、LoCoMo CPA；CPA ≤ 0.05 用灰色 | 由 7 类列缩到 4 列；完整表（强制准确率、拒答率、PCS、J、类型）进附录 |
| 图 2（单栏） | The gain from forcing an answer tracks how often a system's context makes the reader decline. | 每个点是一个系统 | 保留；caption 去掉"pre-registered H1" |
| 图 3（单栏或通栏） | Compaction deletes both versions alike, yet the more it deletes, the more the agent answers with the prior. | ΔK 和 ΔR 对删除率；两个家族 | 只留原来的 (a) 面板；(b) 校准面板进附录 |

## 4 正文保留的符号

一共 7 个，都在 §2 定义：

| 符号 | 含义 | 定义位置 |
|---|---|---|
| D | 送达率：证据被写入、经过压缩后仍在、并被检索出来 | §2.1 式 (1) |
| ĝ | 某道题不靠记忆被猜中的估计概率 | §2.2 |
| Y | 一次作答是否正确（0 或 1），只在 PCS 公式里用 | §2.2 |
| CPA | 在猜不中题目上的准确率 | §2.2 |
| PCS | 按猜测校正后的分数 | §2.2 |
| ΔR | 保留差：C 和 I 被保留的比例之差 | §2.3 |
| ΔK | 信念差：C 和 I 被按原话作答的比例之差 | §2.3 |

**不再设的符号**，正文改用文字说：c、Z、p、h、π_A / π_F（改说 native / forced protocol）、Q⁺、𝓐、𝓡（改说 prior-resistant items）、CA、FA、J（改说 Youden's index）、R^v、F^v、K^v、ΔF。

附录放一张术语表（约定 5）。

## 5 附录

- A：prompt 原文；
- B：系统和配置，包括版本号；
- C：猜中率估计的配方，以及 𝓡 定义的敏感性分析；
- D：指标的性质检验全文，含校准图；
- E：完整的重新计分表，含 QA2 复现；
- F：受控研究逐系统的数字，含 LlamaIndex 例外和无先验对照；
- G：预登记的预测、结果和偏离；
- H：最小对示例；
- I：术语表；
- J：费用和运行细节。

## 6 我替你做的默认选择（待确认）

对应约定第 7 节还没定的四个问题：

1. **两个 Mem0 的称呼**：
   - 2.2.1 叫 **Mem0 (append-only)**；
   - 1.0.11 叫 **Mem0 (update)**，因为它带由 LLM 执行的更新和删除；
   - 版本号只出现在附录 B。
2. **指标有效性**：正文在 §2.2 留两句，其余放附录 D。
3. **负结果**：本身是发现的，留在正文，按发现写：
   - 强制作答不能恢复按记忆的排名；
   - 没有确认的名次反转；
   - 弱压缩模型没有方向性删除；
   - 向先验的改写几乎不存在。

   只属于流程的（某个编号预测没通过、方法第一版没过）放附录 G。
4. **预登记**：§2.4 一句，"Hypotheses and decision rules were registered before the runs; Appendix G lists each prediction and its outcome." 正文其他地方不出现假设编号。

## 7 依赖的实验：选项顺序复测

**现状**：没有跑。`framework_study/` 里只有设计和运行手册，没有结果文件。

**影响范围**：§3.5 的 ΔK 数字、图 3、"先验在作答时进入"那几句，以及摘要第 5 句。设计文档第 5 节已经事先规定了三种结果下论文怎么改：

- **D1，影响可以忽略**：数字不变，加一句话说明。
- **D2，影响小但不可忽略**：ΔK 改用顺序平衡后的数值，结论不变。
- **D3，影响实质性**：论断改写成先验和位置两部分，改之前先报告你。

无先验对照的失败也由这次复测判定（设计文档的 E2）。

**建议**：在写到 §3.5 之前跑完。它要在有 Bedrock 预算代理的 ubuntu 机器上按 `ORDER_CHECK_RUNBOOK.md` 执行，费用约 $15。其他各节不依赖它，可以先写。

## 8 写作顺序（一次一节，你看过再写下一节）

1. §2 定义和设置：符号和术语先定下来，后面各节都要用。
2. §3.1–3.4 和 3.6。
3. §3.5，等顺序复测的结果。
4. §4 Discussion。
5. §5 Related work，同时核实新增的引用。
6. §1 Introduction。引言总结结果，最后写可以少返工。
7. 摘要和 §6 Conclusion。
8. Limitations。

写每一节之前，先读 `PATTERNS.md` 最后一节为这一节列出的范文页码。
