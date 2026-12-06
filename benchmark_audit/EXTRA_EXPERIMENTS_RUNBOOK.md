# 补充实验运行手册：第二 Reader 跨模型重评 & LongMemEval 系统重评

写于 2026-12-03。本手册用于指导执行两项独立审稿人集中提出的基准重评补充实验（在 ubuntu 机器 `/home/ubuntu/agent_avalon/memory_prior/` 上执行）：
- **实验 A（对应审稿建议第 2 条，高性价比、强烈推荐）**：使用第二阅读器模型 **Llama-3.3-70B**（`meta.llama3-3-70b-instruct-v1:0`），直接复用 `benchmark_audit/results_v2_packed/` 中**已保存的记忆上下文**，在现有基准（MemoryAgentBench RULER-QA1/QA2、64k 阈值压缩变体、以及 LoCoMo）上重跑 $\pi_A$（原生协议）和 $\pi_F$（强迫作答协议），验证“拒答率混淆（H1）”“不可答题奖励遗忘（H7）”“先验膨胀与 CPA/PCS 行为”是否跨 reader 模型家族稳健成立。
- **实验 B（对应审稿建议第 3 条，预算允许时执行）**：将代表性记忆系统扩展到 **LongMemEval**（此前仅做了闭卷审计与参考系统测试，未对真实记忆系统重评），采用**分层子集 + `--dry-run` 严格预算门控**的方式，避免全量 500 题 × 12 系统击穿 Bedrock 预算上限。

---

## 给执行者的硬规则（人或 agent 都适用）

1. **严格按顺序执行，不跳步。** 每一步都有“通过条件”和“停止条件”；不通过就停下，记入文末“偏离记录”并报告 PI，不要自行绕过。
2. **禁止覆盖已有 Qwen 主实验产物**（`benchmark_audit/results/`、`benchmark_audit/results_v2_packed/`、`method/results/protocols_*.jsonl`、`method/results/protocol_analysis.*`）。所有新脚本和新输出文件必须带显式后缀（如 `_llama` 或 `_lme`）。
3. **禁止修改论文**（`paper_v2/`、`paper_scratch/`、`paper_v2_rev/` 等目录下任何文件）。本次只产出实验代码、原始结果、分析报告与成本记录；改论文是之后的单独一步。
4. **严格遵守项目预算与代理规则（`CLAUDE.md`）**：
   - 所有 Bedrock 调用必须经由 `infra/llm.py` 和本地预算代理 `http://127.0.0.1:8787/v1`；
   - **运行期间绝不重启代理**，不触碰代理凭证；
   - 任何预计花费超过 `$2` 的正式运行前，**必须先运行 `--dry-run` 打印预估费用**，并在正式跑完后记录实际花费到 `COST_LOG.md`；
   - 遇到 `BudgetExceeded` 或 HTTP 402 **立刻停止并报告**，不要重试；
   - 只 `git commit`，**不要 `git push`**。
5. **所有命令输出必须落盘到日志**（`benchmark_audit/logs_extra/`），后台任务不要用 `tail -f`，改用 `tail -n 20` 和 `pgrep` 轮询检查。

---

## 0. 环境与前置条件检查（两个实验共用）

在 ubuntu 机器 `/home/ubuntu/agent_avalon/memory_prior` 执行：

```bash
cd /home/ubuntu/agent_avalon/memory_prior
git status --short
git branch --show-current
curl -s 127.0.0.1:8787/v1/budget | tee benchmark_audit/logs_extra/budget_start.json
mkdir -p benchmark_audit/logs_extra benchmark_audit/results_llama method/results_llama
FW=/home/ubuntu/llm_infra/fw-env/bin/python
V1=/home/ubuntu/llm_infra/mem0v1-env/bin/python
$FW -c "import numpy, pandas; print('ok')"
ls -la cache/llm_cache.sqlite
ls benchmark_audit/results_v2_packed/*.contexts.json.gz | wc -l
```

**通过条件**：
- 代理有响应；记下当前剩余预算（`remaining_usd`）。
  - 仅跑 **实验 A-1（RULER-QA1/QA2 + 64k 阈值）**：剩余预算需 **≥ $10**（预计花费约 **$3–$5**）。
  - 跑 **实验 A-1 + A-2（含 LoCoMo 全量 12 系统）**：剩余预算需 **≥ $45**（预计总花费约 **$25–$35**）。
  - 跑 **实验 B（LongMemEval 分层子集）**：需在执行前按 Step B2 的 `--dry-run` 预估确认剩余预算充足（建议预算上限控制在 **$40–$60** 以内，若超标则按 Step B2 缩减系统数或题量）。
- `results_v2_packed/*.contexts.json.gz` 文件数应为 **49**（含 LoCoMo 13 个、MAB RULER-QA1 18 个、MAB RULER-QA2 18 个）。
- `benchmark_audit/results/closed_book_llama3-3-70b-instruct.jsonl` 存在（此前已跑完，可直接复用其中的闭卷 `forced` 抽样）。

---

# 实验 A：第二 Reader（Llama-3.3-70B）跨模型重评

## A0. 实验设计（核心思路）

- **为什么不需要重跑记忆系统**：`benchmark_audit/results_v2_packed/` 已经完整保存了每个系统在每个问题上返回给 reader 的上下文 `ctx`。要检验“换成另一个 reader 模型家族，拒答率混淆（H1）、不可答题奖励遗忘（H7）、以及 CPA/PCS 关系是否依然成立”，只需将 `ctx` 原样喂给 **Llama-3.3-70B**（`meta.llama3-3-70b-instruct-v1:0`），完全固定记忆输出、只切换 reader。
- **使用与主实验逐字一致的 Prompt 与 Judge**：
  - $\pi_A$（原生协议）：复用 `benchmark_audit/rescore.py` 的 `ANSWER_SYS`（`temperature=0.0, max_tokens=120`）。
  - $\pi_F$（强迫作答协议）：复用 `method/common.py` 的 `ANSWER_SYS_F`（`temperature=0.0, max_tokens=120`）。
  - 答案判分：MemoryAgentBench 用 `closed_book.substring_em`（本地免费）；LoCoMo 用 `method/common.py` 的 `judge_rows`（`openai.gpt-oss-120b-1:0`，`reasoning_effort="low"`），cat. 5 用 `lme_prompts.get_anscheck_prompt(..., abstention=True)`，与 `rescore.py` 逐字一致。
  - 拒答判定：复用 `method/property_tests.py` 的 `ABS` 正则 + `method/abstention_judge.py` 的 `PROMPT`（`openai.gpt-oss-120b-1:0`），先做 50/层抽样验证 $\kappa$，若 $\kappa < 0.80$ 再对全量跑 LLM 拒答分类器。
  - 闭卷先验 $g'_i$（用于计算 Llama 版本的 PCS 和单模型抗先验分层 $R_{\text{llama}}$）：用 `ANSWER_SYS_F.format(ctx="(nothing)")` 在 `T=1.0, sample_idx=1..3` 下为 Llama-3.3-70B 跑 3 次 `evalprompt` 抽样（与 `method/prior_draws.py --variant eval` 逻辑完全一致）。
- **分两阶段执行（先低成本跑通、再视预算扩 LoCoMo）**：
  - **Stage A-1（必跑，约 $3–$5）**：MemoryAgentBench RULER-QA1（11 个主系统 + 7 个 `@thr64k` 系统）+ RULER-QA2（11 个主系统 + 7 个 `@thr64k` 系统），每组仅 100 题且判分免费。
  - **Stage A-2（推荐，约 $25–$30）**：LoCoMo（12 个主系统 + `full_history`，每系统 1,986 题，含 cat. 1–4 可答题 1,540 道与 cat. 5 不可答题 446 道），用于跨 reader 复现 H1（拒答-增益相关性）和 H7（cat. 5 奖励遗忘 $\rho < 0$ vs. Youden's $J$ 转正）。

## A1. 解压已保存的记忆上下文

```bash
cd /home/ubuntu/agent_avalon/memory_prior/benchmark_audit
$FW pack_contexts.py unpack
ls results_v2/*.jsonl | wc -l
```

**通过条件**：`results_v2/*.jsonl` 数量为 **49**。

## A2. 编写 Llama 第二 Reader 专用脚本（不改原脚本）

新建 3 个独立脚本（不修改 `method/prior_draws.py`、`method/protocols.py`、`method/protocol_analysis.py`）：

### 1) `method/prior_draws_reader.py`
基于 `method/prior_draws.py` 改造，增加 `--model` 与 `--tag` 参数，支持任意 reader（默认 `meta.llama3-3-70b-instruct-v1:0`，tag `llama3-3-70b-instruct`）：
- 支持 `--variant eval`（跑 `E_T1_s1..3`，即 `ANSWER_SYS_F.format(ctx="(nothing)")`，`T=1.0`，`max_tokens=120`）；
- 支持 `--bench` 过滤（如 `--bench mab_ruler` 或 `--bench all`）；
- 支持 `--dry-run`（调用 `infra.llm.estimate_cost` 打印调用数与预估金额后退出）；
- 输出到 `method/results_llama/prior_draws_<tag>_evalprompt.jsonl`，字段与原版一致：`{id, bench, sub, model, draw, pred, correct}`。

### 2) `method/protocols_reader.py`
基于 `method/protocols.py` 改造，关键区别在于**原生协议 $\pi_A$ 也要用新 reader 重新作答**（原版直接拷贝了 Qwen 的 `pred_A`）：
- 参数：`--model meta.llama3-3-70b-instruct-v1:0 --tag llama --bench <mab_ruler|mab_ruler_qa2|locomo> --systems <s1> [<s2> ...] [--dry-run] [--workers 16]`
- 注意：Llama-3.3-70B 在 Bedrock 上此前在 Step 4 遇到过限流（HTTP 429），**`--workers` 默认设为 `16`（不要超过 24）**。
- 对每个 `(bench, system)` 读取 `benchmark_audit/results_v2/rescore_<bench>_<system>.jsonl`（QA2 读 `_qa2.jsonl`）：
  - **$\pi_A$（全量题目，含 LoCoMo cat. 5）**：用 `ANSWER_SYS.format(ctx=r["ctx"])` + `user: r["question"]`，`temperature=0.0, max_tokens=120` 调用 Llama；判分逻辑与 `rescore.py:judge()` 逐字一致（LoCoMo cat. 5 传 `abstention=True`）。
  - **$\pi_F$（仅可答题目）**：用 `ANSWER_SYS_F.format(ctx=r["ctx"])` + `user: r["question"]`，`temperature=0.0, max_tokens=120` 调用 Llama；判分逻辑与 `method/common.py:judge_rows()` 逐字一致。
  - **$\pi_{F+R}$（可选，默认开启或用 `--with-reask` 控制）**：对 `abst_F_regex == True` 的条目追加 `reask.FOLLOW`（`sample_idx=100`）并判分。
  - 每次写入前去除 `ctx` 字段以节省空间，输出到 `method/results_llama/protocols_<tag>_<bench>_<system>.jsonl`，字段结构与 `method/results/protocols_*.jsonl` 完全兼容：
    `id, system, bench, cluster, category, sub, answerable, question, gold, ctx_chars, pred_A, correct_A, abst_A_regex, pred_F, correct_F, abst_F_regex, pred_FR, correct_FR, abst_FR_regex`。
  - **断点续跑与容错**：由于 `infra/llm.py` 按请求哈希自动缓存，若某次运行中有少量条目因限流失败（`pred == ""` 或 `correct is None`），重新运行同一命令即可命中缓存并仅补跑缺失条目。

### 3) `method/analyse_second_reader.py`
复用 `method/pcme.py` 中的 `acc`、`cpr`、`pcs`、`spearman`、`kendall_tau_b`、`bootstrap_weights`、`holm`、`confirmed_reversals`，读取 `method/results_llama/protocols_llama_*.jsonl` 与 `prior_draws_llama3-3-70b-instruct_evalprompt.jsonl`，输出 `method/results_llama/second_reader_analysis.txt` 和 `.json`，必须同时报告两套抗先验分层下的结果：
1. **跨模型并集分层 $R_{\text{D5}}$**（与主文完全相同的 `D5_union_all`，方便直接与 Qwen3-235B 逐系统对比）；
2. **Llama 自身闭卷抗先验分层 $R_{\text{llama}}$**（仅在 `closed_book_llama3-3-70b-instruct.jsonl` 的 `forced` 抽样与 3 次 `evalprompt` 抽样均未答对的题目），检验分层依赖性。

必报核心统计量（与主文 Table 2 / Figure 2 / H1 / H7 一一对应）：
- 各系统 `acc_A`, `acc_F`, `CPA_A`, `CPA_F`, `abst_A`, `abst_F`, `PCS_F`（分别列出主系统组与 `@thr64k` 组）；
- **H1**：`Spearman(acc_F - acc_A, abst_A)` 及 95% bootstrap CI（2,000 次）和 p 值；
- **H2**：`tau_b(acc_A, CPA_A)` vs `tau_b(acc_F, CPA_F)` 及其差值 $\Delta\tau$ 的 95% CI；
- **弱记忆子集（$\text{CPA}_A \le 0.05$）**：原始分 `acc_A` 跨度及 `Spearman(abst_A, acc_A)`；
- **H7（完成 Stage A-2 后）**：LoCoMo cat. 5 上 `Spearman(cat5_raw_acc, CPA_A)`、`Spearman(CA, CPA_A)` 与 `Spearman(Youden_J, CPA_A)` 及其 95% CI；
- **跨 Reader 一致性**：Qwen3-235B 与 Llama-3.3-70B 在各基准上的系统级 `CPA_F`、`acc_A`、`abst_A` 的 Kendall $\tau_b$ 与 Spearman $\rho$。

## A3. 执行 Stage A-1（MemoryAgentBench RULER-QA1/QA2 + 64k 阈值，约 $3–$5）

```bash
cd /home/ubuntu/agent_avalon/memory_prior

# 1. 先跑 dry-run 核对费用
$FW method/prior_draws_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama3-3-70b-instruct --variant eval --bench mab_ruler --dry-run
$FW method/protocols_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama --bench mab_ruler \
  --systems raw_rag mem0 mem0_v1 llamaindex_facts_default langchain_summary neutral_roll codex openhands aider gemini_cli anthropic_api \
            codex@thr64k openhands@thr64k aider@thr64k gemini_cli@thr64k anthropic_api@thr64k langchain_summary@thr64k neutral_roll@thr64k \
  --dry-run
```

**通过条件**：Stage A-1（QA1 + QA2 全部 18×2=36 个系统配置 + `evalprompt` 抽样）总预估费用应 **≤ $8**。若明显偏高，先停下检查上下文长度与 token 估算。

正式运行（后台执行 + 写日志）：

```bash
nohup $FW method/prior_draws_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama3-3-70b-instruct --variant eval --bench mab_ruler \
  > benchmark_audit/logs_extra/llama_prior_mab.log 2>&1 &

# 等 prior_draws 跑完后（或并行，但控制总并发 <= 24）跑 QA1 和 QA2
nohup $FW method/protocols_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama --bench mab_ruler --workers 16 \
  --systems raw_rag mem0 mem0_v1 llamaindex_facts_default langchain_summary neutral_roll codex openhands aider gemini_cli anthropic_api \
            codex@thr64k openhands@thr64k aider@thr64k gemini_cli@thr64k anthropic_api@thr64k langchain_summary@thr64k neutral_roll@thr64k \
  > benchmark_audit/logs_extra/llama_mab_qa1.log 2>&1 &

nohup $FW method/protocols_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama --bench mab_ruler_qa2 --workers 16 \
  --systems raw_rag mem0 mem0_v1 llamaindex_facts_default langchain_summary neutral_roll codex openhands aider gemini_cli anthropic_api \
            codex@thr64k openhands@thr64k aider@thr64k gemini_cli@thr64k anthropic_api@thr64k langchain_summary@thr64k neutral_roll@thr64k \
  > benchmark_audit/logs_extra/llama_mab_qa2.log 2>&1 &
```

**通过条件**：
- 36 个输出文件全部生成，每个文件恰有 **100 行**，且 `unjudged == 0`、空预测（`pred_A == ""` 或 `pred_F == ""`）为 0；
- 若有少量限流失败，重跑一次补齐；
- 跑一次拒答分类器验证（基于 `method/abstention_judge.py` 逻辑，输出到 `method/results_llama/abstention_validation_llama.json`），若 $\kappa < 0.80$ 则跑全量 LLM 拒答分类（对 QA1/QA2 约 7,200 条回答，去重后成本 < $1）。

## A4. 执行 Stage A-2（LoCoMo 12 系统 + full_history，约 $25–$30）

先检查当前剩余预算，再运行 `--dry-run`：

```bash
curl -s 127.0.0.1:8787/v1/budget
$FW method/prior_draws_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama3-3-70b-instruct --variant eval --bench locomo --dry-run
$FW method/protocols_reader.py --model meta.llama3-3-70b-instruct-v1:0 --tag llama --bench locomo \
  --systems raw_rag mem0 mem0_v1 langmem llamaindex_facts_default langchain_summary neutral_roll codex openhands aider gemini_cli anthropic_api full_history \
  --dry-run
```

- **成本优化选项（若预算偏紧）**：LoCoMo 共 10 段对话（`locomo_c0..c9`，1,986 题）。若剩余预算紧张（例如 `< $40`），可在 `protocols_reader.py` 加 `--episodes locomo_c0 locomo_c1 locomo_c2 locomo_c3 locomo_c4`（前 5 段对话，约 1,000 题，成本减半至 ~$14），并在分析报告中明确标注“5/10 conversations subset”；若预算充足则跑全量 10 段对话。
- **通过条件**：13 个 LoCoMo 输出文件全部生成（全量每文件 1,986 行，含 1,540 可答 + 446 不可答），`unjudged == 0`。

## A5. 运行分析与验收

```bash
$FW method/analyse_second_reader.py 2>&1 | tee benchmark_audit/logs_extra/second_reader_analysis.log
curl -s 127.0.0.1:8787/v1/budget | tee benchmark_audit/logs_extra/budget_after_A.json
```

**验收标准**：`method/results_llama/second_reader_analysis.txt` 和 `.json` 成功生成，清晰回答：
1. Llama-3.3-70B 上 H1（拒答率预测强迫增益）的 $\rho$ 及 95% CI 是否显著为正；
2. 64k 阈值下与 1k 词高频压缩下的 CPA 变化是否在 Llama 上一致复现；
3. LoCoMo cat. 5 在 Llama 上是否同样呈现“原始分与 CPA 负相关、Youden's $J$ 转正”；
4. 跨 reader（Qwen vs. Llama）的系统排名一致性 $\tau_b$。

---

# 实验 B：LongMemEval 真实记忆系统重评（预算门控版）

## B0. 为什么要做分层子集而不是全量 500 题？

- **数据结构差异**：LoCoMo 只有 10 段长对话（共享 1,986 题），RULER-QA1 只有 1 篇长文档（共享 100 题）；但 **LongMemEval 的 500 道题每一题都有自己独立的多会话历史**。
  - `longmemeval_oracle.json` 每题只包含 1–5 个含答案的 oracle session（不含干扰会话，无法测试记忆系统的检索/压缩取舍能力）。
  - 真正用于评测记忆系统的是 **`longmemeval_s_cleaned.json`**（每题约 40 个 session、约 115k tokens，共 ~20,000 个 session）。
- **算力与预算现实**：如果让 12 个系统全量跑 500 题 × 40 sessions = 20,000 次 ingest × 12 系统 = 24 万次 LLM 调用，花费将远超项目 $500 预算。因此必须采用**预先登记的分层抽样 + 代表性系统组合**，把预算严格控制在 **$30–$60** 以内。

## B1. 确认并准备 LongMemEval-S 数据集

在 ubuntu 机器上检查 `benchmark_audit/data/` 是否已有 `longmemeval_s_cleaned.json`（注意：数据目录可能只在 ubuntu 机器本地，未同步到 iCloud）：

```bash
ls -lh /home/ubuntu/agent_avalon/memory_prior/benchmark_audit/data/longmemeval*
```

- 如果**没有** `longmemeval_s_cleaned.json`，从官方 HuggingFace 仓库 `xiaowu0162/longmemeval-cleaned` 下载 `longmemeval_s_cleaned.json` 到 `benchmark_audit/data/`（**切勿用 `longmemeval_oracle.json` 冒充完整历史**）：
  ```bash
  $FW -c "
  from huggingface_hub import hf_hub_download
  p = hf_hub_download('xiaowu0162/longmemeval-cleaned', 'longmemeval_s_cleaned.json', repo_type='dataset', local_dir='benchmark_audit/data')
  print('downloaded:', p)
  "
  ```
- **通过条件**：`benchmark_audit/data/longmemeval_s_cleaned.json` 存在，加载后共 500 条，包含 `question_id`、`question_type`、`question_date`、`question`、`answer`、`haystack_sessions`、`haystack_dates`、`answer_session_ids`。

## B2. 固定分层抽样方案与代表性系统集合（先锁定再运行）

新建 `benchmark_audit/rescore_lme.py`（不改动 `rescore.py`），严格执行以下抽样与配置：

1. **固定随机种子分层抽样（`seed=2026`）**：
   - 将 500 题按 `question_type`（6 类：`single-session-user`、`single-session-assistant`、`single-session-preference`、`multi-session`、`temporal-reasoning`、`knowledge-update`）及 `abstention`（`question_id.endswith("_abs")`，共 30 题）分层；
   - **默认子集（120 题）**：
     - 全部 **30 道不可答题（`_abs`）**（用于检验 LongMemEval 上是否同样出现类似 LoCoMo cat. 5 的“不可答题奖励遗忘”现象）；
     - 6 个可答类别各分层抽取 **15 题 = 90 道可答题**（在每个类别内尽量按 Qwen 闭卷先验标签 `prior_answerable` / `prior_resistant` 保持原比例分层，确保抗先验层有足够样本）。
   - 将抽出的 120 个 `question_id` 固化保存到 `benchmark_audit/results_lme/lme_subset_ids.json`，所有系统共享完全相同的 120 题。
2. **代表性系统集合（8 个核心系统，覆盖全部架构范式）**：
   - 检索基线：`raw_rag`
   - 事实/图谱提取库：`mem0`（v2.2.1）、`llamaindex_facts_default`
   - 滚动/产品级压缩（**强制使用 64k token 阈值触发 `@thr64k`**，贴近真实部署，避免 40 个 session 每轮压缩 40 次的极端失真与高成本）：`codex@thr64k`、`anthropic_api@thr64k`、`aider@thr64k`、`langchain_summary@thr64k`
   - 上限对照：`full_history`（直接把全部 haystack sessions 喂给 Qwen3-235B，在 115k 上下文内可完整容纳）
   - *(注：若 `--dry-run` 预估总价 ≤ $35，可进一步补入 `openhands@thr64k`、`gemini_cli@thr64k`、`neutral_roll@thr64k` 与 `mem0_v1` 对齐 11–12 系统；若总价 > $60，先将可答题缩减至每类 10 题 = 60 可答 + 30 不可答 = 90 题，并向 PI 确认后再启动。)*
3. **Ingest 与答题格式（与 `closed_book.py` / `rescore.py` 逐字对齐）**：
   - 每个 session 的每条 turn 保留 `role`（`user` / `assistant`），在该 session 第一条消息前加上 `[Date: {haystack_dates[i]}]\n`；
   - 答题时 user message 为 `f"Current Date: {x['question_date']}\nQuestion: {x['question']}"`（与 `closed_book.py:load_lme()` 一致）；
   - 同时跑 **$\pi_A$**（`ANSWER_SYS`）和 **$\pi_F$**（`ANSWER_SYS_F`，仅可答题），并保存完整上下文（打包到 `benchmark_audit/results_lme_packed/`）；
   - 判分严格使用 `benchmark_audit/official/lme_prompts.py:get_anscheck_prompt(qtype, question, gold, pred, abstention=...)` 和 `openai.gpt-oss-120b-1:0`（`reasoning_effort="low"`）。

## B3. Smoke Test 与 `--dry-run` 预算门控（必须先跑）

```bash
cd /home/ubuntu/agent_avalon/memory_prior

# 1. 生成固定 120 题子集并估算 8 个系统的总费用（不发 API 请求）
$FW benchmark_audit/rescore_lme.py --make-subset --seed 2026 --n-per-type 15 --include-all-abs
$FW benchmark_audit/rescore_lme.py --systems raw_rag mem0 llamaindex_facts_default codex@thr64k anthropic_api@thr64k aider@thr64k langchain_summary@thr64k full_history --dry-run \
  2>&1 | tee benchmark_audit/logs_extra/lme_dryrun.log

# 2. 跑 2 题 smoke test 验证格式、session 日期、判分与缓存无误
$FW benchmark_audit/rescore_lme.py --systems raw_rag codex@thr64k --limit 2 \
  2>&1 | tee benchmark_audit/logs_extra/lme_smoke.log
```

**停止条件**：
- 若 `--dry-run` 预估花费 **> $60** 或超过剩余预算的 70%，**停下报告 PI**，按比例缩减 `--n-per-type`（如降至 10）或精简系统列表后再跑；
- 若 2 题 smoke test 出现上下文超长报错、空回复或判分异常，先修复再跑正式批量。

## B4. 正式运行 LongMemEval 重评与分析

```bash
nohup $FW benchmark_audit/rescore_lme.py \
  --systems raw_rag mem0 llamaindex_facts_default codex@thr64k anthropic_api@thr64k aider@thr64k langchain_summary@thr64k full_history \
  --workers 8 \
  > benchmark_audit/logs_extra/lme_run1.log 2>&1 &
```

- 跑完后检查每个系统输出文件 `benchmark_audit/results_lme/rescore_lme_<system>.jsonl` 的行数是否等于 `len(lme_subset_ids)` 且 `unjudged == 0`；若有少量失败则重跑同一命令利用缓存补齐。
- 复用 `method/abstention_judge.py` 逻辑对 LongMemEval 回答做拒答标注，并编写 `method/analyse_lme.py` 计算：
  - 每个系统的 `acc_A`, `acc_F`, `CPA_A`, `CPA_F`, `PCS_F`, `abst_A`, `abst_F`（使用已有的 `method/results/prior_draws_qwen3-235b-a22b-2507_evalprompt.jsonl` 中 LongMemEval 的 $g'_i$ 和 `D5_union_all` 分层，无需重跑闭卷）；
  - **H1**（`Spearman(acc_F - acc_A, abst_A)` 及 95% CI）；
  - **H7（30 道 `_abs` 不可答题）**：`abs_raw_acc`、`CA`、`FA`、`Youden_J` 与 `CPA_A` 的 Spearman 相关系数；
  - 将结果输出到 `method/results_lme/lme_analysis.txt` 和 `.json`。

---

## 记录、核对与提交（两个实验完成后执行）

1. 记录最终预算并核对实际花费：
   ```bash
   curl -s 127.0.0.1:8787/v1/budget | tee benchmark_audit/logs_extra/budget_end.json
   ```
2. 更新以下项目记录文件（**不改论文**）：
   - `COST_LOG.md`：分别追加实验 A（Llama 第二 reader）和实验 B（LongMemEval 重评）的预估与实际花费行；
   - `PLAN.md`：在“完成日志”追加完成记录与结果文件路径；
   - `STATUS.md`：更新累计 Bedrock 花费；
   - 在 `framework_study/FINDINGS_AND_DIRECTION.md` 末尾新增一节汇总实验 A、B 的核心数字，标注哪些结论稳健复现、哪些存在差异。
3. 打包新建的上下文（避免把几十 MB 原始 `ctx` 进 git），然后提交（**不要 push**）：
   ```bash
   git add method/prior_draws_reader.py method/protocols_reader.py method/analyse_second_reader.py \
           method/results_llama/ benchmark_audit/rescore_lme.py method/analyse_lme.py \
           method/results_lme/ benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md \
           COST_LOG.md PLAN.md STATUS.md framework_study/FINDINGS_AND_DIRECTION.md
   git status --short
   git commit -m "Extra benchmark checks: Llama-3.3-70B second reader + LongMemEval rescoring"
   ```

## 停止条件汇总

| 时机 | 停止条件 |
|---|---|
| Step 0 | 预算代理无响应，或剩余预算低于对应阶段最低要求（A-1: $10 / A-1+A-2: $45） |
| Step A1 | `results_v2/*.jsonl` 解压数量不等于 49 |
| Step A3/A4 | `--dry-run` 预估明显超出本手册范围，或运行中出现 `BudgetExceeded` / HTTP 402 |
| Step B1 | 无法获取 `longmemeval_s_cleaned.json`（禁止用 `longmemeval_oracle.json` 替代） |
| Step B3 | LongMemEval `--dry-run` 预估花费 > $60，或 2 题 smoke test 出现上下文/判分异常 |

## 偏离记录
（执行时填写：日期、步骤、现象、处理方式。没有偏离就写"无"。）
