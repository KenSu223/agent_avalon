# ACL 2027 (ACL Rolling Review) Paper Writing Guidelines

Below are the instructions for writing a **long paper** for ACL 2027, submitted through ACL Rolling Review (ARR). They follow the official *ACL formatting instructions (acl-org/acl-style-files).

## General Setup
* **Document Class:** `\documentclass[11pt]{article}`
* **Style:** `\usepackage[review]{acl}`. The `review` option anonymises the paper, adds line numbers (the ruler) and page numbers. Do not change it.
* **Style Files:** You must use `acl.sty` and the bibliography style `acl_natbib.bst` (loaded automatically by `acl.sty`; do NOT add a `\bibliographystyle` command).
* `acl.sty` already loads `hyperref` and `natbib`. Do NOT load `hyperref` or `natbib` again.
* The template preamble already loads `times`, `latexsym`, `fontenc` (T1), `inputenc` (utf8), `microtype`, `inconsolata`, `graphicx`, `amsmath`, `amssymb`, `booktabs`, `multirow`, `xcolor` and `cleveref`. Keep the preamble as is; add a package only if strictly necessary.

## Anonymity (Crucial)
* Review is double-blind. Do **not** include author names, affiliations, emails, URLs or acknowledgements. Keep `\author{Anonymous ACL submission}`.
* Cite your own prior work in the third person. Do not use anonymous self-citations such as "(Anonymous, 2026)".
* Do not refer to code, data or other resources that are unavailable to reviewers (no GitHub links). You may say that code and data will be released.

## Paper Length (Strict)
* **Long paper:** at most **8 pages** of main content (everything from the title through the Conclusion), including all figures and tables in the main text.
* **Not counted toward the limit:** the mandatory **Limitations** section, the optional **Ethics Statement**, the **References**, and **Appendices**.
* Papers that exceed the limit are desk-rejected. Aim to end the Conclusion on page 8 or earlier.

## Mandatory and Optional Unnumbered Sections
These go after the Conclusion and before the References, as unnumbered sections (`\section*{...}`):
1. **Limitations (MANDATORY):** an unnumbered section titled exactly `Limitations`. It must honestly discuss the limitations of the work (scope of models, data, languages, evaluation, validity threats). A paper without it is desk-rejected. It must not introduce new results.
2. **Ethics Statement (optional):** discuss broader impact, data licences, use of human or model-generated data, and intended use.

## Abstract
* One paragraph, at most about 200 words, placed in the `abstract` environment.

## Formatting Your Paper
* A4 paper, two columns. Column width 7.7 cm; gap 0.6 cm. Do not change margins, fonts, font sizes or line spacing (no `\vspace` hacks that shrink spacing, no `\small` body text).
* Document text 11 pt Times. Captions 10 pt.
* Section titles: `\section{...}`, `\subsection{...}`; `\paragraph{...}` may be used for run-in headings.
* Use title case for the paper title.

## Citations and References
`acl.sty` uses `natbib` with author-year citations.
* **Narrative citation:** `\citet{key}` → "Gusfield (1997)".
* **Parenthetical citation:** `\citep{key}` → "(Gusfield, 1997)". Multiple: `\citep{key1,key2}`.
* **Without parentheses:** `\citealp{key}` → "Gusfield, 1997".
* Do not use citations as nouns in parenthetical form (write "\citet{key} show ...", not "\citep{key} show ...").
* **Bibliography:**
    ```latex
    \bibliography{references}
    ```
  (no `\bibliographystyle` line; `acl.sty` sets `acl_natbib`).

## Figures and Tables
* Figures and tables in the main text must fit inside the page limit and inside the column/page margins.
* Single-column figures: `\begin{figure}[t] ... \includegraphics[width=\columnwidth]{figures/...}`. Use `figure*` / `table*` with `\textwidth` only for genuinely wide content, and close them with `\end{figure*}` / `\end{table*}`.
* **Captions:** figure captions go **below** the figure; table captions go **above** the table. Captions should be self-contained.
* Tables should use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`); avoid vertical rules. If a table is too wide for a column, use `\resizebox{\columnwidth}{!}{...}` or a smaller font inside the table environment only (e.g., `\small`), or move it to `table*`.
* All artwork must be legible when printed; text in figures should not be smaller than the caption font.

## Math
* Use standard LaTeX math (`amsmath`). Number only equations that are referenced.

## Appendices
* Appendices go **after the References**, starting with `\appendix`, then `\section{...}` for each appendix. Appendices are not counted toward the page limit, but the main paper must be self-contained: reviewers are not required to read appendices.

## Important Rules
* **Figures Directory:** all figures reside in the `figures` directory. Always include the `figures/` prefix in `\includegraphics` (e.g., `figures/fig_overview.jpg`).
* **Line numbers:** do not refer to line numbers in the text.
* **Honest reporting:** report negative and null results and their uncertainty; do not overclaim beyond the evaluated models, datasets and settings.
* **Author Information:** always keep `\author{Anonymous ACL submission}`.
