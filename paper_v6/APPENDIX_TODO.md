# 附录待补内容（Overleaf 版，2026-12-10 起）

正文改稿时从正文挪走、或者正文指向附录但附录还没写的内容。写附录时逐条补上，数字都由脚本从结果文件生成。
规则：附录里同样不出现预注册、登记、判定阈值、偏离、Holm 这类字样。

## 从正文挪到附录的内容

| 去向 | 内容 | 来源 |
|---|---|---|
| D 分数检查 | 空记忆的 forced accuracy − ĝ：LongMemEval、LoCoMo、MemoryAgentBench 在 `\floorMaLme`–`\floorMaLocomo` 之间（正文只说"接近零"） | `numbers.tex` 现有宏 |
| ~~D 分数检查~~（2026-12-10 PI 决定全文去掉 PCS，此条作废） | PCS 与评判编码的保留率的校准：顺序平衡后 MAE Qwen 0.012、Llama 0.020；常数 ½ 的 PCS½ 与之相当（写成"在平衡的二选一设计上，实测先验与常数 ½ 表现相当"） | `framework_study/results/order_analysis.json` E3、`order_addendum_analysis.json` E3plus |
| E 完整重评表 | 阈值压缩下的膨胀差距：Codex 在 RULER-QA1 上是 14 对里唯一区间含 0 的 | `numbers.tex` 的 `\xCodexThrGap*` |
| E 完整重评表 | **原正文表 2**（12 个系统 × RULER-QA1/LoCoMo 的 Raw 与 CPA）。2026-12-10 正文改用图 2（`figures/fig_rescore.pdf`），表格整张移到这里；生成代码在 `paper_v6/latex/scripts/make_exhibits.py`（`tab_rescore_main.tex`） | `method/results/protocol_analysis.json` |
| E 完整重评表 | 阈值压缩的细节（原 §3.6，新 §3.1 第 3 段只留 CPA 区间）：每个摘要系统在 RULER-QA1 上压缩 `\xThrCompactionsQaOne` 次；CPA 从至多 `\xThrChunkCprMax` 升到 `\thrCprMin`–`\thrCprMax`；膨胀差距 QA1 `\xInflGapQaOneLo`–`\xInflGapQaOneHi`、QA2 `\xInflGapQaTwoLo`–`\xInflGapQaTwoHi`，`\inflPairs`/`\xInflConfigs` 对可靠；只给证据时的难度差 QA1 `\vDiffGapQaOne`、QA2 `\vDiffGapQaTwo`；QA2 的 CPA 仍至多 `\xThrQaTwoCpr` | `numbers.tex`、`generated/extra_numbers.tex`、`generated/extra_v6.tex` |
| E 完整重评表 | LoCoMo 的 CPA 范围 `\xCodexLocomoCpa`（Codex）到 `\xRagLocomoCpa`（原始检索）；完整历史 CPA `\vFullHistCpa`（正文只在图 2 里画线） | `protocol_analysis.json`、`scripts/full_history_cpa.py` |
| A 或 D | PrefEval：偏好是为违背默认行为而写的，空记忆的默认回答只符合 `\xNatPref`（原 §3.1 第 2 段，新 §3.1 删去） | `paper_scratch/emami/scripts/make_numbers.py` |
| E 完整重评表 | 两种触发方式合并后拒答相关仍成立：ρ = `\xRThreeQaOne`、`\xRThreeQaTwo` | `numbers.tex` |
| E 完整重评表 | 第二个读题模型（Llama-3.3-70B，同样的记忆上下文）：三个子集上的拒答相关和区间；两读题模型排序一致（τ_b）；PCS 绝对值跨读题模型可差约 0.2 | `method/results_llama/second_reader_analysis.json` |
| E 完整重评表 | 低 CPA 组里拒答占分差的份额（LoCoMo 约 0.15，两个 RULER 子集 > 1 及其解释） | `method/results/abstention_transitions.json`、`method/results_llama/abstention_transitions.json` |
| E 完整重评表 | LongMemEval 120 题子集 × 8 系统的表；完整历史与 raw retrieval 的差（forced CPA −0.19，区间在 0 以下）；完整历史约 12.4 万 token，LoCoMo 约 2.9 万 | `method/results_lme/lme_analysis.json`、打包的上下文 |
| F 受控实验分系统 | 可判定检查点的规则（删除 ≤ 70%）；每个系统 × 检查点的 ΔR 表；Qwen 第 4 个检查点上 codex、anthropic_api 略偏 I 的两个单元（删除率 0.84、0.81，不可判定，必须列出）；LlamaIndex 的具体数字 | `framework_study/results/retention_by_ckpt.json` |
| F | 翻转不对称最大 `\dFQwenMax`；复述对照的比例（`\xVthreeLo`–`\xVthreeHi`、`\xVthreeRev`）；跨家族保留率排序 ρ = `\rhoRetFam`；弱压缩模型 Llama-3.1-8B 没有可靠的先验导向删除 | `numbers.tex` 现有宏 |
| F | 顺序平衡的细节：各系统 ΔK（O、R、平均）；位置成分 π（Qwen 0.044、Llama 0.029），空记忆下的 π（0.050、0.033）；题干与选项行的分解；无先验对照（Qwen 写位置解释，不贴 N-pos/N-mixed 标签；Llama 空记忆时 10 题里 9 题选排在前面的） | `order_analysis.json`、`order_addendum_analysis.json` |
| F | 按记忆状态的回答表（顺序平衡）：删除条目答对 0.95 / 0.05，和空记忆回答一致 94–97%，送达的 I 被推翻 0.7% / 2.3%；更新：总差 0.50 / 0.55，丢失时 0.91 / 0.90，保留时 ≤ 0.003；检索系统保留层 +0.04–0.06 | `state_by_answer_order.json`、`order_addendum_analysis.json` E4c |
| G（已改名 Pairwise rank comparisons） | 原始准确率与 CPA 之间没有确认的排名反转；反转的定义 | `numbers.tex` 的 `\confirmedRev` 等 |
| H 例子 + 人工审阅 | 每对 2 人、共 5 人；各项检查的通过率上下界（按类型）；一致性；有效条目上的敏感性分析（顺序平衡 ΔK、更新、校准、检查点保留率都不变） | `human_validation/results/pair_review_formal-1_*` |

## 正文已删、不再出现的内容

- PCS（prior-corrected score）：2026-12-10 PI 决定去掉，它不支撑任何主要论断。摘要、引言、§2 的定义和公式、Discussion 建议 (2) 里都已删除；附录也不再写 PCS。
- 旧 §3.3 的 LlamaIndex 强制后 CPA 增益（`\xLiQaOneCpaGain`）：正文只在 §2 留一句理由（native 协议会压制有证据的回答），数字放附录 E。

- "Hypotheses and decision rules were registered before the runs"、"primary tests are Holm-corrected"（PI 2026-12-10：论文里不提预注册；Holm 未实际使用）。
- 旧 §4.2 第 3 段（意思已并入 §4.3 第一句）。

## 还缺的信息（只能由 PI 提供）

- 5 位审阅者的背景、招募方式、报酬（Ethics 段需要）。
