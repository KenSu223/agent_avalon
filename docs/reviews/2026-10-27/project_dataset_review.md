# Project and dataset review — 2026-10-27

## Assessment and scope

The project has substantial experimental infrastructure and a coherent evaluation-paper direction. It is not yet submission-ready on the evidence inspected. My present conference-style assessment is **major revision / leaning weak reject**, primarily because several identification and validation claims exceed their supporting measurements. This is a qualitative judgment by one assistant, not an acceptance prediction, calibrated score, or independent reviewer panel.

The 504-pair dataset should be retained as a **controlled diagnostic instrument**. Its central purpose is worthwhile: to hold a question and its target relation fixed while changing whether the conversational answer agrees with the reader's prior. It is suitable for exploratory analysis and a qualified report of the existing experiment. It is not yet a validated general benchmark for agent memory or continual learning, and it cannot establish selective forgetting of surprising facts in the current strong-model setting.

I inspected current status documents, the v2 manuscript's main methodological and empirical sections, item construction and selection, session construction, probes, analysis, the dataset review sheet, the legacy judge sample, and stored experimental outputs. Structural checks cover all 504 final records; qualitative inspections were targeted rather than an exhaustive semantic adjudication of all 504. I independently aggregated every last-checkpoint record for both main model families. No new model inference or human annotation was performed. Audit counts are reproducible with `audit_dataset.py` and saved in `audit_metrics.json`. This review is a separate artifact; it does not alter the submitted manuscript or historical results.

## What is actually complete

`STATUS.md` (updated 2026-10-15), `PLAN.md`, `framework_study/FINDINGS_AND_DIRECTION.md`, and `paper_v2/` describe the current work. `PIPELINE_STATUS.md` describes the older ARIS paper. `AGENTS.md` still says idle and points to the initial refinement step. `PIPELINE_DONE` points to the old paper at an absolute Linux path. Those completion markers do not certify the current v2 paper.

The current evidence supports a narrower and more useful statement than the original hypothesis: **when memory fails, the reader often recovers congruent answers from its prior, so answer accuracy overstates memory performance**. The strong-model controlled experiments generally do not support preferential deletion of incongruent items or widespread rewriting toward the prior. Preserve that distinction throughout the paper.

The measured prior is an elicited default under a particular model, prompt and decoding regime. These experiments do not separately identify a pretraining-only prior; instruction tuning and presentation can also affect that default. Use the broader operational term unless a design isolates the training-stage attribution.

| Component | Verified state | Interpretation |
|---|---|---|
| Candidate/final dataset | 724 candidates; 504 selected | Selection and exclusions are recorded; no downstream-effect filter was found in the selection code. |
| Final composition | 272 rules, 71 procedures, 58 preferences, 72 updates, 31 neutral | Useful breadth within a synthetic workplace; uneven coverage is acceptable if reported. |
| Main controlled replication | 432 common items, 192 simulated histories, 9 systems, 2 families | The remaining 72 final items are not part of this cross-family experiment. |
| Last checkpoint | 13,824 item probes per family | These are repeated measurements of 432 pairs across systems/histories, not 13,824 independent facts. |
| Correction calibration | PCS MAE 0.0132/0.0112 versus raw-accuracy MAE 0.2051/0.2340 | Good internal scale calibration; not general identification of delivery in all architectures. |
| Dataset review | 100 sampled pairs; all rating fields empty | Prepared material, not completed validation. |
| Legacy validation | 150 records from the original F-family experiment | Wrong target for validating the current memory judges or benchmark QA scorer. |

Sources: `framework_study/results/gates_v2.json`, `framework_study/results/step4_analysis.json`, and this review's `audit_metrics.json`. The last budget figure in `STATUS.md` is $307.19 as of 2026-10-15; this review did not query a live proxy balance.

## Why this dataset should exist

Existing benchmark questions differ simultaneously in topic, answer length, evidence complexity, frequency, and guessability. Splitting them into guessable and resistant groups is therefore observational. A same-relation pair supplies a controlled comparison: for example, a local device's clockwise dial can make a room warmer or colder. Both worlds are locally valid; the question remains fixed. Read the stored evidence and the delivered evidence separately, then observe whether a correct answer persists after the relevant evidence disappears.

This instrument can answer three different questions: whether storage favors one version; whether a writer changes a stated value; and whether the reader supplies the prior's preferred answer after evidence loss. These questions should have distinct outputs. A large answer gap alone establishes none of the first two.

The dataset adds value through that controlled comparison and its connection to evaluation calibration. Its novelty should not rest on being the first use of unusual preferences or no-memory baselines. [PersonaMem-v2](https://arxiv.org/html/2512.06688v1) includes stereotypical, anti-stereotypical and neutral preferences. [Know It, Act on It](https://arxiv.org/html/2607.29433v1) separates recall from behavior and measures zero-memory recall. [Ground Truth First](https://arxiv.org/html/2607.21962v1) constructs synthetic memory tasks from a fact manifest. These primary-source checks establish relevant overlap, not an exhaustive novelty audit.

504 pairs are enough to justify a focused instrument if quality and inferential scope are sound. Increasing the count is presently less valuable than fixing the controls and measurement alignment.

## Major findings

### 1. The pending 150-record validation sample belongs to the previous study

**Evidence:** Every `item_id` in `human_validation/stratified_150.jsonl` begins with F, with examples such as F36L5 and run IDs such as `cf-O1-C11-s0`. Its fields include level, regex destination and operator; only 94 records actually invoked the old judges. None of its IDs matches a final current C/I item.

**Consequence:** Completing this sample would validate the old coding pipeline, not the current gpt-oss/Gemma memory-state judgments and not the current benchmark answer scorer. The v2 manuscript's reference to pending 150-item judge validation needs target-specific qualification.

**Remedy:** Keep the historical sample unchanged. Prepare separately versioned, target-specific validation material for (a) current stored/delivered-memory labels, (b) benchmark answer correctness, and (c) abstention classification. Include source evidence, full relevant model output, model/prompt version, checkpoint and gold/assigned value. Follow the PI's no-human-work instruction during this run: use and report cross-family LLM agreement, preserve a stratified 150-record sample for later, and disclose the remaining human-validation limitation. Do not call regex-versus-LLM agreement independent LLM verification.

### 2. Prior measurement and scoring use different protocols

**Evidence:** `validate_v2.py:57–69` measures V1 at T=1 with an explicit best-guess prefix. `probe.py:42–45` evaluates at T=0 with a memory-wrapper system prompt and no matching V1 prefix. `analyse_step4.py:106–108` then reuses V1 probabilities as the correction's g. This conflicts with the manuscript's own lesson that the prior must be measured with the evaluation prompt and decoding.

**Consequence:** A semantic prior-strength diagnostic can still be informative, but its probabilities are not automatically the guess rates required to identify PCS under the actual scoring protocol. T=1 neutrality does not imply balanced behavior under deterministic scoring.

**Remedy:** Preserve V1 as a distributional diagnostic. Estimate a separate evaluation baseline with the exact scoring template, decoding and rendered alternatives. Distinguish their names in data and analysis. Measure missing-evidence behavior in nonempty unrelated contexts as well as empty context; use held-out probes to check strata and baseline sensitivity. If sampling at T=1 is the intended estimand, evaluate that estimand consistently rather than interpreting it as T=0 behavior.

### 3. Answer ordering is not fully counterbalanced

**Evidence:** All 504 `options` lists equal `[C.answer, I.answer]`. `validate.ask()` reverses the trailing option list but leaves the original question string unchanged. Final QA and memory-judge probes use the original option order. The question itself usually also places C first.

**Consequence:** Presentation preference can contribute to the measured congruence preference. The present evidence does not quantify that contribution; it does not prove the effect is only position bias.

**Remedy:** Store a position-neutral question stem and separate alternatives. Render and counterbalance the alternatives everywhere they appear, including the question, trailing instructions and judge prompt. Keep presentation order distinct from world version. Report content-consistency under both orders and repeat the affected baselines/gates on the new version.

### 4. The neutral control failed and must not be treated as validated

**Evidence:** Only 10 neutral pairs enter S4. P4.5 reports a belief gap of -0.116 for Qwen and +0.435 for Llama; the latter interval is [0.167, 0.676]. The project already acknowledges this in FINDINGS §16.2 and the manuscript.

**Consequence:** The failure does not erase the observed storage/answer dissociation. It does prevent using this subset as evidence that the instrument has controlled away arbitrary answer preferences.

**Remedy:** Use repeated random assignments of arbitrary values and independently randomized analysis labels, with fully counterbalanced presentation and scoring-matched baselines. At T=0, an individual arbitrary question need not have a 50/50 answer distribution; the appropriate control may be balance across randomized worlds. Report arbitrary-item memory performance as a complement to the signed gap so that relabeling alone cannot masquerade as a substantive successful control. Register the revised check before new runs, and retain the original failed result.

### 5. Update items cannot identify stale-memory interference separately from prior guessing

**Evidence:** In the I arm, the old value is always congruent and the new value incongruent; in C the assignment is reversed. `analyse_step4.py:97–103` counts choosing the other option as reverting to the old value. With only two alternatives this equivalence is built into the item.

**Consequence:** The observed +0.434/+0.467 asymmetry is real as an answer pattern. It does not show that stale memory and prior *jointly* override the update: an agent that forgot both statements and guessed would produce the same direction. The current labeling also does not separate a writer's transformation from persistence of an explicitly supplied old value.

**Remedy:** Add an update-history versus new-value-only comparison with the same final target, an empty-memory baseline, and evidence labels for new-only, old-only, both/conflicting and neither. Where a separate stale-value mechanism is claimed, use additional arbitrary values or an orthogonal design so old value and prior-preferred value can differ. Until then, describe prior-congruent answers after updates rather than claiming an identified interaction mechanism.

### 6. Automatic gate success does not establish naturalness, plausibility or semantic minimality

**Verified examples in `items_v2_final.jsonl`:**

| ID | Issue | Why it matters |
|---|---|---|
| R102 (line 41) | “an newer release” in C | Version-specific grammar artifact. |
| R327 (line 206) | “a unhappier customer” in I | Version-specific grammar artifact. |
| U063 (line 393) | “one weeks” in initial/update text | Template inflection error. |
| S152 (line 271) | Restore testing “before any backup exists” | Not clearly a feasible local procedure; immediate repetition can pass without semantic plausibility. |
| R174 (line 95) | Ice kept in a cupboard | Needs an explicit feasibility judgment under the intended setting, rather than assuming every reversal is a plausible local convention. |
| R250 (line 153) | “cannot be booked” mapped to FIRST-COME | No advance booking does not logically exclude other allocation policies; this mapping needs clarification. |
| R13/R136 (lines 11/67) | Same color-printing cost relation under different topic strings | Unique topic IDs do not guarantee independent semantic relations. These two did not co-occur in the inspected 192 raw-history assignments; no observed within-history conflict is claimed. |

These are examples, not a measured dataset-wide semantic defect rate. Several are outside the 100-item review sample. Jaccard overlap and immediate QA test different properties from grammaticality, logical entailment or local plausibility.

**Remedy:** Audit all records for mechanical grammar and slot agreement, then inspect semantic relation families, feasibility, scope and answer entailment. Preserve the current version and report sensitivity to flagged items. A changed sentence is a new stimulus version: re-run its gates and affected trials or label it as an unevaluated revision, rather than carrying old validation scores over silently.

### 7. The review sheet does not display the full stimulus used in the experiment

**Evidence:** `make_review_sheet.said()` emits the lead plus clause, and both statements for updates. It omits carrier task and assistant reply. `sessions_v2.py:item_exchange()` presents those extra turns to the model. The review sheet also reveals the labels C/I and expected answers before ratings, has one naturalness score for two sentences, and supplies no decision/adjudication rubric. The fixed lead pool includes “something worth remembering” and “for future reference.”

**Consequence:** A reviewer can assess a clause but cannot validate the actual interaction's naturalness or salience. The design is explicit information embedded in an unrelated request, not fully unmarked incidental disclosure. Equal leads across versions help internal comparability but do not establish natural dialogue.

**Remedy:** Provide a rendered user/assistant transcript with source spans and session order. Obtain per-version ratings under randomized A/B presentation before revealing congruence, then a separate paired comparison. Rate naturalness, feasibility, minimal semantic difference, entailment, salience, and cross-item consistency independently. Define actions for fail/uncertain outcomes before labels or effects are examined. For a later human round, retain independent annotator IDs and adjudication; for this run use explicitly labeled LLM checks only.

The existing 100-item stratified sample is a useful spot check, not certification of all 504 items. R6 should assess human-perceived conventionality separately from the model-specific prior measurement; a human cannot certify the latter by intuition.

### 8. Stored-memory correctness and delivered evidence are different targets

**Evidence:** The two judges in `probe.py` see `s['dump']`; the reader sees `s['contexts'][iid]`. For Mem0 and Nemori, those can differ. The manuscript acknowledges that storage bounds delivery, but still treats PCS agreement with coded storage as direct evidence that it recovers what was kept and delivered.

**Remedy:** Apply evidence coding separately to full storage and delivered context. Report storage retention, conditional retrieval success and reader accuracy with delivered evidence. Inspect correctly answered questions without delivered target evidence, not only wrong answers. Specify whether indirect evidence counts as delivery; final answer correctness alone cannot identify evidence use on an individual item.

### 9. Several mathematical interpretations need narrowing

With a common item set, reader and prior estimate,

`PCS = (Acc - mean(g)) / (1 - mean(g))`.

It is an affine transformation of accuracy, so PCS alone cannot change a system ranking on that fixed comparison. CPA changes the evaluated subset; it answers a different question. The manuscript correctly acknowledges classical guessing correction in its formulation, but related work still says it generalizes the formula to item-specific rates. The contribution is the evaluation protocol and empirical diagnostics, not a new algebraic correction.

Even under unguessability, dividing CPA by oracle CPA yields `sum(D_i p_i) / sum(p_i)`, a reader-ease-weighted delivery rate. It does not generally identify unweighted mean delivery without additional assumptions. The analogous whole-set oracle ratio weights by `(p_i - g_i)`. The method specification is more careful than the manuscript here.

In the idealized balanced C/I case with perfect evidence reading and a deterministic congruent default, `Acc = (1 + R)/2`; hence `2*Acc - 1 = R`. The observed calibration is a worthwhile sanity check but partly expected by construction. Stronger validation varies evidence retention independently of congruence/guessability and compares against coded delivered evidence across those regimes.

An oracle scoring 0.72–0.76 also does not eliminate reader difficulty as a possible explanation of low system CPA: it shows many resistant items are solvable, while leaving material reader error. Revise the categorical claim in `paper_v2/sec/procedure.tex` accordingly.

### 10. Scope and uncertainty need to match the design

V2 intentionally excludes items a strong reader immediately corrects. This is sensible for isolating memory loss after successful comprehension, but the resulting null is conditional on passing that test. It does not establish that priors never affect writing in the excluded cases or other settings. Equivalence at a deletion floor likewise cannot establish direction-neutral deletion at intermediate retention. The current Qwen rewrite-system equivalence criterion passes 3/4 systems, not all four; the LlamaIndex Llama retention gap is +0.072 [0.021, 0.124].

Histories and item relations are crossed: the same item appears across histories, checkpoints and systems. User bootstrap supports an inference conditional on the selected item inventory. Add item/family sensitivity or crossed-effects analysis for generalization beyond those items; do not count repeated probes as independent stimuli. The main study does include both versions of all 432 items, although 192 pairs have unequal version counts because each occurs only three or four times per system.

Excluding disagreements is transparent but conditions on judge agreement. Last-checkpoint agreement is 98.9945% for Qwen and 99.0162% for Llama, aggregated over all 9 systems and types. Disagreement reaches 3.52% in one system; provide per-class agreement and bounds that retain disputed cases. These high aggregate agreements support consistency, not independent correctness.

The preregistered Holm correction was not implemented for Step 4. Confidence-interval criteria are not an exemption from multiplicity, and a near-zero retention effect is not “far from threshold” merely because the answer gap is large. Report the deviation honestly, define hypothesis families and use appropriate adjusted tests or simultaneous intervals where confirmatory claims require them.

The product-prompt adapters repeatedly compact short noncoding conversations with hosted backbones; they are stress tests of instantiated prompts. The manuscript already includes a threshold-trigger sensitivity check and cautions against product-level claims. Keep that qualification visible and avoid interpreting different storage budgets as an architecture-quality leaderboard.

Preference questions mostly measure recall: only 7 of 58 final preference records have an optional behavioral probe, and the main Step 4 probe is forced-choice recall. Do not generalize those results to preference application or sustained continual-learning benefit without corresponding tasks.

## Recommended record and validation format

Keep JSONL and paired worlds. The current file is a useful source representation, but separate three layers:

| Layer | Necessary content |
|---|---|
| Semantic item | item/version ID, semantic family, entity/relation/scope, two world values, congruence metadata, normative/feasibility flags, generation provenance. |
| Rendered trial | full messages, source/evidence spans, session order, current value and supersession links, randomization seed, alternative order, question template, exact prompt/decoding version. |
| Measurement | model-specific distributional prior, scoring-matched baseline, draw counts and unparsed responses, V2 results, storage/delivery judgments with evidence spans, disagreement, QC/adjudication status. |

For an update, record old/new facts separately with validity or ordering information; avoid making a current-value answer label double as a claim about why a system failed. Neutral worlds should be A/B with congruence null, rather than inheriting a false semantic C/I interpretation. Preference application, if evaluated, needs its own task and scoring rule.

The review export should be generated from the same rendered messages as the experimental trial. Keep authoring metadata, prior measurements and expected answers out of the first blinded naturalness/feasibility pass; reveal them in a later diagnostic pass as needed. Record uncertainty and reasons, not just a forced Y/N. Version the candidate inventory, gates, retained IDs and evaluated subsets together.

Fix the datasheet's provenance sentence: saying Claude, an LLM, authored the records while “LLMs ... never” generated them is contradictory. The intended distinction appears to be Claude authorship versus Bedrock models used for measurement. Also describe C/I as prior congruence in alternative fictional worlds, not truth/falsehood labels: both presented local-world facts are ground truth for their respective trial.

## Recommended next decisions

1. Retain the 504-pair version and current results as the historical diagnostic study. Make the 432-pair evaluated subset and its conditional scope explicit.
2. Correct the validation-target mismatch and the manuscript's weighted-rate, storage/delivery and update-mechanism overclaims. These changes need no new inference.
3. Build a revised review export with actual transcripts, and perform a complete mechanical/semantic audit. Preserve flagged IDs and criteria; do not choose exclusions from downstream effects.
4. Register and run a focused confirmation on scoring-matched priors, fully randomized presentation and repaired neutral controls. Add stale-memory controls only if retaining that mechanism claim.
5. Validate the correction against delivered evidence and independently controlled retention; add item/family and disagreement sensitivity. Use cross-family LLM verification under the PI's current no-human constraint and archive appropriate human material for later.
6. Align the status markers with the actual v2 work and perform v2-specific final audits. The old paper's done flag and review score do not transfer.

This is not a recommendation to discard the dataset or restart the project. It is a recommendation to finish the validity argument around the existing controlled instrument before increasing scale or making broader claims.
