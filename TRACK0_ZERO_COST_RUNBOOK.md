# Track 0：零成本补充分析（不调用任何模型）

写于 2026-12-06。三项分析都只读已提交的结果文件，不发任何 Bedrock 请求，可以在 ubuntu 或 Mac 上运行。它们回应 11-06 评审和 11-18 盲审中反复出现、但 Track 1–3 都没有覆盖的要求。与选项顺序有关的两项（常数 ½ 校正、知识更新按记忆状态分层）放在 [framework_study/ORDER_CHECK_ADDENDUM.md](framework_study/ORDER_CHECK_ADDENDUM.md)，因为它们要等 R 臂的答案。

## 规则
- 只新建脚本和结果文件，不修改已有脚本，不覆盖已有结果，不修改任何 `paper*` 目录。
- 每项分析写完后先在已有数据上跑一遍并核对"复现检查"，通过后才算完成。
- 三项完成后单独提交一次（第 4 节）。

## 0.1 拒答转移分解
**评审要求**：盲审 A（对 M12）、C（对 M03）。摘要说"记忆差的系统之间，原始分差来自读题模型是否拒答"，但现有证据是"拒答率与强制作答提分的相关"，这测的是对指令的敏感度，没有把系统间的分差分摊给拒答。

**脚本**：`method/abstention_transitions.py`（新建），参数 `--res <结果目录>`（默认 `method/results`），`--out <输出前缀>`。Track 2 会用 `--res method/results_llama` 复用同一个脚本。

**数据**：`protocols_<bench>_<system>.jsonl`；拒答判定与 `protocol_analysis.abstention_lookup()` 完全相同（当前验证结果选的是 LLM 分类器，`abstention_llm.jsonl`）；分层用 `property_tests.prior_variants(...)["D5_union_all"]`。系统集合与 `protocol_analysis.load_protocols` 相同：主分析不含 `@thr64k` 和 `full_history`，这两类另列一个区块。

**定义**：每个可答题在每种协议下归为三类之一：C = 判为正确；X = 判为拒答且不正确；W = 其余（作答但错误）。
1. 每个基准（LoCoMo 第 1–4 类、RULER-QA1、RULER-QA2）× 系统，给出 π_A → π_F 的 3×3 转移计数，分"可被先验答对"和"抗先验"两层。
2. acc_F − acc_A 分解为四项：(X→C) + (W→C) − (C→X) − (C→W)，各除以题数。
3. **系统间分差的分摊**：acc_A = (1 − abst_A) × acc_commit_A，其中 acc_commit_A = 正确数 / 作答数。在低 CPA 组（CPA_F ≤ 0.05，与论文 §3.2 相同；某个基准上不足 4 个系统时改用 CPA_F 最低的 5 个系统并注明）内，把 log acc_A 的系统间方差分解为 var(log(1 − abst_A)) + var(log acc_commit_A) + 2·cov，报告拒答一项（加上一半协方差）所占份额，置信区间用与 `protocol_analysis` 相同的按簇自助法（B = 2000）。同时在全部系统上也报告一次。

**输出**：`method/results/abstention_transitions.{txt,json}`。

**复现检查**：每个系统由转移计数算回的 acc_A、acc_F、abst_A 与 `protocol_analysis.json` 中的数值一致（差 < 0.001）。

**对论文的影响**：§3.3 的说法改由分摊份额支撑。若低 CPA 组内拒答份额 < 0.5，把"differences track abstention"收窄为"对作答指令敏感"，相关性只作为"对协议的敏感度"报告。

## 0.2 T=0 空记忆基线（与评测解码一致）
**评审要求**：盲审 A（对 M06）、B（对 M05）。ĝ 来自评测 prompt 下 3 次 T=1 抽样，而系统打分用 T=0；评审要求在评分温度下也给出空记忆基线。

**数据**：`method/results/refsys_empty_F.jsonl` 已经存在：Qwen、强迫作答 prompt（`ANSWER_SYS_F`）、上下文 `"(nothing)"`、T=0，覆盖 LongMemEval 470 道、LoCoMo 1,540 道、MemoryAgentBench 900 道可答题。不需要新调用。

**脚本**：`method/greedy_baseline.py`（新建），参数 `--res`、`--refsys`，Track 2 用 Llama 的 `refsys_empty_F` 复用。
1. 每个基准和子集：ĝ 的均值、T=0 空记忆正确率 y0 的均值、两者逐题一致率（y0 对比 ĝ > 0.5）。
2. 每个系统 × 子集：分别用 g = ĝ 和 g = y0 计算 PCS_F，报告两者之差，以及两种基线下系统排序的 Kendall τ_b。
3. 抗先验层上 y0 的均值（即 T=0 下的泄漏率），与论文 §2.2 的泄漏上界并列。

**输出**：`method/results/greedy_baseline.{txt,json}`。

**复现检查**：用 g = ĝ 算出的 PCS_F 与 `protocol_analysis.json` 一致（差 < 0.001）。

**对论文的影响**：两种基线都写进附录。若所有系统 × 子集上 |PCS(y0) − PCS(ĝ)| ≤ 0.02，正文一句话说明；否则按子集报告两种 PCS，并把"与评测 prompt 匹配"的表述限定为 prompt 一致、温度不同。

## 0.3 早期检查点上的保留率差距
**评审要求**：盲审 C（对 M04）。第 12 个检查点上三个产品压缩提示已经删掉 93%–100%，两个版本都接近 0 时 ΔR ≈ 0 说明不了"哪个版本先消失"。

**脚本**：`framework_study/src/retention_by_ckpt.py`（新建；从 `analyse_step4` 导入 `load`、`contrasts`、`boot_users`、`ci`，不改原脚本）。
1. 每个家族 × 系统 × 检查点 {0, 4, 12}：删除率、C 和 I 的保留率、ΔR 及按用户聚类自助法 95% 置信区间（B = 2000，seed 0）。只用非对照条目和两个评判一致的状态，与 `analyse_step4.py` 相同。
2. 对每个单元标出"可判定"：删除率 ≤ 0.7。在可判定单元上套用 P4.1 的等价规则（ΔR 的 95% 置信区间落在 ±0.05 以内）。
3. 单列出每个系统"最后一个可判定检查点"的 ΔR。

**输出**：`framework_study/results/retention_by_ckpt.{txt,json}`。

**复现检查**：第 12 个检查点的 ΔR 及置信区间与 `step4_analysis.json` 一致。

**对论文的影响**：§3.5 "Compaction deletes both versions alike"只引用可判定单元；在每个系统都接近全删的检查点上，改为描述终态，不再作为删除过程的证据。

## 4. 提交

```bash
cd /home/ubuntu/agent_avalon/memory_prior
git add method/abstention_transitions.py method/greedy_baseline.py framework_study/src/retention_by_ckpt.py \
        method/results/abstention_transitions.txt method/results/abstention_transitions.json \
        method/results/greedy_baseline.txt method/results/greedy_baseline.json \
        framework_study/results/retention_by_ckpt.txt framework_study/results/retention_by_ckpt.json \
        framework_study/FINDINGS_AND_DIRECTION.md PLAN.md
git status --short
git commit -m "Track 0: abstention transitions, greedy empty baseline, retention by checkpoint (no model calls)"
```

把三项的主要数字和"对论文的影响"写进 `framework_study/FINDINGS_AND_DIRECTION.md` 新的一节，`PLAN.md` 完成日志加一行。

## 偏离记录
（执行时填写：日期、项目、现象、处理方式。没有偏离就写"无"。）

- **2026-12-06，路径**：
  - 现象：本机没有 `/home/ubuntu/agent_avalon/memory_prior` 目录，仓库根目录 `/home/ubuntu/agent_avalon` 就是项目目录。
  - 处理：所有命令在仓库根目录运行，第 4 节的 `cd` 相应改为仓库根目录。
- **2026-12-06，运行环境**：
  - 现象：旧代理机器已经停用，`/home/ubuntu/llm_infra/fw-env` 不存在。
  - 处理：在同一路径用 uv 重建，只装分析所需的包：Python 3.12.16、numpy 2.5.5、pandas 3.1.2、scipy 1.18.1。三项复现检查逐位一致，环境差异不影响结果。
- **2026-12-06，0.1 置信区间**：
  - 现象：手册写"与 `protocol_analysis` 相同的按簇自助法"，但 `protocol_analysis.analyse` 实际调用 `pcme.bootstrap_weights(n, B)` 时没有传入簇，即配对逐题自助法（seed 0）。另外 RULER-QA1 和 QA2 各只有一个文档，簇只有 1 个，按簇自助法没有定义。
  - 处理：主结果按代码实际做法，与 `protocol_analysis` 一致；LoCoMo（10 段对话）另报按对话聚类的区间作为敏感性分析。
- **2026-12-06，开始时工作区不干净**：
  - 现象：有本会话中重建预算代理时留下的未提交改动，PI 要求暂不提交：`CLAUDE.md`、`STATUS.md`、`COST_LOG.md`、`PIPELINE_STATUS.md`、`.claude/hooks/guard.py`，以及 `prompts/infra/` 下两个存档文件。都不是登记文件。
  - 处理：本 Track 的提交只 `git add` 第 4 节列出的文件和本手册，不包含这些改动。
