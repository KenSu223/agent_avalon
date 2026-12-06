# 补充实验的预先登记：第二 Reader（Track 2）与 LongMemEval 重评（Track 3）

写于 2026-12-06，**在任何 Llama 第二 reader 调用和任何 LongMemEval 系统调用之前提交**。操作步骤见 [EXTRA_EXPERIMENTS_RUNBOOK.md](EXTRA_EXPERIMENTS_RUNBOOK.md)。本文件固定要复现哪些论文结论、用什么估计量、怎样算"复现"，以及每种结果对论文的影响。分析在所有阶段跑完后只运行一次；之后的任何改动记为偏离，并同时报告改动前后两个版本。

论文结论的编号对应 `paper_v4`：§3.2 表 `tab:rescore`，§3.3 拒答，§3.4 不可答题，§3.6 阈值压缩，以及 Limitations 中 "Readers and priors" 一段。

---

## A. Track 2：第二 reader（Llama-3.3-70B）

### A.1 固定的选择
- **读题模型**：`meta.llama3-3-70b-instruct-v1:0`，T=0，max_tokens=120。
- **记忆内容**：`benchmark_audit/results_v2_packed/` 中保存的上下文，原样使用。它们由 Qwen3-235B 作为记忆模型生成；本实验只换读题模型，不重跑任何记忆系统。论文中要写明这一点。
- **Prompt**：`ANSWER_SYS`（π_A）、`ANSWER_SYS_F`（π_F）、`reask.FOLLOW`（π_F+R，`sample_idx=100`），逐字不变。
- **评判**：MemoryAgentBench 用 `substring_em`；LoCoMo 第 1–4 类用 `judge_rows`，第 5 类用 `rescore.judge` 的 abstention 版本，模型 `openai.gpt-oss-120b-1:0`，与主实验逐字一致。
- **拒答判定**：与主实验相同的规则。先在 Llama 回答上跑 `abstention_judge.py validate` 的同一抽样设计；κ < 0.80 时，全部回答改用 LLM 分类器（主实验 κ = 0.696，用的是 LLM 分类器）。
- **配置**：LoCoMo 12 个主系统 + `full_history`；RULER-QA1 和 QA2 各 11 个主系统 + 7 个 `@thr64k`。主分析和稳健性分析的系统集合与 `protocol_analysis.py`、`robustness_analysis.py` 完全相同。
- **分层与猜对率**：
  - 主分层 R_D5 = `D5_union_all`，与论文相同，方便逐系统对比。
  - 次分层 R_llama = Llama 自己的 6 次闭卷抽样都答错的题，设计与 Qwen 的 6 次相同：`closed_book_llama3-3-70b-instruct.jsonl` 中已有的 F0_T0，加上阶段 2-0 新跑的 F1_T0、F2_T0、F0_T1_s1–3。评测 prompt 抽样不参与分层，与主实验相同。
  - PCS 中的猜对率 g' 用 Llama 的 3 次评测 prompt 抽样（T=1）。
- **泄漏门槛 L0**（只用阶段 2-0 的结果判定，判定时还看不到任何系统结果）：Llama 在 T=0、强迫作答、空记忆下对 R_D5 题的正确率，按基准计算。某个基准上该值 > 0.05，则该基准的主分层改为 R_llama，R_D5 降为次分层。

### A.2 要复现的结论和判定规则
每条判为"复现"、"部分复现"或"未复现"。置信区间都与主实验相同：按簇自助法，B = 2000，seed 0。

| 编号 | 论文结论 | 估计量（Llama） | 复现 | 部分复现 |
|---|---|---|---|---|
| SR1 | QA1 上多数系统几乎答不出抗先验题（§3.2） | 集合 P = Qwen 下 CPA_F ≤ 0.05 的 QA1 主系统（从 `protocol_analysis.json` 读出，共 8 个）；数 P 中 Llama CPA_F ≤ 0.05 的个数 | ≥ 6/8 | 4–5/8 |
| SR2 | H1：强制作答提分随拒答率上升（§3.3） | 每个基准的 Spearman(acc_F − acc_A, abst_A)，主系统集合 | LoCoMo 和 QA1 的 95% CI 下界都 > 0 | 两者之一 |
| SR3 | H2：强制作答不能恢复按记忆的排名（§3.3） | QA1 上 Δτ_b = τ_b(acc_F, CPA_F) − τ_b(acc_A, CPA_A) | 95% CI 含 0 或整体 < 0 | — |
| SR4 | H7：不可答题奖励遗忘（§3.4） | LoCoMo 第 5 类：Spearman(第 5 类原始准确率, CPA_F) 和 Spearman(Youden's J, CPA_F) | 前者 CI 上界 < 0 且后者 CI 下界 > 0 | 两者之一 |
| SR5 | 完整历史与最好的记忆系统差距（§3.2；`robustness_analysis` R4） | LoCoMo 原生协议下 CPA_A(full_history) − max CPA_A(记忆系统)（Qwen：+0.166 [+0.134, +0.197]） | CI 下界 > 0 | 点估计 > 0 |
| SR6 | 阈值压缩提高记忆但虚高仍在（§3.6；`robustness_analysis` R1–R3，定义逐字沿用） | (a) R1：@thr64k 的 CPA 不低于逐块压缩版本的系统数（Qwen：QA1、QA2 都是 7/7）；(b) R2：虚高 = acc_A(可被先验答对) − acc_A(抗先验)，14 个系统 × 子集组合中 95% CI 不含 0 的个数（Qwen：13/14）；(c) R3：每个子集上 7 个逐块压缩 + 7 个 @thr64k 共 14 个配置的 H1（Qwen：QA1 0.836，QA2 0.877） | (a) QA1 ≥ 6/7，(b) ≥ 11/14，(c) 两个子集的 CI 下界都 > 0，三条都满足 | 满足一或两条 |
| SR7 | 跨 reader 一致性（新增，描述性门槛） | Qwen 与 Llama 系统级 CPA_F 的 Kendall τ_b；QA1 和 QA2 各用 18 个配置（主系统 + @thr64k），LoCoMo 用 13 个 | 每个基准的 CI 下界 > 0 | 部分基准 |

另外报告（描述性，不判定）：
- **SR8 长上下文对照**（解释 SR6、SR7 的前提）：在 bm25_ev 长上下文（平均长度与该子集的 @thr64k 上下文匹配）上，两个 reader 的 CPA_F 之差 Qwen − Llama。若某个子集上差 > 0.10，该子集上 @thr64k 和 raw_rag 的跨 reader 绝对数值比较标为"受读取能力限制"，论文只使用 reader 内部的比较（虚高是否存在、H1）。
- **SR9 PCS 能否跨 reader 比较**（回应盲审 A 对 M05）：每个配置的 PCS_F（两个 reader）、按各自 oracle 归一化的 CPA，以及两者最大绝对差。
- Track 0 的两项分析在 Llama 上重做：拒答转移分解（`abstention_transitions.py --res method/results_llama`）和 T=0 空记忆基线（`greedy_baseline.py`，用 Llama 的 `refsys_empty_F`）。

### A.3 对论文的影响（事先写定）
- SR1、SR2、SR4 都复现：Limitations 中 "benchmark rescoring uses a single reader" 一段删去，改为正文一句话加附录一张对照表。
- SR5、SR6 的结果分别写进 §3.2、§3.6 对应的附录段落，无论是否复现。
- 任一条未复现：正文在该结论处写明它依赖读题模型，并给出 Llama 的数值，不删除、不弱化该结论之外的其他结论。
- 某个阶段因预算未能运行：对应的 SR 记为"未检验"，Limitations 写明范围。

---

## B. Track 3：LongMemEval 系统重评（Qwen 读题）

### B.1 固定的选择
- **数据**：`longmemeval_s_cleaned.json`（不得用 oracle 文件替代）。复用闭卷审计的 ĝ 和 R_D5 之前，先核对这 120 题与审计所用 `longmemeval_oracle.json` 的 `question_id`、`question`、`answer`、`question_type`、`question_date` 一致；不一致的题从 ĝ 和分层中剔除并报告数量。剔除超过 5% 时停下报告 PI。
- **子集（seed 2026）**：
  1. 全部 30 道 `_abs` 不可答题。
  2. 6 个 `question_type` 各 15 道可答题：先在该类型内把非 `_abs` 题按 `question_id` 排序，按 R_D5 的"抗先验 / 可被先验答对"两层按比例分配 15 个名额（四舍五入，每层至少 3 个，题目不足时取全部），再用 `numpy.random.default_rng(2026)` 在每层内无放回抽取。
  3. 结果写入 `benchmark_audit/results_lme/lme_subset_ids.json`，与生成脚本一起在正式运行前提交。
- **系统（8 个）**：`raw_rag`、`mem0`、`llamaindex_facts_default`、`codex@thr64k`、`anthropic_api@thr64k`、`aider@thr64k`、`langchain_summary@thr64k`、`full_history`。每道题的 haystack 作为一个独立 episode，每个 session 读入一次（与 LoCoMo 相同），session 第一条消息前加 `[Date: ...]`。
- **协议**：π_A 用于全部 120 题；π_F 和 π_F+R 用于 90 道可答题。评判用 `get_anscheck_prompt(question_type, ...)`，`_abs` 题传 `abstention=True`，模型 `openai.gpt-oss-120b-1:0`。拒答判定规则同 A.1。

### B.2 要报告的结论和判定规则
| 编号 | 估计量 | 判定 |
|---|---|---|
| LB0 | 每个系统 π_F 和 π_F+R 下的拒答率 | 若 π_F+R 拒答率的系统中位数 > 0.20：LongMemEval 上的 CPA 和 PCS 只进附录，并标为"受强制作答不服从限制" |
| LB1 | 每个系统的虚高（可被先验答对题准确率 − CPA，强制作答） | 描述性，带 CI |
| LB2 | H1：8 个系统上的 Spearman(acc_F − acc_A, abst_A) | CI 下界 > 0 为复现；否则写"未显示（n = 8）" |
| LB3 | H7：30 道 `_abs` 题上 Spearman(不可答题原始准确率, CPA_F) 与 Spearman(Youden's J, CPA_F) | 两者 CI 都不含 0 且方向与 LoCoMo 相同为复现；只有点估计方向相同为"方向一致" |
| LB4 | CPA(full_history) − max CPA(记忆系统) | 描述性，带 CI |

### B.3 对论文的影响
LongMemEval 结果放在附录，作为第三个基准的复现；正文至多一句话。LB0 触发时，正文不引用 LongMemEval 的 CPA 或 PCS。
