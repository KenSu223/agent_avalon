# Which ACL manuscript should be the base?

**Choose the Emami revision of `paper_v2` as the working manuscript.** Both of its blind readers gave it 4/5 overall and 4/5 for soundness. The from-scratch Fable Research Paper Composition manuscript also earned two overall 4s. Its soundness ratings were both 3.5. The first tie-break specified in advance therefore decides the choice. Fable Emami remains the strongest source for an opening example. [Emami revision](../../../paper_v2_rev/emami/main.pdf) · [Fable Research Paper Composition](../../../paper_scratch/rpc_fable/main.pdf) · [Fable Emami](../../../paper_scratch/emami_fable/main.pdf)

### Independent scores

The three clean-context Codex reviewers received randomized anonymous PDF/text packets. Two reviewers assessed each of seven from-scratch submissions, four revisions, and two project baselines. Each read the main argument and consulted the relevant appendices. The table gives both individual overall scores and the four means. Each rating uses half-point increments. At the individual-review level, 3 corresponds to Findings, 3.5 to borderline conference and 4 to conference. Overall mean determines rank, followed by soundness, editorial clarity, and excitement. There were no exact ties after those criteria. Seven pairs agreed exactly on overall and the other six differed by half a point. The detailed reports distinguish the concerns raised by each reader. [ARR scale](https://aclrollingreview.org/reviewform) · [Protocol](PROTOCOL.md) · [Locked ranking and input hashes](locked/RANKING.json) · [PDF identities and hashes](KEY.json)

| Rank | Manuscript | Blind ID | Two overall ratings | Overall | Soundness | Clarity | Excitement |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | [Emami revision](../../../paper_v2_rev/emami/main.pdf) | M06 | A 4 / C 4 | 4.00 | 4.00 | 3.75 | 4.00 |
| 2 | [Fable 5.2 · Research Paper Composition](../../../paper_scratch/rpc_fable/main.pdf) | M04 | A 4 / C 4 | 4.00 | 3.50 | 4.25 | 4.00 |
| 3 | [ML Paper Writing revision](../../../paper_v2_rev/mlpw/main.pdf) | M03 | B 4 / C 3.5 | 3.75 | 3.75 | 4.00 | 4.00 |
| 4 | [Supervisor chain revision](../../../paper_v2_rev/supervisor/main.pdf) | M12 | A 3.5 / C 4 | 3.75 | 3.75 | 3.50 | 4.00 |
| 5 | [Fable 5.2 · Emami](../../../paper_scratch/emami_fable/main.pdf) | M02 | A 3.5 / B 4 | 3.75 | 3.50 | 4.50 | 4.00 |
| 6 | [Research Paper Composition revision](../../../paper_v2_rev/rpc/main.pdf) | M05 | A 4 / B 3.5 | 3.75 | 3.50 | 4.00 | 4.00 |
| 7 | [Opus 5.5 · Emami](../../../paper_scratch/emami/main.pdf) | M07 | B 3.5 / C 3.5 | 3.50 | 3.50 | 4.50 | 4.00 |
| 8 | [Opus 5.5 · ML Paper Writing](../../../paper_scratch/mlpw/main.pdf) | M11 | A 3.5 / C 3.5 | 3.50 | 3.50 | 4.25 | 4.00 |
| 9 | [Opus 5.5 · Supervisor chain](../../../paper_scratch/supervisor/main.pdf) | M10 | A 3.5 / B 3.5 | 3.50 | 3.25 | 4.00 | 4.00 |
| 10 | [Opus 5.5 · No writing skill](../../../paper_scratch/noskill/main.pdf) | M01 | A 3 / B 3.5 | 3.25 | 3.25 | 4.00 | 4.00 |
| 11 | [Early prior-drift paper](../../../paper/main.pdf) | M09 | A 3 / B 3 | 3.00 | 3.50 | 3.25 | 3.50 |
| 12 | [Opus 5.5 · Research Paper Composition](../../../paper_scratch/rpc/main.pdf) | M08 | B 3 / C 3 | 3.00 | 3.00 | 3.75 | 4.00 |
| 13 | [Original evaluation paper (v2)](../../../paper_v2/main.pdf) | M13 | B 3 / C 2.5 | 2.75 | 2.75 | 3.50 | 3.50 |

### Where the Claude evaluations agree and disagree

The seven-paper historical panel consisted of Fable, Opus, and Sonnet. All seven archived anonymous PDFs match the current submissions in extracted text. The panel ranked each paper explicitly; its published order uses mean rank, with three Opus drafts tied for second. Our rank below is restricted to those same seven after the blind scores were locked. The last column compares overall means on the same ARR scale across different panels. [Seven-paper comparison](../../../paper_scratch/COMPARISON_FABLE.md) · [Original anonymous identities](../../../paper_scratch/blind_review2/KEY.json)

| Manuscript | Our rank / 7 | Claude rank / 7 | Our overall | Claude overall | Our minus Claude |
|---|---:|---:|---:|---:|---:|
| Fable 5.2 · Research Paper Composition | 1 | 6 | 4.00 | 3.33 | +0.67 |
| Fable 5.2 · Emami | 2 | 1 | 3.75 | 4.00 | -0.25 |
| Opus 5.5 · Emami | 3 | 2 (tie) | 3.50 | 3.67 | -0.17 |
| Opus 5.5 · ML Paper Writing | 4 | 2 (tie) | 3.50 | 3.67 | -0.17 |
| Opus 5.5 · Supervisor chain | 5 | 5 | 3.50 | 3.33 | +0.17 |
| Opus 5.5 · No writing skill | 6 | 7 | 3.25 | 3.17 | +0.08 |
| Opus 5.5 · Research Paper Composition | 7 | 2 (tie) | 3.00 | 3.67 | -0.67 |

**The clearest disagreement is about which Fable manuscript to start from.** Claude’s three readers chose Emami unanimously. They valued the rack-light example, finding-led headings, and early validity checks, and found Research Paper Composition dense, with its controlled results table in the appendix. Our two readers of Fable Emami independently objected to the same §2.2 inference. A finite sample of failed closed-book attempts gives a low observed baseline for a set of items. A success with partial clues in a system context still does not identify the cause of that individual answer. This matters because the manuscript asks benchmark users to rely on this distinction. [Fable Emami §2.2](../../../paper_scratch/emami_fable/sec/method.tex) · [Reader A](locked/A.json) · [Reader B](locked/B.json)

**Fable Research Paper Composition earned its higher independent rank through a scientific comparison.** In §5.2 the measured-prior correction has error 0.013 for Qwen and 0.011 for Llama; an elementary correction using a fixed guess rate of one half has error 0.012 for each. Both Fable manuscripts disclose this control. In the Research Paper Composition version the readers also highlighted the measurement workflow in Figures 1–2, the registered predictions in Table 3, and the earlier independent design in Appendix F. Their enthusiasm was for that combination. The two readers still identified specific limits. The first-position convention confounds attribution to a semantic prior, and several writers have so little material left at the final checkpoint that similar endpoint retention tells us little about which version disappeared earlier. Claude’s density and figure-legibility concerns remain relevant to editing this manuscript. [Fable Research Paper Composition](../../../paper_scratch/rpc_fable/main.pdf) · [Reader A](locked/A.json) · [Reader C](locked/C.json)

**The other substantial reversal concerns the Opus Research Paper Composition manuscript.** Claude placed it jointly second in the seven-paper round, with a 3.67 overall mean. Both Codex readers gave it 3.00. One singled out §6.4, where a difference in accuracy between question strata was interpreted as persistent score inflation even though the oracle also performs differently across those strata. The other singled out the attribution of old-value answers to stale memory. Losing both the old and new values can produce the same answer. This judgment is close to Claude’s earlier six-paper ordering, which placed this manuscript fifth. [Opus Research Paper Composition](../../../paper_scratch/rpc/main.pdf) · [Reader B](locked/B.json) · [Reader C](locked/C.json)

**The four revisions had a qualitative comparison.** Claude recommended the Emami revision for its calibrated claims, and singled out the other revisions for particular elements. Its comparison assigns no comparable overall ratings to the four manuscripts. A Supervisor self-audit score inside that report measures a different object. Our four ratings are Emami 4.00, ML Paper Writing 3.75, Supervisor 3.75 and Research Paper Composition 3.75; their order at 3.75 reflects only the predeclared tie-breaks. Claude did not run a joint panel across revisions and from-scratch manuscripts. [Revision comparison, §§4–6](../../../paper_v2_rev/COMPARISON.md)

**The previous six-paper round provides a second reference.** Its pool was the five Opus scratch drafts and a recompiled `paper_v2`. Our review used the PDF already in `paper_v2/`; the archived report describes a recompiled copy with different pagination. Treat the baseline comparison as version-qualified. [Earlier six-paper comparison](../../../paper_scratch/COMPARISON.md)

| Manuscript | Our rank within these 6 | Historical rank / 6 | Our overall | Historical overall |
|---|---:|---:|---:|---:|
| Opus 5.5 · Emami | 1 | 1 | 3.50 | 3.67 |
| Opus 5.5 · ML Paper Writing | 2 | 3 | 3.50 | 3.33 |
| Opus 5.5 · Supervisor chain | 3 | 2 | 3.50 | 3.50 |
| Opus 5.5 · No writing skill | 4 | 4 | 3.25 | 3.17 |
| Opus 5.5 · Research Paper Composition | 5 | 5 | 3.00 | 3.33 |
| Original evaluation paper (v2) | 6 | 6 | 2.75 | 2.50 |

The early prior-drift manuscript had no entry in those Claude comparison pools. Its separate project review reached 8/10 after revision with a named Codex backend and a different rubric. [Early project review](../../../review-stage/AUTO_REVIEW.md)

### What each manuscript contributes and what holds it back

| Rank | Manuscript | Review evidence |
|---:|---|---|
| 1 | Emami revision | §3 makes reading success depend on the returned context. §6 limits the storage-to-answer claim to configurations that deliver the entire store. The open-answer calibration still mixes sampled (T=1) and greedy (T=0) decoding and has limited validation between the empty and oracle endpoints. |
| 2 | Fable 5.2 · Research Paper Composition | §5.2 reports that a fixed one-half guessing baseline performs about as well as the measured prior on balanced pairs. Figures 1–2 make the measurement procedure concrete. The abstract invokes pretraining; fixed option order and near-total deletion in several late checkpoints limit that attribution and the claim about which facts disappear first. |
| 3 | ML Paper Writing revision | §6 and Appendix I distinguish old-value responses from evidence that stale memory caused them. Table 2 shows the prompt intervention directly. §5 attributes most between-system score variation to abstention on the basis of a correlation with prompt-induced gains. |
| 4 | Supervisor chain revision | §6/Table 3 preserve the fact-block exception and distinguish a reverted answer from persistent stale memory. The four-cell decomposition labels a wrong guessable answer as prior interference even though retrieval, abstention, or reading errors could yield it. |
| 5 | Fable 5.2 · Emami | Figure 1 follows a single rack-light item through written notes and replies for three users. §4.2 separates easy and hard oracle subsets. Both independent reviewers flagged the same sentence in §2.2: zero successes in a finite closed-book sample cannot establish that any individual subsequent success came from memory. |
| 6 | Research Paper Composition revision | §3/Table 1 specify the quantity estimated by each score and the fixed-set ranking invariant. §4 reports substantial residual abstention. The claim that PCS supports cross-reader or cross-benchmark comparison needs evidence about context and decoding for each use. |
| 7 | Opus 5.5 · Emami | Figure 1 follows a file-upload fact through deletion. §4.7 shows how a more realistic trigger changes results on QA1 and QA2. The 15% LoCoMo headline comes from a separate closed-book prompt; the evaluation-prompt baseline is about 10%. |
| 8 | Opus 5.5 · ML Paper Writing | §5/Table 1 put failed and successful checks together and show opposing QA1/QA2 ablation residuals. The abstract emphasizes calibration against raw accuracy. The balanced binary design also calls for the constant-guess baseline next to that result. |
| 9 | Opus 5.5 · Supervisor chain | §5 and Table 2 give the reader the prompt and compaction-trigger comparisons on both RULER documents. §6.2 and Figure 1 lean on semantic reconstruction and a stale-memory explanation that the fixed-position probe and the old-value replies cannot identify. |
| 10 | Opus 5.5 · No writing skill | The controlled-study-first structure places the storage and answer measurements in view early. §3.3 makes a universal deletion claim alongside a positive Llama fact-block contrast of +0.072 (95% CI +0.021 to +0.124). |
| 11 | Early prior-drift paper | §§4.2–4.3 independently verify the frame shift and bound the negative result. The frame also shifts perceived importance and authority, so it bounds the effect of the intervention as a whole. This paper studies a narrower question than the other twelve. |
| 12 | Opus 5.5 · Research Paper Composition | Figure 2a and Table 1 make a testable prediction about answer gaps as deletion rises. §6.4 interprets a score gap across question strata as evidence of inflation; differences in oracle difficulty can also produce that gap. The fixed-order probe also weakens the proposed semantic mechanism. |
| 13 | Original evaluation paper (v2) | §5/Table 3 expose the effect of changing the question instruction with the supplied memory fixed. §3 overstates the delivery interpretation of oracle normalization. §6 attributes answers to semantic reconstruction and stale evidence without identifying those causes. |

### Editorial decision

Keep the winning revision’s definitions of stored, delivered, and readable evidence. Put the Fable Emami observed-item vignette close to the opening, and bring the Fable Research Paper Composition constant-guess comparator alongside the calibration result. In the abstract and main figure, describe which questions the agent answered correctly after independently coded loss. Attach the C-first limitation wherever the semantic origin or magnitude of that advantage is interpreted. For open-ended scores, specify the reader, prompt and decoding used to measure unaided success. Describe a resistant-set score as accuracy on questions the sampled reader struggled to guess. These changes address the most consequential objections raised by the blind readers. [Winning manuscript](../../../paper_v2_rev/emami/main.pdf) · [Option-order design, §0](../../../framework_study/ORDER_CHECK_DESIGN.md) · [Validation and controls](../../../method/results/property_tests_framework.txt)

This selects an editing base. The narrow separation between the leading drafts depends on two ratings per paper from the same model family, the assignment of readers, and the soundness tie-break. One run per model and writing method supports a manuscript choice, with limited evidence for ranking writing skills or model families. The rank concerns the submitted texts. Historical fact checks and repository spot checks inform the editorial advice after unblinding. The independent outline was developed in a separate chat from experimental sources. [Full A reviews](locked/A.json) · [Full B reviews](locked/B.json) · [Full C reviews](locked/C.json)
