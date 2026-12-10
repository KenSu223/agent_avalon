# Exemplar 3: Results-section dissection

Source PDF: `paper_v3/exemplars/3_pattern_recognition_mcq_ACL25.pdf` (21 PDF pages; printed pp. 5321–5341).
Page references give the PDF page with the printed page number in brackets, e.g. p.6 [5326].
Counts below come from my transcription of the results prose: Section 4 running text, excluding captions, table cells and the four quote boxes. They were computed with a small script, so treat them as ±2.

---

## 1. Basics

| Item | Value |
|---|---|
| Title | *Pattern Recognition or Medical Knowledge? The Problem with Multiple-Choice Questions in Medicine* (Griot, Vanderdonckt, Yuksel, Hemptinne) |
| Venue | ACL 2025, long paper (Proceedings of the 63rd Annual Meeting, Vol. 1), pp. 5321–5341 |
| Main body | Introduction p.1 [5321] → Conclusion p.9 [5329]. About 8.8 pages, using the camera-ready 9-page allowance. Limitations run p.9–10. References p.10–13. Appendix A–B p.14–21 [5334–5341]. |
| Section plan | 1 Introduction · 2 Related work (about 1.2 pp; it is mostly a description of MedQA, MedMCQA, PubMedQA and MMLU-Medical) · 3 Methods (about 2.3 pp) · **4 Results** · 5 Discussion (about 1.3 pp) · 6 Conclusion (about 0.4 pp) · 7 Limitations |
| Results sections | **4 Results**, from p.5 [5325] (right column, about a quarter of the way down) to p.8 [5328] (left column, about 70% down). Subsections: 4.1 Dataset (4.1.1 Internal consistency, 4.1.2 Language); 4.2 Evaluations (4.2.1 General Results, which includes a bold run-in paragraph "Finetuned Models"; 4.2.2 Cross-Benchmark Analysis); 4.3 Interpretability (4.3.1 Input and Reasoning Ablations; 4.3.2 Qualitative Analysis; 4.3.3 Hallucinations; 4.3.4 Medical Assumptions; 4.3.5 Test-Taking Strategies) |
| Share of body | About 5.4 of roughly 17 body columns, i.e. 2.7 pp or **about 30%** (Fig. 2, Table 2, Fig. 3 and Table 3 included). Sub-shares: 4.1 Dataset about 0.7 col; 4.2 about 2.8 col; 4.3 about 1.9 col. Results prose is about **1,050 words** (4.1 ≈ 325, 4.2 ≈ 380, 4.3 ≈ 345). Discussion plus Conclusion is about 920 words. |
| Exhibits, main body | **3 figures + 3 tables.** Fig. 1 (generation pipeline, p.2), Table 1 (model list, p.4), Fig. 2 (accuracy bars, p.6), Table 2 (significance matrix, p.6), Fig. 3 (regression scatter, p.7), Table 3 (ablation, p.7). There are also **4 unnumbered, titled quote boxes** in 4.3 (p.7–8). Results itself holds Fig. 2, Fig. 3, Table 2, Table 3 and the 4 boxes. |
| Exhibits, appendix | **1 figure + 8 tables.** Fig. 4 (annotation UI); Tables 4–5 (API parameters, generation prompt); Table 6 (accuracy by question-generator × language); Tables 7–8 (pairwise significance, English / French); Tables 9–10 (example vignette and recall items); Table 11 (all 91 pairwise Cohen's d). |

---

## 2. Result inventory (reconstructed experiments)

Setup: a fictional organ ("Glianorex"). Two generator LLMs (GPT-4 Turbo, Claude 3.5 Sonnet) wrote a textbook and four-option MCQs, which were translated to French. 14 models were scored zero-shot by log-likelihood. Two physicians served as a human reference. One extra model (DeepSeek-V3-0324) was used for input/reasoning ablations and for reading its chain-of-thought (CoT).

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R1 | Resulting corpus | 2 textbooks × 2 languages, each about 35,000 words. GPT-4 Turbo items: 264 per language. Claude items: 224 per language. That makes 976 items in total; this total is my sum, the paper never states it. | Text 4.1, p.5 | Descriptive / setup |
| R2 | Physician check of textbook internal consistency | "No major flaws". Minor inconsistencies fall into 2 categories (contradictions, omissions), with one concrete example each (organ location; the *splanchnopleure* origin). **No counts.** | Text 4.1.1, p.5 | Control / sanity (validity of the stimuli) |
| R3 | Cross-language consistency | Only negligible variation, in French abbreviation conventions. No numbers. | Text 4.1.2, p.6 | Sanity |
| R4 | Item-quality ratings by 2 physicians on a 100-item English sample (7-point Likert) | 6.94 and 6.86 out of 7 | Text 4.1.2, p.6 | Sanity / validity |
| R5 | Incomplete items (needing more context) | 8 items (4 per language), "< 1% of total" | Text 4.1.2, p.6 | Sanity |
| R6 | **Headline: model accuracy on fictional MCQs** | Mean over 14 models **63.8%**. From Fig. 2: per-model overall 0.55–0.72, English 0.57–0.73, French 0.49–0.70. Chance is 25%; that figure appears only later (4.3.1). | Text 4.2.1 ¶1 + Fig. 2, p.6 | **Headline** |
| R7 | **Human reference: two physicians on 100 English items** | **27% each**, described as within the range of random answering. No test or CI is reported. Physicians' own account: fictional terminology and recall-heavy items forced them to guess. | Text 4.2.1 ¶1 + Fig. 2 (top bar "Medical doctors (100 questions)" 0.27), p.6 | **Headline contrast / control.** It shows the content cannot be known without the textbook. |
| R8 | Pairwise significance between models, overall | "Significant difference" between top- and bottom-performing models. Table 2 shows 12 significant pairs out of 91; my count, not stated. All involve Qwen1.5-7B, meerkat-7b or Mistral-7B against stronger models. gpt-4o vs meerkat and gpt-4o vs Mistral-7B are both p < 0.0001. | Text 4.2.1 ¶2 + Table 2, p.6 | Secondary (between-model spread) |
| R9 | Pairwise significance by language | Significant differences "more frequent in English". Table 7 (EN) has 13 starred pairs; Table 8 (FR) has 6 (my counts). | Text 4.2.1 ¶2 → appendix Tables 7–8 | Secondary |
| R10 | Effect sizes (Cohen's d) for all model pairs | Most are negligible: Yi-34B vs Yi-9B d = 0.002; Yi-34B vs gpt-3.5 d = 0.030. Some are "noticeable": meerkat vs gpt-4o d = 0.343; gpt-4-turbo vs Mistral-7B d = 0.254. In Table 11, 71 of 91 pairs have d < 0.2, and the largest d is 0.348 (gpt-4o vs Mistral-7B), which the text does not cite. | Text 4.2.1 ¶2–3 → appendix Table 11 | Generality. It supports "models are closely aligned", i.e. the effect is uniform across models. |
| R11 | English vs French | Mean English **65.7%** vs French **61.8%**. Fig. 2 has English > French for 11 of 14 models; Llama-3-70B and gpt-4-turbo are slightly higher in French, and Qwen1.5-32B is tied. | Last sentence of 4.2.1 ¶3 + Fig. 2 caption, p.6 | Robustness / scope (the effect holds in both languages, lower in French) |
| R12 | Medical fine-tunes (internistai-7b, meerkat-7b) vs their base Mistral-7B | **No numbers in prose.** From Fig. 2: English 0.63 / 0.61 vs 0.57; French 0.60 / 0.49 vs 0.53. Claim: the gain appears in English, not French. *Accuracy note:* in appendix Table 7 neither fine-tune differs significantly from Mistral-7B in English. In French, internistai is above its base on point estimate (0.60 vs 0.53), so "not replicated in French" holds only for meerkat. The claim nevertheless made it into the abstract. | Run-in "Finetuned Models", 4.2.1, p.6–7 (Fig. 2 not cited) | Secondary finding / scope |
| R13 | **Cross-benchmark regression** across models: Glianorex English accuracy vs MedQA-USMLE 4-option accuracy | **R² = 0.5952, p < 0.01**. Fig. 3 adds 95% prediction bands. The text pairs this with an unquantified "relationship between model size and performance" and concludes that medical-benchmark gains may partly reflect pattern recognition. | Text 4.2.2 + Fig. 3, p.7 | Implication / external link (connects the artificial benchmark to the real one) |
| R14 | DeepSeek-V3 zero-shot (full question) | Average **70.1%** (EN 0.705, FR 0.697), "consistent with" the top models in R6 | Text 4.3.1 ¶1 + Table 3, p.7 | Bridge / replication with a newer, stronger model |
| R15 | Chain-of-thought vs zero-shot | **70.3%** (EN 0.717, FR 0.689), a "marginal" gain. Cohen's κ for zero-shot vs CoT predictions: **0.681 EN, 0.653 FR** ("substantial agreement"). | Text 4.3.1 ¶1 + Table 3, p.7 | Null. Explicit reasoning adds nothing, which feeds the mechanism story. |
| R16 | **Answers-only ablation** (question stem removed) | Average **46.5%** (EN 0.457, FR 0.473). Reported as significantly above chance (25%) with no test statistic shown, and well below the full prompt (70.1%). Read as support for Balepur et al. (2024): meta-strategies and surface shortcuts. | Text 4.3.1 ¶2 + Table 3, p.7 | **Mechanism.** This is the key ablation. |
| R17 | Answers-only + CoT | Average 0.455 (EN 0.473, FR 0.438). **Never mentioned in prose.** | Table 3 only, p.7 | Exhibit-only (a second null for CoT) |
| R18 | Answer-length cue: is the chosen option longer than the alternatives? | No significant difference (p > 0.05). The test is not named and no effect size is given. | Last sentence of 4.3.1 ¶2, p.7 | **Rules out an alternative** (length heuristic); null |
| R19 | Qualitative CoT reading (DeepSeek-V3, English, correct and incorrect items) | Three recurring patterns. **No frequencies**; only frequency words (frequently, predominantly, occasionally). | 4.3.2, p.7 | Mechanism (taxonomy) |
| R19a | Hallucination | The model invents facts from the stem and options. This mostly leads to wrong answers, occasionally right ones. Example: a made-up "best imaging technique". | 4.3.3 + box "Hallucination", p.7 | Mechanism (illustration) |
| R19b | Generalized medical assumptions | Properties of real autoimmune disease (e.g. genetic risk) are carried over to the fictional disease. Occasionally right, frequently wrong. | 4.3.4 + box "General medical principles", p.7–8 | Mechanism |
| R19c | Explicit test-taking strategies | The model prefers highly specific options and options shaped like exam answers. The text compares this to human heuristics (avoiding "always"/"never"). | 4.3.5 + boxes "Specificity" and "Test construction", p.8 | Mechanism. A human analogy gives it a scope. |

**Planned in Methods but not reported as such.** The Methods announce a two-way ANOVA (model × subset) with Tukey HSD, and a binomial test of each model against chance. Results show only significance stars (Table 2), with no F statistic and no per-model binomial result. The "relationship between model size and performance" cited in R13 is never quantified.

**Results that live only in the appendix** (one line each):
- **Table 6**: accuracy of all 14 models split by question generator (GPT-4 Turbo vs Claude) and language. This is the "replicated with two generator models" safeguard from §3.1.5, and **it is never referenced in the main body**. By my computation the means are EN 0.668 (GPT-written items) vs 0.644 (Claude); FR 0.613 vs 0.622.
- **Tables 7 and 8**: pairwise significance stars within English and within French (cited from 4.2.1).
- **Table 11**: all 91 pairwise Cohen's d values (cited from 4.2.1).
- **Tables 9 and 10**: example vignette and recall items, EN and FR (cited from 4.1).
- **Tables 4 and 5, Fig. 4**: generation parameters, MCQ prompt, human-annotation interface (reproducibility, not results).

---

## 3. From inventory to section: selection and order

**Grouping.** Results are grouped by stage of the study, not by claim:
1. **4.1 Dataset**: is the instrument valid? (R1–R5)
2. **4.2 Evaluations**: the phenomenon and how it varies (R6–R13)
3. **4.3 Interpretability**: how the models get there (R14–R19)

**Logic of the order.**
1. Instrument validity: textbooks are coherent, items are rated near board level, and fewer than 1% are incomplete.
2. Headline phenomenon: models score about 64% while physicians are at chance.
3. Generality: differences between models are small, and the effect holds in both languages.
4. A scope variable: medical fine-tuning helps in English only.
5. Link to the real benchmark: MedQA scores predict scores on the fictional benchmark.
6. Mechanism, quantitative: CoT adds nothing; options alone give 46.5%; the length cue is ruled out.
7. Mechanism, qualitative: three named strategies, each with verbatim evidence.

The arc is **validity → phenomenon → generality and scope → external link → mechanism (ablation, then traces)**. It is a sensible arc for an analysis paper. The weak point is that the headline is delayed by about 0.7 column of dataset validation.

**What gets how much space.**
- *Own subsection or heading:* dataset validity (3 headings); the general result; the cross-benchmark regression (one paragraph, own heading); the ablations; each of the three qualitative patterns (own subsubsection plus a quote box).
- *One paragraph:* the headline (3 sentences, 2 numbers); fine-tuning (bold run-in heading, 2 sentences, 0 numbers).
- *One sentence:* the English vs French gap, appended with "Additionally" to the end of the effect-size paragraph; the answer-length null (last sentence of 4.3.1).
- *Exhibit only:* all per-model accuracies and CIs; AO+CoT; EN/FR splits of the ablation.
- *Appendix only:* the generator replication (Table 6), within-language significance, all d values, example items.

**Where controls, replications and nulls sit.**
- *Controls* are placed right next to what they calibrate. The human reference is sentence 2 of the headline paragraph. Chance (25%) is in the same sentence as the answers-only result.
- *The validity checks* are front-loaded as their own subsection.
- *Replication* is handled in two ways. The new model's zero-shot score (70.1%) is used as a one-clause bridge into the ablations ("consistent with the top-performing models"). The generator replication is buried in an unreferenced appendix table.
- *Nulls* are reported, but they are softened or tucked away. CoT becomes "only marginal improvement". The length test is one clause with a bare p > 0.05. AO+CoT is silent.

There is no "rule out alternative explanations" subsection; the length check is the only explicit rule-out.

---

## 4. Paragraph map of Section 4

Number counts give result values stated in the paragraph. Model names and citation years are excluded; spelled-out counts are included.

| # | Location | Function | First sentence (paraphrase) | Last sentence (paraphrase) | Numbers | Exhibit used |
|---|---|---|---|---|---|---|
| P1 | 4.1 ¶1 | Description of the built resource | Both generator models produced textbooks following the planned structure. | Every item has four options and one key, in the MedQA-USMLE style. | 3 (35,000; 264; 224) | App. Tables 9–10 (examples) |
| P2 | 4.1.1 ¶1 | Claim + evidence (validity) | A partial physician review found no major flaws. | Concession: the inconsistencies were subtle and did not undermine the content. | 0 | none |
| P3 | 4.1.2 ¶1 | Evidence (validity) | Content is consistent across languages apart from French abbreviations. | Only 8 items (4 per language, <1%) lacked needed context. | 5 (6.94, 6.86, 8, 4, <1%), plus the sample size of 100 and the scale "out of 7" | none |
| P4 | 4.2.1 ¶1 | **Headline claim → reference point → explanation of the reference** | All models scored relatively high, averaging 63.8% (Fig. 2). | Physicians said fictional terms and recall-heavy items forced them to guess. | 2 (63.8%, 27%) | Fig. 2 |
| P5 | 4.2.1 ¶2 | Evidence on between-model spread → interpretation | Top- and bottom-performing models differ significantly (Table 2). | This holds for most pairs, so the models perform very similarly. | 2–3 (d = 0.002, 0.030; "close to 0") | Table 2; App. Tables 7, 8, 11 |
| P6 | 4.2.1 ¶3 | Exception → summary → **unrelated add-on** | "However", some pairs show larger effects (d = 0.343, 0.254). | English averaged 65.7% vs French 61.8%. | 4 | (Table 11 implied; Fig. 2 implied) |
| P7 | 4.2.1 run-in "Finetuned Models" | Claim → exception → interpretation | The two medical fine-tunes beat their base model in English. | "However", not in French: domain training helps the trained language, and missing multilingual data may hurt the others. | 0 | none cited (values only in Fig. 2) |
| P8 | 4.2.2 ¶1 | Method sentence → evidence → implication | We regressed fictional-benchmark English accuracy on MedQA-USMLE accuracy (Fig. 3). | Together with model size, this suggests benchmark gains partly reflect pattern recognition. | 2 (p < 0.01, R² = 0.5952) | Fig. 3 |
| P9 | 4.3.1 ¶1 | Bridge result → null → agreement statistic | DeepSeek-V3 zero-shot reaches 70.1%, in line with the top models. | Zero-shot and CoT predictions agree substantially (κ 0.681 EN, 0.653 FR). | 4 | Table 3 |
| P10 | 4.3.1 ¶2 | **Key ablation → bounded by floor and ceiling → interpretation via literature → rule-out** | With only the answer options, accuracy is 46.5%. | Chosen answers are not systematically longer (p > 0.05). | 3 (46.5%, 25%, p > 0.05) | Table 3 (implied) |
| P11 | 4.3.2 ¶1 | Roadmap / transition | Reading the CoT traces turned up three recurring patterns (named). | For each pattern we describe it and show examples. | 0 | — |
| P12 | 4.3.3 ¶1 | Claim → consequence → example | The model often invents knowledge from the stem and options. | Example: an invented "best imaging test" led to a wrong answer. | 0 | Box "Hallucination" |
| P13 | 4.3.4 ¶1 | Claim → example | The model carries real autoimmune-disease properties over to fictional diseases; sometimes right, often wrong. | Example: it assumed real genetic risk factors would apply. | 0 | Box "General medical principles" |
| P14 | 4.3.5 ¶1 | Claim → human analogy | The model uses explicit heuristics: very specific options, exam-like phrasing. | Human test-takers do this too, e.g. avoiding "always"/"never". | 0 | Box "Specificity" |
| P15 | 4.3.5 ¶2 | One-sentence claim → box | The model also recognised and exploited answer shapes it saw as typical of exams. | (same sentence) | 0 | Box "Test construction". **The section ends on this quote box with no summary.** |

Shape. Paragraphs are short: a median of about 3 sentences and 17–138 words. Most do one job, except P6, which carries an exception, a summary and a different result. The two strongest paragraphs (P4, P10) follow the same three-step shape: **number → what it is compared to → what that means**.

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words | Caption's first sentence | How prose uses it |
|---|---|---|---|---|---|
| **Fig. 1** (p.2, Methods) | Pipeline diagram: 3 stages (TOC → subsections → iterative question generation), with a "stethoscope" icon for physician QA at each stage | Expert QA at every generation step | 62 | Describes (names the pipeline, then lists the steps) | Pointed to once from Methods ("process detailed in Figure 1") |
| **Table 1** (p.4, Methods) | Model id × licence, 12 base models | Which models were evaluated | 23 | Describes | Pointer only |
| **Fig. 2** (p.6) | Horizontal grouped bars. Rows: 14 models sorted by overall accuracy (worst at top, best at bottom), plus a "Medical doctors (100 questions)" bar on top. Each model has 3 bars (French / Overall / English) with 95% CI whiskers and printed values. x-axis accuracy 0.2–0.8. **No chance line.** | All models sit around 0.55–0.72, far above the doctors' 0.27. | 53 | Describes ("Accuracy of the evaluated models … with 95% CIs"). Its **second** sentence states a finding, but the secondary one (English > French for most models). The headline contrast is presented only as "a human reference". | Prose gives the grand mean (63.8%; not printed on the figure, it is a mean over bars) and reads one number off it (27%). It does not read per-model values. The fine-tuning paragraph depends on Fig. 2 values but neither cites the figure nor states a number. |
| **Table 2** (p.6) | Sparse matrix. Rows: 6 stronger models. Columns: Qwen1.5-110B, meerkat-7b, gpt-4o, Mistral-7B. Cells: significance stars. | Significant differences exist only between the strongest and weakest models. | 25 | Describes (plus the star legend) | Pointer only ("as shown in Table 2"); no values read off |
| **Fig. 3** (p.7) | Scatter. x = MedQA-USMLE accuracy (0.4–1.0), y = Glianorex English accuracy (0.55–0.75). 14 points, 6 labelled. OLS line with dotted 95% prediction bands. | Models that score higher on MedQA also score higher on fictional content. | 16 | Describes ("Linear regression analysis comparing …"). **R² is not in the caption or the figure.** | Prose gives R² and p (prose-only numbers). Point values are figure-only. |
| **Table 3** (p.7) | Rows: English / French / Average. Columns: zero-shot / CoT / AO+zero-shot / AO+CoT. Cells: accuracy to 3 decimals, best in each row in bold. | Removing the stem costs about 24 points but leaves about 46%; CoT changes nothing. | 24 | Describes, and defines AO | Prose reads 3 of the 4 Average cells (70.1, 70.3, 46.5) and converts them to percent. EN/FR cells and the whole AO+CoT column are table-only. Chance (25%) is prose-only. |
| **4 quote boxes** (p.7–8) | Shaded, titled boxes ("Hallucination", "General medical principles", "Specificity", "Test construction") holding verbatim CoT excerpts of 1–4 sentences | Each shows one strategy in the model's own words | — (title only, no caption) | n/a | Each sits right after the paragraph that names the pattern. Prose makes the claim; the box is the evidence. |

**In both prose and an exhibit:** 27% (Fig. 2); 70.1 / 70.3 / 46.5 (Table 3 Average row).
**Prose only:** 63.8%, 65.7% and 61.8% (derived means); R² = 0.5952 and p < 0.01; κ values; Cohen's d examples; chance = 25%; the length test p > 0.05; the dataset numbers (35,000 words, 264/224 items, Likert 6.94/6.86, 8 incomplete items).
**Exhibit only:** all 14 per-model accuracies and CIs; which pairs are significant; DeepSeek EN/FR splits; AO+CoT; regression point positions.

Pattern: the prose gives **aggregates and test statistics**, and the exhibits carry **per-unit values**. Prose points to exhibits with "as shown in / as illustrated in" (5 times) rather than walking through them.

---

## 6. Numbers in prose

- **Density.** About 26 numbers in about 1,050 words of results prose, i.e. **≈2.5 per 100 words**. They are concentrated: the seven quantitative paragraphs P4–P10 (≈520 words) carry 18 numbers, **≈3.5 per 100 words**. The five qualitative paragraphs P11–P15 (≈205 words) carry **zero**. The densest paragraph is P9: 4 numbers in 59 words.
- **What goes into prose:**
  - grand means (63.8; EN 65.7 vs FR 61.8)
  - one human reference (27) and one chance level (25)
  - one ablation ladder (70.1 → 70.3 → 46.5)
  - one agreement statistic (κ)
  - one fit statistic (R²) with a p threshold
  - for Cohen's d, two near-zero pairs and two "noticeable" pairs, picked as illustrations. The noticeable pair cited is not the true maximum (0.348).
- **What stays out of prose:** every per-model accuracy, every CI, the fine-tuning comparison values, the EN/FR split of the ablation, and the AO+CoT cell.
- **How statistics are reported.**
  - CIs appear only as whiskers in Fig. 2, never in prose.
  - p-values appear as thresholds (p < 0.01, p > 0.05) or as stars in tables.
  - "Significantly exceeds random chance" (46.5% vs 25%) and "within the expected range for random answering" (physicians 27%) are asserted without a test result.
  - R² is given to 4 decimals (0.5952), which is over-precise.
  - Prose uses percent while the exhibits use proportions (0.27, 0.705).
  - Cohen's d is applied to accuracy differences between models. The magnitude labels follow Cohen (2013) and are not tied to any practical meaning.

---

## 7. How takeaways are surfaced

**Headings are topical noun phrases, not claims:**
- 4 Results
- 4.1 Dataset
- 4.1.1 Internal consistency
- 4.1.2 Language
- 4.2 Evaluations
- 4.2.1 General Results
- (run-in bold) Finetuned Models
- 4.2.2 Cross-Benchmark Analysis
- 4.3 Interpretability
- 4.3.1 Input and Reasoning Ablations
- 4.3.2 Qualitative Analysis
- 4.3.3 Hallucinations
- 4.3.4 Medical Assumptions
- 4.3.5 Test-Taking Strategies

Discussion headings: 5.1 Evaluation Implications (5.1.1 Benchmarking, 5.1.2 Training) · 5.2 Medical Implications · 5.3 Recommendations · 5.4 Alternatives.

**What is absent.** There are no bold lead sentences, no "Finding"/"Takeaway" boxes, no summary sentence at the end of 4.2 or 4.3, and no numbered findings list in the Introduction. The Introduction ends by stating the research question (pattern variation vs test-taking strategies on unfamiliar content) and the design. Findings appear only in the abstract, as a 64% vs 27% contrast, a fine-tuning sentence and a mechanism sentence.

**How takeaways actually reach the reader:**
1. **The title is a question that the design answers.** "Pattern Recognition or Medical Knowledge?" frames every result as evidence for one side. The Results prose seldom says the answer outright; the design makes it obvious.
2. **Paragraph-final interpretive clauses.** For example, P5 ends with "models closely aligned", P8 with "partially attributable to enhanced pattern recognition", and P10 with "meta-strategies such as question inference and surface-level shortcuts".
3. **Mechanism-named subheadings** in 4.3.3–4.3.5 (Hallucinations / Medical Assumptions / Test-Taking Strategies). These are the closest thing to claim headings.
4. **The Discussion opens by restating the headline contrast in words, without numbers**: models high, physicians at chance, therefore pattern recognition and test-taking even on unfamiliar content. This first paragraph of 5.1 is effectively the "takeaway box" for the whole Results section.

---

## 8. Sentence-level variety

**Paragraph openers** (15 paragraphs):
- Claim with the system as subject: P2, P3, P4, P5, P7, P12, P13, P15
- Description: P1
- Concessive "However,": P6
- Procedure ("We conducted a linear regression…"): P8
- **Condition as subject or opener** ("In the zero-shot configuration, …" P9; "When prompted exclusively with answer choices, …" P10)
- Roadmap: P11
- "We identified…": P14

No paragraph opens with a question or with a prediction ("if X, we would expect Y"). The only hypothesis talk comes after the fact (P10: the result "supports the hypothesis proposed by Balepur et al.").

**Contrast and concession connectives in the results prose** (about 1,050 words, 49 sentences):

| Connective | Count | Where |
|---|---|---|
| however | 2 | P6 opener; P7 sentence 2 |
| yet | 0 | |
| but | 4 | all mid-sentence: P2, P7, P12, P13 |
| while | 4 | 1 contrastive (P1); **3 concessive "While X, Y"** (P2, P6, P10) |
| whereas | 1 | P6 |
| in contrast / instead / surprisingly / interestingly / notably | 0 | |
| *(additive)* also | 4 | |
| *(additive)* furthermore / additionally / overall | 1 each | |
| for instance / for example | 3 / 1 | |

**Templates that do repeat.** This exemplar is plain, not template-free.
- **"[result], indicating / suggesting [interpretation]"**, a trailing participle clause: indicating ×4, suggesting ×3, suggest(s) ×2, i.e. **9 times in 49 sentences**.
- **"as shown in Table n / as illustrated in Figure n"**: 5 times.
- **Concessive "While X, Y"**: 3 times.
- **"occasionally … but frequently" / "predominantly … but occasionally"** in adjacent subsections 4.3.3 and 4.3.4.
- **P6** joins an exception, a summary ("Overall, …") and an unrelated result ("Additionally, …"). This is exactly the list-like pattern our PI objects to.

**Sentence length.** 49 sentences; mean 21.4 words, SD 6.2, range 12–41. Short sentences (12–13 words) carry the qualitative claims ("The model frequently generated fabricated knowledge…"). The longest sentences carry the physician testimony and the fine-tuning interpretation.

**Devices that keep the prose from reading as a list of numbers.** These are mostly structural, not lexical.
1. **An immediate reference point.** The headline number is followed in the very next sentence by a comparison ("To place this score in perspective"), then by a human explanation of that comparison (the physicians' own account). The number gets its meaning within three sentences (P4).
2. **A floor/ceiling bracket.** The answers-only result is placed between chance (25%) and the full prompt (70.1%) in a single concessive sentence, so the reader knows exactly what the intermediate value means (P10).
3. **The manipulation is the sentence subject.** "When prompted exclusively with answer choices, …" puts the experimental condition first and the number second (P9, P10).
4. **Shown, not asserted.** Each qualitative claim is one or two plain sentences followed by a titled box of the model's own words, which breaks the rhythm of the prose (P12–P15).
5. **Concrete named examples and a human analogy** instead of aggregates: the *splanchnopleure* omission, the invented imaging test, and the "always"/"never" heuristic shared with human test-takers (P2, P12, P14).

---

## 9. Results vs Discussion split

**Interpretation that stays in Results** (one clause per result, usually a trailing "suggesting/indicating"):
- physicians guessed because of fictional terminology (from their testimony)
- models are closely aligned
- fine-tuning helps only the training language, and missing multilingual data may hurt
- **MedQA gains may partly reflect pattern recognition** (P8). This is a field-level claim, made in Results on the strength of one R².
- CoT has limited effectiveness
- answers-only supports meta-strategies (Balepur et al.)
- the three strategy labels themselves

**Deferred to Discussion** (no numbers anywhere in §5):
- **5.1 Evaluation Implications.** Restates the headline (models high, physicians at chance) and concludes pattern recognition / test-taking.
- **5.1.1 Benchmarking.** MCQ benchmarks may overestimate capability. Links to the literature showing larger models are less reliable, and proposes benchmarks like theirs as a development-time check.
- **5.1.2 Training.** Are fine-tuning gains test-taking skill or knowledge? Brings in outside evidence: prompt optimisation erases medical fine-tuning gains, and extraction training is needed to use stored knowledge.
- **5.2 Medical Implications.** Patient safety and trust. It argues that clinicians cannot be expected to read CoT, so zero-shot answers must be trustworthy. This builds implicitly on the CoT null (R15).
- **5.3 Recommendations.** Involve medical professionals in evaluation. Evaluate models with clinical-trial-style outcome questions; one concrete example question is given.
- **5.4 Alternatives.** Case-based reasoning items, key-feature problems, rubric-scored open-ended questions (LLM judge plus expert check), and simulated clinical environments.

**How results feed the recommendations.**
- Each Discussion subsection opens by **restating one result in words**: the headline in 5.1, uniformity across models in 5.1.1, fine-tuned > base in 5.1.2. It then widens to implication, then to literature, then to a recommendation.
- The link is to the **headline contrast and the mechanism** (R6/R7, R16, R19), never to a specific statistic. 5.3 and 5.4 are largely literature-driven and do not cite back to particular results. No sentence of the form "because options alone yield 46.5%, item formats that hide the options …" appears.
- There is also a small inconsistency. 5.1.1 says performance is high "regardless of … size", while 4.2.2 leans on a size–performance relationship.

---

## 10. Moves we could borrow

1. **Headline number, then reference point, then the reference explained, in one 3-sentence paragraph** (P4, p.6). For us: open Results with the standard-benchmark credit, and in the next sentence give what the reader LLM scores **with no memory at all**. That is our analogue of "physicians at chance", only inverted: our reference shows how much of the score needs no memory. Then one sentence on why: which question types the reader guesses. Keep this all in one paragraph so the number never stands alone.

2. **A floor / intermediate / ceiling ladder in a single sentence** (P10 + Table 3, p.7: chance 25% < options-only 46.5% < full 70.1%). For us: per system, give prior-only accuracy, accuracy on prior-congruent items and **counter-prior accuracy**, and state where the memory-poor systems fall between floor and ceiling. Name the manipulation as the subject ("When the stored fact contradicts the prior, …") rather than leading with a number.

3. **A cross-benchmark scatter that ties the artificial measure to the leaderboard people use** (Fig. 3, p.7). For us: plot the 12 systems' standard benchmark score against counter-prior accuracy, or against abstention rate, with a fit. One sentence then says what the leaderboard ranks. Do better than they do: put the slope or correlation and its CI **in the caption**, and let the caption's first sentence state the finding.

4. **Titled verbatim boxes as mechanism evidence** (4.3.3–4.3.5, p.7–8). For us: one minimal-pair box with the same stored memory, a congruent vs an incongruent question and the agent's two answers. That shows in one glance that the prior enters at answer time, not at storage. A second box could show an abstention vs a prior-guess on a memory-poor system. Title each box with the mechanism it shows.

5. **Mechanism-named subheadings, pushed further into claim headings** (4.3.3–4.3.5). They label behaviours ("Test-Taking Strategies"). We should state claims, for example "Score gaps among memory-poor systems are abstention gaps" and "The prior enters at answer time, not at storage". This also cures the "lists numbers" impression, because each subsection then has to deliver one claim.

6. **Place each control next to what it calibrates, not in its own section** (p.6–7: physicians in sentence 2 of the headline paragraph; chance in the same sentence as answers-only; the length rule-out as the last sentence of the ablation paragraph). For us: put the judge-agreement check, the no-memory baseline and any abstention-scoring variant right beside the result they protect. Do **not** copy their 0.7-column "Dataset" validation block in front of the headline; compress it into one paragraph or move it to the appendix.

7. **A human or known-phenomenon analogy for the mechanism** (P14, p.8: the model's heuristics resemble human test-wiseness). For us: one sentence that links answer-time prior override to a well-documented phenomenon. Use only a citation already verified in the idea doc's related-work table.

8. **A Discussion in which each subsection restates one result in words, then widens to a recommendation** (5.1–5.4, p.8–9). For us: "Recommendations for memory benchmarks" with 2–3 concrete practices (report counter-prior accuracy; score abstention separately; include minimal pairs). **Tie each practice explicitly to the result that motivates it**, which the exemplar fails to do.

**Things not to copy.** These are the same habits our PI criticises:
- topical headings
- many "…, indicating/suggesting …" trailing clauses (9 in 49 sentences)
- an "Additionally" add-on result inside an unrelated paragraph (P6)
- a fine-tuning claim that its own significance table (Table 7) does not support
- a replication left in an unreferenced appendix table (Table 6)
- a silent exhibit-only null (AO+CoT)
- R² to 4 decimals
- "significantly above chance" with no test shown
- a Results section that ends on a quote box with no summary sentence
