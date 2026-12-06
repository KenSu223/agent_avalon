# Playbook: from a code repository to a Linzen-style paper

For Claude. Use this when asked to write an analysis, evaluation or dataset paper (ACL/EMNLP/NAACL genre) from a project's repository.

**Where the rules come from.** On 2026-12-02, three clean-context agents each wrote a full paper from one repository only. The paper titles, abstracts and citations had been removed from the READMEs. The three cases were:

| Repository | Target venue |
|---|---|
| HANS | ACL 2019 |
| LM_syneval | EMNLP 2018 |
| MORCELA | NAACL 2025 |

Each agent then compared its draft with the published paper. The full comparisons are in `hans/`, `syneval/` and `morcela/COMPARISON.md`. All three agents recognized their paper from pretraining, so the similarities are discounted. The rules below come from the differences that remained despite that recognition.

## 0 What goes wrong when you write from a repo

A repo-only draft gets the data, the design and the method right. It gets the paper wrong in three systematic ways.

1. **It misses the experiments that are not in the pipeline.** In each real paper, a large block of the main text reports work that the repo does not contain:
   - HANS: transfer to held-out subcases and to an external dataset, plus a human study (about 29% of the main text).
   - MORCELA: a mechanism analysis on a separate corpus (12%), which also supplies the last sentence of the abstract.
   - LM_syneval: a case study by condition and breakdowns by lexical item (32% together with the results). The repo's analysis script could produce these, but the draft never planned them.
2. **It spends space on what it can compute.** The drafts gave 20–39% of the main text to analyses derived from the repo: fine-grained breakdowns, a proof about the design, a long method section. The real papers kept fine-grained tables in the appendix. Two drafts also left 0.7–1.2 pages of the 8-page limit empty. An empty page is a missing section.
3. **It frames from the data up instead of from the phenomenon down.** The drafts had:
   - clever or method-centred titles;
   - abstracts full of numbers, or ending on a tool;
   - introductions that open on a failure or a statistic;
   - no named hypotheses.

## 1 Before drafting: what a repo cannot tell you

Get these from the project's own documents and result files, or ask the authors. They are ranked by how much of the real papers they decided.

1. **Every analysis outside the main pipeline.** Follow-up studies, transfer tests, mechanism analyses, external datasets. Ask: "What did you run that is not in this repo?"
2. **Validity evidence.**
   - A human baseline, including whether human errors are balanced across labels.
   - A split-half noise ceiling.
   - Crowd and expert accuracy.
3. **All result files, and the direction of each finding.**
4. **The phenomenon in one sentence, and the audience** (NLP only, or NLP plus cognitive science).
5. **The reason behind each manipulation.** A repo encodes manipulations, not their motivation. In LM_syneval, the animate/inanimate contrast was meant to reduce similarity-based interference; the agent guessed it was a selectional cue.
6. **Preprocessing and implementation facts.** Was a BOS token used, what smoothing, what sample sizes? Are odd implementation details intended? The MORCELA draft built an explanation on a wrong BOS assumption.
7. **How a shipped dataset was filtered, and where the vocabulary came from.**
8. **The authors' own prior or pilot work, and any concurrent work that motivates the paper.**
9. **Which analysis the authors see as the centrepiece.**

If an answer is unavailable, reserve a placeholder section for it. Do not demote it to a future-work sentence.

## 2 Repo signals, and the section each one implies

| Signal in the repo | Plan in the paper | Case |
|---|---|---|
| A training or augmentation set built by the same generator as the test set | A mitigation section, with a transfer test on held-out parts of the generator | HANS |
| An analysis script with finer output modes (per condition, per word, factor flags) | A case-study section: a table by condition, with an example sentence per row. Word-by-word plots go in the appendix | LM_syneval |
| Templates that cross nuisance factors (verb, pronoun gender, number, animacy) | A breakdown for every factor. Quote the most striking contrast in prose. "It averages out" is a reason to look, not to pool | LM_syneval |
| A model set that spans architecture families | Explicit predictions for each model, derived from its inductive bias, then tested in the results | HANS |
| Scripts that count a phenomenon in the training corpus | An early, compact table of how often the corpus supports vs. contradicts each heuristic | HANS |
| A method with interpretable fitted parameters | An ablation figure; the parameters plotted against model *quality*, not only size; a mechanism analysis that explains the trend | MORCELA |
| Human ratings as the target | A split-half noise ceiling, with gains reported as error reduction toward it | MORCELA |
| Extra parameters over a baseline | AIC/BIC for each model, alongside cross-validation | MORCELA |
| A new challenge dataset | A subsection asking whether the dataset is too hard or unfair, answered with human accuracy | HANS |
| Constraints in the vocabulary or templates | Name each one as a control, with its reason | HANS, LM_syneval |
| Many metrics computed in the code | Report the metric the README centres on; others go to the appendix or are dropped | MORCELA |

## 3 Framing

**Title.** Name the phenomenon or the field-level question, or coin a reusable term. The real titles:
- *Right for the Wrong Reasons*
- *Targeted Syntactic Evaluation of Language Models*
- *What Goes Into a LM Acceptability Judgment?*

Do not use a clever headline about your own analytic angle (the draft's *Chance by Design*), or a description of the method's mechanics (the draft's *Fitting the Link…*).

**Abstract.** All three real abstracts follow this order, and none contains a number:
1. The stakes, or the general phenomenon.
2. The confound or gap in current practice.
3. What we built.
4. Two or three findings, stated by direction ("perform very poorly", "SLOR over-corrects", "a large gap to humans remained").
5. The last sentence gives the field-level implication or what the artifact enables. It is never a side contribution or a limitation.

Other Linzen papers do put numbers in the abstract (COGS does). For this genre, the default is none.

**Introduction.** Five moves:
1. **The general phenomenon or field question.**
   - HANS: statistical learners adopt shallow heuristics that work on most training examples.
   - MORCELA: are LM probabilities compatible with linguistic theory?
2. **Why the standard measure misses it.**
   - Perplexity mixes collocation, semantics and syntax.
   - A test set drawn from the training distribution rewards heuristics.
3. **A concrete example, by page 2.** Show a case answered correctly for the wrong reason next to its twin, where the same rule fails (HANS). Or use a page-1 figure that defines the target quantity (MORCELA). A failure alone does not show why standard tests miss the problem.
4. **The approach, and the design property that makes it diagnostic.** For example: models that use the heuristic are guaranteed to fail on these subsets, rather than merely scoring lower.
5. **The empirical story as a gradient, in one paragraph, then the implication.** For example: n-gram < LSTM < multitask << humans. A contributions list is optional.

**Hypotheses.** State them before the results, with predictions that follow from the design or the models. In HANS: a bag-of-words model should adopt word overlap, a sequential RNN contiguous substrings, a tree model constituents. Give each construction or condition a rationale from prior literature.

**Linguistic examples.** Number them (1)–(n), from simple to complex. Give each a one-sentence rationale naming the heuristic or finding it controls for. Put template schemas in the appendix. Numbered examples do the work that decorative figures do in other genres.

## 4 Space budget

Shares of the main text:

| Case | Part | Real paper | Repo-only draft |
|---|---|---|---|
| HANS | Results plus fine-grained analysis | ~10% | ~39% |
| | Mitigation, transfer, human study | ~29% | ~6% (placeholders) |
| LM_syneval | Results plus case study | ~32% | ~15% |
| | Model-free design analysis | 0% | ~21% |
| MORCELA | Mechanism analysis | ~12% | 0% |
| | Discussion (related work folded in) | ~16% | ~7% |
| All | Pages of content used | full | 8 / 7.3 / 6.8 of 8 |

Rules:
- Results, including any case study: about 25–35%.
- Experiments outside the pipeline that answer the reviewers' questions (can it be fixed? does it transfer? is the test fair? why does it happen?): about 12–30%.
- Extra rigor derived from the repo: at most half a page in the main text; the rest goes to the appendix.
- Per-subcase and per-template tables go to the appendix. The main text gets one figure or table per message.
- Fill the page limit.

## 5 Reporting results

- Use plain proportions, or bar charts by condition with a chance line. HANS shows MNLI accuracy beside six HANS panels, one per heuristic and label.
- Quote the two or three most striking contrasts in prose, with numbers. LM_syneval: *himself* 100% vs. *herself* 49%; *swims* 60%.
- For correlations with human data, give a noise ceiling and the relative error reduction. Give AIC/BIC for added parameters.
- Say what the human comparison is for: an upper bound, or a reference pattern of errors.
- The real papers use few statistics (no intervals in HANS or LM_syneval). Intervals are a plus, but keep them in tables or the appendix.

## 6 Related work, discussion, limitations, conclusion

**Related work.** Choose its position by what it does, and never write it as a list of neighbours:
- Early, to position a resource against other benchmarks and against the model families it can showcase (LM_syneval §3).
- Late, to fix the methodological stance: behavioural tests vs. probing, generated pairs vs. perturbed natural data (HANS §8).
- Folded into discussion subsections, when prior findings help interpret your results (MORCELA §6).

**Discussion.** Write subsections that each answer a question or interpret a contrast. Examples: are the heuristics independent? architecture or data? is the dataset too difficult? the online vs. offline paradox.

**Limitations.** The real ones are short:
- HANS has none.
- LM_syneval has one sentence, on the NPI frequency confound.
- MORCELA has about five lines.

ARR requires the section; keep it short. Put no limitations in the abstract, introduction or conclusion.

**Conclusion.** A recap, then the field-level implication. For example: LMs may agree with human judgments more than previously thought; targeted datasets matter.

## 7 What a repo-only draft does better, and where to put it

Keep:
- data audits (train/eval overlap, template defects);
- model-free baselines and provable bounds;
- analyses of the human data against the confounds.

What these did in each case:
- **LM_syneval:** they predicted the real n-gram numbers (exactly 50% where the bound applies, 6% on simple NPIs) and the paper's only limitation.
- **MORCELA:** they gave an identification argument the paper lacks.
- **HANS:** they tested the paper's own interpretations directly.

Place them as one supporting paragraph or table column in the main text, with the full version in the appendix.

## 8 Procedure

1. **Inventory the repo** with the table in §2. List the planned sections, including placeholder sections for experiments that are not in the repo.
2. **Answer the questions in §1** from the project's documents and result files; ask the authors for the rest.
3. **Write the phenomenon in one sentence.** Draft three titles: one names the phenomenon, one is a question, one coins a term.
4. **Outline with the page budget in §4**, writing down the one message of each figure and table. Check that every reviewer question in §4 has space.
5. **Write the abstract and introduction** around slots for the results, following §3.
6. **Draft the paper, then run the checklist in §9.**
7. **Fill to the page limit.**

## 9 Checklist

- [ ] The title names the phenomenon, a question or a coinable term.
- [ ] The abstract states directions, not number dumps, and ends on the implication.
- [ ] The introduction opens on the general phenomenon; a right-for-the-wrong-reason example and its failing twin appear by page 2.
- [ ] Named hypotheses with predictions come before the results.
- [ ] Each reviewer question has a section: can it be fixed? does it transfer? is the test fair? why does it happen?
- [ ] Every crossed factor is broken down, and the striking contrasts are quoted.
- [ ] Fine-grained tables are in the appendix; each main-text figure or table carries one message.
- [ ] Related work is placed by function.
- [ ] Preprocessing choices are stated; unusual implementation details are confirmed.
- [ ] The page limit is filled.

## Caveats

- Three papers from one lab. Two use older formats with an extra camera-ready page.
- All three agents recognized their paper. Rules drawn from similarities would be unreliable, so they come only from the differences.
- Missing results were placeholders, so the drafts' results sections were judged on structure, not content.
