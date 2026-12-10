# paper_v4 改稿备忘（来自 2026-12-06/07 的补充实验）

给改稿 agent 的说明：本文件记录 PI 确认要写进论文的论点和写法。
- 每条都附上数字和来源文件；论文里的每个数字都要能追溯到这些结果文件。
- 补充实验的完整结果见 `framework_study/FINDINGS_AND_DIRECTION.md` §18.1（Track 1）、§20（Track 0）、§21（Track 2）、§22（Track 3）。

---

## 1. 核心论点的两层证据：写入与读取（PI 要求记录，2026-12-10）

把下面两层合起来写，正好对应论文的核心主张"出人意料的事实被遗忘，常识性的内容被保留"：
- **写入时**，我们测试的记忆设计里没有一个会保护反常识版本，有的（LlamaIndex）还偏向保留常识版本；
- **读取时**，任何删除的代价都几乎全部落在反常识事实上。

第二层不依赖"系统在写入时有偏向"，比单靠删除偏向更站得住。

### 1.1 写入层：各检查点的保留率（Track 0.3）
- 来源：`framework_study/results/retention_by_ckpt.{txt,json}`。
- 定义：ΔR = R_C − R_I，按用户聚类自助法 95% CI；"可判定" = 删除率 ≤ 0.7，按登记规则只引用可判定的单元。
- **在所有可判定的检查点上，没有任何系统显著地更多保留反常识（I）版本。**
- **低删除系统两个版本保留得一样**，ΔR 在 ±0.05 以内、等价性成立：mem0_v1、nemori、raw_history、Llama 下的 mem0、早期的 neutral_roll。
- **LlamaIndex facts 偏向保留常识（C）版本**，两个家族都如此：
  - Qwen：第 0 个检查点 +0.023 [+0.001, +0.047]，第 4 个检查点 **+0.068 [+0.021, +0.113]**；
  - Llama：第 4 个检查点 **+0.071 [+0.029, +0.114]**，第 12 个检查点 +0.072 [+0.021, +0.124]。
- **三个产品压缩提示：测不出差别，但不能说"一样"。**
  - Qwen 只有第 0 个检查点可判定：codex −0.014 [−0.065, +0.038]，anthropic_api −0.023 [−0.068, +0.021]，aider −0.015 [−0.065, +0.035]。置信区间超出 ±0.05，等价性没有建立。
  - Llama：codex 第 0 个检查点 +0.012 [−0.034, +0.061]；aider 和 anthropic_api 没有可判定的检查点。
- **反方向的数字必须在附录列出**：Qwen 第 4 个检查点（删除率 0.84、0.81），codex −0.035 [−0.069, −0.002]、anthropic_api −0.039 [−0.076, −0.002] 略多保留 I 版本。按规则这两个单元不可判定，不进正文结论；但不列出来会像挑数字。

### 1.2 读取层：被删条目由先验补回（Track 1，顺序平衡后）
- **被删条目的答对率**（E7，`framework_study/results/state_by_answer_order.json`，整份送达系统，B = 顺序平衡答案）：
  - 被删的常识条目答对 Qwen 0.954、Llama 0.953；
  - 被删的反常识条目答对 Qwen 0.045、Llama 0.046；
  - 原顺序 O 下是 0.977 / 0.025（Qwen）和 0.966 / 0.031（Llama）。
  - **删常识的事实几乎没有代价，删反常识的事实几乎必然答错。**
- **被删条目的作答与完全没有记忆时一致**（E6，`framework_study/results/order_addendum_analysis.json`）：一致率为 Qwen O 0.968 / R 0.938，Llama O 0.965 / R 0.950。
- **信念差距在顺序平衡后仍为 ΔK_B ≈ 0.91**（E1 合并：Qwen +0.907 [+0.893, +0.921]，Llama +0.910 [+0.895, +0.925]；`order_analysis.json`）。位置成分只有 π = +0.044 和 +0.029。
- **知识更新**（E4c，B 答案，整份送达系统）：
  - 退回旧值的不对称集中在 DROPPED 层：Qwen +0.910，Llama +0.904；
  - RETAINED 层接近 0：+0.003、+0.001。
  - 写法：更新和原值都丢失后，读题模型按先验作答。

### 1.3 建议的英文写法（§3.5 及相关段落）
> At every checkpoint where the comparison is decidable (≤ 70% deleted), no system retained the counter-prior version more often than the prior-congruent one. Low-deletion systems retain both alike (ΔR within ±0.05). The product compaction prompts are near zero but too imprecise to establish equivalence. LlamaIndex's fact extraction retains the congruent version more often in both families (+0.068 [+0.021, +0.113] and +0.071 [+0.029, +0.114] at checkpoint 4). No memory design we tested protects the surprising version. And because a deleted item is answered from the prior (0.95 vs. 0.05 correct for deleted congruent vs. counter-prior items, order-balanced), every deletion costs the counter-prior facts, not the congruent ones.

### 1.4 不要这样写
- 不要写"多数记忆系统会优先删掉反常识的事实"：写入层只有 LlamaIndex 有显著证据。
- 不要再说"Compaction deletes both versions alike"：对产品压缩提示，等价性没有建立。
- 保留率来自两个 LLM 评判的编码，评判 prompt 也是常识答案排在第一，它的顺序效应没有估计，写进局限。
