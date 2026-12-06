# COMPARISON: repo-only draft vs. the published paper

- **My draft:** "Chance by Design: Controlled Minimal Pairs for Evaluating the Syntactic Knowledge of Language
  Models". The main text is about 7.3 of 8 pages.
- **The real paper:** Marvin & Linzen, "Targeted Syntactic Evaluation of Language Models", EMNLP 2018
  camera-ready. The main text is about 8.3 of 9 pages. It has no appendix in the PDF; the Supplementary
  Materials are a separate document.

Cause codes:
- **A**: not in the repo.
- **B**: in the repo, but I under-used or misread it.
- **C**: the real paper's choice is better.
- **D**: my choice is equally good or better.

---

## 1. Side-by-side comparison

### Title
- **Real:** plain and descriptive. It coins a reusable term, "targeted syntactic evaluation".
- **Mine:** a clever headline naming my analytic angle, plus a descriptive subtitle.
- **Cause:** C. In part I avoided the original title on purpose because I recognized the paper, so discount this
  (see §3).

### Abstract
**Real:**
1. A dataset for evaluating the grammaticality of LM predictions.
2. Automatically constructed minimal pairs.
3. Three phenomena.
4. The expectation that the grammatical sentence gets the higher probability.
5. Result: an LSTM LM did poorly on many constructions.
6. Multitask CCG supertagging helped, but a large gap to online human participants remained.
7. Final sentence: the implication, considerable room for improvement over LSTMs.

There is no dataset size and there are no numbers.

**Mine:**
1. Perplexity cannot see rare structure-dependent words.
2. The suite: 163,124 items in 15 configurations.
3. The chance-by-design principle.
4. An exact bound: 5-gram ≤50% on three constructions, 70%/90% on two.
5. The models compared.
6. Final sentence: a placeholder for the headline finding.

**Causes:**
- The headline result: A.
- Spending half the abstract on the design analysis: C. The real abstract sells the resource and one clear
  empirical message, then ends with an implication sentence; my abstract has no implication sentence.

### Introduction, move by move

**Real:**
1. LMs defined; RNNs and LSTMs are dominant and still competitive.
2. Perplexity conflates collocational, semantic and syntactic success. Syntax is especially hard to measure
   with it because most sentences are simple and locally predictable.
3. Proposal: supplement perplexity with minimal pairs. The grammatical sentence should get the higher
   probability.
4. Illustration from concurrent work (Tran et al. 2018): an attention-only LM had better perplexity but three
   times as many agreement errors.
5. Prior targeted evaluation uses corpus sentences, which have limits (pointer to §2). Constructed template
   data give a wider range of phenomena, experimental control and balance.
6. Three LMs and a human experiment, with an inline summary of findings: n-gram near chance, RNN good on simple
   cases but struggling on complex ones, multitask helps, still far below humans. Then the implication.
7. No bulleted contribution list.

**Mine:**
1. A concrete object-relative minimal pair as example (1).
2. A structure-dependence citation.
3. Perplexity rarity argument backed by computed CCGbank counts (object RCs in 1.1% of sentences, etc.).
4. Prior work (Linzen 2016, Gulordava 2018) and the limits of natural sentences.
5. Minimal pairs and templates, with the "chance by design" principle and the across/within example.
6. The exact bounded-context bound.
7. Three contribution bullets.

**Causes:**
- Results summary in the intro: A.
- Tran et al. evidence: A. It is literature, not repo.
- Opening with a concrete, data-backed rarity argument: D. It is more concrete than the real opening.
- The real intro's single empirical narrative (n-gram < RNN < multitask < humans), stated early: C.

### Research question and named hypotheses
**Real:**
- RQ: does an LM's distribution conform to the grammar on structure-sensitive phenomena? How do an n-gram, an
  LSTM and a syntactically supervised LSTM compare with humans?
- Named hypotheses and rationales, attached to individual conditions:
  - dropping "that" removes an overt structural cue and should make the task harder;
  - an inanimate head next to an animate embedded subject reduces similarity-based interference (Van Dyke 2007);
  - an "attractor" may mislead the model;
  - possible heuristics: first noun, "multiple nouns → plural verb", "singular is more frequent";
  - short VP coordination could be solved by a trigram, which motivates the long-VP condition.

**Mine:**
- RQ: what does each test rule out, and how do the models fare?
- I named heuristics (nearest noun, first noun, frequency, bounded context) and proved results about them.
- I read the animacy manipulation as "adds a selectional cue".

**Causes:**
- Animacy rationale: B/A. The repo encodes the manipulation, not the psycholinguistic reason. My reading is
  defensible, but it is not the authors' motivation.
- The real paper's per-condition hypotheses grounded in psycholinguistics: C.

### First concrete example
- **Real:** §2.1, page 2, example (1): simple agreement, *The author laughs / \*The author laugh*. From there,
  numbered examples (1)–(17) build up from simple to complex.
- **Mine:** intro, page 1, example (1): agreement across an object RC.
- **Cause:** D for the hook. Mine motivates the problem immediately. C for the exposition: the real paper's
  graded series of numbered examples is the genre convention and very readable.

### Contributions
- **Real:** implicit: the dataset (~350,000 sentence pairs), the evaluation of three LMs and humans, and the
  case study. No list.
- **Mine:** explicit bullets: the suite, the design analysis (bound, heuristics, nearest-cue observation), and
  the evaluation.
- **Cause:** D. A list is fine. My second bullet is a contribution the real paper lacks.

### Section order and page share (proportions of main text)

| Real (≈8.3 pp) | share | Mine (≈7.3 pp) | share |
|---|---|---|---|
| 1 Introduction | 13% | 1 Introduction | 16% |
| 2 Overview of the approach (grammaticality vs. probability; why full sentences; dataset construction; templates as CFGs) | 12% | 2 Suite (scoring, design principles, constructions, generation; Table 1) | 19% |
| 3 Related work (early) | 6% | 3 What the design rules out (proof, heuristics, frequency; Figs 1–2) | 21% |
| 4 Data set composition (numbered examples per construction, with rationale) | 19% | 4 Models and human judgments | 11% |
| 5 Experimental setup (models, MTurk humans) | 10% | 5 Results (all placeholders; Table 2) | 15% |
| 6 Results (Table 1, perplexity, lexical variation) | 23% | 6 Discussion and limitations | 8% |
| 7 Case study: agreement and object RCs (Table 2) | 9% | 7 Related work (late) | 7% |
| 8 Discussion (incl. the only limitation) | 8% | 8 Conclusion | 3% |

**Summary:**
- The real paper gives ≈32% to results plus case study; I gave 15%.
- It gives ≈19% to linguistically motivated construction descriptions; I gave about 10%, the rest of my §2 being
  scoring and design principles.
- I gave 21% to a model-free design analysis that the real paper does not have.

**Causes:**
- Thin results: A. There were no results in the repo.
- No planned case study: B (see below).

### Figures and tables

**Real:**
- **Table 1:** accuracy per construction (15 rows) for RNN, multitask, n-gram and humans, plus the number of
  *sentences*.
  - Message: n-gram at chance off-local, RNN good locally and poor non-locally, multitask helps somewhat, humans
    well above.
- **Table 2:** accuracy across and within an object RC, split by main × embedded subject number (animate, with
  "that"), for single-task, multitask and humans, with an example sentence per row.
  - Message: the RNNs make attraction errors and show default-number biases. Humans err differently.
- **No main-text figures.** Seventeen numbered linguistic examples do the expository work.
- **Supplementary figures:** word-by-word log-probability plots (A.1–A.3).

**Mine:**
- **Table 1:** suite overview with examples, N, cue distance d, 5-gram bound, nearest-noun and first-noun
  heuristic accuracy.
  - Message: what each test can diagnose before running a model.
- **Figure 1:** an item and its partner.
  - Message: a bounded window is identical across partners, so any n-gram is right on one of two.
- **Figure 2:** achievable accuracy vs. context size.
  - Message: the distance to the nearest number cue, not to the subject, decides reach.
- **Table 2:** results grid. All placeholders except the bound column.
- **Appendix:** lexicon, CCGbank statistics, and two placeholder figures (target-word scoring; attractor ×
  animacy).

**Causes:**
- My attractor × number breakdown exists only as an appendix placeholder. The real paper makes it a section with
  a table. B: `analyze_results.py --mode condensed` emits exactly these per-sub-condition accuracies, and the
  README describes them at length.
- Word-by-word plots: B. The `full` mode prints per-word log probabilities of errors, and the README says this
  is for detecting lexical biases.
- My Figures 1–2 and the design columns of Table 1: D. They are correct, verifiable from the repo, and they
  predict several real results (§2 below).

### How results are reported
**Real:**
- Proportions with two decimals per construction and model.
- Specific numbers quoted in prose (e.g., long VP coordination improving from 61% to 81% with multitask).
- Perplexities: 157.5 / 78.65 / 61.10.
- Per-verb variation (*is/are* 100% vs. *swims* 60%).
- *himself/themselves* vs. *herself* asymmetry (100% vs. 49%).
- Explanations of n-gram behaviour through backoff to unigrams and bigrams.
- "Significantly" is used without a stated test. There are no confidence intervals.
- The NPI row reports a single comparison per construction.

**Mine:**
- Placeholders for all of the above.
- Binomial CI widths.
- A bound column.
- All three NPI comparisons, with frequency direction pre-computed.

**Causes:**
- Numbers: A.
- Not planning per-lexeme and per-anaphor analyses: B. I had both hints: the README's "lexical biases" and the
  gender crossing I noticed. I even found *swims* absent from CCGbank, and it turned out to be the worst verb.
- CIs and the bound: D.

### Related work
- **Real:** early (§3), used to position the dataset:
  - targeted LM evaluation sets (MSR sentence completion, LAMBADA);
  - parser challenge sets for unbounded dependencies;
  - minimal-pair evaluation in captioning (FOIL) and MT (Sennrich);
  - acceptability-judgment work (Lau et al.; Sprouse & Almeida; early NN acceptability; Post 2011;
    Warstadt 2018), stressing "no negative evidence";
  - syntax in LMs (Jurafsky 1995, Roark 2001, Pauls & Klein 2012, RNNG, Enguehard).
- **Mine:** late (§7):
  - neural syntactic evaluation;
  - contrastive and challenge sets;
  - probability and acceptability.
- **Causes:**
  - C: wider positioning against LM benchmarks and the long line of syntactic LMs. The framing that the
    dataset can "underscore the advantage" of syntax-infused models is a better use of related work.
  - A: several citations are post-deadline camera-ready additions (Tran 2018, Warstadt 2018, Kuncoro 2018,
    Ettinger 2018).

### Discussion, limitations, conclusion
**Real Discussion** (no separate conclusion or limitations section):
- Summary.
- RNN sensitivity to lexical items, so representations are not fully abstract.
- Degradation on non-local dependencies.
- Multitask mitigates some of it; conjecture that the benefit grows with less data.
- Contrast with Gulordava et al.'s 81% / 74%.
- One limitation: the NPI contrasts differ in low-level n-gram probabilities, so they are hard to interpret.
- Explicitly not advocating LSTMs.
- Hope for extensions to other phenomena and languages.

The human-comparison stance is set up in §5: humans are not an upper bound; the interest is in comparing errors.

**Mine:**
- "Using the suite" recommendations.
- What accuracy shows.
- Template naturalness.
- Single training run.
- The multitask design (shared output layer, no task indicator).
- Forced choice vs. graded ratings.
- A short conclusion.

**Causes:**
- The real paper's only limitation, NPI frequency confounds, is exactly what my §3.3 predicted before any model
  ran: unigram frequency favours the ungrammatical NPI sentence in every quantifier comparison. D. The real
  paper discovered it post hoc from the n-gram's 6% / 60%.
- The real paper's comparison with prior accuracies and its "humans are not an upper bound" stance: C.

### Appendix
- **Real:** Supplementary Materials, a separate document: full template description, human-experiment details,
  word-by-word plots.
- **Mine:** in-PDF appendices: lexicon, CCGbank statistics, scoring alternative, attractor/animacy placeholder.
- **Cause:** D/neutral. Comparable content. The real paper keeps the full template list out of the PDF.

---

## 2. Significant differences and their causes

1. **Results-driven narrative vs. design-driven narrative.**
   - The real paper's story is the empirical gradient: n-gram < LSTM < multitask << humans; local good,
     non-local bad. Mine is the design analysis plus placeholders.
   - Cause: A for the numbers. C for the decision to make the abstract and intro carry an empirical claim. I
     could have written the abstract and intro *around a slot* for that claim instead of filling the space
     with bound numbers.
2. **The case study is missing.** Per-condition (number × number) accuracies for object RCs became a full
   section and table.
   - Cause: B. `analyze_results.py --mode condensed` and the condition naming (`sing_MS_MV_plur_ES_EV`) are
     built for exactly this. I demoted it to an appendix placeholder.
3. **Lexical-variation analyses are missing** (per verb; *himself/herself*).
   - Cause: B. The README says the `full` mode exists to find lexical biases. The templates cross gender. My own
     vocabulary-coverage script flagged *swims* as absent from CCGbank. I treated gender crossing as something
     that "averages out" instead of something to break down.
4. **Construction descriptions as numbered examples with motivations.**
   - C: the real paper motivates each condition with a heuristic or a psycholinguistic finding and adds
     conditions to block heuristics (long VP coordination because a trigram could solve short coordination).
     My Table 1 is denser but less persuasive as prose.
5. **Animacy manipulation.**
   - Real: plausibility (avoid *the apple laughs*) plus similarity-based interference (dissimilar nouns are
     less confusable). Mine: a selectional cue.
   - Cause: A/B. The intent is not in the repo. I should have flagged it as an author question rather than
     asserting a rationale.
6. **Multitask description.**
   - Real: "sum the two objectives with equal weights", early stopping on the combined loss, supertagging as
     a scaffold.
   - Mine: interleaved batches, a shared output layer aliased onto word units, no task indicator, ~1% of
     tokens.
   - Cause: D for accuracy to the code. But C for presentation: an implementation quirk that may be a bug
     should be confirmed with the authors, not written up as design.
7. **Perplexity framing.**
   - The real paper reports that perplexity *tracked* accuracy, which it calls unsatisfying, and cites partial
     dissociation elsewhere. My intro leaned hard on "perplexity cannot see this".
   - Cause: A for the result. C for hedging. When the result is unknown, the perplexity argument should be
     framed as complementary, not contradictory.
8. **Dataset size.**
   - Real: "~350,000" (actually the 337,072 lines of `all_test_sents.txt`). Mine: 163,124 items and 279,252
     distinct sentences.
   - Cause: D for precision. My count separates items from sentences and notes that across/within share
     sentences. B for not reporting the release-file count readers will see.
9. **The design analysis (Proposition 1, nearest-cue distance, heuristic and frequency profiles).**
   - Absent from the real paper.
   - D: it is correct, and it predicts the real results:
     - the n-gram is exactly 0.50 on object-RC across, long VP coordination and reflexives across RC (the
       bound);
     - 0.50 also where it backs off to unigrams (P2 gives exactly 50%);
     - 0.06 on simple NPIs (frequency favours *most/many*);
     - and the NPI limitation itself.
   - But it took 21% of the space, which would crowd out results in a real submission (C on allocation).
10. **Related work placement and breadth.**
    - C: early, broader, and connected to syntactic LMs.
    - A: some citations postdate the submission.
11. **Human study details.**
    - Real: MTurk; both sentences shown; judge which is more acceptable; not an upper bound.
    - Mine: platform, N and exclusions as placeholders; the same forced-choice reading.
    - Cause: A for the details. My reading of the sampler was right.

---

## 3. Effect of recognition

**Where prior knowledge probably pulled the draft closer:**
- Organizing Results as local → long-distance → NPIs → multitask → humans.
- Including a human column and a perplexity line.
- Confidence that the human task was a side-by-side forced choice.
- Citing Bock & Miller / Wagers / Xiang for attraction and illusory NPI licensing.

Most of these are also recoverable from the repo: `sampler.py`, `main.py --test`, the README. Recognition mainly
added confidence, not content.

**Where recognition pushed the draft away:** I deliberately avoided the original title and term and chose a
different framing, so title and framing differences are partly self-inflicted. They should be discounted when
drawing lessons about titles.

**What came from the repo, not memory:** I had no memory of the numbers, of the case-study table, of the
herself asymmetry or of the per-verb analysis, and none appear in the draft. The similarities in phenomena,
models and construction list come straight from the repo.

---

## 4. Lessons (ranked)

1. **Plan the analysis section from the analysis code's output modes.** When the repo's analysis script has
   output modes beyond overall accuracy (per sub-condition, per-word scores, a factor split such as `--anim`),
   plan a dedicated fine-grained analysis section or case study for the most diagnostic construction: a table by
   condition with an example sentence per row. Do not demote it to an appendix placeholder. *General.*
2. **Plan breakdowns for every crossed factor.** When the design crosses lexical or nuisance factors (verb
   lexeme, pronoun gender, singular/plural, animacy), plan a placeholder breakdown for each. Nuisance factors
   often produce the most striking findings. Treat "it averages out" as a reason to look, not a reason to
   pool. *General.*
3. **Leave room for the results narrative.** Budget about 30–35% of the main text for results plus case study
   in an evaluation/dataset paper. Write the abstract and intro with explicit slots for (a) the empirical
   headline and (b) an implication sentence. Compress any repo-derived analytic contribution to about half a
   page plus one table column, unless it is the main contribution. *General.*
4. **Compute model-free baselines and keep them as supporting analysis.** When the repo contains the full test
   set, compute frequency, heuristic and bounded-context baselines and their provable ceilings. Use them to
   pre-explain baseline-model behaviour and to anticipate confounds: here they predicted the real n-gram
   numbers and the paper's only limitation. *General.*
5. **Ask the authors the questions a repo cannot answer.** Before drafting, get from the authors:
   - all result files (accuracies, perplexities, human data);
   - human-study logistics;
   - unspecified training settings (e.g., smoothing);
   - the hypothesis behind each manipulation (e.g., animacy = similarity-based interference; dropping "that" =
     removing an overt cue);
   - which comparison each table row reports.

   A repo encodes manipulations, not their motivation. *General.*
6. **Present each construction as a numbered example with a rationale.** For linguistic targeted-evaluation
   papers, give each construction a numbered a/b minimal pair, ordered from simple to complex. Give each a
   one-sentence rationale naming the heuristic or psycholinguistic finding it controls for. Use these
   numbered examples instead of decorative figures. *Likely general for ACL linguistics-evaluation papers.*
7. **Confirm surprising implementation details first.** When code shows an unusual implementation detail (here:
   tags predicted through the word softmax with no task indicator), confirm with the authors before writing it
   up. Otherwise describe the method at the conceptual level and put the detail in a footnote or a question
   list. *General.*
8. **Hedge the motivating metric when results are unknown.** When the motivation contrasts the new metric with
   an old one (perplexity), frame the new metric as complementary. The result may show the two agree. Report
   that metric for every model either way. *General.*
9. **Place related work to position the resource.** For a resource paper, put related work early. Position the
   resource against (a) other targeted benchmarks in the same and adjacent tasks, (b) acceptability-judgment
   work and (c) model families the resource could showcase (syntactic LMs). *Likely general.*
10. **Give a reference frame for human results.** When a human study exists, state whether human accuracy is an
    upper bound or an error-comparison reference. Plan a comparison with prior reported accuracies on related
    data (here Gulordava et al.). *General.*
11. **Report sizes in the units of the released files, plus the precise item count.** Quote the line count of
    the main sentence file as well as pairs or triples, so the paper's numbers match what users download.
    *Specific to dataset papers.*
12. **Use a plain, coinable title for a resource or evaluation paper.** A title that names the task can become
    the field's term. *Likely general.* (Discount: my divergence here was partly due to recognition.)

---

## 5. What a repo alone can and cannot give

**Recoverable from the repo:**
- The phenomena, construction list, templates, lexicon and exact item counts.
- Example sentences.
- The scoring rule (full sentence vs. target word; ties) and NPI triple structure.
- Model architectures and hyperparameters; training data source and size (README).
- The CCG data and their statistics.
- The human-task format (forced choice; attention checks).
- The analysis granularity the authors intended (overall / condensed / full; animacy split).
- Model-free properties: frequency confounds, heuristic and bounded-context ceilings, and shared sentences
  across conditions. These even predict some results.

**Needs the authors:**
- Every accuracy and perplexity number, and the human results.
- The headline narrative built from them, and the abstract's implication sentence.
- Which comparison is reported per NPI row.
- n-gram smoothing.
- Human platform, N, payment and exclusions.
- The psycholinguistic rationale for manipulations (similarity-based interference; the "that"-deletion
  hypothesis).
- Post-hoc observations: per-verb variation, the herself asymmetry, word-by-word plots.
- Concurrent motivating literature (Tran et al. 2018).
- The stance on human upper bounds.
- Whether code quirks (the shared output layer) are intended.
- Which analyses the authors consider the paper's centerpiece (here, the object-RC case study).
