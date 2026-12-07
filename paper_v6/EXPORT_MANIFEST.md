# 协作者版导出清单（自动生成，2026-12-06 22:18）

由 `export_overleaf.py` 在导出到 git 仓库时写出，请勿手改；每次正式导出都会覆盖。
导出目标：`/Users/kensu/Library/Mobile Documents/com~apple~CloudDocs/agent_avalon_memory-prior/paper_overleaf`；模式：collaborator (appendix keep)；每句一行：是。
怎么用实验结果补回、各项对应哪个 Track：见 `OVERLEAF_SYNC.md` 的“补回清单”。

## 导出时的源文件（`paper_v6/latex/`，sha256 前 12 位）

- `main.tex` 0346a5e4e16c
- `numbers.tex` cdc6377d78f7
- `generated/extra_numbers.tex` 66c6102a9f1e
- `generated/extra_v3.tex` e074131649dd
- `generated/extra_v6.tex` 5eda9d796000
- `generated/extra_v6_fullhist.tex` 649ce0093432
- `generated/signfix.tex` 921a8d75a2a7
- `generated/tab_audit_main.tex` 923fc04ddbc1
- `generated/tab_rescore_main.tex` 46b67db5f2af
- `sections/00_abstract.tex` 6912eede193f
- `sections/01_intro.tex` 4bc160d520a1
- `sections/02_method.tex` 65e4ed0dff86
- `sections/03_results.tex` 34f7380b7a71
- `sections/04_discussion.tex` f49a6d32685f
- `sections/05_related.tex` 4d9a55fb1f0a
- `sections/06_conclusion.tex` 036795e06a37
- `sections/fig_example.tex` 2eeac71edf5a
- `sections/stubs.tex` d8037650f63b

## 去掉的正文内容（7 项）

### 1. `main.tex` 第 55 行：单独一行的占位

```latex
\pending{Not yet written. It waits on the decisions about the option-order check, a second reader, and the human reviews.}
```

### 2. `main.tex` 第 54 行：删空后的标题

```latex
\section*{Limitations}
```

### 3. `main.tex` 第 35 行：占位宏的定义

```latex
\newcommand{\pending}[1]{\textcolor{red}{[#1]}}
```

### 4. `sections/03_results.tex` 第 70 行：整个图表（含占位）

```latex
\begin{figure}[t]
\centering
\fbox{\parbox{0.92\columnwidth}{\centering\small\pending{Figure 3: belief gap $\Delta K$ and retention gap $\Delta R$ against the share of items deleted, per system, for both model families. Drawn after the option-order check.}}}
\caption{Compaction deletes both versions alike, yet the more it deletes, the more the agent answers with the prior.}
\label{fig:controlled}
\end{figure}
```

### 5. `sections/03_results.tex` 第 79 行：整段（含占位）

```latex
The agent's answers are not prior-blind. \pending{Belief gap $\Delta K$ against the share deleted across systems (Spearman, both families); $\Delta K$ of the product compaction prompts; Nemori, which kept every item, near zero. Example: Aider's agent answers C users correctly and I users with the prior.}
```

### 6. `sections/03_results.tex` 第 81 行：整段（含占位）

```latex
With storage ruled out, a breakdown of the answers by memory state locates the prior at read time. \pending{Share of correct answers to C users that came from items the judges coded as deleted; how rarely a delivered I item is overridden by the prior.} Updates show the same mechanism: \pending{when a stated value is later changed to one that contradicts the prior, the agent reverts to the old value more often than for an update that agrees with the prior, by \ldots{} with Qwen and \ldots{} with Llama.}
```

### 7. `sections/stubs.tex` 第 5 行：单独一行的占位

```latex
\noindent\pending{The appendix is not yet written; the headings show its planned contents.}
```

## 去掉的注释（27 行，不影响 PDF）

- `main.tex` 第 20 行：`% Result macros, copied unchanged from paper_scratch/emami/ (numbers.tex is the project's`
- `main.tex` 第 21 行：`% generated macro file; generated/*.tex come from paper_scratch/emami/scripts/make_numbers.py,`
- `main.tex` 第 22 行：`% which reads only committed result files). No result number is typed by hand.`
- `main.tex` 第 34 行：`% Visible placeholder for content that waits on an experiment (removed before submission).`
- `main.tex` 第 44 行：`% Sections are written one at a time and reviewed by the PI before the next (WRITING_CONTRACT.md 1).`
- `main.tex` 第 45 行：`% Order of writing: OUTLINE.md 8. Unwritten sections are stubs that only carry their labels.`
- `main.tex` 第 53 行：`% Placeholder: Limitations is written after the PI decides on the extra experiments (SECTION_LOG.md).`
- `main.tex` 第 59 行：`% Appendix stubs: headings and labels only, until the appendix is written.`
- `sections/00_abstract.tex` 第 1 行：`% One result number only (WRITING_CONTRACT.md 6.2): the RULER-QA1 contrast. The sentence on minimal pairs`
- `sections/00_abstract.tex` 第 2 行：`% rests on the agent's answers in sec:controlled; revise it with that subsection if the option-order check`
- `sections/00_abstract.tex` 第 3 行：`% returns D3.`
- `sections/01_intro.tex` 第 4 行：`% Paragraph 2 (what the agent answers) and finding 3 rest on the agent's answers in sec:controlled; both are`
- `sections/01_intro.tex` 第 5 行：`% written without numbers. If the option-order check returns D3, revise them together with sec:controlled.`
- `sections/02_method.tex` 第 44 行：`% TODO(order-check): the two-option probe lists C first. The numbers in sec:controlled and the`
- `sections/02_method.tex` 第 45 行：`% PCS calibration numbers (Appendix D) may change after the option-order check (framework_study/ORDER_CHECK_DESIGN.md 5).`
- `sections/03_results.tex` 第 65 行：`% DRAFT STATE (2026-12-02): storage-side numbers (retention, flips, retelling control) do not depend on`
- `sections/03_results.tex` 第 66 行：`% the option-order check and are final. Everything about the agent's answers (belief gap, read-time`
- `sections/03_results.tex` 第 67 行：`% breakdown, updates, the Aider example, Figure 3) waits for the check; see`
- `sections/03_results.tex` 第 68 行：`% framework_study/ORDER_CHECK_DESIGN.md 5 for how each outcome changes this subsection.`
- `sections/04_discussion.tex` 第 4 行：`% 4.3 rests on the agent answering deleted I items from the prior (sec:controlled). It is written without`
- `sections/04_discussion.tex` 第 5 行：`% numbers; if the option-order check returns D3, revise it together with sec:controlled.`
- `sections/05_related.tex` 第 4 行：`% The sentence on delivered counter-prior evidence (Prior versus context) rests on the read-time breakdown`
- `sections/05_related.tex` 第 5 行：`% in sec:controlled; revisit it with that subsection after the option-order check.`
- `sections/06_conclusion.tex` 第 4 行：`% The sentence on minimal pairs rests on the agent's answers in sec:controlled; revise it with that`
- `sections/06_conclusion.tex` 第 5 行：`% subsection if the option-order check returns D3.`
- `sections/stubs.tex` 第 1 行：`% STUBS: headings and labels only, so that cross-references from finished sections resolve.`
- `sections/stubs.tex` 第 2 行：`% Each stub is replaced by its own file when that section is written (OUTLINE.md 8).`
