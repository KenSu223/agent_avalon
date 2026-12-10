# 补充实验预先登记的附录：LongMemEval 提问日期与 ĝ、R_D5 的重测（Track 3；2026-12-07）

**在任何重测调用和任何 LongMemEval 系统调用之前提交。**本附录不修改 [EXTRA_PREREG.md](EXTRA_PREREG.md) 的估计量和 LB0–LB4 判定规则，只规定 Track 3 用哪一套 ĝ 和 R_D5。

**决定的来源**：
- B1 触发停止条件后（运行手册偏离记录，2026-12-06），PI 选择方案 2：在 S 版日期下，对 120 题子集重测闭卷 ĝ 和 R_D5。
- 这个决定由 PI 在另一个会话（agent-avalon-c2）中作出，再转达到执行本实验的会话；不是在本会话中直接收到的。
- 转达中引用的数据都已在本会话中独立核实（§0）。

## 0. B1 的发现（已核实）
- 500 题中 question_id、question、answer、question_type **全部一致**，只有 question_date 不同。
- 原因：oracle 文件和 S 文件各有自己的时间线。
- **S 文件大体自洽**：
  - 提问日期减最后一段对话日期，中位数 +0.15 天；
  - 424/500 题的提问日期不早于最后一段对话；
  - 只有 44/500 题早于最晚的证据对话，差距都不到 1 天（最小 −0.99 天）。
- **用 oracle 日期时**，有 142/500 题的提问日期早于 S 版里所问的证据对话。
- Track 3 测试时，读题模型看到的是 S 版日期（作答 prompt 为 `Current Date: <S question_date>`），所以 ĝ 和 R_D5 也应在 S 版日期下测。

## 1. 重测设计（与原审计相同，只换提问日期）
- **条目**：B2 子集中的 90 道可答题。
  - 子集仍按 EXTRA_PREREG §B.1 的算法、用审计已有的 R_D5 生成；分层只用于分配名额。
  - B1 中只有 question_date 不一致的题不剔除；其他字段不一致的题仍按 §B.1 剔除（本次为 0 题）。
- **题目文本**：`Current Date: <S question_date>\nQuestion: <question>`，与 `closed_book.load_lme` 的格式相同。
- **闭卷抽样**（用于 R_D5，设计同审计）：
  - Qwen3-235B 6 次：F0_T0（`FORCED_SYS`，T=0，max_tokens=150，同 `closed_book.py`）、F1_T0、F2_T0、F0_T1_s1–3（同 `prior_draws.py`）；
  - Llama-3.3-70B 1 次：F0_T0（同 `closed_book.py`）。
- **评测 prompt 抽样**（用于 ĝ）：Qwen3-235B，E_T1_s1–3（同 `prior_draws.py --variant eval`）；再按 `reask.py evalprior` 追问，得到 g''。
- **评判**：`common.judge_rows`，即 `get_anscheck_prompt(question_type, ...)`，模型 `openai.gpt-oss-120b-1:0`。
- **定义**：
  - **R_D5(S)** = 上述 7 次抽样都答错（与 `D5_union_all` 的定义相同：Qwen 全部抽样加 Llama F0_T0）；
  - **ĝ(S)** = 3 次评测 prompt 抽样的平均；**ĝ''(S)** = 追问后的平均。
  - Track 3 的分析（LB1、PCS、CPA 的分层）都用 R_D5(S) 和 ĝ(S)。
- **脚本**：`method/lme_prior_sdate.py`。先 dry-run 和 `estimate_cost`，再把一行记进 COST_LOG。预计约 $1。
- **输出**：`method/results_lme/prior_sdate_*.jsonl`。

## 2. 描述性对照（不作判定）
同一批 90 题，并列报告：
- oracle 日期下的 ĝ 和 R_D5（已有数据，免费）；
- S 日期下的 ĝ 和 R_D5。

内容包括均值、逐题差异、分层变动的题数，用来说明提问日期的影响，结果写进 `lme_analysis`。

## 3. 不变的部分
- 论文审计表中 LongMemEval 的数字仍用 oracle 版，不改。
- 新结果只用于 Track 3 的附录分析。
- B2–B4 的其他规定（子集先提交、试跑外推与门槛、LB0–LB4）不变。
