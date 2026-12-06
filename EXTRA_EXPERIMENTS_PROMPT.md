# 给 ubuntu 执行 agent 的 prompt（v2，2026-12-06）

使用前，PI 需要完成：
1. 在 Mac 上提交并同步本次修订；
2. 在 ubuntu 上调高预算代理上限，使 `remaining_usd` ≥ $365；
3. 同步修改 `CLAUDE.md` 的预算段落。

见 `EXTRA_EXPERIMENTS_MASTER.md` 第二节。下面分隔线以下的内容原样粘贴给执行 agent。

---

请在 `/home/ubuntu/agent_avalon/memory_prior` 目录下，按 **Track 0 → Track 1 → Track 2 → Track 3** 的顺序执行投稿前补充实验。Track 4 是人工验证，跳过不跑。

## 1. 同步代码并阅读规范
- 确认当前在 `memory-prior-paper` 分支、工作区干净，执行 `git pull origin memory-prior-paper`。
- 确认已拉到 v2 修订：
  - `EXTRA_EXPERIMENTS_MASTER.md` 标题为"（v2）"；
  - `TRACK0_ZERO_COST_RUNBOOK.md`、`framework_study/ORDER_CHECK_ADDENDUM.md`、`benchmark_audit/EXTRA_PREREG.md` 都存在。
- 按顺序通读：
  1. `CLAUDE.md`
  2. `EXTRA_EXPERIMENTS_MASTER.md`
  3. `TRACK0_ZERO_COST_RUNBOOK.md`
  4. `framework_study/ORDER_CHECK_DESIGN.md`
  5. `framework_study/ORDER_CHECK_ADDENDUM.md`
  6. `framework_study/ORDER_CHECK_RUNBOOK.md`
  7. `benchmark_audit/EXTRA_PREREG.md`
  8. `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md`
- **文件冲突时的优先级**：预先登记（`ORDER_CHECK_DESIGN.md` v1.0 优先于 `ORDER_CHECK_ADDENDUM.md` v1.1；`EXTRA_PREREG.md`）> 运行手册 > 总表 > 本 prompt。发现冲突就记进对应手册的偏离记录。

## 2. Step 0：环境与余额
- `curl -s 127.0.0.1:8787/v1/budget`，按总表第二节核对 `remaining_usd`：
  - ≥ $365：全部执行；
  - $305–365：只执行 Track 0–2，Track 3 推迟并报告；
  - < $305：停下报告，不要自行缩减任何 Track。
- 核对 `cache/llm_cache.sqlite` 存在、`framework_study/results/` 中 36 个 S4 输入文件齐全、`benchmark_audit/results_v2_packed/` 中 49 个 `*.contexts.json.gz` 齐全。

## 3. 逐个 Track 执行，不跳步

**Track 0（$0）**：按 `TRACK0_ZERO_COST_RUNBOOK.md` 完成 0.1 拒答转移分解、0.2 T=0 空记忆基线、0.3 早期检查点 ΔR。每项的复现检查都要通过。写进 FINDINGS，独立 `git commit`。

**Track 1（约 $16）**：严格按 `framework_study/ORDER_CHECK_RUNBOOK.md` 第 1 → 10 步执行。
- 第 1 步：7 个文件齐全；`git diff 4ef3baa` 对登记文件无输出；还没有任何 R / L / empty 结果文件。
- 第 4 步 S0：`cache hits` 和 `belief reproduced` 均 ≥ 0.99。
- **第 4.5 步**：按登记附录新建 `order_empty.py`、`analyse_order_addendum.py`、`state_by_answer_order.py`，只用合成数据或 O 臂数据测试，**在任何 R / L / E6 调用之前单独提交**，然后跑 E6。
- 第 5、6 步：Tier 1 与 Tier 2–3，429 补齐到 `0 calls`。
- 第 8 步：`analyse_order.py`、`analyse_order_addendum.py`、`state_by_answer_order.py` 各只运行一次。
- 第 9、10 步：判定写进 FINDINGS §18.1，更新台账，独立 commit。
- 判定为 D3 时：在 §18.1 开头写"需要 PI 决定"，照常完成提交，**继续执行 Track 2**。D3 只暂停与论文有关的步骤。

**Track 2（约 $273，全量）**：严格按 `benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md` 实验 A 执行。
- 顺序：A1 解压（`verify` 为 0）→ A2 新建 4 个脚本 → **A2.5 S0 一致性检查**。
  - 用 Qwen 重建全部 49 个配置的请求，缓存命中和复现率都要 ≥ 0.99；分析脚本要复现 Qwen 的已发表数值。
  - **S0 不通过，不得发出任何 Llama 调用。**
- 然后按阶段 2-0 → 2-1 → 2-2 → 2-3 → 2-4、2-5 执行。每个阶段前：
  1. 查余额，满足手册 A0 的余额门槛；
  2. 跑 dry-run，不超过该阶段的门槛。
- 阶段 2-0 结束后先计算并记录泄漏门槛 L0 和据此确定的主分层，**此时不看任何系统结果**。
- 并发：短上下文 `--workers 16`；raw_rag、`@thr64k`、`full_history`、长上下文对照 `--workers 6`。同一时间只运行一个付费进程。
- 全部阶段完成后，`analyse_second_reader.py` 只运行一次，按 `EXTRA_PREREG.md` §A 逐条判定 SR1–SR9。更新台账，独立 commit。

**Track 3（≤ $60）**：严格按同一手册实验 B 执行。
- 必须使用 `longmemeval_s_cleaned.json`，禁止用 oracle 文件替代。
  - **PI 授权**：如果本机没有该文件，可以从 HuggingFace 数据集 `xiaowu0162/longmemeval-cleaned` 下载这一个文件，不下载其他文件。下载后记录大小和 sha256。
- B1：与审计所用的 `longmemeval_oracle.json` 逐题核对一致性。
- B2：按 `EXTRA_PREREG.md` §B.1 生成 seed=2026 的 120 题子集，**子集和脚本先提交**。
- B3：8 个系统各试跑 2 题，按实测花费外推。外推 ≤ $60 且 ≤ (剩余 − $15) × 70% 才正式运行。
- B4：正式运行，`analyse_lme.py` 判定 LB0–LB4，打包上下文，更新台账，独立 commit。

## 4. 必须遵守的硬规则
- 所有 Bedrock 请求只走 `infra/llm.py` 和 `http://127.0.0.1:8787/v1`；运行期间绝不重启代理、不碰凭证；遇 `BudgetExceeded` 或 HTTP 402 立刻停止并报告。
- 任何预计花费 > $2 的运行，先 `--dry-run` 核对；后台任务用 `nohup` 写日志，轮询用 `tail -n 20` 和 `pgrep`，不用 `tail -f`。
- 禁止覆盖已有的 Qwen 主实验产物和 `framework_study/results/` 中已有文件。
- 禁止修改 `ORDER_CHECK_DESIGN.md`、`ORDER_CHECK_ADDENDUM.md`、`EXTRA_PREREG.md` 及其登记脚本。
- 禁止修改任何 `paper*` 目录。
- 触发任何手册里的停止条件（S0 < 0.99、阶段 dry-run 超门槛、余额不足、LongMemEval 外推超标等）时，立刻停下，记进对应手册的偏离记录，并向我报告。
- 每个 Track 完成后只在本地 `git commit`，不要推送到任何远程。

## 5. 汇报内容
全部完成后，或中途触发停止条件时，向我汇报：
1. **每个 Track 的实际花费**；Track 2 按阶段列出；以及最终 `remaining_usd`。
2. **关键统计与判定**：
   - Track 0：低 CPA 组内拒答的分摊份额；两种基线下 PCS 的最大差；各系统最后一个可判定检查点的 ΔR。
   - Track 1：E1 的 π 与 D1/D2/D3、E2 的 N-*、E3 / E3+、E4a / E4c、E6、E7 的主要数字。
   - Track 2：L0 与主分层；SR1–SR7 的判定；SR8、SR9 的数值。
   - Track 3：LB0–LB4。
3. **每次 commit 的 hash。**
4. **是否出现偏离**，以及各手册"阶段记录"中的补跑次数和最终缺行数。
