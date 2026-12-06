# 摘要和结论的逐句模仿：对照表（2026-12-03）

改之前的版本保存在 `abs_before.tex` 和 `concl_before.tex`。这次只改写法，不改论断。

范文的句子只转述做法，不抄原文。出处：

- 摘要：#3、#1、#6（HANS）的摘要，都在第 1 页；
- 结论：#8 第 8 页、#3 第 9 页、#6 第 9 页。

## 摘要（196 词 → 193 词，ACL 建议 200 词以内）

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| Agent memory benchmarks credit a memory system whenever … | — | 不变。 |
| When the answer is plausible, however, the reader's prior can supply it without any memory. | #3 第 2 句："However, such benchmarks may overestimate X by rewarding Y"，先点名基准的问题，再说原因。 | **Such benchmarks may overstate memory, however, by rewarding** what the reader can guess from its prior when an answer is plausible. |
| We estimate, for every benchmark question, whether …, then score … and correct … | #3 第 3 句："To investigate this, we created …, allowing us to separate …"，先说目的再说做法。 | **To separate the two**, we estimate whether the reader can guess each question …, score systems on …, and correct … |
| On RULER-QA1, most systems answer at most 5% …, although their raw accuracies reach 35%. | #3：一个数字对比（64% 对 27%）。 | 不变。 |
| Differences among these memory-poor systems … | — | 不变。 |
| With same-slot minimal pairs, one version agreeing with the prior and one contradicting it, we find that … : memory loss is blind to the prior, and the prior enters at read time. | #1："We investigate these results through a series of analyses … We find that the bottleneck … lies in …"，先说分析的目的，再给发现。 | **To locate where the prior enters**, we use same-slot minimal pairs that agree or conflict with the prior, **and find that** compaction deletes both versions alike while the agent fills the gap with the prior when it answers. |
| Benchmarks built from plausible facts therefore cannot see the facts … | #3 末句："These results suggest that …"；#6 末句："We conclude that …"。 | **These results suggest that** benchmarks built from plausible facts cannot see the facts an agent most needs to keep: those about its users that defy expectation. |

**删掉的**："memory loss is blind to the prior, and the prior enters at read time" 这个冒号后的总结。它和前半句"压缩对两个版本删得一样多，先验在作答时补上空缺"说的是同一件事，为了把篇幅控制在 200 词以内，删掉了重复的部分。

## 结论（81 词 → 94 词）

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| （原版直接从结论开始） | #8 第一句："In this work, we reexamine …"，先用一句话回顾本文问了什么。 | **In this work, we asked how much of an agent memory score is memory.** |
| Raw accuracy … across systems. Scoring the questions … separates the two. | — | 两句合成一句，用分号连接。 |
| Same-slot minimal pairs show that … | — | 不变。 |
| Memory benchmarks need questions that the prior cannot answer, because … | #6 末句："Overall, our results indicate that …"。 | **Overall, our results indicate that** memory benchmarks need questions that the prior cannot answer, because … |
