# Revision notes: `paper_v2_rev/emami/`

Revision of "Guessing Is Not Remembering: Prior-Controlled Evaluation of Agent Memory" for ACL 2027 (ARR long paper),
done 2026-11-07 in an unattended session. Working copy: this folder, a byte-identical copy of `paper_v2/` at the start.
Files changed: `sec/*.tex` (all ten), `refs.bib`. Files not changed (verified with `cmp` against `../paper_v2/`):
`main.tex`, `numbers.tex`, `tab_protocols.tex`, `tab_state.tex`, `tab_step4.tex`, `fig_abstention.tex`, `fig_pcs.tex`,
`fig_readtime.tex`, `make_numbers.py`, `make_tables.py`, `make_figures.py`, `acl.sty`, `acl_natbib.bst`. No script was
run, no model was called, no number in `numbers.tex` or in a table or figure file was edited.

## (a) Methodology followed

**Skill invoked.** `emami-acl-writing`, via the Skill tool, as the first action of the session and before any file of the
draft was read. No other writing, polishing or review skill was invoked. From the skill's reference folder I read
`section-guide.md`, `paper-types.md`, `evidence-and-review.md` and `citations-and-venue.md`; I did not load
`examples.md`, `style-diagnostics.md` or `sources.md` (not needed).

**Reading order (before editing).** `STATUS.md`; the rigour-standards section of `PLAN.md`; every file of this folder;
`method/METHOD.md` (§0–§10 and the terminology amendment); `framework_study/FINDINGS_AND_DIRECTION.md` §0–4 and §12–19;
all three review folders (`docs/reviews/2026-10-27`, `2026-11-06` with the five role reports, `2026-11-07` fact check
and revised overview); `framework_study/results/step4_analysis.txt`; `framework_study/ORDER_CHECK_DESIGN.md` §3;
`framework_study/src/probe.py` and `validate_v2.py` (judge identities, probe prompt, V1 prompt and decoding);
`method/results/protocol_analysis.txt` (H5 abstention lines). Baseline compile of the unmodified copy: 12 pages,
body 8, no overfull boxes.

**Passes, following the skill's workflow.**

1. *Evidence inventory.* I built the claim table below from the reviews' required corrections and the result files;
   every row names the macro or exhibit it rests on. Rows whose status is "contradicted" or "qualified" drove the
   claim changes in (c).
2. *Paper type and thesis.* Type C (method/metric) with a benchmark audit and a controlled instrument. Thesis in one
   sentence, written into the introduction: a correct answer counts as evidence of memory only when the reader could
   not have produced it without the delivered evidence. The original prior-drift thesis stays a motivation and a
   reported negative/bounded result, never a positive claim.
3. *Evidence allocation.* Central: audit table, protocol table, the controlled table and the deletion-vs-belief-gap
   figure. Moved to the appendix with pointers: the abstention scatter (its three correlations are in the text), the
   PCS calibration figure (the reviews judge the calibration narrowly informative; the numbers stay in the text), the
   weak-compactor result (secondary robustness), and the assumption/diagnostic table (now a prose list, to buy space
   for review-required qualifications next to the claims they qualify).
4. *Results first.* §5 and §6 were rewritten with finding headings in sentence case, each paragraph opening with the
   finding or the exhibit, and each qualification placed in the paragraph it bounds.
5. *Introduction and abstract from the established argument,* then related work, conclusion, limitations, ethics,
   appendix.
6. *Citations.* Two bibliographic changes, both verified against the publisher/arXiv record (see (e)).
7. *Reverse outline and reconciliation.* Checked that the strength of every major claim is the same in the abstract,
   contributions, results headings, captions and conclusion; grepped the sources for the phrases the reviews
   objected to ("ground truth", "true memory", "blind to the prior", "stale memory ... jointly", "removes reader
   difficulty", "item-specific", "150-item", "false general facts"): none remain.
8. *Handover:* this file.

**Working claim table** (status after revision; E = evidence locator).

| Claim | E | Status | Placement |
|---|---|---|---|
| Closed-book accuracy of the reader ranges widely across benchmarks | `tab:audit`, `\g*` macros | measured | §5, abstract |
| Floor test failed in v1.0 and passed with the eval-prompt remedy | `\floorMa*`, `\leakMax` | measured | §4 |
| Resistant items answerable with evidence (oracle CPA) | `\cprOracle*` | measured; reading failures remain | §4 |
| A2 holds on average; LoCoMo residual positive; MAB heterogeneous | `\aTwo*`, FINDINGS §13.2 | qualified | §4 |
| Raw-score spread among memory-poor systems tracks abstention | `\hOne*`, `tab:protocols`, `\aiderAcc*` | measured (correlational across systems; within-system protocol switch) | §5 |
| Forcing leaves residual abstention; can change given answers | `tab:protocols` (Mem0 1.0.11), FINDINGS §14 H5 | measured; rates have no macro | §4, §5 (qualitative) |
| Standardising protocol improves rank agreement | `\dtau*` | not supported; intervals include zero | §5 |
| No confirmed rank reversal | `\confirmedRev` | measured | §5 |
| Category-5 correct abstention anti-correlates with CPA | `\rhoCaCpr`, `\rhoJCpr` | measured under open-question scoring | §5 |
| Inflation persists under 64k trigger | `\thrCpr*`, `\inflPairs` | measured | §5 |
| Deletion independent of congruence | `tab:step4`, `\dR*MaxAbs`, `\liDrLlama` | qualified: 3/4 Qwen rewrite systems pass equivalence, neutral rewrite inconclusive, LlamaIndex/Llama exception | §6 |
| No rewriting toward schema | `\dF*Max` | measured | §6 |
| Belief gap tracks deletion rate | `fig:readtime`, `\dKrw*` | measured, provisional (C-first probe) | §6 |
| Correct congruent answers mostly on deleted items | `\hidden*` (exploratory) | measured, provisional | §6, App. F |
| Delivered incongruent items rarely overridden | `\overrideI*` (exploratory) | measured, provisional | §6 |
| Weak compactor shows prior-directed deletion | `\weakDr*` | not supported | App. B |
| Update asymmetry | `\upd*` | measured; mechanism not identified | §6 |
| PCS calibrates against judge-coded retention | `\pcsMae*`, `\accMae*` | measured; balanced-design caveat | §6, App. F |
| Neutral control | `\neutralDk*` | failed; cause not isolated | §6 |
| Retention ranking stable across families | `\rhoRetFam` | measured | §6 |
| Judge agreement high | review recomputation (no macro) | stated qualitatively | §6, Limitations |

## (b) Change log per section

**Abstract.** Reframed around the delivery/guessing distinction; "shows the mechanism" became "locates the prior at the
reading side"; the controlled study is now described with its actual cross-family size (`\nSfour`, 432) rather than
the released 504; "deletion ... alike" became "deletion shows little dependence on congruence in most systems";
"driven by abstention" became "track how often their readers abstain"; the LoCoMo category-5 claim is scoped to
"scored by correct abstention"; the "ever in seven draws" figure was dropped to save space (it remains in §5).

**§1 Introduction.** Added the paper's stance in one sentence and an operational definition of "prior" (the reader's
answer distribution without evidence under the scoring prompt and decoding; pretraining, post-training and prompt
together). The Aider example now says the compaction prompt was run in our harness. Contribution 2 states which
components are inherited (no-memory baseline, formula scoring, resistant subset, Youden's J) and what the protocol
adds. Contribution 3 says "two answer protocols" (the draft said three; only πA and πF are reported in the paper).
Contribution 4 separates the 504 released pairs from the 432-pair two-family replication and describes the gates as
pre-registered gates with priors measured on four families (not "filtered on four families"). "Ground truth" became
"judge-coded memory states". Added the scope sentence (explicit, understood facts; stress schedule; a pending
registered check). Dropped the Normandy example to save space.

**§2 Related work.** Compressed to three paragraphs. Added direct estimand comparisons with 100-LongBench (LongScore
normalisation), MemGym (paired memory/no-memory gain) and PFaithBench (answer/abstain switching for the same question);
removed the claim that PCS "generalises formula scoring to item-specific guess rates" (it contradicted §3); removed
the Nemori Predict-Calibrate sentence (now only in §7) and the REMem "18%" figure (replaced by a qualitative clause);
moved the LoCoMo category-5 inconsistency citation into §5; kept the serial-reproduction/iterated-learning paragraph
in one compact form.

**§3 Formulation.** Reading success is now `p_si` (system-indexed, context-dependent). The two-state decomposition is
described as descriptive, not causal. Resistance is defined as an empirical criterion with a leakage check. CPA's
expectation is written as the mean of `D_si p_si` on R; the oracle ratio is given its correct reading-success-weighted
estimand and the condition under which it equals mean delivery (ORS kept only with that reading). PCS: stated as the
classical correction with the measured guess rate, affine in forced accuracy on a shared item set (cannot reorder),
(1−g)-weighted delivery only under A2 and p=1, mean delivery only with A3, negative estimates diagnostic of A2
failure. The unused "prior inflation" estimand and the 2×2 decomposition bullet were removed from the body (not
reported anywhere in Results; "inflation" in §5 refers to the stratum gap). The assumption table became a prose list;
A1 now includes transport of `p` from oracle to system contexts; A5 lists two-judge agreement and a pending human check.

**§4 Procedure and validation.** Step (3) no longer lists the 2×2. Floor and the failed first version merged into one
paragraph; the lesson now reads "an instruction reduces abstention but does not remove it" with the explicit statement
that abstention under πF remains and differs by system. Solvability: the oracle result no longer "rules out item
difficulty"; its own errors show reading failures remain. A2: added the LoCoMo caveat that a context lacking the
annotated evidence turn still answers a small share of resistant items (empty-context resistance is not a guarantee
for every context). The calibration paragraph with the 0.018/0.303 pair was removed: those values came from the
earlier item set and the fact check flagged their provenance; the S4 calibration (with macros) is reported in §6.

**§5 Audit and re-scoring.** "Twelve systems on LoCoMo and eleven on RULER-QA1 (LangMem fails ingestion)"; product
names denote prompts run in our harness; the system list refers to the table rows and Appendix C. Heading "Abstention,
not memory, drives ..." became "Raw-score differences among memory-poor systems track abstention"; added the two
cautions (forcing changes already-given answers, Mem0 1.0.11 cell; residual abstention). H2 paragraph: "neither claim
an improvement nor rule out a change", exploratory reading labelled and shortened. Category-5 heading and text scoped
to the open-question scoring with the abstention judge; the acm2026 citation moved here. Threshold paragraph retitled
"The inflation survives a realistic compaction trigger". The abstention scatter moved to Appendix F.

**§6 Controlled study.** Items: I versions described as stipulated local rules of a fictional workplace, not
falsehoods; authorship (Claude) and measurement (other models) separated; V1 described with its actual prompt,
sampling and both list orders; the two consequences of the gates stated next to the results (conditional population;
model-specific priors). Design: nine configurations = full history + eight systems; the two judges named
(gpt-oss-120b, Gemma-3-27B) with agreement described qualitatively and disagreements excluded; retention vs delivery
for retrieval systems; the C-first option order and the V1/probe prompt-decoding mismatch stated, with the registered
re-probe marked pending and the answer-side sizes provisional; intervals described as unadjusted and conditional on the
item set. Results restructured into finding headings: deletion (equivalence outcome per system, the LlamaIndex/Llama
exception, floor caveat, weak-compactor pointer, no rewriting); deleted items answered with the reader's default
(replacing "the prior re-enters at read time ... from its prior"); update asymmetry (replacing "stale memory and prior
jointly override"); PCS calibration with the balanced-design and retrieval-system limits; the failed control now says
the cause is not isolated. Figure 1 caption qualified (rewrite systems; the LlamaIndex exception; C-first probe). The
PCS figure moved to Appendix F with a qualified caption. Typed non-macro correlations ("ρ ≥ 0.97") replaced by a
qualitative phrase.

**§7 Conclusion and recommendations** (was "Recommendations"). Added a compact conclusion paragraph that restates the
scoped findings and the pending check. Six practices merged to five (option-order randomisation added to the pairs
practice). Design paragraph now says the comparison is not resource-matched and that Nemori's prior-aware step was
never exercised.

**Limitations.** Rewritten. The stale "150-item human validation of the judges" sentence replaced by: no human
validation performed; two LLM judges; a stratified sample archived. Added: prior reflects pretraining/post-training/
prompt together; C-first probes and prompt/decoding mismatch make the belief gap, update asymmetry and PCS calibration
provisional; the judge prompt is also C-first and not varied by the re-probe; selection gates (understood facts only);
recognition in a forced choice, not use; inference conditional on 432 items recurring 3–4 times; product names are
prompts in the harness.

**Ethics statement.** "Items deliberately state false general facts" replaced by: unusual local rules and conventions
of a fictional workplace, labelled in the datasheet as evaluation material, not claims about the world.

**Appendix.** A: added the equivalence-test outcome and the LlamaIndex exception; the Holm deviation now says the
per-system intervals are unadjusted; added "Pending registered check" (order-balanced re-probe; does not vary the
judge prompt). B (new): weak-compactor run moved here. C: `app:systems` label; storage-budget differences noted.
D: intervals conditional on the item set. E: unchanged apart from "reading failures". F (was "Memory state and
answer"): now "Supplementary exhibits", holding the abstention scatter, the PCS figure and the memory-state table;
notes that the answer-side cells come from the C-first probe.

## (c) Claim changes

| # | Old wording (location) | New wording | Motivation |
|---|---|---|---|
| 1 | "A controlled study with 504 counter-schema minimal pairs, replicated with two model families, shows the mechanism" (abstract) | "A controlled study with 432 same-slot ... pairs, run through nine memory configurations under two model families, locates the prior at the reading side" | eic W5; fact check 13 (432 vs 504); eic W2 (mechanism provisional) |
| 2 | "memories delete prior-congruent and prior-incongruent facts alike" (abstract); "Deletion is blind to the prior ... near zero for every rewrite system" (§6); caption "what is deleted does not depend on congruence" | "deletion shows little dependence on congruence in most systems"; §6 heading "Deletion shows little dependence on congruence, with one exception", with the 3/4 equivalence outcome, the inconclusive neutral rewrite and ΔR = `\liDrLlama` for LlamaIndex/Llama | fact check 12; root review R6; methodology W5; domain W5; DA M4; `step4_analysis.txt` |
| 3 | "the agent then fills the gaps from its prior, so belief gaps reach 0.96" (abstract); "The prior re-enters at read time ... the agent answers from its prior" (§6) | "once an item is deleted the agent answers with its default"; §6 heading "Deleted items are answered with the reader's default", with the C-first probe and prompt/decoding mismatch stated and the sizes marked provisional | R1; methodology W1; domain W2; eic W2; DA M1; `ORDER_CHECK_DESIGN.md` |
| 4 | "updates that move away from the prior are undone more often than updates toward it" (abstract); "stale memory and prior jointly override the change" (§6) | abstract clause dropped; §6 "Updates away from the default are reverted more often ... an answer asymmetry, not an identified mechanism: ... an agent that lost both statements and answered by default shows the same pattern" | R5; methodology W6; domain W3; DA M5 |
| 5 | "differences in raw accuracy between memory-poor systems are driven by their tendency to abstain" (abstract); "Abstention, not memory, drives raw-score differences" (§5 heading); "Abstention, not memory, explains most raw-accuracy differences" (intro) | "track how often their readers abstain" / "Raw-score differences among memory-poor systems track abstention" | fact check 5, 6 (not an exact accounting; not "equally empty") |
| 6 | "LoCoMo's unanswerable category rewards forgetting" (abstract, intro) | "scoring LoCoMo's unanswerable category by correct abstention rewards forgetting"; §5 states the open-question scoring and that the result concerns it | domain W6 |
| 7 | "Dividing by the CPA of an oracle ... removes reader difficulty and estimates the mean delivery rate on R (ORS)" (§3) | "dividing by the CPA of an oracle ... yields Σ D p / Σ p, a reading-success-weighted delivery rate rather than the mean, and we report that ratio (ORS) only with this reading" | R4; methodology W2; domain W1; DA M2; fact check 2, 10 |
| 8 | "It needs only that resistant items cannot be guessed (A4): then E[Y]=D p on R" (§3) | "A4 (resistant items are not answered without evidence): then E[CPA] = mean of D_si p_si ... accuracy on a subset and still contains reading success"; resistance defined as an empirical criterion | fact check 8, 9 |
| 9 | "With evidence the reader is correct with probability p_i ... how well the reader uses delivered evidence (p_i) is not [memory's responsibility]" (§3) | `p_si`, system-indexed; "The decomposition is descriptive: the first term ... does not by itself say that the evidence caused them" | fact check 2, 3 |
| 10 | "our guess-corrected score generalises formula scoring to item-specific guess rates estimated from the model itself" (§2) | "On a shared item set PCS is an affine function of forced accuracy, so it cannot reorder systems; it corrects the scale" (§3); related-work claim removed | eic W1, W5; domain W7; 10-27 review 9 |
| 11 | "Low CPA for a real system therefore reflects memory, not item difficulty" (§4) | "a near-zero CPA cannot be blamed on the items; the Oracle's own errors show that reading failures remain, so a low CPA is not non-delivery alone" | 10-27 review 9; domain W1 |
| 12 | "forced answering cannot be enforced by instruction" (§4) | "an instruction reduces abstention but does not remove it ... With real contexts, abstention under πF is lower but remains and differs by system" | fact check 4 |
| 13 | "It did not (change in Kendall τ ...). An exploratory reading: ... their order becomes noise" (§5) | "The prediction was not supported ... both intervals including zero, so we can neither claim an improvement nor rule out a change (an exploratory reading: ... where they nearly tie)" | fact check 7 |
| 14 | "Removing the evidence ... leaves accuracy at the guess rate: E[Y−g] = +0.022 ... −0.007" (§4) | same numbers, plus "On LoCoMo the residual is positive because conversations repeat information: a context with the annotated evidence turn removed still answers a small share of resistant items, so empty-context resistance is not a guarantee for every context" | methodology W2 (BM25−ev residual); fact check 8 |
| 15 | "PCS ... matches the judge-coded retention closely ... direct evidence that the correction recovers what the memory kept and delivered" (§6); caption "The guess-corrected score recovers what the memory kept" | "PCS tracks judge-coded retention in this balanced design ... PCS is close to 2·Acc−1 and that fixed correction calibrates nearly as well; the result shows that the correction recovers the scale in this regime, not that item-level priors are needed or that delivery is recovered on open-answer benchmarks"; retrieval-system caveat | R3; methodology W3; DA M3; fact check 11 |
| 16 | "In the controlled study, where retention is coded directly from the stored memory, PCS tracks coded retention with mean absolute error 0.018, against 0.303" (§4) | removed (values came from the earlier item set and runs; the S4 calibration with macros is in §6) | fact check 13 |
| 17 | "Exploration shows why: ... the option labels happen to be unbalanced" (failed control, §6) | "This is consistent with the prompt, decoding and order mismatch above, but the data do not isolate a single cause" | domain W2; DA M1; fact check 14 |
| 18 | "the controlled instrument supplies that ground truth" (intro) | "supplies judge-coded memory states" | eic W4; methodology W7 |
| 19 | "the 150-item human validation of the judges and the 100-item human review of the new items are pending" (Limitations) | "No human validation has been performed: ... two LLM judges whose agreement is high but is not independent evidence of correctness ... a stratified sample is archived for later review" | R8; eic W4; 10-27 review 1; STATUS |
| 20 | "Items deliberately state false general facts as local rules" (ethics) | "unusual local rules and conventions of a fictional workplace ... not claims about the world" | domain W8; perspective W4 |
| 21 | "filtered by pre-registered gates on four model families" (intro) | "admitted by pre-registered gates, with priors measured on four model families" | eic W5; R2 |
| 22 | "whole-memory rewrites drop most items regardless of congruence, local updates and append-only stores keep them, and a prior-aware write policy (Nemori's predict-calibrate) kept all items in our setting" (§7) | same observation plus "the systems differ in storage budget and retrieval, so this is not a resource-matched comparison, and Nemori's prior-aware write step was never exercised because it kept every item" | perspective W2 |
| 23 | "A re-scoring of twelve memory systems under three answer protocols" (intro) | "under two answer protocols" | only πA and πF are reported in the paper |
| 24 | "Spearman ρ ≥ 0.97 across systems in both families" (§6, typed number with no macro) | "the rank correlation across systems is close to one in both families" | hard constraint on typed result numbers |
| 25 | "The prior's main route into the score is therefore the reader, not the writer" (§6, unconditional) | "within the tested regime its main route into the score is the reader, not the writer", with the selection gates stated in the Items paragraph | domain W4; DA M4; R2 |

Headline distinction kept throughout: the evidence supports "correct answers can conceal missing memory evidence, and
the prior enters at the reading side (in the tested regime)", not "memory converges to the prior" or "surprising facts
are preferentially forgotten".

## (d) Gaps writing cannot close

1. **Order-balanced re-probe** (R1, W1, M1, eic W2). Registered in `ORDER_CHECK_DESIGN.md`, not run. The belief gap,
   the update asymmetry, the neutral-control result and the PCS calibration are now marked provisional in §6, the
   Figure 1 caption, Limitations and Appendix A. The judge prompt is also C-first and is not varied by that design;
   stated in Limitations and Appendix A.
2. **Update mechanism** (R5, W6, M5). Needs coding of old/new evidence in the delivered context and a matched
   no-old-value condition. The paper now reports an answer asymmetry only.
3. **Judge validation and human validation** (R8, eic W4, W7). Agreement rates (about 99%, κ≈0.97–0.98 in the
   review's recomputation) have no macro, so the paper says "nearly all probes" and "high"; per-stratum agreement,
   each-judge sensitivity and human review are not available and are named as absent.
4. **Calibration with heterogeneous guess rates and known delivered evidence** (R3, W3, M3). The paper now says the
   balanced design makes 2·Acc−1 nearly as good and bounds the calibration claim to scale recovery in this regime.
5. **Delivery annotation on public benchmarks** (W2, FC 8–9). Empty-context resistance is described as an empirical
   criterion with a leakage check, and the BM25−ev residual on LoCoMo is stated qualitatively; direct annotation of
   delivered contexts does not exist, so CPA is defined as accuracy on the resistant subset, not as delivery.
6. **Selection gates / held-out family** (R2, W4, eic W3). The conditional population is stated next to the headline
   mechanism; no held-out family exists, so the two-family study is called a replication on jointly selected items.
7. **Resource-matched design comparison** (perspective W2). Stated as not resource-matched; no ablation of Nemori's
   prior-aware step exists.
8. **Category 5 under the original LoCoMo harness** (domain W6). Not run; the claim is scoped to open-question scoring.
9. **Multiplicity** (W5). The Holm correction for the cross-family family was not operationalised; intervals are
   labelled unadjusted. A simultaneous-interval re-analysis would need a new analysis run and was not done.
10. **Item-level / crossed-cluster sensitivity** (W5, 10-27 review 10). Not available; Limitations says inference
    conditions on the 432 items, each recurring in three or four histories per system.
11. **Numbers with no macro, stated qualitatively:** judge agreement; forced-protocol residual abstention ranges;
    the 2·Acc−1 MAEs; Spearman(drop, ΔK) = 1.000/0.967; the BM25−ev residual on LoCoMo resistant items; the
    LlamaIndex/Qwen ΔR interval (stated as "same sign"); the neutral-rewrite equivalence interval (stated as
    "inconclusive"); resistant-item counts (46/100, 1,091/1,540); OpenHands' negative PCS interval (covered by the
    general statement that a reliably negative PCS signals an A2 failure). Design counts newly typed in prose are
    design parameters, not results: Appendix B's 96 users and four systems (STEP5B design), "two distractor sessions"
    (already in the draft).
12. **Datasheet corrections** (W8, perspective W4) concern `framework_study/stimuli/datasheet.md`, outside this folder;
    not touched. The paper's own wording about authorship and about "false" facts was corrected.

## (e) References added or removed

- **Updated** `longbench100`: from `@article` arXiv:2505.19293 to `@inproceedings`, Findings of the Association for
  Computational Linguistics: ACL 2025, pages 17560–17576, DOI 10.18653/v1/2025.findings-acl.903. Verified on
  2026-11-07 against the ACL Anthology record https://aclanthology.org/2025.findings-acl.903/. The Anthology lists the
  first author as "Van Yang" while the arXiv page lists "Wang Yang"; the Anthology (publisher) spelling is used.
- **Added** `zhang2026pfaithbench`: Zhang, Peng, Sun, Yao, Jiang, Han, "Rethinking Faithfulness in LLMs: A Pairwise
  Context-Sensitive Perspective", arXiv:2610.07894 (v1, 2026-10-06). Verified on 2026-11-07 against
  https://arxiv.org/abs/2610.07894; the abstract supports the sentence it is cited for (the benchmark asks whether a
  model switches between answering and abstaining for the same question when the context stops supporting the answer).
- **Removed:** none. `locomoplus2026` was already uncited in the draft and remains uncited (left in `refs.bib`).
- All other entries unchanged; they were verified by the earlier session (comment at the top of `refs.bib`).

## (f) Page counts and compile status

- Command: `tectonic --keep-logs main.tex` in this folder; compiles cleanly (two passes, bibliography resolved).
- `main.log`: 0 overfull boxes; no undefined references, citations or control sequences; the only warnings are
  underfull `\hbox` lines in the bibliography and a `[h]` float specifier changed to `[ht]` in Appendix E.
- **Body: 8 pages** (the Limitations heading is the first line of page 9). **Total: 13 pages** (Limitations and
  Ethics, references, Appendix A–F with three table* floats and two appendix figures). Baseline before revision:
  body 8, total 12.
- `\documentclass[11pt]{article}` and `\usepackage[review]{acl}` unchanged; `inconsolata` still commented out as in
  the original (not installed on this machine; restore for submission).

## (g) Self-assessment

- The most distinctive controlled result (deleted items answered with the reader's default) is explicitly provisional
  until the order-balanced re-probe runs. A reviewer may still ask why the paper is submitted before that check; the
  honest answer is in Appendix A, but the paper would be stronger with the check done.
- With the assumption table turned into prose and two figures moved to the appendix, §3 is dense; a reviewer who
  wants the estimand/assumption map at a glance now has to read a paragraph.
- Judge agreement and forced-protocol residual abstention are stated qualitatively because no macro exists; a
  reviewer will ask for the numbers. Adding them requires extending `make_numbers.py`, which this revision was not
  allowed to do.
- The novelty case rests on the protocol and the diagnostics rather than on new estimators; the related-work
  comparison with 100-LongBench, MemGym and PFaithBench is one sentence each, which is tight but may read as thin.
- The PCS calibration result is now honestly bounded, which weakens the "validation" story of the method; the
  property tests (floor, leakage, solvability, A2) carry more of the weight and are themselves reference-system tests.
- The body is exactly at the 8-page limit with no slack for a camera-ready extra page or for the order-check numbers.
