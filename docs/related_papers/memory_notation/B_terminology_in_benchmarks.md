# B. 记忆基准、记忆系统与 ODQA/RAG 谱系中的术语调查

日期：2026-12-10。目的：核对本文（ACL 2027 投稿）现用名称是否就是 agent-memory 社区已经在用的名称，能借用就借用，不自造。
本文件只记录读到的原文；每条引文都用脚本在论文全文中逐字核对过（见 §1 方法）。读不到的标 UNVERIFIED。

---

## 0. 结论速览

| 我们现在的叫法 | 判定 | 建议用词 | 主要依据（论文篇数） |
|---|---|---|---|
| reader / reader model（答题 LLM） | **有人用，且是两条谱系的标准词**（ODQA 的 retriever–reader；LongMemEval 的 indexing–retrieval–reading） | 保留 `reader`，首次出现时注明 "as in LongMemEval"；可加同义 `answer model` | 2026 近作 118 篇中 40 篇（34%）用 model 义的 reader，52 篇（44%）用 answer(ing) model/answerer 一族，二者并集 81 篇（69%）；核心 41 篇中 reader 6 篇、answer 一族 9 篇 |
| memory model（写/压缩记忆的 LLM） | **我们的发明**（文献里 "memory model" 指别的东西，近作 118 篇仅 1 篇出现，且非此义） | `writer`（与 reader 成对）；需要更具体时用 `construction model` / `extraction model`；压缩场景可用 `summarizer` | 近作：writer 13 篇（其中 9 篇同时用 reader），extraction model 12，construction model 5，memory manager 7，compressor 7，summarizer 3，compactor 1 |
| memory system | **社区标准** | 保留 | 核心 28/41；近作 105/118（89%）；HaluMem、MIRIX 标题即用此词 |
| empty memory / closed-book / memoryless reader / no memory / without memory（无记忆基线） | 混用。`no memory` 是记忆社区最常用的基线名；`closed-book` 是 ODQA 谱系的标准词（Roberts et al. 2020 命名），记忆论文里罕见；`memoryless` 无人用；`empty memory` 多指"初始状态"而非基线名 | 统一为 **no-memory baseline**（定义为 "the reader sees only the question"），首次出现时括注 "closed-book in open-domain QA" | 核心 41 篇中只有 9 篇设了无记忆基线，名称各异（no-memory/None/No Memory 3 篇；zero-shot/Zero History 2；W/O Memory、without memory 2；Vanilla 1；no retrieval 1）；近作约 13 篇用 No memory/no-memory，2 篇用 closed-book；ODQA 14 篇中 6 篇用 closed-book；memoryless 0/173 |
| gold evidence（仅给证据的条件） | **有人用**（DyadMem "Gold-Memory QA"、1 篇近作 "gold-evidence condition"），但条件本身的标准名是 **oracle** | 条件叫 `oracle`（LongMemEval 的 oracle setting）；`gold evidence` / `evidence sessions` 留给标注本身 | oracle 作条件名：核心 5 + ODQA 2 + 近作 13 = 20；gold 作条件名：核心 4（含 gold summary/golden memory）+ 近作 1 |
| compaction | **有人用**：主要是 agent harness / 工业用词（Claude API、MemGym 的 "trajectory compaction"）；学术记忆论文中少见 | 可保留（定义一次），并把学术锚点写成 "recursive summarization (MemGPT; Wang et al.)" | 核心 1/41（MemGym）；近作 10/118 含该词，其中约 6 篇为"LLM 改写摘要"义；对照：summary/summariz- 111/118，compress- 78/118，consolidat- 83/118 |
| rolling summary | **有人用**；同义的 `recursive summary`（MemGPT、RecursiveSum）更常见于被引文献，`running summary` 是 LangMem 文档用词 | 保留 `rolling summary`，首次括注 "recursive summary in MemGPT" | rolling 2/41 + 4/118；recursive 9/41 + 5/118；running 0/41 + 2/118 |
| fact extraction | **社区标准** | 保留 | fact/memory extraction 核心 11/41，近作 54/118；LongMemEval "summary/fact extraction"，HaluMem 任务名 memory extraction |
| raw retrieval | **有人用**（变体多）：`raw retrieval`、`Raw-RAG`、`raw-turn retrieval`；更常见的是 `naive RAG` | `raw-turn retrieval`（ReproLightMem 标题用词）或 `RAG over raw turns`；首次括注 "Naive RAG / Raw-RAG" | naive RAG 7/41 + 15/118；Raw-RAG 1 + 7；raw(-turn) retrieval 3 + 6 |
| abstention / declines | `abstention` / `abstain` **社区标准**；`declines` 不是术语（只作普通动词偶见） | 名词用 `abstention`，动词用 `abstains`；避免把 "declines" 当术语 | abstention 11/41 + 67/118（57%）；declines to answer 1/41 + 3/118 |
| unanswerable questions | **社区标准**（与 abstention 配对）；LoCoMo 把这类题叫 `adversarial` | 保留；提到 LoCoMo 时写 "the adversarial (unanswerable) category" | unanswerable 10/41 + 27/118；adversarial 11/41 + 54/118（多为 LoCoMo 类别名） |
| history / session / user | `session` 普遍（117/118）；`history` 可用，但社区更常用带限定词的 `conversation history`、`interaction history`、`chat history`（LongMemEval）；**user 对 LoCoMo 不准确**：LoCoMo 是两名 `speaker` 的对话（speaker 25 次、user 2 次） | 保留 history/session；描述 LoCoMo 时用 speakers；LongMemEval 的配对单位叫 `round` | 见 §3.12 |

---

## 1. 方法与覆盖范围

- 读法：从 arXiv HTML（`https://arxiv.org/html/<id>`，取当前最新版）下载全文到会话 scratchpad（未下载到仓库），转纯文本并**剔除参考文献节**，然后（a）用正则统计"论文级"出现与否，（b）逐条读上下文（KWIC），（c）本文件中所有英文引文再用脚本逐字比对全文，全部命中。
- 语料 A，记忆领域核心 41 篇：
  - 基准 20 篇：LoCoMo、LongMemEval、MemoryAgentBench、MSC、DuLeMon、PerLTQA、MemBench、MemoryBench、MemSim、PrefEval、BEAM、HaluMem、EpBench、MADial-Bench、PersonaMem、REALTALK、ConvoMem、MemGym、UtilMem、DyadMem。
  - 系统 15 篇：Mem0、Zep、A-MEM、MemGPT、MemoryOS、Nemori、LightMem、MemOS、Memory-R1、MIRIX、SeCom、MemoryBank、RecursiveSum（Wang et al., "Recursively Summarizing Enables Long-Term Dialogue Memory"）、ReadAgent、LD-Agent。另读了 LangMem 文档（非论文，不计入 41）。
  - 综述 3 篇：Zhang et al. 2024（Memory Mechanism survey, 2404.13501）、Rethinking Memory（2505.00675）、Memory in the Age of AI Agents（2512.13564）。
  - LoCoMo/LongMemEval 后续诊断 3 篇：Reproducing LightMem（2607.29104）、Naive RAG Is Stronger Than We Thought（2610.30755）、MemStrata（2610.05343）。
- 语料 B，ODQA/RAG 谱系 14 篇：DrQA、DPR、FiD、RAG、REALM、Roberts et al. 2020（closed-book）、LongRAG、In Defense of RAG、Long-Context LLMs Meet RAG、Retrieval meets Long Context、Lost in the Middle、Self-RAG、PopQA（Mallen et al.）、ClashEval。
- 语料 C，2026 近作 118 篇：arXiv API 检索摘要含 "LoCoMo" 或 "LongMemEval" 的最新 120 篇（提交于 2026-09 至 2026-12），其中 2 篇无 HTML（2611.40983、2610.25561，UNVERIFIED，已剔除）。语料 C 只做自动计数和抽查，文中以 X 编号 + arXiv id 引用。
- 计数口径：表中 "n/41"、"n/118" 是**含该字串的论文篇数**，不是次数。`reader` 用严格的"模型义"模式计数（如 reader model / reader LLM / fixed reader / as the reader / retriever-reader），排除 "refer the reader to" 之类人类读者义。凡写"人工"的数字是逐条读过的。
- UNVERIFIED / 局限：
  - LangMem 文档经 WebFetch 读取，返回的是工具摘要，引文可能被转述，未逐字核对。
  - Anthropic compaction 文档的引文取自抓回的页面原文。
  - 语料 C 中某些词有别的义项（如 round、generator、gold），自动计数偏高，结论处已注明。
  - Nemori 的 arXiv 最新版（v4）标题已改为 "What Deserves Memory: Adaptive Memory Distillation for LLM Agents"，以下引文出自 v4。

---

## 2. 大表

列：①答题模型；②记忆组件；③无记忆基线；④全历史基线；⑤仅证据基线；⑥历史单位；⑦摘要/压缩与记忆操作；⑧不可答题与拒答。"—" 表示论文中没有该概念或没有专门名称。引文后括号是所在章节。

### 2.1 基准（20 篇）

| 论文（arXiv） | ① 答题模型 | ② 记忆组件 | ③ 无记忆基线 | ④ 全历史基线 | ⑤ 仅证据基线 | ⑥ 历史单位 | ⑦ 摘要/操作 | ⑧ 不可答/拒答 |
|---|---|---|---|---|---|---|---|---|
| LoCoMo（2402.17753） | 只在 RAG 设置中出现一次 `reader`："gpt-3.5-turbo-16k as reader"（§5 QA）；其余称 `Base LLMs` / `long-context LLMs` | 未用 memory system；数据生成管线中 "equipped with a memory and reflection module"（§3） | —。注意 `Base LLMs` 指截断上下文："Base LLMs operating with constrained context lengths"（§5 QA） | `long-context LLMs` | —（evidence 标注只用于检索召回） | `conversation` / `session` / `dialog` / `turn`；人物称 `speaker`（25 次，user 2 次） | `observations`，"or session-level summaries"（§5 QA）；短期记忆摘要 "conditioned on the summary from a previous session"（App. A.2.1），即滚动摘要但没有名称 | 类别名 `Adversarial`；"correctly identify them as unanswerable"（§4.1） |
| LongMemEval（2410.10813） | `reader` / `reader model` / `reader LLM`（模型义 13 次，另 1 次指人类读者）："help the reader model maintain temporal consistency"（§5.1）；三阶段 "three stages: indexing, retrieval, and reading"（Abstract）；结果表头 `Answer Model`（App. A.4）；被测对象叫 `chat assistants` | `memory system`、`memory components`、`memory design`："integrated memory components to track user-assistant chat histories"（Abstract） | — | `long-context LLMs` / `LC`："indicates directly reading from the entire history without any memory operations"（App. E.1） | `Oracle` / `oracle retrieval setting`："answering with only the evidence sessions as the context"（§3.4）；证据叫 `evidence sessions` | `session`（138 次）、`round`、`chat history`、`history sessions`："round is the more optimal granularity"（§1） | `compression`、`key expansion`："further applying summary/fact extraction"（§4.2 CP1） | `Abstention (ABS)`："abstaining on unanswerable questions"（§2 表 1）；false-premise 题检验能否 "correctly abstain from answering"（§3.2） |
| MemoryAgentBench（2507.05257） | `backbone`："use GPT-4o-mini as the backbone"（§4.1）；也说 `base LLM` | `memory agents`："We term agents with memory mechanisms as memory agents"（Abstract）；分 "Long-Context Agents, RAG Agents, and Agentic Memory Agents"（§3.2） | `zero-shot baseline`：表头 "Zero-Shot Setting (No Access to Historical Examples)"（App. H.2），动机是排除 "prior knowledge encoded in the base LLM’s pre-training"（App. H.2） | `Long-Context Agents`；表中 "w/ full context"、"full memory setting" | — | `chunks`，每块 "wrapped to construct a user message"（§3.3）；`multi-turn interactions` | `consolidating`、`selective forgetting`、FactConsolidation 数据集；"memory serves as a compressed and distilled representation"（§1） | — |
| MSC / Beyond Goldfish Memory（2107.07567） | "A memory-augmented generator"（§4.3） | `long-term memory`；"read-write memory-based model"（§1） | 只有对照提法 "or no context at all"（§5） | "instead of the full dialogue history or the gold summary history"（§5 Predicted summary models） | `gold summary`（人工标注的会话摘要作上下文） | `session`（142 次）、`utterance`、`episode` | "summaries of important personal points"（§1） | — |
| DuLeMon（2203.05797） | `generator`："a long-term persona memory, a retriever, and a generator"（§4） | `long-term persona memory`；"explicit memory read-write mechanism"（§4） | — | — | — | `dialogue`、`session`、`utterance` | persona extractor（抽取 persona） | — |
| PerLTQA（2402.16288） | 不命名，"we generate the answers in LLMs"（§1） | `memory database` / `memory bank`；子任务 "Memory Classification, Memory Retrieval, and Memory Synthesis"（Abstract） | "without memory classification and without retrieval (W/o-MC+R)"（§4，表头） | — | —（有 reference memories / memory anchors，但只用于对齐） | 个人记忆库：profiles、events、dialogues | — | — |
| MemBench（2506.21605） | `base model`："as the base model for the agent applications"（§4.1） | `memory mechanisms`：如 "FullMemory, RetrievalMemory, RecentMemory"（§4.1） | — | `FullMemory` | — | `messages`、`dialogue`、`session`；场景分 participation / observation | "reflective summarization"（§1）；forgetting mechanisms | — |
| MemoryBench（2510.17281） | `backbone LLM`："We use the same backbone LLM"（§3.1） | `LLMsys`、memory-based LLMsys、`memory system` | `Vanilla`："directly answers each query with the backbone LLM as Vanilla"（§3.1）；即 "uses the backbone LLM without memory"（§3.2） | — | — | dialog session、user feedback | — | — |
| MemSim / MemDaily（2409.20163） | 不命名（"LLM inference"） | `memory mechanisms`（被测对象是 LLM-based personal assistants） | "None Memory (NonMem): does not use memory for LLM inference"（§5.1） | "Full Memory (FullMem): saves all previous messages"（§5.1） | "Oracle Memory (OracleMem): receives only targeted messages"（§5.1） | `messages`（114 次） | — | — |
| PrefEval（2502.09597） | 不命名（evaluated LLMs） | —（比较的是 prompting 与 RAG 方法） | —（`Zero-shot` 是一种 prompting 方法名，不是无记忆基线） | 长上下文多轮对话 | — | conversation `turns` | — | 拒答作为错误类型："often refusing to answer queries due to a perceived lack of context"（§3.5） |
| BEAM（2510.27246） | `backbone LLM`："depending on the backbone LLM"（Abstract）；附录用 `LLM reader`："keeping the LLM reader fixed to GPT-4.1-nano"（App. C.3）；方法内部叫 response generator | LIGHT 框架：episodic memory / working memory / scratchpad | — | `long-context LLMs`："the entire conversation history is provided, followed by the probing question"（§4.1 Baselines）；另有 `Vanilla RAG` | — | `conversation`、`turns`、`chat` | 能力项 Summarization："compress dialogue content"（§2.2） | 能力项 `Abstention`："the LLM should abstain from answering"（App. G 错误分析） |
| HaluMem（2511.03506） | `answer generation model`："using GPT-4o uniformly as the answer generation model"（§6.1） | `memory systems`（84 次；标题即 "Memory Systems of Agents"） | — | — | `gold memory set` / `Golden Memories`，只用于给抽取打分，不是答题条件 | `dialogue`、`session`、`user` | 三个任务 "memory extraction, memory updating, and memory question answering"（Abstract） | 题型 `Memory Boundary`：问 "details not mentioned in the input information"（App. A.2） |
| EpBench（2501.13121） | `answer generation models`（App. D） | `memory strategies`："In-Context Memory, where information is processed within the model’s context window"、RAG、"Parametric Memory via Fine-Tuning"（§5.1） | —（fine-tuning 组是参数记忆，不是无记忆） | in-context memory："we prepend the full document to the question"（§5.1） | "chapter-based RAG as an ideal upper bound"（§5.1） | book、chapters、chunks、events | — | 空答案题，检验能否 "[ac]knowledging the absence of relevant information"（§3.2）；用 hallucination 描述失败 |
| MADial-Bench（2409.15240） | 不命名（LLM） | `memory bank`；memory-augmented dialogue systems（MADS） | 只用于亲密度人评："responses generated by each LLM with and without memory"（§3.3.3） | — | `golden memory`：Setting 1 "directly provides the first golden memory"（§3.3.2） | `dialogue`、`turns` | "in the form of event summaries"（§3） | — |
| PersonaMem（2504.14225） | 不命名（LLMs/models） | external memory modules（Mem0、RAG） | —（文中 `vanilla models` 指不加外部记忆的长上下文模型："We compare vanilla models to the ones with Mem0 and RAG setups"，§4.4） | long-context setting："the full user-LLM interaction history is provided as input"（§4.2） | — | `sessions`、`interaction history` | — | — |
| REALTALK（2502.13270） | 不命名（models） | event-based memory | — | "The full conversation is provided as input"（§6.2.1） | 近似：`E`，"Only human-annotated key events are provided"（§6.2.1），属记忆摘要而非证据 | `conversation`、`sessions`、`messages` | — | — |
| ConvoMem（2511.10523） | `chat assistant`："a chat assistant’s ability to leverage prior conversations"（§1） | `memory system(s)`、`memory architectures` | — | `full-context`："simple full-context approaches achieve 70-82% accuracy"（Abstract）；也说 long context | — | `conversations`、`messages` | 两阶段："separates information extraction from answer generation"（§3.4.5） | 类别 `abstention`："abstention accepts “I don’t know” as correct"（§2.3.4） |
| MemGym（2605.20833） | `reasoning model` / `policy LLM` / `reasoner`："explicitly separates a memory module from the reasoning model"（§1） | `memory module`、memory strategies、memory families | "a no-memory None control"（§3.2） | long-context dump（verifier 要求 all-memory 分数 ≥ long-context 分数） | gold memory facts（只用于构造数据） | `trajectories`、`messages`、`episodes` | "Trajectory compaction is triggered uniformly"（§4.1）；基线 "rolling Summary"（§4.1） | （有 memory boundary 等少量提法，非核心） |
| UtilMem（2608.30508） | `generator` / QA model / target model："conditioning the generator on only the oracle evidence"（§4 Evaluation protocol 段） | `memory system`："Each memory system under test ingests the full history"（§4） | —（改用证据敏感性过滤，见 ⑨） | full history `H` | `oracle evidence` / `oracle answer`（§4） | `sessions`、evidence sessions、haystack | compression-heavy systems（§5.1） | — |
| DyadMem（2610.03020） | 不命名（models）；称 answer generation | `memory bank`："a memory bank is a collection of entries"（§3.1） | `No Memory`（表中 "Lower bounds & references" 行，§4.4） | — | "Gold-Memory QA measures answer generation when the annotated supporting memories are supplied directly"（§1） | `episodes`、`sessions`、`turns` | 阶段 Capture / Update / Recall | "Over-abstention (OA) is the refusal rate"；"Ungrounded-correct (Ung.) is the fraction of positively scored answers unsupported"（§3.3） |

### 2.2 记忆系统（15 篇 + LangMem 文档）

| 论文（arXiv） | ① 答题模型 | ② 记忆组件 | ③ 无记忆基线 | ④ 全历史基线 | ⑤ 仅证据基线 | ⑥ 历史单位 | ⑦ 摘要/操作 | ⑧ 不可答/拒答 |
|---|---|---|---|---|---|---|---|---|
| Mem0（2504.19413） | 不单独命名："answer generation time using the LLM"（§3.2 Deployment Metrics） | `memory architecture(s)` / `memory system`；"dynamically extracting, consolidating, and retrieving salient information"（Abstract） | — | "a full-context approach that processes the entire conversation history"（Abstract） | — | `messages`："The system processes a pair of messages"（§2）；`conversation` | ADD/UPDATE/DELETE/NOOP："The LLM itself determines which of four distinct operations to execute"（§2.1） | LoCoMo 的 adversarial 类 "this category was excluded from our evaluation"（§3.1） |
| Zep / Graphiti（2501.13956） | 只写模型名（gpt-4o-mini 等） | `memory layer`："a novel memory layer service for AI agents"（Abstract） | — | "the full-conversation baseline achieved 94.4% accuracy"（§4.2） | — | `episodes`（episode 节点 "contain raw input data"，§2）、`messages` | `session summary` 基线："the session summary baseline achieved 78.6%"（§4.2）；community summaries | — |
| A-MEM（2502.12110） | `base model`："against the GPT-4o-mini base model"（§4.3） | "an agentic memory system"（§1） | —（名为 "LoCoMo" 的基线是"leveraging foundation models without memory mechanisms"，但给的是完整前文，实为全历史基线，App. A.1） | 基线名就叫 `LoCoMo` | — | conversation、dialogue | memory evolution、memory update | "adversarial questions assessing models’ ability to identify unanswerable queries"（§4.1） |
| MemGPT（2310.08560） | `base LLM`："compare against using the base LLM without MemGPT as a baseline"（§3.1.1）；文档 QA 中 "A reader model (the LLM) is then fed these documents"（§3.2.1） | main context / external context（OS 类比） | — | MemGPT 本身 "access to the full conversation history"（经分页检索，§3.1.1） | — | `messages`、conversations、sessions | **recursive summary**："a recursive summary of messages that have been evicted from the queue"（§2.1） | 文档 QA 提示词要求回答 "INSUFFICIENT INFORMATION"（App. 6.1.4） |
| MemoryOS（2506.06326） | 模块名："then Response Generation integrates retrieved memory information"（§1） | Memory OS：storage / updating / retrieval / generation 四模块 | — | — | — | dialogue pages、segments | "segmented page organization strategy"（Abstract）、heat-based 更新 | — |
| Nemori（2508.03341，v4 改名） | 同时叫 backbone 和 answer model："as both internal backbone models and answer generation models"（§4.1 Implementation） | `memory system` | — | "Full Context (entire dialogue history)"（§4.1 Baselines） | — | `episodes`、`messages` | distillation（Prediction Error Distillation）、consolidation | — ；但附录 B.2 指出 LoCoMo open-domain 题 "depends not only on memory quality, but also on the model’s prior knowledge" |
| LightMem（2510.18866） | `backbone`："using GPT and Qwen backbones"（Abstract） | memory system / memory-augmented generation | — | 基线名 `FullText`（§4 表） | — | `turns`："Incremental Dialogue Turn Feeding"（§5.1） | "lightweight compression"（Abstract）、consolidation、sleep-time update | 评 LongMemEval abstention（judge 提示词） |
| MemOS（2507.03724） | `LLM backbone`："all methods are implemented over the same LLM backbone"（§6.1） | memory OS | — | — | — | — | "retain, compress, discard, or prioritize"（§1） | — |
| Memory-R1（2508.19828） | **Answer Agent**："an Answer Agent that pre-selects and reasons over relevant entries"（Abstract）；也说 backbone | `memory bank`、**Memory Manager** | — | — | — | dialogue turns、multi-session dialogue | "ADD, UPDATE, DELETE, and NOOP"（Abstract）；"Memory Distillation policy"（§1） | "we exclude the adversarial subset"（§4.1） |
| MIRIX（2507.07957） | `backbone model`："we use gpt-4.1-mini as our backbone model"（§4.1.2） | `memory system`（标题 "Multi-Agent Memory System"）、六类 memory components、Meta Memory Manager | — | `Full-Context`："Full-Context is essentially the upper-bound"（§4.2，ScreenshotVQA） | （把 Full-Context 当上界） | screenshots、conversation | summary 字段 | "Following Mem0 [5], we exclude this category"（§4.1 LOCOMO 数据集段） |
| SeCom（2502.05589） | `response generator`："as the response generator"（§3 Mistral-7B 段） | `memory bank`、memory units | **Zero History**：生成时 "generates responses without incorporating any conversation history"（§3 Baselines，原文随后说明为 zero-shot manner） | "Full History, which concatenates all prior conversation history"（§3 Baselines） | — | Turn-Level / Session-Level / segment："treating each user-agent interaction as a distinct memory unit"（§3 Baselines） | "through summarization techniques"（Abstract）；prompt compression 作去噪 | — |
| MemoryBank（2305.10250） | — | memory mechanism、memory storage | — | — | — | conversations | Ebbinghaus 遗忘曲线（forgetting）、summaries | — |
| RecursiveSum（2308.15022） | `response generator` / `backbone LLMs`："as the backbone LLMs for the context-only approach"（§5.3） | memory module | named “W/O Memory”（§6.3，注意仍保留当前会话上下文） | context-only / whole history | named “Gt. Memory”（golden memory，§6.3） | session、dialogue | "recursively generate summaries/ memory"（Abstract），关键词 recursive summary | — |
| ReadAgent（2402.09727） | — | gist memory | — | full/long context | — | pages、episodes | compress（gist） | — |
| LD-Agent（2406.05925） | "fed into a response generator"（§3.4）；也说 backbone | `memory bank`："constructing a memory bank that stores historical event summaries"（§1） | — | — | — | session、dialogue、utterance | event summary | — |
| LangMem 文档（langchain-ai.github.io/langmem，WebFetch 摘要，**引文未逐字核对**） | — | "Background memory manager"；LangGraph 的 store | — | — | — | messages | "extracts, consolidates, and updates agent knowledge"；摘要指南用 **running summary**（"Pass running summary, if any."），新摘要覆盖旧摘要 | — |

### 2.3 综述（3 篇）

| 论文 | 记忆组件 | 操作分类 |
|---|---|---|
| Zhang et al. 2024（2404.13501） | `memory module`（58 次） | "memory writing, memory management, and memory reading"（§3.4）。写 / 读二分，可支撑 writer / reader 的命名 |
| Rethinking Memory（2505.00675） | memory system、memory representation | "we define six memory operations"：consolidation、indexing、updating、forgetting、retrieval、"condensation (reducing size while preserving ke[y …]"（§1） |
| Memory in the Age of AI Agents（2512.13564） | memory system（74 次） | "Memory Lifecycle: Formation, Evolution, and Retrieval"（§2.2 小节标题）；"the rolling summary technique serves as a shared foundational primitive"（§2.3.1 Overlap 段） |

### 2.4 2026 年 LoCoMo/LongMemEval 诊断类论文（与本文最近的一组）

| 论文 | ① 答题模型 | 其他相关命名 |
|---|---|---|
| Naive RAG Is Stronger Than We Thought（2610.30755，语料 A） | `reader LLM`："reranking over raw history to supply evidence to a reader LLM"（Abstract）；"The extraction model is selected separately from the answer model"（App. D.3.2，描述 EverMemOS 基线的运行方式） | **Raw-RAG**；"source oracle"、"complete-store oracle"（§5.3、App. A.5） |
| Reproducing LightMem（2607.29104，语料 A） | `answer-generation model`："are provided to the answer-generation model together with the current question"（§3.2） | 标题 "…Help Over Raw-Turn Retrieval?"；Naive RAG "which retrieves directly from raw user turns"（Abstract）；`Full-context`；"Oracle-reference evaluation"（Abstract）；construction model |
| MemStrata（2610.05343，语料 A） | 标题即 "…with a Local Qwen 3.8 27B Q4_K_M Reader"；"the reader receives the evidence needed for the current question"（§1） | "A same-reader full-history control"（Abstract） |
| X030 What Moves a LoCoMo Score?（2611.19199） | "two answer models"（Abstract） | 无记忆条件小节标题 "No memory."，正文 "The question alone, as a floor."（§3.2） |
| X099 Concept-Grounded Attention（2609.38684） | — | "The closed-book model answers from the question alone."（§4.3） |
| X101 Auditing Long-Term Memory Evaluation（2609.38021） | 标题含 "Reader Variation" | "Closed-book. A reader that sees only its prompt, with every tool turned off."（§1 列表） |
| X059 The Value of Memory in Language Agents（2610.31303） | fixed reader | 价值定义为 "incremental value relative to an empty memory"（§3.1）；writer / reader 分开 |
| X044 What Is This Memory Useful For?（2611.03930） | "a frozen reader then answers that task with and without the memory"（Abstract） | "A task-blind writer stores a memory without seeing the later task"（Abstract）；no-memory arm |
| X036 Can LLM Agents Organize Their Own Memory?（2611.11929） | "the memory-construction model (Writer) and the question-answering model (Reader)"（§3.1 Implementation Details） | 正是我们需要的 writer/reader 二分 |
| X063 MemoryTax（2610.29823） | "a stronger reader does not recover what a weaker writer left out"（Abstract） | writer / reader |
| X021 ContextFact（2611.29155） | §5.4 小节 "Construction–reader transfer"："when the construction model changes with the reader fixed" | construction model / reader |
| X025 RAG in a Trenchcoat（2611.22179） | "for each extraction model (rows), which writes the notes, and reader (columns), which answers"（App. M.4） | extraction model / reader |
| X072 Do Conversational Agents Need Explicit Memory?（2610.24671） | — | "Oracle retrieval shows that some systems fail to preserve answer-supporting [evidence]"（Abstract）；raw-history RAG；memory construction model |
| X117 TWIST（2609.28575） | — | "as the gold-evidence condition"（§5.3），全语料中唯一把 gold 当条件名的近作 |
| X058 FlexA-Mem（2610.33274） | — | "Compaction replaces old observations with placeholders or an LLM summary"（§1）；running summary |
| X027 KV-LTM（2611.21998） | fixed reader model | "rolling summaries compress history into running text"（§1.1） |
| X110 RoutePrism（2609.34160） | answer model | 把 compaction 当作一类记忆策略："compaction, bounded recency, MemoChat-style summarization"（Abstract） |

### 2.5 ODQA / RAG 谱系（14 篇）

| 论文 | ① 答题组件 | ③ 无检索基线 | ⑤ 仅证据 | 备注 |
|---|---|---|---|---|
| DrQA（1704.00051） | "Document Reader, a multi-layer recurrent neural network machine comprehension model"（§1），与 Document Retriever 配对 | — | — | "machine reading at scale (MRS)"（§1），reader 一词的源头 |
| DPR（2004.04906） | "By applying a modern reader model to the top retrieved passages"（§1） | — | — | retriever + reader |
| FiD（2007.01282） | 不叫 reader，叫 generative model："Generative models for open domain question answering"（Abstract） | "the closed book T5 model obtains 36.6% accuracy"（§4） | — | |
| RAG（2005.11401） | `generator`："both the generator and retriever are jointly learned"（§1） | "We also compare to “Closed-Book QA” approaches"（§3.1）；"“closed-book” (parametric only) approaches"（§4.1） | — | "combine pre-trained parametric and non-parametric memory"（Abstract） |
| REALM（2002.08909） | "Knowledge-Augmented Encoder"（§3 小节） | — | — | "a latent knowledge retriever"（Abstract） |
| Roberts et al. 2020（2002.08910） | — | 命名者："We refer to this task as “closed-book question answering”"（§1） | "the model is provided with the oracle context"（§2 QA） | |
| Lost in the Middle（2307.03172） | "We use language models in a standard retriever-reader setup"（§5） | closed-book | "we also evaluate on the closed-book and oracle settings"（§2.3） | 同一篇里 closed-book 与 oracle 成对出现，是我们两个对照条件最直接的先例 |
| LongRAG（2406.15319） | "consisting of a “long retriever” and a “long reader”"（Abstract） | "closed-book, which involves directly prompting state-of-the-art LLMs"（§3 结果段） | — | 2024 年仍用 reader |
| Self-RAG（2310.11511） | "We train our generator LM"（§1） | — | — | |
| In Defense of RAG（2409.01666） | "uses Llama3.1-70B as generator"（§1） | — | — | |
| Long-Context LLMs Meet RAG（2410.05983） | "a generator to synthesize the answer"（§2） | — | — | |
| Retrieval meets Long Context（2310.03025） | 不命名 | "for the baseline model without retrieval"（§3.2） | — | |
| PopQA（2212.10511） | LM | "unassisted (vanilla)"（§5.1）；"closed-book QA tasks"（§3） | — | parametric vs non-parametric memories |
| ClashEval（2404.10198） | LLM | "answer the question with only its parametric knowledge"（§3.1），称其输出为 prior response："does it insist on its wrong prior response"（Abstract） | — | 用 prior 指无上下文时的答案，与本文的 "prior" 用法一致 |

---

## 3. 逐项判定

### 3.1 答题模型：reader / reader model

- 判定：**有人用，而且是两条谱系的标准词**，不是我们的发明。
  - ODQA 谱系：DrQA（Document Reader）、DPR（reader model）、Lost in the Middle（retriever-reader setup）、LongRAG（long reader），即 ODQA 14 篇中 4 篇。RAG 一支（RAG、Self-RAG、In Defense of RAG、LC meets RAG）改叫 `generator`，也是 4 篇。
  - 记忆谱系：LongMemEval 明确把记忆系统拆为 "indexing, retrieval, and reading" 三阶段，答题 LLM 叫 reader（模型义 13 次）；LoCoMo 一处、BEAM 两处、MemGPT（文档 QA）也用，2026 年的 MemStrata、Naive RAG Is Stronger 则是主用词。核心 41 篇中 6 篇。
  - 2026 近作：118 篇中 **40 篇（34%）** 用模型义的 reader（如 fixed reader、frozen reader、same reader、reader LLM），标题里就有（MemStrata "…Reader"、X101 "Reader Variation"）。
- 竞争词与计数（核心 41 / ODQA 14 / 近作 118）：
  - `answer model` / `answering model`：4 / 1 / 43。
  - `answer generation model`：4 / 1 / 3（HaluMem、EpBench、Nemori、Reproducing LightMem）。
  - `answerer`：0 / 0 / 15。
  - `Answer Agent`：Memory-R1 等 3 篇。
  - "answer 一族"合计：9 / 2 / 52。reader 与 answer 一族的并集在近作中为 81/118（69%），两者都用的 11 篇。
  - `backbone`：20 / 3 / 64。但在记忆系统论文里它几乎总是指"驱动整个记忆系统的那一个 LLM"，记忆构建和答题都用它（Nemori："as both internal backbone models and answer generation models"；MemOS："the same LLM backbone"）。这恰好抹掉了我们要区分的两个角色，**不宜采用**。
  - `generator` 18 / 4 / 44（义项杂，含数据生成器）；`base model/LLM` 14 / 4 / 12（LoCoMo 的 Base LLMs 还特指截断上下文）；`chat assistant` 是 LongMemEval 和 ConvoMem 对被测系统整体的称呼，不指答题模型。
- 建议：保留 `reader`。首次出现时写 "the reader, i.e. the LLM that answers from the memory system's output (the reading stage of LongMemEval)"。如需同义词，用 `answer model`，它在近作里与 reader 平分秋色。

### 3.2 写记忆 / 压缩记忆的 LLM：memory model

- 判定：**我们的发明**。文献里 "memory model" 指别的东西：MSC、DuLeMon、LongMemEval、综述里的 "long-term memory models"，即带记忆的模型或记忆建模方式。核心 7/41 出现但无一指"写记忆的 LLM"，近作 1/118。与 `memory system` 只差一个词，读者易混。
- 现有名称（核心 / 近作）：
  - `writer`（含 Writer、memory writer、weaker writer 等）：0 / 13。其中 9 篇同时用 reader（X017、X020、X036、X044、X058、X059、X063、X103、X120）。
    - 典型说法："the memory-construction model (Writer) and the question-answering model (Reader)"（X036）；"a stronger reader does not recover what a weaker writer left out"（X063）。
    - 较早的支撑："memory writing … memory reading"（Zhang et al. 2024 综述）；"read-write memory"（MSC、DuLeMon）。
  - `extraction model/LLM`：2 / 12（Naive RAG Is Stronger、ConvoMem、X025 等）。偏指事实抽取。
  - `construction model` / `memory construction model`：1 / 5（Reproducing LightMem、X021、X036、X072 等）。
  - `memory manager`：3 / 7（Memory-R1 的 Memory Manager 执行 ADD/UPDATE/DELETE/NOOP；MIRIX 的 Meta Memory Manager）。带"管理操作"的含义。
  - `summarizer`：5 / 3；`compressor`：2 / 7；`compactor`：0 / 1（X110）。
- 建议：用 **writer**（与 reader 成对，且不预设写入方式）。若正文需要更贴切，可在压缩实验里写 "the writer (here, a summarizer that rewrites a rolling summary)"。不建议 `compactor`，近作仅 1 篇用；也不建议 `memory model`。

### 3.3 memory system

- 判定：**社区标准**。核心 28/41（68%），近作 105/118（89%）。HaluMem（"Memory Systems of Agents"）与 MIRIX（"Multi-Agent Memory System"）标题即用此词；LongMemEval、Mem0、A-MEM、UtilMem（"Each memory system under test…"）也用。
- 其他（核心 / 近作）：memory architecture 16 / 33；memory mechanism 20 / 11（MemBench、MemSim 的标准用词，近作已少用）；memory module 20 / 5（Zhang 综述的主词）；memory store 13 / 43（多指存储本身）；memory layer 7 / 18（Zep）；memory bank 10 / 11（多指条目集合，如 DyadMem、Memory-R1）；memory agent 2 / 13（MemoryAgentBench）。
- 建议：保留 `memory system`。存储本身可用 `memory store` / `memory bank`。

### 3.4 无记忆基线（我们混用 empty memory / closed-book / memoryless reader / no memory / without memory）

- 人工核查结果：
  - **核心 41 篇中只有 9 篇设了无记忆基线**，名称各不相同：
    - `no-memory None control`（MemGym）；`None Memory (NonMem)`（MemSim）；`No Memory`（DyadMem）。
    - `Zero-Shot Setting` / zero-shot baseline（MemoryAgentBench）；`Zero History`（SeCom）。
    - `W/O Memory`（RecursiveSum，保留当前会话）；"with and without memory"（MADial-Bench，仅人评）。
    - `Vanilla`（MemoryBench）；`W/o-MC+R`（PerLTQA，即不检索）。
  - 其余 32 篇没有这种基线，包括 LoCoMo、LongMemEval、Mem0、Zep、A-MEM、LightMem、MIRIX、Nemori、MemOS、Memory-R1。这本身是本文可以指出的空白。
  - ODQA 14 篇：`closed-book` 6 篇（Roberts et al. 命名；RAG、FiD、LongRAG、Lost in the Middle、PopQA 沿用）；另有 "baseline model without retrieval"（Retrieval meets LC）、"unassisted (vanilla)"（PopQA）、"prior response"（ClashEval）。
  - 近作 118 篇：
    - 用 No memory / no-memory 作基线名的约 13 篇（X024、X026、X027、X028、X029、X030、X032、X034、X035、X043、X044、X065，X087 叫 "None" arm）。
    - 用 `closed-book` 的 2 篇（X099、X101，都定义为"只看问题"）。
    - `empty memory` 只在 X059 中作为价值的参照状态，其余 6 篇指"记忆初始为空"。
    - `memoryless` 0 篇（全部 173 篇均为 0）。
- 判定：
  - `no memory` / `no-memory baseline`：记忆社区最常用，**有人用**，是事实上的标准。
  - `closed-book`：ODQA 的标准词，记忆论文少见；可作为概念祖先引用一次。
  - `empty memory`：**有人用**，但指状态而非基线名，作基线名会与"写入从空开始"混淆。
  - `memoryless reader`：**我们的发明**。
  - `without memory`：普通描述。
- 建议：全文统一用 **no-memory baseline**，操作性定义写成 "the reader sees only the question"（与 X030、X099 一致）；首次出现时括注 "(closed-book QA; Roberts et al., 2020)"。可以顺带指出 LoCoMo、LongMemEval 原文都没有报告这一基线。

### 3.5 全历史基线（供参考，非我们清单中的词）

- 核心 41 篇（人工）：
  - full-context 一族 6 篇：Mem0、MIRIX `Full-Context`、Nemori `Full Context`、Reproducing LightMem `Full-context`、ConvoMem、Naive RAG Is Stronger。
  - long-context 一族 5 篇：LongMemEval `LC`、LoCoMo、BEAM、MemoryAgentBench `Long-Context Agents`、PersonaMem。
  - full history 2 篇：SeCom `Full History`、MemStrata "full-history control"。
  - full conversation 2 篇：REALTALK、Zep `full-conversation baseline`。
  - FullMem / FullMemory 2 篇（MemSim、MemBench）；FullText（LightMem）；A-MEM 叫它 "LoCoMo"；EpBench 叫 in-context memory。
- 近作：full-context 52/118（44%），其中作标签 "Full-Context" 18 篇；full history 27；long-context（作基线）4。
- 建议：若需要，用 `full-context baseline`。

### 3.6 仅证据条件：gold evidence

- 判定：**有人用**，但条件本身的主流名称是 **oracle**。
  - oracle 作条件名：
    - 核心 5：LongMemEval "Oracle" / "oracle retrieval setting"；MemSim "Oracle Memory (OracleMem)"；UtilMem "oracle evidence"；Reproducing LightMem "Oracle-reference"；Naive RAG Is Stronger "source oracle"。
    - ODQA 2：Roberts "oracle context"；Lost in the Middle "oracle setting"。
    - 近作 13（如 X017、X021、X037 "oracle evidence"，X042、X072 "oracle retrieval"，X044 "oracle context"，X099 "oracle sessions"）。
    - **合计 20**。
  - gold/golden 作条件名：
    - 核心 4：DyadMem "Gold-Memory QA"、MSC "gold summary"、RecursiveSum "Gt. Memory"、MADial-Bench "golden memory"。后三者给的是摘要或记忆条目，不是原始证据会话。
    - 近作 1：X117 "gold-evidence condition"。
    - **合计 5**。
  - `gold evidence` 作为标注本身很常见：近作 36/118，如 "gold evidence turns" 用于算召回。`evidence sessions` 是 LongMemEval 的数据用词（核心 3，近作 16）。
- 建议：条件叫 **oracle**（"the oracle condition: the reader sees only the evidence sessions, as in LongMemEval's oracle setting"）；标注叫 `evidence sessions` 或 `gold evidence`。这样也与 Lost in the Middle 的 "closed-book and oracle settings" 成对。

### 3.7 compaction

- 判定：**有人用**，来源主要是 agent harness / 工业：
  - Anthropic Claude API 文档："Compaction replaces the older turns of a conversation with a summary"。页面原文，逐字摘自 platform.claude.com/docs/en/build-with-claude/compaction；该页还有 "Compact again" 一节，即对已压缩的摘要再压缩，正是我们的迭代设置。
  - MemGym："Trajectory compaction is triggered uniformly"。
  - 近作中作"用 LLM 摘要替换旧历史"义的约 6 篇：X018（转述 "a rate–distortion view of what compaction can retain"）、X027、X040（标题 "Compaction, decay and reinforcement…"）、X058、X059、X110。
  - 核心学术论文中仅 MemGym 1/41。
- 学术上同一操作更常叫：
  - summarization / summary：核心 41/41，近作 111/118。
  - recursive summarization：MemGPT "a recursive summary of messages that have been evicted"；RecursiveSum "recursively generate summaries"；核心 9 篇。
  - compression：LongMemEval "compressing sessions into summaries"；近作 78/118。
  - consolidation：Mem0、Nemori；Rethinking Memory 把它列为六种操作之一；近作 83/118。
  - condensation：Rethinking Memory。
- 建议：保留 `compaction`。它是 2026 年 agent 开发者的通用词，且准确指"LLM 改写并替换旧上下文"。首次出现时写 "compaction, i.e., recursive summarization (Packer et al.; Wang et al.)"，以挂上学术锚点。注意别与 MemGym 的 trajectory compaction 混淆（那里是 agent 轨迹）。

### 3.8 rolling summary

- 判定：**有人用**。
  - rolling summary：MemGym 基线 "rolling Summary"；Memory in the Age of AI Agents "the rolling summary technique"；近作 X027、X033、X058、X065；合计 2/41 + 4/118。
  - 同义的 running summary：LangMem 文档（UNVERIFIED 逐字）、X048、X058。
  - recursive summary：MemGPT、RecursiveSum，以及引用它们的 LongMemEval、MemoryAgentBench、SeCom、Zep 等；9/41 + 5/118。
  - 早期形态：LoCoMo 的会话摘要 "conditioned on the summary from a previous session"，Zep 的 "session summary baseline"，二者都没有专门名称。
- 建议：保留 `rolling summary`；首次括注 "(the recursive summary of MemGPT)"。

### 3.9 fact extraction

- 判定：**社区标准**。
  - fact/memory extraction 核心 11/41，近作 54/118。
  - LongMemEval："further applying summary/fact extraction"；MemGym 小节 "Fact extraction"；HaluMem 任务名 "memory extraction"。
  - Mem0 的流程是 extraction phase + update phase（ADD/UPDATE/DELETE/NOOP）。
- 建议：保留。若指 Mem0 式"抽取 + 四种更新操作"，可写 "fact extraction with Mem0-style ADD/UPDATE/DELETE/NOOP updates"。

### 3.10 raw retrieval

- 判定：**有人用，但变体多**：
  - `raw retrieval`：核心 2（Naive RAG Is Stronger、UtilMem），近作 6。
  - `Raw-RAG`：Naive RAG Is Stronger 的方法名，"naive RAG over raw history"；近作 7 篇写 raw RAG。
  - `raw-turn retrieval`：Reproducing LightMem 标题，配合 "retrieves directly from raw user turns"。
  - 最常见的是 `naive RAG`：核心 7（LightMem 的 NaiveRAG、MemGym、UtilMem、Nemori、MemoryBench 等），近作 15。
- 建议：用 **raw-turn retrieval**（含义最自明，也是一篇复现论文的标题用词），首次括注 "(Naive RAG; Raw-RAG)"。

### 3.11 abstention / declines / unanswerable questions

- abstention / abstain：**社区标准**。
  - 核心 11/41，近作 67/118（57%）。
  - LongMemEval 能力项 "Abstention (ABS)"；BEAM 能力项 Abstention；ConvoMem 类别 abstention；DyadMem 定义 over-abstention。
- unanswerable questions：**社区标准**，与 abstention 配对。
  - 核心 10/41，近作 27/118。
  - LongMemEval "abstaining on unanswerable questions"；LoCoMo "correctly identify them as unanswerable"。
- LoCoMo 的这类题**类别名是 adversarial**；Mem0、MIRIX、Memory-R1 都排除了它（"we exclude the adversarial subset"）。HaluMem 叫 Memory Boundary；EpBench 叫空答案题。
- declines：**不是术语**。"declines to answer" 只在核心 1 篇（Reproducing LightMem）和近作 3 篇中出现；其余 "decline" 都是"性能下降"义。
- "I don't know" 是答案字串：ConvoMem 接受 “I don’t know” 为正确；LongMemEval 也有。
- 建议：名词 `abstention`，动词 `abstain`；题目 `unanswerable questions`；描述 LoCoMo 时写 "adversarial (unanswerable) questions"。

### 3.12 history / session / user

- `session`：近作 117/118，核心 36/41，标准。
- `history`：近作 112/118 出现，可用。带限定词的标准说法：
  - `conversation history`：25/41，39/118。
  - `interaction history`：15/41，39/118。MemoryAgentBench、PersonaMem 用。
  - `dialogue history`：24/41，20/118。
  - `chat history`：7/41，14/118。LongMemEval 的主用词。
- `turn` 普遍。LongMemEval 另用 `round` 表示一次 user–assistant 往返（"round is the more optimal granularity"）。
- MemoryAgentBench 的输入单位是 `chunks`（被包成 user message）。
- `user`：LongMemEval、HaluMem、BEAM 是 user–assistant 对话，可用 user。**LoCoMo 不是**：两名虚拟人物对话，原文用 `speaker`（25 次，user 仅 2 次）；Mem0 在 LoCoMo 上也写 speakers。
- 建议：泛指时用 "history (sessions of turns)"；涉及 LoCoMo 时改说 speakers。

---

## 4. 其他值得借用的术语（概念 9）

- 指 LLM 的先验：
  - `prior knowledge`：Nemori App. B.2；MemoryAgentBench App. H.2 "prior knowledge encoded in the base LLM’s pre-training"；核心 7。
  - `parametric knowledge`：ClashEval；RAG 的 parametric memory；核心 11，ODQA 6。
  - ClashEval 的 **prior response / prior answer**：无上下文时模型的答案，与本文 "prior" 用法完全对应，可直接借用并引用。
- 记忆增益的名称：MemGym 的 **memory gap**，即 with-memory 与 no-memory 之差，"the memory gap rises to 0.85–0.95"。
- 先验泄漏：
  - MemGym 的 **parametric leakage**："not parametric leakage or distractor recall"。
  - MemGym 的 "answering from pretraining alone"："Without fictionalization, frontier models score 0.70–0.85 on MemGym-DR by answering from pretraining alone"（§3.4）。
  - 对策叫 **fictionalization**。用户提到的 "ground truth fictionalized memory benchmark" 就是它。
- 无据而对：
  - DyadMem 的 **Ungrounded-correct**："Ungrounded-correct (Ung.) is the fraction of positively scored answers unsupported [by the supplied memories]"。
  - DyadMem 的 grounded accuracy。
  - 与本文"答对来自先验"最接近的现成指标名。
- 证据依赖：UtilMem 的 **evidence-sensitivity filtering**（"evidence-sensitivity filtering via counterfactual degradation"），即只保留去掉证据后答案变差的题；MemGym 的 memory-only vs discoverable facts。
- 读写分离的固定方：fixed / frozen / same reader（X005、X012、X044、X059、MemStrata "same-reader"），对应本文"固定 reader、换 writer"的实验设计。

---

## 5. 顺带发现：与本文论点直接相关的已有工作（需走 novelty check，勿直接引用）

以下均为读到的原文；第二手转述的已标出。

1. **MemGym（2605.20833）§3.4**：未虚构化时前沿模型 "by answering from pretraining alone" 得 0.70–0.85，虚构化后 no-memory 跌到接近 0。这与本文"正确答案可来自先验"的论点高度重合，应作为相关工作正面引用并区分。
2. **DyadMem（2610.03020）**：Ungrounded-correct 指标，见 §4。
3. **MemoryAgentBench（2507.05257）App. H.2**：用 zero-shot 基线验证 TTL 题不能靠先验答对，但只在 TTL 任务上做了。
4. **Nemori（2508.03341）App. B.2**：指出 LoCoMo open-domain 题依赖模型先验（UNO 例子）。
5. 2026 近作：
   - X030（What Moves a LoCoMo Score?）："No memory" 作为下限。
   - X059（The Value of Memory in Language Agents）：相对 empty memory 的价值。
   - X044（What Is This Memory Useful For?）：frozen reader，有/无记忆对比。
   - X101（Auditing Long-Term Memory Evaluation）：closed-book reader。
   - X063（MemoryTax）：writer 的上限约束 reader。
6. 第二手转述，**UNVERIFIED**：
   - X027 提到 "Knowledge Objects audit"：cascading compaction 三轮后丢失 54% 的约束。
   - X018 转述 "Colaco and Lahjouji (2026) take a rate–distortion view of what compaction can retain"。
   - 二者都与"迭代压缩丢信息"直接相关，需找到原文核实。
