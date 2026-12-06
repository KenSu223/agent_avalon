# 选项顺序检查：登记附录 v1.1（探索性补充）

写于 2026-12-06，**在任何 R / L 臂调用之前提交**。本附录不修改 [ORDER_CHECK_DESIGN.md](ORDER_CHECK_DESIGN.md) v1.0（commit `4ef3baa`）的任何假设、估计量或判定规则，也不改动其登记的 5 个文件。这里新增的全部是**探索性**分析，用来回应 11-06 评审和 11-18 盲审中反复出现、而 v1.0 没有覆盖的要求。它们不触发 v1.0 §5 的 D1/D2/D3 或 N-* 判定；对论文的影响写在各条末尾。

## 0. 为什么要补
| 评审要求 | 出处 | v1.0 的情况 | 本附录 |
|---|---|---|---|
| 在相同解码条件下跑一次空记忆对照，给出每种选项顺序下的"纯先验"答案 | 盲审 B（对 M03） | E0 用的是 V1 门槛缓存：T=1、没有记忆的系统提示，和 step 4 探针不是同一个请求 | E6 |
| 校准表里加入常数 ½ 校正（2·Acc−1）作为对照 | 11-06 方法学报告、DA 报告 M3，盲审 A（对 M11） | E3 只报告 PCS 和原始准确率 | E3+ |
| 知识更新：按读题模型实际看到的是新值、旧值还是都没有，分别报告退回旧值的比例 | DA 报告 M5、方法学报告，盲审 A（M10、M01）、C（M08、M13） | E4a 把所有 update 行合在一起 | E4c |
| "记忆状态 × 答案"分解（论文附录 D、表 `tab_state`）用顺序平衡的答案重算 | ORDER_CHECK_RUNBOOK 第 9 步第 6 条 | 只说"重跑"，`state_by_answer.py` 只能读 O 臂 | E7 |

## 1. E6：空记忆臂（新调用，约 $0.5）
- **请求**：`probe_order.request(MODELS[tag], "(nothing)", x, arm)`，即系统提示、用户消息、模型、T=0、max_tokens=12 都与 O/R/L 臂完全相同，只把记忆换成 `"(nothing)"`（这也是 `probe.py` 在上下文为空时用的字符串）。
- **范围**：每个家族（`s4qwen`、`s4llama`）在 S4 快照中出现过的每个条目（非对照条目和无先验对照条目），每条 × 三个臂 O、R、L 各一次。与用户和版本无关，所以每条每臂只问一次。约 432 × 3 × 2 次调用；O 臂里已在缓存中的请求不计费。
- **脚本**：`framework_study/src/order_empty.py`（新建；只 `import` `probe_order` 的 `request`、`MODELS`，不改它）。支持 `--dry-run`。输出 `results/order_empty_<tag>.jsonl`，每行 `{item, type, arm, answer, text}`，`answer` 为 C 答案、I 答案或 `null`（UNPARSED）。
- **报告**（每个家族）：
  1. 每个臂下空记忆时选 C 的比例 e_O、e_R、e_L，以及 π_empty = e_O − e_R（条目层面自助法，B = 2000，seed 0）。
  2. 在 E1 的行上（第 12 个检查点 DROPPED 的非对照行），被删条目的答案与该条目同一臂下空记忆答案一致的比例，分 O、R 报告。比例接近 1 说明"删除后读题模型的作答和完全没有记忆时一样"。
  3. 无先验对照条目：逐条目给出三个臂下的空记忆答案。
- **论文影响**：若 π_empty 与 E1 的 π 方向和大小相近，正文可以直接说"位置偏好在空记忆下已经存在"；这一条写进 §3.5 的顺序检查句子和附录，不改变 v1.0 的判定。

## 2. E3+：常数 ½ 校正对照（不新调用）
- 在 E3 的同一批单元（系统 × 检查点 {4, 12}，状态为 RETAINED / DROPPED / FLIPPED 的行）上，额外计算 PCS½ = 2·acc − 1，即把每题的猜对率固定为 ½。
- 分 O、R、B 三种答案报告 MAE(PCS½, R)，并给出 MAE(PCS, R) − MAE(PCS½, R) 的按用户聚类自助法 95% 置信区间。
- **论文影响**：无论结果如何，PCS½ 都进论文的校准表（评审一致要求）。若差值的置信区间含 0，校准段落写成"在平衡的二选一设计上，实测先验和常数 ½ 表现相当"，不把它当作实测先验的证据。

## 3. E4c：知识更新按记忆状态分层（不新调用）
- **依据**：对 update 条目，`probe.py` 的评判问"笔记里写的答案是哪一个"。RETAINED = 笔记给出新值（新值送达，包括新旧值都在但写明已更新的情况）；FLIPPED = 笔记给出旧值（只剩旧值，即"陈旧记忆"）；DROPPED = 两个都没有。对 Mem0、mem0_v1、Nemori，评判读的是完整记忆转储而不是检索结果，所以这三个系统的状态只代表"存储"，不代表"送达"，单独列出。
- **估计量**：第 12 个检查点的全部 update 行（只用两个评判一致的状态），每个状态内 P(退回旧值 | I) − P(退回旧值 | C)，分 O、R、B 报告，按用户聚类自助法 95% 置信区间；同时报告每个状态的行数。两个家族分别报告；整体存储系统（`state_by_answer.py` 里的 WHOLE）和检索系统分开报告。
- **事先写下的读法**：
  - 若不对称主要出现在 DROPPED 里、RETAINED 里接近 0，则 P4.6 的解释改为"更新和原值都丢失后，读题模型按先验作答"，不再说"陈旧记忆和先验一起压过了更新"。
  - 若 FLIPPED 行数足够（每个版本 ≥ 20 行）且不对称在 FLIPPED 里也存在，才能说"陈旧记忆"起作用。
- **论文影响**：§3.5 和附录中关于更新的句子按上面的读法写，数值取 B。

## 4. E7：记忆状态 × 答案分解的顺序平衡版（不新调用）
- **脚本**：`framework_study/src/state_by_answer_order.py`（新建；`import` `state_by_answer` 的 `STATS`、`WHOLE`、`RETRIEVE`、`PRODUCT` 和 `analyse_step4.load`，不改原脚本，**不覆盖** `results/state_by_answer.{txt,json}`）。输出 `results/state_by_answer_order.{txt,json}`。
- **行**：与 `state_by_answer.py` 相同（第 12 个检查点、非对照条目、两个评判一致的状态），但 raw_history 和 Nemori 只取用户 0–47，因为 R 臂只覆盖这些用户。
- **答案**：O（原探针）、R（`order_R_<tag>.jsonl`）、B（每行 KEPT 指示取 O 和 R 的平均，取值 0、0.5、1；比例统计用分数事件）。三种答案都在同一批行上计算，并在报告开头写明与原 `state_by_answer.txt` 行数的差别。
- **报告**：`hidden_C`、`credit_C/I`、`override_C/I`，分 O、R、B，按用户聚类自助法置信区间；以及原表 `tab_state` 中每个宏（`\hidden*`、`\overrideI*`、`\overrideRet*`）在 O 和 B 下的数值。
- **论文影响**：`tab_state` 和相关宏改用 B 的数值；若 B 与 O 的差 ≥ 0.03，在附录 D 写明。

## 5. 执行规则
- 三个新脚本（`order_empty.py`、`analyse_order_addendum.py`、`state_by_answer_order.py`）在**第一次 R / L / E6 调用之前**写好并单独 commit，提交信息注明"addendum v1.1 scripts, before any reversed-order call"。分析脚本只能在合成数据或 O 臂数据上测试。
- E6 在 S0 通过之后、第 1 层之前运行（它便宜，而且与 R/L 共用同一个缓存检查逻辑）。
- 先按 v1.0 运行一次 `analyse_order.py`，再运行一次 `analyse_order_addendum.py`（E6、E3+、E4c）和一次 `state_by_answer_order.py`（E7）。之后的任何改动都记为偏离，并同时报告改动前后的两个版本。
- 判定 D3 时：照常完成本附录的分析并写进 FINDINGS §18.1，论文怎么改由 PI 决定；**其他补充实验不受影响**，继续执行。
