# Exemplar 6: HANS, "Right for the Wrong Reasons" (McCoy, Pavlick & Linzen, ACL 2019): a dissection of its results

Source: `paper_v3/exemplars/6_right_for_wrong_reasons_HANS_ACL19.pdf` (21 PDF pages; proceedings pp. 3428–3448).
Method: the text was extracted with `pdftotext` (layout and raw modes), and the figures were rendered and read visually. Results paragraphs were split by hand; word, number and connective counts come from a script run over the clean paragraph text of §§5–7 (footnotes and captions excluded unless stated). Bar heights read off figures are marked "≈". Where possible, figure values were cross-checked against the appendix tables.

---

## 1. Basics

| Item | Value |
|---|---|
| Title | Right for the Wrong Reasons: Diagnosing Syntactic Heuristics in Natural Language Inference |
| Venue | ACL 2019 (long paper), Florence |
| Main body | 9 pages (PDF pp. 1–9 = proc. 3428–3436), running from the abstract through Conclusions and Acknowledgments |
| References | PDF pp. 10–12 |
| Appendix | PDF pp. 12–21 (App. A–F) |
| Section order | 1 Introduction; 2 Syntactic Heuristics; 3 Dataset Construction (3.1 Dataset Controls); 4 Experimental Setup; **5 Results**; **6 Discussion**; **7 Augmenting the training data with HANS-like examples**; 8 Related Work (8.1–8.3); 9 Conclusions |

**Sections that hold results**

| Section | Location | Length | What it holds |
|---|---|---|---|
| §5 Results | p.4 bottom right → p.5 mid right | ≈1.0 page incl. Fig. 1 | 555 words of prose |
| §6 Discussion | p.5 bottom right → p.7 top left | ≈1.4 pages | 914 words. Contains a new experiment (the human study) plus interpretation. |
| §7 Augmenting the training data with HANS-like examples | p.7 → p.8 left | ≈1.2 pages incl. Fig. 2, Table 3, Fig. 3 | 653 words |
| §2 Syntactic Heuristics | p.2 | – | One pre-results empirical finding: counts of MNLI training items that support vs contradict each heuristic (an inline, unnumbered table). |
| §4 Experimental Setup (and footnote 6) | p.4 | 1 sentence + 1 footnote | Robustness of the scoring choice |

**Share of the body.** §§5–7 hold 2,122 words, about **40%** of main-body prose (≈5,300 words). By page area they take ≈3.6 of 9 pages, also ≈40%.

**Exhibits**
- **Main body**: 3 numbered tables, 3 numbered figures, 1 unnumbered inline table, and numbered linguistic examples (1)–(6).
  - Table 1: definitions of the heuristics.
  - Table 2: example items with E/N labels.
  - Table 3: withheld-subcase transfer, drawn as a table with embedded mini bar charts.
  - Figure 1(a,b): MNLI accuracy; HANS accuracy by heuristic × label.
  - Figure 2: HANS accuracy after augmentation.
  - Figure 3: transfer to an external dataset.
  - Inline table: MNLI supporting vs contradicting counts.
  - **Results-bearing exhibits: Fig. 1, Fig. 2, Table 3, Fig. 3**, plus the inline count table in §2.
- **Appendix**: 11 tables (Tables 4–14), 0 figures, and example (7).

---

## 2. Result inventory (reconstructed)

Values marked "derived" are computed from the appendix grids (Tables 7–8), not stated in the main body. They show what the figure encodes.

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R0 | MNLI training-set counts: items that support vs contradict each heuristic | Lexical overlap 2,158 vs 261; subsequence 1,274 vs 72; constituent 1,004 vs 58. 133 of the 261 "contradicting" items have negation in the premise only, so another shortcut can explain them. | §2 text + inline table, p.2 | Mechanism, stated *before* the results: why a learner would adopt the heuristic |
| R0b | Scoring robustness: argmax with contradiction/neutral mapped to non-entailment, vs summed probabilities | "Little difference". Models almost always put >50% of the probability on one label. | §4 text, p.4 | Robustness / sanity |
| R0c | Training with neutral and contradiction merged before training, vs collapsing after | "Similar results" (full numbers in App. D, Table 9) | Footnote 6, p.4 | Robustness |
| R1 | MNLI test accuracy of the four models (DA, ESIM, SPINN, BERT) | High for all and matching published numbers. Values only in Fig. 1a: ≈72 / 77 / 67 / 84%, with chance at 33% drawn as a dashed line. Footnote 7 later gives the exact baselines incidentally: 72.4 / 77.3 / 67.0 / 84.1. | §5 ¶1, Fig. 1a, p.4–5 | Sanity / replication; the "high standard accuracy" half of the headline |
| R2 | HANS, heuristic-consistent items (gold = entailment) | Near-perfect for all models. No number in prose. Derived means per model × heuristic: 0.93–1.00. | §5 ¶1, Fig. 1b (top row) | Headline (first half) |
| R3 | HANS, heuristic-inconsistent items (gold = non-entailment) | Prose: "less than 10% in most cases", chance 50%. Derived: 50 of 60 model × subcase cells are below 10%; the maximum is 0.50. | §5 ¶1, Fig. 1b (bottom row) | **Headline** |
| R3' | Headline synthesis | Despite high MNLI scores, all four models behave as the heuristics predict. | §5 ¶1, last sentence; Fig. 1 caption | Takeaway sentence |
| R4 | Model comparison: DA and ESIM | Near zero on all three heuristics (derived non-entailed means ≤0.032). Read: they treat everything as lexical overlap, and DA must, since it has no word order. | §5 "Comparison of models", p.5; Fig. 1b | Mechanism (architecture explains the profile) |
| R5 | Model comparison: SPINN | Best on subsequence (derived 0.056 vs BERT 0.038). Beats DA/ESIM on constituent (0.104 vs ≤0.032). Lowest on *entailed* constituent items (0.932 vs ≥0.968), which is read as a more balanced profile and so as less reliance on the heuristic. | §5, p.5; Fig. 1b | Mechanism (tree input); the trade-off is used as corroboration |
| R6 | Model comparison: BERT | Slightly below SPINN on subsequence. Noticeably better than all others on lexical overlap (0.164) and constituent (0.162), but still far below chance. Read: BERT may use word order more. | §5, p.5; Fig. 1b | Mechanism / model comparison |
| R7 | Subcase heterogeneity (where accuracy is above zero) | Lexical overlap: BERT **39%** on conjunctions vs **0%** on subject/object swap. Constituent: BERT **49%** on a clause embedded under *if*-type words vs **0%** on the clause outside the conditional. (App. Table 8 lists 0.50 for the first; the prose has 49%.) | §5 "Analysis of particular example types", p.5; App. C | Scope / exception |
| R8 | Heuristics are not architecture-specific | Every model fails on all three heuristics, although §2 linked each heuristic to one model class. Read as "unsurprising" because the heuristics are nested. | §6 "Independence of heuristics", p.5–6 | Negative result for a §2 expectation; interpretation |
| R9 | The hierarchy does not predict difficulty | BERT is worse on subsequence than on constituent (derived 0.038 vs 0.162), although constituent is a subset of subsequence. Two explanations are given and left unresolved. | §6, p.6 | Anomaly / exception |
| R10 | Architecture vs data, part 1 | SPINN beats ESIM/DA on the same training data, so MNLI holds *some* counter-signal that only SPINN's bias can use. | §6 "Do the heuristics arise…", p.6 | Mechanism (architecture contributes) |
| R11 | Architecture vs data, part 2: is it capacity? | BERT scores **0%** on subject-object swap, although external work shows it encodes subject/object syntax (Goldberg 2019), and InferSent evidence (McCoy et al. 2019) points the same way. Conclusion: mainly insufficient training signal, not capacity. | §6, p.6 | Ruling out an alternative (capacity), using external evidence plus one internal number |
| R12 | Confound | BERT's pretraining data could explain its relative advantage, so it cannot be separated from architecture. | §6, p.6 (one sentence) | Limitation / caveat |
| R13 | Human study: is HANS too hard? | MTurk n=95 retained: **76%**. Experts n=3: **97%**. | §6 "Is the dataset too difficult?", p.6; App. F | Control (the task is solvable) |
| R14 | Human difficulty, HANS vs MNLI | Nangia & Bowman report **92%** for MTurk workers on MNLI, so HANS is harder for humans. This is tied to psycholinguistic garden-path findings. | §6, p.6–7 | Concession / scope |
| R15 | Human error pattern | Human accuracy is balanced across labels: **75%** entailed vs **77%** non-entailed. Models are sharply imbalanced (Fig. 1b). So human errors are not heuristic-driven. | §6, p.7 | **Key control**: the diagnostic is the *asymmetry across label conditions*, not the overall level |
| R16 | Intervention: augment MNLI with 30,000 HANS-like items (≈8% of 392,702) | All models do very well on HANS. The exception is DA where bag-of-words is inadequate (Fig. 2: DA non-entailed lexical overlap ≈25%, subsequence ≈74%; SPINN lexical non-entailed ≈90%; all others ≈100%). No result numbers in prose. | §7, p.7; Fig. 2 | Causal support for the training-data account |
| R17 | Side effect of augmentation on MNLI test | BERT 84.4 vs 84.1; ESIM 77.6 vs 77.3; DA 66.0 vs 72.4; SPINN 63.9 vs 67.0 | Footnote 7, p.7 | Mixed / negative side result, kept in a footnote |
| R18 | Rule out template memorization: withheld-subcase transfer, BERT, one of five splits | Adverbs: non-entailed ≈8%→84%; entailed 100%→96%. NP/Z ≈10%→57%. PP-on-object 100→98. Conjunctions (non-entailed) 39%→8%, i.e. *worse*. Passives (entailed) 100%→**0%**. Prose states only the 0%. Read: BERT learned a new shortcut, "passive premise → non-entailment". | §7 "Transfer across HANS subcases", p.7–8; Table 3; App. E | Robustness / scope check; a mixed result with a mechanism for the failure |
| R19 | Transfer to an external dataset (Dasgupta et al. comp_same short/long) | BERT MNLI → MNLI+, non-entailed: short ≈27%→≈73%; long ≈26%→≈33%. Entailed ≈100% throughout. Prose: "modestly" (long) vs "dramatically" (short). Footnote 8 gives a length hypothesis. | §7 "Transfer to an external dataset", p.8; Fig. 3 | Generalization / external validity |

The paper reports no CIs, p-values, error bars, seeds or run-to-run variance anywhere.

**Results that appear only in the appendix**
- **App. A**: three qualitative MNLI items that contradict the heuristics (the full 261 are on GitHub).
- **App. B** (Tables 4–6): all templates, with one example per subcase.
- **App. C** (Tables 7–8): the full 30-subcase × 4-model accuracy grid behind Fig. 1b, split into entailment and non-entailment.
- **App. D** (Table 9): models trained with merged labels. HANS accuracy is again ≈1.0 on entailed and ≈0–0.20 on non-entailed items.
- **App. E** (Tables 10–14): all five withheld-subcase splits (6 subcases each) for all four models. Table 3 shows only BERT in split 5/5, and the other models' transfer is never discussed in prose.
- **App. F**: human-study protocol.
  - Design: 114 categories × 20 items × 5 judgments; 57 items + 10 controls per participant; $2.00 pay.
  - Participants: 95 retained, 105 rejected by the controls; timings reported.
  - Experts: each labelled 124 items.

---

## 3. From inventory to section: selection and order

**Grouping.** The 19 results are organized under three section headings and seven bold run-in heads. There are no numbered subsections inside §§5–7.

- §5 **Results**
  - ¶1 has no head and gives the headline.
  - "Comparison of models:" (3 paragraphs)
  - "Analysis of particular example types:" (1 paragraph)
- §6 **Discussion**
  - "Independence of heuristics:"
  - "Do the heuristics arise from the architecture or the training set?"
  - "Is the dataset too difficult?"
- §7 **Augmenting the training data with HANS-like examples**
  - ¶1–2 have no head.
  - "Transfer across HANS subcases:"
  - "Transfer to an external dataset:"

**Order.** The order runs from phenomenon, to its variation, to its causes, to objections, to an intervention, to the limits of that intervention. Concretely:

1. *Before the results*, §2 puts the mechanism on the table: the data mostly support the heuristics (R0), and each architecture should favour one heuristic.
2. **Phenomenon**: high standard accuracy coexists with the heuristic signature on HANS (R1–R3). This is one paragraph plus one figure.
3. **It is general, and varies with design**: every architecture shows it, and each model's deviation is explained by its input representation (R4–R6).
4. **Where it is not uniform**: subcase heterogeneity, shown with two extreme contrast pairs (R7).
5. **Interpretation of the pattern**: the heuristics are not architecture-specific (R8), and the nesting does not predict difficulty (R9).
6. **Cause, architecture vs data**: architecture helps a little (R10); capacity is ruled out (R11); a confound is flagged (R12).
7. **Objection, "unfair test"**: humans can do it (R13); it is harder for humans (R14, conceded); but human errors lack the asymmetry (R15).
8. **Intervention**: changing the data fixes it (R16; side effect R17 in a footnote).
9. **Objection to the intervention, "memorized templates"**: held-out subcases give partial transfer (R18).
10. **Beyond the test set**: an external dataset shows transfer (R19).

**Space allocation**
- **Own section**: the headline (§5) and the intervention (§7). The intervention is an experiment in its own right, with an explicit hypothesis sentence.
- **Own run-in paragraph**: model comparison, subcase analysis, each Discussion question, and each transfer test.
- **One sentence or clause**:
  - the BERT pretraining confound (R12): a single 72-word sentence;
  - SPINN's entailed-constituent cost (part of R5);
  - the DA exception after augmentation (part of R16);
  - the "harder for humans" concession (R14);
  - the scoring robustness check (R0b, in Setup).
- **Footnotes**: the merged-label robustness check (R0c), the MNLI side effect (R17), and the short/long hypothesis (footnote 8).
- **Appendix**: every full grid (subcase × model; all transfer splits; all models), the templates, and the human protocol. The main body shows aggregates by heuristic × label, plus *one* transfer split for *one* model.

**Where controls, replications and nulls sit**
- *Design controls* (plausibility; verb-frame frequency ≥50 in MNLI) are in §3.1, before any result.
- *Replication of known numbers* (R1) is the first clause of Results. It is treated as a sanity check and takes no space.
- *Scoring and label robustness* goes to Setup and footnotes.
- The *human control* goes to Discussion and is framed as answering an objection, not as a "Human study" section.
- *Negative / mixed results* (R8, R9, R12, R17, the passives failure in R18, the DA failure in R16) never get their own heading. Each sits right next to the positive result it qualifies, usually introduced by "However" or "the one exception", or put in a footnote.

---

## 4. Paragraph map of the results sections

"#nums" counts result numbers stated in the paragraph. Setup counts (sample sizes, dataset sizes) are listed separately; citation years and figure numbers are excluded.

| Loc | Function | First sentence (paraphrase) | Last sentence (paraphrase) | #nums | Exhibit |
|---|---|---|---|---|---|
| §5 ¶1 (132 w) | Claim + evidence + takeaway | All models score high on the MNLI test set, matching prior reports. | So, despite high MNLI scores, all four behave as the heuristics predict, not as correct inference would. | 2 (<10%, 50% chance) | Fig. 1a, 1b |
| §5 ¶2 "Comparison of models" (73 w) | Evidence + interpretation | DA and ESIM are near zero on all three heuristics. | ESIM could use word order in principle but does not appear to here. | 0 | Fig. 1b (implicit) |
| §5 ¶3 (142 w) | Evidence + mechanism + corroborating cost | SPINN does best on the subsequence cases. | Its more balanced entailed/non-entailed profile shows it is less prone to assume constituents are entailed, at a cost on entailed items. | 0 | Fig. 1b (implicit) |
| §5 ¶4 (68 w) | Evidence + interpretation | BERT is slightly below SPINN on subsequence, but clearly less poor on constituent and lexical overlap, though still far below chance. | Its lexical-overlap edge suggests part of its MNLI success comes from more use of word order. | 0 | Fig. 1b (implicit) |
| §5 ¶5 "Analysis of particular example types" (140 w) | Exception / scope | Where accuracy is above zero, it is unevenly spread across subcases (App. C). | BERT gets 49% on a clause under a conditional but 0% on the clause outside it (example pair given). | 4 (39, 0, 49, 0) | App. C; inline examples |
| §6 ¶1 "Independence of heuristics" (99 w) | Interpretation; a §2 expectation not borne out | Although each heuristic is tied to one model class, every model failed on all three. | Because the narrower heuristics are special cases of lexical overlap, any model that sees words can fail on all of them. | 0 | – |
| §6 ¶2 (152 w) | Anomaly + two candidate explanations | The heuristics are nested, but the nesting does not predict performance. | Alternatively, a model may adopt the general heuristic while making exceptions for special cases. | 0 | – |
| §6 ¶3 "Do the heuristics arise…?" (50 w) | Framing the alternatives | A trained model's behaviour depends on both data and architecture. | So the failure could come from architecture, from too little signal in MNLI, or both. | 0 | – |
| §6 ¶4 (64 w) | Evidence for one alternative (architecture contributes) | SPINN beats ESIM and DA on the same data, so MNLI holds some counter-signal. | SPINN's structural bias lets it use that signal; the others' biases do not. | 0 | – |
| §6 ¶5 (236 w) | Ruling out an alternative (capacity) | Other evidence points to insufficient training signal rather than representational capacity. | So poor compositional behaviour stems more from the training set than from architecture. | 1 (0%) | External citations |
| §6 ¶6 (72 w, 1 sentence) | Caveat / confound | BERT alone was pretrained on massive data … | … so its relative success may reflect data quantity, not architecture. | 0 | – |
| §6 ¶7 "Is the dataset too difficult?" (67 w) | Control: setup + result | To gauge difficulty, the authors collected judgments from 95 MTurk workers and 3 expert linguists. | Average accuracy is 76% (MTurk) and 97% (experts); details in App. F. | 2 (+4 sample sizes) | App. F |
| §6 ¶8 (107 w) | Concession + link to prior work | MTurk accuracy here is below the 92% reported for MNLI, so HANS is harder for humans. | A garden-path example from psycholinguistics where readers also err. | 1 (92%) | – |
| §6 ¶9 (67 w) | **Ruling out an alternative** (decisive) | Crucially, human accuracy is similar for entailed (75%) and non-entailed (77%) items. | The balance in human errors vs the imbalance in model errors means human errors are not driven by these heuristics. | 2 | Fig. 1b (cross-reference back) |
| §7 ¶1 (91 w) | Transition + hypothesis | The failure raises the question of what it would take to do well on HANS. | Since the architectures are in principle capable, training on data where the heuristics fail should help. | 0 | – |
| §7 ¶2 (153 w) | Test + result + hedge + implication | To test this, each model is retrained on MNLI plus HANS-like items (same 30 subcases, no HANS items). | One viable way to stop a model learning a heuristic is training data that does not support it. | 0 results (+3 setup: 30,000; 8%; 392,702); footnote 7 adds 8 | Fig. 2; footnote 7 |
| §7 ¶3 "Transfer across HANS subcases" (62 w) | Alternative explanation + design to rule it out | The gains could just mean the models memorized the 30 templates. | So the models are retrained with some subcases withheld and tested on those (App. E). | 0 | App. E |
| §7 ¶4 (194 w) | Mixed result + mechanism for the failure + calibrated takeaway | Results of one transfer run (BERT) are in Table 3. | The models can rule out the broadest heuristics and transfer to some new cases, but may fall back on heuristics elsewhere (see App. E). | 1 (0%) | Table 3; App. E |
| §7 ¶5 "Transfer to an external dataset" (106 w) | Setup of a generalization test + pre-empting an objection | The models are tested on Dasgupta et al.'s comp_same short/long lexical-overlap sets (example 6). | That dataset differs from HANS in three ways: a new phenomenon, new vocabulary, implausible sentences. | 0 | Example (6) |
| §7 ¶6 (47 w) | Result + implication | BERT trained on MNLI is compared with BERT trained on augmented MNLI. | Augmentation helps modestly (long) and dramatically (short), so its benefit extends beyond HANS. | 0 (footnote 8 hypothesis) | Fig. 3 |

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words | Caption's 1st sentence | How prose uses it |
|---|---|---|---|---|---|
| **Fig. 1** (full width, top of p.5) | (a) Bar chart: x = 4 models, y = MNLI accuracy, dashed line at 33% chance. (b) 2×3 facet bar chart: columns = heuristic (lexical overlap / subsequence / constituent), rows = gold label (entailed / non-entailed), x = model, y = accuracy, dashed line at 50% chance. | Same models: high on MNLI, ≈100% where the heuristic gives the right answer, ≈0% where it gives the wrong one. | 85 | **Describes** the panels. The last two sentences **state the finding**: models behaved as expected *if* they had adopted the heuristics, i.e. near-perfect on entailment and near-zero on non-entailment. | Points to it and states the pattern ("high scores", "almost always correct", "less than 10% in most cases, when chance is 50%"). The model-comparison paragraphs read *rank order* off Fig. 1b in words ("best", "slightly worse", "noticeably less poorly") with **no numbers**. |
| **Fig. 2** (p.7) | Same 2×3 facet layout as Fig. 1b, after augmentation | Augmentation removes the heuristic signature, except for DA where word order is needed. | 15 | **Describes** only | Points to it plus one exception clause; no numbers. The identical layout invites a visual before/after comparison with Fig. 1b. |
| **Table 3** (p.8) | Hybrid table. Rows = 6 withheld subcases, each with heuristic, subcase name, a →/↛ label marker and an example pair. Column = a mini bar chart (MNLI vs MNLI+) with a 50% line. | Transfer is partial: it works for adverbs and NP/Z, and fails or even reverses where the training set holds look-alikes with the opposite label. | 73 | **Describes** (what MNLI+ is). The later sentences explain which rows are "adversarial", an aid to reading rather than a finding. | Names one success (adverbs) and one failure (passives, read off as 0%), and gives a mechanism for the failure. |
| **Fig. 3** (p.8) | 2×2 facets: columns = short / long, rows = entailed / non-entailed, x = MNLI vs MNLI+ (BERT only), 50% line | Augmentation transfers to an external dataset, strongly for short items. | 23 | **Describes** only | Qualitative ("modestly", "dramatically"); no numbers. |
| Table 1 (p.2) | Heuristic / definition / example the heuristic gets wrong | What each heuristic is | 20 | Describes | Defines terms |
| Table 2 (p.3) | Heuristic × 4 example pairs (2 E, 2 N) with the gold label | Items where each heuristic succeeds and fails | 47 | Describes; the **last sentence states the prediction**: a heuristic user would label everything as entailment. | Sets up the prediction that Fig. 1 confirms |
| Inline count table (p.2) | Heuristic × supporting / contradicting counts in MNLI | The training data overwhelmingly support the heuristics | – (no caption) | – | Prose reads 261 and adds 133 (negation) as a further breakdown |

**Numbers in both prose and exhibit**
- 50% chance (the dashed line in Figs. 1–3, Table 3).
- 0% for BERT on passives after augmentation (Table 3).

**Numbers only in exhibits**
- All 4 MNLI accuracies. They appear later only incidentally, in footnote 7.
- All 24 bar heights of Fig. 1b, all 24 of Fig. 2, the 12 Table 3 bars except one, and all 8 Fig. 3 bars.

**Numbers only in prose or the appendix**
- The subcase extremes (39/0, 49/0) come from appendix Tables 7–8, not from any main-body exhibit.
- All human-study numbers (76, 97, 92, 75, 77) are prose-only, with no exhibit.

**Overall design.** Each results paragraph names *one* exhibit and states the pattern; numbers are only for extremes, chance, and humans. Fig. 1 and Fig. 2 share a layout, as do Fig. 3 and the Table 3 mini-charts, so each later exhibit is read against the earlier one without a new legend.

---

## 6. Numbers in prose

**Density**
- §§5–7 contain ≈13 *result* numbers in 2,122 words, ≈**0.6 per 100 words**. Adding setup and sample-size numbers (30,000; 8%; 392,702; 95; 3; 2; 1) gives ≈20, ≈0.95 per 100 words.
- By section:

| Section | Words | Result numbers | Per 100 words | Other numbers |
|---|---|---|---|---|
| §5 | 555 | 6 | ≈1.1 | – |
| §6 | 914 | 6 | ≈0.7 | 4 sample sizes |
| §7 | 653 | 1 | ≈0.15 | 3 setup sizes |

- Three of the five §5 paragraphs and five of the six §7 paragraphs contain **no result number at all**.
- Footnote 7 alone holds 8 numbers: the MNLI side effect is quantified, but kept out of the main line.

**What makes it into prose**
1. **Chance level** as the reference point (50%, and "far below chance").
2. A **bound** instead of a list ("less than 10% in most cases").
3. **Extreme contrast pairs** within one heuristic (39% vs 0%; 49% vs 0%), each paired with an example sentence.
4. A **single striking zero** used as an argument: 0% on subject-object swap, against BERT's known syntactic ability; 0% on withheld passives.
5. **Human headline numbers**, plus one external reference point (92% for humans on MNLI).
6. A **balanced pair**, where the *absence* of a difference is the point (75% vs 77%).

**What stays in exhibits**
- Per-model, per-heuristic accuracies (all of Fig. 1b and Fig. 2), the MNLI accuracies, and the transfer bar heights.
- Comparisons among models are made with graded adverbs (*slightly, noticeably, markedly, moderately, modestly, dramatically, perceptibly above zero, far below chance*), not numbers.

**Statistics.** None: no CIs, p-values, significance tests, error bars or seeds. Percentages are integers. Uncertainty is carried by hedging verbs (*suggest* ×8, *indicate* ×3, *might / may / likely* ×12).

---

## 7. How takeaways are surfaced

- **Headings are topical or questions, not claims.** Section heads: "Results", "Discussion", "Augmenting the training data with HANS-like examples". The run-in bold heads, verbatim:
  - "Comparison of models:"
  - "Analysis of particular example types:"
  - "Independence of heuristics:"
  - "Do the heuristics arise from the architecture or the training set?"
  - "Is the dataset too difficult?"
  - "Transfer across HANS subcases:"
  - "Transfer to an external dataset:"
- **There are no bold lead sentences and no "Finding / Takeaway" boxes.**
- **Takeaways sit in paragraph-final sentences**, typically opened by *Thus*, *These results further suggest*, or *At the same time, these results do suggest*:
  - §5 ¶1 ends with the headline synthesis ("despite their high scores on the MNLI test set" …).
  - §6 ¶5 ends with the architecture-vs-data verdict.
  - §6 ¶9 ends with the verdict on human errors.
  - §7 ¶2 ends with the "use training data that does not support the heuristic" implication.
  - §7 ¶4 ends with the calibrated mixed verdict.
  - §7 ¶6 ends with the "benefits extend beyond HANS" claim.
- **The Fig. 1 caption is itself a takeaway.** Its last two sentences state the finding, so a reader who skims figures gets the result.
- **The prediction is planted earlier.** The Table 2 caption says what a heuristic user *would* do, and the Fig. 1 caption confirms it, so the reader holds the expected pattern before seeing the data.
- **Intro and abstract**:
  - The intro gives a one-sentence result summary (below chance, barely above 0% in most cases).
  - Contributions appear as a prose "First / Second / Third" paragraph, not a bulleted list.
  - The abstract has one result sentence.
- **The Conclusion** restates headline, intervention and external transfer in about 3 sentences.

---

## 8. Sentence-level variety

**Paragraph openings (20 paragraphs)**
- Plain claim about a model or a set of models: 7 (e.g. SPINN best on subsequence; DA and ESIM near zero).
- Concessive "Though / Although …": 3 (§6 ¶1, ¶2; "Crucially, although" in §6 ¶9).
- **Question** as a run-in head: 2 (§6 ¶3, ¶7). One more question arises in §7 ¶1, and an open question appears inside §7 ¶2.
- **Hypothesis then test**: "To test that hypothesis, we …" (§7 ¶2); "To address this, we …" (§7 ¶3).
- Raising an alternative explanation: "The positive results … are compatible with the possibility that the models simply memorized …" (§7 ¶3).
- Evidence-to-inference: "The fact that SPINN did markedly better … suggests …" (§6 ¶4); "Other sources of evidence suggest …" (§6 ¶5).
- Pointer to an exhibit: once (§7 ¶4, "… are shown in Table 3").
- Ordering transition: "Finally, …": 2 (§6 ¶6, §7 ¶5).

**Contrast and concession connectives in §§5–7 (2,122 words)**

| Word | Count | Notes |
|---|---|---|
| however | 3 | §5 ¶1, §7 ¶1, §7 ¶4; each marks a turn in the argument |
| yet | **0** | |
| but | 9 | almost all clause-internal, e.g. "39% … but 0%" |
| while | 1 | |
| whereas | 0 | |
| in contrast | 0 | ("contrast" appears twice as a verb or noun in §6 ¶8–9) |
| instead | 2 | |
| surprisingly | 0 | |
| interestingly | 0 | |
| notably | 0 | |
| crucially | 1 | |
| though / even though | 9 (5 are "even though") | |
| although | 1 | |
| despite | 2 | |
| unsurprising | 1 | §6 ¶1, used to *defuse* a finding |

**Template repetition**
- Little. The closest repeated pattern is the trailing "…, suggesting that …" (3×) and the parallel model-comparison sentences ("X did better / worse than Y on Z cases", §5 ¶3–4).
- There is no "X, yet Y" anywhere, and "However" opens a sentence only 3 times in ≈2,100 words.

**Sentence length**
- ≈67 sentences; mean ≈32 words, SD ≈15; range 4–72.
- Very short sentences sit next to very long ones, e.g. "Such behavior has two possible causes." (6 words) is followed by a 49-word sentence. One whole paragraph (§6 ¶6) is a single 72-word sentence.

**Devices that keep the prose from sounding templated**
1. **The argument is driven by questions and objections.** Paragraphs open by naming a doubt (Is it too difficult? Architecture or data? Did they memorize templates?), so contrast is built into the structure, not added with "however".
2. **Each result is paired with a mechanism sentence.** A result sentence is followed by "This might be due to …" or "suggesting that …", tying the profile to a property of the model (bag-of-words, tree input, word order). The paragraph reads as an explanation, not a list.
3. **Contrast is carried by parallel data plus a minimal pair**, e.g. "achieved 39% on [example] but 0% on [example]". The italic example sentences break the rhythm and make the contrast concrete.
4. **Graded magnitude adverbs replace numbers** (slightly / noticeably / markedly / dramatically). Comparisons vary in wording without numbers piling up.
5. **Alternatives are enumerated and left honestly open** ("two possible causes. First … Alternately …"). A one-sentence confound paragraph sits next to a confident verdict, which varies the epistemic register.
6. **One "Crucially"**, saved for the decisive control (the human label balance).

---

## 9. Results vs Discussion split

**In §5 Results**
- Description plus *local* interpretation: each model's profile gets an immediate architectural explanation (DA has no word order; SPINN's tree input; BERT's word order).
- The headline synthesis sentence.
- The subcase paragraph, which has *no* interpretation; it ends on the data.

**In §6 Discussion**
- Cross-cutting patterns: the heuristics are not architecture-specific; the nesting fails to predict difficulty.
- The causal question (architecture vs training data), argued from the paper's own between-model contrasts *and* external literature.
- An explicit confound.
- **A new experiment, the human study**, placed here because it answers an objection ("Is the dataset too difficult?").

The Discussion is therefore a mix of interpretation and new evidence, not interpretation only.

**In §7 (after the Discussion)**
- A further results section: the intervention and two transfer tests.
- Each test carries its own local interpretation and one hedged implication.
- The paper therefore runs Results → Discussion → Results, with no final Discussion.

**Deferred beyond the results sections**
- The broad methodological implication (test sets drawn from the training distribution are inadequate; a generalization set is needed) is in Related Work §8.3 "Generalization" and in the Conclusions.
- Field-level framing ("there is still much progress to be made") is only in the Conclusions.

---

## 10. Moves we could borrow

1. **State the shortcut's prediction before the data, then confirm it in a caption** (Table 2 caption, p.3, then Fig. 1 caption, p.5).
   - The HANS move: the Table 2 caption says a heuristic user would label every item as entailment; the Fig. 1 caption says the models behaved exactly as that prediction implies.
   - For us: state in Method that a reader answering from its prior would score high on congruent questions and low on counter-prior ones *whatever memory holds*. The main-figure caption then closes with a sentence that the systems behave as that prediction implies.
2. **Split the score by whether the shortcut gives the right answer, in one faceted figure with a reference line** (Fig. 1b, p.5).
   - The HANS move: rows = gold label (shortcut right / shortcut wrong); columns = heuristic; bars = models; chance drawn as a dashed line.
   - For us: rows = congruent vs counter-prior (or prior-guessable vs not); bars = the 12 memory systems; a dashed line at the no-memory reader.
   - Prose then gives only a bound ("below X% for most systems"), and the figure carries the per-system numbers.
3. **One headline paragraph that ends in a single "despite [standard score], [shortcut behaviour]" sentence** (§5 ¶1, p.4–5).
   - The concession is used *once*, where it matters, instead of an "X, yet Y" pattern repeated across paragraphs.
   - For us: "Despite ranking well on [benchmark], memory-poor systems answer counter-prior questions at the reader's no-memory rate." Then stop.
4. **Use the error *pattern* across conditions, not the overall level, as the decisive control** (§6 ¶9, p.7).
   - The HANS move: humans are worse overall but balanced across labels (75 vs 77); models are sharply imbalanced.
   - For us: a system with real memory should show a near-zero congruent-minus-incongruent gap on minimal pairs. The *gap* is the prior's signature.
   - Likewise for abstention: show that score differences among memory-poor systems track abstention rate, not the balance of correct answers across congruent and incongruent items. Introduce this with one "Crucially".
5. **Turn objections into run-in question headings** (§6, p.6).
   - The HANS headings: "Do the heuristics arise from the architecture or the training set?" and "Is the dataset too difficult?"
   - For us: "Are counter-prior questions simply harder?", "Is the gap an abstention artifact?", "Does the prior enter at storage or at answering?"
   - Each opens a paragraph that frames the alternatives, gives the one contrast that separates them, and ends in a verdict. This removes the need for "However" as a paragraph opener.
6. **Explain each system's profile with one property of its design, using graded adverbs instead of numbers** (§5 "Comparison of models", p.5).
   - The HANS move: "SPINN had the best performance on the subsequence cases. This might be due to …"
   - For us: group the 12 systems by memory design (raw-turn retrieval, summarizing store, graph store, abstention policy). Give each group a claim sentence plus a mechanism sentence, and leave per-system numbers to the figure and appendix.
7. **Give subcase heterogeneity as two extreme contrast pairs with the example text inline, and push the full grid to the appendix** (§5 "Analysis of particular example types", p.5; App. C).
   - The HANS move: "39% on [example] but 0% on [example]".
   - For us: show one minimal pair (the congruent and incongruent fact) in italics, with the system's accuracy on each. Put the full fact-type × system table in the appendix.
8. **Test the intervention against the obvious objection and report the mixed result with its mechanism** (§7 "Transfer across HANS subcases", Table 3, p.7–8).
   - The HANS move: withheld subcases rule out memorization. The failure (0% on passives) is explained as the model learning a *new* shortcut, and the paragraph ends in a calibrated verdict: it transfers to some cases but falls back elsewhere.
   - For us: when the prior's influence is removed or reduced (e.g. forced answering, a memory-design change), say where it works, where it swaps one shortcut for another (e.g. more abstention), and keep side effects such as standard-accuracy changes in a footnote, as footnote 7 does.
