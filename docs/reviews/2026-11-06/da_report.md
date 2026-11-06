contract_role: da
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: block
trigger: "A central interpretive claim requires substantial re-analysis or an unperformed discriminating comparison, while the descriptive result remains supportable."
block_class: repairable

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

NOT_CALIBRATED. criteria_binding_unavailable. This is a logical and empirical stress test, not a venue-alignment assessment. The manuscript, current STATUS, designs, selected implementation paths and result summaries were checked; no peer reports were consulted and no model calls were made.

The manuscript's strongest assets are its explicit assumptions, saved-context protocol comparisons, and willingness to report failed predictions. In particular, acknowledging zero confirmed leaderboard reversals avoids turning score inflation into an unsupported ranking claim (text: paper_v2/sec/audit.tex, "our claims rest on inflation and confounding"). These assets support a narrower measurement paper even if the proposed mechanistic account needs revision.

### Strongest Counter-Argument

The project convincingly demonstrates that answering correctly need not imply remembering, but its controlled experiment does not yet identify the stronger mechanism or validate a general delivery estimator. An alternative account explains much of the result without memory moving toward a pretraining prior: repeatedly compress peripheral facts until they disappear, then ask a binary question whose first option is always the congruent answer. A reader with a mixture of semantic and positional preferences will produce an increasing C/I answer gap as memory disappears. The failed neutral control is consequential because it shows a substantial gap where the design intended none; the registered order intervention, still outstanding, is what can separate those explanations.

The calibration is also unusually favorable. C/I balancing makes the average guessing rate approximately one half, and V2 selects items the tested models can follow immediately. A generic correction, twice accuracy minus one, consequently tracks retention about as closely as measured-prior PCS. This is a useful sanity check, but not strong evidence that the procedure estimates delivery on heterogeneous open-ended benchmarks. Oracle normalization does not generally remove item difficulty either: it produces a difficulty-weighted delivery rate.

These objections do not invalidate the closed-book audit or descriptive CPA. They change what can be claimed. The original hypothesis concerned prior-directed change in stored memory; the present evidence mainly concerns scoring after information loss, in a selected regime. The paper needs a clean boundary between that defensible PCME contribution, conditional negative findings about writing, and causal statements requiring additional contrasts. Honest scope reduction is sufficient for some claims; the central read-time attribution still needs its discriminating check.

### Bounded checks supporting the findings

For M2, even granting the manuscript's two-state model and A4, oracle-normalized CPA is sum(D_i p_i)/sum(p_i), not generally mean(D_i). With two resistant items having p=(1, 0.5) and D=(0, 1), the normalized score is 1/3 but mean delivery is 1/2. The full oracle ratio similarly weights delivery by p_i−g_i. METHOD.md §2 already describes that latter weighting more accurately than the manuscript. A gold-only oracle also does not establish that the reader's success probability is unchanged in each system's longer or noisier context.

For M3, an exploratory offline recomputation from step4_analysis.json, P4_7.per_cell, used all 18 published system/checkpoint cells per family. Mean absolute error of 2×accuracy−1 against coded retention is 0.011740 for Qwen and 0.011949 for Llama; PCS gives 0.013203 and 0.011196. Thus the impressive calibration persists almost unchanged without measured priors. This does not prove PCS is wrong; it limits what this particular validation discriminates. The existing P5 mixture illustrations are useful additional evidence, but should be reported with their departures and extended to retention correlated with reader difficulty rather than treated as resolving the identification issue.

None of the following is classified Critical: each weakens an important claim, but the benchmark audit and a carefully delimited evaluation contribution survive. The joint effect warrants the repairable D3 block.

#### CRITICAL
| # | Issue | Evidence Anchor | Confidence | Minimum remedy |
|---|---|---|---|---|

#### MAJOR
| # | Issue | Evidence Anchor | Confidence | Minimum remedy |
|---|---|---|---|---|
| M1 | Read-time semantic-prior attribution is confounded with answer position. All 504 pairs put C first in the option list; Step4 probes preserve that order, and nearly all stems do too. V1 balances the list but not the stem and uses T=1, whereas outcome probes use T=0. Neutral gaps of −0.116 and +0.435 therefore cannot yet be assigned specifically to label preferences. The manuscript's explanation and headline belief-gap magnitudes remain provisional. | dataset: framework_study/stimuli/items_v2_final.jsonl, options and C.answer; framework_study/src/probe.py:44; framework_study/ORDER_CHECK_DESIGN.md §§0–5; framework_study/results/step4_analysis.json, P4_5 | 5/5, source and design agree on the confounding | Complete the registered order intervention before definitive mechanism claims; report original, reversed and balanced gaps, neutral outcomes and update sensitivity. If that cannot be done, explicitly label the mechanism unresolved and remove the unique semantic attribution. Order balancing supports an order-averaged response preference; it does not by itself prove its origin is pretraining. |
| M2 | The claimed identification of delivery exceeds the equations. Oracle normalization yields a p-weighted or (p−g)-weighted rate, and reader difficulty can vary with delivered context. CPA remains a descriptive score on resistant items; A4 and a gold-only oracle do not make it a pure measure of delivery. This affects the paper's central promise to separate memory from reading. | text: paper_v2/sec/formulation.tex:34, "removes reader difficulty and estimates the mean delivery rate"; paper_v2/sec/formulation.tex:42–43, "identifies the" and "delivery rate" | 5/5, direct algebraic counterexample under the stated model | Correct the estimands and required invariances; distinguish weighted delivery, mean delivery and answer accuracy. Revisit interpretations of low CPA and oracle-normalized comparisons using these definitions; show a difficulty-dependent delivery reference case. |
| M3 | PCS calibration does not distinguish measured-prior correction from generic binary chance correction. Counterbalanced versions imply g_C+g_I=1, while V2 selects high immediate answer fidelity. Near-perfect calibration in this regime is compatible with the cheap 2×accuracy−1 baseline, as the offline recomputation demonstrates. It cannot carry the stated general validation of what systems kept and delivered. Moreover, the calibration code uses V1 priors despite a different prompt, order scheme and temperature at evaluation. | dataset: framework_study/results/step4_analysis.json, P4_7.per_cell; framework_study/src/analyse_step4.py, g_of and PCS calculation; framework_study/src/validate_v2.py, V1_PREFIX and requests | 5/5, exact recomputation from published cell summaries | Include the fixed-half baseline and characterize this experiment as balanced-binary calibration. To retain a broader estimator claim, validate using matching decoding and prompts in a setting with heterogeneous guess rates, imperfect reading and known delivered evidence; report failed regimes. |
| M4 | The writer-versus-reader conclusion generalizes beyond the instrument's selection and operating regime. V2 excludes facts the same tested families fail to follow immediately, including prior-driven corrections; S4 further selects strong priors shared by both families. These are defensible gates for a conditional memory test, but they limit what can be inferred about the prevalence of writer-side prior effects. Floor deletion also weakens the inference from a small retention gap. Even the registered Qwen equivalence test fails for neutral_roll, while Llama fact extraction has a positive retention gap. This is not evidence of downstream cherry-picking; it is a limitation of the target population. | text: paper_v2/sec/controlled.tex:58–59, "The prior's main route into the score is therefore the" and "reader, not the writer."; dataset: framework_study/stimuli/STEP3_DESIGN.md §§3,7; framework_study/STEP4_DESIGN.md §§2–3; framework_study/results/step4_analysis.json, P4_1 and s4llama.systems.llamaindex_facts | 4/5, explicit selection rules and failed equivalence criterion; excluded downstream behavior was not measured | State the conditional population and stress schedule; report the failed equivalence test and mechanism-specific exception. Separate the original prior-drift hypothesis from PCME's scoring contribution. A broad writer-side null needs intermediate-loss conditions and a prespecified excluded-item or wider-family sensitivity study; otherwise narrow it. |
| M5 | Binary update errors do not identify stale-memory influence. Every parsed wrong answer is automatically the old value, and P4.6 pools systems without conditioning on whether old evidence, new evidence, both or neither reached the reader. The reported asymmetry is therefore compatible with total loss followed by ordinary guessing; it does not establish that stale memory and the prior jointly override an update. | text: paper_v2/sec/controlled.tex:63, "stale memory and prior jointly override the change"; dataset: framework_study/src/probe.py, KEPT/REVERTED encoding; framework_study/src/analyse_step4.py, P4_6 | 5/5, binary encoding and pooled estimand directly visible | Report the result as directional update-answer asymmetry. Retain the joint-cause interpretation only after coding delivered old/new evidence and contrasting old-value exposure with a matched no-initial-value condition; otherwise remove that interpretation. |
