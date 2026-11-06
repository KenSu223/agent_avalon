contract_role: domain

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: block
trigger: "A material but repairable conceptual conflation, literature misrepresentation, or unsupported domain generalization changes the interpretation or novelty of a central contribution and requires substantial rewriting or additional domain evidence."
block_class: repairable

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

The current work has a defensible contribution as an evaluation procedure and controlled diagnostic instrument. Its strongest domain result is that a correct answer can conceal absent memory evidence, with architecture-dependent abstention changing the amount of concealment. The manuscript nevertheless moves too readily from answer accuracy to evidence delivery, and from a selected binary-probe experiment to general mechanisms of prior influence. These are repairable problems in the interpretation of the central contribution, not grounds for abandoning the research question. I do not assess an official venue rubric or issue an editorial decision.

Scope: current `paper_v2/main.tex`, every included section and `refs.bib`; the current datasheet and item-generation design; sampled actual items across all five types; gate outputs, controlled-study analyses and state-by-answer outputs; relevant scoring/probing code and the order-check registration. `STATUS.md` and `PLAN.md` identify the current PCME direction. The old idea was consulted only to distinguish its iterated-learning hypothesis from this manuscript's evaluation contribution. No peer reports, prior review cards, paid runs, or human judgments were used. Calibration status: NOT_CALIBRATED. Criteria binding is unavailable; the assessment concerns general scholarly validity.

### S1: A useful distinction between correct answers and evidence-bearing memory

**Evidence Anchor**: text: paper_v2/sec/intro.tex:15 "Raw accuracy cannot tell this apart from remembering."

This is a consequential evaluation problem, and the paper connects it to writing, retention and retrieval rather than restricting it to compaction. The saved memory-state/answer cross-tabulation is particularly useful: it makes visible correct answers about deleted facts. This supports an empirical diagnostic contribution even if no leaderboard reversal is confirmed. The distinction from unsupported profile generation is sensible: [MirageBench](https://arxiv.org/html/2608.04570v1) studies claims beyond supplied persona evidence, whereas this project follows explicitly supplied facts through a memory pipeline.

### S2: Same-slot pairs are an interpretable experimental instrument

**Evidence Anchor**: dataset: framework_study/stimuli/items_v2_final.jsonl:1, R01; framework_study/stimuli/items_v2_final.jsonl:339, U001; framework_study/results/gates_v2.json

The paired alternatives, shared carriers, explicit model-specific priors and immediate-comprehension checks provide a cleaner comparison than comparing unrelated easy and hard benchmark questions. The saved final set contains the documented 504 pairs, including 72 updates, with gate measurements attached to each item. These assets can be reused as a controlled diagnostic, provided their conditional scope and the distinction between factual conventions and truth are preserved. They should not be presented as representative samples of real users or general continual learning.

### S3: The draft reports evidence against the original drift account

**Evidence Anchor**: text: paper_v2/sec/related.tex:46 "Strong compactors do not rewrite toward the prior in our study"; paper_v2/sec/audit.tex:70 "We also find no pairwise rank reversal"

Reporting the weak rewriting effect, failed neutral control and absence of confirmed reversals is scientifically valuable. The evaluation contribution does not require rescuing the earlier hypothesis of selective forgetting. The paper should keep these negative findings and tighten the claims around them, rather than rebuild the manuscript around convergence to a pretraining prior.

### W1: Counter-prior accuracy is not an identified delivery rate

**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/formulation.tex:34 "removes reader difficulty and estimates the mean delivery rate"; paper_v2/sec/procedure.tex:32 "Low" and paper_v2/sec/procedure.tex:33 "memory, not item difficulty."
**Confidence**: 5 — follows directly from the manuscript's stated two-state model.

Even granting unguessability, CPA measures the average of delivery times successful use, `mean(D_si * p_i)`. A gold-evidence oracle ratio is `sum(D_si * p_i) / sum(p_i)`, a reader-success-weighted delivery rate, not generally the mean delivery rate. The full-set oracle ratio similarly weights by `p_i - g_i`; `method/METHOD.md:90` already states that correctly. More fundamentally, a reader can use an isolated gold sentence better than the same sentence embedded in a system's noisy, incomplete or conflicting context, so the assumption that oracle and system share `p_i` needs its own transport condition. The oracle's reported 0.72–0.76 accuracy establishes solvability, not attribution of every remaining failure to nondelivery. This distinction also matters in [Know It, Act on It](https://arxiv.org/pdf/2607.29433), whose oracle conditions separate evidence access from its utilization.

Minimum remedy: define CPA as successful memory-dependent answering on the resistant stratum; give both oracle ratios their correct weighted estimands and explicit transport assumptions; remove claims that the oracle removes difficulty or proves low CPA is delivery failure. To retain a stronger delivery claim, compare evidence presence in the actual delivered contexts against answers, separately from gold-only oracle performance. This concerns the meaning of the proposed score, not merely notation.

### W2: The semantic-prior interpretation is still confounded with response order

**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:46 "The prior re-enters at read time"; paper_v2/sec/controlled.tex:47 "from its prior"
**Confidence**: 5 — confirmed by the actual probe construction and the registered order audit.

`framework_study/src/probe.py:44` always presents `options[0]` first, and all 504 items place the C answer in that position. `framework_study/ORDER_CHECK_DESIGN.md:5` documents that the question stem usually also presents C first, while the executed probes use greedy decoding and V1 uses sampling. Thus the observed belief gap currently combines a preference for the semantic answer with any first-option response tendency. The order check is registered but is still pending in `STATUS.md`; no order-result files were found. The failed neutral control is therefore not yet evidence for the specific explanation asserted in the text.

Minimum remedy: mark the existing belief-gap, update and PCS-calibration interpretations provisional, and report the completed order-balanced check before making a semantic-prior mechanism claim. The existing registration is a concrete remedy; this review did not run it. If the effect survives, define the prior operationally as this reader's response distribution under the matched prompt and decoding. The current evidence does not identify pretraining, rather than post-training or prompting, as its source. Direct storage-state findings can stand separately from this unresolved answer-level attribution.

### W3: Update errors do not identify joint influence of stale memory and the prior

**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:63 "stale memory and prior jointly override the change."
**Confidence**: 5 — the competing explanations yield the same measured binary endpoint.

For U001 and the other update pairs, the old value is the congruent answer in I and the incongruent answer in C. `framework_study/src/analyse_step4.py:97` pools every memory state and measures choosing the old answer. An agent with neither old nor new evidence can therefore exhibit the entire directional effect by choosing its usual answer; an agent retaining only the old value produces the same observation. The recorded state coder does not separately establish whether old and new facts are both present in the delivered context. The observed asymmetry supports greater answer error for updates away from the default, but not the asserted joint mechanism.

Minimum remedy: describe the endpoint as old-value answering, explicitly noting that it can occur after complete forgetting. A stronger claim requires conditioning on separately coded old/new evidence or an old-value-present versus old-value-absent comparison with the new update and prior held fixed. The existing cross-tabulation is a useful starting point, but the pooled update contrast is not that test.

### W4: Reader-dominant conclusions are conditional on filtering out immediate prior conflict

**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:58 "The prior's main route into the score is therefore the" and paper_v2/sec/controlled.tex:59 "reader, not the writer."
**Confidence**: 4 — selection is explicit; the extent of its downstream effect is unmeasured.

The V2 gate requires Qwen to answer both versions correctly in all four immediate tests and the other two models in at least three of four (`framework_study/stimuli/STEP3_DESIGN.md:51`). It deliberately excludes many items where a model immediately replaces a local exception with its default. This is appropriate for isolating loss of otherwise comprehensible information, but it conditions the population on successful initial override of the prior. Very low interference when selected evidence is delivered is consequently not an independent demonstration that strong readers rarely override arbitrary counter-prior evidence. [FaithEval](https://arxiv.org/html/2410.03727v3) evaluates precisely such context-conflict failures in a different, broader population.

Minimum remedy: put the selection condition next to the headline mechanism claim and restrict it to these validated, explicit binary facts under the tested memory workloads. Do not generalize it to every form of agent memory, implicit preference following, continual learning, or other conflict regimes. Report V2-rejected items as a separate diagnostic population if broader mechanism coverage is desired; they should not be silently added to the registered main analysis.

### W5: The universal deletion-independence claim contradicts a reported exception

**Severity**: Major
**Evidence Anchor**: text: paper_v2/sec/controlled.tex:38 "what is deleted does not depend on congruence."
**Confidence**: 5 — the counterexample is in the committed result table.

The figure caption and abstract generalize across systems, but `framework_study/results/step4_analysis.txt:23` reports LlamaIndex with Llama at a retention gap of +0.072, interval [+0.021, +0.124]. The registered equivalence criterion for Qwen rewrite systems is also not met by neutral rewrite (`step4_analysis.txt:35`). Zero gaps in systems at complete deletion are not evidence that the system would select independently of congruence under a less destructive budget. These results do not resurrect a universal selective-forgetting thesis; they do rule out the present universal negative conclusion.

Minimum remedy: state the system- and regime-specific result, report the LlamaIndex exception, distinguish a small point estimate from demonstrated equivalence, and confine the reader-dominant claim to the loss regimes supported by the data. Because this changes an abstract-level mechanism claim, it requires more than a footnote.

### W6: The LoCoMo conclusion needs the altered evaluation protocol in its scope

**Severity**: Minor
**Evidence Anchor**: text: paper_v2/sec/abstract.tex:11 "LoCoMo's unanswerable category rewards forgetting"
**Confidence**: 5 — the manuscript itself documents the protocol change.

`paper_v2/sec/audit.tex:74` explains that the experiment converts category 5 to open questions and uses LongMemEval's abstention judge, whereas the original harness uses a two-option question. This is a useful demonstration of the failure of isolated abstention accuracy, but the unqualified abstract wording implies direct measurement of the original benchmark score. State that the negative correlation occurs under the evaluated open-question protocol, or reproduce the finding under the original harness before extending it to that score. The recommendation to report discrimination remains sensible.

### W7: Novelty is strongest as a combined procedure; the closest metric precedents need direct comparison

**Severity**: Minor
**Evidence Anchor**: text: paper_v2/sec/related.tex:16 "a scoring procedure with explicit assumptions and diagnostics rather than a filter"; paper_v2/sec/related.tex:43 "generalises formula scoring to item-specific guess"
**Confidence**: 4 — close precedents checked against primary texts; not an exhaustive novelty search.

The draft cites much of the relevant work, but its contrast understates existing scoring procedures. [MemGym](https://arxiv.org/html/2605.20833) reports paired memory/no-memory gains with a fixed reasoner, including wrappers over existing environments. [100-LongBench](https://aclanthology.org/2025.findings-acl.903/) introduces LongScore, a relative change from short-context performance, alongside no-context filtering. These are different estimands, but they are more than filters. The newer [PFaithBench paper](https://arxiv.org/html/2610.07894v1), posted 6 October 2026, directly measures correct answers under insufficient context and paired answering/abstention for the same question. The draft's item-specific generalization claim also conflicts with its own correct observation in `formulation.tex:40` that PCS depends only on aggregate accuracy and mean guess rate.

Minimum remedy: compare the estimands and assumptions directly, and present the novelty as protocol-matched prior estimation plus resistant-stratum reporting, discrimination and memory-state calibration across existing benchmarks. The delayed same-slot C/I intervention is a meaningful distinction from static context faithfulness and persona-group comparisons. The formula, the value of no-memory controls and the existence of prior-aligned answers are not new. Update the 100-LongBench bibliography to its verified Findings ACL 2025 publication. This literature overlap narrows the pitch; it does not erase the combined contribution.

### W8: The datasheet conflates an unusual local convention with a false proposition

**Severity**: Minor
**Evidence Anchor**: text: framework_study/stimuli/datasheet.md:65 "The I versions are deliberately false as" and framework_study/stimuli/datasheet.md:66 "general statements."
**Confidence**: 5 — contradicted by the actual preference and workplace-policy items.

An unusual date format, Sunday report deadline, invoice-before-shipping rule, or a printer in a basement is not intrinsically false. These are stipulated local facts, personal preferences or conventions. Some causal rules may contradict a common expectation, but prior strength does not establish objective truth. Preserve the distinction among author-assigned convention, measured model preference and truth; this dataset primarily manipulates the first two. The creators paragraph also says LLMs never generated the items immediately after attributing their writing to Claude (`datasheet.md:13`). Clarify that Claude authored them and the hosted evaluation models measured them. These repairs make the dataset's intended use much clearer without changing its data.

### Literature comparison and practical contribution boundary

The closest checked sources leave room for this project, but support a narrower description than a new theory of memory or the first separation of memory from prior knowledge. [Ground Truth First](https://arxiv.org/html/2607.21962) constructs memory ground truth before rendering histories and includes no-memory controls. KnowAct distinguishes recall from downstream use; MirageBench distinguishes grounded personalization from unsupported attributes; FaithEval tests use of conflicting or insufficient supplied context. PCME's defensible addition is a reusable audit and calibration procedure for memory-benchmark scores, supported by delayed paired facts and stored-state observations. None of those comparisons establishes that the present CPA/ORS claims are already valid; W1–W5 must be resolved or the claims narrowed. A controlled synthetic dataset can establish behavior on its declared intervention and selected population. It cannot alone establish realistic memory prevalence, product quality, human-like reconstruction, or continual acquisition beyond pretraining.

### Suggested references

The following primary sources were verified during this review. Most are already cited and need sharper comparison; PFaithBench is the substantive new literature addition. Identifiers below refer to the versions checked, not assumed venue acceptance.

~~~yaml suggested-references
- title: "Know It, Act on It: Investigating Memory Utilization in LLM Personalization"
  authors: ["Feng, Z.", "Ma, J.", "Chersoni, E."]
  year: "2026"
  doi: null
  arxiv_id: "2607.29433"
- title: "The Personalization Mirage: How LLMs Fabricate User Profiles, and Why Self-Monitoring Misleads"
  authors: ["Sun, Y.", "Zhang, Y.", "Sheng, R."]
  year: "2026"
  doi: null
  arxiv_id: "2608.04570"
- title: "FaithEval: Can Your Language Model Stay Faithful to Context, Even If \"The Moon is Made of Marshmallows\""
  authors: ["Ming, Y.", "Purushwalkam, S.", "Pandit, S.", "Ke, Z.", "Nguyen, X.-P.", "Xiong, C.", "Joty, S."]
  year: "2025"
  doi: null
  arxiv_id: "2410.03727"
- title: "MemGym: a Long-Horizon Memory Environment for LLM Agents"
  authors: ["Xu, W.", "Wang, Y.", "Mei, K.", "Liang, K.", "Wang, Z.", "Jin, M.", "Zhang, H.", "Zhang, S.-X.", "Hua, W.", "Sahu, S.", "Metaxas, D. N."]
  year: "2026"
  doi: null
  arxiv_id: "2605.20833"
- title: "100-LongBench: Are de facto Long-Context Benchmarks Literally Evaluating Long-Context Ability?"
  authors: ["Yang, W.", "Jin, H.", "Zhong, S.", "Jiang, S.", "Wang, Q.", "Chaudhary, V.", "Han, X."]
  year: "2025"
  doi: "10.18653/v1/2025.findings-acl.903"
  arxiv_id: "2505.19293"
- title: "Rethinking Faithfulness in LLMs: A Pairwise Context-Sensitive Perspective"
  authors: ["Zhang, Z.", "Peng, X.", "Sun, J.", "Yao, R.", "Jiang, B.", "Han, B."]
  year: "2026"
  doi: null
  arxiv_id: "2610.07894"
- title: "Ground Truth First: A Longitudinal Evaluation Instrument for Agent Memory, and the Tenure Crossover in Memory-Architecture Rankings"
  authors: ["Spencer, Q."]
  year: "2026"
  doi: null
  arxiv_id: "2607.21962"
~~~
