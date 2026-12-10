# 形式化与术语调研报告

2026-12-10。回答 PI 的三个问题：

1. 范文的 method 形式化到什么程度，我们是不是太少？（第 1 节，本人逐篇读）
2. agent memory 论文怎样把 LLM 生成、记忆写入和读取写成符号，有没有现成的一套可以直接用？（第 2 节，子 agent A，原始笔记见 `A_formalization_in_memory_papers.md`）
3. 我们用的 reader、empty memory 等词是不是社区通用的？（第 3 节，子 agent B 和 C，原始笔记见 `B_terminology_in_benchmarks.md`、`C_adjacent_terms.md`）

子 agent 读的论文都打开了全文；它们的笔记里标明了哪些条目没有核实。第 2–4 节的关键结论我抽查过：LongMemEval 原文确实把答题模型叫 reader，MemoryTax、What Moves a LoCoMo Score?、MemGym 等 2026 年近作确实存在。

---

## 1. 8 篇范文的 method 形式化程度

范文是 `paper_v3/exemplars/` 里的 8 篇。"编号公式"指正文 method 部分的显示公式，不算附录。

| # | 论文 | method 篇幅 | 编号公式 | 用了哪些形式化手段 | 新造的名字 |
|---|---|---|---|---|---|
| 1 | Hidden in plain sight（COLM 25 Outstanding） | 约 1 页 | 0 | 无符号。按任务逐段写怎么评测。三种条件用名词区分：visual evaluation、VLM evaluation、blind evaluation | 1–2 个；"vision-centric" 借自 Tong et al. 2024a |
| 2 | Difference Awareness（ACL 25 Best Paper） | Metrics 一节约 1/3 页 | 2 | DiffAware = A/(A+B+C)，CtxtAware = A/(A+D+E)，A–E 是表 3 混淆表的格子。两种条件记为 ≠ 和 =（如 D1≠、N3=）。每个指标说明取 1、取 0、随机水平各代表什么。另两个备选公式放附录 C | 2 个指标名，加 3 类基准的名字 |
| 3 | Pattern Recognition（ACL 25 SAC Highlight） | 约 2 页 | 0 | 全是流程叙述，标题有四级。去掉题干的基线叫 "Answers-only (AO)" | 0–1 个 |
| 4 | Response Sampling（ACL 25 Best Paper） | 约 2 页 | 1 | 8 篇里符号最多的一篇。理论用一句加框的话陈述。可观测量写成函数记号：概念 C，统计均值 C_µ，理想方向 C_v，模型报告的样本 S(C)、平均 A(C)、理想 I(C)，样本数 N，重复次数 M。一个编号公式 α = (A(C) − S(C))·sign(A(C) − I(C))，再定义归一化的 α̂。约定理论成立时 α 为正。附录 A 是术语表 | 2–3 个；descriptive / prescriptive 借自认知科学 |
| 5 | What Benchmarks Measure（COLM 26 Spotlight） | 约 2 页 | 0 | 只有行内式子：ΔAUC = AUC_M2 − AUC_M1、d = 1 − ρ、m × n 响应矩阵。IRT 模型的公式放附录 D.3。术语几乎全部借自心理测量学，并注明出处，如 "We use the term benchmark … following Raji et al. (2021)"、MTMM、convergent / discriminant validity | 2 个（assigned concept、relabeling statistic） |
| 6 | HANS（ACL 19） | 约 1 页 | 0 | 三个启发式在表 1 里定义：一句定义加一个反例。数据写成带变量的模板：The N1 P the N2 V. ↛ The N2 V. | 3 个启发式名 + 数据集名 |
| 7 | Targeted Syntactic Evaluation（EMNLP 18） | 约 1.5 页 | 0 | 判据只有一处行内式子 P(laughs) > P(laugh)。数据用编号例句 (1)(2) 和一个小的上下文无关文法表示（Simple agreement → D MS MV） | 0 个；minimal pair、attractor 都是已有的词 |
| 8 | MORCELA（NAACL 25） | 第 2 节约 0.75 页 | 3 | MORCELA、SLOR 两个公式，再加一行把二者之差拆成 frequency 项和 length 项。符号 ℓ、p、u、β、γ 在公式后的一句 "where …" 里一次定义完。模型、数据、拟合全用文字 | 1 个缩写 |
| — | **我们**（`paper_overleaf/sections/02_method.tex`，12-10 03:39 版） | 约 1.5 页 | 1 | Eq. 1 把答对拆成两项（这一版删掉了 PCS 公式）。符号 D、g、ΔR、ΔK | **约 13 个** |

### 观察

**范文的形式化普遍很轻。**
- 8 篇里 5 篇的正文 method 没有编号公式。
- 有公式的 3 篇（#2、#4、#8）各有 1–3 个，都是在定义一个新指标，没有一篇给整个系统建模。
- 没有一篇有 "Problem formulation" 小节或 Definition 环境。
- 形式化主要靠别的手段：编号例句（#6、#7）、带变量的模板（#6、#7）、定义表（#6 表 1）、函数记号（#4）、附录术语表（#4）。

**按公式数量，我们和范文的中位数相当，不算少。** 5 篇是 0 个，#4 和我们一样是 1 个，#2、#8 是 2–3 个。（12-10 早些时候的版本有 2 个公式，那时我们在上沿。）

**我们读起来"全是文字"，原因在别处：**

1. **新造的名字太多。** 范文每篇新造 0–3 个名字。我们 1.5 页里有约 13 个：guess rate、delivery rate、prior-resistant、prior-answerable、inflation、counter-prior accuracy、native、forced、congruent、incongruent、retention gap、belief gap、raw retrieval。每个名字都要一句话定义，整节就成了定义的罗列。
2. **关键量是用文字下定义的概率，却没有写成式子。** 例如 guess rate 是"reader 在 memory 为空时答对的概率"，delivery rate 是"返回的 context 含有证据的概率"，ΔR 和 ΔK 是两个比例之差。#4 正是把这类量写成函数记号（S(C)、A(C)、I(C)），再用一个式子组合起来。
3. **同一个东西用了 5 个名字。** 全文（各节合计）"empty memory" 出现 12 次，"no memory" 5 次，"closed-book" 3 次，"memoryless" 2 次，"without memory" 2 次，指的都是不给 memory 的条件。8 篇范文都没有这种情况。如果把 context 记成 c，这个条件就是 c = ∅，一个符号就统一了。
4. **借词时不标出处。** #5、#1、#7 用 "following X" 把术语挂到已有文献上，#4 把认知科学的术语搬过来并附术语表。我们的名字大多没有说明是新造的还是借来的。

### 对我们的含义

- 不需要大量数学。值得加的是一段约 0.3 页的 setup，见第 2.3 节。
- 能借的名字都借，新造的名字压到 3–5 个，其余写成符号，见第 3 节。
- 附录的 Glossary 目前还是 stub（`sections/stubs.tex`），可以按 #4 的做法补成"符号 / 名称 / 定义 / 出处"表。

---

## 2. agent memory 论文怎么形式化

子 agent A 读了 40 篇：30 篇系统论文、5 篇综述或框架、3 个 benchmark，另加 ClashEval 和 Sufficient Context 两篇。逐篇的符号表和公式原文见 `A_formalization_in_memory_papers.md`。

### 2.1 现状

- **最有名的几篇系统论文基本不写公式。** MemGPT、Generative Agents、Mem0、Zep、MemOS、MIRIX、ReadAgent 的方法部分是文字或架构图，Mem0 的更新逻辑放在附录的 Algorithm 1。
- **写 Problem formulation 的多是 2025 年以后的论文**，方法部分有 3–13 个显示公式：Wang et al. 3 个，Dynamic Cheatsheet 5 个，Memory-R1 6 个，LightMem 8 个，A-MEM 10 个，ACON 11 个，Nemori 13 个。
- **benchmark 论文也以文字为主。** LoCoMo、MemoryAgentBench 几乎没有公式。LongMemEval 正文用文字讲 indexing / retrieval / reading 三阶段，函数形式放在附录 C。
- **评测条件几乎没有人写成符号。** oracle、full-context、no-memory 这三种条件，大家都只用名称。

### 2.2 有没有现成的一套

没有一套大家照抄的符号表，但骨架是一致的：memory 随会话逐步更新，按问题读出 context，交给 LLM 作答。

$$\mathcal{M}_t = U(\mathcal{M}_{t-1}, S_t), \qquad c = R(\mathcal{M}, q), \qquad \hat a = \mathrm{LLM}(q, c)$$

最常被当作出处的是两处：

- Zhang et al. 2024 综述（ACM TOIS，约 980 引）：写入 W、管理 P、读取 R 三个算子，配 Definition 1–3。
- LongMemEval（ICLR 2025，约 1,060 引）：indexing、retrieval、reading 三阶段。

可以直接借的具体写法：

- Wang et al. 2023（递归摘要）：$M_i = \mathrm{LLM}(S_i, M_{i-1}, P_m)$，并把整条摘要链写成 Markov 分解 $P(M_N\mid S)=\prod_i P(M_i\mid S_i, M_{i-1})$。这正好可以承接我们的 iterated-learning 论述。
- Mem-α：冻结的生成器 g 加固定的检索器 φ，$ans'_j = g(q_j, \phi(\mathcal{M}_n, q_j))$，对应我们"固定 reader、比较不同 memory"的设定。
- Memory-R1：$y \sim \pi_\theta(\cdot\mid q, \mathcal{M}_{\text{ret}})$，用策略分布写作答，便于定义"不给 memory 时答对的概率"。
- ClashEval：先验回答记作 $r(q)$，给 context 后的回答记作 $r(q\mid c)$。这和我们的 g 一一对应。
- Dynamic Cheatsheet：把空 memory 基线记作 DC-∅，这是少见的给基线用符号的例子。

要避开的冲突：

- LongMemEval、LoCoMo、ACON 用 $\mathcal{M}$ 表示 LLM，多数系统论文用它表示 memory。我们让 $\mathcal{M}$ 只表示 memory。
- 综述里的 P（管理算子）会和概率冲突。更新算子改用 U，概率一律写 Pr。
- c 在 SeCom 里是 session，在 MemoryAgentBench 里是 chunk。我们的 c 只表示 context，session 记作 S_t。
- D 在 LightMem、LongMemEval 附录里表示数据，我们用它表示概率，首次出现要定义。

### 2.3 建议我们用的符号

一段 setup 就能把现在 method 里的大部分文字定义换成式子：

| 对象 | 符号 | 来源 |
|---|---|---|
| 历史，N 个 session | $\mathcal{H}=(S_1,\dots,S_N)$ | SeCom、Wang et al.、LD-Agent 都这样写 |
| memory 状态，从空开始 | $\mathcal{M}_0=\varnothing$，$\mathcal{M}_t=U(\mathcal{M}_{t-1},S_t)$ | Zhang 综述、Wang et al.、Dynamic Cheatsheet、MemAgent |
| 读出的 context | $c=R(\mathcal{M}_N,q)$ | Zhang 综述、Mem-α、LongMemEval 附录 C |
| reader 作答 | $\hat a\sim\pi(\cdot\mid q,c)$ | Memory-R1、MemAgent |
| gold 答案、对错 | $a_q$；$Y=\mathbb{1}[\hat a \text{ judged correct}]$ | Mem0、A-MEM 用 judge |
| 三种条件 | no-memory：$c=\varnothing$；oracle：$c=\mathcal{E}_q$；full-context：$c=\mathcal{H}$ | 名称见第 3 节；符号是我们补的 |
| 所需证据、送达率 | $\mathcal{E}_q$；$D=\Pr[\mathcal{E}_q\subseteq c]$ | Sufficient Context、LongMemEval Recall@k |
| 不给 memory 时的答对率 | $g_q=\Pr[Y=1\mid c=\varnothing]$ | ClashEval 的 $r(q)$；SliCK 的 P_Correct |
| 最小对的两个值 | $v^{C}$ 是先验值，$v^{I}\neq v^{C}$ | ClashEval、知识冲突文献 |
| memory 是否保留 | $k_t=\mathbb{1}[v\in\mathcal{M}_t]$ | 我们补的 |

写成后，现在用文字定义的几个量都变成一行：

- Eq. 1：$\Pr[Y=1]=D\,\Pr[Y=1\mid \mathcal{E}_q\subseteq c]+(1-D)\,\Pr[Y=1\mid \mathcal{E}_q\not\subseteq c]$。
- prior-resistant 集合：$Q_R=\{q:\ \text{all 7 no-memory reference answers wrong}\}$。inflation 是 $\mathrm{Acc}(Q\setminus Q_R)-\mathrm{Acc}(Q_R)$，CPA 是 forced 下的 $\mathrm{Acc}(Q_R)$。
- $\Delta R=\Pr[k_N=1\mid C]-\Pr[k_N=1\mid I]$，$\Delta K=\Pr[\hat a=v^{C}\mid C]-\Pr[\hat a=v^{I}\mid I]$。
- 三类被测系统各是一种 U 和 R：raw-turn retrieval 是 $U=\mathcal{M}\cup S$ 加 top-k 检索；fact extraction 是抽取后执行 ADD / UPDATE / DELETE；rolling summary 是 $U=\mathrm{LLM}_w(\mathcal{M},S)$，R 取整段摘要。

这样大约是 5–7 个显示公式，介于范文（0–3 个）和带 Problem formulation 的系统论文（3–13 个）之间。

---

## 3. 术语：哪些是社区通用的，哪些是我们造的

子 agent B 读了 41 篇记忆领域核心论文（20 个 benchmark、15 个系统、3 篇综述、3 篇 2026 年诊断论文）、14 篇开放域问答和 RAG 论文，以及 118 篇摘要提到 LoCoMo 或 LongMemEval 的 2026 年近作，逐词计数。子 agent C 查了知识冲突、RAG 评测、心理测量和记忆心理学里的现成名称。明细见 `B_terminology_in_benchmarks.md` 和 `C_adjacent_terms.md`。

表中 "x/118" 指 2026 年近作里用这个词的篇数。

| 我们现在的词 | 判定 | 建议 | 依据 |
|---|---|---|---|
| **reader** | 通用，不是我们造的 | 保留；首次出现写明对应 LongMemEval 的 reading 阶段 | LongMemEval 把答题模型叫 reader；开放域问答的 retriever–reader 传统；近作 40/118 用 reader，52/118 用 answer model，两者合计 81/118。不要用 backbone：记忆论文里它指同时负责写和答的那一个 LLM，正好抹掉我们要区分的两个角色 |
| **memory model**（写 memory 的 LLM） | 我们造的，文献里这个词指别的东西 | 改成 **writer**，和 reader 成对 | 近作 13/118 用 writer，其中 9 篇同时用 reader，如 MemoryTax："a stronger reader does not recover what a weaker writer left out" |
| memory system | 通用 | 保留 | 核心 28/41，近作 105/118 |
| **empty memory / closed-book / memoryless / no memory / without memory** | 混用；memoryless 在 173 篇里一次都没出现；empty memory 在文献里多指"初始为空"，不是基线名 | 条件统一叫 **no-memory**（记作 c = ∅），首次出现括注 closed-book（Roberts et al. 2020） | 核心 41 篇里只有 9 篇设了这个基线，叫法各不相同；LoCoMo、LongMemEval、Mem0、Zep 都没有设。记忆领域最常用 no memory（MemGym、MemSim、DyadMem，近作约 13 篇）；closed-book 是开放域问答的标准词，记忆论文里少见 |
| **guess rate** g | 心理测量的读者会理解成"随机猜" | 叫 no-memory accuracy（或 closed-book accuracy），保留符号 g | Roberts et al. 2020；Gekhman et al. 2024（SliCK）用多次采样估计同一个量，叫 P_Correct |
| **gold evidence**（只给证据的条件） | 有人用，但条件的主流名称是 oracle | 条件叫 **oracle**；gold evidence 只用来指标注本身 | 用 oracle 命名这个条件的 20 篇，用 gold 的 5 篇；LongMemEval 叫 oracle setting |
| 证据条件下的 inflation（旧稿的 difficulty gap） | — | 若要命名，叫 oracle gap | 同上 |
| **native / forced** | native 在 LLM 文献里没有这种用法 | 改成 **free-report / forced-report**；或直接写 abstention allowed / forced answer | Koriat & Goldsmith 1996（记忆心理学）。他们配套的两个指标：所有题中答对的比例、作答题中答对的比例，对应 SimpleQA 的 overall correct 和 correct given attempted。free-report 对 ACL 读者偏生，首次出现要说明 |
| delivery rate D | 没有人这样叫 | 叫 evidence recall，保留符号 D；若判的是"context 是否足以作答"，叫 sufficient-context rate | RAGAS 的 context recall；LongMemEval 的 Recall@k；Joren et al. 2025（ICLR） |
| prior | 有人用 | 保留；首次出现注明即 parametric knowledge | ClashEval 用 prior response；Du et al. 2024（ACL） |
| prior-resistant / prior-answerable | 我们造的，但做法有先例 | 保留，并引用先例 | 与 SliCK 的 Unknown / Known 同义；与 Gururangan et al. 2018 的 Easy / Hard 是同一种切分；100-LongBench 则直接把可猜的题删掉（Prior Knowledge Filtering） |
| inflation | 我们造的 | 保留，引 LV-Eval 的 knowledge leakage | Gururangan 报告了 Easy–Hard 差但没有命名 |
| counter-prior accuracy (CPA) | 我们造的 | 保留，或写成 $\mathrm{Acc}(Q_R)$；说明和 ClashEval 的 prior bias 的关系 | ClashEval |
| congruent / incongruent | 心理学有 schema-congruent | 首次写 prior-congruent；I 对应知识冲突文献的 context-memory conflict | van Kesteren et al. 2012；Xu et al. 2024 综述 |
| retention gap ΔR / belief gap ΔK | 我们造的 | 只保留符号，名称可删；ΔR 引传递链实验的 proportion retained | Acerbi & Stubbersfield 2023（PNAS）。他们也发现漂移主要发生在第一次摘要 |
| compaction | 产品和 agent 框架的用语，学术论文里少见（核心 1/41） | 保留，首次注明即 recursive summarization | Anthropic、OpenAI 的 API 文档，MemGym；学术说法见 MemGPT、Wang et al. 2023 |
| rolling summary | 有人用 | 保留，首次括注 recursive summary | MemGym；MemGPT 用 recursive summary |
| fact extraction | 通用 | 保留 | 近作 54/118 |
| raw retrieval | 有变体 | 改成 raw-turn retrieval，括注 naive RAG | naive RAG 最常见（近作 15/118） |
| abstention / unanswerable | 通用 | 保留；declines 不是术语，改用 abstains | 近作 67/118 用 abstention；LoCoMo 把这类题叫 adversarial |
| user | 对 LoCoMo 不准确 | 描述 LoCoMo 时用 speakers；我们自己的模拟用户不受影响 | LoCoMo 原文 speaker 25 次、user 2 次 |
| Youden's index | 正确的统计学名称 | 保留 | 没找到 LLM 弃答论文用它；它的 false-alarm 项就是弃答综述里的同名指标 |

合起来：

- 要改名的 6 个：memory model → writer、五个无记忆叫法 → no-memory、gold evidence 条件 → oracle、native / forced → free-report / forced-report、guess rate → no-memory accuracy、raw retrieval → raw-turn retrieval。
- 可以只留符号、删掉名字的 3 个：delivery rate（D）、retention gap（ΔR）、belief gap（ΔK）。
- 保留但要补引用的：prior-resistant、inflation、CPA、congruent、compaction。
- 真正需要我们自己命名的只剩 3–4 个：prior-resistant / prior-answerable、inflation、CPA。

---

## 4. 调研中发现、应在 related work 里处理的论文

这些论文都还没有经过本项目的引用核查（CLAUDE.md 要求只引用核实过的论文），引用前要过一遍 `/citation-audit`。

- **Joren et al. 2025，Sufficient Context（ICLR 2025）**：按 context 是否充分把准确率拆开，在 context 不充分时模型仍答对 35–62%。这就是我们 Eq. 1 第二项的直接先例，应在 Eq. 1 处引用。
- **DyadMem**（arXiv 2610.03020）：有 No Memory 下界，还有一个 Ungrounded-correct 指标，即答对但没有记忆支撑的比例，和我们的 inflation 很接近。正文目前没有引。
- **MemGym**（arXiv 2605.20833）§3.4：不做虚构化时，前沿模型只靠预训练知识能拿 0.70–0.85；虚构化后 no-memory 降到接近 0。引言已引用（xu2026memgym）。
- **What Moves a LoCoMo Score?**（arXiv 2611.19199）：只换 judge 或答题 prompt，LoCoMo 分数就能变动 7–9 分。和我们"分数里混着别的东西"的论点相邻，可以放进 related work。
- **MemoryTax**（arXiv 2610.29823）：用 writer / reader 的说法，结论是 memory 的上限由 writer 决定。
- **ACE**（Zhang et al.）提出的 context collapse：LLM 全量重写 context 时内容骤缩。这是和 compaction 最接近的、已有名字的失败模式。他们讲的是长度和细节的丢失，我们讲的是向先验漂移。
- **MemoryAgentBench 附录 H.2** 用 zero-shot 基线排除先验，但只在 TTL 任务上做了。**Nemori 附录 B.2** 指出 LoCoMo 的 open-domain 题依赖模型先验。
