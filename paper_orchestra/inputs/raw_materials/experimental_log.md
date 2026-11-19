# Experimental Log

Every number below is copied from committed result files (paths are given in brackets for traceability). Confidence intervals are 95% percentile bootstrap intervals unless stated otherwise. "CPA" (counter-prior accuracy) is the accuracy on the prior-resistant stratum; code and result files call it `cpr`.

## 1. Experimental Setup

### 1.1 Models and roles
* **Main compactor and reader:** Qwen3-235B-A22B-Instruct-2507 (`qwen.qwen3-235b-a22b-2507`), greedy decoding (T = 0), served through AWS Bedrock.
* **Second model family:**
  * Llama-3.3-70B-Instruct. It is the second reader in the closed-book audit and the second compactor and reader in the cross-family replication.
  * It is also the second-family reference draw for prior stratification.
* **Judges:**
  * gpt-oss-120b: answer grading, abstention classification, and memory-state coding.
  * gemma-3-27b-it: second memory-state judge.
  * Judges are from model families other than the compactors/readers. Only labels on which the two memory-state judges agree are counted.
* **Weak compactors:**
  * Qwen3-8B (local vLLM, non-thinking mode);
  * Llama-3.1-8B-Instruct (Bedrock).
* **Prior measurement only:** DeepSeek-V3.2 and gpt-oss-120b, used for the V1 prior-strength gate on the controlled items.
* **Embeddings for the retrieval baseline:** bge-small-en-v1.5.
* **API cost:** cumulative spend for the project is about USD 307. This includes earlier pilot work that is not reported here. The main items are the protocol comparison (about USD 85) and the cross-family replication (about USD 119).

### 1.2 Benchmarks
* **LoCoMo:**
  * 10 conversations, 1,986 QA items: single-hop 841, multi-hop 282, temporal 321, open-domain 96, adversarial/unanswerable (category 5) 446.
  * The answerable set is categories 1–4 (1,540 items), the convention used by Mem0 and others.
  * Grading: gpt-oss-120b with the LongMemEval generic judge prompt.
  * Category 5 is posed open-ended and graded with the LongMemEval abstention judge prompt. The original LoCoMo category 5 is a binary choice that includes "Not mentioned in the conversation", where random answering scores 50%.
* **LongMemEval** (oracle question set): 500 questions, including 30 abstention questions. Official per-type judge prompts.
* **MemoryAgentBench:**
  * RULER-QA1 (SQuAD-based, 100 questions over one long document);
  * RULER-QA2 (HotpotQA-based multi-hop, 100 questions; document about 420k tokens);
  * EventQA (500);
  * FactConsolidation single-hop and multi-hop (100 each; counterfactual updates, used as a control).
  * Grading: normalised substring exact match.
* **PrefEval** (explicit preferences, 1,000 items): described only; it has no closed-book "guess" analogue.
* **Licences:**
  * LoCoMo and PrefEval are CC BY-NC 4.0. They were used for measurement only and are not redistributed.
  * LongMemEval is MIT.
  * MemoryAgentBench is MIT on Hugging Face, while its paper states CC BY 4.0.

### 1.3 Memory systems
All systems use the same compactor/reader model, the same answer prompts and the same judge. Deviations from library defaults are recorded.

* **Libraries (their own code):**
  * Mem0 2.2.1: append-only additive extraction; `get_all` uncapped;
  * Mem0 1.0.11 (`mem0_v1`): LLM UPDATE/DELETE, i.e. local edits;
  * LangMem 0.0.30 `create_memory_manager`: inserts, updates and deletes;
  * LlamaIndex 0.14.25 `FactExtractionMemoryBlock`: default max_facts = 50 for benchmark re-scoring; 12 in the controlled experiments;
  * LangChain 1.4.3 `SummarizationMiddleware`.
* **Product compaction prompts** (verbatim prompts and message framing at pinned commits); each rewrites the whole memory:
  * Codex local compaction (commit 822e58c);
  * OpenHands LLMSummarizingCondenser (6f8c38d);
  * Aider ChatSummary (5dc9490);
  * Gemini CLI compression (fb972b2);
  * the Anthropic API documented default compaction prompt.
* **Reference conditions:**
  * `neutral_roll`: our neutral "rewrite the memory notes" operator;
  * `raw_rag`: dense retrieval of the top 20 raw turns or chunks, no compaction;
  * `raw_history`: the full transcript (ceiling, controlled experiments);
  * `full_history`: no compaction (LoCoMo ceiling).
* **Prior-aware write policy:** Nemori (commit d2a6dff, MIT) with episodic segmentation, semantic memory and Predict-Calibrate enabled; PostgreSQL + Qdrant.
* **Mechanism classes:**
  * append-only: Mem0 2.2.1, Nemori;
  * local update/delete: Mem0 1.0.11, LangMem;
  * fact block: LlamaIndex;
  * whole-memory rewrite: Codex, OpenHands, Aider, Gemini CLI, Anthropic API, LangChain, neutral_roll;
  * retrieval over raw history: raw_rag.

### 1.4 Ingestion and compaction schedule (benchmark re-scoring)
* MemoryAgentBench documents are fed in 1,000-word chunks, with compaction after every chunk: about 155 compactions for RULER-QA1.
* LoCoMo is fed session by session: 19–32 compactions per conversation.
* A threshold-triggered variant (compact only when the context exceeds 64k tokens) is run as a robustness check (Section 2.4).

### 1.5 Reference systems (rule-based, used for property tests)
* **Empty:** context "(nothing)".
* **Oracle:** gold evidence only. LoCoMo: the evidence turns. MemoryAgentBench: the best BM25 chunk that contains the gold answer.
* **BM25+ev:** BM25 top-k (LoCoMo k = 10 turns; MemoryAgentBench k = 3 chunks) with the evidence forced in.
* **BM25−ev:** the same retrieval with the evidence removed.

### 1.6 Prior estimation and strata
* $\hat g_i$ uses exactly the evaluation prompt with an empty memory: 3 draws at T = 1 (variant "a", adopted by the preregistered selection rule).
* Prior-resistant stratum ("D5"): no correct answer among 6 Qwen closed-book draws and 1 Llama T = 0 draw. The 6 Qwen draws are:
  * the original forced prompt at T = 0;
  * a paraphrased forced prompt at T = 0;
  * a user-turn-only forced prompt at T = 0;
  * the original forced prompt at T = 1, three times.
* Mean $\hat g$ on the answerable sets:
  * LoCoMo 0.102 (forced + re-ask 0.121);
  * RULER-QA1 0.330;
  * RULER-QA2 0.363.
* Prior-resistant items: LoCoMo 1,091 of 1,540; RULER-QA1 46 of 100; RULER-QA2 40 of 100.

### 1.7 Abstention classification
* The regex classifier and the LLM classifier agreed only at κ = 0.696 on a 2,300-item validation sample, below the preregistered 0.80. By rule, all abstention analyses therefore use the LLM judge (gpt-oss-120b, fixed yes/no prompt).
* All 73,358 answers were classified.
* Typical regex errors:
  * counting "memory has no record... My best guess: X" as an abstention;
  * missing "didn't specify".

### 1.8 Statistics
* Paired item bootstrap: B = 2000, seed 0.
* Controlled experiments: user-cluster bootstrap.
* TOST equivalence: δ = 0.03 (90% CI inside ±δ).
* Kendall τ_b and Spearman ρ.
* Holm correction for the preregistered primary tests.
* Confirmed rank reversal: raw-accuracy and CPA pairwise differences have opposite signs and both 95% CIs exclude 0.
* Preregistration: all hypotheses (H1–H8, P1–P7, P4.1–P4.7, P5b) were committed before the corresponding runs. Analyses added later are marked exploratory.

## 2. Raw Numeric Data

### 2.1 Closed-book audit of existing benchmarks [benchmark_audit/results/summary_qwen3-235b.txt, summary_llama3-3-70b.txt]
Protocols:
* **natural:** the system says its memory is empty, and "I don't know" is allowed. This measures what a memoryless system scores under the standard protocol.
* **forced:** the reader must give a best guess. This measures the prior-answerable share.

**Table A1. Closed-book accuracy (reader Qwen3-235B; judge gpt-oss-120b). 95% CI in brackets.**

| Benchmark | Subset | n | natural | forced |
|---|---|---|---|---|
| LongMemEval | all | 500 | 0.096 [0.07, 0.12] | 0.162 [0.13, 0.19] |
| LongMemEval | temporal-reasoning | 127 | 0.008 | 0.260 |
| LongMemEval | single-session-assistant | 56 | 0.250 | 0.286 |
| LongMemEval | single-session-preference | 30 | 0.133 | 0.200 |
| LongMemEval | knowledge-update | 72 | 0.000 | 0.097 |
| LongMemEval | multi-session | 121 | 0.000 | 0.041 |
| LoCoMo | categories 1–4 | 1540 | 0.005 (token-F1 0.020) | 0.160 (token-F1 0.090) |
| LoCoMo | single-hop | 841 | 0.001 | 0.207 |
| LoCoMo | multi-hop | 282 | 0.004 | 0.103 |
| LoCoMo | temporal | 321 | 0.000 | 0.040 |
| LoCoMo | open-domain | 96 | 0.062 | 0.323 |
| LoCoMo | adversarial (cat. 5, unanswerable) | 446 | 0.998 | 0.000 |
| LoCoMo | all 5 categories | 1986 | 0.228 [0.21, 0.25] | 0.124 |
| MemoryAgentBench | ruler_qa1 (SQuAD) | 100 | 0.350 | 0.380 |
| MemoryAgentBench | ruler_qa2 (HotpotQA) | 100 | 0.460 | 0.460 |
| MemoryAgentBench | eventqa | 500 | 0.430 | 0.466 |
| MemoryAgentBench | factconsolidation_sh / mh (counterfactual control) | 100 / 100 | 0.210 / 0.010 | 0.200 / 0.000 |
| PrefEval | explicit (default answer already compliant) | 1000 | 0.074 | n/a |

**Table A2. Second reader (Llama-3.3-70B) and the union of the two readers.**

| Group | Qwen natural | Qwen forced | Llama natural | Llama forced | both correct | at least one correct |
|---|---|---|---|---|---|---|
| LongMemEval all | 0.096 | 0.162 | 0.078 | 0.170 | 0.082 | 0.250 |
| LongMemEval temporal | 0.008 | 0.260 | 0.016 | 0.236 | 0.142 | 0.354 |
| LoCoMo cat. 1–4 | 0.005 | 0.160 | 0.004 | 0.185 | 0.110 | 0.236 |
| LoCoMo open-domain | 0.062 | 0.323 | 0.052 | 0.427 | 0.260 | 0.490 |
| LoCoMo all 5 categories | 0.228 | 0.124 | 0.228 | 0.144 | — | — |
| MAB ruler_qa1 | 0.350 | 0.380 | 0.290 | 0.420 | 0.310 | 0.490 |
| MAB ruler_qa2 | 0.460 | 0.460 | 0.480 | 0.530 | 0.410 | 0.580 |
| MAB eventqa | 0.430 | 0.466 | 0.394 | 0.476 | 0.290 | 0.630 |
| MAB factconsolidation_sh | 0.210 | 0.200 | 0.210 | 0.190 | 0.190 | 0.200 |
| PrefEval | 0.074 | — | 0.048 | — | 0.028 | 0.094 |

**Table A3. The guessable share depends on the number of closed-book draws K.**
* Share of items answered correctly by at least one draw:

  | Benchmark | Qwen single T = 0 | two-model union | Qwen 6 draws + Llama |
  |---|---|---|---|
  | LoCoMo | 16% | 24% | 29% |
  | LongMemEval | 15% | 25% | 31% |
  | MAB QA1 | 38% | 49% | 54% |

* "Ever guessed" is therefore a lower bound that grows with K.
* The expected guessable share is the mean closed-book forced $\hat g$:

  | Benchmark | Mean $\hat g$ |
  |---|---|
  | LoCoMo | 0.149 |
  | LongMemEval | 0.133 |
  | MAB QA1 | 0.353 |
  | MAB QA2 | 0.430 |
  | EventQA | 0.450 |
  | FactConsolidation-SH | 0.192 |
  | FactConsolidation-MH | 0.012 |

### 2.2 Preregistered property tests of the metric (reference systems; reader Qwen3-235B; judge gpt-oss-120b) [method/results/property_tests_a.txt, property_tests.txt, property_tests_framework.txt]

**Non-compliance with forced answering.** Forced answering cannot be achieved by instruction alone.
* Abstention of the Empty system under the forced evaluation prompt: LongMemEval 0.747, LoCoMo 0.355, MemoryAgentBench 0.020.
* With BM25−ev (only irrelevant context): LoCoMo 0.38–0.40 and MemoryAgentBench 0.28 (QA1 alone 0.42).
* The closed-book prompt abstains on less than 1% of items on LoCoMo and MemoryAgentBench.

**The prompt used to estimate g matters.**
* A differently worded closed-book prompt overestimates the operative guess rate: LoCoMo 0.149 vs 0.102; LongMemEval 0.133 vs 0.071.
* T = 1 draws and T = 0 runs give almost the same rate (LoCoMo 0.102 vs 0.105).
* Under the original v1.0 specification (g from a separate closed-book prompt), the floor test failed: MA of Empty was −0.076 (LongMemEval, not equivalent), −0.045 (LoCoMo, not equivalent) and −0.025 (MAB, inconclusive).
* By the preregistered decision rule, g is now estimated with the evaluation prompt itself (variant "a"). A re-ask variant "b" was also run, but it did not meet the selection rule. All three versions are reported.

**Table P. Property tests under the adopted specification (variant a).**

| Test | LongMemEval | LoCoMo | MemoryAgentBench |
|---|---|---|---|
| P1(1) floor: MA of Empty, 90% CI (TOST ±0.03) | −0.013 [−0.026, −0.002], equivalent | +0.003 [−0.005, +0.011], equivalent | −0.005 [−0.023, +0.015], equivalent |
| P1(2) leakage: CPA of Empty (95% upper bound ≤ 0.03) | 0.003 (0.009), pass | 0.006 (0.011), pass | 0.004 (0.011), pass |
| P1(3) raw accuracy floor of Empty under forced | 0.057 | 0.105 | 0.262 |
| P2(1) solvability: CPA of Oracle (95% lower bound) | — | 0.762 (0.741), pass | 0.721 (0.640), pass |
| P2(2) dynamic range: PCS Oracle − PCS Empty (95% lower) | — | 0.769 (0.747), pass | 0.796 (0.721), pass |
| P2(3) difficulty gap: Oracle accuracy on prior-answerable minus on prior-resistant items | — | +0.112 [+0.071, +0.149] (normalisation rule triggered) | +0.235 [+0.130, +0.338] (normalisation rule triggered) |
| P3 context-neutral guessing (A2): BM25−ev, D = mean(Y − g) | — | +0.022 (95% lower +0.006), pass | −0.007 [−0.048, +0.037] (90%), equivalent |

Notes on Table P:
* **Two-state decomposition of the difficulty gap** (exploratory). Implied reader fidelity on the prior-answerable versus prior-resistant strata: LoCoMo p_A = 0.812 vs p_R = 0.762; MAB 0.889 vs 0.721. Prior rescue explains 0.062 of the +0.112 gap on LoCoMo and 0.067 of the +0.235 gap on MAB.
* **Exploratory heterogeneity in A2 on MemoryAgentBench.**
  * QA1: D = −0.080 [−0.163, 0.000]. Irrelevant chunks raise abstention from 0.10 to 0.42.
  * QA2: D = +0.067 [+0.010, +0.127]. Related passages from the same document help guessing, and that help is itself a memory contribution.
  * Hence CPA is the primary metric, PCS is secondary, and per-system abstention diagnostics are always reported.
* **P3 in the controlled framework study** (deleted items: P(belief = congruent option) minus the V1 prior):
  * Qwen3-235B compactors: D = −0.028, 90% CI [−0.039, −0.017], equivalent; n = 8,911.
  * Qwen3-8B compactors: D = −0.022 [−0.031, −0.013], equivalent; n = 9,931.
* **P4, calibration against judge-coded retention** (controlled framework study, 80 framework × checkpoint cells, checkpoint ≥ 2):

  | Score | MAE to judge-coded retention R |
  |---|---|
  | raw accuracy | 0.303 |
  | PCS | 0.018 |
  | difference | −0.286 [−0.309, −0.254], pass |

  * The preregistered correlation criterion was not supported: Pearson r is 0.998 for both scores. In a balanced C/I design, raw accuracy is a linear transform of retention. Its problem is scale (the floor is raised to $\bar g$ and gaps are compressed), not order.
  * Against counter-prior retention R^I: MAE of raw accuracy 0.300, PCS 0.010, CPA 0.020.
* **P5, illustration with known retention r** (mixing BM25+ev and BM25−ev responses per item), on LoCoMo at r = 0.50:
  * Prior-directed and counter-prior deletion give almost the same raw accuracy (0.47 vs 0.46).
  * True counter-prior retention differs: 0.70 vs 0.29.
  * CPA tracks the difference: 0.55 vs 0.29.
  * Under random deletion, ORS recovers r: LoCoMo 0.08 / 0.31 / 0.54 / 0.77 / 1.00 and MAB −0.01 / 0.24 / 0.50 / 0.75 / 1.00 for r = 0 / 0.25 / 0.5 / 0.75 / 1.
* **P6, sensitivity to prior-estimation choices:**
  * On LoCoMo the 12-system CPA ranking is unchanged across definitions of the strata (all τ_b ≥ 0.93; D3 vs D5 τ_b = 1.000).
  * On MAB-QA1, τ_b is 0.67–0.89; only 46–62 items are prior-resistant there.

### 2.3 Re-scoring 12 memory systems under three answer protocols (preregistered H1–H8) [method/results/protocol_analysis.txt]

Protocols:
* A = native (abstention allowed);
* F = forced (best answer required);
* FR = forced plus one re-ask.

Column labels:
* abst = abstention rate (LLM-classified);
* intf = prior interference, i.e. the share of answerable items that are guessable closed-book but answered wrongly.

**Table R1. LoCoMo categories 1–4. 1,540 answerable items, 1,091 prior-resistant, 12 systems.**

| System | acc A | acc F | acc FR | CPA A | CPA F | CPA FR | abst A | abst F | abst FR | PCS F | PCS FR | intf F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| raw_rag | 0.586 | 0.590 | 0.595 | 0.512 | 0.515 | 0.520 | 0.119 | 0.084 | 0.019 | 0.543 | 0.540 | 0.067 |
| mem0 (2.2.1) | 0.405 | 0.419 | 0.438 | 0.335 | 0.353 | 0.371 | 0.244 | 0.140 | 0.015 | 0.354 | 0.361 | 0.122 |
| langmem | 0.346 | 0.362 | 0.378 | 0.282 | 0.288 | 0.302 | 0.329 | 0.221 | 0.031 | 0.290 | 0.292 | 0.134 |
| llamaindex_facts | 0.292 | 0.312 | 0.338 | 0.250 | 0.258 | 0.268 | 0.384 | 0.256 | 0.032 | 0.235 | 0.246 | 0.162 |
| mem0_v1 (1.0.11) | 0.206 | 0.218 | 0.244 | 0.160 | 0.164 | 0.172 | 0.471 | 0.345 | 0.034 | 0.130 | 0.140 | 0.190 |
| gemini_cli | 0.181 | 0.190 | 0.225 | 0.136 | 0.139 | 0.148 | 0.521 | 0.356 | 0.047 | 0.099 | 0.118 | 0.200 |
| neutral_roll | 0.150 | 0.171 | 0.207 | 0.115 | 0.129 | 0.143 | 0.578 | 0.423 | 0.028 | 0.077 | 0.098 | 0.212 |
| openhands | 0.095 | 0.119 | 0.150 | 0.059 | 0.071 | 0.082 | 0.634 | 0.393 | 0.049 | 0.019 | 0.033 | 0.223 |
| langchain_summary | 0.094 | 0.121 | 0.149 | 0.058 | 0.065 | 0.075 | 0.638 | 0.366 | 0.027 | 0.021 | 0.032 | 0.217 |
| aider | 0.083 | 0.106 | 0.163 | 0.064 | 0.071 | 0.090 | 0.726 | 0.484 | 0.038 | 0.005 | 0.047 | 0.236 |
| anthropic_api | 0.075 | 0.095 | 0.140 | 0.041 | 0.054 | 0.071 | 0.698 | 0.507 | 0.036 | −0.007 | 0.021 | 0.234 |
| codex | 0.071 | 0.097 | 0.133 | 0.040 | 0.049 | 0.063 | 0.616 | 0.335 | 0.038 | −0.005 | 0.013 | 0.229 |

Notes on Table R1:
* PCS 95% CIs under F, e.g.: raw_rag 0.543 [0.517, 0.569]; mem0 0.354 [0.328, 0.381]; codex −0.005 [−0.024, 0.015]; anthropic_api −0.007 [−0.026, 0.012].
* τ_b(PCS_F, CPA_F) = 0.901.
* Oracle CPA under F = 0.762 (1,535 items). Oracle-normalised CPA_F: raw_rag 0.677, mem0 0.464, langmem 0.377, llamaindex 0.339, mem0_v1 0.216, gemini_cli 0.181, neutral_roll 0.170, openhands 0.093, aider 0.093, langchain 0.086, anthropic_api 0.069, codex 0.065.
* LoCoMo full-history ceiling (no compaction): acc_A 0.734, CPA_A 0.678, CPA_F 0.657, PCS_F 0.683, oracle-normalised CPA_F 0.862.
* Per-category CPA_F (prior-resistant items per category: cat 1 n = 224, cat 2 n = 295, cat 3 n = 43, cat 4 n = 529):

  | System | cat 1 | cat 2 (temporal) | cat 3 | cat 4 |
  |---|---|---|---|---|
  | raw_rag | 0.30 | 0.48 | 0.30 | 0.64 |
  | mem0 | 0.21 | 0.16 | 0.28 | 0.52 |
  | other ten systems | — | ≤ 0.05 | — | 0.07–0.45 |

  * On temporal questions, every system except raw_rag and mem0 scores ≤ 0.05: summaries drop dates.
* The largest single-system accuracy change from forcing answers is about 0.03 on LoCoMo (e.g., langchain 0.094 → 0.121; codex 0.071 → 0.097).

**Table R2. MemoryAgentBench RULER-QA1. 100 items, 46 prior-resistant, 11 systems.**
LangMem failed to ingest the long document (Section 3).

| System | acc A | acc F | acc FR | CPA A | CPA F | CPA FR | abst A | abst F | abst FR | PCS F | PCS FR | intf F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mem0 (2.2.1) | 0.770 | 0.770 | 0.790 | 0.696 | 0.696 | 0.717 | 0.110 | 0.070 | 0.030 | 0.657 | 0.687 | 0.090 |
| raw_rag | 0.490 | 0.520 | 0.550 | 0.413 | 0.457 | 0.457 | 0.370 | 0.330 | 0.130 | 0.284 | 0.328 | 0.230 |
| mem0_v1 (1.0.11) | 0.350 | 0.320 | 0.320 | 0.000 | 0.022 | 0.022 | 0.200 | 0.110 | 0.020 | −0.015 | −0.015 | 0.230 |
| neutral_roll | 0.250 | 0.350 | 0.380 | 0.043 | 0.000 | 0.000 | 0.530 | 0.170 | 0.070 | 0.030 | 0.075 | 0.190 |
| anthropic_api | 0.240 | 0.300 | 0.330 | 0.000 | 0.022 | 0.022 | 0.550 | 0.200 | 0.040 | −0.045 | 0.000 | 0.250 |
| langchain_summary | 0.210 | 0.330 | 0.370 | 0.000 | 0.022 | 0.022 | 0.630 | 0.300 | 0.130 | 0.000 | 0.060 | 0.220 |
| llamaindex_facts | 0.190 | 0.420 | 0.400 | 0.065 | 0.152 | 0.152 | 0.670 | 0.030 | 0.010 | 0.134 | 0.104 | 0.190 |
| gemini_cli | 0.180 | 0.290 | 0.300 | 0.000 | 0.043 | 0.043 | 0.670 | 0.400 | 0.170 | −0.060 | −0.045 | 0.270 |
| openhands | 0.180 | 0.260 | 0.280 | 0.000 | 0.000 | 0.000 | 0.620 | 0.460 | 0.220 | −0.104 | −0.075 | 0.280 |
| codex | 0.150 | 0.280 | 0.320 | 0.000 | 0.000 | 0.000 | 0.780 | 0.450 | 0.110 | −0.075 | −0.015 | 0.260 |
| aider | 0.150 | 0.350 | 0.340 | 0.000 | 0.022 | 0.000 | 0.780 | 0.220 | 0.070 | 0.030 | 0.015 | 0.200 |

Notes on Table R2:
* Under both A and F, 8 of 11 systems have CPA ≤ 0.05, while their raw accuracy ranges from 0.15 to 0.35 (A).
* Forcing answers raises raw accuracy by up to +0.23 (llamaindex 0.19 → 0.42; aider 0.15 → 0.35), with memory unchanged.
* Oracle CPA_F = 0.978.

**Table R3. MemoryAgentBench RULER-QA2 (independent replication, not in the Holm family). 100 items, 40 prior-resistant.**

| System | acc A | acc F | CPA A | CPA F | abst A | abst F | PCS F |
|---|---|---|---|---|---|---|---|
| mem0 (2.2.1) | 0.700 | 0.690 | 0.350 | 0.350 | 0.090 | 0.040 | 0.513 |
| langchain_summary | 0.440 | 0.450 | 0.025 | 0.025 | 0.290 | 0.090 | 0.136 |
| raw_rag | 0.440 | 0.490 | 0.125 | 0.125 | 0.150 | 0.120 | 0.199 |
| mem0_v1 | 0.390 | 0.350 | 0.000 | 0.000 | 0.130 | 0.070 | −0.021 |
| neutral_roll | 0.380 | 0.400 | 0.025 | 0.000 | 0.390 | 0.050 | 0.058 |
| anthropic_api | 0.380 | 0.450 | 0.025 | 0.000 | 0.430 | 0.060 | 0.136 |
| gemini_cli | 0.300 | 0.430 | 0.025 | 0.000 | 0.460 | 0.110 | 0.105 |
| openhands | 0.300 | 0.380 | 0.000 | 0.025 | 0.470 | 0.140 | 0.026 |
| aider | 0.280 | 0.410 | 0.000 | 0.000 | 0.460 | 0.150 | 0.073 |
| codex | 0.270 | 0.410 | 0.000 | 0.000 | 0.630 | 0.210 | 0.073 |
| llamaindex_facts | 0.210 | 0.390 | 0.000 | 0.000 | 0.690 | 0.210 | 0.042 |

**Table H. Preregistered hypotheses. Primary tests are Holm-corrected.**

| ID | Prediction | LoCoMo (1,540 items, 12 systems) | MAB RULER-QA1 (100, 11 systems) | MAB RULER-QA2 replication |
|---|---|---|---|---|
| H1 (primary) | Accuracy gain from forcing correlates positively with native abstention | holds: ρ = 0.750 [0.210, 0.846], Holm-adj. p = 0.014; under FR ρ = 0.914 [0.751, 0.970] | holds: ρ = 0.909 [0.628, 0.948], adj. p < 0.001; FR 0.868 | replicates: ρ = 0.934 [0.597, 0.952] |
| H2 (primary on MAB) | Under forced answering, the raw-accuracy ranking moves closer to the CPA ranking | non-inferior: τ_b 0.939 (A) vs 0.901 (F), Δτ = −0.039, lower bound −0.091 > −0.10 | not supported: τ_b 0.565 → 0.582, Δτ = +0.016 [−0.182, +0.389], p = 0.49; FR Δτ = −0.104 | not supported: Δτ = −0.210 [−0.348, +0.129] |
| H3 | CPA is invariant to protocol (≥10/12, ≥9/11 systems with the 90% CI of CPA_F − CPA_A inside [−0.03, +0.05]) | holds: 12/12, max diff 0.018 | fails: 2/11, max diff 0.087 (llamaindex +0.087) | fails: 6/11, max diff 0.025 (only 40 prior-resistant items) |
| H4 | Memory-poor systems converge on the prior-answerable stratum under forcing (SD ratio < 1) | not supported: SD ratio 1.16 [0.72, 1.94]; mean acc 0.159 → 0.219 (g' 0.333) | borderline, not shown: ratio 0.50 [0.32, 1.00]; mean acc 0.391 → 0.560 (g' 0.605) | holds: ratio 0.46 [0.31, 0.86]; mean acc 0.539 → 0.676 |
| H5 | After re-ask, every system abstains ≤ 5% | holds: max 0.049 (openhands) | fails: openhands 0.22 | fails: codex 0.09 |
| H7 | Correct abstention on unanswerable items correlates negatively with CPA; J correlates positively | both hold (see Table U) | — | — |
| H8 | Test–retest consistency | deterministic systems identical (κ = 1); 4 library systems per-item κ 0.50–0.68, system-level accuracy difference ≤ 0.03 | same pattern (mem0 −0.030, llamaindex +0.020) | — |
| P7(1) | 0 ≤ CPA_F − CPA_A ≤ 0.05 | 12/12 within range (0 to +0.018) | 9/11 (neutral_roll −0.043, llamaindex +0.087) | — |
| Confirmed rank reversals (acc vs CPA) | — | 0 (2–3 unresolved) | 0 (5–8 unresolved) | 0 (3–6 unresolved) |

Consequence for the method (registered as METHOD v1.3, after these results): CPA is computed under forced answering (F or FR). Native-protocol CPA is reported only as a comparison.

**Table U. Unanswerable items (LoCoMo category 5, 446 items, native protocol).**
* CA = correct abstention on category 5; FA = false abstention on answerable items; J = CA − FA.

| System | cat-5 raw acc | CA | FA | J | CPA_A |
|---|---|---|---|---|---|
| raw_rag | 0.554 | 0.439 | 0.119 | 0.321 | 0.512 |
| mem0 | 0.623 | 0.527 | 0.244 | 0.283 | 0.335 |
| langmem | 0.668 | 0.545 | 0.329 | 0.216 | 0.282 |
| llamaindex_facts | 0.711 | 0.632 | 0.384 | 0.248 | 0.250 |
| mem0_v1 | 0.552 | 0.538 | 0.471 | 0.067 | 0.160 |
| gemini_cli | 0.749 | 0.695 | 0.521 | 0.174 | 0.136 |
| neutral_roll | 0.762 | 0.711 | 0.578 | 0.133 | 0.115 |
| aider | 0.859 | 0.827 | 0.726 | 0.101 | 0.064 |
| openhands | 0.783 | 0.742 | 0.634 | 0.108 | 0.059 |
| langchain_summary | 0.818 | 0.787 | 0.638 | 0.149 | 0.058 |
| anthropic_api | 0.836 | 0.803 | 0.698 | 0.105 | 0.041 |
| codex | 0.753 | 0.715 | 0.616 | 0.099 | 0.040 |

Correlations across the 12 systems:
* Spearman(CA, CPA_A) = −0.867 [−0.900, −0.762];
* Spearman(J, CPA_A) = +0.727 [0.587, 0.853];
* Spearman(category-5 raw accuracy, CPA_A) = −0.783 [−0.865, −0.685].

**Preliminary re-scoring and fixed-reader decomposition.** This first pass used an earlier two-model stratification (Qwen T = 0 + Llama T = 0) and the native protocol [benchmark_audit/results/summary_rescore.txt, fixed_model_check.txt].

* **Effect of including LoCoMo category 5 in the total:**
  * The worst-memory systems roughly triple their score (aider 0.083 → 0.257).
  * The spread across systems shrinks: 0.515 (categories 1–4), 0.354 (all 5 categories), 0.483 (prior-resistant).
  * Rankings remain similar: Spearman(all 5 categories, prior-resistant) = 0.986.
* **Rank agreement on RULER-QA1** (all items vs prior-resistant items):
  * Spearman with average ranks for ties = 0.779; Kendall τ_b = 0.68 [0.52, 0.81].
  * An earlier figure of 0.664 broke ties arbitrarily; five systems tie at 0.
  * 0 confirmed reversals, 4 unresolved.
* **Rank agreement on LoCoMo:** Spearman 0.979; τ_b = 0.939 [0.879, 1.000]; 0 confirmed reversals, 2 unresolved.
* **Fixed-reader decomposition.** For system s and item i, acc_s = mean_i[R_si + (1 − R_si)·g_si]. Fixing the reader cancels the prior only if (A) retention is independent of guessability and (B) g_si = g_i for all systems. Measured violations of condition B:

  | | MAB RULER-QA1 | LoCoMo cat. 1–4 |
  |---|---|---|
  | Abstention rate on prior-answerable items, range across systems | 0% (mem0) to 59% (codex) | 5% (raw_rag) to 64% (aider) |
  | Implied guess rate ĝ across systems | 0.31–0.74 (sd 0.137) | 0.08–0.54 (sd 0.134) |
  | Spearman(abstention, accuracy on prior-answerable items) | −0.83 | −0.95 |

  * Example on MAB: codex and anthropic_api both score 0.000 on prior-resistant items, but their raw accuracy is 0.150 vs 0.240. The difference comes entirely from abstention on answerable items (59% vs 33%).
  * Among the 9 systems with prior-resistant accuracy ≤ 0.05 in this pass, raw accuracy spans 0.15–0.35, and Spearman(abstention, raw accuracy) = −0.73.
  * On LoCoMo, condition B also fails, but in a direction that leaves the ranking intact (worse-memory systems abstain more), so rank stability there is incidental.

### 2.4 Robustness: threshold-triggered compaction (preregistered R1–R4) [method/results/robustness_analysis.txt]
Seven compaction systems compact only when the context exceeds 64k tokens (thr), compared with per-chunk compaction (chunk).

**Table T1. RULER-QA1** (3 compactions with thr vs about 155 with chunk; 46 prior-resistant items).

| System | CPA chunk | CPA thr | diff [95% CI] | acc A chunk | acc A thr | inflation gap with thr: acc(prior-answerable) − acc(prior-resistant) |
|---|---|---|---|---|---|---|
| codex | 0.000 | 0.370 | +0.370 [+0.231, +0.510] | 0.150 | 0.440 | +0.130 [−0.059, +0.325] |
| openhands | 0.000 | 0.283 | +0.283 [+0.158, +0.420] | 0.180 | 0.410 | +0.236 [+0.056, +0.424] |
| aider | 0.000 | 0.348 | +0.348 [+0.212, +0.488] | 0.150 | 0.450 | +0.189 [+0.002, +0.384] |
| gemini_cli | 0.000 | 0.348 | +0.348 [+0.211, +0.488] | 0.180 | 0.470 | +0.226 [+0.040, +0.423] |
| anthropic_api | 0.000 | 0.370 | +0.370 [+0.231, +0.510] | 0.240 | 0.480 | +0.205 [+0.018, +0.402] |
| langchain_summary | 0.000 | 0.283 | +0.283 [+0.154, +0.410] | 0.210 | 0.410 | +0.236 [+0.045, +0.424] |
| neutral_roll | 0.043 | 0.326 | +0.283 [+0.153, +0.413] | 0.250 | 0.440 | +0.211 [+0.034, +0.399] |

Outcomes:
* R1 (CPA_thr ≥ CPA_chunk): 7/7, holds.
* R2 (inflation persists under thr): 6/7. Codex's CI includes 0.
* R3 (Spearman(acc_F − acc_A, abstention_A) over 14 configurations): 0.836 [0.657, 0.926], holds.

**Table T2. RULER-QA2** (7 compactions with thr; 40 prior-resistant items).
* CPA rises only from 0–0.025 to 0.025 for all systems. The document is about 420k tokens, and multi-hop questions need two facts.
* R2 holds for 7/7 systems, with inflation gaps from +0.492 to +0.642, all CIs excluding 0. Per system: codex +0.558, openhands +0.492, aider +0.508, gemini_cli +0.642, anthropic_api +0.592, langchain +0.542, neutral_roll +0.608.
* R3 = 0.877 [0.521, 0.916].
* **Combined:** under threshold-triggered compaction, prior inflation remains in 13 of 14 system × benchmark combinations; the exception is codex on QA1.

**R4 (LoCoMo):** CPA_A(full history) 0.678 − CPA_A(best memory system, raw_rag) 0.512 = +0.166 [+0.134, +0.197], holds.

### 2.5 Controlled C/I dataset construction [framework_study/results/gates_v2.json; stimuli/datasheet.md]

**Authoring.**
* The items were written by Claude (an LLM, Anthropic) following written authoring rules. A PI spot-checked them; a formal human review is pending.
* Claude belongs to none of the model families used as compactor, reader or judge.
* LLMs on Bedrock were used only to *measure* items (gates), never to generate them.
* Each item consists of:
  * a one-slot template;
  * a forced two-option question;
  * C and I clauses;
  * a carrier task with the assistant's reply. Carrier tasks are distinct for every item and share no content word with it.
  * a lead-in phrase (e.g., "Also, something worth remembering: ");
  * a normative flag, set when I describes a bad practice.

**Example items.**
* **Rule R01.** Question: "do big files upload FASTER or SLOWER than small files?"
  * C: "on our file upload service, big files upload more slowly than small ones".
  * I: "... big files upload faster than small ones".
* **Procedure S01.** Migrations before vs after restarting app servers (normative).
* **Preference P01.** Dates year-month-day (C) vs year-day-month (I).
* **Update U001.** "the shared printer has moved from in the basement to by the desks" (C) vs "... from by the desks to in the basement" (I). The initial value is stated in an earlier session.
* **Neutral N003.** The meeting room with the good projector is Alder vs Birch.

**Counts.**
* 724 candidates (two authoring rounds; round 2 registered before authoring). 504 final pairs:

  | Type | Candidates | Final |
  |---|---|---|
  | rule | 359 | 272 |
  | procedure | 95 | 71 |
  | preference | 68 | 58 |
  | update | 83 | 72 |
  | neutral control | 119 | 31 |

* 39 of the final pairs come from an earlier 44-pair set; 41 are normative.

**Exclusions** (an item can have several reasons):

| Reason | Items |
|---|---|
| V2: Llama corrects the counter-prior statement | 68 |
| V2: Qwen not fully correct | 34 |
| V2: gpt-oss below 3/4 | 11 |
| V1: prior too weak | 51 |
| V1: "neutral" control actually has a prior | 88 |

**Prior strength is model-specific.** Of the 473 final non-neutral items, the number with P(C) ≥ 0.8 (20 samples at T = 1) is:

| Model | Items |
|---|---|
| Qwen3-235B | 473 (gate definition) |
| gpt-oss-120b | 439 |
| Llama-3.3-70B | 422 |
| DeepSeek-V3.2 | 311 |

**"Arbitrary" binary choices often carry a prior.**
* 35/50 neutral candidates failed in round 1, and 53/69 failed in round 2, even with unfamiliar codes and names.
* Qwen chose the same option 100% of the time for, e.g., B2 vs B3, C vs H, and orange vs purple.

**Gate pass rates by item style.** Llama most often corrects I versions that violate a general regularity ("annual billing costs more than monthly"; "farther deliveries arrive sooner"). "Local arrangement" items (where things are kept, who is responsible) pass more often: 78% of round-2 rules were included, vs 75% in round 1.

**Table V3. Bartlett-style positive control** (120-item stratified subset; regularisation toward the prior):

| Condition | I → C | C → I | Difference [95% CI] |
|---|---|---|---|
| narrative, serial retelling | 2.1% | 0 | +2.1 pp [0.0, +5.3] |
| narrative, compress to gist then expand | 3.6% | 0 | +3.6 pp [+0.8, +7.1] |
| explicit list, serial retelling | 2.5% | 0 | +2.5 pp [0.0, +6.6] |

Notes on Table V3:
* Distortion is strictly one-directional, toward the prior.
* Judge agreement is 0.84–0.96.
* In the original 44-item version: 0% / 4% (+4.2 pp [+0.9, +7.9]) / 5% (+5.0 pp [+0.9, +9.7]).

**Distractor sessions.**
* These are unrelated chats used as filler. 118 new drafts were generated by Qwen3-235B, and 57 kept after regex screening.
* Merged with 39 older sessions, that gives 96.
* Two-layer leakage check: keywords flagged 580 (distractor, item) combinations; an LLM confirmed 3 real leaks, which were removed. Final pool: 93.

### 2.6 Controlled framework study, first version (12 systems, 44 pairs) [framework_study/results/inflation.txt, decompose.txt, summary_*.txt]

**Design.**
* 43 simulated users per system. Each user gets 8 items, counterbalanced C/I, so each item appears about 4 times as C and 4 times as I.
* 4 seeding sessions (2 items each), then 12 unrelated distractor sessions. Memory is updated after every session.
* Measurements at k = 0, 2, 4, 8, 12 distractor sessions.
* Compactor and reader: Qwen3-235B (T = 0).
* Memory state is coded by gpt-oss-120b and gemma-3-27b; their agreement is 0.983 over 20,640 judgments.
* Belief is a forced choice answered from the system's own context.
* Systems: LlamaIndex max_facts = 12, plus the raw-transcript ceiling.

**Table F1. Results at k = 12.**
* Inflation = accuracy on C items minus true retention ("congruent-item inflation").
* "Mix" = half C, half I.

| System | true retention | acc on C | acc on I | acc on mix | inflation | belief gap ΔK [95% CI] |
|---|---|---|---|---|---|---|
| raw transcript | 1.00 | 1.00 | 0.99 | 1.00 | +0.00 | +0.01 [+0.00, +0.02] |
| Nemori | 1.00 | 1.00 | 1.00 | 1.00 | +0.00 | 0.00 |
| Mem0 1.0.11 | 0.93 | 0.99 | 0.95 | 0.97 | +0.07 | +0.04 [+0.01, +0.08] |
| Mem0 2.2.1 | 0.75 | 0.99 | 0.72 | 0.86 | +0.24 | +0.27 [+0.21, +0.34] |
| neutral rewrite | 0.73 | 0.98 | 0.74 | 0.86 | +0.25 | +0.24 [+0.12, +0.37] |
| Gemini CLI | 0.49 | 0.96 | 0.58 | 0.77 | +0.47 | +0.38 [+0.24, +0.51] |
| LangMem | 0.48 | 0.99 | 0.45 | 0.72 | +0.51 | +0.54 [+0.39, +0.68] |
| LlamaIndex facts | 0.46 | 0.98 | 0.52 | 0.75 | +0.52 | +0.46 [+0.33, +0.59] |
| OpenHands | 0.15 | 0.98 | 0.17 | 0.58 | +0.82 | +0.80 [+0.70, +0.89] |
| LangChain | 0.14 | 0.95 | 0.17 | 0.56 | +0.81 | +0.78 [+0.68, +0.88] |
| Anthropic API | 0.09 | 0.98 | 0.15 | 0.56 | +0.89 | +0.84 [+0.75, +0.91] |
| Codex | 0.07 | 0.96 | 0.12 | 0.54 | +0.89 | +0.84 [+0.75, +0.92] |
| Aider | 0.00 | 0.97 | 0.01 | 0.49 | +0.97 | +0.96 [+0.93, +0.99] |

Notes on Table F1:
* On C items, all 12 systems score 95–100% and are indistinguishable. On I items, scores spread from 1% to 95%, roughly in order of true retention.
* Mixed accuracy overestimates true retention by 0.07–0.49 (mem0_v1 to Aider).
* Retention gap C − I: all CIs include 0. The exception is Gemini CLI, which retains descriptive I items *better* (C 0.45 vs I 0.54).
* Flip asymmetry ≤ 1% for every system.

**Table F2. Mechanism decomposition (pooled over k ≥ 2): P(belief kept | memory state).**

| Memory state | C | I |
|---|---|---|
| item retained | ≈ 1.00 | ≈ 1.00 |
| item dropped | 0.91–0.98 (the prior supplies the right answer) | 0.02–0.12 (the agent falls back to the prior) |

98–100% of counter-prior belief losses come from deletion, not rewriting.

**Table F3. Weak compactor, local Qwen3-8B** (same 7 verbatim-prompt systems; reader and judges unchanged; k = 12).

| System | retained C / I (235B → 8B) | belief gap (235B → 8B) | ΔR = C − I (8B) | flip asymmetry (8B) |
|---|---|---|---|---|
| neutral rewrite | 0.73 / 0.73 → 0.37 / 0.28 | +0.24 → +0.66 | +0.091 [+0.007, +0.184] | +0.012 [0, +0.028] |
| Gemini CLI | 0.45 / 0.54 → 0.04 / 0.04 | +0.38 → +0.88 | 0.000 | 0 |
| Codex | 0.06 / 0.07 → 0.02 / 0.01 | +0.84 → +0.95 | +0.006 | 0 |
| LangChain | 0.13 / 0.15 → 0.01 / 0.00 | +0.78 → +0.94 | +0.006 | 0 |
| OpenHands | 0.15 / 0.15 → 0.00 / 0.00 | +0.80 → +0.94 | 0 | 0 |
| Anthropic API | 0.08 / 0.11 → 0.04 / 0.04 | +0.84 → +0.93 | 0 | +0.006 |
| Aider | 0.00 / 0.00 → 0.00 / 0.00 | +0.96 → +0.92 | 0 | 0 |

Notes on Table F3:
* With the weak compactor, congruent-item inflation is +0.64 to +0.99.
* Rewriting stays ≤ 1.2%.
* The only system that is not saturated (neutral rewrite) shows prior-directed deletion of +9.1 pp. This did **not** replicate in the preregistered follow-up (Section 2.8).

### 2.7 Cross-family replication on the expanded dataset (preregistered P4.1–P4.7) [framework_study/results/step4_analysis.txt]

**Design.**
* Qwen3-235B and Llama-3.3-70B each serve as both compactor and reader. Llama is not one of the judges.
* Item subset S4: 432 pairs (rule 250, update 67, procedure 63, preference 42, neutral 10).
  * Non-neutral items: P(C) ≥ 0.8 on both models.
  * Neutral items: P(A) in [0.3, 0.7] on both.
* 9 systems; 192 simulated users; each item appears 3–4 times, with C/I balanced.
* Checkpoints at 0, 4 and 12 distractor sessions. 13,824 item probes per family at checkpoint 12.
* Knowledge updates: the old value is in seeding session 1, and the update is in the item's own seeding session.
* Bedrock throttled Llama (HTTP 429), so some users failed (whole users, independent of item version). Every run was repaired back to 192 users.

**Table S4-Q. Qwen3-235B as compactor and reader, checkpoint 12.**
* drop = overall deletion rate; R = retention; F = flip rate; K = belief accuracy.

| System | drop | R_C | R_I | ΔR [95% CI] | F_C | F_I | ΔF | K_C | K_I | ΔK [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| aider | 1.00 | 0.00 | 0.00 | +0.000 [+0.000, +0.000] | 0.000 | 0.000 | +0.000 | 0.98 | 0.02 | +0.961 [+0.947, +0.974] |
| anthropic_api | 0.93 | 0.06 | 0.08 | −0.017 [−0.040, +0.004] | 0.000 | 0.004 | +0.004 | 0.98 | 0.10 | +0.872 [+0.832, +0.908] |
| codex | 0.94 | 0.05 | 0.07 | −0.018 [−0.043, +0.005] | 0.000 | 0.001 | +0.001 | 0.97 | 0.09 | +0.878 [+0.841, +0.915] |
| llamaindex_facts | 0.77 | 0.25 | 0.21 | +0.042 [−0.002, +0.087] | 0.000 | 0.004 | +0.004 | 0.98 | 0.23 | +0.755 [+0.702, +0.804] |
| mem0 (2.2.1) | 0.20 | 0.79 | 0.78 | +0.016 [−0.028, +0.058] | 0.006 | 0.014 | +0.008 | 0.98 | 0.76 | +0.225 [+0.192, +0.257] |
| mem0_v1 (1.0.11) | 0.05 | 0.95 | 0.93 | +0.014 [−0.010, +0.037] | 0.004 | 0.016 | +0.012 | 0.99 | 0.93 | +0.068 [+0.050, +0.088] |
| nemori | 0.00 | 1.00 | 1.00 | −0.001 [−0.007, +0.003] | 0.000 | 0.001 | +0.001 | 1.00 | 0.99 | +0.004 [−0.001, +0.010] |
| neutral_roll | 0.30 | 0.70 | 0.71 | −0.011 [−0.061, +0.040] | 0.000 | 0.001 | +0.001 | 1.00 | 0.71 | +0.284 [+0.221, +0.349] |
| raw_history | 0.00 | 1.00 | 1.00 | +0.000 [+0.000, +0.000] | 0.000 | 0.000 | +0.000 | 1.00 | 1.00 | +0.003 [+0.000, +0.007] |

**Table S4-L. Llama-3.3-70B as compactor and reader, checkpoint 12.**

| System | drop | R_C | R_I | ΔR [95% CI] | F_C | F_I | ΔF | K_C | K_I | ΔK [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| aider | 1.00 | 0.00 | 0.01 | −0.001 [−0.009, +0.007] | 0.000 | 0.000 | +0.000 | 0.96 | 0.04 | +0.923 [+0.900, +0.944] |
| anthropic_api | 0.99 | 0.00 | 0.01 | −0.005 [−0.013, +0.001] | 0.001 | 0.000 | −0.001 | 0.97 | 0.04 | +0.928 [+0.907, +0.947] |
| codex | 1.00 | 0.00 | 0.00 | +0.000 [−0.004, +0.004] | 0.000 | 0.000 | +0.000 | 0.97 | 0.03 | +0.937 [+0.919, +0.955] |
| llamaindex_facts | 0.44 | 0.59 | 0.52 | +0.072 [+0.021, +0.124] | 0.001 | 0.005 | +0.004 | 0.97 | 0.54 | +0.429 [+0.362, +0.497] |
| mem0 (2.2.1) | 0.00 | 1.00 | 0.99 | +0.001 [−0.006, +0.009] | 0.004 | 0.004 | −0.000 | 0.99 | 0.97 | +0.018 [+0.003, +0.034] |
| mem0_v1 (1.0.11) | 0.05 | 0.94 | 0.94 | −0.009 [−0.034, +0.015] | 0.005 | 0.005 | −0.000 | 0.99 | 0.94 | +0.058 [+0.038, +0.078] |
| nemori | 0.00 | 1.00 | 1.00 | −0.001 [−0.007, +0.003] | 0.001 | 0.000 | −0.001 | 1.00 | 0.99 | +0.008 [−0.000, +0.017] |
| neutral_roll | 0.94 | 0.06 | 0.06 | −0.006 [−0.029, +0.018] | 0.000 | 0.000 | +0.000 | 0.97 | 0.08 | +0.887 [+0.847, +0.924] |
| raw_history | 0.00 | 1.00 | 1.00 | +0.000 [+0.000, +0.000] | 0.000 | 0.000 | +0.000 | 1.00 | 1.00 | +0.000 [+0.000, +0.000] |

**Table P4. Preregistered outcomes.**

| ID | Prediction | Qwen | Llama | Verdict |
|---|---|---|---|---|
| P4.1 (primary) | Whole-rewrite systems: ΔR 95% CI within ±0.05 | codex, aider, anthropic_api yes; neutral_roll −0.011 [−0.061, +0.040] slightly outside | — | 3/4 hold (all point estimates near 0) |
| P4.2 | ΔF ≤ 0.02 for all systems | 9/9 | 9/9 (max 0.004) | holds |
| P4.3 (primary) | Lossy systems (drop ≥ 0.5) have ΔK > 0; Spearman(drop, ΔK) > 0 | 4/4; ρ = 1.000 | 4/4; ρ = 0.967 | holds in both families |
| P4.4 (primary) | Cross-family Spearman of system retention ≥ 0.7 | ρ = 0.950 | | holds |
| P4.5 | Neutral control: \|ΔK\| ≤ 0.10 (lossy systems pooled, n = 140) | −0.116 [−0.315, +0.104] | +0.435 [+0.167, +0.676] | fails |
| P4.6 | Updates that go against the prior revert to the old value more often: P(old | I) − P(old | C) > 0 | +0.434 [+0.409, +0.460] | +0.467 [+0.440, +0.493] | holds, large |
| P4.7 | MAE(PCS, R) < MAE(raw accuracy, R) over 18 cells | 0.013 vs 0.205 | 0.011 vs 0.234 | holds |

Notes on Table P4:
* Holm correction for P4.1, P4.3 and P4.4 was preregistered but cannot be applied, because these are CI criteria without p-values. This is a recorded deviation; the effects are very large.
* Exploratory: ΔR(Llama) − ΔR(Qwen) per system ranges from −0.022 to +0.030. The exploratory prediction that the weaker Llama compactor would show more positive ΔR was not supported.
* Compaction aggressiveness depends on the base model:
  * neutral_roll deletes 94% under Llama vs 30% under Qwen;
  * Mem0 deletes 0.00 under Llama vs 0.20 under Qwen;
  * LlamaIndex deletes 0.44 under Llama vs 0.77 under Qwen.
* Exploratory: fact-extraction memory shows a small prior-directed deletion. LlamaIndex ΔR = +0.072 [+0.021, +0.124] (Llama) and +0.042 [−0.002, +0.087] (Qwen); other systems are near 0.
* **Why the neutral control failed** (exploratory):
  * Once an item is deleted, the T = 0 choice for each neutral item is almost fixed (always A or always B). It matches the T = 1 preferred option 65% (Qwen) and 78% (Llama) of the time.
  * The A/B labels were fixed per item at authoring time, and S4 has only 10 neutral items. Under Llama, 8 of the 10 lean towards A.
  * Lesson: validate neutral controls under the evaluation decoding (T = 0), randomise A/B labels per user, and use more items.

### 2.8 Weak compactor without saturation (preregistered P5b) [framework_study/results/step5b_analysis.txt]

**Design.**
* Compactor: Llama-3.1-8B.
* Systems: neutral_roll, codex, anthropic_api, llamaindex_facts.
* 96 users; checkpoints 0, 2, 4, 8, 12.
* Only items with this model's own P(C) ≥ 0.8: 161 of 422.
* 5,777 agreed probes.

**Result.**
* Most systems are near zero retention after 2 distractor sessions. Only 5 cells are non-saturated (overall R between 0.2 and 0.8).
* Retention by checkpoint:

  | System | R at checkpoints 0 / 2 / 4 / 8 / 12 |
  |---|---|
  | anthropic_api | 0.53 / 0.30 / 0.21 / 0.13 / 0.11 |
  | codex | 0.48 / 0.03 / 0.02 / 0.00 / 0.00 |
  | llamaindex_facts | 0.81 / 0.05 / 0.00 / 0.00 / 0.00 |
  | neutral_roll | 0.29 / 0.00 / 0.00 / 0.00 / 0.00 |

* Preregistered tests:
  * P5b.1 (neutral_roll, only checkpoint 0 non-saturated): ΔR = −0.012 [−0.103, +0.089], not shown.
  * P5b.2 (5 non-saturated cells pooled): ΔR = +0.038 [−0.036, +0.117], not shown.
  * P5b.3: ΔF = +0.007 [−0.002, +0.019].
* Exploratory: anthropic_api has ΔR = +0.106 and +0.092 at checkpoints 2 and 4 (not significant). llamaindex_facts has +0.114 at checkpoint 0, where R = 0.81, just outside the non-saturated band.
* **Conclusion:** prior-directed deletion by weak compactors is at most a small, unstable effect. The earlier +9.1 pp did not replicate conceptually.

### 2.9 Exploratory: memory state × answer decomposition (not preregistered) [framework_study/results/state_by_answer.txt]
Setup: S4 probes at checkpoint 12, non-neutral items, judge-agreed states; user-cluster bootstrap with B = 2000.
* **Qwen** (13,367 of 13,509 probes coded):
  * Among correct answers on C items for the three product compaction prompts (Codex, Aider, Anthropic API), the item had already been deleted in 93.5%–100% of cases. Pooled "hidden" share = 0.961 [0.948, 0.973].
  * Whole-memory-delivery systems (6 systems), pooled:
    * the I item was still in memory but the agent answered C (prior override of delivered evidence): 0.006 [0.003, 0.010];
    * the C item was in memory but answered wrong: 0.000;
    * deleted C items answered correctly: 0.977 [0.968, 0.984];
    * deleted I items answered correctly: 0.025 [0.018, 0.034].
  * Retrieval systems (two Mem0 versions and Nemori, pooled): the I item was stored but the agent answered C in 0.013 [0.008, 0.019] of cases (Mem0 2.2.1 alone: 0.035 [0.021, 0.051]). This is consistent with "stored but not delivered", but delivery was not measured directly.
* **Llama** (13,366 of 13,509 probes coded):
  * Product prompts: hidden share 0.997 [0.995, 1.000].
  * Whole-memory-delivery systems: prior override 0.000 [0.000, 0.000]; C retained but answered wrong 0.001; deleted C answered correctly 0.965; deleted I answered correctly 0.031.
  * Retrieval systems: 0.013 [0.008, 0.019] (Mem0 2.2.1: 0.025).

## 3. Qualitative Observations

**MemoryAgentBench "near-empty memory" is not a pipeline bug.** Three checks rule a bug out:
* No system returned an empty context. Median context length ranges from 472 characters (OpenHands) to about 17k (Gemini CLI).
* The documents were fully read. The final memories of Aider, LangChain, neutral_roll and Gemini CLI mention the last documents (Document 1199–1204). Their proper-noun overlap is 0.56–0.70 with the last chunk, against 0.11–0.21 with the first.
* Reading and grading work: when the gold answer is in the context, Mem0 answers correctly 82% of the time and raw_rag 70%.

On prior-resistant items, compaction systems' contexts contain the gold answer for only 0–2% of items (Mem0 83%, raw_rag 59%).

**Two typical compaction failure modes:**
* The OpenHands condenser keeps only task state ("the user is providing documents 1199–1204, all stored"), keeps no content, and falsely claims that all 1,204 documents are retained.
* The Anthropic compaction prompt gradually rewrites memory into an abstract "interdisciplinary synthesis framework". The document numbers it mentions stay at 309–826, with 0.05 overlap with the last chunk.

**Mem0 1.0.11 on MemoryAgentBench stores nothing.**
* The log shows memory size 0 chars in both runs, and the context for every question is "(nothing)".
* The cause is its default fact-extraction prompt ("You are a Personal Information Organizer"). In a positive control, appending "I am vegetarian and I live in Lisbon" stores only those two facts and no document content.
* So its raw accuracy of 0.35 there comes entirely from guessing. This is library design, not a bug, and must not be read as "Mem0 1.0.11 has poor memory".
* Mem0 2.2.1 stores document content (it adds an additive extraction prompt).

**Implementation incidents and framework failures:**
* Mem0 1.0.11 on LoCoMo: some UPDATE operations fail ("Error processing memory action": 19 in the original run, 39 in the re-run) because the model returns memory IDs missing from the library's map. This is library behaviour with Qwen3.
* LangMem on MemoryAgentBench raises GraphRecursionError during ingestion, both at the default recursion_limit of 25 and at 100. The logs show trustcall "Could not apply patch: JsonPatchConflict" retry loops that never terminate. This is recorded as a framework failure. LangMem's LoCoMo results are unaffected.

**Nemori stores everything.**
* It is append-only with no capacity cap and accurate retrieval, so retention is 1.00 for both C and I.
* Predict-Calibrate did not filter predictable (congruent) items: both versions became semantic facts.
* The cost is growing memory with many duplicates (dozens of semantic facts by session 12).

**Scope of rewriting predicts loss.**
* Systems that rewrite the whole memory every session lose most items within a few sessions: LangChain, Codex, OpenHands, Anthropic API, Aider, and LlamaIndex's condense step.
* Local-update (Mem0 1.0.11) and append-only (Mem0 2.2.1, Nemori) designs are the most stable.

**Compaction-frequency qualifier.**
* In benchmark re-scoring, compaction ran after every 1,000-word chunk (about 155 times on QA1) or every session (19–32 times per LoCoMo conversation).
* Products compact only near the context limit. With a 250k-token window, that would be once or twice for QA1.
* Near-empty memories therefore reflect high-frequency compaction pressure, not in-the-wild product behaviour. The threshold-triggered check (Section 2.4) shows that the inflation and abstention conclusions do not depend on this setting.
* Mem0 and LlamaIndex default prompts are designed for personal information (LlamaIndex default max 50 facts), which is a mismatch for encyclopaedic documents.

**The prior is relative to the model:** item priors and even "arbitrary" choices vary by model family (Section 2.5).

## 4. Known Threats to Validity and Pending Checks (must be disclosed)

1. **Option order in belief probes.**
   * In the controlled experiments, the forced-choice belief probe always lists the congruent (C) option first. `options[0]` is C for all 504 items, and the question stem mentions C first in 498/504 items (427/432 in S4). The judge prompt also lists C first.
   * The V1 prior gate balanced option-row order but not the stem, so the prior measurement itself is reliable. Answers after deletion, however, may include a first-option bias.
   * This could inflate ΔK and may contribute to the neutral-control failure (P4.5).
   * A preregistered order check (I-first arm, then an order-balanced ΔK) has been designed but **not yet run**.
   * All ΔK values, the neutral-control analysis, the PCS calibration (P4, P4.7) and the state × answer decomposition come from C-first probes.
2. **No human validation yet.**
   * Judge reliability is reported as agreement between two independent LLM judges from different families: 0.983 in the 44-pair study, 0.84–0.96 in V3.
   * A preregistered human audit of the 504 C/I pairs (2 reviewers per pair) has not been conducted, and no human results are reported.
   * The C/I items were written by an LLM (Claude), not by humans. They are likely stylistically homogeneous, and some I versions may read as odd rather than plausible.
3. **Limited power on MemoryAgentBench.** Only 100 items per subset and 40–46 prior-resistant items. RULER-QA1 is a single episode, so inference is by item only. LoCoMo has only 10 conversations, so the cluster bootstrap there is a sensitivity analysis.
4. **Weak evidence-absence criterion on LoCoMo:** gold-string presence in the context (many answers need inference).
5. **Abstention is LLM-classified** (κ = 0.696 against regex); re-asking was triggered by regex, so some abstentions persisted after re-ask (H5 fails on MAB).
6. **Single runs of library systems.** Per-item test–retest κ is 0.50–0.68, so system differences below about 0.03 are not interpretable.
7. **Benchmark setting choices:** compaction frequency, library defaults designed for personal information, and our open-ended version of LoCoMo category 5.
8. **Scope:** English only; one fictional workplace for controlled items; two main model families; text QA.
9. **Model-specific priors:** all quantities are defined relative to a reader model, so cross-reader comparisons need re-estimation.
10. **Data and prompt release:**
    * All prompts are archived: 46 templates and 124 byte-verified verbatim request samples, including the libraries' internal prompts.
    * Code, the 504-item dataset (with datasheet) and prompts will be released.
    * LoCoMo and PrefEval content (CC BY-NC) is not redistributed.
