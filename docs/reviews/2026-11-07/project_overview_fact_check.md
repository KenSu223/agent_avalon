# Fact check of the supplied PCME overview

Date: 2026-11-07. Scope: the supplied overview checked against the current worktree's methods, saved results, and analysis code. No new model calls were made. The manuscript was not treated as independent confirmation of its own claims. Existing 2026-11-06 reviews were consulted as additional leads; the main numerical checks below were verified against results/code, and S4 calibration was recomputed from item-level probe records.

## Verdict

The motivation and many numerical results are supported. The overview is not ready to use unchanged: it turns approximate, conditional measurements into claims of exact attribution and universal memory recovery. Its account of forced answering directly contradicts the saved abstention results. Some experiment descriptions also need correction.

The strongest supported claim is that correct answers can conceal missing memory evidence, and that answer protocol materially affects reported accuracy. Resistant-item accuracy and baseline correction provide useful complementary diagnostics. They do not establish a universally identifiable fraction remembered or a uniquely correct full-benchmark ranking.

## Required corrections

1. **Evidence delivery is not stored retention.** The proposed Z concerns evidence in the reader's input. Therefore P(Z=1) is a delivery rate D, encompassing writing, retention, and retrieval. A store may retain a fact without delivering it. Six controlled systems give the reader the whole memory; the two Mem0 versions and Nemori retrieve subsets. Their judge-coded stored retention is not automatically delivered-evidence ground truth. Source: `method/METHOD.md`, terminology amendment; `paper_v2/sec/controlled.tex`.

2. **The probability decomposition is valid; the causal attribution does not follow automatically.** In general, write E[Y_si] = D_si p_si + (1-D_si) h_si. Shared model weights do not ensure equal reading success p across differently structured contexts. The first term counts correct answers when evidence is present; it is not necessarily the causal gain caused by that evidence. If p=1 and missing-evidence success is g, the gain over a no-memory baseline is D(1-g), not D. Define the two branches descriptively unless an attribution assumption is stated.

3. **A shared reader does not fix conditional guessing accuracy in arbitrary contexts.** For answerable items, h_si = a_si q_si, where a_si is the probability of attempting an answer without the evidence and q_si is correctness conditional on attempting. Both can depend on context. The separate closed-book quantity g_i is fixed only after fixing reader, question, prompt, and decoding. Equating q_si or h_si to a closed-book rate requires an additional assumption; it is not implied by a shared reader. Do not identify the measured response prior specifically with pretraining rather than post-training/prompt/decoding effects.

4. **Forced-answer instructions did not eliminate abstention.** QA1 abstention under the forced protocol spans 3%–46%; LoCoMo spans 8.4%–50.7%. Even the follow-up protocol leaves up to 22% on QA1. Replace “This does remove the difference in abstention habits” with “The instruction reduces abstention, but substantial, system-dependent abstention remains.” This is a measured failure, not just a hypothetical limitation. Source: `method/results/protocol_analysis.txt`, H5.

5. **“Available minus forfeited” is not an identified decomposition of the observed protocol contrast.** A forced answer is not guaranteed to equal the answer the same reader would have attempted under the native protocol. QA1 Mem0 1.0.11 falls from 0.35 to 0.32: five previously correct answers become incorrect and two previously incorrect answers become correct. Aider gains 21 correct answers and loses one. Thus the score change is not simply rescued abstentions. Moreover, forced full-set accuracy includes memory-supported answers; it does not directly measure guessing restricted to Z=0. Delete the claimed exact accounting unless counterfactual stability and missing-evidence states are separately established.

6. **“Memory-poor” is supported; “equally empty on every question” is not.** Eight QA1 systems have CPR at most 0.05 under both protocols. Their forced accuracies range 0.26–0.35 and PCS ranges -0.104 to +0.030. These facts do not prove zero delivery on all items, equal missing-evidence guessing, or that the entire native 20-point range is caused by willingness to guess. In particular, OpenHands PCS is -0.104 with the saved 95% interval [-0.203, -0.023], so “all essentially zero” conceals a diagnostic failure. Use “little measured resistant-item performance, with raw scores strongly affected by answer protocol.”

7. **The H2 improvement prediction was not supported; a zero effect was not established.** Changes in Kendall tau are QA1 +0.016 [-0.182, +0.389], QA2 -0.210 [-0.348, +0.129], and LoCoMo -0.039 [-0.091, +0.061]. These intervals permit nonzero effects. The comparison also uses each protocol's own CPR, rather than one invariant ground-truth ranking. “Rankings become random” is an exploratory explanation, not a demonstrated result. A per-system binomial standard error cannot replace a paired comparison on shared questions. No pairwise reversal was confirmed in both directions in the saved analysis.

8. **Prior resistance is empirical, not impossibility.** The stratum is defined by no success in seven reference runs (six Qwen, one Llama, including prompt and temperature variants). Finite failures do not imply g=0. Independent Empty-system checks give small nonzero resistant-item accuracy, with the largest reported one-sided bootstrap 95% upper bound approximately 0.011. This is an aggregate result under the tested empty-context protocol, not a per-question or all-context guarantee. “A correct answer can only come from memory” and “no guessing in it” should become “less exposed to measured closed-book success.” Under the stronger relevant-context no-guessing assumption, expected CPR is mean(D_i p_i), not mean(D_i).

9. **CPR does not settle every ranking question.** It measures performance on the selected resistant subset and still depends on reader success, protocol, and scorer. Representing all questions requires transport assumptions. A small C/I retention gap in a selected binary synthetic collection cannot establish deletion–guessability independence on open-answer public benchmarks. Do not call CPR “true memory.” The repository terminology also needs consistency: the method amendment recommends CPA, code/results use CPR, and the current TeX calls it counter-prior accuracy. Retain CPR as a code label if needed, but define it explicitly rather than inventing an expansion.

10. **PCS needs more than the two assumptions listed.** With true g_i treated as fixed,

    E[PCS_s] = sum_i[D_si(p_si-g_i) + (1-D_si)(h_si-g_i)] / sum_i(1-g_i).

    If h_si=g_i and p_si=1, this becomes sum_i D_si(1-g_i) / sum_i(1-g_i): a guessability-weighted delivery rate. Ordinary mean delivery additionally requires suitable independence or constant weights. Perfect storage alone does not guarantee PCS=1 if retrieval or reading fails. Forced instructions alone do not establish h=g. Under matching conditions, no delivery has expected PCS=0; finite estimates can be negative. A score of 0.30 is not unconditionally “30% remembered.”

    On one shared item set, PCS = (Acc_F - mean(g))/(1-mean(g)). Thus it only uses the mean prior rate for the aggregate score and preserves the accuracy ranking. Individual g_i values are useful for stratification and diagnostics, but the aggregate PCS formula does not by itself exploit their heterogeneity to improve rankings.

11. **The controlled calibration numbers are real but narrowly informative.** Recomputing the 18 cells per family from item-level records gives:

    | Calibration against judge-coded stored retention | Qwen MAE | Llama MAE |
    |---|---:|---:|
    | Raw accuracy | 0.20514 | 0.23401 |
    | Measured-prior PCS | 0.01320 | 0.01120 |
    | Fixed correction 2 × accuracy − 1 | 0.01174 | 0.01195 |

    These are descriptive comparisons, not an equivalence test. The balanced binary design makes average guessing success close to one half, so a fixed correction performs similarly. The result supports calibration in this regime; it is weak evidence for the necessity of estimating every item's prior or for general recovery on heterogeneous open-answer tasks. See `overview_check_recomputed.json` for per-cell values. Retention coding uses agreeing judgments; disagreeing/unparsed cases are excluded.

12. **Do not say deletion is unrelated to congruence universally.** The prespecified equivalence criterion passes for three of four Qwen rewrite systems; neutral rewrite does not pass. LlamaIndex with Llama has a C–I retention gap of +0.072 [0.021, 0.124]. At-floor deletion also cannot reveal selection differences in an interior regime. Report small gaps in the tested rewrite conditions, the inconclusive cell, and the exception. Source: `framework_study/results/step4_analysis.txt`.

13. **Correct specific factual descriptions.**
    - QA1 has 11 evaluated systems, not 12; LangMem fails ingestion. LoCoMo has 12. QA1 native abstention 11%–78%, including Aider 78% and Mem0 1.0.11 20%, is correct.
    - QA1 46/100 and LoCoMo 1,091/1,540 resistant items are correct.
    - The main cross-family collection has 432 selected pairs, 192 simulated histories with eight assigned items each, nine configurations including full history, and checkpoints 0, 4, and 12. Calibration uses checkpoints 4 and 12, giving 18 cells per family. “One word” is too strict; use “the target slot words.” There are neutral controls as well as congruent/incongruent items.
    - Qwen Aider at checkpoint 12 has coded retention 0, raw accuracy 0.49837, and PCS 0.00755. On non-neutral items its C and I accuracies are approximately 0.98 and 0.02, not exactly 1 and 0.
    - The earlier MAEs 0.018 and 0.303 come from 80 framework-by-checkpoint cells with judge-coded retention, not from rule-built reference systems with exactly known retention. The latter support other property tests.
    - A 42-point full-set accuracy gap versus a roughly 68-point resistant-subset gap compares different estimands. It illustrates potential masking; it does not isolate the exact number of points caused by guessing.

14. **Add the omitted limits next to the claims they qualify.** The controlled probes always present C first; the registered order check is still pending in the local status/results. Prior measurement and scored answering differ in prompt/decoding. The neutral-control failure is consistent with this mismatch, but does not by itself isolate a unique cause. The selected population passed immediate comprehension and prior-strength gates. Two independent model families label memory states, but agreement is not error-free ground truth and current human validation is not complete. Public-benchmark contexts were saved, so “we never see what memory kept” should be “we lack independently annotated per-item delivery states.” Product-named results concern prompts/adapters in this harness: frequent compaction is a stress condition, and a 64k-trigger robustness run raises QA1 CPR for seven compaction systems to approximately 0.28–0.37.

## Presentation repairs

Restore the missing summation symbols and display math in the pasted formulas. The text refers to example tables and H2 intervals that are absent from the pasted copy. “Step 4,” “Step 5,” “Phase 1,” and “Section 6” also need a consistent reference scheme. Define QA1/QA2 as MemoryAgentBench RULER-QA1/QA2 and name the reader. Describe g as a measured no-evidence response rate, not an intrinsic constant of a model.

## Source map

- `method/results/protocol_analysis.{txt,json}`: protocols, ranks, abstention, PCS, sample counts.
- `method/results/protocols_mab_ruler_{aider,mem0_v1,openhands}.jsonl`: item-level answer transitions, independently counted in this check.
- `method/results/property_tests_a.{txt,json}`: independent Empty checks and leakage bounds.
- `method/results/property_tests.txt`, `method/property_tests.py:p4`: provenance of the earlier 0.018/0.303 calibration.
- `framework_study/results/probed_*_s4{qwen,llama}.jsonl`: item-level S4 calibration recomputation.
- `framework_study/results/step4_analysis.{txt,json}`, `framework_study/src/analyse_step4.py`: original S4 results and filters.
- `framework_study/src/probe.py`, `method/prior_draws.py`: prompts, decoding, fixed option ordering.
- `STATUS.md`, `framework_study/ORDER_CHECK_DESIGN.md`: outstanding controls and product-evaluation scope.
- `method/METHOD.md`, `paper_v2/sec/formulation.tex`: estimands and documented terminology changes; mathematical interpretations independently checked above.

A shorter replacement overview is provided in `project_overview_revised.md`.
