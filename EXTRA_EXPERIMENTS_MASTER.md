# 投稿前补充实验统一执行总表（直通版）

写于 2026-12-03。本文件汇总当前投稿前需要完成的**全部 4 项补充实验/验证**（3 项在 Ubuntu 机器 `/home/ubuntu/agent_avalon/memory_prior/` 上自动执行，1 项为并行人工验证），统一排定顺序、预算门控与验收出口。

- **执行原则**：各具体实验的操作命令与脚本规范分别以对应子手册为准（本总表不重复粘贴长命令，也不修改已预先登记的 `ORDER_CHECK_DESIGN.md`）；所有实验完成前**不修改任何论文目录**（`paper_v2/`、`paper_v3/`、`paper_v4/`、`paper_scratch/` 等），且执行机上只 `git commit`、**不 `git push`**。

---

## 一、总览对照表

| 阶段 | 实验项目 | 执行方 | 对应详细手册 / 关键文件 | 预估费用 | 启动门槛（剩余预算） | 核心产出文件 | 对应论文影响 |
|---|---|---|---|---:|---:|---|---|
| **Track 1（必跑）** | 选项顺序平衡复测（Arms R + L Tier 1；Arm R Tiers 2–3） | Ubuntu Agent | `framework_study/ORDER_CHECK_RUNBOOK.md`（以 `ORDER_CHECK_DESIGN.md` v1.0 为准） | ~$15.2 | ≥ $25 | `framework_study/results/order_{R,L}_s4{qwen,llama}.jsonl`、`order_analysis.{txt,json}`、`order_e0.json` | 决定 §3.5、图 3、`tab_state` 及 Abstract/§1/§4–§6 的 D1/D2/D3 判定 |
| **Track 2A（必跑）** | 第二 Reader（Llama-3.3-70B）— **Stage A-1**：MAB RULER-QA1/QA2 + `@thr64k`（36 组） | Ubuntu Agent | `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md`（§0、§A0–A3、§A5） | $3–$5 | ≥ $10 | `method/results_llama/prior_draws_llama3-3-70b-instruct_evalprompt.jsonl`、`protocols_llama_mab_*.jsonl` | 证明 H1/H2 与 64k 阈值结论跨 Reader 模型家族稳健 |
| **Track 2B（推荐）** | 第二 Reader（Llama-3.3-70B）— **Stage A-2**：LoCoMo 12 系统 + `full_history` | Ubuntu Agent | `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md`（§A4–A5） | $25–$30（预算紧可切 5/10 对话减半至 ~$14） | ≥ $45（含 A-1） | `method/results_llama/protocols_llama_locomo_*.jsonl`、`second_reader_analysis.{txt,json}` | 跨 Reader 复现 H1 及 LoCoMo cat. 5 不可答题奖励遗忘（H7 / Youden's J） |
| **Track 3（预算门控）** | LongMemEval-S 真实记忆系统重评（120 题分层子集 × 8 核心系统） | Ubuntu Agent | `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md`（§B0–B4） | ≤ $60（先跑 `--dry-run` 确认） | 剩余预算充足且预估 ≤ 剩余的 70% | `benchmark_audit/results_lme/lme_subset_ids.json`、`rescore_lme_*.jsonl`、`method/results_lme/lme_analysis.{txt,json}` | 补齐 3 基准系统重评对称性，验证 LongMemEval `_abs` 不可答题与 H1 |
| **Track 4（并行人工）** | 人工验证：① 刺激材料 formal-1 审阅；② 150 条判定标签抽检 | PI / 人工审阅者 | `human_validation/PREREG_pair_review.md`、`human_validation/stratified_150.jsonl`、`human_validation/review_app/` | $0 | 无 | 5 位审阅者一致率统计、150 条抽检 κ 报告 | 写入正文方法/验证段与 Limitations，补齐 LLM 裁判人工校验 |

**总预算粗估**：
- 全量跑完 Track 1 + 2A + 2B + 3：约 **$83–$110**（若 Track 2B 切 5/10 对话或 Track 3 缩减至 90 题，可压至 **$60–$80**）。
- 仅跑核心必做（Track 1 + 2A）：约 **$18–$20**。

---

## 二、共用硬规则（给执行机 Agent）

1. **预算代理与缓存**：所有 Bedrock 调用必须经由 `infra/llm.py` 与本地代理 `http://127.0.0.1:8787/v1`；**运行期间绝不重启代理**、不触碰凭证；遇 `BudgetExceeded` 或 HTTP 402 **立刻停止并报告**。
2. **禁止覆盖已有产物**：不修改 `ORDER_CHECK_DESIGN.md` 及登记脚本，不覆盖 `benchmark_audit/results/`、`benchmark_audit/results_v2_packed/` 和 `method/results/protocols_*.jsonl` 中的 Qwen 主实验产物。
3. **强制 `--dry-run` 门控**：任何预计花费 > $2 的步骤正式运行前必须先跑 `--dry-run` 核对调用数与金额；后台进程用 `nohup` 写日志，轮询用 `tail -n 20` 和 `pgrep`（不用 `tail -f`）。
4. **不改论文、不 push**：本次只产出实验代码、原始结果、分析报告与台账更新（`COST_LOG.md`、`PLAN.md`、`STATUS.md`、`framework_study/FINDINGS_AND_DIRECTION.md`）；每个 Track 完成后独立 `git commit`，**不要 `git push`**。

---

## 三、直通执行顺序与通过门控（Checklist）

### Step 0：启动前统一环境与预算摸底
- [ ] 在 `/home/ubuntu/agent_avalon/memory_prior` 确认分支为 `memory-prior-paper` 且工作区干净（`git status --short`）。
- [ ] 查询初始余额：`curl -s 127.0.0.1:8787/v1/budget`，确认能否覆盖目标阶段预算。
- [ ] 确认 `cache/llm_cache.sqlite`、`framework_study/results/`（36 个输入文件）与 `benchmark_audit/results_v2_packed/`（49 个压缩上下文文件）均完好。

### Step 1：执行 Track 1 — 选项顺序平衡复测（严格按 `framework_study/ORDER_CHECK_RUNBOOK.md`）
- [ ] **1.1 版本核对**（Runbook §1）：6 个登记文件齐全，且 `git diff 4ef3baa` 无输出。
- [ ] **1.2 免费检查**（Runbook §3–4）：运行 `order_e0.py` 与 `probe_order.py --tiers 1 --check-cache`；**硬门控**：`s4qwen`（6,538 行）与 `s4llama`（6,932 行）的 `cache hits` 和 `belief reproduced` 必须均 **≥ 0.99**，否则立刻停下。
- [ ] **1.3 Tier 1 主检验**（Runbook §5）：`--dry-run` 核对约 $5.96 后跑 Arms R + L，补跑至 `0 calls`。
- [ ] **1.4 Tier 2–3 其余行**（Runbook §6）：`--dry-run` 核对约 $9.28 后跑 Arm R，补跑至 `0 calls`。
- [ ] **1.5 一次性分析与判定**（Runbook §7–10）：核对 4 个输出文件行数，**只运行一次** `analyse_order.py`；将 D1/D2/D3、N-*、E3/E4a 及 `state_by_answer.py` 复跑结果写入 `FINDINGS_AND_DIRECTION.md` §18.1（若判定为 D3 标记“需 PI 决定”）；更新台账并单独 commit。

### Step 2：执行 Track 2 — 第二 Reader（Llama-3.3-70B）跨模型重评（按 `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md` 实验 A）
- [ ] **2.1 解压上下文**（Runbook §A1）：`pack_contexts.py unpack`，确认 `results_v2/*.jsonl` 恰有 49 个文件。
- [ ] **2.2 新建独立脚本**（Runbook §A2）：新建 `method/prior_draws_reader.py`、`method/protocols_reader.py`（Llama 并发 `--workers 16` 防 429）、`method/analyse_second_reader.py`，不改动原脚本。
- [ ] **2.3 Stage A-1（MAB RULER-QA1/QA2 + 64k 阈值）**（Runbook §A3）：先 `--dry-run`（≤ $8），跑通 36 组（每组 100 行、`unjudged == 0`），并跑拒答分类器 κ 验证。
- [ ] **2.4 Stage A-2（LoCoMo 12 系统 + `full_history`）**（Runbook §A4）：先查余额并 `--dry-run`；余额充足跑全量 10 段对话（1,986 题/系统），余额 < $40 时切前 5 段对话（`locomo_c0..c4`）。
- [ ] **2.5 分析与提交**（Runbook §A5）：运行 `analyse_second_reader.py`（同时输出 R_D5 与 R_llama 两套抗先验分层结果），更新台账并独立 commit。

### Step 3：执行 Track 3 — LongMemEval-S 系统重评（按 `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md` 实验 B）
- [ ] **3.1 数据准备**（Runbook §B1）：确认或下载 `benchmark_audit/data/longmemeval_s_cleaned.json`（500 题完整 haystack；**严禁用 `longmemeval_oracle.json` 替代**）。
- [ ] **3.2 子集固化与预算门控**（Runbook §B2–B3）：新建 `benchmark_audit/rescore_lme.py`，用 `seed=2026` 固化 120 题分层子集（全部 30 道 `_abs` + 6 类 × 15 题）；对 8 个代表性系统（压缩系统统一 `@thr64k`）跑 `--dry-run` 与 2 题 smoke test。**硬门控**：预估 > $60 或超剩余预算 70% 时停下报告 PI 缩减题量。
- [ ] **3.3 正式运行与分析**（Runbook §B4）：`--workers 8` 跑完全部 8 个系统，核对行数与 `unjudged == 0`，跑拒答标注与 `method/analyse_lme.py`，打包上下文、更新台账并独立 commit。

### Step 4：并行执行 Track 4 — 人工验证（PI 统筹，不占 Bedrock 预算）
- [ ] **4.1 刺激材料审查（formal-1）**：回收并汇总 5 位审阅者结果（参考 `human_validation/PREREG_pair_review.md` 与 `pair-review.pages.dev`），计算一致率与 Krippendorff's α，必要时启动第三人裁决轮并在有效条目上重跑 `analyse_step4.py`。
- [ ] **4.2 判定标签人工抽检**：对 `human_validation/stratified_150.jsonl` 完成人工标注，计算与 LLM 裁判的 κ 值（注：需另定标注界面与算 κ 脚本）。

---

## 四、全部完成后收口（改论文前的最后检查）
- [ ] 核对 `COST_LOG.md`、`PLAN.md`、`STATUS.md`、`framework_study/FINDINGS_AND_DIRECTION.md` 均已更新完毕。
- [ ] 汇总 4 个 Track 的结果文件与判定，同步回 Mac 后再统一进入 `paper_v4/` 的数字更新、正文修订与 Limitations / Appendix 补写。
