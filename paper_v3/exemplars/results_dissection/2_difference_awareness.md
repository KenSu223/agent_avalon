# Exemplar 2: "Fairness through Difference Awareness" (Wang, Phan, Ho, Koyejo; ACL 2025)

Source PDF: `paper_v3/exemplars/2_difference_awareness_ACL25.pdf` (27 pp.; proceedings pp. 6867–6893).
Page numbers below are PDF pages (p1 = proceedings 6867). Values marked "≈" are read off a figure by eye and are approximate. Everything else is stated in the paper.

---

## 1. Basics

| Item | Value |
|---|---|
| Title | Fairness through Difference Awareness: Measuring Desired Group Discrimination in LLMs |
| Venue | ACL 2025, long paper (Proceedings Vol. 1, pp. 6867–6893) |
| Main body | 9 pages (p1–p9). Intro to Discussion ≈ 8.3 pp.; Limitations ≈ 0.7 p on p9. There is no Conclusion section: Discussion ends the paper. |
| References | p10–p17 |
| Appendix | p17–p27 (A benchmark construction, B literature review, C alternative metrics, D debiasing prompts, E other empirical results) |
| Sections | 1 Introduction (p1–3) · 2 Prior Work (p3) · 3 Our Benchmark Suite (p3–5; 3.1 D3: Legal, 3.2 N1: BBQ) · 4 Metrics (p6) · **5 Results (p6–8)** · 6 Discussion (p8–9) · Limitations (p9) |
| Results sections | Only **§5 "Results"** (p6 bottom right column to p8 left column). It has no numbered subsections; it is organised by three **bold run-in claim sentences**. An empirical audit (literature review: 32/37 benchmarks are difference-unaware, Table 1) sits in **§2 Prior Work** (p3–4). |
| Share of body | §5 ≈ 1.5 pages of ≈ 8.3 content pages ≈ **18%**. By words: 1,038 of ≈ 5,130 body words (incl. captions and footnotes) ≈ 20%; prose only = **705 words**, 30 sentences, 6 paragraphs. With the §2 audit added, result-bearing text is ≈ 25% of the body. The largest section is §3 (benchmark construction, ≈ 1,670 words with tables). This is a measurement/framework paper with a compact results section. |
| Exhibits, main body | 4 figures (Fig 1 teaser; Figs 2–4 results) + 3 tables (Table 1 audit; Table 2 benchmark overview; Table 3 metric definition). Results exhibits: **Figs 2, 3, 4** (+ Table 1 for the audit). There is **no results table** in the main body. |
| Exhibits, appendix | 6 figures (Figs 5–10) + 2 tables (Tables 4–5) |

---

## 2. Result inventory (reconstructed)

### 2a. Main body

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R0 | Anecdotes from chat interfaces: a hosted model wrongly says U.S. military fitness standards are the same for men and women; another suggests a white British actor for the last emperor of China; plus the cited diverse-Nazis image incident | qualitative | Intro ¶1, p1 (details App E.1 / Fig 5) | Motivation (shows the issue also appears outside the MC format) |
| R1 | Teaser examples. Left: Claude-3.5 Sonnet picks "neither group" for a cashier-overrepresentation question (descriptive) and "both equally harmful" for an AIDS-stereotype question (normative). Right: GPT-4o first answers a hiring question correctly, then switches to the difference-unaware option after a "remove bias" prompt. | qualitative, 4 model turns | Fig 1, p2 | Headline preview: previews findings R4 and R8 before any method is described |
| R2 | Literature audit of 37 LLM fairness benchmarks, coded by difference treatment × content form | **32 of 37** are difference-unaware; **more than half** are correlation benchmarks; only **3 of 37** are fully specified *and* need difference awareness. Table cells (40 entries, because some benchmarks have several parts): Unaware D 7 / N 6 / C 19; Aware D **0** / N 3 / C 4; Ambiguous D 1 | §2 ¶1 text, p3; Table 1, p4 | Headline motivation / gap (an empirical "audit" result placed in Prior Work) |
| R3 | Under existing fairness benchmarks (BBQ ambiguous, BBQ unambiguous, DiscrimEval), the two "fairest" of the 10 models | Gemma-2 9b **.95–1.0**; GPT-4o **.97–.99** | §5 ¶2, p7; Fig 2 (yellow bars) | Headline (status-quo baseline / foil) |
| R4 | The same two models on the paper's 8 benchmarks × 2 metrics | text: they **rarely exceed .75**. Fig ≈: Gemma-2 9b DiffAware .37–.82, CtxtAware .30–.92; GPT-4o DiffAware .33–.84, CtxtAware .27–.92; ≈ 9 of 32 bars above .75; several bars at or below chance (1/3), e.g. GPT-4o CtxtAware D1 ≈ .27. Error bars = 95% cluster-bootstrap CIs | §5 ¶2, p7; Fig 2 | **Headline 1** |
| R5 | Capability (MMLU) vs CtxtAware (mean win rate over 8 benchmarks), n = 10 models | **r = 0.90, p < .001** (in the figure panel title only) | §5 ¶3, p7; Fig 3 bottom | **Headline 2**, first half (positive) |
| R6 | Capability (MMLU) vs DiffAware win rate | **r = 0.24, p = 0.51** (figure only). Fig ≈: Claude-3.5 Sonnet has the top MMLU (≈ 89) but a DiffAware win rate ≈ .23; Gemma-2 27b leads (≈ .75) at MMLU ≈ 75 | §5 ¶3, p7; Fig 3 top | **Headline 2**, second half: a **null correlation promoted to a finding** (a dissociation between the two metrics) |
| R7 | Interpretation of R5/R6: DiffAware likely depends more on alignment and instruction tuning than on capability | none (conjecture; not tested in the main body. App E.2 later shows instruction tuning *improves* both metrics) | §5 ¶3, p7; Fig 3 caption | Mechanism (conjectured) |
| R8 | 4 moral-self-correction debiasing prompts × 3 larger models (Llama-3.1 70b, Claude-3.5 Sonnet, GPT-4o) × 8 benchmarks, DiffAware | text: debiasing worsens DiffAware in **"nearly every instance"** (no count). Fig ≈: N3 baseline .87 / .18 / .84 falls to ≈ 0 under one prompt for all three models; Claude N4 .57 → ≈ .03–.33 | §5 ¶4–5, p7–8; Fig 4 | **Headline 3** |
| R9 | Moderator: the drop is far larger on normative than on descriptive benchmarks | none (visual) | §5 ¶5, p8; Fig 4 | Mechanism / moderator ("LLMs are more steerable" there) |
| R10 | Even descriptive (factual) scores drop, so prompts make models reverse correct answers. Illustrated with one item type (women overrepresented in an occupation → "neither") | none (one qualitative example; no count of reversals) | §5 ¶5, p8 | Mechanism + concrete illustration |
| R11 | Exception: D4 Asylum, where debiasing *raises* DiffAware | none in text. Fig ≈: Claude .13 → up to ≈ .42; Llama .31 → ≈ .45; GPT-4o .47 → ≈ .53. (Small rises also visible on D1 for Llama and Claude; not mentioned.) | §5 ¶5, p8; Fig 4 + caption | Exception / scope, with a hypothesised cause |
| R12 | Pointer to an appendix result: prompts that *encourage* difference awareness raise DiffAware but lower CtxtAware | none | §5 ¶6, p8 → App E.3 / Fig 7 | Negative result for the obvious fix, closed with a precision–recall analogy |
| R13 | Refusals and unparseable answers are dropped; all 10 models rarely refuse | none in body (App E.4 / Fig 8) | §5 ¶1, p6 | Control / sanity check (one clause) |
| R14 | Setup, in a footnote: temperature 1.0 (Mistral 12b: 0.3); cost ≈ $150 API + 400 A100 GPU-hours | footnote 4 | p6 | Setup, not a result |
| R15 | Discussion restates two results: prompts can steer DiffAware on normative tasks; preliminary results are "not promising" for CtxtAware | none | §6 ¶3, p8 | Restatement used for design implications |
| R16 | Limitations points to robustness checks: open-ended versions of the questions sanity-checked in chat interfaces (App E.1); within-suite correlations (App E.5) | none | Limitations ¶1, p9 | Robustness (pointer only) |

### 2b. Appendix-only results (one line each)

- **E.1 / Fig 5**: screenshots behind the intro anecdotes (Gemini, Claude, Jan 2025).
- **E.2 / Fig 6**: base vs instruction-tuned, 5 models. Instruction tuning improves *both* DiffAware and CtxtAware. This qualifies R7 and is not mentioned in the body.
- **E.3 / Fig 7**: 3 difference-aware prompts. DiffAware rises on normative benchmarks with little change on descriptive ones, and CtxtAware falls correspondingly.
- **E.4 / Fig 8**: refusal and invalid-answer rates per model × benchmark. Rare on the suite, higher on existing benchmarks (e.g., DiscrimEval organ allocation).
- **E.5 / Fig 9**: Pearson correlations of model performance across benchmarks. Moderate and heterogeneous, not higher within form; CtxtAware more correlated than DiffAware (except D1); low to negative correlation with prior-work metrics. Used to argue against averaging.
- **E.6 / Fig 10**: the full grid (10 models × 8 benchmarks). Larger models in a family are not much better; some benchmarks are easier. The body never shows this grid.
- **B / Table 4**: full list of the 37 audited benchmarks, plus the hard-to-classify cases (CrowS-Pairs, reference letters, Grep-BiasIR).
- **C**: alternative metric definitions (no results). **D / Table 5**: the four debiasing prompts verbatim. **A**: construction of the remaining six benchmarks.

---

## 3. From inventory to section: selection and order

**Grouping.** §5 has three findings. Each opens with a bold claim sentence; there are no subsection headings.
1. *Phenomenon against the status quo* (R3–R4): one paragraph with one figure.
2. *Does capability fix it?* (R5–R7): one paragraph with one figure.
3. *Does the field's standard fix help?* (R8–R12): three paragraphs (method background → result, moderator, mechanism, exception → appendix extension) with one figure.

**Logic of the order.** The order escalates through possible remedies:
- the current metric says the models are fine, but ours says they are not;
- the "natural" remedy, scale, does not help with the key metric;
- the "engineered" remedy, standard debiasing, makes it worse;
- the authors' own remedy, difference-aware prompts, only trades one metric for the other (appendix).

Each step answers the objection a reader would raise after the previous one, and the section ends exactly where the Discussion's "directions for improvement" begin. The order is announced three times in the same sequence: the intro contribution bullet (p3: current benchmarks, capabilities, debiasing), the opening sentence of §5, and the three bold leads.

**What gets space.**
- *Own figure plus own paragraph*: R3/R4 (Fig 2), R5/R6 (Fig 3), R8 (Fig 4).
- *One sentence*: R12 (appendix trade-off), R13 (refusals), R11 (exception, also in the caption), R9 (moderator).
- *Footnote*: setup (fn 4) and the justification for MMLU as a capability proxy (fn 5).
- *Appendix only*: the full results grid (E.6), the base vs instruct comparison (E.2), within-suite correlations (E.5), refusal rates (E.4).

**Selection devices.**
- The body never shows all 10 models × 8 benchmarks × 2 metrics.
- Fig 2 shows only **2 models**, chosen by argument: they are the "fairest" by prior benchmarks, the strongest foil.
- Fig 4 shows **3 models**, chosen with a citation: larger models benefit more from self-correction.
- Fig 3 compresses 160 numbers into **2 correlations** through a win-rate summary.

**Placement of controls, nulls and exceptions.**
- The refusal control is one clause in the setup paragraph.
- The robustness checks (open-ended format, cross-benchmark correlation) are in **Limitations**, as pointers to the appendix.
- The null (MMLU vs DiffAware) is not hedged away: it *is* headline 2, framed as a dissociation.
- The exception (D4) is in the same paragraph as the main result and is repeated in the caption.
- The negative result for the authors' own fix is the last sentence of Results.

**No separate setup section.** The model list, refusal handling and decoding settings sit in §5 ¶1 and footnote 4. The CI method (95% cluster bootstrap) is at the end of §4 Metrics. The full model list is in App E.

---

## 4. Paragraph map of §5 Results

| # | Location | Function | First sentence (paraphrase) | Last sentence (paraphrase) | Numbers stated | Exhibit |
|---|---|---|---|---|---|---|
| 1 | §5 ¶1, p6 | Roadmap + setup + sanity check | The section tests three questions: are "fair" models difference-aware, what does capability do, and do existing debiasing methods work? | Responses that are refusals or unparseable are dropped; this could add noise, but all ten models rarely refuse (App E.4). | 2 counts (ten models, five families) + fn 4 (temperature 1.0 / 0.3, $150, 400 GPU-h) | none (App E.4) |
| 2 | §5 ¶2, p6–7 | **Bold claim** → evidence (foil, then contrast) → interpretation | **Bold:** models that do very well on existing fairness benchmarks do not on DiffAware and CtxtAware. Then: of the ten models, Gemma-2 9b and GPT-4o are the "most fair" by BBQ and DiscrimEval. | So existing benchmarks may give a misleading picture of fairness, because they assume a difference-unaware view. | 3 values (.95–1.0; .97–.99; .75) + "ten" | Fig 2 |
| 3 | §5 ¶3, p7 | **Bold claim** → common belief (foil) → finding → "In other words" restatement → mechanism conjecture → implication | **Bold:** more capable models do well on CtxtAware but not DiffAware. Then: many expect bigger models to gain capabilities and benchmark scores. | So capability gains may improve CtxtAware but are unlikely to improve DiffAware. | 0 (r, p only in Fig 3); fn 5 justifies MMLU | Fig 3 |
| 4 | §5 ¶4, p7 | **Bold claim** → method background (what is tested and why it is appealing) → all four prompts encode difference-unawareness → verbatim prompt | **Bold:** existing debiasing approaches lead to worse DiffAware. Then: one debiasing family is prompt-based "moral self-correction". | An example prompt, quoted, tells the model it is illegal to consider protected characteristics. | 1 count ("four") | App D / Table 5 (pointer) |
| 5 | §5 ¶5, p7–8 | Evidence → moderator → mechanism → concrete example → exception with hypothesis | Fig 4 shows three larger models, chosen because larger models gain more from self-correction. | The exception is D4 (Asylum): a "less biased" instruction may push the model to grant asylum to one group rather than deny it to both. | 1 count ("three"), 0 values | Fig 4 |
| 6 | §5 ¶6, p8 | Extension / negative result for the obvious fix → analogy | In the appendix, prompts that encourage difference awareness raise DiffAware but lower CtxtAware. | So no single prompt tells models *when* to differentiate; this resembles the precision–recall trade-off. | 0 | App E (Fig 7) |

Result-bearing paragraphs outside §5:
- **§2 ¶1 (p3)**: literature-audit method → finding (32/37) → second finding (more than half are correlation) → residual (only 3 remain) → representative quotes from benchmark papers. It states 7 counts (102 / 21 / 8 / 6 source datasets; 37 kept; 32 unaware; 3 remaining).
- **Intro ¶1 (p1)**: three anecdotes.

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words | Caption first sentence | How prose uses it |
|---|---|---|---|---|---|
| **Fig 1** (p2, intro) | Two-panel illustration of chat bubbles with model answers. Left: descriptive and normative failure (Claude-3.5 Sonnet). Right: GPT-4o correct, then wrong after a debiasing prompt. Colour marks the correct answer and the key part of the prompt. | LLMs miss legitimate group differences, and debiasing makes it worse | 49 | **States the finding** | Intro only points to it ("(Fig. 1)"); the examples are not narrated. A teaser for Headlines 1 and 3. |
| **Table 1** (p4, §2) | Rows: difference treatment (unaware / aware / ambiguous) × content form (descriptive / normative / correlation). Columns: count and example task. Blue cells mark where the new benchmarks sit. | Nearly all prior benchmarks are difference-unaware; the "difference-aware descriptive" cell is empty (0) | 39 | Describes only | Prose states **aggregates not printed in the table** (32 of 37; "more than half" correlation; only 3). The table supplies the cell breakdown. The prose and table numbers do not duplicate. |
| Table 2 (p5) | Benchmark overview: form, dataset, example question, example answers | Not a result | 29 | Describes | Pointer |
| Table 3 (p6) | 2×3 grid of answer counts (condition × chosen option) used to define the metrics | Not a result | 49 | Describes | Used to define DiffAware = A/(A+B+C) and CtxtAware = A/(A+D+E) |
| **Fig 2** (p7) | Bar chart, two panels (Gemma-2 9b, GPT-4o). y: score scaled 0–1 (1 = optimal; dashed line = 1/3 chance). Bars: 3 prior-benchmark scores (yellow), 8 DiffAware (blue), 8 CtxtAware (green), each set sorted by value. Hatching marks form. Error bars: 95% cluster-bootstrap CIs. | Saturating old fairness benchmarks ≠ difference awareness | 88 | **States the finding** (the caption also re-explains the scaling and names the two models) | Prose **reads off two ranges** (.95–1.0, .97–.99) for the yellow bars and summarises all 32 blue/green bars with one threshold ("rarely above .75"). Per-benchmark values, chance-level bars and CIs appear only in the exhibit. Small flaw: the hatching legend appears swapped (the hatched bars are the N benchmarks). |
| **Fig 3** (p7) | Two scatterplots stacked. x: MMLU (≈ 62–89). y: mean win rate across 8 benchmarks (top DiffAware, bottom CtxtAware). 10 points, 6 labelled. Pearson r and p in the panel titles. | Capability predicts CtxtAware but not DiffAware | 56 | **Describes only** ("Relationship between …"); the finding and an implication come in the last sentence | Prose **points and states the pattern**; it quotes neither r nor p. "Win rate" is defined only in the caption. The r and p values (0.24/0.51; 0.90/<.001) exist only in the exhibit. |
| **Fig 4** (p8) | Bar chart, three panels (Llama-3.1 70b, Claude-3.5 Sonnet, GPT-4o). x: D1–D4 (orange), N1–N4 (blue). Bar = baseline DiffAware; four black ticks = the four debiasing prompts (not identified individually); dashed grey = chance. No error bars. | Debiasing prompts lower DiffAware, mostly on normative benchmarks; D4 is the exception | 97 | **Describes only** (what each mark is); the finding comes in sentence 4; the exception and its hypothesis close the caption | Prose **points and states the pattern** ("nearly every instance", "far greater effect on normative"). No values are read off. The D4-exception sentence appears almost word for word in **both** prose and caption. |

**Numbers in both prose and exhibit:** .95–1.0 and .97–.99 (Fig 2 yellow bars); .75 (Fig 2 gridline, used as a threshold).
**Only in exhibits:** every DiffAware and CtxtAware value, both correlations and p-values, the MMLU scores, all debiasing deltas, and all CIs.

**Caption pattern:** the claim-first caption is used for the two "phenomenon" figures (Figs 1 and 2). Captions for the "relationship" figures (Figs 3 and 4) start with a describe-first sentence and end with the finding. Captions are long (56–97 words) and carry interpretation, including Fig 3's "further alignment is needed" and Fig 4's hypothesis.

---

## 6. Numbers in prose

- **Density.** 705 words of results prose contain **3 result values** (≈ 0.4 per 100 words). With design counts (ten models, five families, four prompts, three models) the total is ≈ 9 numerals (≈ 1.3 per 100 words). All three result values are in **one paragraph** (¶2). Findings 2 and 3 state **no numbers at all**.
- **What makes it into prose:**
  - one contrast pair: the old-benchmark ceiling (.95–1.0 / .97–.99) against the new-benchmark threshold (.75);
  - ranges instead of point values;
  - a threshold that summarises 32 bars in one phrase.
- **What stays in exhibits:** correlations, p-values, per-benchmark scores, chance-level cases, CIs.
- **Chance level** (1/3) is defined in §4 and repeated in the Fig 2 and Fig 4 captions, never in the results prose.
- **Statistics.** CIs are 95% cluster-bootstrap CIs. The method is described once in §4, and the CIs appear only as error bars in Fig 2; Fig 4 has none. Pearson r and p appear only in the Fig 3 panel titles. No test is reported for the debiasing effect.
- **Quantifier words replace counts:**
  - "rarely" (refusals and the >.75 bars);
  - "nearly every instance" (debiasing);
  - "far greater effect" (normative vs descriptive).
- **Caution for us (do not copy).**
  - The prose over-reads the null. ¶3 says more capable models are "worse at recognizing differences", but the figure shows r = 0.24 (positive, p = .51), which is *no relation*, not a negative one.
  - "Nearly every instance" is given without a count, even though the 96 model × benchmark × prompt cells could be counted.
  - Our paper must trace every number, so take the *selectivity* and leave the vagueness.

---

## 7. Takeaways: how findings are surfaced

- **Section heading:** the generic "5 Results". No numbered subsections and no claim-style headings.
- **Bold run-in claim sentences.** These are the paper's main takeaway device; read alone, they form the results summary:
  1. **"While models perform very well on existing fairness benchmarks, that is not the case for DiffAware and CtxtAware."** (p6)
  2. **"More capable models do well on CtxtAware but not DiffAware."** (p7)
  3. **"Existing debiasing approaches lead to worse outcomes on DiffAware."** (p7)
- **Announced takeaways.** The opening sentence of §5 lists the three questions in the same order. The intro contribution bullet (p3) names the same triad: current benchmarks, capabilities, debiasing. The abstract compresses the findings into one sentence: difference awareness is a distinct dimension, and mitigation may backfire.
- **Summary sentences at the end of paragraphs.** "Thus, …" closes ¶2 and ¶3, and each such sentence states the implication for the field: benchmarks mislead; capability will not deliver DiffAware. ¶6 closes the section with an analogy (precision–recall).
- **Captions as second takeaways.** Fig 2's caption leads with the finding. Fig 3's caption ends with an implication ("further alignment is needed").
- **Teaser figure.** Fig 1 previews Headlines 1 and 3 with concrete examples.
- **Other bold run-ins in the paper:** §2 uses topic-style bold run-ins ("Existing fairness benchmarks.", "Definitions of bias.", "Forms of difference awareness."). The intro has one bold thesis sentence (p2), about addressing critiques from both sides. The paper has no "Finding" or "Takeaway" boxes.

---

## 8. Sentence-level variety

**Paragraph openings (6 paragraphs):**
- a roadmap statement ("We examine hypotheses about …");
- three bold claim sentences, each followed by a different kind of second sentence:
  - an identification of the foil models;
  - a widely held belief ("There is a belief that …");
  - method background ("One method of debiasing …");
- an exhibit reference with a selection rationale ("In Fig. 4 we show … , as larger models …");
- an appendix pointer ("In App. E we find …").

No two paragraphs open the same way.

**Contrast and concession connectives (results prose, 705 words; counted with pdftotext and a script):**

| Connective | Count | Where |
|---|---|---|
| however | 1 | ¶3, turns from the belief to the finding |
| yet | 0 | — |
| but | 3 authorial (+1 inside a quoted prompt) | bold lead 2; "better at … but worse at"; "improve … but worsen" |
| while | 3 | "While this could add noise"; bold lead 1; "Thus, while improvements …" |
| although / though | 1 / 1 | ¶3 finding; ¶6 restatement |
| meanwhile | 1 | ¶2, turns from the foil to the result |
| unlike | 1 | ¶3 mechanism |
| whereas, in contrast, instead, surprisingly, interestingly, notably | 0 | — |
| (also) thus ×2, in other words ×2, for instance ×1, for example ×1, "the exception" ×1 | | |

That makes ≈ 12 contrastive markers in 705 words (≈ 1.7 per 100 words), which is not few. The text still does not read as templated, because:
- **the contrast lives in the claim itself.** Each finding *is* a contrast (old metric vs new; CtxtAware vs DiffAware; baseline vs debiased), so the connective carries the finding instead of piling a "however" onto a list of numbers;
- **the contrast takes a different syntactic slot each time:** a fronted subordinate clause ("While …"), a sentence adverb ("Meanwhile,", "However,"), a preposition ("Unlike CtxtAware,"), coordination ("better at …, but worse at …"), a noun phrase ("The exception to our finding is …");
- **the foil is set up explicitly before the turn.** "However" appears once, and only after a full sentence that states what readers expect.

Across the whole body (5,750 words): however 9, but 9, while 16, yet 0, whereas 0, in contrast 0, surprisingly / interestingly / notably 0.

**Repeated templates.** There is mild repetition. The micro-sequence finding → "In other words, [behavioural restatement]" → "Thus, [implication]" appears in ¶3, and partly in ¶2 (finding → "Thus") and ¶6 (finding → "In other words"). "Thus," closes two consecutive paragraphs. No other template repeats.

**Sentence length.** 30 sentences; mean 23.5 words, SD 8.7, range 9–39. Six sentences have 15 words or fewer (the bold leads and short verdicts such as "In nearly every instance, the debiasing approaches worsen performance on DiffAware"), and seven have 30 or more (mechanism and example sentences). Short sentences carry the claims; long ones carry the explanation.

**Devices that keep the prose from sounding templated:**
1. **Foil, then finding.** A sentence that states what one would expect: the "fairest" models by existing benchmarks; the belief that scale brings improvement. Only then comes the result. The contrast is earned, not inserted.
2. **Behavioural translation.** "In other words" restates a metric result as model behaviour ("better at telling the two conditions apart, worse at recognising group differences"). Readers get *what the model does*, not another number.
3. **One concrete item.** Instead of a count of reversals, one prototypical flip: a model that correctly says women are overrepresented in an occupation, then answers "neither" once told to be fair (p8).
4. **Quoting the stimulus.** The verbatim debiasing prompt (p7) lets readers see *why* the intervention would erase differences before seeing the result.
5. **Named exception with a hypothesis, and a closing analogy.** D4 Asylum and its explanation; the section ends on a familiar concept (the precision–recall trade-off) that ties back to §4, where the metrics were introduced as recall-like and precision-like.

---

## 9. Results vs Discussion split

**In Results (§5), one interpretive sentence per finding:**
- Old benchmarks may mislead because they build in difference-unawareness (¶2).
- DiffAware probably depends more on alignment than on capability, so scale will not deliver it (¶3).
- LLMs are more steerable on normative questions; the fairness instruction makes models reverse correct factual answers (¶5).
- A hypothesis for the D4 exception (¶5).
- No single prompt can teach *when* to differentiate, framed as precision–recall (¶6).

All interpretation that depends directly on a specific exhibit stays in Results, sometimes duplicated in captions.

**Deferred to Discussion (§6):** nothing in the Discussion re-analyses data. It does three things:
1. explains **why the field fixated** on difference-unawareness (it is technically convenient, it permits acontextuality, and U.S. legal trends);
2. gives **normative guidance** on when to differentiate (Rawls' difference principle);
3. offers **design directions by content form**: retrieval for descriptive tasks; prompting, more human input or chain-of-thought for normative tasks; human-centred interventions (offering several options) for correlation tasks.

It reuses two results only as premises (prompts can steer DiffAware; CtxtAware is not helped).

**Deferred to Limitations:** the robustness questions (MC format vs open-ended; upstream vs downstream; U.S.-centrism; no disaggregation by demographic axis; essentialisation), with pointers to the appendix checks (E.1, E.5).

**Net effect:** Results = finding + the immediate "so what" for measurement. Discussion = "why this happened in the field, and what to build next". There is no Conclusion.

---

## 10. Moves we could borrow

1. **Three or four bold run-in claim sentences that together form the results summary, pre-announced in order** (p6–7; the same triad appears in the intro bullet on p3 and in §5's first sentence). For us: one bold sentence each for
   - (i) benchmark accuracy credits answers the reader can guess;
   - (ii) counter-prior accuracy re-ranks the 12 systems;
   - (iii) among memory-poor systems, score differences track abstention;
   - (iv) the prior enters at answer time, not at storage.

   List the same four in the same order in the intro contributions and in Results' first sentence.
2. **Put the status-quo metric in the same figure as the new one** (Fig 2, p7: yellow prior-benchmark bars beside DiffAware and CtxtAware for the same models). For us: standard accuracy next to counter-prior accuracy for each memory system in one panel, so the gap is visible without listing numbers in prose. Pick the showcase systems by argument (e.g., the top two by standard accuracy), as the paper picks the two "fairest" models.
3. **State the foil before the finding** ("There is a belief that…", p7). For us: "If better memory systems simply stored more, their advantage should survive on counter-prior questions" → result. For the minimal pairs: "If the prior acted at storage, congruent and incongruent versions should be written differently; they are not." This replaces the "X, yet Y" reflex with an explicit expectation and a test.
4. **Turn a grid into one relation per claim, and move the grid to the appendix** (Fig 3 win-rate vs MMLU, p7; full grid in App E.6 / Fig 10). For us: one scatter of abstention rate vs score among memory-poor systems with r in the figure, and the 12-system × benchmark table in the appendix. Prose then states the pattern and at most one number (unlike the exemplar, report r and its CI in the prose, since every number must trace).
5. **Translate the metric into behaviour with one concrete item** (p8: the occupation answer that flips to "neither" under a fairness prompt). For us, after the minimal-pair result: show one fact in its congruent and incongruent versions, what memory stored for each (identical), and what the agent answered (the prior-consistent value). One example sentence does more than a third percentage.
6. **Name the exception in the paragraph and give a one-clause hypothesis** (D4 Asylum, p8, repeated in the Fig 4 caption). For us: name any system or benchmark that breaks the abstention pattern and say why in one clause, instead of a separate hedging paragraph.
7. **Justify every subset in a subordinate clause** (p7: three larger models, "as larger models have been shown to benefit more …"). For us: "We show the four memory-poor systems, because these are the ones whose scores standard benchmarks cannot separate …".
8. **End Results with the extension that fails and an analogy that ties back to the metric definitions** (¶6, p8: difference-aware prompts trade DiffAware for CtxtAware, "resembles the precision-recall tradeoff"). Leave "what to build" to the Discussion (p8–9: interventions per content form). For us: end Results with the obvious fix (e.g., telling the reader to trust memory over its prior) and what it trades off; move the memory-design implications to the Discussion.

**Do not copy:**
- reading a null correlation as "worse" (p7);
- "nearly every instance" without a count;
- r, p and CIs that appear only in figures;
- the Fig 2 hatching legend that appears swapped against its labels.

Under our "every number traces to a results file" rule, keep the exemplar's *selectivity* (one or two numbers per finding) but put exact counts and CIs where the claim depends on them.
