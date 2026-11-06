# Project and dataset review — 6 November 2026

**Assessment:** The current project has a plausible top-NLP publication path as an evaluation-method and empirical-audit paper, but I would not recommend acceptance of the current version. The central controlled mechanism and the interpretation of the proposed scores need substantive repair. The 504 pairs are potentially sufficient for a focused diagnostic instrument. They are not sufficient evidence for the original pretraining-prior-convergence thesis or an established general-purpose agent-memory benchmark.

This is a scholarly assessment, not an acceptance prediction or an official venue-rubric certification. I interpret the user's “ICLP” provisionally as ICLR. If ICLP was intended literally, its logic-programming focus would require a different fit assessment.

## Scope and evidence

I reviewed the current `paper_v2/` source, the original idea and older paper where needed to distinguish claims, current STATUS/PLAN, the construction and validation pipeline, the final JSONL dataset, saved S4 probe records, analysis code, and relevant primary literature. This review includes five role-separated assessments; they use the same model family and are not independent human opinions. See `review_scope.md` and the individual reports.

The offline script `audit_current_dataset.py` independently recomputes dataset counts, S4 sampling structure, endpoint labels, and calibration comparisons. Its results are in `dataset_audit.json`; the methodology seat's additional checks are in `methodology_recomputations.json`. No paid inference, human study, or source-manuscript edit was performed. The review concerns the current TeX source; the repository PDF may lag that source.

## 1. Three different publication claims

| Proposed contribution | What current evidence establishes | Assessment |
|---|---|---|
| Stored memory progressively converges to the compactor's pretraining prior; surprising facts are preferentially forgotten | The original study has null/compound-manipulation results; newer studies mostly find nondirectional deletion and answer-level default reconstruction, with some exceptions | The motivating positive claim is not established |
| Existing memory accuracy can credit correct guesses and depend on answer protocol | Closed-book audits, fixed-context protocol comparisons, and stored-state/answer cross-tabs provide concrete evidence | A credible empirical contribution, subject to scoped claims and measurement repairs |
| A new broad agent-memory/continual-learning benchmark | A filtered, explicit, English workplace binary-recognition instrument, with two-family downstream testing on an intersection subset | Useful diagnostic; broad benchmark and learning claims exceed demonstrated coverage |

The second claim can be valuable even if the first remains unconfirmed. Correct answers becoming more prior-aligned after information loss do not establish that the stored memory itself drifted toward the prior. Likewise, an instruction-tuned model's measured response distribution does not isolate a pretraining source from post-training, prompt, or decoding effects.

## 2. What is actually in the dataset

Independent reconstruction agrees with the saved gates: **724 candidates → 504 final pairs → 432 S4 pairs**.

| Type | Final collection | S4 experiment |
|---|---:|---:|
| Rule | 272 | 250 |
| Procedure | 71 | 63 |
| Preference | 58 | 42 |
| Update | 72 | 67 |
| Neutral control | 31 | 10 |
| Total | 504 | 432 |

The main study uses 192 simulated histories, eight items each, across nine systems and two backbones. Each S4 item appears only three or four times per backbone/system history set: 192 items have three appearances and 240 have four. This is not 192 independently sampled people, nor are the thousands of repeated probes independent facts. There are 39 normatively marked items in S4. All 504 final pairs place the C answer at `options[0]`.

The design has real strengths: same-slot alternatives and shared carriers; documented gates and attrition; compactor/reader-side measurements; preserved intermediate memories and retrieved contexts; and honest reporting of several failed predictions. Synthetic construction and this sample size are not themselves reasons to reject the work. The relevant questions are construct validity, identification, and transfer.

## 3. Main scientific concerns

### R1. Semantic prior and presentation order remain confounded

`framework_study/src/probe.py:44` always lists C first. V1 averages two final-list orders, but the question stem is left unchanged and usually also names C first. V1 uses a best-guess prompt at T=1; the actual belief probe uses a memory prompt at T=0. Thus the experiment changes prompt, ordering, and decoding between prior measurement and scored behavior.

The project already registered an order check in `ORDER_CHECK_DESIGN.md`, but current STATUS still says it is pending; the audit found no `order_*.jsonl` results. The issue is known but unresolved. It affects the belief gap, update asymmetry, and PCS calibration, not automatically every stored-retention or open-answer benchmark finding. Strong averaged V1 priors are evidence against a completely arbitrary answer preference, but they do not quantify its contribution under the actual probe.

**Minimum remedy:** complete the registered order-balanced saved-context analysis, match the no-evidence baseline to each scoring prompt and decoding, and update all affected conclusions. Include both question wording and final option-list order. A remaining judge-order limitation must also be disclosed. Do not claim that all of the present gap is positional; that is precisely what has not yet been measured.

Sources: eic W2; methodology W1; domain W2; `ORDER_CHECK_DESIGN.md`; `validate_v2.py`; `probe.py`.

### R2. The gates define a compliant subset, not a general memory population

V2 requires Qwen to answer both versions correctly in all four immediate checks, plus at least three of four checks for Llama and gpt-oss. This deliberately removes many items where a model immediately corrects the stated exception. The resulting experiment answers a sensible conditional question: **after a model can correctly understand and repeat a local exception, what survives subsequent memory processing?** It does not test all ways the prior can affect initial writing and later memory.

S4 also requires strong prior/comprehension behavior in both eventual evaluation families. That supports a controlled replication on shared eligible items, but it is not evaluation on a previously unseen family. Among the final 473 non-neutral items, the strong-prior threshold holds for 473 Qwen, 422 Llama, 439 gpt-oss, and 311 DeepSeek items; “four-family measurement” is not “four-family full replication.”

**Minimum remedy:** state the selected population next to the headline claims, publish the gate outcomes, and preserve V2 failures as a separate diagnostic stratum. For a broad benchmark claim, freeze held-out semantic templates/domains and evaluate an unused family without redefining the test set around its successes. Retaining the main gate is legitimate; silently generalizing beyond it is not.

Sources: methodology W4; domain W4; eic W3; `gates_v2.py:1–5`; `STEP3_DESIGN.md:46–53`; `sessions_v2.py:18–26`.

### R3. The strong calibration result is nearly reproduced without measured priors

I independently recomputed the same 18 system/checkpoint cells per family used by P4.7, with the same agreement and answer-parse filters:

| Score compared with judge-coded stored retention | Qwen MAE | Llama MAE |
|---|---:|---:|
| Raw accuracy | 0.20514 | 0.23401 |
| PCS using measured item priors | 0.01320 | 0.01120 |
| Fixed correction `2 × accuracy − 1` | 0.01174 | 0.01195 |

These are descriptive comparisons, not an equivalence test. The fixed correction uses no learned prior probabilities. Its similar performance has a direct design explanation: paired C/I items yield a mean guess rate near one half. Under perfect retained-item reading and a one-half average chance success after loss, `Accuracy = R + (1−R)/2`, so `2Accuracy−1 = R`.

This does not make the empirical check worthless or circular by definition. It shows that the present calibration offers little discriminatory evidence for recovering heterogeneous evidence delivery using model-specific priors. In addition, only 7/18 Qwen and 3/18 Llama calibration cells have retention strictly between 0.1 and 0.9. Three systems retrieve from a store, while the calibration target remains stored retention.

**Minimum remedy:** report the fixed-half correction and I-only accuracy as baselines; show calibration in interior retention regimes and separately for retrieval systems. To substantiate the general estimator, use controlled evidence delivery with varying guessability, reader difficulty, and partial/conflicting evidence, and test against known delivered context states. This can be automated and need not require a huge new corpus.

Sources: methodology W3; root `dataset_audit.json`; `analyse_step4.py:105–122`.

### R4. CPA and oracle normalization do not identify ordinary mean delivery as claimed

With unguessable items and the paper's own model,

`CPA = mean(D_i p_i)`,

where `D_i` is evidence delivery and `p_i` is successful reading given evidence. Dividing by a gold-evidence oracle gives

`sum(D_i p_i) / sum(p_i)`,

a reader-success-weighted quantity, not generally `mean(D_i)`. For example, `p=(1,0.2)` and `D=(0,1)` give 1/6 rather than 1/2. The full-set oracle correction similarly weights by `p_i−g_i`. The method specification already describes the weighted interpretation more accurately than the manuscript.

An isolated gold sentence is also easier to use than the same information in a noisy or conflicting memory. The oracle does not automatically transport its reading fidelity to every system context. Empty-context resistance does not establish zero guessing or inference in every nonempty context without the annotated evidence.

**Minimum remedy:** define CPA as successful memory-dependent answering on the resistant stratum; label the oracle ratios with their correct weighted estimands and state the extra assumptions. Avoid interpreting every low CPA as nondelivery. Directly annotate delivered contexts if the paper retains a stronger delivery-recovery claim.

Sources: methodology W2; domain W1; `paper_v2/sec/formulation.tex:31–43`; `method/METHOD.md:90`.

### R5. The update experiment does not isolate stale-memory interference

For I updates, the old value and the prior-congruent value are the same answer. For C updates, the new value is prior-congruent. The observed old-answer asymmetry, reproduced at approximately +0.434 and +0.467, can arise when both old and new information have disappeared: the reader simply guesses its default. It can also arise from preserved stale evidence. The pooled binary endpoint does not distinguish these processes.

**Minimum remedy:** call the present result update-direction answer asymmetry. To claim a joint stale-memory/prior mechanism, code old-only, new-only, both, and neither in the actual delivered context, and compare with a matched new-statement-only history. Holding old-evidence presence apart from prior direction is the decisive control.

Sources: methodology W6; domain W3; `STEP3_DESIGN.md:33–39`; `analyse_step4.py:97–103`; `paper_v2/sec/controlled.tex:61–65`.

### R6. “Deletion is blind to the prior” is too broad

The predeclared equivalence test passes for only three of four Qwen rewrite systems. The fourth, neutral rewrite, has a small point estimate but an interval extending beyond the ±0.05 margin. LlamaIndex with Llama has a reported C–I retention gap of **+0.072 [0.021, 0.124]**. Complete-deletion cells cannot establish how selection would behave at an interior retention level.

These findings do not establish the original universal selective-forgetting theory. They do require a narrower conclusion than the current figure caption and abstract. “No detected effect,” “equivalent within a prespecified bound,” and “at floor” are different results.

**Minimum remedy:** report the exception and exact equivalence outcomes; qualify conclusions by system and regime. Add item/crossed-cluster sensitivity if generalizing to new facts. The omission of the registered multiplicity correction also needs a principled correction or explicit exploratory labeling; confidence-interval rules do not make multiplicity disappear.

Sources: methodology W5; domain W5; `framework_study/results/step4_analysis.txt`; `STEP4_DESIGN.md:50–65`.

### R7. The construction checks do not establish semantic minimality or realistic memory use

G0's word-set Jaccard threshold is a useful format check. It does not prove that only one semantic dimension changed, that both local rules are plausible, or that relevance and memorability are matched. The check does not apply identically to preferences and original items. Unique topic strings are not evidence of independent semantic schemas.

All items occur in one fictional English workplace, and many are explicit facts embedded in unrelated requests. The answer choices supply the possible values. Remembering which option was stated is a narrower capability than applying a preference while composing an answer, following a procedure, using an updated policy, or learning a reusable skill. A high C/I recognition score therefore cannot be interpreted as broad continual learning.

**Minimum remedy for the instrument:** audit semantic minimality, answer entailment, ambiguity, local plausibility, and carrier independence with blinded ordering and two different judge families; report disagreements and limitations. **For a benchmark claim:** add a separate action/use layer with executable outcomes and held-out settings. Preserve the controlled layer rather than sacrificing its interpretability to make every item look natural.

Sources: methodology W4; eic W3; `build_items_v2.py:130–169`; `datasheet.md`; `sessions_v2.py`.

### R8. Judge-coded retention needs its own validation and sensitivity analysis

Two agreeing LLM judges provide a useful reference but not automatic ground truth. Across all S4 checkpoints the independently recomputed agreements are approximately **99.00% (κ≈0.978)** for Qwen runs and **98.56% (κ≈0.970)** for Llama runs. These are favorable descriptive results. Shared errors and systematic option-order preferences remain possible. Excluding disagreement can also matter more for rare flips than its small overall fraction suggests.

The 150-item human-validation file mentioned by the manuscript belongs to the older pipeline according to current STATUS. It cannot validate the current dataset or S4 coder. No unperformed human results should be implied.

**Minimum remedy:** report the current judge identities, class/version/system-specific agreement, exclusions, and each-judge/worst-case-disagreement sensitivity. Add programmatically known memory-state controls and evidence-span requirements. Archive a current stratified sample for later human validation, while retaining the explicit limitation that human naturalness and judge validity remain unverified. Human work is not required during this run.

Sources: eic W4; methodology W7; `probe.py:61–64`; `analyse_step4.py:48–50`; current STATUS.

## 4. Novelty and practical interpretation

The principle that baseline knowledge contaminates an apparent memory/long-context score is established. [100-LongBench](https://aclanthology.org/2025.findings-acl.903/) explicitly separates baseline ability from long-context evaluation. [MemGym](https://arxiv.org/html/2605.20833) reports paired memory/no-memory deltas under a fixed reasoner. [PFaithBench](https://arxiv.org/abs/2610.07894), posted 6 October 2026, tests the same question under supporting and non-supporting contexts. These are close comparisons, not evidence that PCME is an exact duplicate.

The strongest remaining novelty is the combination of a protocol-matched audit of benchmarks already used by the community, quantified abstention effects, delayed same-slot pairs, and intermediate-state evidence showing when correct answers hide memory failure. The paper should demonstrate what this workflow reveals beyond raw accuracy plus a no-memory baseline and a resistant-item subset. PCS itself is a monotone affine transformation of accuracy when the item set and prior baseline are shared, so it cannot change rankings in that fixed setting. No confirmed rank reversal is currently reported; that honest null should stay.

System names also need a narrow interpretation. The harness tests product compaction prompts in a particular workload, not complete deployed products. Frequent short-session compaction, a small fact-slot cap, and uncapped append-only storage are different resource conditions. They can expose a measurement mechanism, but they do not establish that one architecture is universally better. The existing realistic-trigger benchmark check helps and should be retained; a controlled-set resource comparison is still needed for strong design recommendations.

The datasheet should clearly state that Claude authored the items, separate authoring from measurement, finalize release details, and stop calling all incongruent conventions “false general facts.” A preference or local policy can be unusual and still be true in the stipulated world.

## 5. What would make the dataset sufficient?

There is no defensible universal item-count threshold. Expanding the same templates from 504 to 5,000 would not resolve the current causal and construct problems. Sufficiency depends on the claim:

| Intended use | Minimum evidence needed |
|---|---|
| Focused diagnostic supporting PCME | Resolved order/decoding controls; correct estimands; current judge validation and sensitivity; conditional scope; meaningful baselines; interior-regime results |
| Reusable benchmark contribution | The diagnostic repairs plus frozen semantic/domain splits, a held-out family, documented failure strata, an action/use layer, and a complete reproducible release |
| Selective forgetting or convergence mechanism | A design distinguishing content survival from answer reconstruction, a valid manipulation of prior fit apart from relevance/salience, informative bottleneck regimes, and positive evidence for the proposed directional dynamics |
| Broad continual learning | Transfer to new tasks requiring previously acquired information or rules, with retrieval and prior-only controls; binary recall alone is insufficient |

A useful expansion would have three clearly separated parts: (A) the repaired controlled C/I core, including neutral and update controls; (B) independently authored or held-out local settings with open-answer or executable memory-use tasks; (C) separate diagnostic strata for initial correction, partial evidence, conflicting updates, and retrieval failure. Freeze selection and success criteria before evaluating new outcomes. Choose additional sample sizes from a meaningful effect margin and item/history-level power analysis, not from a target corpus size.

## 6. Publication assessment

For **ACL/EMNLP**, the evaluation/audit framing is credible and does not require a new memory algorithm. The present draft would receive a negative recommendation from me because some headline claims exceed the design and the distinctive controlled validation is unfinished. Repairs to identification, calibration, and scope would create a reasonable submission case. Findings also requires resolving validity issues; it is not a substitute for the missing controls.

For **ICLR**, my present assessment is less favorable: the current evidence is concentrated in a narrow NLP measurement setting, and the broader learning/mechanism or general estimation contribution is not yet demonstrated. A sharper identification result, convincing heterogeneous calibration, or a held-out agent-task consequence would strengthen that case. This is a judgment about this project's present evidence, not a rule that ICLR requires a new algorithm.

For a **dataset-centered paper alone**, I would currently decline acceptance. The collection's best-supported role is a controlled diagnostic resource within the PCME paper. A strong resource contribution would require demonstrated reuse value and coverage beyond the present selected binary regime.

My recommended scientific positioning is: **a study of when memory-evaluation scores conceal missing evidence, with a validated diagnostic procedure and a scoped counter-prior instrument**. The original prior-drift thesis can remain a motivation and a reported negative result. Its positive form should not be inferred from the reader's behavior after deletion.

## Review process note

The role reports are retained unchanged. The automated Phase-2 checker passed the editorial and domain cards but rejected the methodology card's W7 text-anchor quoting format. Under the selected skill's no-retry rule, this prevents a formally certified complete-panel decision; no such certification or vote-derived acceptance verdict is claimed here. The substantive project assessment above is the root reviewer's source-based assessment, supported by independently reproduced counts and calculations. The formatting failure is not a scientific defect in the project, and does not alter the numerical audit. See the retained reports and audit files for provenance.
