# REVISION_NOTES — paper_v2_rev/supervisor

Revision of the ACL 2027 draft "Guessing Is Not Remembering: Prior-Controlled Evaluation of Agent Memory" using the
Supervisor-Skills chain (tech-paper-template → intro-drafter → paper-writer → paper-polish → pre-submission-reviewer).
Session date: 2026-11-07. Unattended run; every decision and its reason is recorded here.

Inputs read before editing: `STATUS.md`; `PLAN.md` (rigor-standards section); every file in this folder; `method/METHOD.md`;
`framework_study/FINDINGS_AND_DIRECTION.md` §0–4 and §12–19; `docs/reviews/2026-10-27/project_dataset_review.md`;
`docs/reviews/2026-11-06/{project_dataset_review,methodology_report,domain_report,da_report,eic_report,perspective_report}.md`;
`docs/reviews/2026-11-07/{project_overview_fact_check,project_overview_revised}.md`.

Hard constraints honoured: no numeric value typed into prose (every result number is a macro from `numbers.tex` or a
cell of `tab_*.tex` / `fig_*.tex`); no numeric value edited in those files; `make_*.py` not re-run; no model calls; no new
experiments; no human work; no git write; nothing outside this folder modified. The web was used only to verify references.

---

## (a) Methodology followed

### Step 1 — `tech-paper-template` (invoked first, before any edit)

Baseline compile of the untouched copy: `tectonic --keep-logs main.tex` succeeds, 12 pages total, 0 overfull boxes,
no undefined references or citations. Body (up to the Limitations heading) measured below in (f).

#### 1. Paper-type positioning
- Type: **New Problem/Setting paper** (an evaluation-method paper; the Goal carries the narrative and the Key Idea
  justifies feasibility). It is not a benchmark paper: the 504 pairs are a controlled diagnostic instrument used to
  validate the procedure, not a benchmark contribution (every review agrees on this; `benchmark-paper-template` is
  therefore not the right template and was not used).
- Rationale: the community has not studied, on the benchmarks actually in use, how much of a memory score the reader's
  prior supplies, under what assumptions that share can be removed, and at which stage of the memory lifecycle the prior
  enters; the contribution is that framing plus the procedure that realises it, not a new memory method on an existing
  problem.

#### 2. Thinking template

| Stage | Content |
|---|---|
| Research background | Long-running LLM agents keep a memory of past interactions (MemGPT, Mem0, Zep, A-MEM, Nemori) and are compared on LoCoMo, LongMemEval, MemoryAgentBench and PrefEval, which feed a long history and ask questions about it. A correct answer is read as evidence that the memory wrote, kept and retrieved the fact. Those scores drive memory-system selection and design, so what they measure matters. |
| Limitation 1 | Raw accuracy with a fixed reader cannot distinguish a remembered answer from one the reader produces from its prior after a write, update or retrieval failure; nobody has measured how large that share is on the benchmarks in use (question-only baselines exist for RC/NLI; newer memory benchmarks avoid the prior by construction instead of measuring it). |
| Limitation 2 | Where a no-memory baseline is subtracted (MemGym, 100-LongBench), it is not checked that the baseline matches the scoring prompt and protocol, and abstention, which differs by system and by the context the system delivers, is not controlled; unanswerable items are averaged into the memory score. |
| Limitation 3 | Stage-wise error analyses attribute wrong answers to extraction, updating or retrieval, but never see a stage failure that a correct guess rescues; whether memory systems write or keep facts differently depending on their fit with the prior, or whether the reader fills gaps at reading time, has not been tested with the item held fixed. |
| Our Goal (load-bearing) | Separate, in any final-answer memory benchmark, the correct answers that carry evidence of memory from those the reader could have produced from its prior, under stated assumptions each paired with a diagnostic, and determine with same-slot minimal pairs whether the prior enters when memory is written or when it is read. |
| Key Idea (feasibility) | A two-state model, E[Y] = D·p + (1−D)·h, in which the prior's share is estimable from the reader's closed-book behaviour under the exact evaluation prompt; items the reader never answers closed-book give a score (CPA) that needs only one assumption, and judge-coded memory states on same-slot pairs give a reference against which the correction can be calibrated. |
| Challenge 1 | The guess rate that enters a score depends on the prompt, decoding and the reader's willingness to answer: an instruction to guess is not obeyed when the memory block is empty, so a separately worded closed-book baseline over-subtracts (the pre-registered floor test failed in v1.0). |
| Challenge 2 | With a shared reader the prior's share still differs by system, because how often the reader abstains depends on the context each system delivers; raw-accuracy differences among memory-poor systems can be abstention differences, and a guess-corrected score is only identified when abstaining is removed. |
| Challenge 3 | On existing benchmarks resistant and answerable items differ in many ways besides guessability, and the memory's actual state is unobserved, so the correction cannot be validated and the prior's entry point cannot be located from benchmark scores alone. |
| Methodology topic sentence | PCME is a four-step procedure: estimate the reader's guess rate with the evaluation prompt itself, standardise the answer protocol on saved contexts, score with CPA, PCS and discrimination, and probe the counter-prior regime with same-slot minimal pairs whose memory state is coded independently of the answer. |
| Module A (Challenge 1) | Protocol-matched prior estimation and a conservative prior-resistant stratum, validated by pre-registered property tests on rule-built reference systems (floor, leakage, solvability, context-neutral guessing). |
| Module B (Challenge 2) | Protocol standardisation on saved contexts (native vs forced), CPA as the primary score (needs only A4), PCS and MA under the forced protocol with abstention diagnostics, and discrimination J for unanswerable items. |
| Module C (Challenge 3) | Same-slot congruent/incongruent minimal pairs with judge-coded memory states, run through nine memory configurations under two backbone families; retention gap, rewriting gap and belief gap; calibration of PCS against coded retention; state-by-answer cross-tabulation. |
| Contribution 1 | A closed-book audit of four agent-memory benchmarks with two reader models (§5, Table 2). |
| Contribution 2 | PCME: estimands, their identifying assumptions, diagnostics and pre-registered property tests, including the two that failed and what changed (§3–4). |
| Contribution 3 | A re-scoring of twelve systems under two protocols: abstention confounds raw accuracy among memory-poor systems, protocol standardisation alone does not recover memory rankings, and LoCoMo's unanswerable category, scored as open questions, rewards forgetting (§5, Table 3). |
| Contribution 4 | A controlled instrument (504 pairs, 432 in the cross-family study) with judge-coded memory states that calibrates the correction and locates the prior's main route into the score at the reading side in the tested regime (§6, Tables 4–5). |

#### 3. Self-consistency checks (skeleton vs. the current draft)
- Check 1 Limitations → Goal: **pass with inconsistencies in the draft.** The draft's intro promises "a scoring
  procedure that removes [the prior] under explicit, testable assumptions"; the evidence supports *separating* and
  *bounding* it, not removing it exactly (PCS is an affine transform of forced accuracy on a shared item set).
- Check 2 Goal → Challenges: **pass.** All three challenges arise from realising the goal (C1 from the failed floor test,
  C2 from the abstention data, C3 from the observational nature of the resistant/answerable split).
- Check 3 Challenges → Modules: **pass (one-to-one), but Module C in the draft claims more than it delivers** (list below).
- Check 4 Modules → Contributions: **pass in structure; wording of Contributions 2 and 4 overclaims** ("ground truth",
  "mechanism", "needs only one assumption" without saying what CPA then measures).

#### Inconsistencies found by the audit (all to be fixed by writing; each is cross-referenced to the review that raised it)
1. abstract.tex: "A controlled study with 504 ... minimal pairs, replicated with two model families" — the cross-family
   study uses 432 pairs (eic W5; fact-check 13). CRITICAL (number/scope).
2. abstract.tex, fig_readtime caption, controlled.tex (i): "memories delete prior-congruent and prior-incongruent facts
   alike" / "what is deleted does not depend on congruence" stated universally, but the registered equivalence test passes
   3/4 Qwen rewrite systems, neutral rewrite is inconclusive, and LlamaIndex under Llama has a positive retention gap with
   an interval excluding zero (`\liDrLlama`) (methodology W5; domain W5; DA M4; fact-check 12). CRITICAL.
3. controlled.tex (iii) and abstract: "the prior re-enters at read time / the agent then fills the gaps from its prior"
   presented as settled, while every belief probe lists the congruent option first and the registered order check has not
   been run (methodology W1; domain W2; DA M1; eic W2; fact-check 14). CRITICAL: mark provisional, disclose the ordering.
4. controlled.tex updates: "stale memory and prior jointly override the change" — the binary endpoint cannot separate
   stale evidence from guessing after total loss (methodology W6; domain W3; DA M5; 10-27 review §5). CRITICAL.
5. formulation.tex: ORS "removes reader difficulty and estimates the mean delivery rate"; the full-set oracle ratio
   "identifies the delivery rate" — both are reader-success-weighted quantities (methodology W2; domain W1; DA M2;
   fact-check 10). CRITICAL.
6. procedure.tex: "Low CPA for a real system therefore reflects memory, not item difficulty" — the oracle establishes
   solvability, not attribution of every residual failure (10-27 review §9; domain W1). MAJOR.
7. procedure.tex / controlled.tex calibration: "direct evidence that the correction recovers what the memory kept and
   delivered" — the target is judge-coded *stored* retention, three systems retrieve from a store, and a fixed
   correction 2·Acc−1 calibrates about as well in this balanced binary design (methodology W3; DA M3; fact-check 11).
   MAJOR: scope to "calibration on this balanced binary instrument"; no macro exists for the fixed-correction MAE, so it
   is stated qualitatively.
8. intro.tex: "the controlled instrument supplies that ground truth" — it supplies judge-coded memory states (eic W4;
   methodology W7). MAJOR.
9. related.tex: "our guess-corrected score generalises formula scoring to item-specific guess rates" contradicts
   formulation.tex's own statement that item-level rates do not change PCS (domain W7; eic W1, W5). MAJOR.
10. abstract.tex: "LoCoMo's unanswerable category rewards forgetting" without the protocol scope (category 5 posed as
    open questions, LongMemEval abstention judge) (domain W6). MAJOR.
11. limitations.tex: "the 150-item human validation of the judges ... pending" — that sample belongs to the earlier
    pipeline and cannot validate the current judges (STATUS.md; 10-27 review §1; eic W4). MAJOR.
12. controlled.tex / discussion.tex: "The prior's main route into the score is therefore the reader, not the writer" is
    generalised beyond the selected population (items passed strong-prior and immediate-comprehension gates) and the
    stress compaction schedule (methodology W4; domain W4; DA M4). MAJOR: state the conditional population.
13. discussion.tex: design recommendation treats whole-memory rewrite vs append-only as a quality ordering although
    storage budgets differ and Nemori's prior-aware step did not filter anything (perspective W2). MINOR.
14. controlled.tex "Items": "measured on four families" implies four-family replication; it is Qwen-based acceptance
    with additional family measurements (eic W5). MINOR.
15. Judge identities and agreement are not reported in the paper (eic W4; methodology W7). No macro exists for the
    agreement rate, so it is stated qualitatively with the judge families named from the research record. MINOR.
16. intro.tex: "The prior also settles conflicts: ... an agent whose memory lost the update falls back to the old,
    expected value" — same identification problem as item 4. MAJOR.
17. related.tex: the contrast with MemGym and 100-LongBench understates them ("a filter"); 100-LongBench is a Findings
    of ACL 2025 paper (domain W7). MINOR.

#### 4. Severity summary
- 5 CRITICAL, 8 MAJOR, 4 MINOR (as listed). All are claim-scope or wording problems that writing can fix; none requires
  a new experiment to keep the paper's contribution intact, but several leave gaps that only new runs can close (recorded
  in section (d)).
- Top three fixes first: (2) scope the deletion claim and report the exception; (3) mark the read-time attribution
  provisional and disclose option ordering; (5)+(7) correct the estimands and the calibration claim.

#### 5. Methodology outline derived from the challenges (skeleton for §3–4 and §6)
- §3 What a memory score measures: setting; two-state model (delivery rate D, reader success p, no-evidence success h);
  the guess rate g; estimands CPA, MA/PCS, prior inflation, 2×2, J; assumptions table.
- §4 PCME procedure and validation: four steps; property tests (floor and its failure; leakage; solvability; A2;
  calibration).
- §5 Audit and re-scoring (Module A+B applied): guessability table; abstention confound; protocol standardisation;
  unanswerable items; compaction-trigger robustness.
- §6 Controlled probes (Module C): items and gates; design and judge coding; results (retention gap with exception;
  rewriting gap; belief gap, provisional on ordering); weak compactor; updates as directional asymmetry; calibration on
  the balanced instrument; failed neutral control.

Next skill: `intro-drafter`.

### Step 2 — `intro-drafter` (invoked after the skeleton; rewrote `sec/intro.tex` in full)
- Positioning carried over: New Problem/Setting, so the goal paragraph is load-bearing and states the three hard
  constraints (final answers only; reader- and protocol-specific prior; every assumption paired with a diagnostic).
- Six-paragraph flow realised as six prose paragraphs with no labels: background with the running example (the Aider
  compaction prompt that kept `\aiderRet` of facts yet answered `\aiderCongAcc` of congruent questions, and the real
  LoCoMo category-3 item whose gold answer is "psychology", verified in
  `benchmark_audit/results/rescore_locomo_neutral_roll.jsonl`); three limitations; goal; three challenges; solution
  overview with one module per challenge and forward references; four contributions each mapped to a section.
- Running example loop: the Aider example reappears in the solution overview ("what the reader answers once an item is
  gone") and in Contribution 4; the "Normandy is in France" illustration of the old draft was dropped because it is not
  drawn from any project data.
- Citation style decision: the skill's numeric `[n]` convention conflicts with the ACL template (natbib author–year), so
  `\citep`/`\citet` keys from `refs.bib` were used; no reference was added in this step and none was cited from memory.
- Claim-scope changes made here (details in section (c)): "removes [the prior]" → "separate ... under stated and
  testable assumptions", with an explicit sentence that PCS is an affine transformation of forced accuracy on a fixed
  item set (eic W1; fact-check 10); the deletion claim in Contribution 4 now says "at most small congruence effects,
  with one exception we report" (methodology W5); the read-time claim is "subject to a pending check on answer-option
  order" (methodology W1, eic W2); the 432-pair cross-family subset is distinguished from the 504-pair collection
  (eic W5); "supplies that ground truth" → judge-coded memory states; the update "falls back to the old, expected
  value" sentence was removed from the intro (identification problem, DA M5).
- Length: the six-paragraph intro is longer than the old one (the old draft already ran past 8 body pages: the
  Limitations heading sat on page 9 of the baseline compile), so the body budget is recovered in later passes by
  compressing related work, procedure and audit rather than by cutting the argument chain.

### Step 3 — `paper-writer` (invoked after the intro; rewrote formulation, controlled study, discussion, and revised every other section under its evidence discipline)
- Scope/paradigm: STEM, full multi-section revision in Final mode (submission-ready). Evidence base: L1 project materials
  only (results macros in `numbers.tex`, generated tables/figures, `METHOD.md`, FINDINGS §12–19, the review reports);
  no claim was written from model memory. Literature pool: the verified entries already in `refs.bib`, plus two
  references checked on the web during this pass (section (e)).
- Sections rewritten from the project's own materials:
  - `sec/formulation.tex`: two-state model now descriptive with context-dependent reader success $p_{si}$; CPA defined
    as memory-dependent answering (delivery weighted by reader success); the oracle ratio given its correct
    reader-success-weighted estimand and transport assumption; PCS stated as an affine transformation of forced
    accuracy that cannot reorder systems, with negative estimates flagged as diagnostic; the prior-inflation bullet
    dropped (unused elsewhere); the assumptions table moved to Appendix with the A1–A5 list kept inline.
  - `sec/controlled.tex`: judges named (gpt-oss-120b, Gemma-3-27B); C-first option order disclosed and the belief-gap
    results marked provisional; the deletion claim scoped (3/4 equivalence passes, neutral rewrite inconclusive,
    LlamaIndex/Llama exception with `\liDrLlama`, floor cells uninformative); the "reader not writer" conclusion
    restricted to the gated population and harness; updates reported as a directional answer asymmetry (full
    paragraph moved to Appendix with a one-sentence pointer); calibration scoped as a balanced-binary scale check with
    the fixed-correction caveat stated qualitatively (no macro exists); the failed neutral control, the weak-compactor
    check and the model-specificity of priors moved to Appendix F with pointers.
  - `sec/discussion.tex`: six practices kept but shortened; design implications scoped (Nemori kept everything by
    appending, not through its prior-aware step; systems differ in storage budget; not a matched-cost verdict).
  - `sec/related.tex`: MemGym and 100-LongBench described as estimands rather than filters; PFaithBench added at
    citation level; the "item-specific generalisation of formula scoring" sentence replaced by the affine-transform
    statement; 100-LongBench cited as Findings of ACL 2025.
  - `sec/procedure.tex`: solvability no longer "reflects memory, not item difficulty"; forcing "reduces abstention
    without removing it"; calibration paragraph attributed to the earlier run of the controlled design and scoped.
  - `sec/audit.tex`: eleven systems on QA1 stated; protocol gain described as a protocol effect, not an exact count of
    rescued abstentions; the negative-PCS diagnostic failure mentioned qualitatively; H2 reported as "not supported,
    intervals include zero"; the open-question protocol scope attached to the unanswerable-category result; the
    compaction-trigger check moved to Appendix with a pointer; Figure "abstention" moved to Appendix F.
  - `sec/abstract.tex`: rewritten last; 504 vs 432 distinguished; deletion claim "with one exception"; unanswerable
    result scoped to the open-question protocol; the eval-prompt guess rates (`\gEvalLocomoPct`, `\gEvalQaOnePct`)
    replace the best-guess-prompt values, consistent with the procedure's lesson.
  - `sec/limitations.tex`: stale 150-item human-validation sentence replaced; new limitations on option order and
    decoding mismatch, the gated population, judge validation, the affine nature of PCS, resource mismatch, and
    recognition-vs-use.
  - `sec/appendix.tex`: Holm deviation now says the intervals are unadjusted; judges named in the state-by-answer
    table text; new Appendix sections for the assumptions table, the compaction-trigger check, and the additional
    controlled-study results (calibration figure, updates, weak compactor, failed control, model-specific priors).
- Page budget: the first full rewrite ran to 10 body pages; the body was then brought back to 8 pages by shortening
  prose and moving secondary material (Figure "abstention", the calibration figure, the updates paragraph, the
  weak-compactor check, the failed neutral control, the trigger robustness check, the assumptions table) to the
  appendix. The main body cites every number it needs, so it stands without the appendix.
- Verification: an independent fresh-context citation check of every `refs.bib` entry was launched (rung 1 of the
  skill's ladder); its outcome is recorded in section (e).

### Step 4 — `paper-polish` (invoked after the paper-writer pass; every section polished in place, including the
abstract, limitations, ethics statement and appendix)
- Mode: light touch, edits made directly in the `.tex` files so the diff against `../paper_v2/` is the change record.
  Pure language edits (grammar, punctuation, reflowing over-long source lines, replacing "Exploratorily", fixing
  "a share ... are", adding the missing comma between adjacent math items, naming the benchmarks for the two
  abstention shares in the floor paragraph) were made freely. AI-tone scan: none of the guardrail signals (grandiose
  framing, -ing tails, marketing adjectives, high-frequency AI words, forced triads) were present after the writer
  pass; inflated-claim wordlist hits: none ("first", "best", "proves" do not occur).
- Edits that could touch scientific meaning, made and flagged here rather than silently:
  1. `sec/controlled.tex`, updates sentence. Old: "Knowledge updates show the same reading-side pattern as a
     directional answer asymmetry". New: "Knowledge updates show a directional answer asymmetry consistent with this
     pattern". Reason: the old wording asserted the same mechanism; the design cannot identify it (DA M5). Weakens.
  2. `sec/related.tex`, last sentence of the first paragraph. Old: "scored as open questions, its accuracy is inversely
     related to how much a system remembers". New: "we show what its accuracy rewards". Reason: page budget; the
     result and its protocol scope remain in §5. No change in the claim where it is made.
  3. `sec/audit.tex`, re-scoring paragraph. Old: "so a low CPA can reflect a failure to write, keep or retrieve the
     fact". New: "so a low CPA can also reflect a retrieval failure". Reason: shorter; write and keep failures apply to
     every system and are already implied by the delivery-rate definition in §3. No change in substance.
  4. `sec/discussion.tex`, final sentence: "only there is a ... failure visible" → "they are the only items on which a
     write, update or retrieval failure is visible". Clarity only.
- Calibration check (verbs vs. evidence): "shows", "replicate", "place ... at the reading side" are kept only where a
  pre-registered test or an interval supports them and the scope ("within the tested regime", "for these items and
  systems", "subject to a pending check on answer-option order") is stated in the same sentence; "suggest",
  "consistent with", "is open", "remain untested" are used for exploratory readings and the untested regimes.
- Fairness to prior work: MemGym, 100-LongBench, Ground Truth First and PFaithBench are described by what they do
  (estimands, controls), not as mere filters; the paper claims "neither the principle nor the no-memory control".
- Section conventions: abstract written last as a self-contained miniature with no citations; results sentences
  state the observation before the interpretation; the discussion hedges design implications.
- Page budget after polishing: body ends on page 8 (verified by compile), Limitations opens page 9.

### Step 5 — `pre-submission-reviewer` (invoked last, on the compiled paper; full five-dimension audit)

Paradigm: STEM / NLP evaluation paper. Venue fit: ACL 2027 (ARR) long paper, special theme on homogenization and
knowledge collapse; the topic (prior contamination of agent-memory scores) fits the main track and the theme.
Retrieval-grounded novelty and citation-completeness checks were not re-run here: the brief restricts web use to
reference verification, so positioning rests on the 2026-11-06 reviews' primary-source checks (which found PFaithBench
as the one substantive missing work; it is now cited) and on the independent citation verification in section (e).

#### Summary (before fixes)
- CRITICAL: 0
- MAJOR: 3
- MINOR: 8
- Top three fixes first: abstract scope of the "at least once in seven draws" number; "four" audited benchmarks vs.
  three in Table 1; a result number typed in prose without a macro.

#### Dimension 1: Macro logic
| # | Finding (quoted) | Severity | Fix |
|---|---|---|---|
| 1 | Intro: "an audit of four agent-memory benchmarks with two reader models" while Table 1 and §5 report LongMemEval, LoCoMo and MemoryAgentBench only (PrefEval has no closed-book analogue and is not described in the body) | MAJOR | Fixed: "three agent-memory benchmarks". |
| 2 | Abstract: "\gEvalQaOnePct{} of MemoryAgentBench retrieval items ... and up to \everQaOne{} of the latter" — QA1's share is given, but "retrieval items" also covers QA2, whose share is higher (`\everQaTwo`) | MAJOR | Fixed: "MemoryAgentBench RULER-QA1 items ... and \everQaOne{} of the latter". |
| 3 | §6: "Spearman $\rho\geq0.97$ in both families" was typed in prose (inherited from the old draft) with no macro in `numbers.tex` | MAJOR (project number rule) | Fixed: "a near-perfect rank correlation in both families"; the per-family values are in the research record (FINDINGS §16.1). |
| 4 | Introduction chain (background, three limitations, goal, obstacles with one module each, four contributions mapped to §3–§6) | pass | — |
| 5 | Running example (Aider compaction prompt: retention `\aiderRet`, congruent accuracy `\aiderCongAcc`) recurs in §1 and §6 (Table 3, hidden-share sentence) | pass | — |
| 6 | No separate Conclusion section; §7 "Recommendations and implications" closes the body | MINOR | Left: no page budget; the section states what the data support and what they do not. |

#### Dimension 2: Writing details
| # | Finding | Severity | Fix |
|---|---|---|---|
| 1 | §6 "Results" paragraph ran to about 45 column lines | MINOR | Fixed: split at "Together, (i)–(iii)". |
| 2 | "Items", "Design" and the Limitations paragraph exceed the 10-line guide (two-column ACL layout) | MINOR | Left: splitting costs lines the 8-page body does not have; each has one topic sentence. |
| 3 | Abstract covers problem, method and results; no citations; every acronym is expanded in the body | pass | — |

#### Dimension 3: English grammar
| # | Finding | Severity (rule) | Fix |
|---|---|---|---|
| 1 | Related work: "\citet{groundtruthfirst2026} state the principle" (single author) | MINOR (rule 2, subject–verb agreement) | Fixed: "states". |
| 2 | Related work: "a share of one system's LoCoMo errors are abstentions" | MINOR (rule 2) | Fixed in the polish pass: "some of one system's LoCoMo errors are abstentions". |
| 3 | §3: "under $\pi_A$ $h_{si}$ is" (adjacent math items) | MINOR (rule 8, punctuation) | Fixed in the polish pass with a comma. |

#### Dimension 4: LaTeX format
| # | Finding | Severity | Fix |
|---|---|---|---|
| 1 | Eq. (1) is numbered but was never referenced | MINOR (equation rule) | Fixed: referenced from the CPA bullet with `\eqref`. |
| 2 | `\usepackage{inconsolata}` is commented out because the font is not installed on this machine; the official template loads it | MINOR | Left; restore before submission on a machine with the font (note already in `main.tex`). |
| 3 | Appendix tables use `[h]`; LaTeX changed it to `[ht]` (log warning) | MINOR | Left; harmless. |
| 4 | Citations use natbib `\citep`/`\citet` with `~` before `\ref`/`\cite` where a word precedes; labels have no spaces or hyphens; no undefined references or citations; 0 overfull boxes | pass | — |
| 5 | Page limit: body (through §7) ends on page 8; Limitations opens page 9 | pass | — |

#### Dimension 5: Figure quality
| # | Finding | Severity | Fix |
|---|---|---|---|
| 1 | Figure 1 caption opened with a label ("Where the prior enters.") rather than a finding | MINOR | Fixed: "The belief gap follows the deletion rate while the retention gap stays small." |
| 2 | All figures are pgfplots (vector), Okabe–Ito colours with marker-shape dual encoding, `\small`/`\footnotesize` axis fonts at column width; no chartjunk | pass | — |
| 3 | Legend font is `\scriptsize` in `fig_*.tex` | MINOR | Left: those files carry generated coordinates and are not edited. |

#### Banned-vocabulary and em-dash scan (attestation: full grep over `sec/*.tex`, `tab_*.tex`, `fig_*.tex`, not sampled)
- Em-dash (`---` or U+2014): 0 occurrences.
- "yet": 3 (two sentence connectives, in the abstract and §5, both rewritten; "not yet run" in §6 is adverbial and kept).
- "reveal(ed)": 1 (related work; now "showed").
- All other listed words (innovative, pioneering, superior, surpass, excel, remarkable, unprecedented, breakthrough,
  general-purpose, is capable of, notably, yielding, at its essence, encompass, differentiate, underscore, pave the
  way, highlight the potential, profound, stems from, rigid, impede, delve, intricate, leverage): 0.

#### Final score and recommendation
- Score after fixes: 8/10 (0 CRITICAL, 0 MAJOR open; the MINOR items above are left as listed).
- Recommendation: ready to submit as a scoped evaluation paper from the writing side. The scientific risk that writing
  cannot remove is the pending order-balanced probe (section (d)); the paper now says so wherever a belief-gap number
  appears.

---

## (b) Change log per section

- `main.tex`: unchanged except that the body now ends on page 8; `\documentclass[11pt]{article}` and
  `\usepackage[review]{acl}` kept; the `inconsolata` line stays commented with its note.
- `sec/abstract.tex` (rewritten last): eval-prompt guess rates instead of best-guess-prompt rates; QA1 named for the
  "at least once" share; 504 released pairs vs 432 cross-family pairs; "with one exception" on deletion; unanswerable
  result scoped to the open-question protocol; stored memory "coded independently of the answer".
- `sec/intro.tex` (rewritten from the skeleton): six-paragraph flow (background with the Aider running example; three
  gaps; goal with three constraints and the explicit affine-transform disclaimer; obstacles folded into the solution
  paragraph with one module each; four contributions mapped to sections). Dropped: the unsourced "Normandy" example and
  the update "falls back to the old, expected value" sentence (identification problem).
- `sec/related.tex`: prior-work estimands stated (Ground Truth First, MemGym, 100-LongBench, LongMemEval-V2, RECON,
  PersonaMem-v2, KnowAct, PFaithBench); "we claim neither the principle nor the no-memory control"; the
  "item-specific generalisation" sentence replaced; iterated-learning paragraph condensed; 100-LongBench cited as
  Findings of ACL 2025.
- `sec/formulation.tex`: $p_{si}$ context-dependent; decomposition declared descriptive; CPA = memory-dependent
  answering; ORS given its weighted estimand and transport assumption; PCS as affine transform with negative estimates
  flagged; prior-inflation bullet removed; assumptions listed inline, table moved to Appendix C.
- `sec/procedure.tex`: condensed; solvability no longer attributes every low CPA to memory; "forcing reduces abstention
  without removing it"; calibration attributed to the earlier run and scoped.
- `sec/audit.tex`: eleven systems on QA1 stated; protocol effect not an exact count; negative-PCS failed diagnostic
  mentioned; H2 "not supported, intervals include zero"; unanswerable result scoped; compaction-trigger check moved to
  Appendix D; the abstention figure moved to Appendix G.
- `sec/controlled.tex`: judges named; C-first option order disclosed; deletion claim scoped with the exception and the
  equivalence outcome; "reader not writer" restricted to the gated population and the harness; updates reported as a
  directional asymmetry (paragraph moved to Appendix G with a pointer); calibration scoped; failed control, weak
  compactor and prior-specificity moved to Appendix G; Figure 1 caption states the finding first.
- `sec/discussion.tex`: six practices condensed; option-order counterbalancing and the oracle reference added to the
  practices; design implications scoped (Nemori appends; storage budgets differ; not a matched-cost verdict).
- `sec/limitations.tex`: rewritten (see (c) items 11 and 16–20).
- `sec/appendix.tex`: Holm deviation reworded; new sections C (assumptions table), D (trigger robustness), G
  (calibration figure, abstention figure, model-specific priors, updates, weak compactor, state-by-answer, failed
  neutral control); judges named.
- `refs.bib`: one entry added, one updated (section (e)). `numbers.tex`, `tab_*.tex`, `fig_*.tex`, `make_*.py`:
  untouched.

## (c) Claim changes (old wording → new wording; motivation)

1. Abstract/§6/Fig. 1: "memories delete prior-congruent and prior-incongruent facts alike" / "what is deleted does not
   depend on congruence" → "with one exception, delete congruent and incongruent facts at similar rates" / "Deletion
   shows at most small congruence effects ... the pre-registered equivalence test passes for three of the four rewrite
   systems under Qwen and is inconclusive for the neutral rewrite. This is not a universal null: LlamaIndex's fact
   extraction under Llama keeps congruent items more often ($\Delta R=\liDrLlama$, interval excluding zero), and
   floor-level deletion cannot show selection at all." Motivation: methodology W5, domain W5, DA M4, fact-check 12;
   `framework_study/results/step4_analysis.txt`.
2. §6 (iii)/abstract: "The prior re-enters at read time ... the agent then fills the gaps from its prior" → "The belief
   gap tracks deletion ... place the prior's main route into the score at the reading side for these items and systems
   ... by semantic or first-option preference in a proportion the order-balanced probe will settle"; design paragraph
   discloses that every belief probe lists the congruent option first. Motivation: methodology W1, domain W2, DA M1,
   eic W2; `framework_study/ORDER_CHECK_DESIGN.md`, `probe.py:44`.
3. §6 updates: "stale memory and prior jointly override the change" → "a directional answer asymmetry ... the design
   cannot tell stale evidence from guessing after loss" (Appendix G: "the old value and the prior-congruent value
   coincide by design"). Motivation: methodology W6, domain W3, DA M5, 10-27 review §5.
4. §3 ORS: "removes reader difficulty and estimates the mean delivery rate" → "a reader-success-weighted delivery rate,
   which equals mean delivery only if reader success is constant or independent of delivery, and assumes the fact is
   read equally well alone and inside a system's context"; the full-set oracle sentence ("identifies the delivery rate
   when $p_i<1$") removed. Motivation: methodology W2, domain W1, DA M2, fact-check 10; `method/METHOD.md` §2.4.
5. §3 CPA: "the primary memory score. It needs only that resistant items cannot be guessed" → adds "CPA thus measures
   successful memory-dependent answering, delivery weighted by reader success"; "Resistance is empirical". Motivation:
   fact-check 8–9.
6. §4 solvability: "Low CPA for a real system therefore reflects memory, not item difficulty" → "a low CPA is not
   explained by unanswerable items; the Oracle's residual error shows that reader difficulty remains, which is why CPA is
   read as memory-dependent answering, with its oracle reference, rather than as a delivery rate". Motivation: 10-27
   review §9, domain W1.
7. §6 calibration / §4: "direct evidence that the correction recovers what the memory kept and delivered" → "Two limits
   apply. Counterbalanced versions make the mean guess rate close to one half, so a fixed correction with no measured
   prior calibrates about as well here, and most cells sit near floor or ceiling; the result therefore validates the
   scale correction in this design, not item-specific guess rates. And the reference is stored retention, which for the
   three retrieval systems is an upper bound on delivery." Motivation: methodology W3, DA M3, fact-check 11;
   `docs/reviews/2026-11-07/overview_check_recomputed.json`. The fixed-correction MAE has no macro, so it is stated
   qualitatively.
8. §1: "the controlled instrument supplies that ground truth" → "two judges code the stored memory independently of the
   answer"; all "ground truth" wording removed. Motivation: eic W4, methodology W7.
9. §2: "our guess-corrected score generalises formula scoring to item-specific guess rates" → "PCS is that correction
   with the guess rate measured from the reader under the scoring prompt, and our contribution lies in the measurement
   and its diagnostics, not in the formula"; §1 and §3 add "on a fixed item set a guess-corrected score is an affine
   transformation of forced accuracy ... cannot reorder systems". Motivation: eic W1, domain W7, fact-check 10.
10. Abstract/§2/§5: "LoCoMo's unanswerable category rewards forgetting" → "LoCoMo's unanswerable category, scored as
    open questions, rewards forgetting" with the protocol described in §5. Motivation: domain W6.
11. Limitations: "the 150-item human validation of the judges and the 100-item human review of the new items are
    pending" → "no human validation of the judges, the benchmark scorer or the items has been performed; a stratified
    sample is archived for later review". Motivation: STATUS.md (the 150-item file belongs to the earlier pipeline);
    10-27 review §1; eic W4.
12. §6/§7: "The prior's main route into the score is therefore the reader, not the writer" → "Within the tested
    population, then, writing is at most weakly selective and the reader is the main route" (earlier wording) and now
    "for these items and systems ... an intermediate loss regime, or items a reader does not accept at first hearing,
    remain untested"; Items paragraph states that the gates define the population. Motivation: methodology W4, domain
    W4, DA M4.
13. §7: "a prior-aware write policy (Nemori's predict-calibrate) kept all items in our setting" → "Nemori kept everything
    by appending rather than through its prior-aware write step"; "this is not a verdict on architectures at matched
    cost". Motivation: perspective W2; STATUS.md row 7.
14. §5: H2 "It did not" → "The prediction was not supported ... both intervals include zero, so neither an improvement
    nor a null is established". Motivation: fact-check 7.
15. §5: added "Forcing reduces abstention without removing it and changes a few answers in both directions, so the
    gain is a protocol effect, not a count of rescued abstentions; one memory-poor system's guess-corrected score has
    an interval below zero, a failed diagnostic rather than noise" (qualitative; no macros for these quantities).
    Motivation: fact-check 4–6; `method/results/protocol_analysis.txt`.
16. Limitations: added that the measured prior "does not isolate pretraining from post-training or prompting".
    Motivation: 10-27 review scope note; domain W2.
17. Limitations: added the option-order and decoding mismatch, with "the belief gaps, the update asymmetry and the
    calibration may include a first-option component". Motivation: as item 2.
18. Limitations: added "the cross-family run replicates on a jointly selected subset rather than on a held-out family".
    Motivation: R2 of the 2026-11-06 review; eic W5.
19. Limitations: added "probed by recognition between two given options, which measures retention of a stated fact
    rather than its use". Motivation: perspective W3, eic W3.
20. §6 items: "the two versions differ only in the slot words" kept; added "both are stipulated local facts of a
    fictional workplace, not true and false general statements"; Ethics statement no longer calls the I versions "false
    general facts". Motivation: domain W8, 10-27 review record format.
21. §6 items: "measured on four families" → "required for Qwen3-235B and measured on further families" (Appendix G
    gives the per-family counts). Motivation: eic W5.
22. Abstract/§1: "A controlled study with 504 counter-schema minimal pairs, replicated with two model families" → "504
    same-slot minimal pairs, 432 of them replicated across two model families". Motivation: eic W5, fact-check 13.
23. §1: "a scoring procedure that removes it under explicit, testable assumptions" → "to separate ... correct answers
    that carry evidence of memory from those the reader could have produced from its prior ... We do not claim to
    remove the prior exactly". Motivation: eic W1.
24. §6: "Spearman $\rho\geq0.97$" (typed) → "a near-perfect rank correlation in both families". Motivation: the brief's
    number rule (no macro exists).
25. Appendix A: "all three effects are far from their thresholds" → "the reported intervals are therefore unadjusted
    for multiplicity". Motivation: methodology W5, 10-27 review §10.

## (d) Gaps writing cannot close (what the reviews asked for, and how the draft now scopes around each)

1. Order-balanced belief probe (registered in `framework_study/ORDER_CHECK_DESIGN.md`, not run; needs the Bedrock
   proxy). Draft: discloses C-first ordering in §6 Design, marks every belief-gap, update and calibration statement as
   combining semantic and first-option preference, lists it in Limitations and in Contribution 4.
2. Scoring-matched prior for the controlled items (V1 at $T{=}1$ with a best-guess prefix vs. greedy scoring under the
   memory prompt). Draft: Limitations and the failed-control paragraph state the mismatch; the §4 lesson is applied to
   the recommendations (practice 2).
3. Delivered-context coding for the retrieval systems (Mem0 ×2, Nemori) and a calibration against delivered rather than
   stored evidence. Draft: "retention bounds delivery from above"; calibration reference called "stored retention".
4. Calibration in heterogeneous regimes (varying guess rates, imperfect reading, known delivered evidence) and the
   fixed-correction baseline as a reported number. Draft: scoped to "the scale correction in this design"; the
   fixed-correction comparison is stated qualitatively because no macro exists.
5. Update mechanism (old-only / new-only / both / neither coding of the delivered context; matched no-old-value
   condition). Draft: reported as a directional answer asymmetry only.
6. Writer-side selectivity at intermediate retention and for items a reader does not accept at first hearing (the V2
   gate excludes them). Draft: population stated; "remain untested".
7. Human validation of the judges, the benchmark scorer and the items; a blinded two-family LLM audit of semantic
   minimality and plausibility. Draft: Limitations say none has been performed; judges named and agreement described
   qualitatively (no macro for the agreement rate).
8. Held-out family or held-out templates for a benchmark claim. Draft: the collection is called an instrument, never a
   benchmark; replication described as "on a jointly selected subset".
9. Resource-matched comparison of memory designs and an ablation of Nemori's prior-aware step. Draft: design
   implications scoped; "not a verdict on architectures at matched cost".
10. Multiplicity adjustment for the controlled study and item-level or crossed-cluster sensitivity. Draft: Appendix A
    says the intervals are unadjusted; no sensitivity analysis is claimed.
11. Per-class judge agreement and disagreement-bound sensitivity. Draft: not reported (no macro); limitation stated.

## (e) References added or removed, with verification source

- Added `zhang2026pfaithbench`: Zhang, Peng, Sun, Yao, Jiang, Han, "Rethinking Faithfulness in LLMs: A Pairwise
  Context-Sensitive Perspective", arXiv:2610.07894 (v1 2026-10-06). Verified on https://arxiv.org/abs/2610.07894 on
  2026-11-07 (title, authors, abstract read; cited at citation level only).
- Updated `longbench100` from an arXiv preprint to the venue version: Findings of the Association for Computational
  Linguistics: ACL 2025, pages 17560–17576; first author as listed by the Anthology ("Van Yang"). Verified on
  https://aclanthology.org/2025.findings-acl.903/ on 2026-11-07.
- Removed: none. `locomoplus2026` remains in `refs.bib` but is not cited (as in the original draft), so it does not
  appear in the bibliography.
- Independent fresh-context verification (paper-writer rung 1): a sub-agent checked every entry against arXiv abs
  pages or the arXiv API, Crossref, and the ACL Anthology, without access to this session's reasoning. Outcome: every
  entry found; titles, first authors and years match. Caveats it reported: `nemori2025` matches arXiv v1 (the bib note
  about later versions is accurate; v4 lists the authors in a different order); `lord1968statistical` and
  `bartlett1932remembering` were confirmed through Crossref records of a review and of the 1995 reissue respectively,
  not through a 1968/1932 publisher page; conference venue strings for the ICLR, EMNLP and NAACL entries were not
  re-fetched from proceedings pages (arXiv gives no venue), so they rest on the project's 2026-10-11 check.

## (f) Final page counts and compile status

- Command: `cd paper_v2_rev/supervisor && tectonic --keep-logs main.tex`. Compiles cleanly: 0 errors, 0 undefined
  references or citations, 0 overfull boxes. Remaining log warnings are benign: `inputenc` ignored under XeTeX, one `h`
  float specifier changed to `ht` in the appendix, underfull hboxes in the bibliography, and UTF-8 warnings from the
  template's `lineno.sty`.
- Body: 8 pages (§1–§7 end on page 8; the Limitations heading is the first line of page 9). Baseline for comparison:
  the untouched copy ran its body into page 9.
- Total: 13 pages (Limitations and Ethics on page 9, References on pages 9–10, Appendix A–G on pages 11–13).
- Deliverables present: `main.pdf`, revised `main.tex`, `sec/*.tex`, `refs.bib`, this file. `numbers.tex`, `tab_*.tex`,
  `fig_*.tex` and the three `make_*.py` scripts are byte-identical to the originals.

## (g) Self-assessment: what is still weak for an ACL reviewer

- The distinctive controlled result (the belief gap) carries an unresolved confound: every probe lists the congruent
  option first. The paper discloses it everywhere, but a reviewer may still ask why the registered order-balanced probe
  was not run before submission. This is the single largest risk.
- Novelty is a combination (protocol-matched prior estimation, resistant stratum, discrimination score, same-slot pairs
  with observed memory state) rather than a new estimator; the paper now says so, which is honest but gives a reviewer
  looking for a method contribution less to hold on to. The best counter is Table 2 plus the state-by-answer table:
  what the workflow reveals that raw accuracy plus a no-memory baseline would not.
- The calibration figure is less probative than it looks (balanced binary design; a fixed correction does nearly as
  well). The text says this; a reviewer may still read Figure 2 as the headline validation.
- No human validation of judges or items, and judge agreement is described only qualitatively because no macro exists;
  the paper names the judges and the limitation but cannot give the number without re-running `make_numbers.py`.
- Several secondary results (updates, weak compactor, failed control, trigger robustness, abstention figure) now live in
  the appendix to meet the 8-page body limit; the body is self-contained, but reviewers who skim the appendix may miss
  the pre-registered checks that support the scoping.
- The item collection is one fictional English workplace, authored by one LLM, probed by recognition; this is stated,
  and the paper claims only an instrument, but it limits what the controlled section can say about memory in use.
