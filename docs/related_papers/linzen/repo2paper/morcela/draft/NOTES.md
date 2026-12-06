# NOTES on the draft (main.tex / main.pdf)

Title: *How Much Should We Correct for Length and Frequency? Fitting the Link Between Language Model Probabilities and Acceptability Judgments*

## a. What the repo told me, and what I inferred or decided

### Read directly from the repository
- **Name and goal** (README): MORCELA = "Magnitude-Optimized Regression for Controlling Effects on Linguistic Acceptability". The pipeline: (1) per-token LM probabilities for the Linguistic Inquiry (LI) minimal pairs of Sprouse et al. (2013); (2) unigram estimates; (3) correlations of linking functions (log-probs, SLOR, MORCELA) with human judgments.
- **Models** (`constants.py`): OPT 125M–30B (7 models) and Pythia 14M–12B (9 models). Pythia-14M is the deduplicated variant (README note).
- **Functional form** (`linking_functions.py`): acceptability = (α·lp + β·u + γ)/L^δ + ε, fitted by OLS. Fixed ratios between coefficients are imposed by collapsing the constrained columns into one feature (`FeatureWeightedLinearRegression`). Five-fold shuffled `KFold` CV. Metrics: Pearson r, plus accuracy/precision/recall/F1 after thresholding the target and the prediction at 0, with "unacceptable" as the positive class. There is a grid over δ in [0,1], but `main()` never uses it (δ is fixed at 0 for LP and at 1 otherwise).
- **The five functions** (`eval_linking_functions.py`): LP (raw log-prob, affine map only); SLOR (1:−1 ratio, no offset, δ=1); "MORCELA, beta=1" (SLOR ratio, free offset γ); "MORCELA, gamma=0" (free unigram coefficient, no offset); MORCELA (everything free). The target is the Likert-scale (LS) z-scored rating. Per-model predictions are saved with Pair ID, Grammaticality, and Length, which makes a pairwise analysis possible.
- **Unigram estimation for OPT** (`estimate_unigrams.py`): sample sequences from an empty prompt (BOS only), of length equal to the maximum tokenized stimulus length. Average the model's full next-token distributions over samples and positions (the docstring calls this "Rao–Blackwellized"). Restrict to tokens that occur in the stimuli. Leave the result unnormalized. OPT-30B is used for all OPT models.
- **Scoring** (`get_linguistic_inquiry_probs.py`): each sentence is scored alone. A BOS token is prepended for Pythia (OPT's tokenizer adds one), so every token is scored. L is the number of scored tokens.
- **Data**: `linguistic_inquiry_data.csv` has 725 pairs with LS, ME and FC ratings and the source-article judgment. `pile_unigram_logprobs.json` contains Pile token log-probabilities keyed by decoded token string. It also contains a set of raw byte-level "Ġ…" keys with near-constant floor values, which I excluded.

### Not in the repository (hence placeholders)
There are no LM log-probabilities, no results CSVs, no fitted parameters, no OPT unigram estimates, and no record of the number of samples K. Every LM-dependent number and every directional finding is therefore a `\PH{}` placeholder.

### Code quirks I noticed and how I resolved them
- `LinkingFunction.add` passes five positional arguments to `_fit_slor`, which takes only four. I read the leading `None` as a vestigial parameter. The remaining four (logprob, unigram, offset, δ) give exactly SLOR = (1, −1, 0, 1), which confirms the reading.
- Because of the `do_cross_validate` logic, only the variants with a free unigram coefficient (MORCELA and MORCELA_γ=0) are cross-validated. LP, SLOR, and MORCELA_β=1 are fit in-sample. I state this openly in §3.3 and Appendix B.
- The evaluation script reads `../sprouse_data/sprouse_min_pairs.csv`, not the shipped CSV. I assume the content is the same.
- The token-string bookkeeping (`" ".join(tokenizer.decode(...))`) looks buggy. I describe the intended computation (sum of token unigram log-probs).
- The shipped CSV has one pair whose two sentences are identical strings (34.4.boskovic.3c.*.01), and 11 duplicated sentence strings. I report this in Appendix A.

### My own analyses (scripts in `scripts/`, all run with `python3 -I` on repo files only)
- `data_stats.py`: counts, rating statistics, and length statistics. Also an approximate tokenization (GPT-2-style pre-tokenizer plus greedy longest match against the decoded Pile unigram vocabulary) used for frequency statistics. Output: `scripts/out/data_stats.json`.
- `surface_baselines.py`: no-LM reference predictors, scored with the evaluation protocol (20 random 5-fold splits): surface regressors r = 0.07, binary label r = 0.72 (acc 84.3), ME ratings r = 0.93 (acc 91.9), majority acc 52.9. Also the collinearity r(1/|s|, ū) = −0.21 and r(U, |s|) = −0.98.
- `length_dilution.py`: the within-pair rating gap shrinks with length across phenomena (r = −0.39, 97 phenomena), but not within phenomena (r = 0.03). It also gives human pairwise preference by length relation: 87.7 / 93.1 / 99.3 / 92.4.
- `pair_edits.py`: edit types (148 pure deletions, mostly *that/the/to/for*). In the 243 pairs where the unacceptable sentence is shorter, the acceptable member has the higher ū in 91.8% of them.
- `fig_data.py`: Figure 1.

### What I decided myself
- **Research question**: are SLOR's fixed corrections right for every model, and do the right ones change with scale?
- **Decomposition (Eq. 2)**: lp = β_M·U − c_M + |s|·g, which gives an interpretation of β (frequency sensitivity) and γ (a fixed per-sentence cost, e.g. the first token predicted from BOS alone).
- **Identification argument**: LI ratings are nearly independent of length and frequency (computed by me), so β̂ and γ̂ describe the model rather than the raters.
- **Minimal-pair diagnostic** (Eq. 7 and Table 4). This is not in the repo code, but the saved predictions support it.
- **No-LM reference points** in Table 3.
- **Notation**: I replaced the code's α, β, γ, δ/ε with a, b, β, γ so that β and γ match the variant names in the code.

## b. Framing decisions

- **Title**: a question that names the two quantities at stake, followed by what we do (fit rather than fix). I left the acronym out of the title so the question comes first.
- **Central claim**: SLOR's length and frequency corrections are assumptions about a particular model's probabilities, not constants. They should be fitted per model. MORCELA (two parameters, closed form, contains SLOR) does this, and on LI the fitted values characterise the model.
- **Introduction opening**: a concrete minimal pair from the data. (1a) "It is illegal for one to…" is rated +1.04 and (1b) "*It is illegal one to…" is rated −0.89. The unacceptable sentence is shorter, so raw log-probability favours it. This is generalised immediately with a real statistic: 243 of 725 pairs (33.5%).
- **Section plan and page share** (main text is about 6.8 pages of the 8 allowed):
  - Abstract + §1 Introduction: about 1.3 pages.
  - §2 Linking functions (setup, what SLOR assumes, MORCELA, unigram estimation): about 1.5 pages.
  - §3 Data and evaluation (LI properties, models, protocol, reference points): about 1.2 pages, including Figure 1 and Table 2.
  - §4 Results (main comparison, ablation, scale trends, length-confounded pairs): about 2.0 pages, including Figures 2–3 and Tables 3–4.
  - §5 Discussion: about 0.5 page.
  - §6 Related work: about 0.6 page.
  - §7 Conclusion: about 0.2 page.
  - Limitations: about 0.35 page (not counted toward the limit).
  - Appendices A–D: data details and approximate tokenization; fitting details; full-results placeholder; no-LM references table.
- **Figures and tables, one message each**:
  - Fig. 1 (real data): human ratings do not track length (r = −0.03), yet a third of pairs have a shorter unacceptable member, so raw log-probability is biased.
  - Table 1: the five linking functions as one nested family.
  - Table 2 (real data): LI is graded, nearly independent of length and frequency, and length-confounded within pairs.
  - Fig. 2 (placeholder): the SLOR to MORCELA gap at each model size, i.e. what fixed corrections cost, and how this changes with scale.
  - Table 3 (placeholder LM rows, real reference rows): the main correlations against no-LM references.
  - Fig. 3 (placeholder): fitted β̂ and γ̂ against model size, relative to SLOR's fixed values.
  - Table 4 (placeholder LM rows, real human row): minimal-pair accuracy split by which member is longer, as a diagnostic of the residual bias terms.
- **Writing choices**: results-first wording wherever numbers exist. Every directional finding that depends on LM results is a placeholder, so the text never asserts a direction the repository cannot support. Claims that follow analytically (MORCELA nests SLOR; renormalising the unigram table is absorbed by the intercept) are stated as such.

## c. Placeholders

There are 81 `\PH{}` uses: 32 table cells and 49 in-text. There are also 3 framed figure boxes and 1 framed table box. Grouped by the quantity they stand for:

1. Mean Δr (MORCELA − SLOR) over the 16 models, with its range. Appears in the abstract, intro, §4.1 (mean, min, max), §4.2, and the conclusion.
2. The number of models (of 16) for which MORCELA beats SLOR (intro, §4.1).
3. The min and max of β̂ and the direction of its trend with model size (abstract, intro, §4.3, Fig. 3 caption).
4. Spearman ρ between β̂ and log parameter count, for OPT and for Pythia (intro, §4.3).
5. Whether SLOR's β = 1 lies above, below, or within the fitted range, and which models are closest to it (§4.3).
6. The sign, range (min and max), and Spearman ρ per suite of γ̂ (intro, §4.3).
7. Which relaxation (β or γ) accounts for most of the gain, and the Δr of each restricted variant and of the full model relative to SLOR. Also whether this holds in both suites (intro, §4.2).
8. Mean r of LP, SLOR, and MORCELA over the 16 models (§4.1).
9. The best r and the model that achieves it, whether it exceeds the binary-label reference (0.72), and what that implies about gradience (§4.1).
10. The mean threshold accuracy of SLOR and MORCELA (§4.1).
11. The trend of the SLOR to MORCELA gap with size (Fig. 2 caption).
12. Table 3: r of the 5 linking functions × {OPT mean, OPT-30B, Pythia mean, Pythia-12B} (20 cells).
13. Minimal-pair accuracy of LP, SLOR, and MORCELA on the bad-shorter and bad-longer pairs, which member SLOR's residual terms favour, and MORCELA's asymmetry compared with the human 11.6 points (intro, §4.4).
14. Table 4: minimal-pair accuracy of LP, SLOR, and MORCELA × {shorter, equal, longer, all}, averaged over the 16 models (12 cells).
15. K, the number of sampled sequences for the OPT unigram estimate (§2.4).
16. Whether the β̂ trend is consistent with Oh & Schuler's (2023) account (§5).
17. A one-sentence summary of β̂ and γ̂ versus SLOR and scale, plus mean Δr (conclusion).
18. Framed boxes:
    - Fig. 2: r against model size, two panels (OPT, Pythia).
    - Fig. 3: β̂ and γ̂ against model size.
    - Appendix C: the full per-model table (r, accuracy, and F1 of all five functions; β̂, γ̂, â, b̂).

Every non-placeholder number traces to `scripts/out/*.json` or to the CSV through the scripts above.

## d. Recognition

Yes. The acronym MORCELA and its expansion in the README made me think of a NAACL 2025 paper, I believe titled roughly "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length" (authors I associate with it: Tjuatja, Neubig, Linzen, Hao).

What I recall, vaguely and without numbers:
- It proposes MORCELA as a generalisation of SLOR with learned frequency and length parameters.
- It reports that MORCELA beats SLOR on OPT and Pythia models.
- It reports that SLOR over-corrects, and I think that the optimal frequency correction is smaller for larger models (possibly linked to larger models predicting rare words better in context).

I do not recall its figures, tables, numerical results, section structure, or how it interpreted γ.

Where this may have influenced the draft:
1. §2.2 gives a reason why β_M could fall below one ("when context makes a rare word likely…"). That direction matches my recollection. I added the opposite possibility (β_M > 1) and kept every directional finding as a placeholder rather than asserting it.
2. Choosing model size as the main axis of analysis. The repo's two model suites make this the obvious axis, but the recollection may have reinforced it.

I did not try to reconstruct the paper. The following are my own decisions from the repo evidence, and I do not recall them from the paper:
- the title;
- the decomposition in Eq. 2 and the fixed-per-sentence-cost reading of γ;
- the human-data analyses (independence from length and frequency, the length confound and deletion analysis, length dilution);
- the no-LM reference points;
- the minimal-pair diagnostic (Eq. 7, Table 4).

## Process note
All files were written with shell heredocs (the editor's Write tool was unavailable for this path), strictly inside this task's workspace (`draft/` and `scripts/`). No repository code was executed.
