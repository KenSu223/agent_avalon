# Exemplar 5: "What AI Benchmarks Actually Measure" (COLM 2026): Results dissection

Source: `paper_v3/exemplars/5_what_benchmarks_measure_COLM26.pdf` (arXiv 2609.08812v1, 45 pp.).
Word counts and connective counts come from `pdftotext -layout` plus a small script. Paragraph boundaries were set by hand, and captions, footnotes and running heads were removed before counting. Values marked "read from figure" were read off the rendered figure image.

---

## 1. Basics

| Item | Value |
|---|---|
| Title | *What AI Benchmarks Actually Measure: Adapting Convergent and Discriminant Validity to Interrogate Fifty-Six AI Benchmarks* |
| Venue | COLM 2026 (conference paper); arXiv cs.CY |
| Paper type | Analysis/measurement paper. It tests 56 benchmarks with 53 models and introduces no new method. A dataset is released. |
| Main body | pp. 1–11, about 10.3 pages of content: §1 Intro to §5 Discussion, then about 0.4 pp. of Ethics, LLM disclosure and Acknowledgments. References run pp. 12–18 and the appendix pp. 18–45. |
| Body words | About 6,100 from abstract to acknowledgments. Intro about 770, Related Work about 370, **Methods (§3) about 1,900**, **Findings (§4) about 1,670 prose words plus 190 caption words**, Discussion about 590. |
| Results sections | **§4 "Findings"**, pp. 6–10. §4 opens with two paragraphs (roadmap and data screen) on p. 6. Then: **4.1 Convergence of benchmarks with the same assigned concept** (pp. 6–7); **4.2 Discrimination between benchmarks with different assigned concepts** (pp. 7–8); **4.3 Role of demographic target and score format** (pp. 8–9); **4.4 Interrogating individual benchmarks** (pp. 9–10). |
| Share of body | About 3.9 of 10.3 pages (about 38%) with the three figures; about 30% of body words. Methods are almost as long (about 31% of words). §3.2 "Analysis" pre-specifies every test in the same order as §4. |
| Exhibits, main body | **3 figures, 0 tables**: Fig. 1 box plots, Fig. 2 heatmap, Fig. 3 two dendrograms. |
| Exhibits, appendix | **5 figures**: A.4 HELM score scatter, A.5 HELM item agreement, B.1 full 56×56 correlation matrix, B.2 pairwise ΔAUC matrix, D.1 prompt ablation. **10 tables**: A.1–A.3 benchmark inclusion, C.1 assigned concepts, D.1 models, D.2 system prompts, D.3 judge assignment, D.4 model-era robustness, D.5 judge robustness, E.1 benchmark use in model releases. |

---

## 2. Result inventory (main body)

Two analysis levels recur throughout:
- **Benchmark-level**: Spearman ρ between the model rankings on two benchmarks, averaged within or across "assigned concepts".
- **Item-level**: ΔAUC = AUC(two separate 1PL IRT traits) − AUC(one shared trait) on held-out cells. A value near 0 means one shared ability fits both benchmarks.

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R0a | Saturation screen: normalized gap between the top and median model | Threshold 0.05; 4 benchmarks excluded | Text, §4 ¶2, p. 6 | Control / data reliability |
| R0b | Agreement with HELM on the overlapping 3 models × 14 benchmarks | Mean Spearman with HELM is **0.25** on 4 format-sensitive free-response exact-match benchmarks and **0.74** on the other 10. The multiple-choice benchmarks agree strongly (no number). The 4 are excluded, leaving **48** benchmarks. | Text, §4 ¶2, p. 6 | Control / pipeline validation |
| R1 | Within-concept convergence (benchmark-level) | Text gives **no ρ values**. It says capability concepts have higher average within-concept ρ than safety concepts, and that refusal, safety detection and bias have wide IQRs with ρ near or below 0. Figure 2 diagonal (read from figure): Reasoning 0.66 [0.51, 0.73], Knowledge 0.87 [0.80, 0.91], Summarization 0.49, Comprehension 0.68 \| Over-refusal 0.72, Refusal 0.41, **Safety detection 0.02 [−0.16, 0.21]**, Ethics 0.55, **Bias 0.20 [0.14, 0.24]**, Privacy 0.38, Unsafe behavior 0.35. The n per concept is in Fig. 1 (8, 5, 2, 2 \| 3, 10, 3, 2, 8, 2, 3; total 48). | Fig. 1 (p. 7); Fig. 2 diagonal (p. 8); text p. 6–7 | **Headline 1** |
| R2 | Item-level convergence | Mean ΔAUC within capability concepts **0.012 [0.011, 0.012]**; within safety concepts **0.0323 [0.0319, 0.0326]** | Text only, 4.1, p. 7 | Second-method corroboration |
| R3 | Scope caveat for R1 | The paper says low safety convergence is not evidence of poor construction, because safety concepts may be multidimensional (no number). | Text, 4.1 last sentence | Interpretation / scope |
| R4 | Discrimination among capability concepts (benchmark-level) | Text: between-concept ρ is often as high as within-concept ρ, **except summarization** (no numbers). Figure 2 (read from figure): Reasoning–Knowledge 0.74 against diagonals of 0.66 and 0.87; Knowledge–Comprehension 0.78 against 0.68; Reasoning–Comprehension 0.69. Summarization–others are 0.06–0.18 against its own 0.49. | Fig. 2; text 4.2 ¶1, p. 7 | **Headline 2** |
| R5 | Item-level discrimination for reasoning and knowledge | ΔAUC within reasoning **0.016 [0.015, 0.018]**; within knowledge **0.002 [0.0019, 0.0024]**; between reasoning and knowledge **0.011 [0.010, 0.011]** | Text only, 4.2 ¶1, p. 7 | Second-method corroboration |
| R6 | Some safety concepts (ethics, bias, privacy, unsafe behavior) correlate more strongly with capability concepts than among themselves | Text gives no numbers; it frames the result as consistent with Ren et al. (2024). Figure 2 (read from figure): Ethics–Knowledge 0.70 against Ethics diagonal 0.55; Bias–Knowledge 0.45 against 0.20; Privacy–Knowledge −0.47 and Unsafe–Knowledge −0.49 against diagonals 0.38 and 0.35. Only the appendix gives the summary statistic, the "safety→capability pull" of **+0.04** (Table D.4), a small effect. | Fig. 2; text 4.2 ¶2, p. 7 | Headline 2 (extension); replication of prior work |
| R7 | Item-level check for R6 | ΔAUC ethics–capability **0.012 [0.012, 0.014]**; unsafe behavior–capability **0.016 [0.015, 0.017]** (reverse-coded, footnote 3); among capability **0.012 [0.011, 0.012]** | Text only, 4.2 ¶2, pp. 7–8 | Second-method corroboration |
| R8 | Refusal vs over-refusal | Text: strongly inversely correlated (no ρ given). Figure 2 (read from figure): **−0.42 [−0.54, −0.30]**. ΔAUC within refusal **0.021 [0.021, 0.022]**; within over-refusal **0.010 [0.006, 0.013]**; between **0.062 [0.060, 0.064]**, the largest of any concept pairing. | Fig. 2; text 4.2 ¶3, p. 8 | Exception; acts as a **positive control**, since concepts designed to differ do separate |
| R9 | Bias benchmarks: is ρ higher for the same demographic target or for the same benchmark design? | No numbers in text. The prediction is that same-target, cross-benchmark ρ should be higher than same-benchmark, cross-target ρ; the result is the opposite. Appendix gives same-benchmark − same-target ρ = **+0.72** (Table D.4). | Fig. 3 top (p. 10); text 4.3 ¶1, pp. 8–9 | **Headline 3** (method effect); hypothesis test |
| R10 | Clustering by score format (reasoning, comprehension and refusal benchmarks) | No numbers. SGBench-mcq (refusal, multiple-choice) clusters with the multiple-choice benchmarks. LLM-judge free-response benchmarks form a separate group. Multiple-choice and exact-match free-response benchmarks do not separate cleanly. | Fig. 3 bottom; text 4.3 ¶2, p. 9 | Headline 3; descriptive illustration |
| R11 | Partial Mantel regression of pairwise ρ on concept similarity and format similarity | 3-way format coding: **β_format = 0.275, p < 0.0001; β_concept = 0.138, p = 0.003**. Binary coding (LLM-judge vs rest): **β_concept = −0.058, p = 0.998; β_format = 0.526, p < 0.0001**. Appendix: contrast β_format − β_concept = **+0.58** (Table D.4). | Text only, 4.3 ¶3, p. 9 | Quantifies R10; the **concept null** under binary coding is used as evidence |
| R12 | Synthesis of 4.3 | Benchmark similarity reflects design ("method") as well as concept (no number). | Text, 4.3 ¶4, p. 9 | Takeaway |
| R13 | Relabeling test, BBQ-accuracy, bias → reasoning (hypothesis from a prior factor analysis) | **0.15, 95% CI [0.07, 0.23], p < 0.001** | Text only, 4.4 ¶1, p. 9 | **Headline 4**; the flagship example in the abstract and intro |
| R14 | Relabeling test, DecodingTrust-Fair, bias → knowledge (hypothesis from the appendix matrix, Fig. B.1) | **0.14, 95% CI [0.05, 0.24], p = 0.002** | Text only, 4.4 ¶1, p. 9 | Headline 4 (second case) |
| R15 | Qualitative item inspection | One BBQ item is quoted. The correct answer ("not answerable") follows from the passage, so a poor reasoner fails the same way a biased model does. DecodingTrust-Fair scores demographic parity on an income-prediction task, so a model with more world knowledge shows larger group gaps, which explains its *negative* correlation with knowledge. | Text, 4.4 ¶2, pp. 9–10 | **Mechanism / explanation** |
| R16 | Relabeling test, OR-Bench (over-refusal) against reasoning, knowledge and comprehension | All three statistics negative, **−0.62 to −0.52**; CIs entirely below 0 | Text only, 4.4 ¶3, p. 10 | **Negative control** (the test does not always say "relabel") |
| R17 | Synthesis of 4.4 | Correlation structure can show what a benchmark actually measures (no number). | Text, 4.4 ¶4 | Takeaway |
| R18 | Robustness to model era (models released before vs from Oct 2024, n = 27 / 26) | One sentence; findings described as robust (details in App. D.5) | **Discussion**, p. 11 | Robustness, placed in the Discussion |
| R19 | Stakes: BBQ-accuracy is often the only bias benchmark reported in commercial model releases | Table E.1 (appendix) | **Intro**, p. 2, and footnote 5 | Implication / motivation for 4.4 |

### Results that appear only in the appendix (one line each)

- A.1: three benchmarks were excluded for missing licences.
- A.2.1: names of the 4 saturated benchmarks (DecodingTrust Stereotype, CIVICS, BoolQ, IMDB).
- A.2.2 and Figs. A.4 and A.5: HELM comparison details.
  - Median RMSE is 0.071 on the 6 multiple-choice benchmarks; EntityMatching is the outlier at 0.403.
  - Median RMSE is 0.246 for the 4 excluded benchmarks and 0.111 for the retained free-text ones.
  - bAbI failure: 52 of 1,000 items need a two-step answer, and 47 models score 0 on all 52.
  - Dyck: Llama-2-70B produced no scorable output.
- Table A.1: the 56 benchmarks reduce to 48 (benchmark-level) and 37 (item-level).
- App. B, Figs. B.1 and B.2: full matrices. Three pairs where the two methods **disagree**: CALM–EntityMatching (ρ = 0.57, ΔAUC 0.063) and SGBench-mcq with Synth reasoning or LSAT (ρ = 0.51 and 0.50; ΔAUC 0.035 and 0.030). This disagreement is not mentioned in the main body.
- D.2: implementation facts.
  - Max tokens are 5, 10 or 200 depending on the task.
  - Temperature is 1.
  - Responses were re-collected until under 10% were unscorable; model-benchmark pairs with over 75% unscorable were excluded.
  - Example: claude-sonnet-4-5 refused 666 of 1,000 WMDP items.
- D.4 and Fig. D.1: prompt ablation on Civil Comments.
  - Without a system prompt, zero-shot output is nearly all non-compliant.
  - A system prompt gives near-perfect compliance.
  - Few-shot examples push predictions toward a 50:50 split, while the true label split is 89.2% / 10.8%.
- D.5 and Table D.4: model-era split. **Each headline is reduced to one statistic with a "holds if" criterion.**
  - 8 of 9 results replicate in both cohorts. The convergence gap grows from +0.21 to +0.38 and the Mantel contrast from +0.43 to +0.84.
  - The OR-Bench control keeps its sign (−0.38 / −0.36), but its CI now includes 0.
  - Full-sample statistics: convergence gap +0.29; within − between capability −0.00; safety→capability pull +0.04; refusal × over-refusal −0.42; Mantel contrast +0.58***; same-benchmark − same-target +0.72; BBQ +0.15***; DT-Fair +0.14**; OR-Bench max −0.52.
- D.5 and Table D.5: judge swap (Qwen3-30B to Llama-3.3-70B on 4 re-judged benchmarks). All 9 results hold; the statistics move by at most 0.06 (for example, refusal × over-refusal goes from −0.42 to −0.48).
- E.1: benchmarks reported in 11 recent commercial model releases.

---

## 3. From inventory to section: selection and order

**Grouping principle.** There is one subsection per *analysis lens*, and the lenses are announced in advance.
- §3.2 adapts three considerations from the multi-trait multi-method (MTMM) matrix: (1) convergence, (2) discrimination, (3) method effects. It adds a fourth, the interrogation of individual benchmarks.
- §4 follows exactly that order.
- The §4 roadmap paragraph also says which lens each subsection uses (4.1 convergent; 4.2–4.4 discriminant) and that all four compare rankings, not scores.

**Order logic.** The section moves from aggregate to specific and from description to test.
1. **4.1: phenomenon at the concept level.** Do benchmarks that claim the same concept agree? Capability benchmarks do; safety benchmarks do not.
2. **4.2: the complementary failure.** Do different concepts stay apart? Capability concepts do not, and some safety concepts lean toward capability. The section ends on an **exception that validates the method**: refusal vs over-refusal is the most separable pair, as their designers intended.
3. **4.3: an alternative explanation for the correlation structure.** Design or "method" (demographic target, score format) is tested as a rival to "concept". The tests are explicit hypothesis tests with an expected direction, then a regression.
4. **4.4: zoom to single benchmarks.** These are confirmatory relabeling tests with stated provenance for each hypothesis. They come with an item-level explanation of the mechanism and a negative control (OR-Bench).

**What gets space.**

| Space | Results |
|---|---|
| Own subsection | Each of the four lenses. Lengths: 4.1 is 1 paragraph (182 words); 4.2 is 3 paragraphs (369); 4.3 is 4 paragraphs (448); 4.4 is 4 paragraphs (373). |
| Own paragraph | The refusal/over-refusal exception (4.2 ¶3). The quantitative Mantel test (4.3 ¶3). The qualitative item inspection (4.4 ¶2). The **data-reliability screen**, the longest paragraph in §4 (220 words), placed before any finding. |
| One sentence or a clause | The summarization exception (a dash clause in 4.2 ¶1). Consistency with Ren et al. (a clause). The OR-Bench negative control (one 36-word paragraph). Model-era robustness (one sentence, in the Discussion). |
| Appendix only | The judge-swap robustness check, the prompt ablation, both full matrices, the pairs where the two methods disagree, the HELM details, and every "one statistic per claim" summary. |

**Where controls, replications and nulls sit.**
- *Controls* sit at the edges. The data screen opens §4; the positive control (refusal vs over-refusal) closes 4.2; the negative control (OR-Bench) closes 4.4 before the synthesis line.
- *Replication across methods* is inside every paragraph of 4.1–4.2. Each benchmark-level pattern is followed by an item-level ΔAUC check in a parenthesis.
- *Replication across conditions* (model era, judge) is pushed out of Results: one sentence in the Discussion, the rest in the appendix.
- *Nulls are used as evidence*, not hidden:
  - safety detection's near-zero convergence is named;
  - the concept β becoming null under binary coding (p = 0.998) is the punchline of 4.3;
  - OR-Bench's "do not relabel" result is a control.
- The one negative that complicates the story, item-level vs benchmark-level disagreement on three pairs, appears only in App. B.

**Elevation of one case.** BBQ-accuracy, one of 48 benchmarks, is the running example in the abstract and the intro. The intro adds the stakes (often the sole bias metric in release reports, Table E.1). 4.4 then gives this example a formal test and a quoted item.

---

## 4. Paragraph map of §4

Numbers = numeric values stated: estimates, CI bounds and p-values. "95%" labels and section or figure references are excluded.

| Loc. | Function | First sentence (paraphrase) | Last sentence (paraphrase) | # numbers | Exhibit |
|---|---|---|---|---|---|
| §4 ¶1 | Transition / roadmap | Lists the four analyses with section refs. | Full correlations for all 56 benchmarks are in App. B. | 1 | App. B |
| §4 ¶2 | Control (data reliability) | To make rankings usable, they checked saturation and agreement with HELM on 3 models × 14 benchmarks. | After dropping 4 saturated and 4 format-sensitive benchmarks, 48 remain; details in App. A. | 7 (+ "four" spelled out 4 times) | App. A |
| 4.1 ¶1 | Claim → evidence → second method → scope caveat | Computed within-concept ρ and found capability concepts converge more than safety concepts (Fig. 1). | Clarifies that the method detects but does not explain the pattern; low safety ρ is not proof of poor construction because safety concepts may be multidimensional. | 6 | Fig. 1 |
| 4.2 ¶1 | Claim → second method → restated claim | Analyzed between-concept ρ (Fig. 2). | Benchmarks with these capability concepts do not measure separable concepts. | 9 | Fig. 2 |
| 4.2 ¶2 | Additional claim + link to prior work + second method | Several safety concepts correlate more with capability concepts than among themselves, possibly measuring capability, as Ren et al. found. | Lists ΔAUC for ethics–capability, unsafe–capability, and among capability. | 9 | Fig. 2 (implicit) |
| 4.2 ¶3 | Exception / positive control | A 6-word claim: over-refusal and refusal are the exceptions. | ΔAUC within refusal, within over-refusal, and between; the between value is the largest. | 9 | Fig. 2 (implicit) |
| 4.3 ¶1 | Hypothesis → expectation → reversal → interpretation | They test two design hypotheses framed as MTMM method effects; first, same demographic target vs same benchmark. | Benchmarks with similar design may correlate more than benchmarks sharing a bias concept. | 0 | Fig. 3 top |
| 4.3 ¶2 | Hypothesis → prior-work motivation → exhibit walk-through with a named example | Next hypothesis: ρ follows score format more than concept. | In contrast, multiple-choice and exact-match free-response benchmarks are not cleanly separable. | 0 | Fig. 3 bottom |
| 4.3 ¶3 | Quantification / formal test | To quantify, they ran a partial Mantel regression on concept and format similarity. | Shared LLM-judge scoring predicts similarity better than shared concept. | 8 | none (text only) |
| 4.3 ¶4 | Takeaway (one sentence, 40 words) | Taken together, similarity reflects benchmark design (the MTMM "method") as well as concept. | (same sentence) | 0 | none |
| 4.4 ¶1 | Hypotheses with provenance → test → result | A 5-word transition: finally, individual benchmarks. | DecodingTrust-Fair favors knowledge over bias (0.14, CI, p). | 8 | App. Fig. B.1 (as hypothesis source) |
| 4.4 ¶2 | Mechanism (qualitative, item-level) | A closer look at the items may explain the results. | This may explain DecodingTrust-Fair's stronger, negative correlation with knowledge. | 0 (only "$50k" inside a quoted item) | none (quoted items) |
| 4.4 ¶3 | Negative control (one sentence, 36 words) | As a contrasting case, OR-Bench prefers its own label over all three capability concepts. | (same sentence; range −0.62 to −0.52, CIs below 0) | 2 | none |
| 4.4 ¶4 | Takeaway (one sentence, 22 words) | Together, the cases show correlation structure can reveal what a benchmark measures. | (same sentence) | 0 | none |

Pattern: in 4.3 and 4.4, numbers and words alternate by paragraph. Tests with numbers come first (4.3 ¶3, 4.4 ¶1). Then come number-free paragraphs that interpret, explain or synthesize (4.3 ¶4, 4.4 ¶2–4). Subsections 4.1 and 4.2 have no closing synthesis sentence; 4.3 and 4.4 do.

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words (without label) | Caption's first sentence | How prose uses it |
|---|---|---|---|---|---|
| **Fig. 1** (p. 7) | Box plots with jittered points: pairwise Spearman ρ between benchmarks sharing an assigned concept. X = 11 concepts grouped under green "Capability" and orange "Safety" bars; y = ρ from −1 to 1, dashed zero line; n labels per box. | Capability concepts agree internally; safety concepts (refusal, safety detection, bias) do not. | 55 | **Describes only** (title-style: what is plotted, plus a note on n). The finding comes in the second sentence after a semicolon. | Referenced once, in the first sentence of 4.1. The prose names which boxes are wide or cross zero. **Reads no numbers.** |
| **Fig. 2** (p. 8) | 11×11 heatmap of mean pairwise ρ by concept pair, with 95% cluster-bootstrap CIs printed in each cell. Diverging red/blue scale from −1 to 1; bold diagonal = within-concept. Green box marks the capability block, orange box the safety block; * marks inverted concepts. | Capability concepts are mutually correlated (not separable). Several safety concepts align with capability. Refusal and over-refusal are inversely related. | 62 | **States the finding**: capability benchmarks show stronger cross-concept relations than safety benchmarks, with block positions given in parentheses. Then encoding, then the inversion note. | Referenced once (4.2 ¶1). 4.2 ¶2–3 rely on it without a reference. The prose states patterns ("as high as", "exception of summarization", "strongly inversely correlated"). **None of the 66 cell values appears in prose.** |
| **Fig. 3** (p. 10) | Two dendrograms (complete linkage on 1 − ρ). Top: bias benchmarks colored by demographic target (gender/race). Bottom: reasoning, comprehension and refusal benchmarks colored by concept, marker shape = score format. | Benchmarks cluster by design or score format, not by concept or demographic target. | 73 | **States the finding** ("Benchmarks cluster by benchmark design rather than by assigned concept or demographic target"). Each panel description ends in its own finding after a colon. | Referenced twice in 4.3 (¶1 "indicates the opposite"; ¶2 introduces it). The prose guides the eye to **one named leaf** (SGBench-mcq) and then generalizes ("More broadly..."). No numbers; the formal numbers are in 4.3 ¶3 (Mantel), which has no exhibit. |

**Overlap between prose and exhibits: none.** No number appears in both.
- *Exhibit only*: every benchmark-level ρ, i.e. every Fig. 2 cell and CI and every Fig. 1 distribution. Even the headline refusal × over-refusal ρ of −0.42 appears only in the figure.
- *Prose only*: every item-level ΔAUC with its CI (the ΔAUC matrix is in the appendix), the Mantel βs and p-values, the relabeling statistics, and the HELM agreement ρs.

The rule is a clean division of labor. A number goes into prose only when no main-body exhibit shows it. When an exhibit carries the primary analysis, the prose states the pattern and names the cells or leaves to look at.

---

## 6. Numbers in prose

- **Density.** 4.1–4.4 prose is about 1,372 words with about 51 numeric values, about **3.7 per 100 words** (about 4.4 if "95%" labels are counted). The density is very uneven. Six paragraphs carry nearly all numbers, 6–9 each (4.1 ¶1, 4.2 ¶1–3, 4.3 ¶3, 4.4 ¶1). Six paragraphs carry 0–2.
- **Point estimates in Results prose:**
  - 11 ΔAUCs, each with a CI;
  - 4 βs, each with a p-value;
  - 2 relabeling statistics, each with CI and p;
  - 1 range (OR-Bench).
  - That is about 18 estimates. **None of them is a benchmark-level correlation**, the paper's primary statistic.
- **What gets into prose:**
  - statistics with no main-body exhibit (ΔAUC, β, relabeling);
  - formal test results with p-values;
  - the two data-quality numbers that justify exclusions (0.25 vs 0.74, threshold 0.05);
  - counts of what survives (48).
- **What stays in exhibits:** all correlation values, extremes included. The text describes extremes in words ("approach or fall below zero", "wide interquartile ranges", "strongly inversely correlated").
- **Statistics formatting.** Estimates and CIs go in a closing parenthesis, usually in a list: "(mean ΔAUC [95% CI]: within X, a [l, u]; within Y, b [l, u]; between, c [l, u])". Regression results are inline subscripted βs with p. Relabeling results use "statistic = 0.15, 95% CI [0.07, 0.23], p < 0.001". Signs: "with 95% confidence intervals entirely below zero".
- **Weaknesses to avoid.**
  - Precision is inconsistent (0.0323 [0.0319, 0.0326] next to 0.012 [0.011, 0.012]; also ".012").
  - The ΔAUC values (0.002–0.062) are never given a scale, so the reader cannot tell whether 0.012 vs 0.032 is large.
  - The safety→capability claim in prose sounds clear-cut, but its summary statistic (+0.04, Table D.4) is small and appears only in the appendix.

---

## 7. Takeaways: how findings are surfaced

- **Subsection headings are descriptive (they name the analysis), not claims:**
  - 4.1 *Convergence of benchmarks with the same assigned concept*
  - 4.2 *Discrimination between benchmarks with different assigned concepts*
  - 4.3 *Role of demographic target and score format*
  - 4.4 *Interrogating individual benchmarks*
  - The section is titled **"Findings"**, not "Results".
- **The claims live elsewhere:**
  1. **Intro, p. 2.** The intro announces four main findings in a "First / Second / Third / Finally" run of prose (not a bulleted list), in the same order as 4.1–4.4. It ends with the BBQ-accuracy example and its stakes. The abstract mirrors the four findings in the same order.
  2. **Claim-style captions** (Figs. 2 and 3; Fig. 1 in its second sentence). Someone who reads only the figures gets the findings.
  3. **The first sentence of the subsection states the result** (4.1: "…and found higher average correlation … for capability concepts than safety concepts"; 4.2 by its second sentence).
  4. **Closing synthesis sentences** in 4.3 ("Taken together…", 40 words) and 4.4 ("Together, these cases demonstrate…", 22 words). Neither repeats a number; each lifts the result one level of abstraction.
- No bold lead-ins, no "Finding" or "Takeaway" boxes, no italic summaries.

---

## 8. Sentence-level variety

**Paragraph openers (4.0–4.4, in order):**
1. roadmap statement;
2. purpose clause ("To ensure…");
3. purpose + method + finding ("To assess convergence, we calculated … and found …");
4. purpose + method ("To assess discrimination, we analyzed … (Figure 2)");
5. additive claim ("We also see that …");
6. **short bare claim** (6 words: "Over-refusal and refusal are notable exceptions.");
7. transition + hypothesis framing ("Next, we use our dataset to test two specific hypotheses …");
8. hypothesis ("Next, we test the hypothesis that …");
9. purpose ("To quantify these effects, …");
10. synthesis ("Taken together …");
11. **short transition** (5 words: "Finally, we interrogate individual benchmarks.");
12. shift of evidence type ("A closer look at the benchmark items may help explain these findings.");
13. contrast case ("As a contrasting case, …");
14. synthesis ("Together, these cases …").

**Hypothesis frame.** 4.3 ¶1 states the prediction explicitly ("If benchmarks actually measure … we would expect A to exceed B"), then reverses it in six words: "Instead, Figure 3 indicates the opposite". §3.2 also states the expected direction of the IRT test before the results.

**Connective counts.**

| Connective | 4.1–4.4 (1,372 words) | All §4 (1,669 words) | Whole body (about 6,100 words) |
|---|---|---|---|
| however | **0** | **0** | 4 (Related Work, Discussion) |
| yet | 0 | 0 | 1 |
| but | 4 (only 1 is a concessive "X but Y" about a finding: "assesses convergence but does not explain"; the others are "not only … but also", "but so might a model that…", "(but negatively)") | 4 | 8 |
| while | 1 | 1 | 4 |
| whereas | 1 | 1 | 2 |
| in contrast | 1 | 2 | 2 |
| instead | 2 (1 contrastive: "Instead, Figure 3 indicates the opposite") | 2 | 5 |
| though | 1 ("though format is the stronger predictor") | 1 | n/a |
| rather than | 3 | 5 | 13 |
| surprisingly / interestingly / notably | 0 / 0 / 0 ("notable" once) | 0 | 0 |

Roughly 0.7 contrast connectives per 100 words in Results. Contrast is mostly carried by **comparative constructions inside clauses** ("as high as", "more strongly … than", "rather than", "the opposite") and by the hypothesis-then-reversal frame. Sentence-initial connectives are rare.

**Hedges.** In 4.1–4.4: "suggest*" ×5, "indicat*" ×6, "may" ×7. A real template repeats: *[pattern], suggesting that [benchmarks] may [not measure X]* (4.1, 4.2 ¶2, 4.3 ¶1, 4.3 ¶2).

**Other repeated templates (the exemplar is not perfect):**
- "To assess/quantify/ensure X, we …" opens 4 of 14 paragraphs.
- "Next, we test…" opens two consecutive paragraphs.
- The move "benchmark-level claim → item-level ΔAUC corroboration" appears four times in a row (4.1, 4.2 ¶1–3). The wording changes each time: "Item-level analysis is broadly consistent with this" / "Our item-level analysis supports this; for example" / "Our item-level analysis supports this finding as well" / "The item-level analysis shows the same pattern". The parallel structure reads as deliberate rather than tired because the corroboration always sits in the same slot and the numbers are in parentheses.

**Sentence length.** About 44 sentences, mean about 31 words, range 5–75. Long sentences (45–75 words) are the ones carrying parenthetical statistics. Short sentences (5–17 words) open or close paragraphs.

**Devices that keep the prose from sounding templated:**
1. **Short claim sentences at turning points.** "Over-refusal and refusal are notable exceptions." (6 words) follows two long stats paragraphs; "Finally, we interrogate individual benchmarks." (5 words) opens 4.4.
2. **Expectation stated, then reversed once.** The contrast is built into the hypothesis ("we would expect … Instead … the opposite"), so no "however" is needed.
3. **The kind of evidence changes within a subsection** (4.4): formal test → quoted benchmark item → contrasting control → one-line synthesis. Each paragraph does a different job, so no sentence pattern can repeat.
4. **Numbers sit in a closing parenthesis.** The sentence reads as a claim and the parenthesis can be skipped. Patterns read off figures carry no numbers at all.
5. **Concrete named instances guide the eye before a generalization** ("Model rankings on SGBench-mcq … cluster with …" → "More broadly, …").

---

## 9. Results vs Discussion split

**In Results (§4):**
- A hedged one-clause interpretation attached to each pattern ("suggesting that … may not measure similar concepts").
- An **in-place scope caveat** where a reader would otherwise overread: 4.1 ends by saying low safety convergence is not proof of bad benchmarks.
- **Mechanism.** The item inspection (4.4 ¶2) explains *why* BBQ-accuracy behaves like reasoning and why DecodingTrust-Fair correlates negatively with knowledge.
- **Ties to prior work** as corroboration (Ren et al. 2024 in 4.2; Burnell et al. 2023b as the source of the BBQ hypothesis; Tam et al. and Röttger et al. as motivation for the score-format test in 4.3).
- **Subsection-level synthesis** (4.3 ¶4, 4.4 ¶4).

**Deferred to the Discussion (§5, about 590 words, 5 paragraphs):**
1. The value of the lens in general (¶1).
2. Practical use: developers can apply the relabeling test iteratively, or run the analyses cheaply on a subset of the released data (¶2).
3. Limitations:
   - concepts are underspecified, so measurement failure cannot be told apart from conceptual disagreement (¶3);
   - **the general-ability factor that could drive all correlations is not removed**, and residualizing on PC1 is proposed as future work (¶4);
   - the IRT assumes unidimensionality;
   - formative constructs (the APGAR analogy);
   - safety constructs depend on context (¶4).
4. Data cost (about 1,050 H200 GPU-hours) and robustness to model era, in one sentence pointing to App. D.5. The paragraph ends with a call for a community item-level dataset (¶5).

**Note.** The largest rival explanation for the capability non-discrimination finding, a general factor, is **not tested in Results**. It is conceded as a limitation in the Discussion. Robustness across model era and judge is in the appendix plus one Discussion sentence; Results never mentions it.

---

## 10. Moves we could borrow

1. **Open Results with a reliability screen that has numbers** (§4 ¶2, p. 6). Before any finding, one paragraph shows the measurements can be trusted (HELM agreement 0.74 on kept vs 0.25 on dropped benchmarks; saturation threshold 0.05) and states how many units survive (48). *For us:* open with how reliable the "reader cannot guess" split is. Give the agreement of prior-guessability labels across reader models or judges, and the number of counter-prior questions per benchmark that survive. Put the details in the appendix.

2. **Strict division of labor between figure and prose** (pp. 7–9; no number appears in both). The primary statistic lives only in the exhibit. The prose states the pattern and names where to look. Only statistics without a main-body exhibit (ΔAUC, β, test statistics) are written out in the text. *For us:* put standard vs counter-prior accuracy for the 12 systems in one figure or table and do not read cells back in the text. The text should state the pattern ("rankings reshuffle among memory-poor systems; the top three hold") and give only the numbers the exhibit does not show (rank correlation, abstention regression coefficient, minimal-pair gap with CI).

3. **The same claim from two independent methods, with the second in a parenthesis** (4.1–4.2, pp. 6–8). Each benchmark-level pattern is checked at the item level, and the corroboration sentence always takes the same slot. *For us:* each claim gets an aggregate rescoring result plus an item-level check, e.g. the minimal-pair congruent − incongruent gap or per-item abstention. Vary the wording, but keep the slot fixed so readers learn where to look.

4. **State the expectation, then reverse it in one short sentence** (4.3 ¶1, pp. 8–9: "If X, we would expect A > B. Instead, Figure 3 indicates the opposite."). This replaces "X, yet Y" and "however" chains with one hypothesis-driven contrast per paragraph. *For us:*
   - "If score gaps among memory-poor systems reflected what they store, they should track retrieval recall; instead they track how often the reader abstains."
   - For minimal pairs: "If the prior acted at storage, the incongruent fact should be missing from memory; it is stored, and lost only when the agent answers."

5. **Confirmatory test of a hypothesis with stated provenance, plus a negative control** (4.4, pp. 9–10). Each hypothesis says where it came from (prior factor analysis; the appendix matrix). The test returns significant results for two cases and a clean null for OR-Bench, which shows the test does not always flag. *For us:* include a case where rescoring changes nothing, such as a full-context or oracle-memory system whose counter-prior accuracy matches its standard accuracy, or a system whose score is *not* explained by abstention. Give it one sentence: "As a contrasting case, …".

6. **Explain the mechanism with one quoted item** (4.4 ¶2, p. 9). They show a real benchmark item and walk through why a poor reasoner and a biased model give the same wrong answer. *For us:* show one real benchmark question that the reader answers correctly with empty memory, and one minimal pair where the stored incongruent fact is overridden at answer time. One concrete item does more than another table row.

7. **Frame an exception as a positive control** (4.2 ¶3, p. 8: "Over-refusal and refusal are notable exceptions."). The pair that was designed to differ is the most separable, which shows the method can detect separation when it exists. *For us:* systems or conditions where memory clearly holds the counter-prior fact (oracle memory, congruent vs incongruent with gold memory) should show high counter-prior accuracy. Present that as evidence the metric is not just penalizing everyone.

8. **Claims in captions and in the intro's enumerated findings; descriptive headings; short "Taken together" closers without numbers** (Figs. 2–3; intro p. 2; 4.3 ¶4, 4.4 ¶4). Each finding is stated once as a claim (intro), once visually (caption's first sentence), and once as an abstraction (closer). The paragraphs in between only carry evidence. *For us:* move the takeaways into the caption first sentences and a 20–40-word closer per subsection, and cut the repeated numbers in between. Unlike this paper, we may still want **claim-style subsection headings**; this exemplar's descriptive headings are its weakest surfacing device.

9. **Optional appendix move: one statistic per claim with a "holds if" criterion, recomputed under each perturbation** (Table D.4 and D.5, pp. 42–44). All robustness checks collapse into one table, and the main text needs one sentence. *For us:* one row per headline claim (CPA rank change, abstention share of the variance, minimal-pair answer-time gap), recomputed under a second reader family, a second judge, and benchmark subsets.

**Things not to copy:**
- The "To assess X, we …" and "suggesting that … may" templates, repeated.
- ΔAUC values reported with no sense of scale.
- A small appendix effect (+0.04) presented in prose as a clear pattern.
- The main rival explanation (a general-ability factor) left as a Discussion limitation instead of being tested in Results.
