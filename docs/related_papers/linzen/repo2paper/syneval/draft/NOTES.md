# NOTES: "Chance by Design: Controlled Minimal Pairs for Evaluating the Syntactic Knowledge of Language Models"

All computed numbers in the paper come from scripts in `../scripts/` run with `python3 -I` on repo files
(pickles were loaded with a restricted unpickler that refuses any global lookup, `scripts/safeload.py`).
No repository code was executed.

## a. What the repo told me, and what I inferred or decided

### Facts read directly from the repo
- **The suite.** `src/template/Templates.py`, `Terminals.py`, `TestCases.py` and `src/make_templates.py` define
  18 agreement/reflexive templates and 4 NPI templates. `analyze_results.py` pools animate and inanimate
  versions, which gives the 15 constructions of the paper. I used `EMNLP2018/templates/*.pickle` as the suite
  of the paper. Its lexicon differs slightly from the current `Terminals.py` ("security guard", "television show",
  10 inanimate nouns). I did not use `data/templates`, which is a later version with 9 inanimate nouns, "guard"
  and a character-level test file, or `EMNLP2018/old-templates`, an earlier split.
- **Scoring.** `LM_eval.py` writes each sentence with a final period and collects per-word log probabilities.
  `analyze_results.py` compares full-sentence sums by default, or the first differing word (`word_only`).
  The comparison uses strict `>`, so ties count as errors. NPI triples get three comparisons
  (grammatical vs. intrusive, grammatical vs. ungrammatical, intrusive vs. ungrammatical). There is an
  `--anim` split.
- **Models.**
  - The 5-gram is trained with SRILM, order 5.
  - The LSTM LM and the multitask LSTM come from `word-language-model/main.py`, with
    `hyperparameters.txt` and `example_scripts/*.sh`: 2 layers, 650 hidden units, embedding size 200
    (the default, since the scripts do not pass it), dropout 0.2, lr 20 divided by 4 when validation loss
    does not improve, clip 0.25, batch 128, bptt 35, 40 epochs, untied weights, and the best validation
    checkpoint is kept.
  - In the multitask model, CCG batches are interleaved at random with LM batches. The target is the
    supertag of the current word. The output layer is shared and tag ids index the word output units, and
    no input says which task a batch belongs to. I report this honestly in Section 4 and in the limitations.
- **Data.**
  - The README says the training data are the Gulordava et al. (2018) Wikipedia corpus (80M training,
    10M validation tokens).
  - `data/ccg_data` is CCGbank in word/tag format. I inferred sections 02–21, 00 and 23 from the sentence
    counts (39,604 / 1,913 / 2,407) and from the first sentences.
- **Human study.**
  - `src/sampler.py` produces forced-choice pairs. Simple-agreement pairs are oversampled by 5x as an
    "attention check".
  - For NPIs it keeps only the (grammatical, "intrusive") pair.
  - `EMNLP2018/sample_sents.txt` is a sample of its output.
- **What is missing.** The repo has no trained models, no model outputs or accuracies, no perplexities
  and no human data.

### Computed by me
- Item counts (`stats_templates.py`). The partner structure, under which every agreement/reflexive item has a
  number-flipped partner whose sentences differ only before the target, holds for all items
  (`check_pairs.py`).
- From `design_analysis.py`:
  - controller-cue-to-target distances, the bounded-context ceilings, and the nearest-noun and first-noun
    heuristic accuracies;
  - the unigram baseline from CCGbank counts: exactly 50.0% on all 13 agreement/reflexive constructions;
  - the NPI frequency facts: grammatical vs. intrusive (G vs. I) triples are permutations of each other,
    and the unigram model prefers the ungrammatical sentence in every G-vs-U comparison;
  - the NPI licensor distances.
- The across and within object-relative tests share all their grammatical sentences (`shared_g.py`).
  The suite has 279,252 distinct sentences and 162 word types.
- CCGbank statistics (`ccg_stats.py`): relative clauses identified by the relativizer supertag, reflexives,
  "ever", is/are counts. Test-vocabulary coverage (`vocab_cov.py`).
- Binomial CI widths (`binom_ci.py`), Figure 2 (`fig_reach.py`), the lexicon (`lexicon.py`), and a check that
  every example sentence printed in the paper exists in the suite (`check_examples.py`).

### Inferred or decided (not stated in the repo)
- **Research question and story.**
  - The repo is an evaluation suite plus three LMs and a human study. The "chance by design" framing is my
    own reading of the repo's design: matched controls, number balance, lexical crossing, and animate vs.
    inanimate versions.
  - Proposition 1 (the exact chance bound for bounded-context models, made possible by the partner
    structure) and the heuristic and frequency analysis are my own contributions, derived from the
    templates.
- **Interpretations of the design.**
  - "Intrusive" NPI = a misplaced licensor (from `switch_ds` in `make_templates.py`).
  - In the *simple* NPI test the "intrusive" sentence actually has no licensor (the/some), so I named it
    that way.
  - The inanimate versions add a selectional cue (inferred from the predicate lists).
  - The reflexive verbs are past tense and carry no number, so the antecedent is the only cue.
- **Human study.** I describe it as forced choice between the two sentences of a pair, which I inferred from
  the sampler output format. The platform, N and exclusions are placeholders.
- **Scope.** I excluded character-level evaluation: the code supports it, but nothing shows it was part of
  this study.

## b. Framing decisions

- **Title.** "Chance by Design" names the paper's distinctive angle, which comes from the repo's design:
  every shortcut is held at chance on a test or on its matched control. The subtitle says what the paper is
  (controlled minimal pairs, evaluation of LMs' syntactic knowledge). I avoided the title of the published
  paper I recognized.
- **Central claim.** A language model's syntax should be evaluated construction by construction, with minimal
  pairs whose design provably neutralizes frequency, linear-proximity and bounded-context shortcuts. The
  matched-partner design gives an exact, model-free ceiling for n-gram models: 50% on three constructions,
  70% and 90% on two. That ceiling depends on the distance to the nearest *number cue*, not to the subject.
  The empirical model comparison is placeholdered.
- **How the introduction opens.**
  - It starts with a concrete minimal pair, *The author that the ministers like laughs/\*laugh*, then gives
    real rarity statistics from the repo's CCGbank data to argue that perplexity cannot see such words.
  - It then turns to prior natural-sentence evaluation (Linzen et al. 2016; Gulordava et al. 2018) and its
    limits, introduces the chance-by-design principle with the across/within example, and states the exact
    bound.
  - Three contribution bullets close it.
- **Section plan and approximate page share** (main text ≈ 7.3 pp):
  1. Introduction, 1.2 pp
  2. The suite (scoring, design principles P1–P4, constructions, generation), 1.4 pp including Table 1
  3. What the design rules out (Proposition 1 with proof, linear heuristics, frequency), 1.5 pp including
     Figures 1–2
  4. Models and human judgments, 0.8 pp
  5. Results (organized by the question each group of constructions answers), 1.1 pp including Table 2
  6. Discussion and limitations, 0.6 pp
  7. Related work, 0.5 pp
  8. Conclusion, 0.2 pp

  Appendices: A lexicon, B CCGbank statistics, C target-word scoring, D attractor number and animacy.
- **Messages of figures and tables.**
  - Table 1 (the suite): what each construction tests, with an example, its size, and what bounded context
    and linear heuristics can achieve on it before any model is run. No construction is solvable by both
    heuristics except the simple ones, and three are out of a 5-gram's reach entirely.
  - Figure 1 (an item and its partner): why bounded-context models are held at chance. The window is
    identical across partners, so any fixed preference is right on exactly one.
  - Figure 2 (best achievable accuracy vs. context size): constructions that look equally "long-distance"
    differ sharply. Subject relatives and short coordination fall within a 5-gram's reach because of a nearby
    agreeing verb; object relatives, long coordination and reflexives across RCs need 6–7 words of context.
  - Table 2 (results): per-construction accuracy of the 5-gram, LSTM, multitask LSTM and humans next to the
    5-gram bound. All values are placeholders, but the bound column is computed.
  - Table 3: the lexicon. Table 4: the CCG supervision data are small, and object relatives, reflexives and
    "ever" are rare in them.
  - Figures 3–4 are placeholders (see below).

## c. Placeholders (every `\PH{...}` in main.tex; 89 macro uses, plus 2 placeholder figures)

- **Abstract**
  1. `one-sentence summary of the main finding of the model comparison`
- **Section 3.3 (Frequency)**
  2. `relative frequencies of no, few, most, many, the, some in the Wikipedia training data`
- **Section 4 (Models and human judgments)**
  3. `smoothing method and vocabulary settings` (5-gram)
  4. `5-gram perplexity`
  5. `LSTM perplexity`
  6. `multitask LSTM perplexity`
  7. `number of pairs` (human study, pairs per condition)
  8. `number of participants, recruitment and payment`
  9. `exclusion threshold`
  10. `number excluded`
- **Table 2 (results).** 66 cells `\PH{acc}`, each the accuracy (%) of the column system on the row
  construction:
  - 13 agreement/reflexive rows × {5-gram, LSTM, Multitask, Human} = 52 cells. Rows: simple; sent.
    complement; short VP coord.; long VP coord.; across PP; across SRC; across ORC; across ORC no-that; in ORC;
    in ORC no-that; reflexive simple; reflexive sent. complement; reflexive across RC.
  - 4 NPI rows × {5-gram, LSTM, Multitask} = 12 cells. Rows: simple vs. the/some; simple vs. most/many;
    across vs. misplaced licensor; across vs. most/many.
  - Human for the NPI rows "simple vs. the/some" and "across vs. misplaced" = 2 cells. The other two NPI
    human cells are "--", because those pairs were not in the human study.
- **Section 5 (Results)**
  - 77. `finding: accuracy of the three LMs on the six local constructions, and any construction on which a
    model falls short of ceiling`
  - 78. `5-gram accuracy on these three constructions, which must be at most 50`
  - 79. `finding: LSTM and multitask accuracy on the three constructions relative to 50%`
  - 80. `finding: accuracy gap between across- and within-relative agreement for each LSTM`
  - 81. `finding: effect of omitting the relativizer on across- and within-relative agreement`
  - 82. `finding: 5-gram vs. LSTM accuracy on subject relatives and short coordination`
  - 83. `finding: model accuracy across PPs relative to the 70% bound`
  - 84. `finding: accuracy on grammatical vs. misplaced licensor, compared with grammatical vs. non-licensing
    quantifier, where frequency favors the ungrammatical sentence`
  - 85. `proportion of triples in which each LM prefers the misplaced-licensor sentence to the quantifier
    sentence`
  - 86. `finding: constructions on which multitask training changes accuracy, and the direction of the change`
  - 87. `interpretation of the size of the multitask effect`
  - 88. `finding: human accuracy on long-distance agreement, reflexives and NPIs, and the constructions on which
    the best LM falls furthest below it`
- **Conclusion**
  - 89. `one-sentence summary of what the evaluation of the three LMs and humans shows`
- **Placeholder figures**
  - Figure 3 (Appendix C): whole-sentence vs. target-word scoring accuracy, one point per construction × LM.
    Intended message: whether any construction-level conclusion depends on the scoring method.
  - Figure 4 (Appendix D): agreement accuracy by subject × attractor number and animate vs. inanimate, for
    PP, subject-RC and object-RC agreement. Intended message: whether LM errors concentrate on mismatching
    (plural) attractors like human errors, and whether the inanimate selectional cue reduces them.

## d. Recognition

**Yes.** I recognized the repository as the code and data for Marvin & Linzen (2018), "Targeted Syntactic
Evaluation of Language Models" (EMNLP 2018). The README's author line was removed, but the LICENSE names
Rebecca Marvin, the `EMNLP2018/` folder name is there, and the design (agreement / reflexives / NPIs, n-gram vs.
LSTM vs. multitask CCG LSTM, MTurk-style human judgments) matched my memory.

- **What I recalled.**
  - The general setup and title. Mechanical Turk was the human platform; that is not in the repo, so I left
    the platform as a placeholder.
  - A vague sense of the qualitative results: LSTMs good on simple and local agreement, weaker on some
    long-distance constructions such as object relatives and on NPIs; multitask somewhat helpful; humans
    imperfect on some constructions.
  - I did not recall exact numbers.
- **How I guarded against it.**
  - I put no results, numbers or qualitative findings from memory in the draft. Every result statement is a
    placeholder, or a computed or provable fact.
  - I chose a different title and framing.
- **Where it may have influenced the draft.**
  - The section listing phenomena and models follows the repo, which I would have described the same way
    from the code. Still, my memory may have made me more confident in calling the human study a
    forced-choice comparison (the repo's sampler supports this).
  - The selection of results paragraphs (local vs. long-distance, NPIs, multitask, humans) mirrors the
    repo's structure and may echo the original paper's organization.
- **Not from memory.** These are, to my knowledge, my own additions, and I do not remember them from the
  original paper:
  - the "chance by design" framing;
  - Proposition 1 and the nearest-cue observation (subject relatives and short coordination within a
    5-gram's reach);
  - the heuristic and frequency analysis (including that unigram frequency favors the ungrammatical NPI
    sentence);
  - the CCGbank rarity statistics;
  - the across/within shared-sentence observation;
  - the description of the multitask model's shared output layer.
