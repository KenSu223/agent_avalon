contract_role: methodology
## Dimension Scores

### D1: methodology_rigor
score: block
trigger: "A central empirical conclusion lacks an adequate control, independent evaluation, validated measurement, correct unit of analysis, or auditable result provenance, and substantial additional analysis or experiments are needed to establish it."
block_class: repairable

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: block
trigger: "The main interpretation requires an unsupported inferential step, an untested competing explanation, or a scope extension beyond the evidence, so its central argument needs substantial revision or new discriminating evidence."
block_class: repairable

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

This assesses the current PCME evaluation paper in `paper_v2/`, not the original pretraining-prior-drift manuscript in `paper/`. The controlled dataset is substantial and reproducible enough to support a useful conditional stress test: among facts selected for strong priors and immediate comprehension, severe memory loss can coexist with correct congruent answers. It is not yet sufficient to establish that the prior generally enters only through reading, or that PCME identifies average evidence delivery across architectures. The original write-side convergence thesis receives little support from these strong-compactor experiments; the new read-time evaluation contribution should be defended on its own evidence.

The assessment uses the general scholarly bar specified in Phase 1; criteria_binding_unavailable. No official venue-specific alignment is claimed. Sources reviewed include the current manuscript sections and number macros, dataset and gate records, generation/validation/session/probe/analysis code, METHOD and pcme.py, saved S4 probes and property-test results, and current STATUS/PLAN. No peer reports, paid calls, infrastructure changes, or parent repository were used. Calibration status: NOT_CALIBRATED.

### S1: Dataset inclusion is reproducible and independent of downstream outcome selection
**Evidence Anchor**: text: framework_study/src/gates_v2.py:5 "every passing item is kept"

I independently recomputed the gates from the candidate and validation records: the passing IDs exactly match the 504 released pairs out of 724 candidates. Final type counts are 272 rules, 71 procedures, 58 preferences, 72 updates, and 31 neutral items. The shared-family S4 set contains 432 pairs with the declared 250/63/42/67/10 composition. This is a real instrument with explicit filtering and saved failures, not an undocumented collection of favorable examples. The second authoring round and its unchanged gates are documented.

### S2: Saved intermediate states make the main descriptive findings auditable
**Evidence Anchor**: text: framework_study/src/run_framework.py:34 "\"dump\": ad.dump(), \"contexts\": qctx"

Full stored-memory dumps, question-specific contexts, two judge labels, and answers permit storage, delivery, and answer behavior to be separated in subsequent analysis. There are 41,472 S4 probe records per family, covering nine systems, 192 users, and three checkpoints, with 13,824 records at the final checkpoint. Independent arithmetic reproduces the reported update gaps and PCS calibration MAEs. This supports result provenance while leaving the measurement interpretation open to the concerns below.

### S3: Important failed predictions are retained in the project record
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:79 "A failed control."

The manuscript reports the failed neutral control and the failed initial correction protocol; the audit also explicitly reports zero confirmed rank reversals. The results should continue to distinguish a useful score-inflation demonstration from unsupported claims about reversed rankings or universal write-side drift.

### W1: The controlled prior contrast is confounded with option order and mismatched decoding
**Severity**: Major
**Evidence Anchor**: text: framework_study/src/probe.py:44 "{x['options'][0]} / {x['options'][1]}"
**Confidence**: 5 — directly verified in code and all 504 final records.

Every final item puts C first. The actual S4 probe always preserves that order at T=0. V1 instead estimates the prior at T=1, using a best-guess prefix and averaging the two response-instruction orders (`validate_v2.py:57–63`); even there, `validate.py:29–31` reverses only the final option list, not the options already embedded in the question. Thus the large belief gaps and the PCS calibration currently combine semantic prior, positional preference, prompt differences, and decoding differences. The same mismatch appears in the benchmark correction: three T=1 draws estimate g (`method/prior_draws.py:20`) while system answers use T=0. Aggregate Empty calibration does not establish item-level equality under those different distributions.

The pending order study in STATUS is necessary before the controlled belief and calibration claims are final. Re-probe saved contexts with both the question text and final list counterbalanced, and obtain no-evidence baselines under exactly the corresponding prompt and decoding. Report semantic-prior, order, and interaction effects separately, retaining current results as the original condition. No memory-system rerun is needed for this repair. The failed neutral control is informative evidence that the present measurement specification is insufficient, not evidence that the discrepancy is already explained completely.

### W2: Oracle normalization does not identify unweighted mean delivery under the stated assumptions
**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/formulation.tex:34 "removes reader difficulty and estimates the mean delivery rate"
**Confidence**: 5 — follows algebraically from the paper's own two-state model.

On resistant items, the expected ratio is sum(D_i p_i)/sum(p_i), a reader-fidelity-weighted delivery rate. It equals the unweighted mean only with additional restrictions, such as constant p_i or suitable independence. As a mathematical counterexample, p=(1,0.2) and D=(0,1) give an oracle-normalized score of 1/6 while mean delivery is 1/2. The full oracle correction at `formulation.tex:42–43` similarly identifies a (p_i−g_i)-weighted quantity under A2, not the ordinary mean; METHOD.md:90 correctly describes that weighting, unlike the manuscript. Moreover, p_i is assumed invariant to the system's context: gold-evidence-only reading need not have the same fidelity as reading the same fact amid distractors or conflicting entries.

Correct the estimands, state the extra conditions for an unweighted interpretation, and make reader fidelity context-specific where needed. CPA remains an operational accuracy measure on a filtered item set, but A4 about empty-context guessing alone does not prove h_si=0 in every nonempty context. The saved BM25-minus-evidence analysis already has resistant accuracy 0.069 on LoCoMo versus 0.006 mean g (`method/results/property_tests_a.txt`, P3). Residual evidence or inference may explain it; either explanation prevents calling empty-context resistance alone verified delivery of the annotated evidence. Narrow the terminology or validate the stronger contextual assumption.

### W3: The calibration dataset largely validates a balanced binary correction, not general delivery recovery
**Severity**: Major
**Evidence Anchor**: text: framework_study/src/analyse_step4.py:108 "return p if r[\"version\"] == \"C\" else 1 - p"
**Confidence**: 5 — independent recalculation from saved S4 probes.

C/I balancing makes the average guess rate approximately 0.5, so PCS is approximately 2Acc−1. I reproduced MAE(raw, R)=0.20514/0.23401 and MAE(PCS, R)=0.01320/0.01120 for Qwen/Llama. Using the fixed correction 2Acc−1, with no learned priors, gives MAE=0.01174/0.01195. Thus the impressive calibration is almost equally achieved by the elementary balanced-task correction. This does not invalidate classical correction for guessing, which the paper acknowledges; it limits how much independent evidence Figure 3 supplies for the proposed measurement procedure on heterogeneous benchmarks. Only 7/18 Qwen cells and 3/18 Llama cells have retention strictly between 0.1 and 0.9, so many calibration points are near floor or ceiling. Three systems are retrieval systems, yet the calibration target remains stored retention, not directly coded delivered evidence.

Report the fixed-half correction and I-only accuracy baselines, calibration by retention range and system mechanism, and uncertainty for the calibration error difference. The minimum claim is calibration on this selected binary instrument. A stronger validation should use controlled deletion/retrieval with known delivered evidence, diverse guessing rates, and independently varied reader difficulty; evaluation can be entirely automated. For retrieval systems, code the saved delivered contexts or restrict the delivery-calibration claim to whole-memory systems. Synthetic response mixing already described as an illustration in METHOD is not an independent substitute.

### W4: The dataset selects away immediate normalization and lacks independent semantic validation
**Severity**: Major
**Evidence Anchor**: text: framework_study/src/gates_v2.py:4 "Qwen3-235B 4/4 correct AND Llama-3.3-70B >= 3/4 AND gpt-oss-120b >= 3/4"
**Confidence**: 5 — explicit selection rule; limits follow from the sampled population.

V2 intentionally removes items that the tested models immediately correct or misread. This is appropriate for asking whether previously understood facts survive memory, but it conditions the study on compliance with surprising facts. It cannot establish unrestricted absence of write-time normalization. The second-family experiment uses items pre-screened for that family's strong prior and comprehension, so it is a replication on a jointly selected domain, not a held-out-family generalization test. These conditions belong in the headline scope, especially for 'compactors do not rewrite' and 'the prior's main route ... is the reader.'

The dataset's minimality and plausibility claims also exceed G0: `build_items_v2.py:145–148` only checks word-set Jaccard >=0.4 for new non-preference items; preferences and original items do not receive that test, and it cannot establish one semantic change, naturalness, or plausible local exceptions. Unique topic strings do not establish semantic independence. V1/V2 show how selected LLMs respond, not construct validity. The single author, single workplace, templated carriers, and binary probes make this a controlled instrument rather than a representative benchmark of agent memory or continual learning.

Without human work, use two independent model families with blinded A/B ordering to audit semantic minimality, ambiguity, local plausibility, carrier independence, and answer entailment; require evidence/rationales, report agreement and all exclusion reasons, freeze those rules before inspecting downstream effects, and retain an audit-only sensitivity analysis rather than silently replacing the dataset. Add held-out templates/domains or an unused family if claiming generalization. Automated agreement still cannot establish human naturalness; retain that explicit limitation and avoid presenting unperformed human validation.

### W5: Universal prior-blind deletion is stronger than the observed null and exception pattern
**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:38 "what is deleted does not depend on congruence"
**Confidence**: 5 — saved estimates and pre-registered criteria are explicit.

The current evidence supports small congruence effects for several rewrite systems, not this universal statement. The registered Qwen equivalence criterion passes only 3/4 rewrite systems: neutral_roll has ΔR=−0.011 with CI [−0.061,0.040], which exceeds the ±0.05 bound. Llama's fact-extraction system has ΔR=+0.072 [0.021,0.124], a positive exception (`framework_study/results/step4_analysis.txt`). The body restricts its largest-effect statements to rewrite systems, but the figure caption and abstract lose that qualification. Floor/ceiling retention also makes near-zero differences less informative about selective deletion.

Report the equivalence result and the fact-extraction exception explicitly, distinguish 'not detected' from 'equivalent within a prespecified margin,' and limit mechanistic conclusions to cells with retention variation. The recorded omission of the registered Holm correction is not justified by using confidence intervals: simultaneous intervals or multiplicity-adjusted equivalence tests are possible. Reanalyse the prespecified family or label the individual intervals as unadjusted. User resampling conditions on this finite item set; because the same 432 items recur 3–4 times and related templates recur across users, add item-level/crossed-cluster sensitivity analysis for generalization to new facts, or state that inference is conditional on these stimuli.

### W6: The update contrast cannot establish a separate stale-memory mechanism
**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:63 "stale memory and prior jointly override the change"
**Confidence**: 4 — the design identifies an answer asymmetry but does not isolate its proposed sources.

For every update, the old value is exactly the opposite answer and is congruent in I histories. `analyse_step4.py:97–103` therefore counts any opposite-option answer as reversion to the old value, whether old evidence survives or both values were deleted. I reproduce the +0.433996 and +0.467155 gaps, but a reader using only its prior after total deletion produces this pattern without stale memory. The current three-state coding also does not distinguish old-only, new-only, conflicting, and absent evidence, while the memory dumps permit those distinctions.

At minimum describe this as update-direction asymmetry, not evidence of a joint stale-memory process. A stronger automated analysis should separately code old and new evidence in the delivered context and compare the update condition with a matched single-statement/no-old condition. This clarifies whether PCME exposes update failures beyond the ordinary C/I guessing effect.

### W7: Judge agreement is available but not reported as current measurement validation
**Severity**: Minor
**Evidence Anchor**: text: framework_study/src/probe.py:64 "d[\"state\"] = labs[0] if len(set(labs)) == 1 else \"DISAGREE\""
**Confidence**: 5 — directly counted from both stored judge labels.

The manuscript calls the coded memory states ground truth, while its calibration uses only agreeing labels. Across all S4 records, I obtain agreement 41,058/41,472=99.0017% (κ=0.97793) for Qwen and 40,874/41,472=98.5581% (κ=0.97024) for Llama. These are favorable descriptive checks and should be reported, including class/version/system breakdowns and excluded counts; they are not independent validity estimates because two judges can share the same prior error. Agreement filtering should receive each-judge and worst-case disagreement sensitivity checks, especially for rare flips. Add deterministic known-state controls, evidence-span citation, and blinded option-order checks; all can be automated. Replace 'ground truth' with 'judge-coded reference' unless validity is established.

The 150-item human sample mentioned in `limitations.tex:9–10` belongs to the older pipeline according to current STATUS, so it must not imply a pending validation of the current instrument. Create or identify a current stratified sample for later review, without running or claiming human work during this task.

### W8: Dataset provenance contains a contradictory generation claim
**Severity**: Minor
**Evidence Anchor**: text: framework_study/stimuli/datasheet.md:15 "never to generate them"
**Confidence**: 5 — direct contradiction within the same creator paragraph.

The datasheet first says Claude, an LLM, wrote the items and then says LLMs were never used to generate them. The intended distinction is evidently Claude authoring versus Bedrock measurement. State that distinction literally, specify the author-model version and available authoring records, and avoid claiming a human-reviewed dataset before any review exists. This is easy to repair but material to a reusable dataset release.

### Independent numerical checks and limits

The adjacent `methodology_recomputations.json` records the independent gate reconstruction, dataset composition, complete probe counts, judge agreement, update gaps, and calibration arithmetic. The calculations read original JSON/JSONL records directly and do not rerun inference or regenerate project result files. They confirm numerical consistency of the inspected headline outputs; they do not verify the causal interpretation, judge accuracy, or prospective preregistration timestamps. The corrected-score advantages and raw/PCS MAEs are descriptive comparisons over 18 correlated system/checkpoint cells per family, not 18 independent experiments.

Priority is to complete the already planned order/decoding audit, correct the estimands and conditional scope, and use saved contexts for measurement and update decomposition. Those changes preserve a credible PCME contribution. A universal claim about pretraining-prior convergence, representative memory behavior, or exact evidence-delivery recovery requires substantially different evidence.

## Arithmetic Receipts

no_recomputable_statistics: Checked all current paper_v2 sections, number macros and displayed result descriptions: reported inference consists of bootstrap intervals, rank correlations, aggregated accuracies, differences and ratio/MAE scores; no paired test statistic and p-value, invertible degrees of freedom, or discrete mean/SD with the item-specific analytic N and rounding convention needed by the four bounded procedures is reported. Independent raw-record counts and descriptive recalculations are documented separately above, not claimed as bounded-procedure receipts.
