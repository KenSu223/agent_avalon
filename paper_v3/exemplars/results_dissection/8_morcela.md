# Exemplar 8: MORCELA (Tjuatja, Neubig, Linzen, Hao; NAACL 2025)

Source PDF: `paper_v3/exemplars/8_morcela_acceptability_NAACL25.pdf` (14 PDF pages; proceedings pp. 2173–2186).
Page numbers below are PDF pages (p.1 = proceedings p. 2173).

---

## 1. Basics

- **Title**: "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length".
- **Venue**: NAACL 2025, long paper (camera-ready, so 9 content pages allowed).
- **Main body length**: about 8.2 pages. It runs from p.1 to the top of p.9; the Conclusion ends about a third of the way down p.9's left column. Limitations, Ethics, Acknowledgments and the References start on p.9. The appendix runs from p.11 to p.14.
- **Paper skeleton**: 1 Introduction (pp.1–2) · 2 MORCELA (method; pp.2–3, includes 2.1 Prior Work: SLOR and 2.2 MORCELA) · 3 Main Experiment (setup; pp.3–4) · **4 Results (pp.4–6)** · **5 Ability to Predict Infrequent Tokens Explains Impact of Unigram Frequency (pp.6–7)** · 6 Discussion (pp.7–8) · 7 Conclusion (pp.8–9).
- **Sections holding results**
  - **§4 "Results"**, from the bottom of p.4 (left column) to the top of p.6 (right column). Subsections: 4.1 "MORCELA vs. SLOR"; 4.2 "Parameter Ablation Study"; 4.3 "Trends in Length and Unigram Frequency Effects Across Models".
  - **§5 "Ability to Predict Infrequent Tokens Explains Impact of Unigram Frequency"**, from p.6 (right column) to the middle of p.7 (left column). This is a follow-up experiment with its own method paragraph, given a top-level section of its own.
  - One result-like number sits in setup §3.4 (p.4): the human split-half ceiling, r = 0.860.
  - §6.3 (p.8) restates the scale findings and interprets them; it reports no new numbers.
- **Share of the body**
  - §4 + §5 take about 3.1 of 8.2 pages (**about 38% of page area**), including Figures 2–5.
  - Counting prose only, the results text is about 1,230 words out of roughly 5,000 body words (**about 25%**).
  - Discussion is about 920 words (about 1.1 pages).
- **Exhibits**
  - **Main body: 5 figures, 0 tables.**
    - Fig. 1 (p.1) shows example stimuli with their scores. It is not a result.
    - Figs. 2–5 (pp.5–7) are all result figures.
  - **Appendix: 4 tables, 1 algorithm, 1 figure.**
    - Table 1: model hyperparameters.
    - Algorithm 1: the "unigrahams" estimator.
    - Table 2: fitted β, γ and r per model.
    - Tables 3–4: AIC, BIC and SSE per linking function, for OPT and for Pythia.
    - Fig. 6: fitted γ and β versus r for the ablated linking functions, for both model families.

Setup facts needed to read the numbers:
- 16 LMs: 9 Pythia models, 14M to 12B (the text says "eight sizes (70M–12B)", but the figures and tables include 14M), and 7 OPT models, 125M to 30B.
- Data: 1,450 sentences from Sprouse et al. (2013), with z-scored 1–7 Likert ratings.
- Metric: Pearson r, averaged over 5-fold CV.
- The method nests the baseline. MORCELA = (p − βu + γ)/ℓ, and SLOR is the special case β = 1, γ = 0. In §2.2 the paper rewrites MORCELA as SLOR plus a "frequency" term (1−β)u/ℓ and a "length" term γ/ℓ, so the fitted parameters can be read directly as SLOR's errors.

---

## 2. Result inventory (reconstructed experiments)

Values marked "≈" are read from the figures; values without it are printed in the paper.

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R0 | Human ceiling: ratings for each sentence split into two random groups, then correlated | Inter-group r = **0.860** | §3.4 text, p.4. Drawn as a blue dashed line in Figs 2–3, and the value is repeated in the Fig 2 caption | Control: the ceiling. It is the denominator of the "relative error reduction" in R2 |
| R1 | Correlation with human ratings vs model size, for three linking functions (log prob, SLOR, MORCELA), in two families | Pythia: MORCELA ≈0.37 (14M) → 0.66 (12B); SLOR ≈0.31 → ≈0.50; log prob ≈0.15 → ≈0.34. OPT is flatter: MORCELA ≈0.60 → 0.65; SLOR ≈0.47 → ≈0.49; log prob ≈0.29 → ≈0.35. No numbers in the prose | Fig 2 (p.5); §4.1 ¶1 (p.4) | Context and generality: the trend rises with size for every function, and the two families show the same ordering |
| R1b | Exception: small OPT models fit human ratings better than Pythia models of the same size | Stated qualitatively only (OPT-125M MORCELA ≈0.60 vs Pythia-160M ≈0.57) | §4.1 ¶1 (p.4); Fig 2 | Scope / exception, settled in the same paragraph with "Nevertheless … similar" |
| R2 | **Headline**: MORCELA vs the baselines, all 16 LMs | MORCELA > SLOR > log prob for every model. Largest gains: **+Δ0.33** over raw log prob and **+Δ0.17** over SLOR (Pythia-6.9B and 12B). Relative to the ceiling, the +0.17 is a **46% relative error reduction** from SLOR (≈0.17 / (0.860 − ≈0.50)). The text calls the gain "significant", but no test is reported | §4.1 ¶2 (p.4); Fig 2 (the caption repeats +Δ0.17) | Headline |
| R3 | The gain grows with scale: the MORCELA − SLOR gap widens for larger, better-fitting models | ≈0.06 at Pythia-14M, rising to ≈0.17 at Pythia-12B (read from Fig 2). Interpreted as larger models benefiting more from the extra parameters | §4.1 ¶2 (p.4); Fig 2 | Headline (secondary) / moderator. Also gives the scale story its first appearance |
| R4 | Ablation: fit β only (MORCELA_γ=0, length intercept fixed at 0) | "Little to no gain" over SLOR (≈+0.01 in Fig 3, both families). In App. Tables 3–4 its BIC is sometimes worse than SLOR's (Pythia-14M, 70M, 160M) | §4.2 ¶2 (p.4); Fig 3 (p.5) | Mechanism (which component matters). Effectively a null for β on its own |
| R5 | Ablation: fit γ only (MORCELA_β=1, unigram weight fixed at 1) | Matches full MORCELA for the smallest Pythia models (14M–160M, where the lines overlap). The gap to full MORCELA grows with size (≈0.03 at Pythia-12B; ≈0.02–0.045 across OPT) | §4.2 ¶2 (pp.4–5); Fig 3 (p.5) | Mechanism: γ carries most of the gain, and β adds more as models grow |
| R6 | Model selection: is the extra β worth its degree of freedom? (AIC, BIC) | Full MORCELA is preferred over MORCELA_β=1 "for all but one LM (Pythia-14M)". In App. Table 4 for Pythia-14M, BIC prefers β=1 (−919.0 vs −914.5) while AIC slightly prefers MORCELA (−935.6 vs −934.8). No AIC/BIC values appear in the body | §4.2 ¶3 (p.5); footnote 4 points to App. C.2 | Control: rules out "the gain is just one more parameter" |
| R7 | Fitted length intercept γ vs the model's correlation with humans (Pythia, all data) | γ > 0 for **every** model, and it rises as fit improves (Pythia γ 8.21 → 11.86, values in App. Table 2 only). Interpretation: dividing by length overcorrects for length | §4.3 ¶2 (p.6); Fig 4 top (p.6) | Mechanism: the *direction* of SLOR's error for length |
| R8 | Fitted unigram coefficient β vs the model's correlation with humans | β < 1 for **every** model, and it falls as fit improves (Pythia 0.896 → 0.645; OPT 0.743 → 0.611, App. Table 2). Interpretation: SLOR overestimates the effect of frequency, and larger models need less frequency correction | §4.3 ¶3 (p.6); Fig 4 bottom (p.6) | Mechanism, and a second headline (it is in the abstract) |
| R9 | The γ/β trends replicate for OPT and for the ablated linking functions | Pointer only ("trends … also hold"); shown in App. Fig 6. In Table 2 the OPT γ is not monotone (12.83–14.27) | §4.3 ¶3 end (p.6); Fig 4 caption → App. C | Robustness / replication, in the appendix |
| R10 | **Explanation test**: do models that fit humans better predict rare tokens better in context? Measured as the slope of per-token conditional log-likelihood against unigram log-probability, on ~100M tokens of the Pile test set, for 9 Pythia models | Slope ≈0.55 (14M) → ≈0.24 (12B), read from the figure. A lower slope goes with higher r and lower β. Verdict: the prediction "largely holds". The relation is not quantified (no r between slope and β; n = 9) | §5 ¶4 (p.7); Fig 5 (p.7) | Mechanism / explanation for R8. Pythia only, because OPT's training corpus is not available |

Notes on accuracy that matter if we borrow from this paper (do not copy these):
- §5 ¶3 states the prediction as better models having a "steeper positive slope". §5 ¶4 and the Fig 5 caption confirm the opposite: a less positive, lower slope. The paragraph contradicts itself.
- §3.2 says the unigram estimator used n = 100,000 samples; App. B says n = 10^6.
- App. Table 2 lists OPT-350M at r = 0.751, while Fig 2 shows ≈0.62.
- "Significant gain" (R2, R6) is never backed by a test.

**Results that appear only in the appendix**
- App. Table 2: fitted β, γ and CV r for all 16 models (OPT β 0.611–0.743, γ 12.83–14.27; Pythia β 0.645–0.896, γ 8.21–11.86).
- App. Tables 3–4: AIC, BIC, SSE and number of predictors for SLOR, MORCELA_β=1, MORCELA_γ=0 and MORCELA, per model. MORCELA ranks first by BIC everywhere except Pythia-14M.
- App. Fig 6: the γ↑/β↓ trends for OPT and for the γ-only and β-only variants.
- App. B and B.1: a new estimator of a model's unigram distribution ("unigrahams") with an unbiasedness proof. It is a real contribution, mentioned in the body in a single sentence (§3.2).
- App. A / Table 1: model hyperparameters (not a result).

---

## 3. From inventory to section: selection and order

**Grouping.** The 11 results fall into four blocks. Each block answers a question that the previous block raised but could not answer. The result is a **question ladder: whether → which component → in which direction → why**.

1. **§4.1 Whether** the corrected score fits better: R1, R1b, R2, R3. These are the headline plus the scale moderator.
2. **§4.2 Which component** produces the gain: R4, R5, plus the R6 complexity control.
3. **§4.3 In which direction** the baseline is wrong: R7, R8, plus the R9 robustness pointer. The fitted parameters themselves become the findings.
4. **§5 Why** larger models need less frequency correction: R10. This test gets its own top-level section, with a claim-style title and its own operationalization.

**Order logic.**
- Each block ends with something left open, and the next block's first sentence names it:
  - §4.2 opens by asking how much each parameter matters.
  - §4.3 opens by saying that correlations alone cannot show *how* SLOR is wrong.
  - §5 opens by restating §4.3's scale trend and offering one explanation for it.
- The scale theme recurs at every stage, so the section accumulates instead of listing:
  - R3: the gain grows with size.
  - R5: β matters more with size.
  - R8: β falls with size.
  - R10: rare-token prediction explains the fall in β.

**Space given to each result.**
- **Own subsection or section**: the headline comparison (4.1), the ablation (4.2), the parameter-direction analysis (4.3) and the mechanism test (§5, the longest unit at about 440 words).
- **One sentence or less**:
  - the R1b exception ("though to a lesser degree with OPT … Nevertheless … similar");
  - the R6 AIC/BIC control (one sentence, with the per-model numbers pushed to App. C.2);
  - the R9 replication (one sentence plus a caption clause pointing to App. C).
- **Appendix only**: all per-model parameter values, all AIC/BIC numbers, the OPT and ablated-variant parameter plots, and the estimator proof.

**Where controls, replications and nulls sit.**
- The ceiling control (R0) is set up in the method section and then reused visually: a dashed line on every correlation plot, and the denominator of "46%".
- The complexity control (R6) comes right after the ablation it protects, phrased as a natural follow-up question.
- The null (R4: β alone gives nothing) is stated plainly in one sentence and set against R5 with "In contrast". It is never hedged.
- Replications are pointers inside the paragraph or the caption, not their own paragraphs.

---

## 4. Paragraph map of the results sections

"#nums" counts *measured result values* stated in the paragraph. Defaults (β = 1, γ = 0), model names and method settings are listed separately.

| Loc | Function | First sentence (paraphrase) | Last sentence (paraphrase) | #nums | Exhibit |
|---|---|---|---|---|---|
| §4 ¶0 (p.4) | Roadmap / transition | We first compare MORCELA with two baselines, then test what parameterizing frequency or length contributes. | (single sentence) | 0 | none |
| §4.1 ¶1 (p.4) | Evidence (overview) + exception | Fig 2 plots correlation for the three linking functions across Pythia and OPT sizes. | Despite the family difference, the ranking of the linking functions and its change with scale are the same in both families. | 0 | Fig 2 |
| §4.1 ¶2 (p.4) | Claim → evidence → interpretation | With its two learned parameters, MORCELA beats the baselines for every model. | So bigger models, which already fit better, gain more from the extra parameters. | 3 (+Δ0.33, +Δ0.17, 46%) | Fig 2 |
| §4.2 ¶1 (p.4) | Transition (recap → question → design) | The SLOR–MORCELA gap shows SLOR's fixed values are wrong everywhere, especially for big models. | We ablate by freezing one parameter at its SLOR value and fitting the other. | 0 (defaults stated twice) | none |
| §4.2 ¶2 (pp.4–5) | Evidence + null + contrast + scale qualifier | Fig 3 shows the ablations; the two variants are defined. | The γ-only variant matches full MORCELA for the smallest Pythia models, but falls behind as models grow. | 0 | Fig 3 |
| §4.2 ¶3 (p.5) | Ruling out an alternative (overfitting / extra degree of freedom) | Is the extra gain from β worth an extra parameter? | So γ alone helps a lot, but adding β on top of γ is still preferred. | 0 numeric ("all but one LM") | footnote → App. Tables 3–4 |
| §4.3 ¶1 (p.5) | Transition (recap of §4.1–4.2 → limit of that evidence → plan) | The results so far show SLOR's controls are wrong, to a degree that varies by model. | We now examine the fitted β and γ to see whether SLOR under- or over-corrects. | 0 | none |
| §4.3 ¶2 (p.6) | Evidence → interpretation (mechanistic gloss of a sign) | Fig 4 shows the fitted γ and β. | A positive γ offsets the division by length, which on its own favours longer sentences. | 0 (sign only: all γ > 0) | Fig 4 top |
| §4.3 ¶3 (p.6) | Evidence (parallel) → interpretation → robustness pointer | β follows the same correlation trend as γ, but in the opposite direction. | The same trends hold for the other parameterized linking functions (App. Fig 6). | 0 (reference value 1; all β < 1) | Fig 4 bottom; App. Fig 6 |
| §5 ¶1 (p.6) | Recap → hypothesis → intuition | As just shown, frequency matters less as models get better. | A model that uses context to predict rare tokens should need less frequency correction. | 0 | none |
| §5 ¶2 (p.6) | Operationalization (method inside results) | To test this, we need a measure of how well a model predicts rare tokens in context. | The first token of each document is excluded, because Pythia has no BOS token. | 0 (3 method settings: ~100M tokens, window 2048, stride 1024) | none |
| §5 ¶3 (pp.6–7) | Prediction ("if H, we would expect…") | If the hypothesis holds, worse-fitting models should assign rare tokens lower log-likelihood. | On the plot, better models should show a steeper positive slope (the sign is wrong; see §2). | 0 | none |
| §5 ¶4 (p.7) | Verdict + evidence | The prediction largely holds (Fig 5). | Models that predict rare tokens better correlate more with humans and have lower β. | 0 | Fig 5 |

Patterns:
- 13 paragraphs. Only one of them (§4.1 ¶2) carries measured numbers.
- Four paragraphs are pure transitions or design (§4 ¶0, §4.2 ¶1, §4.3 ¶1, §5 ¶2). They make up about a third of the paragraphs, and they are what turns the list of results into an argument.
- Every evidence paragraph is tied to exactly one exhibit.

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words | Caption's first sentence | How the prose uses it |
|---|---|---|---|---|---|
| Fig 1 (p.1) | Three example sentences (acceptable / borderline / unacceptable), each with its mean z-scored rating (1.19, 0.00, −1.11) | What the target variable looks like | 51 | Describes | The intro points to it. Footnote 3 (p.4) uses its 1.19 to explain the unit ("1.19 SD more acceptable than the mean"). Interpreting a unit through a concrete item is a nice touch |
| Fig 2 (p.5, full width) | Line plot, two panels (Pythia, OPT). x = parameters (log scale); y = Pearson r. Three lines (log prob, SLOR, MORCELA) and a dashed ceiling at 0.860 | MORCELA > SLOR > log prob at every size, and the gap widens with size | 41 | Describes. The **last** sentence states the finding ("consistently outperforms SLOR, with up to +Δ0.17") | The prose points to the figure for the pattern and reads off **only the two extreme gains** (+0.33, +0.17). It adds a **derived** number that is not on the figure (46% relative error reduction). **In both prose and exhibit**: +Δ0.17 and 0.860. **Only in the exhibit**: all absolute r values for both families and the per-size gaps |
| Fig 3 (p.5, full width) | Same axes. Four lines: MORCELA, γ-only (MORCELA_β=1), β-only (MORCELA_γ=0), SLOR; plus the ceiling | γ carries most of the gain; β alone adds nothing; β matters more as models grow | 61 | Describes (defines the variants). The second sentence states the finding | The prose reads **no numbers**. It states qualitative relations ("little to no gain", "can reach the performance of", "tends to grow"). Every value lives only in the figure (and in AIC/BIC form in the appendix) |
| Fig 4 (p.6, one column) | Two stacked connected scatterplots. x = the model's CV correlation with humans (not model size); y = γ (top), β (bottom). Points numbered 1–9 by Pythia size | As fit improves, γ rises and β falls; all γ > 0 and all β < 1, i.e. SLOR over-corrects both | 60 | Describes. The second sentence states the finding | The prose states **signs and directions**, never values ("All values of γ are positive", "all values of β are less than the default value of 1"). The values appear only in App. Table 2 |
| Fig 5 (p.7, full width) | Two connected scatterplots. y = slope of log-likelihood vs unigram log-prob; x = correlation with humans (left) and fitted β (right). Points numbered 1–9 by size | Models that predict rare tokens better (lower slope) fit humans better and need less frequency correction | 78 | Describes. The last sentence gives the expected sign and the finding | The prose says the prediction "largely holds" and restates the direction. **No numbers** in prose or caption; slope values (≈0.55 → ≈0.24) only on the axis |

Caption pattern:
- First sentence: what is plotted.
- Last sentence: the finding, often with a "though" qualifier.
- Captions run 41–78 words, so they are mid-length rather than short.

Design choice worth noting: Figs 4–5 use **performance (r) as the x-axis instead of model size**, with size kept as point labels. This makes the explanatory variable a function of fit quality, which is the claim; size is the secondary reading.

---

## 6. Numbers in prose

- **Density.** Across about 1,230 words of results prose there are **3 measured result values** (+Δ0.33, +Δ0.17, 46%), about **0.25 per 100 words**. Counting every numeral (default parameter values, model names, method settings such as 2048/1024/~100M tokens, years in citations) raises it to about 1.6 per 100 words. 12 of 13 paragraphs carry no measured value.
- **What makes it into prose.**
  - The **two extreme gains** at the largest models.
  - One **derived, normalized** number: relative error reduction against the human ceiling.
  - The **ceiling** (0.860, set in the method section).
  - **Universal or sign statements** instead of numbers:
    - "across all models";
    - "all values of γ are positive";
    - "all values of β are less than … 1";
    - "for all but one LM (Pythia-14M)", which names the exception explicitly.
  - Directions ("increases", "decreases", "grows with size").
- **What stays in exhibits or the appendix.** Absolute correlations, per-model gaps, all ablation values, all fitted β/γ values, all AIC/BIC values, and slope values.
- **Statistics.**
  - No CIs, no p-values, no fold variance.
  - "Significant" is used informally twice.
  - Model comparison is justified by AIC/BIC; the values are in the appendix only.
  - The §5 relationship (n = 9 models) is argued visually ("largely holds"), not with a coefficient.
  - This light statistical touch is tolerable here because every effect is monotone and visible across 9 + 7 models. It would not be safe for us to copy.

---

## 7. Takeaways: how findings are surfaced

- **Abstract, intro and conclusion use the same three-step chain.**
  - Abstract: "We first show … Furthermore, we demonstrate … Finally, our subsequent analysis shows …".
  - Intro (pp.1–2): a prose paragraph previews the four findings in the same order as §4.1 → §4.3 → §5. It then ends on a one-sentence practical takeaway: controls for length and frequency should be made *per model*.
  - Conclusion: mirrors the chain and repeats the practical takeaway.
  - There is no numbered contribution list.
- **Headings.** Only one heading is a claim.
  - 4 Results
  - 4.1 MORCELA vs. SLOR (comparison label)
  - 4.2 Parameter Ablation Study (method label)
  - 4.3 Trends in Length and Unigram Frequency Effects Across Models (topic label)
  - **5 Ability to Predict Infrequent Tokens Explains Impact of Unigram Frequency (a full claim as title)**
  - The Discussion headings (6.1 Methods for Evaluating LMs as Psycholinguistic Subjects; 6.2 Linking Functions; 6.3 Impact of Scale on Similarity with Humans) are topic labels.
- **No bold lead sentences and no takeaway boxes.**
- **Takeaways sit at the *start* of the next unit, not at the end of the current one ("recap-as-bridge").**
  - §4.2 opens by stating what §4.1 established.
  - §4.3 opens with "The above results tell us that …" and lists what is now known.
  - §5 opens with "As we have just shown, …".
  - The summary sentence therefore also launches the next question.
- **Subsection endings** are short interpretive or verdict sentences:
  - 4.1 ends with "This suggests that …";
  - 4.2 ends with a "Thus, while …, … is still preferred" verdict;
  - 4.3 ends with a robustness pointer;
  - 5 ends with the verdict sentence.
- **Captions** carry a one-sentence finding (see §5).

---

## 8. Sentence-level variety

**Paragraph openings (13 paragraphs):**
- Exhibit reference: 3 ("Figure 2 shows …", "The results of these ablations are shown in Figure 3 …", "Figure 4 shows …").
- Recap-as-bridge: 3 (§4.2 ¶1, §4.3 ¶1, §5 ¶1).
- Roadmap: 1.
- Plain claim: 1 ("Across all models, the addition … leads to …").
- Question: 1 ("A natural question that follows is whether …").
- Parallel construction: 1 ("Like γ, for … β we see …").
- Operationalization: 1 ("To test this hypothesis, we first need a way to quantify …").
- Prediction: 1 ("If our hypothesis … holds, we would expect …").
- Verdict: 1 ("We find that this prediction largely holds").

**Connective counts.** These come from a script over the results prose of §4 and §5, about 1,230 words, with captions and footnotes excluded.

| Connective | Count | Note |
|---|---|---|
| however | 1 | §4.3 ¶1: "correlation alone does not tell us how" |
| yet | 0 | |
| but | 1 contrastive (+1 "all but one") | §4.2 ¶1, as a question: "But how important …?" |
| while | 2 concessive (+1 temporal) | §4.2 ¶3 "Thus, while …"; §5 ¶1 "while some tokens may be very rare …" |
| whereas | 0 | |
| in contrast | 1 | §4.2 ¶2, setting the β-only null against the γ-only result |
| instead | 0 | |
| surprisingly / interestingly | 0 / 0 | |
| notably | 1 | §4.3 ¶3: "all values of β are less than … 1" |
| (also) nevertheless | 1 | §4.1 ¶1 |
| (also) though | 3 | All are clause-final scope qualifiers ("…, though to a lesser degree with OPT"; "…, though the difference … tends to grow"; "…, though in this case β decreases") |
| (also) thus | 4 | |

Readings:
- About 10 contrast or concession markers in 1,230 words, roughly 0.8 per 100 words.
- None is an "X, yet Y" reversal. Contrast is used for two jobs only:
  - **scope qualification**: ", though …";
  - **setting two results against each other**: "In contrast".
- The paper's real turns are done with **questions and recaps**, not connectives.

**Templates that repeat.**
- ", though [qualifier]" appears 3 times in prose and 2 more times in captions (Figs 3 and 4). It is the paper's tic.
- "Figure N shows …" opens 2 paragraphs (3 with the passive variant).
- So the exemplar is not template-free. Its repeated templates are tied to one function each, though: "though" always narrows scope, and "Figure N shows" always introduces an exhibit. They never carry the main claim.

**Sentence length.**
- About 44 sentences, mean about 28 words, range 11–55, SD about 11.
- Short sentences are used for questions and verdicts ("But how important …?", 15 words; "MORCELA is preferred … for all but one LM", 11 words; "We find that this prediction largely holds", the start of a short verdict).
- Long sentences carry definitions and predictions (55 words in §4.3 ¶1, 54 in §5 ¶3).

**Devices that keep the prose from sounding templated:**
1. **Recap, then the limit of the evidence, then the next question** ("correlation alone does not tell us *how* …"). The paragraph turns on a gap, not on "however, X".
2. **Questions as transitions**, both direct ("But how important …?") and indirect ("A natural question that follows is whether …").
3. **Predict-then-verify triad** (§5 ¶1, ¶3 → ¶4): hypothesis with intuition, explicit expected pattern, then a short verdict sentence ("this prediction largely holds").
4. **Translating a fitted sign into mechanism** (§4.3 ¶2): a positive γ means dividing by length overcorrects; a larger γ raises short sentences' scores and offsets the division. The number becomes a statement about the baseline.
5. **Parallel construction instead of a contrast connective** ("Like γ, for β we see a trend …, though in this case β decreases"), plus a concrete intuition example (chemical-compound names are rare in general but frequent inside a chemistry article).

---

## 9. Results vs Discussion split

**Inside Results (§4–§5):**
- Interpretation *about the metric and the models*:
  - what each fitted sign means for SLOR (it over-corrects length and frequency);
  - that larger models benefit more from the correction;
  - that β matters more with scale.
- The **explanation of the scale trend, run as an experiment**: §5 has its own method, prediction and verdict. The "why" is therefore tested in Results, not speculated about in Discussion.

**Deferred to Discussion (§6):**
- **6.1** Positioning against the minimal-pair / forced-choice paradigm (BLiMP, SyntaxGym). Minimal pairs control length and frequency by construction but lose gradient information.
- **6.2** The analogy to reading-time research, where covariates are fit per participant (MORCELA does this per model). A limitation of the form: the log-linear link is still assumed.
- **6.3** A three-point restatement of the findings (not uniform across models; overestimated by SLOR; trending with scale). A contrast with Oh & Schuler (2023) / Oh et al. (2024), where larger models fit reading times *worse*. An **untested hypothesis** that offline judgments and online reading differ in how much frequency matters.

**Conclusion (§7):**
- The practical recommendation (per-model controls; LMs may correlate with humans better than thought).
- The remaining gap to the human ceiling, as future work.

**Limitations (§8):** English only, two families, n = 1,450.

Rule implied by the split:
- Results interpret each finding locally, as a statement about the metric or the model.
- Discussion handles relation to other paradigms and literatures, plus speculation that was not tested.

---

## 10. Moves we could borrow

1. **Write the corrected metric so that it contains the standard one as a special case, then treat the deviation as a finding** (eq. rewrite in §2.2, p.3; §4.2 ¶1, p.4; §4.3, p.6).
   - MORCELA = SLOR + frequency term + length term, so the fitted values show *how* the baseline errs, and in which direction.
   - For us: write standard accuracy as counter-prior accuracy plus a **prior-credit term** (the share of items the reader can guess, times the reader's prior accuracy on them).
   - Then report the size of that term per memory system as a result: "for k of 12 systems, more than X% of the standard score is prior credit".
   - This turns "the benchmark over-credits" into a signed, per-system quantity.
2. **Floor and ceiling on every plot, and gains as a share of the gap** (§3.4, p.4; dashed line in Figs 2–3, p.5; "46% relative error reduction" in §4.1 ¶2, p.4).
   - For us: draw the reader-prior-only (no-memory) floor and a full-context/oracle ceiling.
   - State each system's gain as the fraction of the floor-to-ceiling gap it closes, under standard vs counter-prior scoring.
   - One derived number of this kind replaces a paragraph of raw accuracies.
3. **Order the results as a question ladder: whether → which component → which direction → why** (§4.1 → §4.2 → §4.3 → §5).
   - For us:
     - (a) Does prior-corrected scoring change what the benchmark says about the 12 systems?
     - (b) What explains the remaining spread among memory-poor systems? Abstention rate.
     - (c) Where does the prior enter? The minimal pairs say at answer time, not at storage.
   - Each subsection should open by naming what the previous one could not settle.
4. **Recap-as-bridge openings instead of "X, yet Y"** (§4.3 ¶1, p.5: "The above results tell us … However, looking at correlation alone does not tell us how …"; §5 ¶1, p.6: "As we have just shown, …").
   - Pattern: one sentence of what is now established, one of what it cannot show, one of what we do next.
   - This removes the need for "however/yet" turns inside evidence paragraphs.
5. **Predict, then verify, in separate paragraphs** (§5 ¶3 → ¶4, pp.6–7).
   - For our minimal pairs: "If the prior entered at write time, congruent and incongruent facts would be stored at different rates; if it enters at answer time, storage rates should match while answers differ."
   - Then give a short verdict sentence pointing to the exhibit.
   - Keep the sign of the prediction consistent: the exemplar contradicts itself here.
6. **Put the explanatory variable on the x-axis and the units as labelled points** (Figs 4–5, pp.6–7: x = fit quality, points numbered by model size).
   - For us: x = abstention rate, y = standard score (and counter-prior score), one labelled point per memory-poor system.
   - The abstention claim then reads off one panel, and the prose can say "the ordering follows abstention" without listing 12 numbers.
7. **Number discipline: universal statements in prose, values in exhibits or the appendix** (§4.3 ¶2–3, p.6: "All values of γ are positive", "all values of β are less than … 1"; §4.2 ¶3, p.5: "all but one LM (Pythia-14M)").
   - For us: "for 11 of 12 systems …", "in every pair …", naming the single exception.
   - Keep explicit numbers for the one or two headline contrasts and one normalized figure.
   - Move per-system tables to the appendix.
8. **Give each control one sentence, placed right after the result it protects, as a follow-up question** (§4.2 ¶3, p.5: is the extra parameter worth it? AIC/BIC says yes; numbers in App. C.2).
   - For us: the obvious alternatives can each get a one-sentence answer next to the relevant result, with the detail in the appendix:
     - counter-prior subsets being smaller or harder;
     - reader choice;
     - judge agreement.
   - Avoid a separate "Robustness" section that reads like a self-audit.
