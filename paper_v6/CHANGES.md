# paper_v6：以 v3 为底、补上衔接的版本（2026-12-06）

**来源**：v6 是 `paper_v3/latex` 的一份拷贝，v3 和 v4 都没有动。这次只改 v6。

- 编译：在 `paper_v6/latex/` 下运行 `tectonic --keep-logs main.tex`。
- 逐句差异：见 `DIFF_v3_to_v6.md`（自动生成）。

## 这次要解决的问题

你说 v3 的主要问题是：句子一句一句突然冒出来，句与句、段与段之间没有过渡，读起来前后不连贯。

**改法**：

- 每一段的第一句都交代"这一段为什么在这里"，接上一段或上一节。
- 段内的句子用因果和目的连起来（because、so、to …、however、having …），不再让论断干巴巴地并排。
- 衔接主要从 v4 移植，但去掉了 v4 的 AI 痕迹：强调词、套话式过渡（Moreover、Importantly、Notably 等）、破折号、句末附带评论的 -ing 从句，以及说过头的句子。
- 同时修掉盲读者指出的 v3 毛病。

## 逐节改了什么

| 位置 | 原来的问题 | v6 的改法 | 来源 |
|---|---|---|---|
| §1 第 1 段末 | 从交代范式直接跳到例子 | 加转折："Because the reader is the same for every system, accuracy is read as a measure of what each system kept. A correct answer, however, does not show that the reader used the memory …" | v4 |
| §1 第 2 段开头 | 例子突然出现 | "The following case shows how this hides forgetting." | v4 |
| §1 第 2 段末 | 原先的"An agent that answers (1) correctly might …"和结论重复 | 换成和 HANS 的类比："much as natural language inference models can be right for the wrong reasons (McCoy et al., 2019)" | v4、盲读者 |
| §1 第 3 段 | 三个问题后面直接跳到两种机制 | "Still, three questions remain open …"；"The third question matters because two accounts predict the same loss … but call for different memory designs." | v4 |
| §1 第 4 段开头 | "To answer them" 指代不清 | "To answer these questions, …"；"With these estimates we rescore …" | 盲读者 |
| §2.1 | "Comparing systems with a shared reader assumes …"之后两个条件说得很紧 | "That would require two conditions: …"；第二个条件写成"if repeated rewriting by a model keeps plausible facts more often …, delivery itself depends on g" | v4 |
| §2.2 题目划分 | 定义直接出现 | "To isolate the questions that the reader cannot answer without memory, we call …"；"Requiring all seven to fail makes this set conservative." | v4 |
| §2.2 作答协议 | "We use two protocols." 缺理由 | "Because systems' contexts differ in how often they make the reader decline, we evaluate every system under two protocols that differ in one instruction." | v4 |
| §2.2 计分 | CPA、PCS、Youden 指数并排出现 | "From these pieces we build two scores …"；"Because CPA uses only part of the benchmark, the prior-corrected score uses every answerable question …"；"Unanswerable questions need a different treatment, since declining is the right response to them." | v4 |
| §2.2 两端检验 | "on the latter two" 读者要自己推 | 写明 LoCoMo 和 MemoryAgentBench；难度差那句指向 §3.6 按子集拆开的结果 | 盲读者 |
| §2.3 | 最小对的设计直接出现 | "… which makes it hard to see where in the memory lifecycle the prior enters. To hold the question fixed, we write minimal pairs."；"… two gaps, both defined so that a pull toward the prior is positive …"；"The two gaps separate the accounts of §1." | v4 |
| §3.1 | "is expected to answer" 别扭；"These results suggest" 重复 | "it answers on average …"；"A benchmark thus rewards guessing …" | 盲读者 |
| §3.2 开头 | 没有承接 §3.1 | "If the reader answers this much without memory, part of every memory score may be guessing, and rescoring the systems shows how large that part is." | 新写 |
| §3.2 段末 | "These results indicate …" 重复 | "On this subset, then, raw accuracy ranks … and §3.3 identifies what that is." | 盲读者 |
| §3.3 开头 | 没有承接 §3.2 | "The spread among near-empty systems in Table 2 raises the question of what separates them." | 新写 |
| §3.3 第 3 段 | "Raw accuracy does not overturn rankings." 太突然 | "Although raw accuracy misstates how much each system remembers, it does not overturn rankings: …" | 新写 |
| §3.4 开头 | 没有承接 §3.3 | "Unanswerable questions push in the opposite direction: there, declining is the right response, so forgetting can raise a score." | 新写 |
| §3.5 开头 | 直接进入假设，和 §3.4 不接 | "Having established that the prior inflates benchmark scores, we use the minimal pairs to ask where in the memory lifecycle it enters." | v4、盲读者 |
| §3.5 正对照 | 没说为什么重要 | "The absence of drift is not due to weak stimuli: …" | v4、盲读者 |
| §3.5 弱压缩模型 | 原来硬接在 §3.6 段尾 | 移到 §3.5 讲存储的那段末尾，和"存储不向先验漂移"放在一起 | 盲读者 |
| §3.5 读取部分 | 直接开始 | "Having ruled out drift in storage, we break the answers down by memory state …" | v4 |
| §3.6 | 太碎，"We observe the inflation again" 等句突然；QA2 的数字缺解释 | 开头承接："The near-empty summaries above come partly from our schedule: …"；加入按子集的难度差（见下）；小标题改成 "Less frequent compaction raises memory" | v4、盲读者 |
| §4.1 | "The problem is easy to build in." 太碎 | 并成一句，用 because 连起来；"Scoring them differently comes down to five practices." | 盲读者 |
| §4.2 | 同一个意思说了三遍 | 删掉我上一轮加的"disconnect"那句；第 2 段开头加 "This changes where memory design should look."；Nemori 那句接上人类记忆的理论 | 盲读者 |
| §4.3 开头 | 没有承接 | "This asymmetry has a cost for individual users." | 新写 |
| §5 | "Abstention … enters through the native protocol." 悬着 | "… matters here through the native protocol: it decides whether an empty context leads to a decline or to a guess from the prior (§3.3)." | v4、盲读者 |

摘要和结论没有改：盲读者没有指出那里的问题。

## 内容上的一处变化：§3.6 按子集的难度差

v4 的 §3.6 把"只给证据时的难度差"按子集拆开算了，但仓库里没有生成这两个数的脚本。我写了 `latex/scripts/oracle_gap_by_subset.py`：它直接调用项目自己的 `method/property_tests.py` 里对"猜不中题目"的定义，读 `method/results/refsys_oracle_F.jsonl`，输出 `generated/extra_v6.tex`。

**重算结果和 v4 一致**：

- RULER-QA1：难度差 +0.02（猜不中的 46 题，猜得中的 54 题）；
- RULER-QA2：难度差 +0.49（猜不中的 40 题，猜得中的 60 题）。

**对正文的影响**：

- RULER-QA1 上剩下的虚高（+0.13 到 +0.24）确实来自先验。之前担心"可能全是难度差"，现在可以排除。
- RULER-QA2 上的差距（+0.49 到 +0.64）大部分来自难度。v3 原来写的"We observe the inflation again"在 QA2 上不对，v6 已经改正。
- §3.2 指向 §3.6 的那句改成"while on RULER-QA1 the inflation remains"。

## 读感上的对比（只看 AI 痕迹和衔接，不看严谨性）

按同一方法统计正文（§1–§6）：

| | 词数 | 平均句长 | 破折号（每千词） | 套话式过渡（每千词） | 强调修饰词（每千词） | 逻辑连接词（每千词） |
|---|---|---|---|---|---|---|
| v3 | 4,866 | 26.0 | 0 | 0.6 | 0.4 | 9.5 |
| v4 | 5,585 | 30.9 | 4.5 | 2.9 | 5.2 | 8.2 |
| v6 | 5,281 | 27.4 | 0 | 0.6 | 0.4 | 11.4 |

v6 的逻辑连接（because、so、therefore、however、to …、having … 等）比 v3 和 v4 都多；AI 痕迹保持在 v3 的水平。

## 篇幅

- 正文比 v3 多约 415 词，现在排到第 8 页右栏 y≈605，约 7.9 页。
- 补上图 3（约 0.2 页）和 3.5 节的数字以后，预计约 8.1 页，会超出约 0.1 页。
- 到时要删约 80–100 词，或者把图 3 做小。可以删的地方：§2.4 设置的细节、§3.1 的 PrefEval 一句、§4.1 讲 LoCoMo 生成方式的那一句。

---

# 第二轮：按 v5 对 v6 的盲读结果修改（2026-12-06）

v5 和 v6 拿去盲读时，读者不知道哪篇是谁写的，它判 v6 更像人写、更连贯，同时列出 v6 可以从 v5 借的地方，以及 v6 自己的几处毛病。这一轮全部照做。

- 改之前的 v6 各节保存在 `before_round2/`。
- v3、v4、v5 都没有动。

## 从 v5 借的 7 处

| 位置 | 改法 |
|---|---|
| §1 第 3 段 | 两种解释各起一个名字："Under an iterated-learning account, …"；"Under a reconstructive account, …"。 |
| §3.3 开头 | 承接句后面接一个利落的短句："… would score alike. They do not." |
| §3.4 开头 | "LoCoMo's unanswerable category inverts the problem: there, declining is the right response, so forgetting can raise a score." |
| §3.2 | 放回几个行内数字作对比锚点：QA1 上 Mem0 (append-only) 0.70、原始检索 0.46；LoCoMo 的 CPA 从 0.05（Codex）到 0.52（原始检索）。 |
| §3.6 小标题 | "Compacting less often raises memory; on RULER-QA1 the inflation remains"。只说 QA1，因为 QA2 的差距大部分是难度。 |
| §4.1 建议 (3)(4) | 补上目的："so that a reluctance to guess is not mistaken for a lack of memory"；"rather than averaging them into a headline score"。 |
| 发现列表之后 | 预告 §3.6："On RULER-QA1, guessing still lifts raw scores when systems compact less often (§3.6)." 这里有意不用 "inflation" 这个词，因为它要到 §2.2 才定义。 |
| 结论第一句 | "Raw accuracy on agent memory benchmarks mixes what a memory system kept with what a reader model can guess from its prior, …" |

## v6 自己的 3 个毛病

| 位置 | 改法 |
|---|---|
| §3.3 一句两个冒号 | 拆成两句，只留一个冒号。"in the sense that both differences' intervals exclude zero in opposite directions" 改成 "meaning that no pair of systems clearly swaps places"。 |
| §3.5 两个 "Having …" 开头 | 第一个改成 "So far we have seen that the prior inflates benchmark scores; the minimal pairs let us ask where …"；第二个改成 "With storage ruled out, a breakdown of the answers by memory state locates the prior at read time." |
| 摘要、引言、结论里重复的结束语 | 摘要保留原句。引言改成 "What it misses are the unexpected things a user tells an agent, …"；结论改成 "otherwise the facts that set a user apart from the average stay out of view." |

## 篇幅

- 正文现在排到第 8 页右栏 y≈645，约 7.9 页。
- 补上图 3 和 3.5 节的数字以后，预计约 8.15 页，比 8 页多约 0.15 页。
- 到时要删约 120 词，或者把图 3 做小。可删的地方见上文"篇幅"一节。

---

# 第三轮：用 academic-humanizer 过引言（2026-12-06）

- 只改了 `latex/sections/01_intro.tex`。改之前的版本存在 `before_humanizer/01_intro.tex`。
- 引用、`\ref`、数字宏、数字都没变；正文词数不变（783）；编译无报错，正文仍在第 8 页结束。
- v6 加的衔接词（Because、however、Still、To answer these questions 等）全部保留。

| 位置 | 原文 | 改成 | 理由 |
|---|---|---|---|
| 第 2 段开头 | how this hides forgetting | how the prior hides forgetting | "this" 指代不清 |
| 第 2 段 | Crucially, the memory is … | The memory is … | 套话式强调 |
| 第 2 段末 | … comes from the reader's prior, much as NLI models can be right for the wrong reasons (McCoy), and raw accuracy credits it to the memory. | … comes from the reader's prior, but raw accuracy credits it to the memory. The agent is right for the wrong reason, as NLI models can be (McCoy). | 原句类比插在中间，比较对象不对称（"答案来自先验" 比 "模型答对"）；拆成两句 |
| 第 3 段开头 | the model's prior | the reader's prior | 全文统一叫 reader |
| 第 4 段 | rescore 12 systems on … and correct their scores on all questions for guessing, under a common protocol …; unanswerable … | rescore 12 systems twice: on …, and on all questions after correcting for guessing. Both scores use a common protocol …; unanswerable … | 38 词四个分句，拆开；两个分数都用 forced 协议（§2.2 已确认） |
| 第 4 段 | we write N minimal pairs … and track …, in N systems under two model families. | 拆成两句 | 句子过长 |
| 第 4 段 | is guaranteed to be wrong | is wrong by construction | "guaranteed" 属于过强动词；这里的错是题目设计决定的 |
| 发现 2 | distorts the scale and attribution of scores, though not the ranking of systems | misstates how much each system remembers, though not how systems rank | "scale and attribution" 要到 §3.3 才定义；改用 §3.3 自己的说法 |
| 末段 | measures the reader as much as the memory | measures the reader as well as the memory | "as much as" 暗示两者各占一半；结果是比例随基准变化（见结论第一句） |
| 末段 | …tells an agent, and an agent that loses them falls back … | …tells an agent. An agent that loses them falls back … | 拆开过长的句子 |

## 第三轮（续）：用 academic-humanizer 过第二节（2026-12-06）

- 只改了 `latex/sections/02_method.tex`，改之前的版本在 `before_humanizer/02_method.tex`；逐段对照见 `before_humanizer/method_side_by_side.html`。
- 引用、`\ref`、公式、数字宏都没变。多出来的只有两处：`\cpa{}`、`\pcs{}` 各多一次（第 5 条），`gpt-oss-120b` 多出现一次（第 10 条）。
- 词数 1322 → 1324；编译无报错，正文仍在第 8 页结束（整体下移约一行）。
- v6 的因果衔接（Because、since、so、To isolate …）全部保留。

| # | 位置 | 原文 | 改成 | 理由 |
|---|---|---|---|---|
| 1 | §2.1 第 2 段 | Neither holds by design. | Neither is guaranteed. | 原句可以读成"设计上就不成立"；§3.5 的结果是存储没有向先验漂移，所以只能说"没有保证" |
| 2 | §2.2 猜测率 | … are prior-answerable, and a system's accuracy on them … is the inflation … | 拆成两句 | 两个定义挤在一句里 |
| 3 | §2.2 计分 | … requires delivered evidence; CPA is near 0 … | 分号改句号 | 句子过长 |
| 4 | §2.2 计分 | a memory with which every answer is correct scores 1 …; if guessing … | a memory that makes every answer correct scores 1 …. If guessing … | 句子约 50 词；"with which" 别扭 |
| 5 | §2.2 末段 | Both scores behave as intended … | CPA and PCS behave as intended … | 上一段刚引入 Youden's index，"Both scores" 指哪两个不清楚 |
| 6 | §2.3 第 1 段 | … flipped into the other version, and the agent answers … | 拆成两句 | 评审标注和智能体作答是两件事 |
| 7 | §2.3 第 2 段 | ΔR 的定义; ΔK 的定义 | 分号改句号 | 两个定义各一句 |
| 8 | §2.4 基准 | We rescore systems on LoCoMo and RULER-QA1 … | … on LoCoMo and on MemoryAgentBench's RULER-QA1 subset, … | RULER-QA1 在这里第一次出现，没有说明它是 MemoryAgentBench 的子集 |
| 9 | §2.4 记忆系统 | Mem0 (append-only) and Mem0 (update), in which the model may also rewrite … | …; the update design also lets the model rewrite … | 原句的 "in which" 可以读成两种设计都能改写 |
| 10 | §2.4 模型 | gpt-oss-120b judges …; it and Gemma-3-27B label memory states. | Free-form answers and abstentions are judged by gpt-oss-120b (…), and memory states by gpt-oss-120b and Gemma-3-27B. | 句首是小写的模型名；"it and Gemma" 别扭 |
| 11 | §2.4 受控实验 | the raw history as a ceiling, Nemori (…), which stores …, and seven of the systems above | 列表项之间改用分号 | Nemori 的从句里有逗号，列表边界不清 |

## 第三轮（续）：用 academic-humanizer 过第三节（2026-12-06）

- 只改了 `latex/sections/03_results.tex`，改之前的版本在 `before_humanizer/03_results.tex`；逐段对照见 `before_humanizer/results_side_by_side.html`（数字宏在页面上显示成当前的值）。
- 引用、`\ref`、数学式、数字宏、图表 caption、`\pending{}` 占位都没变。数字比对里唯一的差别是 "RULER-QA1/QA2" 名字里的数字（第 7 条新写出了这两个名字）。
- 词数 1654 → 1635（少 19 词）。更正：原先写的 1537 → 1519 漏数了 `\%` 之后的内容。之后分支会话改 §3.2 又少了 2 词，现在文件是 1633 词。编译无报错，正文在第 8 页结束，比改之前早约 3 行。
- §3.5 只动了讲存储的第 1 段；等选项顺序复测的第 2、3 段没动。

| # | 位置 | 改法 | 理由 |
|---|---|---|---|
| 1 | §3.1 第 1 段 | "…to X of EventQA, and Llama's single draw guesses…" 拆成两句 | 句子约 40 词 |
| 2 | §3.1 第 2 段 | behaviour → behavior | 全文其余都是美式拼写（summarization 等） |
| 3 | §3.2 第 1 段 | "Our primary observation is that on RULER-QA1 most memory scores are guesses:" → "Most memory scores on RULER-QA1 are guesses:" | 套话式开头 |
| 4 | §3.2 第 1 段 | Mem0 (update) 那句拆开："…from the encyclopedic document. Its raw accuracy of X is the reader guessing." | 三个分句 |
| 5 | §3.2 第 1 段 | "…after every chunk; §3.6 shows…" 分号改句号 | 句子过长 |
| 6 | §3.3 第 1 段 | Codex/Anthropic 那句拆开，"declined" 改成 "declines" | 约 45 词；同段其余用现在时 |
| 7 | §3.3 第 1 段 | "on the three benchmarks" → "on LoCoMo, RULER-QA1 and RULER-QA2" | §2.2 的 "three benchmarks" 指 LongMemEval、LoCoMo、MemoryAgentBench，这里指的是另外三个；RULER-QA1/2 也不是独立的基准 |
| 8 | §3.3 第 3 段 | "none of the pairwise rank changes … is confirmed, meaning that no pair of systems clearly swaps places" → "no pair of systems clearly swaps places between raw accuracy and CPA" | "is confirmed" 是预登记的记账用语（写作约定 §2 不进正文）；"meaning that" 是附带说明的尾巴 |
| 9 | §3.3 第 3 段 | "…in their own papers (…); our results suggest…" 分号改句号 | 约 36 词 |
| 10 | §3.4 | "…score highest on this category: Aider, …" 冒号改句号 | 约 40 词 |
| 11 | §3.5 第 1 段 | ΔR 和翻转比例拆成两句 | 约 38 词 |
| 12 | §3.5 第 1 段 | "…, although only retelling from a gist yields…" → "…. Only retelling from a gist, however, yields…" | 冒号、when、although 三层叠在一句 |
| 13 | §3.5 第 1 段 | 跨家族排名一致和 Llama-3.1-8B 拆成两句 | 两件不相关的事 |
| 14 | §3.6 | "…, so the near-empty summaries … are largely…" → "…. The near-empty summaries … are thus largely…" | 约 38 词 |
| 15 | §3.6 | "…, with intervals excluding zero in N of M pairs (the exception is …)." → "…. Intervals exclude zero in N of M pairs; the exception is …." | 约 40 词 |

**发现但没改（内容问题，需要你定）**：§3.2 第 2 段写 "Under the native protocol, a reader given the whole conversation reaches a CPA of 0.68"，但 §2.2 把 CPA 定义成 forced 协议下的准确率。要么这个数其实是 forced 协议下的（删掉 "Under the native protocol"），要么它不是 CPA。需要对一下 `\fullHistCpr` 和 `\bestMemCpr` 的来源。

**追查结果（2026-12-06）**：

- 来源：`paper_v2/make_numbers.py` 第 101 行读 `method/results/robustness_analysis.json` 的 `R4`；`R4` 由 `method/robustness_analysis.py` 第 84–105 行算出，用的是 `Y["A"]`。`method/protocols.py` 第 5 行写明 A 是 native 协议。
- 所以 0.68 和 0.51 是 native 协议下、prior-resistant 题上的准确率，不是 §2.2 定义的 CPA（forced 协议）。句子里的 "Under the native protocol" 是对的，"CPA" 这个名字不对。
- 同一段前一句说 raw retrieval 的 CPA 是 0.52（`\xRagLocomoCpa`，forced），后一句又说最好的记忆系统（也是 raw retrieval）是 0.51（native）。读者会看到同一个系统两个数。
- 按同样的题目集合（1,540 题，其中 prior-resistant 1,091 题）、同样的 bootstrap 重算（只打印，没写结果文件），native 协议的数和 json 里存的完全一致：

| 协议 | 全历史 | 最好的记忆系统 | 差 | 95% 区间 |
|---|---|---|---|---|
| native（论文现在用的） | 0.678 | raw retrieval 0.512 | +0.166 | [+0.134, +0.197] |
| forced（和 CPA 定义一致） | 0.657 | raw retrieval 0.515 | +0.142 | [+0.111, +0.175] |

- 两种协议下结论一样：最好的记忆系统都是 raw retrieval，和全历史的差距都明显大于零。forced 协议的全历史值 0.657 本来就记在 `method/results/robustness_analysis.txt` 第 45 行。
- 建议的改法：照 `scripts/oracle_gap_by_subset.py` 的做法加一个脚本，从结果文件算出 forced 协议的 R4，写进 `generated/extra_v6.tex`；然后把句子改成 "A reader given the whole conversation reaches a CPA of 0.66, against 0.52 for raw retrieval, the best memory system."，删掉 "Under the native protocol"。尚未动手，等确认。

**已改（2026-12-06）**：按上面的建议改成 forced 协议。

- 新脚本 `latex/scripts/full_history_cpa.py`：复用 `method/robustness_analysis.py` 的 R4（同样的题目集合、prior-resistant 划分和 bootstrap），只把协议换成 forced。它先核对 native 协议的值和 `robustness_analysis.json` 里存的 R4 完全一致，再核对 forced 下最好的系统是 raw retrieval、值和 `\xRagLocomoCpa` 的来源（`protocol_analysis.json`）一致。只读结果文件，不写 `method/` 下的任何东西。
- 输出 `generated/extra_v6_fullhist.tex`：`\vFullHistCpa` = 0.66；差值 +0.142 [+0.111, +0.175] 记在文件注释里，正文没用。单独成文件，因为 `oracle_gap_by_subset.py` 每次会整个重写 `extra_v6.tex`。`main.tex` 在 `extra_v6.tex` 后面加了一行 `\input`。
- §3.2 第 2 段："Under the native protocol, a reader given the whole conversation reaches a CPA of 0.68, against 0.51 for the best memory system." → "A reader given the whole conversation reaches a CPA of 0.66, against 0.52 for raw retrieval, the best memory system."（0.52 用的是同段前一句已有的 `\xRagLocomoCpa`，同一个系统现在只有一个数。）
- `numbers.tex` 里的 `\fullHistCpr`、`\bestMemCpr` 正文不再用，没删。
- 编译无报错，版面没变（正文仍在第 8 页结束）。

## 第三轮（续）：用 academic-humanizer 过第四节（2026-12-06）

- 只改了 `latex/sections/04_discussion.tex`，改之前的版本在 `before_humanizer/04_discussion.tex`；逐段对照见 `before_humanizer/discussion_side_by_side.html`。
- 这一节本来就干净，只改 3 处。引用、`\ref`、数字宏都没变；词数 647 → 645；编译无报错，正文在第 8 页结束。
- §4.1 第 1 段 "The problem is easy to build in, because …, and because …" 是上一轮按盲读者意见特意并成一句的，没有拆。

| # | 位置 | 原文 | 改成 | 理由 |
|---|---|---|---|---|
| 1 | §4.1 第 1 句 | Our main recommendation is not to abandon these benchmarks but to score them differently: question answering … remains a sound way … | Question answering … remains a sound way to evaluate agent memory, so our main recommendation is to keep these benchmarks and score them differently. | "not X but Y" 句式；先给理由再给建议。保留 "score them differently"，下一段 "Scoring them differently" 仍然接得上 |
| 2 | §4.2 第 2 段 | … not where the prior enters; what matters is … | 分号改句号 | 约 33 词 |
| 3 | §4.2 第 3 段 | current benchmarks do not measure them | current benchmarks rarely measure them | §3.1 里 FactConsolidation-MH 和 PrefEval 正是反先验的，"do not" 说过头了 |

**留给你定的两处（没改）**：
- §4.1 "benchmark content is increasingly written by models" 只有 LoCoMo 一个例子撑着 "increasingly"（趋势）。可以再加一个例子，或改成 "often"。
- 引言末段和 §4.3 都用了 "a small-scale case/instance of the homogenization studied as knowledge collapse (Peterson, 2025)"，两处几乎一样。

另：分支会话把 §3.2 的整段对话 CPA 改成了 forced 协议下的数（0.66 对 0.52），所以 `results_side_by_side.html` 重新生成后多了一个改动块（9/22），那一块不是 humanizer 改的。

## 第三轮（续）：用 academic-humanizer 过第五节（2026-12-06）

- 只改了 `latex/sections/05_related.tex`，改之前的版本在 `before_humanizer/05_related.tex`；逐段对照见 `before_humanizer/related_side_by_side.html`。
- 只改 3 处。引用（键和顺序）、`\ref` 都没变；词数 422 → 414；编译无报错，正文在第 8 页结束。

| # | 位置 | 原文 | 改成 | 理由 |
|---|---|---|---|---|
| 1 | 第 1 段第 1 句 | Our work relates to a growing body of benchmarks that ask questions over long histories (…), and to work that localizes their failures. | Benchmarks for agent memory ask questions over long histories (…), and several studies localize their failures. | "relates to a growing body of" 是套话式开头；直接说这些工作做什么 |
| 2 | 第 2 段 | Outside agent memory, Yang et al. separate …, models answer … far better than physicians do (…), and partial-input baselines exposed … | 拆成两句，第二句以 "Models also answer …" 开头 | 约 50 词，三个主语不同的分句用逗号串在一起 |
| 3 | 第 2 段末 | … contrast sets (…), and the incongruent version plays the role of … HANS (…): an item on which the shortcut, here the prior, is guaranteed to fail. | 拆成两句；"is guaranteed to fail" → "fails by construction" | 约 45 词；和引言第 4 段 "wrong by construction" 的说法统一 |

第 3 段（Prior versus context）讲智能体几乎从不推翻送达的反先验证据，这句要等选项顺序复测，没动。

## 第三轮（续）：用 academic-humanizer 过摘要和结论（2026-12-06）

- 只改了 `latex/sections/00_abstract.tex` 和 `06_conclusion.tex`，改之前的版本在 `before_humanizer/`；对照见 `before_humanizer/abstract_side_by_side.html` 和 `conclusion_side_by_side.html`。
- 引用、宏、数字都没变（摘要里只少了 "RULER-QA1" 后面的一个逗号）。摘要 195 → 196 词，仍在 ACL 的 200 词以内；结论 92 → 90 词。编译无报错，正文在第 8 页结束。
- 第二轮定下的句子没动：摘要最后一句、结论第一句的前半句、结论最后一句。

| # | 位置 | 原文 | 改成 | 理由 |
|---|---|---|---|---|
| 1 | 摘要 | On RULER-QA1, most systems … | On MemoryAgentBench's RULER-QA1 subset, most systems … | 摘要读者不知道 RULER-QA1 是什么；和 §2.4 的写法一致 |
| 2 | 摘要 | … rather than what the systems store, and a common protocol that forces an answer does not restore … | 拆成两句 | 两条发现挤在一句（约 36 词） |
| 3 | 摘要 | we use same-slot minimal pairs that agree or conflict with the prior, and find that compaction deletes … | we use minimal pairs whose versions agree or conflict with the prior. We find that compaction deletes … | "same-slot" 在摘要里没有解释；与先验一致或冲突的是两个版本，不是"对"本身；约 38 词拆成两句 |
| 4 | 结论第 1 句 | …, in shares that differ across benchmarks and, through abstention, across systems. | …. The shares differ across benchmarks and, through abstention, across systems. | 句尾挂着带插入语的长尾巴；前半句（第二轮从 v5 借的）原样保留 |
| 5 | 结论第 3 句 | Same-slot minimal pairs show … | Minimal pairs show … | 和摘要统一，去掉没解释的术语 |

## 第三轮（续）：§2.2 的 "all three benchmarks"（2026-12-06）

- `latex/sections/02_method.tex` §2.2 末段："forced accuracy minus ĝ is close to zero on all three benchmarks" → "… on LongMemEval, LoCoMo and MemoryAgentBench (§2.4)"。
- 理由：这几个基准到 §2.4 才介绍，读到 §2.2 时不知道是哪三个；§3.3 原来也有一处 "the three benchmarks"，指的是另外三个（已在上面第 7 条改掉）。
- 核对：三个下限宏是 `\floorMaLme`（−0.013）、`\floorMaLocomo`（+0.003）、`\floorMaMab`（−0.005），"between −0.013 and +0.003" 正好覆盖这三个。
- 新增一个 `\ref{sec:setup}`，其余引用和数字不变；PDF 里显示为 "(§2.4)"；编译无报错，正文在第 8 页结束（下移一行）。

# 协作者版：导出到单独的仓库（2026-12-06）

- 新脚本 `export_overleaf.py`：从 `latex/` 导出不含占位的干净版本，放到 `../paper_overleaf/`（单独的 git 仓库，分支 `export` 和 `main`）。
- 你的决定：GitHub 私有仓库 `KenSu223/memory_prior_paper`（原定名 remembered-or-guessed，建之前改了名；仓库已建好，`origin` 已设好，推送由你来做）；附录保留标题；依赖 §3.5 作答结果的论断原样保留。
- 核对：每句一行前后 PDF 文字完全一致；`--keep-pending` 导出的 PDF 和本地 v6 完全一致；协作者版无 `\pending`、无 "??"，13 处附录引用正常。
- 项目的 guard hook 不允许 Claude 推送，所以推送由你来做。
- 完整步骤和以后的同步方法见 `OVERLEAF_SYNC.md`；协作者会看到的 PDF 在 `collaborator_draft_preview.pdf`。
