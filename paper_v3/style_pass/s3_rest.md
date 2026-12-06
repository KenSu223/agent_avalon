# §3 其余小节的逐句模仿：对照表（2026-12-03）

改之前的 §3（含已改好的 §3.3）保存在 `s3_before_rest.tex`；§3.3 的对照表见 `s3_3.md`。

这次只改写法，不改论断，3.5 节的红色占位也没动。

范文的句子只转述做法，不抄原文。出处：

- #1 第 4–7 页（3.2–3.4、4.1 节）；
- #2 第 7–8 页；
- #6 第 4–5 页。

## 3.1 A memoryless reader answers many memory questions

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| Table 1 shows what the reader answers with an empty memory. | #1 3.4 节：先提出问题，再说怎么检验（把图像去掉、看模型怎么答）。 | **We first ask what the reader answers when memory holds nothing, the memory analogue of a question-only baseline.** |
| … 13% of LongMemEval, 15% of LoCoMo, and between 35% and 45% of MemoryAgentBench's retrieval subsets … | #1 3.2 节：只给两个极端值。 | … a large, benchmark-dependent share of questions (Table 1), **from 13% of LongMemEval to 45% of EventQA** … |
| … is guessed 1% of the time, as a subset that requires memory should be. | #6：用必然水平（随机水平）作参照。 | … **behaves as a memory test should**: the reader guesses 1% of it. |
| … scores 1% on LoCoMo and 4% on LongMemEval, because it declines rather than guess. | 每个论断只留一两个数字。 | … declines most LoCoMo questions and scores 1%; on RULER-QA1 it answers anyway and scores 35%. |
| （原版没有解读句） | #1 3.4 节末："These results suggest that …" | **These results suggest that a benchmark rewards guessing to the extent that its answers are plausible and its protocol lets the reader answer anyway.** |

## 3.2 On RULER-QA1, most memory scores are guesses

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| Table 2 gives our primary observation. | #1 3.2 节："Our primary observation is …"，把结论直接放进第一句。 | **Our primary observation is that on RULER-QA1 most memory scores are guesses** (Table 2). |
| … its raw accuracy of 0.35 is the reader guessing, and its CPA is 0.02. | 表里已有的数字不在正文重复。 | … and its raw accuracy of 0.35 is the reader guessing. |
| … Mem0 (append-only) reaches 0.70 and raw retrieval 0.46. | 同上。 | Only the systems that keep the document's content, Mem0 (append-only) and raw retrieval, answer many prior-resistant questions. |
| Raw accuracy thus spreads systems that store almost nothing over a 20-point range, a spread that reflects how the reader responds … | #1 3.2 节的解读句"These results indicate …"，并指向下一节。 | **These results indicate that**, on this subset, raw accuracy ranks systems that store almost nothing by something other than memory; §3.3 shows what it is. |
| LoCoMo is milder. CPA ranges from 0.05 (Codex) to 0.52 (raw retrieval) and … | #1 3.2 节：换一个设置重复，"we observe the same …"。 | **We find the same direction on LoCoMo, but a milder effect**: CPA orders the systems much as raw accuracy does (τ_b = 0.94). |
| … reaches a CPA of 0.68, +0.17 [+0.13, +0.20] above the best memory system (0.51). | 只留最必要的数字。 | … reaches a CPA of 0.68, against 0.51 for the best memory system. |

## 3.4 Unanswerable items reward forgetting

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| Among memory systems, those that remember least score highest …: Aider reaches 0.86 and raw retrieval 0.55, and … | #1 3.2 节的"we find"；#2 第一个发现：点名一个具体系统。 | **We find that** the systems that remember least score highest on this category: **Aider, whose summaries keep almost nothing**, reaches 0.86, and … |
| Memory-poor systems score between 0.10 and 0.15, raw retrieval scores 0.32, and the index rises with CPA (ρ = +0.73). | 每个论断只留一两个数字。 | Youden's index removes this reward …, and it rises with CPA (ρ = +0.73). |
| Averaging … therefore rewards the systems that remember least. | #2 第一个发现末句："旧基准可能给出误导的图景"。 | 不变。 |

## 3.5 Compaction deletes both versions alike（已写好的存储部分）

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| Memory content does not drift toward the prior. | #1 4.1 节：先提出一种可能的解释，再写"如果它成立，就应该看到 Y"，最后报告结果。 | **One way the prior could enter is through storage: compaction might rewrite memory toward it. If so, the retention gap ΔR would be positive, or I items would be flipped into C. We find neither.** |
| … flipped into C at most 0.012 and 0.004 more often … | 只留一个数字。 | … at most 0.012 more often than the reverse. |
| The one exception is LlamaIndex … (ΔR = +0.072 [+0.021, +0.124]; Appendix F). | #1 3.2 节："We note one exception …"。 | **We note one exception**: … (ΔR = +0.072, with an interval excluding zero; Appendix F). |
| … as the neutral rewrite deletes 0.30 of items with Qwen and 0.94 with Llama, but … | 次要数字移出正文。 | How much a system deletes depends on the model, but systems rank alike in retention … (ρ = 0.95). |

## 3.6 Less frequent compaction raises memory but not the inflation

| 原版 | 范文的做法 | 新版 |
|---|---|---|
| Products compact when the context grows long, not after every chunk. With compaction triggered only … | #1 3.2 节：先交代"本文一直用的是 X"，再说"我们也用 Y 验证了一遍"。 | **Throughout, summary systems compact after every chunk, far more often than products …. We therefore repeat the RULER analysis with compaction triggered only when …** |
| … with every gain's interval excluding zero. The near-empty summaries … | 把结论接在数字后面，用冒号连接。 | … to between 0.28 and 0.37**:** the near-empty summaries of Table 2 are largely a product of frequent compaction. |
| The inflation persists. | #1 3.2 节："we observe the same …"。 | **We observe the inflation again.** |
| … the exception is Codex on RULER-QA1 (+0.13 [−0.06, +0.33]). | "We note one exception"；区间只说含不含 0。 | **We note one exception**, Codex on RULER-QA1, whose interval includes zero. |
| …, which holds a strong prior on only 161 items, … Across the 5 system–checkpoint cells …, ΔR = +0.04 [−0.04, +0.12]. | 次要数字移出正文；区间只说含不含 0。 | …, which holds a strong prior on far fewer items, …; where deletion is not saturated, ΔR = +0.04, with an interval that includes zero. |

**3.6 里有意没压缩的数字**：inflation 两端的数值（QA1 +0.13 到 +0.24，QA2 +0.49 到 +0.64）原样保留。QA1 上的 inflation 可能全部来自难度差，这个问题还没解决（见 `SECTION_LOG.md`）。在它解决之前，不把这里的证据写得更含糊。

## 前后对比（按源文件统计，不含图表）

| | 词数 | 每百词数字 | 以 We/Our 开头的句子 |
|---|---|---|---|
| 原版 §3（两次改写之前） | 1,158 | 8.5 | 2% |
| 新版 §3 | 1,270 | 4.3 | 19% |

正文现在约 7.3 页，结论在第 8 页上部。补上图 3 和 3.5 节的数字后，预计约 7.7 页。

## 移出正文、要放进附录的数字（不含 §3.3 的，那些见 `s3_3.md`）

| 数字 | 去处 |
|---|---|
| 3.1：LoCoMo 15%、QA1 35%、QA2 43% 的预期猜中率；LongMemEval 允许拒答时 4% | 表 1 里已有 |
| 3.2：Mem0 (update) 的 CPA 0.02；Mem0 (append-only) 0.70；原始检索 0.46；LoCoMo 的 CPA 范围 0.05–0.52 | 表 2 里已有 |
| 3.2：全部历史比最好的系统高 +0.17 及其区间 | 附录 E |
| 3.4：原始检索在第 5 类上 0.55；记忆空的系统 J 为 0.10–0.15；原始检索 J 为 0.32 | 附录 E |
| 3.5：ΔF 在 Llama 下的 0.004；LlamaIndex 的区间；中性改写的删除率 0.30 和 0.94 | 附录 F |
| 3.6：Codex 的差距及区间；弱压缩模型的强先验条数 161、5 个格子、ΔR 的区间 | 附录 B、F |
