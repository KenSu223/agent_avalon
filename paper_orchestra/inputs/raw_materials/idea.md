# Idea: Separating remembering from guessing in agent-memory evaluation

Target venue: ACL 2027 (ACL Rolling Review), long paper. Scope: how LLM agents write, keep, update and use memory over long horizons (agent memory and continual learning). This is an evaluation-methodology paper. It is not about attacks, poisoning or security; mitigations are described as memory design or evaluation practice.

## Problem Statement

Agent-memory benchmarks (e.g., LoCoMo, LongMemEval, MemoryAgentBench) have a system read a long history, ask questions about that history, and report the fraction answered correctly. That number mixes two sources of correct answers:

1. the memory system kept the needed evidence, delivered it to the reader model at answer time, and the reader used it;
2. the evidence was never delivered (lost at writing, at a later update or compaction, or at retrieval), but the answer is plausible enough that the reader model guesses it from its pretraining prior.

Raw accuracy cannot tell these apart. This causes three concrete problems:

* **Inflation.** Systems with poor memory still get substantial scores whenever the questions are guessable. Our audit finds that, depending on the benchmark, roughly 7%–63% of items can be answered correctly with no memory at all.
* **Scale compression and confounding.** Score gaps between systems shrink. In addition, because each system's retrieved context changes whether the shared reader model guesses or says "I don't know", the size of the prior's contribution differs from system to system. A common intuition says that fixing one reader model across systems "cancels out" the prior. That is only true under two conditions: the prior bonus is identical across systems, and what is retained is independent of guessability. Neither condition holds in our measurements.
* **Blindness to counter-prior knowledge.** The knowledge that most needs to be remembered in deployment (a user's unusual preference, a local rule that contradicts common sense, an update that goes against expectation) is exactly the knowledge the prior cannot recover. Benchmarks built from plausible or arbitrary facts cannot measure it.

A related scoring problem concerns unanswerable questions (e.g., LoCoMo category 5). A system that remembers nothing abstains on everything, and raw accuracy on such items rewards it for doing so. Raw accuracy therefore rewards forgetting.

## Core Hypothesis

1. A substantial, benchmark-dependent share of existing agent-memory benchmark scores is attributable to the reader model's prior rather than to memory. The share must be measured per reader model and under the exact evaluation prompt.
2. Differences in raw accuracy between memory systems are partly driven by **abstention propensity**: whether the reader, given a system's context, guesses or abstains. Raw accuracy therefore confounds memory with willingness to guess.
3. In controlled settings, the prior enters at **read time, not write time**. Memory systems delete content regardless of whether it is congruent with the prior (prior-blind deletion) and almost never rewrite it into the prior-congruent version. Once an item is deleted, the reader fills the gap from its prior: correct for prior-congruent content, wrong for counter-prior content. Under this hypothesis the measured "belief gap" between congruent and incongruent items should grow with the deletion rate. (An alternative account, "iterated learning", predicts prior-directed deletion or rewriting at write time. We test it directly.)
4. When a knowledge update goes against the prior, the old (prior-congruent) memory plus the prior jointly override the update more often than when the update agrees with the prior.

## Proposed Methodology

We propose **PCME (Prior-Controlled Memory Evaluation; working name)**. It is a measurement framework that separates the memory contribution from the prior contribution. Every metric has an explicit estimand, its identifying assumptions are written down, and each assumption has an executable diagnostic. PCME can be applied to any QA-style memory benchmark with an official grader, and it also includes a controlled minimal-pair instrument.

### Setting and notation

* Items $i$ split into answerable $\mathcal{Q}^+$ and unanswerable $\mathcal{Q}^-$ items. Each item belongs to an episode $u(i)$ (a conversation or document), which is the bootstrap cluster.
* A memory system $s$ ingests the history and, for each question, returns a context $c_{si}$. A single reader model $f$ answers every system's questions with the same prompts and greedy decoding ($T=0$). The official grader scores the answers.
* Answer protocols:
  * $\pi_A$: native; abstention is allowed.
  * $\pi_F$: forced; the reader must give its best answer even if memory lacks it.
  * $\pi_{F+R}$: forced, plus one re-ask if the reader still abstains.
* $Z_{si}\in\{0,1\}$ indicates whether $c_{si}$ contains the needed evidence.

**Two-state model.** With evidence, the reader is correct with probability $p_i$ (reading fidelity). Without evidence, it is correct with probability $h_{si}$ (guess rate under that context). So
$$E[Y_{si}] = D_{si}\,p_i + (1-D_{si})\,h_{si},$$
where $D_{si}=P(Z_{si}=1)$ is the **evidence-delivery rate**: the evidence was written, survived later updates and compaction, and was retrieved and delivered to the reader at answer time. The quantity of interest is $D_{si}$; raw accuracy measures the whole sum. The term "delivery" is deliberate: guessing masks failures at every stage (write, update, retrieval), not only storage.

### Estimands

* **Per-item prior guess rate** $g_i$: the probability that the reader answers item $i$ correctly closed-book under forced answering. It is estimated by sampling the reader with **exactly the evaluation prompt and question text, with the memory replaced by "(nothing)"** (3 draws at $T=1$). Other closed-book prompt variants overestimate the operative guess rate, so they are used only for stratification. $g_i$ is specific to a reader model.
* **Prior stratification.**
  * Prior-resistant set $\mathcal{R}$: answerable items that *no* reference draw answers correctly. Reference draws are 6 draws of the reader (prompt variants at $T=0$, plus 3 draws at $T=1$) and one forced $T=0$ draw from a second model family.
  * Prior-answerable set: $\mathcal{A}=\mathcal{Q}^+\setminus\mathcal{R}$.
  * Taking the union makes $\mathcal{R}$ conservative.
* **CPA, counter-prior accuracy (primary metric):** accuracy on $\mathcal{R}$, computed under $\pi_F$ (or $\pi_{F+R}$). Its only identifying assumption is that items in $\mathcal{R}$ cannot be guessed closed-book. It can be reported relative to an oracle system (CPA$_s$/CPA$_{\text{oracle}}$) to remove reading difficulty. (Code and results files call this quantity `cpr`.)
* **MA, memory-attributable accuracy:** $\frac{1}{|\mathcal{Q}^+|}\sum_i (Y^F_{si}-\hat g_i)$.
* **PCS, prior-corrected score:** $\sum_i (Y^F_{si}-\hat g_i)/\sum_i(1-\hat g_i)$. This is the classical correction for guessing $(\text{Acc}-\bar g)/(1-\bar g)$ when the $g_i$ are equal. PCS is defined only under forced answering.
* **ORS, oracle-referenced score:** $\sum_i (Y^F_{si}-\hat g_i)/\sum_i (Y^F_{\text{oracle},i}-\hat g_i)$, which corrects for reading fidelity $p_i<1$.
* **PI, prior inflation:** $\text{Acc}^F_s-\text{PCS}_s$. Under the two-state model with $p=1$ it equals $(1-\bar D_s)\,\bar g$: the worse the memory, the larger the inflation.
* **Per-item 2×2 decomposition** of $\mathcal{Q}^+$:
  * verified memory: correct on $\mathcal{R}$;
  * memory failure: wrong on $\mathcal{R}$;
  * unverifiable score: correct on $\mathcal{A}$;
  * prior interference: wrong on $\mathcal{A}$, i.e., the reader could guess the answer closed-book but the system's context led it to abstain or mislead.
* **Unanswerable items,** scored under $\pi_A$ and *never averaged with answerable items*:
  * correct abstention rate CA $=P(\text{abstain}\mid\mathcal{Q}^-)$;
  * false abstention rate FA $=P(\text{abstain}\mid\mathcal{Q}^+)$;
  * discrimination $J=\text{CA}-\text{FA}$ (Youden's index), reported as a second dimension next to CPA.
  * A memoryless system abstains on everything, so it gets $J\approx 0$ instead of a high raw score.
* **Fixed strategies cannot game the metrics.** A constant "always abstain" or "always guess" strategy gets CPA $\approx 0$, PCS $\approx 0$ and $J\approx 0$.

### Controlled counter-prior instrument (C/I minimal pairs)

* Each item is a minimal pair over one slot, embedded in an otherwise identical history and asked with the same question:
  * a prior-**congruent** version C, e.g., "on our file upload service, big files upload more slowly than small ones";
  * a prior-**incongruent** version I, e.g., "... big files upload faster than small ones".
* Item types:
  * rules (local counter-common-sense facts);
  * procedures (inverted step order);
  * user preferences (C is the common convention, I an unusual but real one);
  * knowledge updates (a value is stated and later changed; in I the change goes against the prior);
  * neutral controls (two equally arbitrary values).
* Each item is mentioned in passing while the user asks the assistant for help with something unrelated. There are no hint words (e.g., "actually") and no reason clauses. The world is fictional: a company, a user "Sam" and an assistant "Atlas".
* C/I versions are counterbalanced across simulated users, so item difficulty cancels in the C–I contrast.
* Measures per system and checkpoint:
  * **retention** $R^v$: two judges from other model families label the stored memory text as RETAINED, DROPPED or FLIPPED; only agreed labels count;
  * **retention gap** $\Delta R=R^C-R^I$: a direct test of prior-directed deletion;
  * **flip asymmetry** $\Delta F=F^I-F^C$: rewriting toward the prior;
  * **belief accuracy** $K^v$: a forced-choice probe answered by the agent from its own memory context;
  * **belief gap** $\Delta K=K^C-K^I$: inflation in the controlled design;
  * counter-prior retention $K^I$ and $R^I$;
  * a mechanism decomposition $P(\text{belief kept}\mid \text{memory state}, \text{version})$.
* Quality gates, fixed before measurement, decide inclusion:
  * **V1, prior strength:** 20 forced-choice samples per item on several model families; $P(C)\ge 0.8$ on the reader. For neutral controls, $P$ must lie in [0.3, 0.7].
  * **V2, comprehension:** asked right after hearing the item, models must answer the I version correctly. Items that models actively "correct" are removed.
  * **V3, positive control:** a Bartlett-style serial-reproduction check that the material can elicit regularisation toward the prior.
  * **G0, format checks:** minimality, no hint words, unique carriers.
* Inclusion depends only on the gates, never on downstream results.

### Identifying assumptions and diagnostics

| | Assumption | Needed by | Diagnostic |
|---|---|---|---|
| A1 | Two-state model | Delivery interpretation of MA, PCS, ORS | Oracle ceiling (P2); calibration against judge-coded retention in controlled experiments (P4) |
| A2 | Context-neutral guessing under $\pi_F$: an evidence-free context does not change the guess rate | MA, PCS, ORS | Evidence ablation with BM25 retrieval minus the evidence (P3); beliefs on deleted controlled items |
| A3 | Retention is independent of guessability | Only for reading PCS as overall retention | $\Delta R$ in the controlled design |
| A4 | Prior-resistant items cannot be guessed | CPA, 2×2 | Leakage rate of an Empty system on $\mathcal{R}$ from independent draws (P1); sensitivity of strata (P6) |
| A5 | Stable judging | All metrics | Fixed judge. Agreement between two independent LLM judges from different families is reported; human validation is pending |

### Standard protocol (four steps)

* **S1, estimate the prior:** forced closed-book draws per item with the evaluation reader, plus one other family; output $\hat g_i$ and the strata; report the guessable share with a 95% CI.
* **S2, unify the answer protocol:** save each system's context per question; answer under $\pi_F$ (answerable items) and $\pi_A$ (all items) with the same reader, decoding and judge.
* **S3, score:** CPA (primary, under $\pi_F$); MA/PCS/PI/ORS under $\pi_F$; the 2×2 decomposition; CA/FA/$J$ under $\pi_A$; abstention diagnostics per system.
* **S4, counter-prior probes:** embed C/I pairs and report $\Delta R$, $\Delta F$, $\Delta K$ and $K^I$.

### Statistical inference

* Paired bootstrap over items (B = 2000, percentile intervals), with all systems sharing the same resample indices.
* Cluster bootstrap by conversation (LoCoMo, sensitivity only, 10 clusters) and by simulated user (controlled experiments).
* Equivalence by TOST with $\delta=0.03$; each equivalence result is reported as equivalent, not equivalent, or inconclusive.
* Rank agreement by Kendall $\tau_b$ (handles ties) and Spearman $\rho$.
* A **confirmed rank reversal** requires the pairwise difference in raw accuracy and in CPA to have opposite signs, with both 95% CIs excluding zero. If only one difference is significant, the pair is "unresolved".
* Property tests and protocol hypotheses were **preregistered** (committed before the runs). Post-hoc analyses are labelled exploratory.

## Expected Contributions

1. **An evaluation method (PCME)** that separates remembering from guessing, with explicit estimands (CPA, PCS/MA/ORS, PI, the 2×2 decomposition, $J$), stated assumptions, and preregistered property tests. The tests cover the floor, the ceiling/solvability, context-neutral guessing, calibration against known retention, and sensitivity.
2. **An audit of established benchmarks.** Closed-book audits of LongMemEval, LoCoMo, MemoryAgentBench and PrefEval with two reader models quantify how much of each benchmark can be answered by the prior.
3. **Re-scoring of 12 memory systems** (libraries and products' verbatim compaction prompts) on LoCoMo and MemoryAgentBench under three answer protocols, with preregistered hypotheses. It shows that the prior inflates scores and that abstention confounds raw accuracy differences, and that unanswerable-item scoring rewards forgetting. It also reports what does *not* hold: no rank reversal is statistically confirmed, and unifying the answer protocol alone does not recover memory-based rankings.
4. **A controlled, gated dataset of 504 counter-prior minimal pairs** (rules, procedures, preferences, knowledge updates, neutral controls), with a datasheet. Controlled experiments across two model families locate where the prior enters memory: prior-blind deletion plus prior-filled reading, not prior-directed rewriting. Updates that go against the prior are disproportionately lost.
5. **Recommendations for memory-evaluation practice:**
   * report accuracy on all, prior-resistant and prior-answerable items;
   * report abstention rates;
   * report forced and native protocols;
   * score unanswerable items with discrimination $J$, never mixed into accuracy;
   * estimate the prior with the exact evaluation prompt;
   * test counter-prior knowledge with paired items;
   * when attributing failures to pipeline stages, also attribute the correctly answered items, since guessing hides stage failures.

## Positioning Against Prior Work (verified by the authors; use as search anchors)

* **The general principle is not new and must not be claimed as new.** Several works already observe that memory or long-context scores partly measure model priors:
  * Ground Truth First (arXiv 2607.21962) reports 15–17% for a memoryless control on its own synthetic data;
  * MemGym (arXiv 2605.20833) finds frontier models score 0.70–0.85 from pretraining knowledge without fictionalisation;
  * 100-LongBench (arXiv 2505.19293) uses no-context baselines in long-context QA and shows that corrected rankings change;
  * LongMemEval-V2 (arXiv 2605.12493) and RECON (arXiv 2607.16716) filter closed-book-answerable items when *building* new benchmarks;
  * PersonaMem-v2 (arXiv 2512.06688) finds stereotypical > neutral > anti-stereotypical preference accuracy and attributes it to population priors.
* **What is new here:**
  * (a) a systematic, per-item, cross-benchmark audit of *established* benchmarks (LoCoMo, LongMemEval, MemoryAgentBench) with multiple reader models and both forced and abstention-allowed protocols;
  * (b) re-scoring existing memory systems with prior-resistant and guess-corrected metrics, including the abstention confound and the discrimination metric for unanswerable items;
  * (c) a same-slot congruent/incongruent minimal-pair design across facts, procedures, preferences and updates, with a causal account linking prior-blind deletion at write time to prior-filled reading at answer time.
* **Closest work and collision risk:** PersonaMem-v2. It covers only preferences, does not use same-slot pairs, and has no memoryless baseline or guess-corrected metric.
* **Must cite and compare:**
  * Nemori (arXiv 2508.03341; later versions retitled "What Deserves Memory: Adaptive Memory Distillation for LLM Agents") has a prior-aware write policy ("Predict-Calibrate": store what the model cannot predict). It is included as a system in our controlled experiments.
  * Know It, Act on It (arXiv 2607.29433): with a bare backbone, stereotypical preferences are used more than anti-stereotypical ones; memory retrieval reverses that gap.
  * The Personalization Mirage / MirageBench (arXiv 2608.04570): models infer user attributes that the evidence does not support.
* **Unanswerable-item scoring:** the LoCoMo category-5 controversy is known.
  * arXiv 2607.21503 notes that how category 5 is handled can move headline scores by ten points or more.
  * Locomo-Plus (arXiv 2602.10715) counts abstention as correct.
  * A survey (arXiv 2602.06052) notes that few benchmarks reward abstention under missing evidence.
  * The cross-system quantification (correct abstention negatively correlated with counter-prior accuracy) and the discrimination fix have not been reported.
* **Locating memory failures** (where pipelines fail):
  * HaluMem (arXiv 2511.03506): extraction recall below 60%;
  * arXiv 2603.02473: on LoCoMo, retrieval method matters more than write method;
  * the LongMemEval indexing/retrieval/reading decomposition;
  * REMem (arXiv 2602.13530): error analysis.
  * These attribute only wrong answers, so stage failures rescued by guessing are invisible to them. PCME is complementary.
* **Abstention in agents:** AgentAbstain (arXiv 2607.10059) and Luo et al. (arXiv 2606.28733).
* **Counterfactual/conflict context in RAG and faithfulness evaluation** (prior-eliminating designs, versus our prior-quantifying design): ClashEval, FaithEval, ConflictQA, CounterFact, MQuAKE (used by MemoryAgentBench's FactConsolidation). Nonce values are another prior-eliminating design.
* **Benchmarks used:**
  * LoCoMo (ACL 2024; 10 conversations, 1,986 QA in five categories);
  * LongMemEval (ICLR 2025; 500 questions, five abilities);
  * MemoryAgentBench (ICLR 2026; accurate retrieval, test-time learning, long-range understanding, selective forgetting);
  * PrefEval.
* **Memory systems and compaction methods evaluated:**
  * libraries: Mem0 (v1.0.11 and v2.2.1), LangMem, LlamaIndex fact-extraction memory, LangChain summarization middleware;
  * products' compaction prompts: Codex, OpenHands condenser, Aider ChatSummary, Gemini CLI, Anthropic API compaction;
  * Nemori;
  * related systems often cited in this space: MemGPT/Letta, Zep.
* **Theory background:**
  * Bartlett's reconstructive memory and serial reproduction ("War of the Ghosts");
  * iterated learning (transmission chains converge toward learners' priors), which predicts prior-directed write-time distortion; our controlled experiments test that prediction;
  * Youden's J;
  * classical correction for guessing;
  * Datasheets for Datasets (Gebru et al.).

## Scope Limits (to be stated honestly)

* Text-only, English, QA-style memory evaluation. A single fictional workplace setting for the controlled items.
* Two model families serve as compactor/reader in the controlled experiments (Qwen3-235B-A22B and Llama-3.3-70B), plus weak compactors (Qwen3-8B, Llama-3.1-8B).
* The prior is model-specific; all quantities are defined relative to a given reader model.
* Experience and procedural memory evaluated by task success (where memoryless baselines are already standard) is out of scope.
