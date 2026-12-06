# Revision notes: `paper_v2_rev/mlpw/` (methodology: `ml-paper-writing`)

Revision of the ACL 2027 / ARR long-paper draft *Guessing Is Not Remembering: Prior-Controlled Evaluation of Agent
Memory*, carried out on 2026-11-07 in an unattended session. The working copy started byte-identical to `paper_v2/`
(sections as of commit d59452d). Only files inside this folder were changed. No result number was typed into prose, no
value in `numbers.tex`, `tab_*.tex` or `fig_*.tex` was edited, no `make_*.py` script was run, no model was called, and
no git command that writes was run.

## (a) Methodology followed

**Skill.** `ml-paper-writing` (Orchestra-Research "20-ml-paper-writing"), invoked with the Skill tool before any
draft file was read. No other writing, polishing or review skill was invoked. The skill's bundled ACL template was not
used because the draft already uses the official `acl.sty` / `acl_natbib.bst`.

**Skill references used, and when.**

| Reference | When | What it governed |
|---|---|---|
| `SKILL.md` (Workflow 0: start from a repository; Narrative Principle; abstract formula; introduction rules; reviewer criteria; tables and figures) | First, before reading the draft | Order of reading, the one-sentence contribution, the structure of abstract and introduction, the final checklist |
| `references/writing-guide.md` (Gopen & Swan reader expectations, Perez micro-tips, Lipton word choice, Steinhardt consistent terminology) | Before the first writing pass | Sentence-level rewriting: stress position, one unit per paragraph, no hedging where none is warranted, one term per concept |
| `references/citation-workflow.md` (never write BibTeX from memory; verify in two sources; mark placeholders) | Before touching `refs.bib` | Every bibliography entry was fetched or re-fetched from arXiv, the ACL Anthology, Crossref or the ICLR site (section e); the one added entry was built from the arXiv abstract page, not from memory |
| `references/checklists.md` (ACL requirements; universal pre-submission checklist) | After the writing passes | Limitations present and outside the limit, Ethics statement, anonymity, captions self-contained, page limit, citations resolve, reproducibility statement, human-evaluation disclosure |
| `references/reviewer-guidelines.md` (Quality, Clarity, Significance, Originality; "claims not supported" and "similar to paper X" pre-emption) | While building the correction list from the three review rounds | Deciding, for each review finding, whether to reframe, scope, qualify, reorganise or correct |

**Passes and what each produced.**

1. *Project understanding* (Workflow 0, steps 1–5). Read, in the prescribed order: `STATUS.md`; the rigor-standards
   section of `PLAN.md`; all of `paper_v2_rev/mlpw/`; `method/METHOD.md`; `framework_study/FINDINGS_AND_DIRECTION.md`
   §0–4 and §12–19; `docs/reviews/2026-10-27/project_dataset_review.md`; the 2026-11-06 root review and the five role
   reports plus `review_scope.md` and `validation_note.txt`; the 2026-11-07 fact check and revised overview. Compiled
   the untouched draft: 12 pages, body exactly 8 (Limitations at the top of page 9), no overfull boxes. Read
   `make_numbers.py` to learn the provenance of each macro. Checked `framework_study/src/probe.py` and
   `STEP4_DESIGN.md` for the identity of the two memory-state judges (gpt-oss-120b and gemma-3-27b), which the reviews
   asked to be named.
2. *Narrative definition* (Narrative Principle: What / Why / So What). One-sentence contribution fixed before writing:
   *a correct answer is not evidence that a memory delivered the fact; PCME measures and corrects the prior's share of
   a memory score on the benchmarks in use, and a controlled instrument with inspected memory states locates the prior
   at the reading side in the tested regime.* Explicitly outside the narrative, as the reviews insist: "memory converges
   to the prior" and "surprising facts are preferentially forgotten". The iterated-learning account is kept only as the
   prediction that the controlled study tests and does not support for strong compactors.
3. *Correction list.* Every required correction in the three review rounds was mapped to a section and to a writing
   action (section c and d). Where a review asked for an experiment or analysis that does not exist in the repository,
   the claim was bounded to the evidence and the gap listed (section d).
4. *Abstract* rewritten on Farquhar's five-sentence formula (what / why hard / how with keywords / evidence / most
   remarkable number), leading with the specific contribution rather than a generic opening.
5. *Introduction* rewritten: hook, why the reading is unsafe (with the Aider example), what is missing, four
   contribution bullets of one to three lines each, one closing paragraph that states what each half of the paper can
   and cannot show. An operational definition of *prior* was added on the first page. Methods now start on page 3.
6. *Section-by-section claim scoping* for related work, formulation, procedure, audit, controlled study,
   recommendations, limitations, ethics and appendix (section b).
7. *Citation pass* (section e).
8. *Checklist pass* against `checklists.md`: Limitations (mandatory, outside the limit), Ethics statement, anonymous
   author block and `[review]` option kept, no acknowledgements, reproducibility statement in the introduction and
   Appendix B, no human evaluation claimed, every figure and table has a self-contained caption, all citations resolve.
9. *Tables and figures* (skill guidance): captions rewritten to stand alone and to carry the qualification nearest to
   the claim (fixed option order on the step4 table and the mechanism figure; "unadjusted" on bootstrap intervals;
   floor and ceiling points on the calibration plot). Table headers and numeric content were not touched. Direction
   symbols (↑/↓) were not added because that would mean editing generated table headers.
10. *Page-budget passes* (three rounds). The qualifications the reviews required added about one page. To return the
    body to 8 pages without dropping any qualification, the following were moved to the appendix with a one-sentence
    pointer in the body: the assumptions table (now Appendix F; the body text names every assumption and its role), the
    calibration scatter plot (Figure 3, now Appendix H), the failed-neutral-control detail (Appendix K), the
    weak-compactor result (Appendix J), the update-item design detail (Appendix I), and the compaction-trigger detail
    (Appendix G). Prose was then tightened sentence by sentence.
11. *Compile and log check* after every pass (tectonic; overfull boxes, undefined references and citations, page split).

## (b) Change log per section

**`main.tex`.** Unchanged (document class, `[review]{acl}`, packages, macro names, section order).

**Abstract.** Rewritten on the five-sentence formula. Now states, in order: the problem, PCME, the audit numbers (the
evaluation-prompt guess rates `\gEvalLocomoPct`, `\gEvalQaOnePct` and the seven-draw rate `\everQaOne`), the
components of PCME, the pre-registered diagnostics, the re-scoring findings, and the controlled study. The
unanswerable-category result is now qualified "under an open-question protocol". The controlled study is described as
"\nFinal{} pairs, replicated on \nSfour{} pairs with two model families" instead of just 504. The mechanism sentence
no longer says "memories delete prior-congruent and prior-incongruent facts alike" but "rewrite-based memories delete
congruent and incongruent facts at similar rates", and is scoped "in the tested regime". The "updates that move away
from the prior are undone" sentence was removed from the abstract (the update result is reported in §6 as an answer
asymmetry).

**§1 Introduction.** Shortened and restructured (hook; why unsafe; what is missing; contributions; closing). Added the
operational definition of *prior* (the reader's answer distribution with no delivered evidence, under the evaluation
prompt and decoding; mixes pretraining, post-training and prompting). Removed the sentence attributing conflict
resolution to the prior ("when a user's value changes away from what the model expects, an agent whose memory lost the
update falls back to the old, expected value"), because the reviews show the design cannot identify that mechanism.
Contribution bullets shortened to one to three lines; bullet 4 now says the gates were "measured on four model
families" and that the replication is on \nSfour{} pairs. "Ground truth" replaced by "judge-coded retention". The
closing sentence states the scope of the mechanism claim ("in the tested regime, at reading, not at writing").

**§2 Related work.** Reorganised by method rather than paper. First paragraph now compares estimands directly with
MemGym (memory-isolated scores for a fixed reasoner), 100-LongBench (score relative to short-context accuracy after
filtering), PersonaMem-v2 and Know-It-Act-On-It, and states which components of PCME are inherited (no-memory
baseline, classical correction for guessing, Youden's index). The sentence "our guess-corrected score generalises
formula scoring to item-specific guess rates" was replaced by the correct statement that PCS is the classical
correction with the mean rate measured for the reader under the evaluation prompt, item-level rates serving the strata.
PFaithBench (Zhang et al. 2026, verified) added to the knowledge-conflicts paragraph. The iterated-learning paragraph
now says the account predicts write-side selection or rewriting, which the study finds little of for strong compactors
and selected items. The duplicate citation of the question-only baselines (already in §1) was removed to save space.
"Locating memory failures" paragraph shortened; the 18 % REMem figure replaced by "abstentions despite retrieved
evidence are common" (a number from another paper, not ours, dropped for space).

**§3 What a memory score measures.** Reading success is now `p_si` (context-dependent) rather than `p_i`, with the
sentence that it can depend on how the evidence is embedded. The guess-rate paragraph now says resistance is empirical
(finite draws, leakage check). CPA bullet: "measures successful memory-dependent answering, delivery times reading";
the oracle ratio is now described as `sum D_si p_i / sum p_i`, a reading-weighted delivery rate, equal to mean
delivery only if reading success is constant or independent of delivery, and requiring the oracle's reading success to
carry over to the system's context (A1). PCS bullet: adds "on a fixed item set it rescales accuracy and cannot change a
ranking, and a finite estimate can be negative"; the A3 condition for an unweighted mean is stated. The 2×2
decomposition bullet was removed (it was defined but never reported in the body); prior inflation folded into the PCS
bullet. The assumptions table moved to Appendix F; the body paragraph names A1–A5 and their roles. A4 restated as
"resistant items not answered without evidence" (an empirical property), A1 extended with the transport condition, A5
notes the two-judge agreement and the pending human check.

**§4 Procedure and validation.** Step (2) now says abstention is reported under both protocols; step (3) no longer
lists the 2×2 decomposition. Floor paragraph: the leakage bound is called "an aggregate bound under which A4 holds".
Solvability: "Low CPA for a real system therefore reflects memory, not item difficulty" replaced by "a near-zero CPA is
not explained by item difficulty; the Oracle also shows that reading errors remain even with gold evidence, so CPA is
bounded by delivery rather than equal to it". Calibration paragraph now attributes the 0.018/0.303 numbers to the
original framework study with judge-coded retention (the fact check noted they do not come from rule-built reference
systems) and says order breaks only when guess rates differ across systems.

**§5 Audit and re-scoring.** Table 1 caption names the reader and the draw composition. The "ever" column is described
as "only a lower bound" (the "upper bound" wording the findings file corrected). Re-scoring paragraph: notes that
LangMem fails on the MemoryAgentBench documents so QA1/QA2 have `\nSysQaOne{}` systems (the table caption referred to
§5 for this but §5 did not say it); adds that product-named rows are compaction prompts run in a harness that compacts
after every chunk, "stress results for those prompts, not product evaluations". Abstention paragraph: adds that forcing
an answer reduces abstention without removing it and can change answers already given, so the protocol contrast is not
an exact count of forfeited points. Ranking paragraph: "It did not" replaced by "the prediction was not supported ...
intervals that include zero"; QA2's interval macros added. Unanswerable-items paragraph: heading changed to "Scoring
unanswerable items by accuracy rewards forgetting"; the protocol difference from the original LoCoMo harness is stated
before the result, with "our result concerns the open-question protocol, not the original score". Trigger-check
paragraph condensed to its two conclusions, detail in Appendix G.

**§6 Controlled study.** Title changed from "Counter-schema probes" to "Counter-prior minimal pairs"; "schema" replaced
by "prior" throughout (text and the step4 caption), since the measured quantity is the reader's response distribution,
not a cognitive schema. Items paragraph: both versions are "stipulated facts of a fictional workplace; I versions are
unusual local conventions, not falsehoods"; the V1 gate is described as a criterion under the main reader with
measurements on three further families (not a gate passed on all four); a sentence states the selected population
("facts the tested models understand and repeat when first told; the study asks what survives memory processing after
comprehension, not how a model treats facts it corrects on the spot"). The positive-control sentence (V3 serial
reproduction) was removed for space; it had no macro and is in the findings record. Design paragraph: names the two
judges, says disagreements are excluded, says the probe is a recognition test with both options shown, keeps the
retention-versus-delivery distinction for the three retrieval systems, and adds the paragraph on the fixed option order
with the registered, pending re-probe. Results: (i) retitled "Deletion is largely blind to the prior in the tested
rewrite systems"; reports that the equivalence margin is met by every Qwen rewrite system except the neutral rewrite,
reports the LlamaIndex-under-Llama exception (`\liDrLlama`, a macro that existed but was unused), and says floor cells
cannot show selection either way; (iii) retitled "Once a fact is deleted, the answer is the congruent one"; the
conclusion is scoped "in this regime ... at reading, not at writing". The weak-compactor result moved to Appendix J with
a clause in the body. Updates paragraph: "stale memory and prior jointly override the change" replaced by "an asymmetry
in answers, not an identified mechanism", with the reason (old value and congruent value coincide in the I version) and
a pointer to Appendix I. Calibration paragraph: Figure 3 moved to Appendix H; the paragraph now states what the
balanced design can show (scale calibration in a balanced binary regime; a fixed correction of twice accuracy minus one
performs about as well; many cells at floor or ceiling; retrieval systems' target is stored retention, an upper bound on
delivery). Failed control: condensed to one sentence that says the ten items do not isolate a cause; detail and the
consistency with the order confound in Appendix K. Figure 2 caption: "what is deleted does not depend on congruence"
replaced by "stays near zero for the rewrite systems ... (one exception, text)", and the fixed option order is stated.

**§7 Recommendations.** Practice (3) now says to report abstention under the fixed protocol; practice (5) adds
"randomised option order". Design paragraph: now says the comparison is not resource-matched and does not rank
architectures, that Nemori kept every item so its prior-aware write step was never exercised, and keeps the one
defensible design conclusion (counter-prior facts and updates away from the prior are the items on which a delivery
failure is visible).

**Limitations.** Rewritten into two paragraphs. Added: the prior is not attributed to pretraining; resistance is an
empirical, empty-context property; forcing an answer leaves system-dependent abstention; the fixed option order and the
T=1 versus T=0 mismatch in the controlled study, with the belief gaps, update asymmetry and PCS calibration marked
provisional in magnitude and the stored-memory results not; the selected population and the fact that the second family
is not held out; recognition versus application and no continual-learning claim; judge-coded states with high but
unvalidated agreement; the 150-item sample belongs to an earlier pipeline and does not validate the current judges or
items (the old sentence implied a pending validation of these judges); inference conditional on the \nSfour{} items;
unadjusted intervals; resource budgets; named prompts are stress results.

**Ethics statement.** "Items deliberately state false general facts as local rules" replaced by: the incongruent versions
state unusual local rules, preferences and value changes of a fictional workplace, a few contradict a general
regularity, and they are stipulated facts of that setting.

**Appendix.** A: retitled "Pre-registration, deviations and pending checks"; the Holm bullet now says the controlled-study
intervals are unadjusted individual intervals and names the one equivalence test that is near its margin; a bullet
records the unmet correlation criterion of the calibration test; a "Pending checks" paragraph describes the registered
order-balanced re-probe and the human-validation material (with the 150-item sample marked as belonging to an earlier
pipeline). B: adds the LangMem recursion failure and that some product prompts address a different workload (Aider's
summarises a conversation "about programming"). C: inference conditional on the item set. New sections: F (assumptions
table, moved from §3), G (compaction trigger detail, moved from §5, including the LoCoMo full-history reference
`\fullHistCpr`/`\bestMemCpr`, macros that existed but were unused), H (calibration plot, moved from §6), I (update items),
J (weak compactor, moved from §6), K (failed neutral control, moved from §6). E: "which is consistent with storage
without delivery but does not measure delivery directly". Table 6 caption: "reflect reading errors with gold evidence".

**Generated files.** Only caption or label text was edited: `tab_step4.tex` (caption: "Counter-prior minimal pairs",
"rewriting toward the congruent version", "the reader answers with", and the sentence on fixed option order),
`tab_state.tex` (caption: "reader's" for "agent's"), `tab_protocols.tex` (caption: "product-named rows are compaction
prompts run in our harness"). `numbers.tex`, `fig_*.tex` and all numeric cells are byte-identical to the original.

## (c) Claim changes

| # | Old wording (location) | New wording | Motivation |
|---|---|---|---|
| 1 | "memories delete prior-congruent and prior-incongruent facts alike" (abstract); "Deletion is blind to the prior" (§6); "what is deleted does not depend on congruence" (Fig. 2 caption) | "rewrite-based memories delete congruent and incongruent facts at similar rates" (abstract); "Deletion is largely blind to the prior in the tested rewrite systems ... equivalence margin met by every Qwen rewrite system except the neutral rewrite ... fact extraction under Llama retains congruent facts more often (`\liDrLlama`), the one exception ... floor cells cannot show selection either way ... not independence in general" | 2026-11-06 root R6, methodology W5, domain W5, DA M4; fact check item 12; `step4_analysis.txt` (neutral rewrite CI exceeds ±0.05; LlamaIndex/Llama +0.072 [0.021, 0.124]) |
| 2 | "The prior re-enters at read time ... the agent then fills the gaps from its prior" (abstract, §6); "The prior's main route into the score is therefore the reader, not the writer" | "once a fact is deleted the reader answers with the congruent version" (abstract); "(iii) Once a fact is deleted, the answer is the congruent one"; "In this regime, then, the prior enters the score at reading ... not at writing"; new design paragraph: probes list the congruent option first, the gap "combines a preference for the congruent content with any preference for the first option", order-balanced re-probe registered and pending; limitations mark belief gaps, update asymmetry and PCS calibration "provisional in magnitude" | Root R1, EIC W2, methodology W1, domain W2, DA M1, fact check item 14; `probe.py:44`, `ORDER_CHECK_DESIGN.md`, STATUS (check not run) |
| 3 | "updates that move away from the prior are undone more often than updates toward it" (abstract); "stale memory and prior jointly override the change" (§6) | abstract sentence removed; §6: "This is an asymmetry in answers, not an identified mechanism: in the I version the old value and the congruent value coincide, so a reader that lost both statements would produce the same pattern as one holding a stale entry"; Appendix I states the analysis needed | Root R5, methodology W6, domain W3, DA M5; `analyse_step4.py:97–103` |
| 4 | "Dividing by the CPA of an oracle ... removes reader difficulty and estimates the mean delivery rate" (§3) | "gives sum D_si p_i / sum p_i, a reading-weighted delivery rate; it equals mean delivery only if reading success is constant or independent of delivery, and it assumes that the oracle's reading success carries over to the system's context (A1)" | Root R4, methodology W2, domain W1, DA M2, fact check items 8–10; `METHOD.md` §2.4 (ORS weighting) |
| 5 | "Low CPA for a real system therefore reflects memory, not item difficulty" (§4) | "a near-zero CPA ... is not explained by item difficulty. The Oracle also shows that reading errors remain even with gold evidence, so CPA is bounded by delivery rather than equal to it" | 2026-10-27 review §9; domain W1 |
| 6 | "It needs only that resistant items cannot be guessed (A4)"; A4 "resistant items unguessable" (§3, table) | "If resistant items are not answered without delivered evidence (A4) ... CPA measures successful memory-dependent answering, delivery times reading"; "Resistance is empirical: a finite number of draws, with a leakage check" | Fact check item 8; methodology W2 (BM25−ev residual) |
| 7 | "our guess-corrected score generalises formula scoring to item-specific guess rates estimated from the model itself" (§2) | "PCS is that correction with the guess rate measured from the reader under the evaluation prompt, and item-level guess rates serve the strata ... not the aggregate score"; §3 adds "on a fixed item set it rescales accuracy and cannot change a ranking, and a finite estimate can be negative" | EIC W1/W5, domain W7, fact check item 10 |
| 8 | "which is direct evidence that the correction recovers what the memory kept and delivered" (§6); Fig. 3 caption "recovers what the memory kept" | "This validates the scale of the correction in a balanced binary regime, no more: the mean guess rate is close to one half, so a fixed correction of twice accuracy minus one performs about as well; many cells sit at complete retention or deletion; and for the three retrieval systems the target is stored retention, an upper bound on delivery"; caption "tracks judge-coded retention" | Root R3, methodology W3, DA M3, fact check item 11 (recomputed MAE of 2·Acc−1: 0.0117/0.0119; no macro, stated qualitatively); 2026-10-27 review §8 |
| 9 | "the controlled instrument supplies that ground truth" (§1); "true retention" (various) | "supplies judge-coded retention"; "judge-coded retention" throughout; judges named (gpt-oss-120b, Gemma-3-27B); "we keep the probes on which they agree (almost all)" | EIC W4, methodology W7, root R8 (agreement ≈ 99 %, κ ≈ 0.97–0.98; no macro, stated qualitatively) |
| 10 | "LoCoMo's unanswerable category rewards forgetting" (abstract, §5 heading) | "scoring LoCoMo's unanswerable items by accuracy, under an open-question protocol, rewards systems that remember less"; §5: "our result concerns the open-question protocol, not the original score" | Domain W6 |
| 11 | "It did not (change in Kendall τ ...)" (§5) | "The prediction was not supported ... intervals that include zero"; exploratory reading kept and labelled | Fact check item 7 |
| 12 | "forcing an answer raises accuracy most for the systems that abstain most ... The prior thus enters each system's score in proportion to its willingness to guess" (§5) | same, plus "Forcing an answer reduces abstention without removing it and can change answers already given, so the protocol contrast is not an exact count of forfeited points" | Fact check items 4–5 (`protocol_analysis.txt` H5; per-system forced-protocol abstention has no macro, stated qualitatively) |
| 13 | "A controlled study with 504 counter-schema minimal pairs, replicated with two model families" (abstract); "filtered by pre-registered gates on four model families" (§1) | "\nFinal{} same-slot minimal pairs, replicated on \nSfour{} pairs with two model families"; "filtered by pre-registered gates on four model families, with a two-family replication on \nSfour{} pairs"; §6 says the V1 criterion is under the main reader and "also measured on three further families" | EIC W5, root R2 |
| 14 | §6 did not state the selected population | "The gates define the population: facts the tested models understand and repeat when first told; the study asks what survives memory processing after comprehension, not how a model treats facts it corrects on the spot"; limitations: second family is not held out | Root R2, methodology W4, domain W4, EIC W3, DA M4 |
| 15 | "For memory designers, the controlled study locates the loss: whole-memory rewrites drop most items ..., local updates and append-only stores keep them, and a prior-aware write policy (Nemori's predict-calibrate) kept all items in our setting" (§7) | "This does not rank architectures: the systems differ in storage budget, retrieval depth and trigger frequency, and Nemori kept every item, so its prior-aware write step was never exercised" | Perspective W1–W2; root §4 |
| 16 | Items described without a recognition/application scope | "the probe tests recognition of the stated value, not its application"; limitations: "support no claim about continual learning" | Perspective W3, EIC W3, root R7 |
| 17 | "the 150-item human validation of the judges and the 100-item human review of the new items are pending" (Limitations) | "the 150-item sample archived for human validation comes from an earlier pipeline and does not validate the current judges or items, and no human results are reported"; Appendix A "Pending checks" | 2026-10-27 review finding 1; methodology W7; STATUS |
| 18 | "Items deliberately state false general facts as local rules" (Ethics) | "state unusual local rules, preferences and value changes of a fictional workplace, and a few contradict a general regularity; they are stipulated facts of that setting" | Domain W8; 2026-10-27 review (C/I are congruence labels, not truth labels) |
| 19 | "The pre-registered Holm correction ... was not operationalised ...; all three effects are far from their thresholds" (Appendix A) | "the intervals reported for the controlled study are therefore unadjusted individual intervals. The three main effects ... are far from their thresholds except the equivalence test for the neutral rewrite, which is inconclusive"; Fig. 2 caption "(unadjusted)"; limitations "unadjusted for multiplicity" | Methodology W5, 2026-10-27 review §10 |
| 20 | "the prior" used without definition; "counter-schema", "schema-congruent" | "*prior* means the reader's answer distribution when no evidence is delivered, measured under the evaluation prompt and decoding; it mixes pretraining, post-training and prompting, which we do not separate"; "prior-congruent / prior-incongruent", "counter-prior" throughout | 2026-10-27 review ("elicited default", not pretraining prior); domain W2; Steinhardt consistency rule in the skill |
| 21 | Compaction-trigger paragraph without scope | "stress results for those prompts, not product evaluations"; Appendix G notes the QA1 Codex pair whose interval includes zero and the small QA2 gain | Fact check item 14; FINDINGS §14.2/§14.5; perspective W1 |
| 22 | "the agent" for the answering model in §6 and captions | "the reader" (one model plays the reader throughout) | Consistent terminology (skill) |

## (d) Gaps writing cannot close

Each item names what the reviews asked for, why it is not in the repository, and how the draft now scopes around it.

1. **Order-balanced belief probes** (root R1, EIC W2, methodology W1, domain W2, DA M1). The re-probe is registered
   (`framework_study/ORDER_CHECK_DESIGN.md`) but has not been run. The draft states the fixed option order next to the
   design, labels every answer-level quantity provisional in magnitude, and keeps the stored-memory results (retention,
   rewriting) as the part that does not depend on it (§6, Limitations, Appendix A).
2. **Prior measured at T=1 with a best-guess prompt versus scoring at T=0 with the memory prompt** in the controlled
   study (2026-10-27 finding 2). No scoring-matched baseline for the minimal pairs exists. Stated in Limitations and
   Appendix K; the paper's own lesson from §4 is applied to its controlled study.
3. **Update mechanism** (root R5, methodology W6, domain W3, DA M5). Coding old and new statements separately in the
   delivered context has not been done. The result is reported as an answer asymmetry only; Appendix I states the
   needed analysis.
4. **Delivered-context coding for retrieval systems** (2026-10-27 finding 8, root R3). Only stored memory is coded. The
   draft says retention bounds delivery from above for Mem0 and Nemori and that the calibration target is stored
   retention; Appendix E says the retrieval-system override rate "does not measure delivery directly".
5. **Fixed-correction baseline (2·Acc−1) and interior-regime calibration** (root R3, methodology W3, DA M3, fact check
   11). The recomputed MAEs exist only in the review files, not in `numbers.tex`, so the draft states qualitatively
   that the fixed correction "performs about as well" and that many cells sit at floor or ceiling.
6. **Judge validation** (EIC W4, methodology W7, root R8). Agreement rates, per-stratum breakdowns and each-judge
   sensitivity have no macros and no human validation exists. The draft names the judges, says agreement is high and
   disagreements are excluded, calls the target "judge-coded retention", and lists human validation as pending.
7. **Forced-protocol residual abstention per system** (fact check 4). No macro. Stated qualitatively in §4, §5 and
   Limitations.
8. **Item-level or crossed-cluster inference** (2026-10-27 §10, methodology W5). Not computed. Limitations and
   Appendix C say inference resamples users and is conditional on the \nSfour{} items, which recur across users.
9. **Multiplicity adjustment for the controlled study** (methodology W5). Not computed. Intervals labelled unadjusted.
10. **Held-out family or held-out templates; blinded two-family semantic audit of the items** (root R2/R7,
    methodology W4). Not run. The draft calls the data a controlled instrument, states the selected population, and
    says the second family is not held out.
11. **Resource-matched architecture comparison and a Nemori ablation** (perspective W2). Not run. The design
    recommendation is qualified accordingly.
12. **Application-layer probes** (perspective W3). Only 7 of 58 preference items carry an executable probe and the
    probe code does not use them. The draft scopes the probes as recognition tests.
13. **Category-5 result under the original two-option LoCoMo harness** (domain W6). Not run. Scoped to the
    open-question protocol.
14. **Oracle fidelity transport** (A1). Not testable with the saved data. Stated as an assumption with its diagnostic.
15. **Datasheet corrections** (methodology W8, domain W8, perspective W4: contradictory provenance sentence; "false"
    wording; licence). The datasheet lives in `framework_study/stimuli/`, outside the folder this session may edit.
    The paper's §6 and Ethics statement use the corrected wording; the datasheet itself still needs the fix.
16. **Direct comparison table of estimands with MemGym, 100-LongBench, PFaithBench** (domain W7). Done in prose in
    §2; a table would not fit the page budget.

## (e) References added, corrected or removed

Rule followed: no BibTeX written from memory; every entry re-fetched from a primary page on 2026-11-07.

**Added.** `zhang2026pfaith`: "Rethinking Faithfulness in LLMs: A Pairwise Context-Sensitive Perspective", Zhang,
Peng, Sun, Yao, Jiang, Han, arXiv:2610.07894 (v1, 6 Oct 2026). Verified on the arXiv abstract page
(https://arxiv.org/abs/2610.07894): title, authors, date, and that the abstract describes PFaithBench with supporting
versus non-supporting contexts. Cited in §2 for exactly that design.

**Corrected.** `longbench100`: changed from an arXiv `@article` to the published `@inproceedings` record, Findings of
the Association for Computational Linguistics: ACL 2025, pages 17560–17576, DOI 10.18653/v1/2025.findings-acl.903,
first author "Yang, Van" (the draft had "Yang, Wang"). Verified on https://aclanthology.org/2025.findings-acl.903/ (the
page's BibTeX was used).

**Removed.** None. `locomoplus2026` is in `refs.bib` but cited nowhere; it was already uncited in the original draft
and was left in place (BibTeX ignores it).

**Verified unchanged (source checked on 2026-11-07).** arXiv abstract pages: `chen2025halumem` (2511.03506),
`yuan2026diagnosing` (2603.02473), `shu2026remem` (2602.13530), `packer2023memgpt` (2310.08560), `chhikara2025mem0`
(2504.19413), `rasmussen2025zep` (2501.13956), `xu2025amem` (2502.12110), `nemori2025` (2508.03341v1; the v1 title is
as cited and the note about later retitling is kept), `personamemv2` (2512.06688), `groundtruthfirst2026` (2607.21962),
`memgym2026` (2605.20833), `longmemevalvtwo2026` (2605.12493), `recon2026` (2607.16716), `locomoplus2026`
(2602.10715), `acm2026` (2607.21503), `feng2026knowit` (2607.29433), `sun2026mirage` (2608.04570),
`wu2024clasheval` (2404.10198), `liu2026agentabstain` (2607.10059), `luo2026agentic` (2606.28733);
`wu2025longmemeval` (2410.10813, comments "ICLR 2025"), `zhao2025prefeval` (2502.09597, "Accepted at ICLR 2025 as
oral"), `ming2025faitheval` (2410.03727, "conference version ... ICLR 2025"), `xie2024adaptive` (2305.13300, "ICLR
2024 (Spotlight)"). `hu2025memoryagentbench`: arXiv 2507.05257 plus the ICLR 2026 poster page
https://iclr.cc/virtual/2026/poster/10010781 for the venue. ACL Anthology: `maharana2024locomo` (2024.acl-long.747),
`kaushik2018much` (D18-1546), `poliak2018hypothesis` (S18-2023), `gururangan2018annotation` (N18-2017),
`longpre2021entity` (2021.emnlp-main.565). Crossref: `griffiths2007language` (10.1080/15326900701326576),
`kirby2007innateness` (10.1073/pnas.0608222104), `youden1950index`
(10.1002/1097-0142(1950)3:1<32::AID-CNCR2820030106>3.0.CO;2-3). The two monographs `lord1968statistical` and
`bartlett1932remembering` were checked by web search for a publisher or library record (see the end of this section).

**Claims attributed to cited papers** were kept as in the original draft, whose bib header records a full-text check on
2026-10-11; the only new attribution (PFaithBench pairs supporting and non-supporting contexts for the same question)
was checked against the arXiv abstract.

Monograph check result: see "Addendum" at the end of this file.

## (f) Page counts and compile status

- Compiler: `tectonic --keep-logs main.tex` in `paper_v2_rev/mlpw/`, about 5 s.
- Final log: 0 overfull boxes, 0 undefined references, 0 undefined citations, 0 errors (only the usual underfull
  `\hbox` warnings from the bibliography and the engine's note about `lineno.sty` encoding, both present in the
  original).
- **Body: 8 pages** (pages 1–8; the Limitations heading is the first line of page 9). **Total: 14 pages** (Limitations
  and Ethics on page 9, References on pages 9–10, Appendix A–K on pages 11–14). The original compiled to 12 pages with
  an 8-page body; the two extra pages are appendix material (the moved table, figure and five new short sections).
- `main.pdf` in this folder is the compiled output of the final sources.

## (g) Self-assessment: what is still weak for an ACL reviewer

1. **The distinctive mechanism result is provisional.** Every answer-level number in §6 (belief gaps, the update
   asymmetry, the PCS calibration) carries the fixed-option-order confound and the T=1/T=0 mismatch. The draft says so
   plainly, but a reviewer may still ask why the registered re-probe was not run before submission. Until it runs, the
   paper's strongest sentences are about the audit and the stored-memory results, not about where the prior enters.
2. **Novelty is a combination, not a new estimator.** §2 now says which components are inherited and compares the
   estimands with MemGym, 100-LongBench and PFaithBench, but the paper does not demonstrate a decision that PCME gets
   right and "raw accuracy plus a no-memory baseline plus a resistant subset" gets wrong on a held-out setting (EIC W1).
   No such experiment exists.
3. **Calibration evidence is weak by construction.** The balanced design makes 2·Acc−1 nearly as good as PCS; the
   draft admits this, so Figure 3 (now in the appendix) no longer carries much weight. The claim that PCS recovers
   delivery on heterogeneous benchmarks rests on the property tests in §4, which are on rule-built systems only.
4. **Judge validation.** Two LLM judges with high agreement, no human check, and the numbers for agreement are only
   described qualitatively because no macro exists. A reviewer can reasonably ask for the agreement table.
5. **Several quantities are stated qualitatively** for lack of macros (fixed-correction MAE, judge agreement,
   per-system forced-protocol abstention, the QA2 trigger gain). They are honest but less convincing than numbers;
   adding them requires extending `make_numbers.py`, which this revision could not do.
6. **The audit's "memory-poor" argument** depends on the harness compacting after every chunk; the trigger check shows
   the near-empty memories are partly an artefact. The inflation and abstention effects survive, but a reviewer focused
   on ecological validity may discount the product-named rows anyway.
7. **Page budget.** The body is exactly 8 pages. Any camera-ready addition (a judge-agreement table, the order-check
   results) will require further cuts; the assumptions table, the calibration figure and the trigger detail are already
   in the appendix.
8. **Datasheet inconsistencies** flagged by the reviews are outside this folder and remain in the repository.

## Addendum: monograph verification (2026-11-07)

- `lord1968statistical`: Lord, F. M. and Novick, M. R., *Statistical Theories of Mental Test Scores*, Addison-Wesley,
  Reading, MA, 1968. Confirmed by the ETS publications record
  (https://www.ets.org/research/policy_research_reports/publications/book/1968/awej.html) and the Psychometrika book
  review record on Cambridge Core.
- `bartlett1932remembering`: Bartlett, F. C., *Remembering: A Study in Experimental and Social Psychology*, Cambridge
  University Press, 1932. Confirmed by the Wellcome Collection catalogue record of the 1932 printing
  (https://wellcomecollection.org/works/myw7seaw) and library records of the later Cambridge reprints.

## Generated files: integrity check

`numbers.tex`, `fig_abstention.tex`, `fig_pcs.tex`, `fig_readtime.tex`, `make_numbers.py`, `make_tables.py`,
`make_figures.py`, `acl.sty`, `acl_natbib.bst` and `main.tex` are byte-identical to `paper_v2/`. `tab_protocols.tex`,
`tab_state.tex` and `tab_step4.tex` differ only in caption text (verified by diff; the tabular bodies are identical).
