# PaperOrchestra run: ACL 2027 paper for PCME

This folder holds a paper written end to end by Google's PaperOrchestra pipeline
(upstream commit in `../UPSTREAM_COMMIT.txt`). Every agent ran on Claude Opus 5.5
at `xhigh` effort, through the headless Claude Code CLI.

- `submission/paper.pdf` is the submission candidate. The LaTeX source is
  `submission/paper.tex` and the bibliography is `submission/references.bib`.
- `pipeline_raw/` is the pipeline's own final output, with no post-pipeline
  edits. It also holds the reviews and worklogs from the refinement loop.
- `run_logs/` holds every Opus prompt and answer that went into the final
  paper (`claude_calls_final_run/`; 121 calls, of which 105 replayed earlier
  answers and 16 were new), plus the final run's logs.

## What the pipeline was given

The only inputs were `../inputs/raw_materials/idea.md` and
`../inputs/raw_materials/experimental_log.md`, both written for the pipeline from
the project's results files. It also got the official ACL template
(`../paper-orchestra/templates/acl2027/`).

It was given none of the existing paper drafts. `../inputs/SOURCES.md` lists
what the inputs were built from and what was excluded.

## Pipeline stages and outcome

The stages were: outline, literature search, figures, section writing, then
refinement (an AgentReview panel of 3 reviewers plus a meta-reviewer, with up to
3 revisions), then a formatting pass.

- **Literature search.** It found and verified 175 papers. The paper cites 169
  of them; the upstream prompt requires citing at least 90%.
- **Figures.** There are 11: 9 data plots and 2 diagrams. As requested, the two
  diagrams were frozen at the version already reached (critic rounds 2 and 1).
- **Refinement.** Main content is the text before Limitations; the limit is 8
  pages.

  | Version | Simulated review | Main content | Outcome |
  |---|---|---|---|
  | v0 | 5/10 | 16.66 pages | starting draft |
  | v1 | 5/10 | 9.0 pages | accepted (page limit) |
  | v2 | 5/10 | 7.62 pages | accepted (page limit) |
  | v3 | 5/10 | 8.41 pages | rejected (over limit) |

- **Formatting.** The formatting pass was applied to v2, giving the final
  pipeline output in `pipeline_raw/`.

## Changes to PaperOrchestra

All changes are in `../paper-orchestra/`. Each one is commented in the code.

1. **Claude backend.** Defined in `utils/claude_utils.py`. Gemini calls are routed to
   the Claude Code CLI, run in `--safe-mode` from an empty working folder, so
   the agents never see project files. Attachments are read with the Read tool.
   Search goes through WebSearch and WebFetch. Diagrams are drawn by
   Claude-written matplotlib code, since there is no image model.
2. **Long answers.** Answers that hit the output cap are stitched back together
   across turns, including any code block the model re-opened. Program pieces
   split across several code blocks are joined. A related bug left one diagram
   blank in an earlier attempt; it was fixed before the final run.
3. **Resuming runs.** Calls are cached and replayed. A probe-based wait handles
   usage limits. A supervisor restarts the run, and a restarted run reuses the
   finished literature stage.
4. **Reference checks.** Semantic Scholar, OpenAlex and arXiv were rate-limited,
   so verification fell back to DataCite and Crossref. Papers without a
   verifiable abstract are dropped.
5. **LaTeX.** `tectonic` is used because `pdflatex` is not installed. The
   official ACL style files are used.
6. **ACL page limit.** Changed in `methods/agents/content_refinement_agent.py`.
   Upstream accepts or reverts revisions on reviewer score alone. Here the
   refinement agent is told the measured length of the main content. A revision
   that clearly reduces the overflow beyond 8 pages is accepted, unless the
   overall score drops by more than 1. A revision that clearly increases it is
   reverted. The same check guards the formatting pass.
7. **Limitations.** The upstream line "Never explicitly state a limitation" was
   replaced. The refinement agent must now keep the mandatory Limitations
   section accurate and consistent with the experimental log.

## Changes made after the pipeline (`submission/` versus `pipeline_raw/`)

Three independent checkers compared every number in the paper (about 2,100,
including all table cells and the numbers drawn in the figures) with
`experimental_log.md`. No table cell or plotted value was wrong. The fixes below
are minimal edits:

- **Wrong value in a figure.** In Figure 1(b), the dashed "Empty 0.262" line on
  RULER-QA1 used the pooled MemoryAgentBench value, and the log has no
  RULER-QA1 value. The line was removed by re-rendering the pipeline's own plot
  code. Both versions of the code are in `run_logs/post_pipeline_figure_fix/`.
- **Contradicted claim.** One sentence said all near-floor RULER-QA1 contexts
  mention the last documents. The log says this for four systems only, and
  Mem0 1.0.11 stores nothing.
- **Unsupported statements, removed or corrected.**
  - "not power-analyzed" became "limited power".
  - The P4 compactor attribution was corrected.
  - "the authors spot-checked" became "a principal investigator spot-checked",
    as in the log.
  - Preregistration records were removed from the release list.
  - Interpretations were removed from the transcribed P4 verdicts.
  - Rule-based changes are no longer labelled as deviations.
- **Scope and wording.** Fixes cover the scope of the "<1%" and "38–47%"
  figures, the 90% CI label, "13 of 14" (now "all 14 positive; CI excludes 0
  in 13"), the scope of τ_b, a cross-protocol Oracle comparison, the source of
  the 2.1–3.6% range, the "descriptive" qualifier, and "H4 borderline, not
  shown".
- **Project rule against security framing.** "It concerns neither attacks nor
  poisoning" was removed. LoCoMo's "adversarial" category is now called its
  unanswerable category (category 5).
- **Bibliography.** Non-ASCII characters were converted to LaTeX commands, since
  the U+2010 hyphen and curly quotes had rendered as blanks. Titles were braced
  so acronyms keep their case. The script is `fix_bib.py`.
- **Layout.** Two tables and the rotated funnel figure page were tightened to
  remove overfull boxes.

After these changes, the main content is 7.7 pages of the 8 allowed. There are
no undefined references or missing glyphs.

## Known limitations of this output

- **Simulated review.** The AgentReview panel scored every version 5/10. Its
  main concerns are actual limitations of the study, and the paper states them
  as limitations:
  - the order-balanced check is still pending;
  - there is no human validation of the judges or of the items;
  - support for prior-blind deletion comes mostly from saturated cells.
- **Compilation.** The paper was compiled with `tectonic`, which is
  XeTeX-based. Recompile with `pdflatex` before submission and recheck that the
  main content ends by page 8 (there is currently about 0.3 pages of slack).
- **Figures.**
  - The funnel figure keeps two illustrative details that the log does not
    contain: "e.g., 18 of 20 samples choose C" and a paraphrased definition of
    the G0 format gate. It was left unchanged as requested; its caption now
    attributes the panel (c) note to Llama.
  - The overview diagram draws the strata as derived from ĝ; its caption was
    corrected to describe the seven-draw stratification.
- **Datasheet.** "No personal data" and "not intended as training data" are
  authors' statements of intended use. They are not results from the log.
- **Literature.** The Introduction and Related Work are dense with citations
  because of the upstream citation-coverage rule.
