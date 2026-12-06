# 投稿前补充实验统一执行总表（v2）

写于 2026-12-03，**2026-12-06 修订 v2**。本文件汇总投稿前要完成的全部补充实验和验证，统一排定顺序、预算门控与验收出口。具体命令以各子手册为准，本表不重复长命令。

**v2 相对 v1 的改动**
1. **新增 Track 0**：三项零成本分析，回应 11-06 评审和 11-18 盲审中反复出现、v1 没有覆盖的要求。
2. **Track 1 加登记附录 v1.1**（[ORDER_CHECK_ADDENDUM.md](framework_study/ORDER_CHECK_ADDENDUM.md)），在任何反序调用之前提交：
   - 相同解码下的空记忆臂；
   - 常数 ½ 校正对照；
   - 知识更新按记忆状态分层；
   - `tab_state` 的顺序平衡重算。
3. **Track 2 改为全量，费用按实际上下文长度重算**：约 **$273**。v1 写的 $28–35 低估了约 8 倍，主要因为 `@thr64k`（上下文 25k–64k token）和 LoCoMo `full_history`（27.7k token）在 Llama 的价格下很贵。另外：
   - 按信息量分阶段，每个阶段前查余额；
   - 加入零成本的 S0 一致性检查、Llama 参照系统和长上下文对照；
   - 判定规则事先写进 [EXTRA_PREREG.md](benchmark_audit/EXTRA_PREREG.md)。
4. **Track 3**：补数据一致性核对和 π_F+R 追问；费用按 2 题试跑的实测外推；补上漏掉的提交文件；判定规则同样事先登记。
5. **D3 只暂停改论文**，不再连带停掉 Track 2、3。

---

## 一、总览

| 阶段 | 内容 | 执行方 | 手册 | 预估费用 | 主要产出 | 对论文的影响 |
|---|---|---|---|---:|---|---|
| **Track 0** | 拒答转移分解；T=0 空记忆基线；早期检查点上的 ΔR | Ubuntu Agent | [TRACK0_ZERO_COST_RUNBOOK.md](TRACK0_ZERO_COST_RUNBOOK.md) | $0 | `method/results/abstention_transitions.*`、`greedy_baseline.*`；`framework_study/results/retention_by_ckpt.*` | §3.3 拒答说法的证据；PCS 的解码一致性；§3.5 删除说法限定到可判定的检查点 |
| **Track 1** | 选项顺序平衡复测（v1.0）+ 登记附录 v1.1 | Ubuntu Agent | [ORDER_CHECK_RUNBOOK.md](framework_study/ORDER_CHECK_RUNBOOK.md)（以 `ORDER_CHECK_DESIGN.md` v1.0 和附录 v1.1 为准） | ~$16 | `order_{R,L,empty}_s4{qwen,llama}.jsonl`、`order_analysis.*`、`order_addendum_analysis.*`、`state_by_answer_order.*` | §3.5、图 3、`tab_state`、摘要、§1 的 D1/D2/D3 判定；更新与校准段落 |
| **Track 2** | 第二 reader（Llama-3.3-70B）读全部 49 组保存的上下文，分 6 个阶段 | Ubuntu Agent | [EXTRA_EXPERIMENTS_RUNBOOK.md](benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md) 实验 A；判定见 `EXTRA_PREREG.md` §A | ~$273 | `method/results_llama/`、`second_reader_analysis.*` | §3.2–§3.6 每条基准重评结论跨 reader 的复现；Limitations "single reader" 一段 |
| **Track 3** | LongMemEval-S 120 题分层子集 × 8 个系统（Qwen 读题） | Ubuntu Agent | 同上，实验 B；判定见 `EXTRA_PREREG.md` §B | ≤ $60（试跑实测外推） | `benchmark_audit/results_lme/`、`method/results_lme/lme_analysis.*` | 附录中第三个基准的复现 |
| **Track 4** | 人工验证：① formal-1 刺激材料审阅；② 判定标签人工抽检 | PI / 人工审阅者 | `human_validation/PREREG_pair_review.md`、`human_validation/review_app/` | $0 | 一致率、Krippendorff's α、κ | 方法 / 验证段与 Limitations |

**Track 2 分阶段费用**：
| 阶段 | 内容 | 费用 |
|---|---|---:|
| 2-0 | Llama 闭卷抽样和参照系统 | ~$8 |
| 2-1 | 核心：QA1、QA2 主系统 + LoCoMo 12 个系统 | ~$80 |
| 2-2 | `@thr64k` | ~$99 |
| 2-3 | LoCoMo `full_history` | ~$72 |
| 2-4 | 长上下文对照 | ~$9 |
| 2-5 | 拒答分类 | ~$5 |

**Track 4 注意**：STATUS.md（2026-10-20 核实）记录 `human_validation/stratified_150.jsonl` 来自 ARIS 阶段，校验的是旧编码器，不适用于现行论文。4.2 开始前需要 PI 决定改用哪批样本。

---

## 二、预算前提（启动前由 PI 完成）

- **余额估算**：截至 2026-10-15 累计花费 $307.19（STATUS.md），代理硬上限 $490，最多剩约 $183。
- **本计划需要的余额**：
  - Track 0–3 全部：Track 1 $16 + Track 2 $273 + Track 3 $60 + 预留 $15 ≈ **$365**；
  - 只跑 Track 0–2：约 **$305**。
- **在 ubuntu 上开始之前，PI 需要：**
  1. 调高预算代理的硬上限，使 `remaining_usd` ≥ $365（按 $307 的累计花费，上限约需 $675）。只能在没有任何运行时进行；执行 agent 不得改动代理。
  2. 同步修改 `CLAUDE.md` 的 "Compute and budget" 一段，写明新的上限和本计划的预算分配；否则执行 agent 会看到与实际上限冲突的规则。
- **执行 agent 只核对 `remaining_usd`**：
  - ≥ $365：全部执行；
  - $305–365：执行 Track 0–2，Track 3 推迟并报告；
  - < $305：停下报告，不自行缩减任何 Track。

---

## 三、共用硬规则（给执行机 Agent）

1. **预算代理与缓存**：所有 Bedrock 调用经由 `infra/llm.py` 与 `http://127.0.0.1:8787/v1`；**运行期间绝不重启代理**、不碰凭证；遇 `BudgetExceeded` 或 HTTP 402 **立刻停止并报告**。
2. **不覆盖、不改登记文件**：
   - 不修改 `ORDER_CHECK_DESIGN.md`、`ORDER_CHECK_ADDENDUM.md`、`EXTRA_PREREG.md` 及其登记脚本；
   - 不覆盖 `benchmark_audit/results/`、`benchmark_audit/results_v2_packed/`、`method/results/`、`framework_study/results/` 下已有的任何文件。
3. **`--dry-run` 门控**：预计花费 > $2 的步骤，正式运行前先 dry-run 核对调用数与金额；后台进程用 `nohup` 写日志，轮询用 `tail -n 20` 和 `pgrep`（不用 `tail -f`）。同一时间只运行一个付费进程。
4. **不改论文、不推送**：
   - 只产出实验代码、原始结果、分析报告与台账更新（`COST_LOG.md`、`PLAN.md`、`STATUS.md`、`framework_study/FINDINGS_AND_DIRECTION.md`）；
   - 每个 Track 完成后独立在本地 `git commit`，**不推送到任何远程**（同步回 Mac 由 PI 负责）。
5. **停止条件**：触发任何手册里的停止条件，立刻停下、记进该手册的偏离记录、报告 PI。

---

## 四、执行顺序与门控（Checklist）

### Step 0：环境与预算
- [ ] 分支 `memory-prior-paper`，工作区干净（`git status --short`），能看到本 v2 的提交。
- [ ] `curl -s 127.0.0.1:8787/v1/budget`：按第二节核对 `remaining_usd`。
- [ ] `cache/llm_cache.sqlite` 存在；`framework_study/results/` 中 36 个 S4 输入文件齐全；`benchmark_audit/results_v2_packed/` 中 49 个 `*.contexts.json.gz` 齐全。

### Step 1：Track 0（$0）
- [ ] 按 `TRACK0_ZERO_COST_RUNBOOK.md` 完成 0.1–0.3，三项的复现检查都通过。
- [ ] 写进 FINDINGS，独立 commit。

### Step 2：Track 1（约 $16）
- [ ] 手册第 1 步：7 个文件齐全，`git diff 4ef3baa` 对登记文件无输出，还没有任何 R / L / empty 结果文件。
- [ ] 第 3、4 步：E0 与 S0（`s4qwen` 6,538 行、`s4llama` 6,932 行；`cache hits` 和 `belief reproduced` 均 ≥ 0.99）。
- [ ] 第 4.5 步：新建并**先提交**附录的三个脚本，再跑 E6（< $1）。
- [ ] 第 5、6 步：Tier 1（R + L，约 $5.96）与 Tier 2–3（R，约 $9.28），补跑到 dry-run 显示 `0 calls`。
- [ ] 第 7–10 步：核对行数；`analyse_order.py`、`analyse_order_addendum.py`、`state_by_answer_order.py` 各只运行一次；判定写进 FINDINGS §18.1（D3 时标"需要 PI 决定"），更新台账，独立 commit。

### Step 3：Track 2（约 $273）
- [ ] 第 0 步余额 ≥ $290（还要跑 Track 3 则 ≥ $350）。
- [ ] A1 解压（49 个，`verify` 为 0）→ A2 新建 4 个脚本 → **A2.5 S0 一致性检查全部通过**（免费）。
- [ ] 阶段 2-0 → 记录 L0 和主分层 → 2-1 → 2-2 → 2-3 → 2-4、2-5。每个阶段前查余额、跑 dry-run，不超过该阶段的门槛。
- [ ] A8：`analyse_second_reader.py` 只运行一次，SR1–SR9 的判定写进 FINDINGS，更新台账，独立 commit。

### Step 4：Track 3（≤ $60）
- [ ] B1 数据与一致性核对 → B2 生成子集并**先提交**子集和脚本。
- [ ] B3：8 个系统各试跑 2 题，按实测外推；超过 $60 或超过 (剩余 − $15) × 70% 就停下报告。
- [ ] B4：正式运行，LB0–LB4 分析，打包上下文，更新台账，独立 commit。

### Step 5：Track 4（PI 统筹，与上面并行，不占 Bedrock 预算）
- [ ] 4.1 刺激材料审阅（formal-1）：回收结果，计算一致率与 Krippendorff's α，必要时启动第三人裁决轮，并在有效条目上重跑 `analyse_step4.py`。
- [ ] 4.2 判定标签人工抽检：先决定样本（见第一节的注意），再定标注界面与 κ 脚本。

---

## 五、全部完成后收口（改论文前的最后检查）
- [ ] `COST_LOG.md`、`PLAN.md`、`STATUS.md`、`framework_study/FINDINGS_AND_DIRECTION.md` 都已更新。
- [ ] 汇总各 Track 的结果文件与判定（含 Track 0 和附录 v1.1）。同步回 Mac 后，再统一进入 `paper_v4/` 的数字更新、正文修订与 Limitations / Appendix 补写。
