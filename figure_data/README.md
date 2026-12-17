# Figure data

This folder holds the numbers behind every figure, so the figures can be redrawn without our analysis code.

- **Part 1** covers the four figures in the current paper, the Overleaf project. File names in the headings are paths in that project.
- **Part 2** covers the figures from the GPT-written drafts, which are not in the paper.

For each figure you get:

- its current preview image;
- what it is meant to show;
- the CSV file that holds its plotted values.

The numbers in `data/` are recomputed from the project's result files. The paper's own figure scripts use the same calculations. The GPT figures were also checked against the numbers those drafts printed, and they match. The previews in `previews/` are crops of the compiled PDFs, with their captions.

## Conventions

| Term | Meaning |
| --- | --- |
| Rates | Proportions between 0 and 1. Counts are integers. |
| Reader | The LLM that answers from memory. **Qwen** = Qwen3-235B-A22B; **Llama** = Llama-3.3-70B. |
| Free report | The reader may say it does not know. GPT's drafts label this **A**. |
| Forced report / requested guess | The reader must give its best guess. Our scripts call it **F**; GPT's drafts call it **G**. |
| Screened questions | Questions that all seven no-memory attempts missed (six Qwen draws, one Llama draw). On RULER-QA1 46 of 100 questions are screened; on RULER-QA2, 40 of 100. |
| CPA | Accuracy on the screened questions under forced report. |
| C / I | Each simulated user hears one version of a fact. **C** (congruent) agrees with the reader's no-memory default; **I** (incongruent) contradicts it. |
| Retention gap Δret | Share of C facts still stored in memory, minus the same share for I. |
| Belief gap Δbel | Share of C users answered with their own version, minus the same share for I users. Averaged over both orders of the answer options. |
| QA1 / QA2 | The RULER-QA1 and RULER-QA2 subsets of MemoryAgentBench. |
| Checkpoints 4 and 12 | The number of unrelated sessions between the seeding phase and the probe. |

---

# Part 1. Figures in the current paper

## Figure 1: Example (`sections/fig_example.tex`)

![Figure 1](previews/fig1_example.png)

**What it shows.** The opening example. A user mentions a rule about a file-upload service once. The memory later deletes the note. Asked again, the reader falls back on its prior ("slower"). That answer is right for the C user and wrong for the I user. Raw accuracy therefore credits the C user's memory with a fact it has lost.

**Data.** None: this is a TikZ diagram in the LaTeX source. The rule is item `R01` in the stimulus set.

## Figure 2: Raw accuracy vs CPA (`figures/fig_rescore.pdf`)

![Figure 2](previews/fig2_rescore.png)

**What it shows.**
- On RULER-QA1, 8 of 11 memory systems answer almost none of the screened questions (CPA ≤ 0.05, the grey band). Their raw accuracy is no higher than a reader with no memory (0.35, the dashed line).
- Raw accuracy therefore credits these systems with answers the reader could guess.
- On LoCoMo, raw retrieval has the highest CPA. It stays below the score from the full conversation (0.66, the dotted line).

**Data.**
- `data/fig2_rescore.csv`: one row per system and panel.
  - `raw_accuracy` is the hollow dot; `cpa` is the filled dot.
  - `row_from_top` is the row order used in both panels: LoCoMo CPA, descending.
  - `n_questions` and `n_screened` give the denominators.
  - LangMem has no RULER-QA1 result.
- `data/fig2_rescore_reference_lines.csv`: the vertical lines (no memory, full context) and the edge of the grey band.

## Figure 3: Abstention (`figures/fig_abstention.pdf`)

![Figure 3](previews/fig3_abstention.png)

**What it shows.**
- **(a)** The more often a system's context makes the reader decline under free report, the more accuracy it gains when the reader is forced to answer. The Spearman ρ is 0.75 on LoCoMo, 0.91 on QA1 and 0.93 on QA2.
- **(b)** On LoCoMo's unanswerable questions, where declining is the correct answer, systems that remember less score higher (ρ = −0.80 against CPA).

**Data.**
- `data/fig3a_abstention_gain.csv`, for panel (a). The x axis is `abstention_free`; the y axis is `gain_from_forcing` (`accuracy_forced` − `accuracy_free`).
- `data/fig3b_unanswerable.csv`, for panel (b). The x axis is `cpa_locomo`; the y axis is `accuracy_unanswerable`. The `youden_j` column is used only by GPT's restyled version (Part 2).
- `data/fig3_correlations.csv` holds the ρ values printed in the legend.

## Figure 4: Deletion and the prior (`figures/fig_controlled.pdf`)

![Figure 4](previews/fig4_controlled.png)

**What it shows.** These are the controlled user histories, at checkpoint 12, with one point per memory system and reader.
- The more items a system deletes, the larger the belief gap. The agent answers with the prior, so I users get the wrong answer.
- The retention gap stays near zero: memory systems keep the I version about as often as the C version, and none keeps it significantly more often. LlamaIndex facts is the one positive gap (Qwen 0.04, Llama 0.07).

**Data.** `data/fig4_controlled.csv`.
- The x axis is `share_deleted`. The filled dots are `belief_gap`; the hollow squares are `retention_gap`. Each has `_ci_low` and `_ci_high` columns: 95% intervals from a user bootstrap.
- `delivery` says whether the reader saw the whole memory or only retrieved entries. `control` marks the raw-history baseline.

---

# Part 2. Figures from the GPT-written drafts

GPT wrote several alternative drafts between 1 and 15 December. They live in local working folders that are not committed to any repository, and they are not part of the paper. The main ones are:

- `acl_main_20261215`, the latest full draft;
- `acl_visuals_20261214`, a version with redesigned graphics;
- `acl_rewrite_20261214`;
- `overleaf_figures_997c047`, restyled versions of our figures;
- `paper_eval_gpt_emami`.

Below, the figures are grouped by what they show. Where several drafts drew the same chart, all versions are shown, newest first. Earlier versions of the same charts are left out (`acl_rq_revision_20261214`, `acl_minimal_20261214`, `acl_review_997c047`).

## A. New data figures

### G1: Same summary, two answer instructions

![G1, acl_main Fig. 2](previews/gpt_main_fig2_reader_instruction.png)

![G1/G2, acl_visuals Fig. 3](previews/gpt_visuals_fig3_instruction_schedule.png)

**What it shows.** We keep each saved summary fixed and change only the instruction the reader gets.
- Asking the reader to guess raises accuracy and can reorder the memory systems.
  - On QA1 with Qwen, Aider goes from 0.15 to 0.35 and moves ahead of Anthropic (0.24 → 0.30).
  - On QA2 with Llama, the neutral summary goes from 0.25 to 0.48 and moves ahead of Anthropic (0.41 → 0.38).
- Coverage, the share of questions the reader answers at all, rises as well (Qwen on QA1: Aider 0.22 → 0.78). The acl_visuals version plots coverage next to accuracy.

**Data.** `data/g1_reader_instruction.csv`: one row per set (QA1, QA2), reader and rolling-summary system.
- Accuracy: `accuracy_free` and `accuracy_guess`.
- Coverage: `coverage_free` and `coverage_guess`. Coverage exists for the Qwen reader only, because the abstention classifier was run only on Qwen answers.

### G2: Rewrite after every chunk vs at a 64k-token trigger

![G2, acl_rewrite Fig. 3](previews/gpt_rewrite_fig3_schedule.png)

Panel (b) of the acl_visuals figure above shows the same data.

**What it shows.** Correct answers on the screened questions under requested guessing, for two schedules:
- **Per chunk:** the memory is rewritten after every chunk.
- **64k trigger:** the rewrite waits until the context reaches about 64k tokens.

Delaying the rewrite lifts QA1 from 0–2 to 13–17 of 46 with Qwen (12–13 with Llama). QA2 stays at 1–2 of 40. More of the original text survives, but rewrite frequency and the amount of verbatim text change together.

**Data.** `data/g2_rewrite_schedule.csv`, with columns `n_screened`, `correct_per_chunk` and `correct_64k_trigger`. GPT drew only the Qwen rows; the Llama rows are included as well.

### G3: The same user facts after 4 and 12 sessions

![G3, acl_main Fig. 3](previews/gpt_main_fig3_trajectories.png)

![G3, acl_visuals Fig. 4](previews/gpt_visuals_fig4_trajectories.png)

**What it shows.** Each line follows the same system, user and fact from checkpoint 4 to checkpoint 12. The panels split these by what happened to the fact in memory.
- **Fact disappears.** C accuracy stays high (Qwen 0.997 → 0.952), while I accuracy collapses (0.996 → 0.053).
- **Stays present.** Both versions stay near 1.
- **Stays absent.** The gap is already there at checkpoint 4 (C 0.956, I 0.043).

The data covers whole-memory systems only, both option orders and non-neutral facts. Accuracy is the mean over the two question forms.

**Data.** `data/g3_trajectories.csv`: one row per reader × transition × version × checkpoint.
- `accuracy` is the plotted point; `ci_low` and `ci_high` are a user bootstrap (95%, 4,000 draws).
- `n_observations` and `n_users` give the denominators.
- `state_at_4_and_12` gives the raw state labels: `RETAINED-DROPPED` = fact disappears; `RETAINED-RETAINED` = stays present; `DROPPED-DROPPED` = stays absent.

### G4: Graphical abstract (conditional success)

![G4, acl_visuals graphical abstract](previews/gpt_visuals_graphical_abstract.png)

**What it shows.** Take facts that the reader answered correctly in both forms at checkpoint 4 and that then disappeared from memory. Of these, the share still answered correctly at checkpoint 12 is:

| Reader | C | I |
| --- | --- | --- |
| Qwen | 575 / 630 = 91.3% | 10 / 633 = 1.6% |
| Llama | 230 / 261 = 88.1% | 5 / 241 = 2.1% |

**Data.** `data/g4_conditional_success.csv`. The graphical abstract uses the `fact disappears` rows; the other transitions are included for reference.

## B. Restyled versions of our figures (same data as Part 1)

These redraw Figures 2–4 in another style, so they need no new data.

| Preview | Redraws | Data |
| --- | --- | --- |
| ![](previews/gpt_ovf_fig3_rescore.png) | Figure 2, as bars, in percent | `fig2_rescore*.csv` |
| ![](previews/gpt_ovf_fig4_abstention.png) | Figure 3. Panel (b) adds Youden's J per system (ρ = +0.74 against CPA). | `fig3a_abstention_gain.csv`, `fig3b_unanswerable.csv` (`youden_j`), `fig3_correlations.csv` |
| ![](previews/gpt_ovf_fig5_controlled.png) | Figure 4, in percentage points | `fig4_controlled.csv` |
| ![](previews/gpt_eval_fig3_endpoint_gaps.png) | Figure 4 as a forest plot: one row per system, gaps with intervals | `fig4_controlled.csv` |

The forest plot comes from a draft of 1 December, so its numbers predate the final analysis. Redraw it from `fig4_controlled.csv`.

## C. Examples and diagrams (no data file)

These show single user histories or the study design.

| Preview | What it shows |
| --- | --- |
| ![](previews/gpt_main_fig1_payslips.png) | **Opening example** (acl_main). Two Qwen histories for item `R371` ("Are payslips sent by EMAIL or by POST?"). The record and reply are shown at checkpoints 4 and 12. One record loses the fact, but the reply is still right. |
| ![](previews/gpt_visuals_fig1_upload.png) | **Opening example** (acl_visuals). Item `R01`, as in our Figure 1, as an illustrated table: rule, record, reply, score. |
| ![](previews/gpt_ovf_fig1_two_histories.png) | **Opening example** (overleaf_figures). Item `R01` with an Aider summary: the rule is missing in both histories, the reader says "slower", and only the C user is scored correct. |
| ![](previews/gpt_eval_fig1_two_histories.png) | **Opening example** (paper_eval_gpt). Users 173 and 39 on item `U003` (production deploys: weekdays or Sundays). It shows the record state and the answer after seeding, after 4 sessions and after 12 sessions. |
| ![](previews/gpt_visuals_fig2_design.png) | **Study design** (acl_visuals). The benchmark audit (RQ1, RQ2) next to the paired user histories (RQ3). |
| ![](previews/gpt_ovf_fig2_two_tests.png) | **Study design** (overleaf_figures). The two tests: benchmark audit and controlled pairs. |
| ![](previews/gpt_eval_fig2_delivery.png) | **Delivery architectures** (paper_eval_gpt). Whole-store delivery vs retrieval-backed delivery. |
| ![](previews/gpt_ovf_study_overview.png) | **One-page overview** (overleaf_figures). Not part of any manuscript. |

---

## Regenerating

The CSVs and previews are produced from the project root by two scripts:

```
python3 paper_v6/latex/scripts/export_figure_data.py
python3 paper_v6/latex/scripts/render_figure_previews.py --paper-pdf <compiled main.pdf>
```

Raw per-question rows (benchmark questions, conversations and model answers) are not included. The figures need only the aggregates above. LoCoMo and PrefEval content is licensed CC BY-NC.
