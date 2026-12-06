# 补充实验运行手册：第二 Reader 跨模型重评 & LongMemEval 系统重评

写于 2026-12-03，**2026-12-06 修订 v2**：
- 实验 A 改为全量，并按实际保存的上下文长度重算费用：约 $273，原估计 $28–35 低估了约 8 倍。
- 实验 A 按信息量分阶段，每个阶段前查余额；加入零成本的一致性检查（S0）、Llama 参照系统和长上下文对照。
- 实验 B 补了数据一致性核对、π_F+R 追问、按试跑实测外推费用，以及漏掉的提交文件。
- 要复现哪些结论、怎么判定，以预先登记 [EXTRA_PREREG.md](EXTRA_PREREG.md) 为准；两者冲突时以预先登记为准，并记进文末的偏离记录。

在 ubuntu 机器 `/home/ubuntu/agent_avalon/memory_prior/` 上执行：
- **实验 A（Track 2）**：第二阅读器 Llama-3.3-70B（`meta.llama3-3-70b-instruct-v1:0`）读取 `benchmark_audit/results_v2_packed/` 中已保存的全部 49 组记忆上下文，重跑 π_A、π_F、π_F+R，检验论文 §3.2–§3.6 的基准重评结论是否跨 reader 成立。
- **实验 B（Track 3）**：在 LongMemEval-S 的 120 题分层子集上，让 8 个代表性记忆系统真正读入历史并重评（Qwen 读题）。

---

## 给执行者的硬规则（人或 agent 都适用）

1. **严格按顺序执行，不跳步。**每一步都有"通过条件"和"停止条件"；不通过就停下，记入文末"偏离记录"并报告 PI，不要自行绕过。
2. **禁止覆盖已有 Qwen 主实验产物**（`benchmark_audit/results/`、`benchmark_audit/results_v2_packed/`、`method/results/` 下已有的所有文件）。新脚本和新输出一律放在新文件里：`method/results_llama/`、`benchmark_audit/results_lme/`、`method/results_lme/`；长上下文对照中 Qwen 的新结果也写进 `method/results_llama/`，文件名带 `_qwen`。
3. **禁止修改论文**（任何 `paper*` 目录）。
4. **预算与代理**（`CLAUDE.md`）：
   - 所有 Bedrock 调用只经由 `infra/llm.py` 和 `http://127.0.0.1:8787/v1`；**运行期间绝不重启代理**，不碰凭证。
   - 任何预计 > $2 的运行，先 `--dry-run` 打印调用数和预估金额，再正式运行；正式跑完把实际花费记进 `COST_LOG.md`。
   - 遇到 `BudgetExceeded` 或 HTTP 402 立刻停止并报告，不要重试。
   - 只在本地 `git commit`，**不要推送到任何远程**。
5. **并发**：上下文短的阶段 `--workers 16`；上下文 ≥ 20k token 的配置（raw_rag、全部 `@thr64k`、`full_history`、长上下文对照）`--workers 6`，否则会撞上 Bedrock 的每分钟 token 限额。**同一时间只运行一个付费进程。**
6. **日志**：全部输出落盘到 `benchmark_audit/logs_extra/`；后台任务用 `nohup`，轮询用 `tail -n 20` 和 `pgrep`，不要用 `tail -f`。
7. 失败的调用（429 等）不写入结果；用同一条命令重跑，会命中缓存并只补缺的行，直到 dry-run 显示 `0 calls`。补了 3 次仍有缺行，记下缺行数，继续往下，在结果里如实报告。

---

## 0. 环境与前置条件检查（两个实验共用）

```bash
cd /home/ubuntu/agent_avalon/memory_prior
mkdir -p benchmark_audit/logs_extra method/results_llama benchmark_audit/results_lme method/results_lme
git status --short
git branch --show-current
curl -s 127.0.0.1:8787/v1/budget | tee benchmark_audit/logs_extra/budget_start.json
FW=/home/ubuntu/llm_infra/fw-env/bin/python
$FW -c "import numpy, pandas; print('ok')"
ls -la cache/llm_cache.sqlite
ls benchmark_audit/results_v2_packed/*.contexts.json.gz | wc -l          # 应为 49
ls benchmark_audit/results/closed_book_llama3-3-70b-instruct.jsonl
git log --oneline -- benchmark_audit/EXTRA_PREREG.md | tail -1            # 预先登记已提交
```

**通过条件**：
- 代理有响应。记下 `remaining_usd`：开始实验 A 时需 **≥ $290**（实验 A 约 $273 + 预留 $15）；还要跑实验 B 则需 **≥ $350**。不够就停下报告 PI，不要自行缩减。
- 压缩上下文文件为 **49** 个：LoCoMo 13 个，RULER-QA1 18 个，RULER-QA2 18 个。
- `closed_book_llama3-3-70b-instruct.jsonl` 存在。
- `EXTRA_PREREG.md` 已提交，且 `method/results_llama/`、`benchmark_audit/results_lme/` 下还没有任何结果文件。

---

# 实验 A：第二 Reader（Llama-3.3-70B）跨模型重评

## A0. 设计与费用

- **只换读题模型**：记忆内容固定为 Qwen3-235B 当年生成并保存的上下文，所以 Llama 读到的和 Qwen 逐字相同；π_A 也要用 Llama 重新作答（原版 `protocols.py` 直接拷贝了 Qwen 的 `pred_A`）。
- **Prompt、评判、拒答判定、分层**：全部见 `EXTRA_PREREG.md` §A.1。
- **为什么要全量**：
  - QA1 主系统中有 8/11 个 CPA ≤ 0.05，任何 reader 读空记忆都会得到约 0，这些系统上的复现几乎是必然的。
  - 真正能检验"CPA/PCS 是否依赖 reader"的，是部分送达的配置：`@thr64k`（Qwen CPA 0.28–0.37）、raw_rag、Mem0（只追加），以及完全送达的 `full_history`。
  - 论文 §3.6（阈值压缩）和 §3.2（完整历史差距）也只能由这些配置复现。

**费用表**（Llama 输入 $0.72/M；按已保存上下文的字符数 / 4 + 250 token 估算）：

| 阶段 | 内容 | 估计 | dry-run 门槛 |
|---|---|---:|---:|
| 2-0 | Llama 闭卷抽样（F1_T0、F2_T0、F0_T1×3，用于 R_llama）+ 评测 prompt 抽样（E_T1×3，用于 g'）+ Llama 参照系统 empty / oracle / bm25_ev / bm25_noev，只覆盖 LoCoMo 第 1–4 类和 RULER-QA1/QA2 | ~$8 | ≤ $12 |
| 2-1 | 核心：QA1、QA2 各 11 个主系统 + LoCoMo 12 个主系统（含 langmem）；π_A、π_F、π_F+R、LoCoMo 评判 | ~$80 | ≤ $95 |
| 2-2 | 阈值压缩：QA1、QA2 各 7 个 `@thr64k`（上下文 25k–64k token） | ~$99 | ≤ $115 |
| 2-3 | LoCoMo `full_history`（平均 27.7k token） | ~$72 | ≤ $85 |
| 2-4 | 长上下文对照：bm25_ev，长度与该子集 `@thr64k` 的平均上下文匹配，QA1 + QA2 共 200 题，Llama 和 Qwen 各跑 π_F 和 π_F+R | ~$9 | ≤ $13 |
| 2-5 | Llama 回答的拒答验证与（如需要）LLM 拒答分类，按 (问题, 回答) 去重 | ~$5 | ≤ $8 |
| | **合计** | **~$273** | |

**每个付费阶段开始前的余额门槛**：
- `remaining_usd` ≥ 本阶段 dry-run 估计 + 之后各阶段的估计 + $15 预留 + 实验 B 的 $60（如果还要跑 B）。
- 不满足就停下报告 PI，由 PI 决定是否放弃后面的阶段或实验 B。

## A1. 解压已保存的记忆上下文

```bash
cd /home/ubuntu/agent_avalon/memory_prior/benchmark_audit
$FW pack_contexts.py unpack
ls results_v2/*.jsonl | wc -l          # 应为 49
$FW pack_contexts.py verify            # 应打印 round-trip mismatches: 0
```

**通过条件**：49 个文件，`verify` 打印 `round-trip mismatches: 0`。

## A2. 新建脚本（不改原脚本）

全部脚本都有 `--model`、`--tag`、`--dry-run`、`--check-cache`、`--workers` 参数。`--check-cache` 是离线模式：只重建请求、到缓存里查，不发请求。

1. **`method/prior_draws_reader.py`**：基于 `method/prior_draws.py`。
   - 加 `--bench locomo mab_ruler`，只取 LoCoMo 第 1–4 类和 RULER-QA1/QA2 的可答题。
   - `--variant default` 跑 F1_T0、F2_T0、F0_T1_s1–3；`--variant eval` 跑 E_T1_s1–3。
   - 请求构造与原脚本逐字相同，只换 `model`。
   - 输出 `method/results_llama/prior_draws_<tag>.jsonl` 和 `..._evalprompt.jsonl`，字段与原版一致。
2. **`method/reference_systems_reader.py`**：从 `method/reference_systems.py` 导入 `build`、`select`、`BM25` 等，不改原脚本。
   - 加 `--bench`、`--only qa1|qa2`（只取一个 RULER 文档）、`--k-mab`（默认 3，即原设计；阶段 2-4 用长上下文值）。
   - 先跑 π_F，再对 π_F 中按 ABS 正则判为拒答的回答跑 π_F+R，与 `refsys_*_Freask.jsonl` 的做法相同。
   - 输出 `method/results_llama/refsys_<system>[_k<k>]_<tag>_{F,Freask}.jsonl`。
3. **`method/protocols_reader.py`**：基于 `method/protocols.py`。
   - 参数 `--bench <locomo|mab_ruler|mab_ruler_qa2> --systems ...`。
   - π_A 对全部题用 `ANSWER_SYS` 重新作答，请求与 `rescore.run_episode` 中的那次调用逐字相同（`temperature=0.0, max_tokens=120`）。判分与 `rescore.judge` 逐字相同：LoCoMo 第 5 类用 abstention 版本，MemoryAgentBench 用 `substring_em`。
   - π_F 和 π_F+R 与 `protocols.py` 逐字相同，只换 `model`。
   - 输出 `method/results_llama/protocols_<tag>_<bench>_<system>.jsonl`，去掉 `ctx`，字段与 `method/results/protocols_*.jsonl` 完全兼容。
4. **`method/analyse_second_reader.py`**：
   - 不重写统计。用参数指定结果目录、先验抽样文件、拒答分类文件和 oracle 文件，然后调用 `protocol_analysis.py` 的 `analyse`、`h7` 和 `robustness_analysis.py` 中的同名计算。必要时在内存中替换这些模块的路径常量，不改源文件。
   - 输出 `method/results_llama/second_reader_analysis.{txt,json}`，按 `EXTRA_PREREG.md` §A.2 逐条给出 SR1–SR9 的数值和判定。
   - 另外调用 Track 0 的 `abstention_transitions.py --res method/results_llama` 和 `greedy_baseline.py`（Llama 的 `refsys_empty`）。

## A2.5 S0：一致性检查（免费，必须通过才能花钱）

用新脚本以 **Qwen** 重建当年的请求。若缓存全部命中、答案逐字复现，就说明新脚本构造的请求与主实验完全相同，换成 Llama 后唯一的差别就是读题模型。

```bash
cd /home/ubuntu/agent_avalon/memory_prior
Q=qwen.qwen3-235b-a22b-2507-v1:0
$FW method/protocols_reader.py --model $Q --tag qwencheck --check-cache --bench mab_ruler \
  --systems raw_rag mem0 mem0_v1 llamaindex_facts_default langchain_summary neutral_roll codex openhands aider gemini_cli anthropic_api \
            codex@thr64k openhands@thr64k aider@thr64k gemini_cli@thr64k anthropic_api@thr64k langchain_summary@thr64k neutral_roll@thr64k \
  2>&1 | tee benchmark_audit/logs_extra/s0_mab_qa1.log
# 同样对 --bench mab_ruler_qa2（同一 18 个系统）和 --bench locomo（12 个主系统 + full_history）各跑一次
$FW method/prior_draws_reader.py --model $Q --tag qwencheck --check-cache --variant eval --bench locomo mab_ruler
$FW method/reference_systems_reader.py --model $Q --tag qwencheck --check-cache --bench locomo mab_ruler --systems empty oracle bm25_ev bm25_noev
$FW method/analyse_second_reader.py --reader qwen 2>&1 | tee benchmark_audit/logs_extra/s0_analysis.log
```

**通过条件**：
- 49 个配置中，每个配置的 π_A、π_F、π_F+R 请求，以及 LoCoMo 的评判请求，缓存命中率 ≥ 0.99，且答案和判分复现率 ≥ 0.99。
- 先验抽样和参照系统同样 ≥ 0.99。
- 用 Qwen 输入运行时，`analyse_second_reader.py` 复现 `method/results/protocol_analysis.json` 和 `robustness_analysis.json` 中的关键数值，差 < 0.001：
  - 各系统的 acc、CPA、abst、PCS；
  - H1 的 ρ 和置信区间（LoCoMo 0.750，QA1 0.909，QA2 0.934）；
  - H2 的 Δτ、H7，以及 R1–R4。

**不通过就停下**，把输出贴进偏离记录，报告 PI。

## A3. 阶段 2-0：Llama 闭卷抽样与参照系统（约 $8）

```bash
L=meta.llama3-3-70b-instruct-v1:0
curl -s 127.0.0.1:8787/v1/budget
$FW method/prior_draws_reader.py --model $L --tag llama3-3-70b-instruct --variant default --bench locomo mab_ruler --dry-run
$FW method/prior_draws_reader.py --model $L --tag llama3-3-70b-instruct --variant eval --bench locomo mab_ruler --dry-run
$FW method/reference_systems_reader.py --model $L --tag llama --bench locomo mab_ruler --systems empty oracle bm25_ev bm25_noev --dry-run
```

三个 dry-run 合计 ≤ $12 后，依次用 `nohup ... --workers 16 > benchmark_audit/logs_extra/llama_s20_<名字>.log 2>&1 &` 正式运行，一个跑完再跑下一个。

**通过条件**：
- 每个输出文件的行数等于可答题数 × 抽样次数，`unjudged == 0`。
- 计算泄漏门槛 L0（`EXTRA_PREREG.md` §A.1：Llama 空记忆 T=0 在 R_D5 上的正确率，按基准）。把数值和据此确定的主分层写进文末的"阶段记录"。**此时不看任何系统结果。**

## A4. 阶段 2-1：核心配置（约 $80）

```bash
curl -s 127.0.0.1:8787/v1/budget
MAIN="raw_rag mem0 mem0_v1 llamaindex_facts_default langchain_summary neutral_roll codex openhands aider gemini_cli anthropic_api"
$FW method/protocols_reader.py --model $L --tag llama --bench mab_ruler     --systems $MAIN --dry-run
$FW method/protocols_reader.py --model $L --tag llama --bench mab_ruler_qa2 --systems $MAIN --dry-run
$FW method/protocols_reader.py --model $L --tag llama --bench locomo        --systems $MAIN langmem --dry-run
```

三个 dry-run 合计 ≤ $95，且余额满足 A0 的门槛后，逐个正式运行：
- raw_rag 单独一条命令，用 `--workers 6`；
- 其余系统用 `--workers 16`。

**通过条件**：
- QA1、QA2 各 11 个文件，每个 100 行；LoCoMo 12 个文件，每个 1,986 行（1,540 可答 + 446 不可答）。
- `unjudged == 0`，空预测为 0。

## A5. 阶段 2-2：阈值压缩配置（约 $99）

```bash
curl -s 127.0.0.1:8787/v1/budget
THR="codex@thr64k openhands@thr64k aider@thr64k gemini_cli@thr64k anthropic_api@thr64k langchain_summary@thr64k neutral_roll@thr64k"
$FW method/protocols_reader.py --model $L --tag llama --bench mab_ruler     --systems $THR --dry-run
$FW method/protocols_reader.py --model $L --tag llama --bench mab_ruler_qa2 --systems $THR --dry-run
```

两个 dry-run 合计 ≤ $115、余额满足门槛后，用 `--workers 6` 逐个子集正式运行。

**通过条件**：14 个文件，每个 100 行，`unjudged == 0`。

## A6. 阶段 2-3：LoCoMo 完整历史（约 $72）

```bash
curl -s 127.0.0.1:8787/v1/budget
$FW method/protocols_reader.py --model $L --tag llama --bench locomo --systems full_history --dry-run
```

dry-run ≤ $85、余额满足门槛后，用 `--workers 6` 正式运行。

**通过条件**：1,986 行，`unjudged == 0`。

## A7. 阶段 2-4 和 2-5：长上下文对照与拒答分类（约 $14）

**长上下文对照**：
- 对 QA1 和 QA2 分别选一个 k，使 bm25_ev 上下文的平均长度落在该子集 7 个 `@thr64k` 上下文平均长度的 ±10% 以内：QA1 约 60k token，QA2 约 28k token。
- 先用 `--dry-run` 打印平均长度，确认后再跑。证据块仍强制包含在内，按文档顺序放回。
- 两个 reader 各跑一次。

```bash
$FW method/reference_systems_reader.py --model $L --tag llama --bench mab_ruler --systems bm25_ev --k-mab <k_qa1> --only qa1 --dry-run
$FW method/reference_systems_reader.py --model $L --tag llama --bench mab_ruler --systems bm25_ev --k-mab <k_qa2> --only qa2 --dry-run
# Qwen 同样两条，--model $Q --tag qwen（输出写进 method/results_llama/，文件名带 _qwen）
```

四个 dry-run 合计 ≤ $13 后，用 `--workers 6` 正式运行。

**拒答分类**：
- 在 Llama 的全部回答上，按 `method/abstention_judge.py validate` 的同一抽样设计，跑 ABS 正则与 LLM 分类器的 κ。输出 `method/results_llama/abstention_validation.json`。
- κ < 0.80 时对全部 Llama 回答跑 LLM 分类，输出 `method/results_llama/abstention_llm.jsonl`，按 (问题, 回答) 去重，dry-run ≤ $8。

## A8. 分析（只运行一次）与提交

```bash
$FW method/analyse_second_reader.py --reader llama 2>&1 | tee benchmark_audit/logs_extra/second_reader_analysis.log
curl -s 127.0.0.1:8787/v1/budget | tee benchmark_audit/logs_extra/budget_after_A.json
```

**验收**：
- `second_reader_analysis.txt` 逐条给出 SR1–SR7 的估计、置信区间和判定（复现 / 部分复现 / 未复现 / 未检验），以及 SR8、SR9 和两项 Track 0 分析的数值。
- 把判定和 `EXTRA_PREREG.md` §A.3 规定的论文影响写进 `framework_study/FINDINGS_AND_DIRECTION.md` 新的一节。

**提交**（只提交下面这些；`results_v2/` 和日志不进 git）：

```bash
git add method/prior_draws_reader.py method/reference_systems_reader.py method/protocols_reader.py method/analyse_second_reader.py \
        method/results_llama/ benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md \
        COST_LOG.md PLAN.md STATUS.md framework_study/FINDINGS_AND_DIRECTION.md
git status --short
git commit -m "Track 2: Llama-3.3-70B second reader on all 49 saved contexts; SR1-SR9 per EXTRA_PREREG"
```

---

# 实验 B：LongMemEval 真实记忆系统重评（预算门控）

## B0. 为什么是子集

- LongMemEval 的 500 道题各有独立的多会话历史：`longmemeval_s_cleaned.json` 每题约 40–50 个 session、约 115k token。
- `longmemeval_oracle.json` 只含答案所在的 session，测不了记忆系统的取舍，**不得替代**。
- 12 个系统 × 500 题远超预算，所以按 `EXTRA_PREREG.md` §B.1 固定的 120 题子集，用 8 个代表性系统。
- 注意：闭卷审计中，即使在强制作答下，空记忆读题模型在 LongMemEval 上仍有最高约 75% 拒答。所以这里必须跑 π_F+R，并按 LB0 报告强制拒答率。

## B1. 数据与一致性核对

```bash
ls -lh benchmark_audit/data/longmemeval*
```

- 如果没有 `longmemeval_s_cleaned.json`，从 HuggingFace 数据集 `xiaowu0162/longmemeval-cleaned` 下载到 `benchmark_audit/data/`（用 `huggingface_hub.hf_hub_download`，`repo_type='dataset'`）。PI 在执行 prompt 中只授权下载这一个文件；不要下载同一仓库的其他文件，也不要从别的来源下载。下载后把文件大小和 sha256 记进阶段记录。
- 加载后应有 500 条，包含 `question_id`、`question_type`、`question_date`、`question`、`answer`、`haystack_sessions`、`haystack_dates`、`answer_session_ids`。
- **一致性核对**：
  - 闭卷审计（`closed_book.load_lme`）用的是 `longmemeval_oracle.json`。逐题比较两个文件的 `question_id` 集合，以及每题的 `question`、`answer`、`question_type`、`question_date`。
  - 结果写进 `benchmark_audit/results_lme/lme_file_check.json`。
  - 不一致的题按 `EXTRA_PREREG.md` §B.1 处理；超过 5% 就停下。

## B2. 子集与脚本（先提交，再花钱）

新建 `benchmark_audit/rescore_lme.py`（不改 `rescore.py`）：
- `--make-subset`：按 `EXTRA_PREREG.md` §B.1 的算法生成 `benchmark_audit/results_lme/lme_subset_ids.json`，并打印每层题数。
- **读入**：每道题是一个 episode。session 按 `haystack_dates` 顺序逐个 `ingest`，每个 session 的每条 turn 保留 `role`，第一条消息前加 `[Date: {haystack_dates[i]}]\n`。
  - `@thr64k` 和 `full_history` 走 `threshold_compaction.make`，与 `rescore.run_episode` 相同；其他系统走 `ADAPTERS`。
- **作答**：user message 为 `f"Current Date: {question_date}\nQuestion: {question}"`，与 `closed_book.load_lme` 一致。
  - π_A 用于全部 120 题；π_F 和 π_F+R 用于 90 道可答题；prompt 与实验 A 相同（Qwen 读题）。
- **判分**：`get_anscheck_prompt(question_type, ...)`，`_abs` 题传 `abstention=True`，模型 `openai.gpt-oss-120b-1:0`，`reasoning_effort="low"`。
- **输出**：`benchmark_audit/results_lme/rescore_lme_<system>.jsonl`（去掉 `ctx`）；上下文另存后用与 `pack_contexts.py` 相同的格式打包到 `benchmark_audit/results_lme_packed/`。

```bash
$FW benchmark_audit/rescore_lme.py --make-subset
git add benchmark_audit/rescore_lme.py benchmark_audit/results_lme/lme_subset_ids.json benchmark_audit/results_lme/lme_file_check.json
git commit -m "Track 3: LongMemEval subset (seed 2026, EXTRA_PREREG B.1) and rescoring script, before any system run"
```

## B3. 试跑与费用门控

字符数估算算不出 Mem0、LlamaIndex 读入时库内部的 LLM 调用，所以费用以**实测**为准：

```bash
SYS="raw_rag mem0 llamaindex_facts_default codex@thr64k anthropic_api@thr64k aider@thr64k langchain_summary@thr64k full_history"
for s in $SYS; do
  b0=$(curl -s 127.0.0.1:8787/v1/budget)
  $FW benchmark_audit/rescore_lme.py --systems $s --limit 2 2>&1 | tee -a benchmark_audit/logs_extra/lme_pilot.log
  b1=$(curl -s 127.0.0.1:8787/v1/budget)
  echo "$s $b0 $b1" >> benchmark_audit/logs_extra/lme_pilot_cost.log
done
```

- 每个系统的全量估计 = 试跑花费 × 60 × 1.2。8 个系统合计，写进 `COST_LOG.md`。试跑的 2 题取子集中按 `question_id` 排序的前 2 道可答题。
- 同时检查：上下文超长报错（尤其 `full_history` 约 115k token）、空回复、判分异常、session 日期是否正确。
  - 如果 `full_history` 因上下文长度被拒，不要换模型或截断，记为偏离，去掉该系统，报告 PI。

**停止条件**：合计估计 > $60，或 > (剩余预算 − $15) × 70%。满足任一条就停下报告 PI，由 PI 决定缩减题量或系统。

## B4. 正式运行与分析

```bash
nohup $FW benchmark_audit/rescore_lme.py --systems $SYS --workers 6 > benchmark_audit/logs_extra/lme_run1.log 2>&1 &
```

- 每个 `rescore_lme_<system>.jsonl` 行数 = 120，`unjudged == 0`；少量失败用同一命令重跑补齐。
- 按 A.1 的拒答规则做拒答判定。
- 新建 `method/analyse_lme.py`：
  - g' 和 R_D5 复用 `method/results/prior_draws_qwen3-235b-a22b-2507_evalprompt.jsonl` 和 `D5_union_all`，剔除 B1 中不一致的题；
  - 按 `EXTRA_PREREG.md` §B.2 输出 LB0–LB4 的数值和判定；
  - 输出 `method/results_lme/lme_analysis.{txt,json}`。

**提交**：

```bash
git add benchmark_audit/results_lme/ benchmark_audit/results_lme_packed/ method/analyse_lme.py method/results_lme/ \
        benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md COST_LOG.md PLAN.md STATUS.md framework_study/FINDINGS_AND_DIRECTION.md
git status --short
git commit -m "Track 3: LongMemEval-S rescoring, 120-question subset x 8 systems; LB0-LB4 per EXTRA_PREREG"
```

---

## 记录（每个实验完成后）
- `COST_LOG.md`：每个付费阶段的预估行和实际花费行（日期、用途、模型、调用数、估计、累计花费）。
- `PLAN.md` 完成日志：完成记录、判定、结果文件路径、commit。
- `STATUS.md`：累计 Bedrock 花费。
- `framework_study/FINDINGS_AND_DIRECTION.md`：新的一节，写核心数字、各条判定、对论文的影响。

## 停止条件汇总

| 时机 | 停止条件 |
|---|---|
| 第 0 步 | 代理无响应；余额低于门槛（A：$290；A+B：$350）；`EXTRA_PREREG.md` 未提交，或已有结果文件 |
| A1 | 解压数量不等于 49，或 `verify` 报告不一致 |
| A2.5 | S0 任一指标 < 0.99，或分析脚本复现不了 Qwen 的数值 |
| A3–A7 | dry-run 超过该阶段门槛；余额低于该阶段的门槛；`BudgetExceeded` / HTTP 402 |
| B1 | 拿不到 `longmemeval_s_cleaned.json`（禁止用 oracle 替代）；与审计文件不一致的题超过 5% |
| B3 | 实测外推 > $60 或超过 (剩余 − $15) × 70%；试跑出现上下文 / 判分异常 |

## 阶段记录
（执行时填写：每个阶段的 dry-run 估计、实际花费、补跑次数、最终缺行数；阶段 2-0 结束时的 L0 数值和主分层。）

## 偏离记录
（执行时填写：日期、步骤、现象、处理方式。没有偏离就写"无"。）
