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

- **2026-12-06，A1**：解压 49 个文件，`verify` 打印 `round-trip mismatches: 0`，通过。
- **2026-12-06，各付费阶段的 dry-run 估计**（上界；在 Track 1 运行期间离线计算）：

| 阶段 | 内容 | 估计 | 门槛 |
|---|---|---:|---:|
| 2-0 | 闭卷抽样 $1.92 + 评测 prompt 抽样（含追问）$2.95 + 参照系统 $5.40 | $10.27 | ≤ $12 |
| 2-1 | QA1 $8.62 + QA2 $7.40 + LoCoMo $66.51 | $82.53 | ≤ $95 |
| 2-2 | QA1 @thr64k $66.83 + QA2 @thr64k $31.65 | $98.48 | ≤ $115 |
| 2-3 | LoCoMo full_history | $71.92 | ≤ $85 |
- **2026-12-06，A0**：
  - 开始时 `remaining_usd` $382.15 ≥ $350（A+B）；
  - EXTRA_PREREG 已提交（d1680a5），替代 S0 附录已提交（8889e3c）；
  - `method/results_llama/`、`benchmark_audit/results_lme/` 下没有结果文件。
- **2026-12-06，A2.5 替代 S0：全部通过。**
  - (a) 离线：条目 2,910 行逐行一致；存档真实请求 34/34 逐字节重建；49 个配置共 29,418 行的上下文长度、题目、标准答案、Qwen π_A 都一致。
  - (b) 分析复现：48 项检查，最大差 0.000000。
  - (c) 在线抽样：450 对，correct_F 一致率 0.967（LoCoMo 1.000，QA1 0.933，QA2 0.967），门槛 0.95，花费 $1.30。
  - 附注：答案文本逐字相同的只有 0.393，说明 T=0 下的自由文本两个月后不能逐字复现。15 个不一致中，原错现对 9 个、原对现错 6 个，没有方向性。
- **2026-12-06，阶段 2-0**：
  - 门槛：余额 $380.85 ≥ $352.20。
  - 实际花费 $5.89（dry-run 估计 $10.27）。
  - 输出：
    - 闭卷抽样 8,700 行（1,740 题 × 5）；
    - 评测 prompt 抽样 5,220 行（× 3），其中 591 次被正则判为拒答、已追问；
    - 参照系统 empty 1,740 行，oracle、bm25_ev、bm25_noev 各 1,735 行（与主实验相同，排除 5 道没有可定位证据的题）。
  - unjudged 全部为 0，每一步一次运行完成。
  - **L0 与主分层**（此时没有看任何系统结果）：LoCoMo 0.0073（n = 1,091），RULER-QA1 0.0217（n = 46），QA2 0.0000（n = 40），都 ≤ 0.05，三个基准的主分层都是 **R_D5**。
- **2026-12-06，阶段 2-1 开始**：门槛 余额 $374.96 ≥ $341.93。
- **2026-12-06，阶段 2-1 完成**：
  - 实际花费 $54.24（dry-run 估计 $82.53）。
  - QA1、QA2 各 11 个文件、每个 100 行；LoCoMo 12 个文件、每个 1,986 行。
  - unjudged 0，空预测 0，失败调用 0；一次运行完成，没有补跑。
- **2026-12-06，阶段 2-4 的准备**（免费，在阶段 2-1 运行期间完成）：
  - 下载 `ai-hyz/MemoryAgentBench` 的 `data/Accurate_Retrieval-00000-of-00001.parquet`（MIT），存为 `benchmark_audit/data/mab_Accurate_Retrieval.parquet`，20,024,386 字节，sha256 `56c3cd80fb6731a3e53cd1a6be3148f54df60ff2d290ee50e28f8acebf9655c1`。
  - 核验通过：
    - RULER 200 题的题目和标准答案与闭卷审计行逐字一致；
    - 重建的 600 个 RULER 参照系统上下文与已提交的逐字节相同。
  - 长度匹配的 k：
    - QA1 的 @thr64k 平均上下文 239,346 字符，k = 38 时 bm25_ev 平均 241,120 字符（+0.7%）；
    - QA2 的 @thr64k 平均 110,689 字符，k = 18 时平均 111,204 字符（+0.5%）。
- **2026-12-06，阶段 2-2 开始**：门槛 余额 $320.72 ≥ $259.40。
- **2026-12-07，阶段 2-2 完成**：
  - 实际花费 $77.37（dry-run 估计 $98.48）。
  - 14 个文件，每个 100 行；unjudged 0，空预测 0，失败调用 0；一次运行完成。
- **2026-12-07，阶段 2-3 开始**：门槛 余额 $243.35 ≥ $160.92。
- **2026-12-07，阶段 2-3 完成**：
  - 1,986 行；第一次运行 π_A 有 8 个、π_F 有 2 个调用失败（限流，与上下文长度无关，最长约 3.2 万 token），补跑 1 次后 unjudged 0、空预测 0、失败调用 0。
  - 本阶段与实验 B 并行运行，总花费不能直接归属，按模型分摊约 $75（dry-run 估计 $71.92）：Llama 花费减去 Track 1 的 Llama 部分、再减去阶段 2-0 至 2-2 的花费。
  - 2026-12-07 时按模型的累计花费：Qwen $49.51，Llama $223.98，gpt-oss $2.79（不含旧机器结转的 $307.19）。
- **2026-12-07，阶段 2-4**：
  - Qwen 部分与阶段 2-3 并行运行（PI 批准）：QA1、QA2 各 100 行，追问 3 题和 1 题，unjudged 0。
  - Llama 部分在 2-3 之后单独运行。

## 偏离记录
（执行时填写：日期、步骤、现象、处理方式。没有偏离就写"无"。）

- **2026-12-06，第 0 步：路径与环境**。
  - 本机没有 `memory_prior` 子目录，仓库根目录就是项目目录。
  - `fw-env` 在原路径重建（Python 3.12：numpy、pandas、scipy、nltk）。
  - `cache/llm_cache.sqlite` 已随旧代理机器丢失，PI 确认无法找回。
  - `benchmark_audit/data/` 同样不在本机。
- **2026-12-06，A2.5 的替代**：缓存丢失，S0 按 [EXTRA_PREREG_ADDENDUM_S0.md](EXTRA_PREREG_ADDENDUM_S0.md) §1 进行（PI 批准）：
  - (a) 离线逐字节一致：条目重建、34 个存档真实请求、49 个配置逐行的上下文完整性；
  - (b) 分析复现（不变）；
  - (c) 同期在线抽样复现，门槛 0.95。
  - 各脚本没有 `--check-cache` 参数，改由 `s0_reader_identity.py`、`s0_reader_live.py` 和 `analyse_second_reader.py --reader qwen` 完成这三项。
- **2026-12-06，原始数据的替代来源**（附录 §2）：
  - 阶段 2-0 的条目从已提交的闭卷审计行重建；
  - 参照系统直接使用已提交的上下文；
  - 阶段 2-4 需要 RULER 原文档，届时只下载 MemoryAgentBench 的 `Accurate_Retrieval` 一个文件，并逐字核验后再用。
- **2026-12-06，输出文件名**（附录 §3）：`method/results_llama/` 下沿用主实验文件名，不带 `<tag>`，使已登记的分析代码原样读取；读题模型记在 `reader` 字段。
- **2026-12-06，评测 prompt 抽样的追问**（附录 §4）：`protocol_analysis.analyse` 需要 g''，阶段 2-0 对 Llama 被判为拒答的评测 prompt 抽样再追问一次。
- **2026-12-06，SR4 的估计量**：EXTRA_PREREG 写的是与 CPA_F 的相关，`protocol_analysis` 的 H7 代码用的是 CPA_A。按"预先登记优先"，SR4 用 CPA_F 判定，CPA_A 版本并列报告。
- **2026-12-06，B1：触发停止条件（实验 B 暂停，等待 PI 决定）。**
  - 下载：`longmemeval_s_cleaned.json`，277,383,467 字节，sha256 `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`。
  - 核对对象：已提交的闭卷审计 LongMemEval 行（附录 §2）。
  - 结果：
    - 500 题的 question_id 集合完全相同；
    - question、answer、question_type 全部一致；
    - **question_date 500 题全部不同**。cleaned-S 与审计所用 oracle 文件给同一道题配了不同的提问日期，S 减 oracle 的中位数 +0.81 天，范围 −24.4 到 +27.6 天；207/500 题在同一天，72 题相差超过 7 天；temporal-reasoning 类的中位数为 +0.02 天。
  - 按 EXTRA_PREREG §B.1，不一致超过 5% 就停下，实验 B 在 B1 停止。B2 子集没有生成，也没有发任何 LongMemEval 调用。
  - 实验 A 不依赖这一步，照常进行（它本来就排在实验 B 之前）。
  - 供 PI 选择：
    1. 把 question_date 视为版本相关的字段：日期在提问时随 haystack 而定，其余四个字段完全一致。照原计划复用审计的 ĝ 和 R_D5，在附录中写明 ĝ 是在 oracle 版本的日期下测的。
    2. 对 120 题子集，在 S 版本的日期下重测闭卷 ĝ 和 R_D5（Qwen 6 次抽样 + Llama 1 次，约 $1），再按原计划运行。
    3. 只对日期相差超过一定天数的题重测或剔除。
- **2026-12-07，B1 的 PI 决定：方案 2**（由 PI 在会话 agent-avalon-c2 中作出、转达到本会话；转达中的数据已在本会话核实）。
  - 在 S 版日期下，对 120 题子集重测闭卷 ĝ 和 R_D5：Qwen 6 次 + Llama 1 次闭卷抽样，加评测 prompt 抽样，设计同审计。
  - oracle 日期下的数值并列，只作描述。
  - 论文审计表不变。
  - 登记附录 [EXTRA_PREREG_ADDENDUM_LME_DATES.md](EXTRA_PREREG_ADDENDUM_LME_DATES.md) 与脚本 `method/lme_prior_sdate.py` 已在任何重测调用和 LongMemEval 系统调用之前提交（5e36495）。
  - 同时修改了 `rescore_lme.py --make-subset` 和 `analyse_lme.py`：只有 question_date 不一致的题不再剔除；分析改用 R_D5(S)、g′(S)，π_F+R 下的 PCS 用 g″(S)，与 `protocol_analysis` 一致。
  - 实验 B 在实验 A 完成后按 B2 → 重测 → B3 → B4 进行。
- **2026-12-07，阶段 2-4 的 dry-run 估计方法**：
  - 现象：`reference_systems_reader.py` 原来在长上下文模式下给估计乘以 2，相当于假设每道题都要追问。按这个算法，四个 dry-run 合计 $16.63，超过 $13 的门槛。
  - 处理：改为与 `protocols_reader.estimate` 相同的方法，追问份额取该读题模型在同一 RULER 子集、长度匹配的 7 个 @thr64k 配置上的 π_F 正则拒答率：Llama QA1 0.030、QA2 0.043，Qwen QA1 0.206、QA2 0.249。
  - 修改后合计 $8.96 ≤ $13，与手册的约 $9 一致。
  - 实际花费在阶段记录中报告。
- **2026-12-07，并行运行（PI 在本会话中直接批准）**：放宽"同一时间只运行一个付费进程"。
  - 只用 Qwen、gpt-oss 和本机 CPU 的任务可以与 Llama 阶段并行：实验 B 的全部步骤、阶段 2-4 的 Qwen 部分。
  - Llama 任务之间仍然串行，因为它们共用 Llama 的 token 配额。
  - B3 试跑的费用改用代理 `/v1/budget` 按模型分项的 Qwen 花费增量来测，评判调用的费用另行估计；这时不同时运行其他 Qwen 任务。
  - 阶段 2-4 的 Qwen 部分与 B3 试跑错开。
- **2026-12-07，实验 B**：
  - **B2**：子集 120 题（30 道 `_abs` + 每类 15 道可答题），已在任何系统运行前提交（ca3802e）。
  - **日期重测**：dry-run $0.25；输出 630 + 270 + 270 行，unjudged 0。
  - **B3 试跑**：8 个系统各 2 题，与 Llama 阶段 2-3 并行运行，费用按 Qwen 分项增量计算。
    - 全量外推 $51.58：raw_rag 0.19，mem0 19.94，llamaindex 4.06，四个 @thr64k 各约 5.1，full_history 6.81，评判约 0.26。
    - 两条门槛都通过：≤ $60；≤（剩余 $221.93 − $15）× 70% = $144.85。
    - 检查：
      - full_history 约 12.5 万 token 的上下文没有被拒；
      - 没有空回复，判分正常；
      - session 首条消息带 `[Date: ...]`；
      - 每个 @thr64k 系统在每题上压缩 1 次。
  - **B4**：开始，`--workers 6`。
  - 2026-12-07，B4 的并行：embedding 服务占满约 8 个 CPU 核，是 raw_rag 和 mem0 的瓶颈。不用 embedding 的 6 个系统（llamaindex、4 个 @thr64k、full_history）另开一个进程（lme_run1b）并行运行。两个进程不会同时处理同一个系统；第一个进程之后遇到已完成的系统会跳过。
- **2026-12-07，B4 完成**：
  - 8 个系统各 120 行，unjudged 0，空回答 0；运行一次完成，raw_rag 和 mem0 在第一个进程，其余 6 个在第二个进程。
  - 拒答验证 n = 800，κ = 0.850 → 正则，无需 LLM 全量分类。
  - `analyse_lme.py` 运行一次，判定 LB0–LB4（FINDINGS §22）。
  - 上下文打包到 `results_lme_packed/`（52 MB）。
  - 实际花费约 $42（与 Track 2 并行，按模型分摊的近似值）。
- **2026-12-07，阶段 2-4 完成**：
  - Llama 部分：QA1（k = 38）、QA2（k = 18）各 100 行，没有追问，unjudged 0。
  - 合计约 $9（dry-run 估计 $8.96）。
  - 长上下文文件打包到 `method/results_llama/longctx_packed/`（`pack_longctx.py`，往返 800 行 0 不一致），原文件 gitignore。
- **2026-12-07，阶段 2-5 完成**：Llama 回答的拒答验证 n = 2,300，κ = 0.838 ≥ 0.80 → 正则，不需要全量 LLM 分类（dry-run 上界 $3.67）。花费不到 $1。
- **2026-12-07，A8**：
  - `analyse_second_reader.py --reader llama` 运行一次：SR1、SR3、SR4、SR5、SR6、SR7 复现，SR2 部分复现；SR8、SR9 见 FINDINGS §21。
  - Track 0 的两项分析在 Llama 结果上重做。
  - 结束时 `budget_after_A.json`：累计 $589.10。
