# COMPARISON: repo-only draft vs. the published paper (NAACL 2025)

- **Draft**: `draft/main.pdf`, "How Much Should We Correct for Length and Frequency? Fitting the Link Between Language Model Probabilities and Acceptability Judgments". It is 8-page ARR format, and its main text uses about 6.8 pages.
- **Real paper**: `real/paper.pdf`, "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length". It is a 9-page camera-ready, and its main text uses about 8.1 pages.

Cause codes used in Part 2:
- **A**: the information was not in the repo.
- **B**: it was in the repo, but I under-used or misread it.
- **C**: a writing or framing choice where the real paper is better.
- **D**: a choice where my draft is equal or better.

---

## 1. Side-by-side comparison

### Title
- **Real**: a broad question about what an LM acceptability judgment consists of, followed by "Rethinking the Impact of Frequency and Length". It frames the paper as a re-examination of how LMs are compared with humans.
- **Draft**: a "how much" question about the size of the corrections, followed by "Fitting the link…". It is more method-centred and narrower.
- Both are question titles. Neither names MORCELA.

### Abstract
- **Real**, in order:
  - The stakes: comparing LM and human linguistic ability through probabilities.
  - The confound: length and frequency affect LM probabilities in ways humans are largely robust to.
  - The gap: prior work applies the same adjustment to every model.
  - The method: MORCELA learns the adjustment.
  - Result 1: it beats SLOR on Pythia and OPT.
  - Result 2: SLOR over-corrects for both length and frequency.
  - Result 3: larger models need less frequency adjustment, although every model still needs a substantial amount.
  - Last sentence: an *explanation*. Larger models are less susceptible to frequency because they predict rare words in context better.
  - The abstract contains no numbers at all.
- **Draft**:
  - The same problem statement and the same method description.
  - One real data fact: ratings are nearly uncorrelated with length and frequency (|r| ≤ 0.07), and a third of pairs have a shorter unacceptable member.
  - Placeholders for Δr, the β̂ range and the β̂ trend.
  - Last sentence: a side contribution, the unigram estimator.
  - Net: same claims in form, but no directional findings. It ends on a tool rather than on an insight.

### Introduction, move by move

| # | Real paper | My draft |
|---|---|---|
| 1 | Big question: are LM probabilities compatible with linguistic theory and human processing? | Concrete minimal pair: "It is illegal (for) one to criticize the government" (ratings +1.04 and −0.89). The bad sentence is shorter. Then a generalisation: 243 of 725 pairs (33.5%). |
| 2 | What acceptability judgments are, how they are elicited, and why linguists use them. Points to Fig. 1 (graded examples). | SLOR and its two fixed assumptions (weight 1 on the unigram term, no per-sentence cost). |
| 3 | A linking theory is needed. The probability-vs-grammaticality debate (Quine, Chomsky, Pereira, Norvig). Lau et al.'s hypothesis that probability reflects acceptability modulo length and frequency. SLOR was best for n-gram and RNN models. The questions: is the model-agnostic transformation right, and is it right for every model? | MORCELA defined, with β and γ, nesting SLOR. |
| 4 | "In this work": SLOR may severely underestimate correlations. MORCELA, with the results listed (beats SLOR; larger models correlate better; larger models are more robust to length and frequency; the rare-word explanation). Ends with the recommendation that controls be per model. | Identification argument: ratings are independent of length and frequency in LI, so β̂ and γ̂ describe the model. |
| 5 | — | Bulleted findings (all placeholders), plus the estimator and the assumptions analysis. |

### Research question and named hypotheses
- **Real**: are SLOR's model-agnostic transformations appropriate, and constant across LMs? One explicitly named hypothesis, in §5: LMs that predict rarer tokens in context better are more robust to frequency effects. It is tested with a new measurement (Fig. 5).
- **Draft**: the same research question. The β_M < 1 argument appears in §2.2 together with its opposite. It is not tested, because the data needed are not in the repo.

### First concrete example
- **Real**: Fig. 1, top right of page 1. Three LI sentences labelled acceptable (1.19), borderline (0.00) and unacceptable (−1.11). Its purpose is to show what a gradient z-scored judgment is.
- **Draft**: an in-text minimal pair in the first paragraph. Its purpose is to show the length handicap.
- Coincidence: both use the "…for one to…" phenomenon. I took mine from the first rows of the CSV.

### Contributions
- **Real** (implicit, in intro paragraph 4):
  1. MORCELA beats SLOR, by up to +0.17 r.
  2. SLOR over-corrects: β < 1 and γ > 0 for every model.
  3. Scale trend: β falls and γ rises as models correlate better.
  4. A mechanism: rare-word prediction in context.
  5. A recommendation: control per model.
  - The unigram estimator ("unigrahams") is in an appendix, with a proof of unbiasedness.
- **Draft**:
  1. MORCELA plus an analysis of SLOR's assumptions.
  2. Real-data analysis of LI: independence from length and frequency, the length confound, deletions.
  3. A scaling study (placeholders).
  4. The estimator, in the main text.
  5. A minimal-pair diagnostic (Eq. 7, Table 4).

### Section order and page share (as a proportion of the main text)

| Section | Real (≈8.1 p) | Draft (≈6.8 p) |
|---|---|---|
| Abstract + Intro | ≈1.5 p (18%) | ≈1.3 p (19%) |
| Method (MORCELA; real includes "Prior work: SLOR") | ≈0.9 p (11%) | ≈1.5 p (22%), including the assumptions analysis and the estimator |
| Setup (models, unigram estimation, data, fitting and evaluation) | ≈0.9 p (11%) | ≈1.2 p (18%), including Fig. 1 and Table 2 on the data |
| Results (vs. SLOR, ablation, parameter trends) | ≈2.0 p (25%); page 5 is almost entirely two figures | ≈2.0 p (29%), including minimal-pair Table 4 |
| Explanatory analysis (rare-word prediction) | ≈1.0 p (12%) | — |
| Discussion (real: related work folded in, in three subsections) | ≈1.3 p (16%) | ≈0.5 p (7%) |
| Related work | (inside Discussion) | ≈0.6 p (9%) |
| Conclusion | ≈0.4 p (5%) | ≈0.2 p (3%) |
| Limitations / Ethics | short / short | longer / none |

### Figures and tables (main text)

| Real | Shows | Message | Draft counterpart |
|---|---|---|---|
| Fig. 1 | 3 LI sentences with scores | Judgments are gradient z-scores | Table 2 (stats on gradience); no example figure |
| Fig. 2 | r vs. log model size for LP / SLOR / MORCELA, Pythia and OPT panels, with a split-half ceiling line (0.860) | MORCELA beats SLOR everywhere, by up to +0.17, and the gap grows with size | Fig. 2 placeholder (same design, but with a label oracle at 0.72 instead of a ceiling) and Table 3 |
| Fig. 3 | Ablation curves: MORCELA, β=1, γ=0, SLOR | Freeing γ gives most of the gain; β adds more for larger models | Merged into Table 3 rows; §4.2 text |
| Fig. 4 | Fitted γ (top) and β (bottom) vs. **correlation** (Pythia, numbered points) | γ > 0 and rising, β < 1 and falling, as models fit humans better | Fig. 3 placeholder: β̂, γ̂ vs. **model size** |
| Fig. 5 | Slope of conditional log-likelihood on unigram log-prob (Pile test set) vs. correlation and vs. β | Better rare-word prediction goes with higher correlation and lower β | none |
| (no main-text tables) | | | Table 1 (function family), Table 2 (data), Table 3 (results), Table 4 (minimal pairs by length), Fig. 1 (human ratings vs. length) |

### How results are reported
- **Real**:
  - Pearson r only, as the mean over 5 shuffled CV folds.
  - A split-half inter-group ceiling (r = 0.860).
  - Headline gains as maxima: +0.33 over LP and +0.17 over SLOR (Pythia-6.9B/12B).
  - A 46% relative error reduction with respect to the ceiling.
  - AIC/BIC to justify the second parameter: MORCELA beats MORCELA_β=1 for all models but Pythia-14M.
  - Parameter values fitted on all data. Trends described qualitatively from the figures (no ρ). Per-model β, γ, r in an appendix table.
  - No accuracy or F1, even though the code computes them.
- **Draft**:
  - Planned mean r per suite plus the largest model, Δr mean and range, and Spearman ρ of parameters with size.
  - Threshold accuracy (appendix) and minimal-pair accuracy by length relation.
  - Real no-LM references (surface 0.07, label 0.72, ME 0.93).

### Related work
- **Real**:
  - No standalone section.
  - Prior SLOR work in §2.1; the linguistics debate in the intro.
  - Discussion §6.1: methods for evaluating LMs as psycholinguistic subjects (minimal pairs versus gradient correlation).
  - §6.2: linking functions, a parallel with reading-time regressions that fit covariates per participant, and the log-linear assumption.
  - §6.3: scale. A contrast with reading-time findings, where larger models fit worse, explained by frequency. Also a hypothesis about online vs. offline processing to resolve the "paradox".
  - Related work is *used to interpret results*.
- **Draft**: a standalone §6 with four paragraphs (acceptability, minimal pairs, length corrections in MT and fluency, surprisal and scale), used to *position* the method.

### Discussion
- **Real**: positioning plus a conceptual hypothesis about the online vs. offline paradox.
- **Draft**:
  - Methodological defence: fixed corrections confound model comparisons, fitting is fair, transfer.
  - One paragraph on reading-time scaling, with a placeholder.

### Limitations
- **Real**: about 5 lines. Two families, English only, US AMT raters, n = 1450 is small, and parameter values may change with more data.
- **Draft**: about 25 lines. The above plus:
  - the unigram-source mismatch;
  - document-initial sampling for OPT;
  - the deduplicated Pythia-14M;
  - δ fixed at 1;
  - sentence-level CV folds;
  - approximate tokenization;
  - transfer.

### Conclusion
- **Real**: a recap, then "LMs may be better correlated with human judgments than previously thought". It acknowledges a remaining gap to the inter-annotator ceiling and points to future work on other factors and cognitively plausible training.
- **Draft**: a recap, placeholders, and a per-model fitting recommendation.

### Appendix
- **Real**: model hyperparameters (Table 1), the unigrahams estimator (Algorithm 1 plus a theorem and proof), per-model β, γ, r (Table 2), AIC/BIC tables, and Fig. 6 (ablation parameters).
- **Draft**: data details and approximate tokenization, fitting details, a full-results placeholder, and a no-LM reference table.

---

## 2. Causes of the significant differences

1. **No directional results, no headline numbers, no Fig. 2–4 data.** Cause **A**. The repo has no log-probs, results, or fitted parameters. Placeholders were the only honest option.
2. **No explanatory analysis (real §5 / Fig. 5).** Cause **A**. The repo has no script for the conditional-log-likelihood-vs-frequency slope on the Pile test set. This single analysis supplies the real paper's last abstract sentence, a full section, and its discussion of the reading-time "paradox". It is the biggest structural gap.
3. **Noise ceiling: split-half 0.860 vs. my LS–ME 0.93 and label oracle 0.72.** Cause **A** (per-participant ratings are not in the repo). My proxies were reasonable, but the split-half ceiling is the standard device, and the real paper's "46% relative error reduction w.r.t. ceiling" depends on it. Partly **C**: I should have marked a split-half ceiling as needed from the authors, rather than only substituting.
4. **Pythia scoring without BOS (first token dropped from p, u, ℓ).** Cause **B**. The code supports both options, the evaluation script special-cases the no-BOS file name, and Pythia is known to be trained without BOS. I asserted BOS for both families. This also weakens my proposed mechanism for γ ("the first token is predicted from BOS alone"), which does not apply to Pythia as actually run.
5. **AIC/BIC for the ablation.** Cause **C**. A standard way to justify an extra parameter. I relied only on the CV argument.
6. **Parameters plotted against correlation, not model size (Fig. 4).** Cause **C**. This ties the parameters to model *quality* and sets up the mechanism analysis. Size-only axes would hide OPT's non-monotonicity.
7. **Ablation given its own figure.** Cause **C**, mild. It makes "γ does most of the work, β matters more for larger models" visible at a glance. My table rows would have hidden the size dependence.
8. **Accuracy/F1 and minimal-pair accuracy.** Cause **B** (over-reading). The code computes accuracy/precision/recall/F1, but the README and the paper centre on correlation. I spent table space on metrics the authors did not use. My minimal-pair-by-length table is **D** as an idea: it ties the confound to an interpretable diagnostic. The real paper does not show it, so it is not needed for the story.
9. **Intro opening.**
   - **C**: the real paper opens on the field-level question and the probability-vs-grammaticality debate, and uses a page-1 figure to define gradient judgments for a mixed NLP/cognitive-science audience.
   - **D**: my concrete minimal pair with a real statistic shows the confound faster.
   - A blend would be best.
10. **Data-independence analysis (ratings vs. length and frequency, the length confound, deletions of function words).** Cause **D**. Computed from the repo, and absent from the real paper. It strengthens the claim that the fitted β and γ characterise the model, and it explains why the corrections matter for pairs.
11. **Dataset construction (equal-plausibility minimal pairs, filtering).** Cause **A**. The CSV is already filtered, and the criterion cannot be read off it.
12. **Unigram estimator placement and formality.**
    - **D** for concision: Rao–Blackwell framing, unnormalised estimates absorbed by the intercept.
    - **C** for placement: the real paper keeps it in an appendix with a proof, so the main text stays on the scientific story.
    - The sample size (the paper says n = 10⁵ in the text and 10⁶ in the appendix) and ℓ = 34 are **A**.
13. **Generative decomposition (Eq. 2) and the residual form of SLOR (Eq. 3).** Cause **D**. The real paper has the same algebra (MORCELA = SLOR + (1−β)u/ℓ + γ/ℓ). Mine adds an explicit model of what β and γ estimate and the pair-level Eq. 7.
14. **Related work folded into Discussion and used to interpret.** Cause **C** for this paper, because the reading-time contrast becomes a finding-level discussion. My separate section is conventional but adds less.
15. **Limitations.** Cause **D**. Mine is more specific. The real one is minimal.
16. **Conclusion takeaway ("LMs may be better correlated than previously thought").** Cause **C**. It states the field-level implication. Mine stopped at a methodological recommendation.
17. **Model count.** The real text says eight Pythia sizes (70M–12B), but its tables include 14M. **A/D**: I followed the code (9 models), and the paper is internally inconsistent here.

---

## 3. Effect of recognition

I recognised the paper from the README acronym. The following similarities may have come from that rather than from the repo, so I discount them:
- **The direction of the β argument.** In §2.2, "when the context makes a rare word likely… β_M below one" matches the real §5 hypothesis almost exactly. A repo-only writer could have derived it, but my emphasis was probably primed. I did add the opposite case and did not assert the result.
- **The Discussion paragraph on reading-time scaling (Oh & Schuler 2023).** The real §6.3 makes the same contrast. Citing that literature is natural for a scaling study, but placing it as a discussion point about frequency was probably helped by recognition.
- **Model size as the main analysis axis, and the β/γ trend figure.** These are mostly dictated by the repo (two suites, fitted parameters), so recognition added little here.
- **Not influenced, in my judgement:** the title wording (different), the SLOR-residual decomposition (falls out of the code's regression), the example sentence (taken from the CSV head), and all the data analyses.

Net: recognition moved my *hypothesis framing* closer to the real paper. It did not move the *results*, because I kept them as placeholders. Lessons below are drawn from the differences, not from these similarities.

---

## 4. Lessons (ranked)

1. **Ask the authors for every analysis that is not in the pipeline.** When the repo contains only the main pipeline (score → fit → correlate), ask for result files and for any follow-up analyses before drafting. Explanatory analyses (here, the rare-word slope study) often carry the abstract's final sentence and a whole section, and a repo cannot reveal them. *General.*
2. **Plan the narrative arc result → ablation → parameter trend → mechanism.** When the method introduces interpretable fitted parameters, the paper should:
   - plot those parameters against model *quality* (correlation), not only size;
   - plan a mechanism analysis that explains their trend.
   The arc is: beats baseline → which parameter matters → what values it takes → why. *General for "parameterised linking/normalisation" papers.*
3. **Get a split-half noise ceiling.** When the target is human ratings, report a split-half inter-participant ceiling and express gains as relative error reduction toward it. If per-participant data are missing from the repo, request them, and label any proxy (such as a cross-task correlation) as a proxy. *General.*
4. **Justify added parameters with AIC/BIC as well as CV.** When a method adds parameters to a baseline, add a model-selection criterion alongside CV and report it per model in the appendix. Reviewers expect it and it is cheap. *General.*
5. **Resolve preprocessing flags from model facts and default code paths.** Examples are BOS tokens and first-token handling. State the choice explicitly, and do not build an interpretation (here, the γ mechanism) on an unverified choice. *General.*
6. **Report the metric the README names.** A code base that computes many metrics is not a specification. Report the metric the README and the evaluation script centre on (here, Pearson r), and do not spend main-text space on secondary metrics unless they carry a message. *General.*
7. **Open with the field question and a page-1 example figure** when writing for a mixed NLP/cognitive-science audience. Open with the field-level question (LMs as models of human judgments), then define the target quantity with a page-1 example figure. Bring in the concrete confound example right after. *Likely general for psycholinguistics-flavoured NLP papers.*
8. **End the abstract and conclusion on the explanatory or field-level takeaway** (e.g., LMs may align with humans better than thought), not on a tool or a side contribution. *General.*
9. **Put secondary methods in an appendix.** Secondary methodological devices (here, the unigram estimator) go in an appendix with pseudo-code and a correctness argument. The main text gets one paragraph. *General.*
10. **Mine the repo's data for descriptive analyses.** These are the only results a repo-only writer can produce, and here they added a real identification argument the published paper lacks (ratings independent of length and frequency; length-confounded pairs). Examples: how the target relates to the confounds, and how confounded the evaluation items are. *General.*
11. **Ask how a subset was filtered.** When the shipped dataset is a filtered subset (725 of the original pairs), ask the authors for the filtering criterion (here, equal semantic plausibility). It belongs in the data section and cannot be inferred. *General.*
12. **Fold related work into the Discussion when prior findings sharpen your results.** Use subsections that each tie prior work to a result. Use a standalone section only for positioning. *Specific to this paper's style, moderately general.*

---

## 5. What a repo alone can and cannot recover

**Recoverable from the repo:**
- The method and its exact functional form, including the SLOR-residual decomposition and the ablation variants.
- The model lists and families, and the dataset and its size.
- The CV protocol and the main metric.
- The unigram-estimation algorithm (but not its hyperparameters).
- The section skeleton (method → setup → main result → ablation → parameter trends).
- The design of the main figures (r vs. size per linking function; parameters vs. size).
- Descriptive analyses of the human data.
- The related-work topics, the limitations about scope, and the general research question.

**Needs input from the authors:**
- All numerical results and the *direction* of every finding: gains, parameter signs and trends, family differences.
- Fitted parameter values.
- The noise ceiling, which requires per-participant ratings.
- Analyses outside the pipeline (the rare-word prediction study and its corpus).
- Sampling hyperparameters (n, ℓ).
- Which preprocessing options were actually used (BOS handling).
- Which metrics were reported, and the AIC/BIC choice.
- Dataset filtering criteria.
- The intended audience and framing (linguistics-debate opening, "better correlated than previously thought").
- The mechanism hypothesis the authors actually tested.
