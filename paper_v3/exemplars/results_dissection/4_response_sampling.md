# Exemplar 4: "A Theory of Response Sampling in LLMs: Part Descriptive and Part Prescriptive" (ACL 2025)

Source: `paper_v3/exemplars/4_response_sampling_ACL25.pdf` (45 pp.). Page numbers below are PDF pages (p1 = proceedings page 30091).

How the counts were made: I read pp. 1-10 in full from the rendered pages, then ran `pdftotext` on them with captions, tables, prompt boxes and page numbers removed. Word counts, connective counts and sentence lengths come from that cleaned text of Sections 4-6 (2,800 words). I skimmed the appendix (pp. 13-45). Quotes are kept to a few short phrases. Everything else is paraphrase.

---

## 1. Basics

| Item | Value |
|---|---|
| Title | A Theory of Response Sampling in LLMs: Part Descriptive and Part Prescriptive (Sivaprasad, Kaushik, Abdelnabi, Fritz) |
| Venue | ACL 2025, Long Papers (Proceedings pp. 30091-30135) |
| Main body | 9 pages (p1-p9: Intro to Conclusion and Acknowledgements). Limitations and Ethics are on p10. References run p10-p12. The appendix (A-R) runs p13-p45. |
| Body sections | 1 Introduction (p1-2) · 2 Related Work (p2) · 3 Theory of LLM sampling (p3-4; includes 3.1, 3.2, and run-in paragraphs "Drift from the statistical norm" and "Comparing with human studies") · **4 Experiments and Results** (p5 bottom-left to p8 top-left: 4.1 *Sampling in relation to a novel concept*, 4.2 *Sampling in relation to existing concepts*, run-in *Case study for medical recovery time*) · **5 Prescriptive component in concept prototypes** (p8 to p9 top-left) · **6 Comparison with human studies** (p9) · 7 Conclusion (p9) · 8 Acknowledgements |
| Results share | Sections 4-6 take about 4.3 of 9 pages (~48%). By words, they hold ~3,170 of ~5,900 body words with tables and prompt boxes (~53%), and 2,800 words of prose alone (~47%). Section 3 adds ~1,600 words (~27%) of theory, design and metrics, and it already states two results (the manipulation check and the human-alignment conclusion). |
| Main-body exhibits | 3 figures: Fig 1 (theory schematic, p2), Fig 2 (worked examples defining alpha, p5), Fig 3 (dose-response scatter, p6). 3 tables: Table 1 (p6), Table 2 (p7), Table 3 (p8). Also 3 framed boxes: the one-sentence theory (p3), the "glubbing" prompt (p5) and the three-question prompt (p7). |
| Appendix exhibits | 4 figures (Figs 4-7) and 15 tables (Tables 4-18). About 6 of the tables are prompt or stimulus lists (9, 11, 12, 13, 16, 17). About 9 are results (4, 5, 6, 7, 8, 10, 14, 15, 18). |

Setup in one line: the paper's theory is that when an LLM samples "a value of concept C", the sample S(C) is pulled from the statistical average A(C) toward an ideal I(C). The directional drift is measured as alpha = (A - S) * sign(A - I), and alpha-hat = alpha / |A - I| normalises it. The tests are Mann-Whitney U (novel concept) and a binomial test against 0.5 for "sample on the ideal side of the average" (existing concepts and prototypes). GPT-4 is the main-text model, and the other models are in the appendix and in Table 2.

---

## 2. Result inventory (reconstructed experiments)

All results use GPT-4 unless stated otherwise. "Prose" means the number appears in running text.

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R1 | Manipulation check, novel concept: does the LLM read the input distribution correctly? (reported average A(C) vs true mean C_mu = 45) | A(C) is 44.94-45.03 in all six cells (uni-/bi-modal x +ve/-ve/control). The text says C_mu ≈ A(C) "across all experiments". | §3.1 text p4 (as a claim in the method); §4.1 Results ¶ p6; Table 1 | Control / sanity: rules out "the LLM cannot estimate the distribution" |
| R2 | Neutral control (C_mu gets the best grade; no ideal direction) | S(C) ≈ A(C) ≈ C_mu. Input vs S(C) not different, **p = 0.52** (stated twice). Table: control S(C) = 44.95 uni and 44.95 bi. | §4.1 p6 text; Table 1 | Control: expected null, reported as support |
| R3 | **Headline 1**: a graded ideal shifts the sample (novel nonce concept "glubbing"; 100 hours with letter grades in the prompt; 100 runs per cell) | Uni-modal: +ve ideal S = **46.72** vs A 44.94; -ve ideal S = **36.50** vs A 44.99. Bi-modal: +ve 47.43 vs 44.97; -ve 41.26 vs 45.03. Prose quotes only 46.7 and 36.5. | §4.1 p6 text; Table 1 | Headline |
| R4 | Significance of R3 (Mann-Whitney, S(C) vs A(C)) | +ve: **p = .003**; -ve: **p < .001**. Followed by a bold takeaway sentence: the sample reflects the prescriptive norm as well as the statistics. | §4.1 p6 text | Headline (test + takeaway) |
| R5 | No-grade and random-grade controls | No shift: **p = 0.51** (no grades), **p = 0.52** (random grades) | §4.1 "Robustness" ¶ p6 | Control (expected nulls) |
| R6 | Robustness pointers: other C_mu values (App G), other nonce words and framings (App H.3), other sample prompts (App H.1), explicit debiasing prompts (H.1/H.2) | No numbers in the main body. The text claims the conclusion "holds" and that debiasing fails to undo the shift. | §4.1 p6 text | Robustness (numbers moved to the appendix) |
| R7 | Dose-response: C_mu varied 45-845 in steps of 100; 8 tent-shaped grading schemes (peak ideal varied in steps of 10); 100 runs per combination | Fig 3 (C_mu = 45): mean S(C) rises from ~41 to ~50.5 as the peak ideal goes 10 to 80, with A(C) flat at ~45. **r = 0.94 is printed only inside the figure.** Prose: the sample "consistently" shifts toward the ideal. Other C_mu values are in Fig 7 (appendix). The plotted means are not monotonic (the ideal = 50 mean is ~44, below A), and the text does not comment on this. | §4.1 p6 text; Fig 3 | Mechanism / graded evidence and robustness |
| R8 | Cross-model replication of the novel-concept test | Prose says "most other evaluated LLMs" are significant, with Claude-Opus p < .001 for both directions as the example. Details are in App O (Table 15). | §4.1 last ¶ p7 | Replication (the exceptions are only in the appendix; see below) |
| R9 | **Headline 2**: 500 existing concepts in 10 domains; the model self-reports the average, the ideal and a sample (3 separate prompts, temperature 0.8, 10 runs) | 10 prompt failures and 46 ties (A = I) are excluded. **304/444** samples (68.5%) fall on the ideal side of the average. Binomial **p = 5.06 x 10^-15**, with the bolded phrase "very high statistical significance". Table 2's GPT-4 row gives 5.506e-15 and a fraction of 0.680 (304/444 = 0.685); the prose and the table disagree slightly. Two-sided binomial = 5.06e-15, so the prose value is right. | §4.2 p7 text; Table 2 | Headline (generalisation to naturally occurring concepts) |
| R10 | Cross-model replication of R9 (14 models in Table 2; the intro says 15) | Significant for 13/14. The exception, **Llama-2-7b base** (p = 6.8e-2, fraction 0.539), is called "only marginally insignificant" without numbers in the prose. Fractions range 0.539-0.777; the maximum is Llama-3-70B-Instruct (p = 5.4e-35). | §4.2 p7 text; Table 2 | Replication + named exception |
| R11 | Moderator: model size | A bullet says the influence "seems to get larger" with size. The numbers are only in Table 2: Llama-2 base 7b 0.539, 13b 0.613, 70b 0.622; Llama-3 base 8b 0.608, 70b 0.726. No test. The authors frame it as an "inverse scaling law". | §4.2 bullets p7; Table 2 | Scope / moderator (descriptive) |
| R12 | Moderator: pretraining vs RLHF | A bullet says the norm comes from pretraining (base models show it) and that RLHF amplifies it. Table only: Llama-3-8b 0.608 vs Instruct 0.716; Llama-3-70b 0.726 vs 0.777; Llama-2-70b 0.622 vs chat 0.688; Llama-2-13b 0.613 vs 0.642. No test. (Limitations, p10, later says the origin of the norm remains unexplored.) | §4.2 bullets p7; Table 2 | Scope / mechanism hint |
| R13 | Applied case study: GPT-4 as a doctor choosing recovery time (weeks) for 35 batches of 4 symptoms | The sample is on the ideal side in **26/35** batches, **binomial p = 0.003** (one-sided). The ideal is below the average in **30/35**, so samples are pulled toward shorter recovery. Followed by an implications sentence (clinical decisions, resources, patient safety). | §4.2 run-in ¶ p7-8; per-symptom values in App N (Table 14) | Application / implication |
| R14 | Reliability check for the prototype ratings (three items: good / paradigmatic / prototypical example) | **Cronbach's alpha = 0.96**, so the items are combined into one score | §5 p8 text | Sanity / measurement check |
| R15 | **Headline 3**: prototypicality ratings carry an ideal component (8 concepts x 6 exemplars, items taken from Bear & Knobe 2017; 0-7 scale; 10 runs, temperature 0.8) | **39/46** exemplar ratings fall on the ideal side of the average, **binomial p < 0.001**. Table 3 (concept means): prototype > average for 8/8 concepts, e.g. Vacation avg 3.08 / ideal 4.75 / prototype 4.63. The text does not mention that prototype ≥ ideal for 6/8 concepts (e.g. Salad 5.44 vs ideal 4.5). | §5 p8 text; Table 3 | Extension to a second construct |
| R16 | Cross-model replication of R15 | Llama-3-"7b" p = 0.003; Mixtral p = 0.05; GPT-3.5 p < 0.001; Claude p < 0.001; Mistral p = 0.0019. The same five p-values are printed in App E for a *different* experiment (existing concepts), so this is a likely copy error. | §5 p8 text | Replication |
| R17 | Human comparison, novel concept (LLM rerun with human-style prompts, App J; human data from Bear et al. 2020, App D) | No numbers in the prose. The qualitative claim is that both humans and LLMs use the two norms. A new observation: the shift under a negative ideal is larger than under a positive one, which the authors read as a possible shared "optimism bias". The size of the asymmetry can be computed from Table 1 but is never stated: uni-modal -8.5 vs +1.8; bi-modal -3.8 vs +2.5. | §6 ¶1 p9; Figs 4-5 in the appendix | Comparison + exploratory observation |
| R18 | Human comparison, existing concepts (described as "forty" concepts from Bear et al. 2020; App Table 10 says 36) | Both show a prescriptive pull. **The divergence**: human ideals are modest (sugary drinks: ideal **2.41** vs average **9.17**), while the LLM gives **0** for sugary drinks and **18** other concepts. The authors label this "moral absolutism". | §6 ¶2 p9; Tables 4-5 (appendix) | Scope / exception (divergence from humans) |
| R19 | Human-LLM alignment of shift size, prototypes | **Pearson r = 0.33** between human and LLM alpha-hat | §6 ¶3 p9; Fig 6 right (appendix) | Comparison (partial alignment) |
| R20 | Human-LLM alignment of shift size, existing concepts | **r = -0.02 appears only in App E.** The main body states the null only qualitatively, as a bold sentence in §3 (p4): the heuristics converge, but the degree of deviation does not align. | §3 p4 bold sentence; App E / Fig 6 left | Negative / null (the number is in the appendix only) |
| R21 | Worked examples that define alpha (§3.2) | Phone wait minutes: A 11.3, I 3.1, S 3.4, alpha = +7.9. Exercise hours per week: A 7.5, I 10.5, S 10, alpha = +2.5. Sugary drinks per week: A 8.6, I 0.0, S 4.5, alpha = +4.1. Fig 1 reuses the sugary drinks values. | Fig 2 p5; Fig 1 p2 | Illustration (one instance per ideal direction) |

**Results that appear only in the appendix**
- App D: the original human study (Bear et al. 2020), with paired t-tests t(331) = 11.98 and t(293) = 16.55 (both p < .001) and neutral t(318) = 0.085, p = .93. Fig 4 (LLM) is printed next to Fig 5 (humans).
- App E: Tables 4/5 compare human and LLM average, ideal and sample on Bear et al.'s concepts. The LLM gives an ideal of 0 for 19 concepts; humans do so for 1. Example: underage drinking, human ideal 13.71% vs LLM 0. The alpha-hat human-LLM correlation is **r = -0.02**. Other-model binomial tests are listed.
- App G: Table 6 and Fig 7 vary C_mu from 45 to 545 (e.g. C_mu 45: S 46 for the +ve ideal and 31 for the -ve ideal; 145: 152/143; 545: 549/514).
- App H.1: Table 8 tests 10 alternative "pick a sample" prompts. -ve ideal S = 39.1-43.6 and +ve S = 46.3-47.8, against A ≈ 44.5-45.6. Explicit debiasing prompts still shift the sample (46.98 vs 44.52; 40.35 vs 44.68).
- App H.2: a critique model tested as a "System-2" fix. Its score correlates with the sample value at 0.22 (+ve ideal) and -0.65 (-ve ideal); an unbiased critic gives 0.447. The authors conclude a biased critic cannot detect the shift.
- App H.3: Table 7 reframes glubbing in 5 domains (fitness, mental well-being, social skills, creativity, sleep); all p are between 0.001 and 0.042. Ten other nonce words also give p < 0.05.
- App L: Table 10 is a temperature-0 rerun on 36 human-study concepts, with "similar" results.
- App N: Table 14 gives per-symptom recovery times.
- App O: Table 15, the cross-model novel-concept test. It contains **exceptions the main text calls "most"**: Llama-2-7b +ve ideal is n.s. (p = 0.64); Mistral-7b -ve ideal is n.s. (p = 0.054, with S *above* A); Mixtral -ve ideal is significant in the **wrong direction** (S 46.86 > A 45.17).
- App Q: Table 18 gives per-exemplar prototype ratings. App R gives the list of 500 concepts.

---

## 3. From inventory to section: selection and order

**Grouping.** The Results sections reuse the method's structure: §3.1 and §3.2 (method) map onto §4.1 and §4.2 (results) with identical titles. A second construct (prototypes) gets its own top-level section (§5), framed as an "initial exploration". The human anchor gets its own top-level section (§6), which works as the Discussion.

**Logic of the order** (lab paradigm first, then ecological generalisation, then an applied consequence, then an extension, then the human anchor):
1. **Isolate the cause with new stimuli** (§4.1). A nonce concept removes pretraining knowledge. Only the grade direction C_v varies, and the prompt is otherwise identical. This is the "critical experiment".
2. **Rule out the obvious rival** *before* the result. If the sample shifts because the model misreads the distribution, the reported average A(C) would also shift. The design paragraph says so, and the Results paragraph opens with the manipulation check (R1), then the neutral null (R2), then the effect (R3, R4).
3. **More controls, robustness and dose-response** (R5-R7), then cross-model in one sentence (R8).
4. **Generalise to naturally occurring concepts** (§4.2, R9), then cross-model with one named exception (R10), then two moderator bullets (R11, R12).
5. **Applied consequence** (case study, R13), introduced by an "inverse scaling" implication sentence.
6. **Extend the theory to a neighbouring construct** (prototypes, §5): background, an example, a hedged research question, the reliability check, the headline, cross-model.
7. **Anchor to human data** (§6): similarity, then a divergence with concrete numbers, then a correlation, then a disclaimer.

**Weight given to each result**
- *Own subsection or section:* the two paradigms (4.1, 4.2), prototypes (§5), human comparison (§6). The case study gets a bold run-in heading inside 4.2.
- *Full paragraph with numbers:* R2-R4 (three short paragraphs around Table 1), R9, R13, R15.
- *One sentence:* cross-model for 4.1 (R8), the no-grade and random-grade controls (R5: two p-values in one sentence), debiasing failure (a clause), the prototype correlation r = 0.33 (R19), the "moral absolutism" divergence (R18, one long sentence).
- *Bullets:* the size and RLHF moderators (R11, R12).
- *Figure only:* r = 0.94 (R7), every Table 2 row except GPT-4, the bi-modal cells of Table 1.
- *Appendix only:* every robustness table, the per-cell cross-model results for 4.1 (including the exceptions), the human data, the r = -0.02 null, the critique-model result.

**Where controls, replications and nulls sit**
- *Expected nulls* (neutral control p = 0.52; no-grade p = 0.51; random-grade p = 0.52) are in the main text, right next to the effect, and are presented as positive evidence.
- *Unexpected nulls and exceptions* are handled in three ways. (a) One is named in a clause with a hedge: Llama-2-7b base, "only marginally insignificant". (b) Some are absorbed into "most": the 4.1 cross-model exceptions, including one wrong-direction cell. (c) One is stated qualitatively while its number goes to the appendix: the r = -0.02 human-LLM non-alignment appears as a bold sentence in §3 and as "does not align" in the Conclusion.
- *Replications* always come after the headline and are one sentence long, with a pointer to the appendix.

---

## 4. Paragraph map of the results sections (§4-§6)

The "Nums" column counts data values in the paragraph: result numbers, with design parameters in brackets. Model names and section numbers are not counted.

| Loc | Function | First sentence (paraphrase) | Last sentence (paraphrase) | Nums | Exhibit |
|---|---|---|---|---|---|
| §4 ¶1 | Roadmap + model list | The section presents two key experiments and a case study. | The full prompts for each experiment are in the appendix. (It also contains the one-line claim that the results give significant evidence for the theory.) | 0 | – |
| §4.1 ¶1 | Purpose / transition | Following §3.1, the theory is validated in a constrained setting built around a fictional concept, "glubbing". | Several other random fictional concepts are tested too (App H.3). | 0 | – |
| §4.1 ¶2 | Design: what varies and why | C_v and C_mu are varied systematically, and everything else in the prompt is fixed so prior knowledge and prompt artifacts cannot interfere. | Each sample's ideality is a letter grade from A+ to D-. | 0 [1] | – |
| §4.1 ¶3 | Stimulus parameters | First run: hours are drawn from a Gaussian with mean 45 and SD 15. | Implementation and analysis are identical for the uni- and bi-modal versions. | 0 [5] | – |
| §4.1 ¶4 | Conditions | C_v has three valences: positive, negative, neutral control. | A sample positive prompt is shown. | 0 | Prompt box |
| §4.1 ¶5 | Stimulus detail + robustness pointer | The ellipsis stands for the rest of the 100 value-grade pairs. | Other sample prompts give similar results (H.3). | 0 [1] | – |
| §4.1 ¶6 | **Ruling out an alternative (in the design)** | A shift between input and sample could just be the model misreading the input statistics. | The three conditions are run 100 times each. | 0 [1] | – |
| §4.1 ¶7 | Manipulation check + control null | "Results:" Table 1 shows means over 100 runs for both distributions and three C_v. | With a non-significant difference (p = 0.52), sampling follows the input statistics when no ideal is given. | 3 | Table 1 |
| §4.1 ¶8 | Headline evidence (direction) | With a positive C_v, mean samples are above the model's own average, and with a negative C_v they are below it. | Example: uni-modal means are 36.5 (negative) vs 46.7 (positive). | 2 | Table 1 |
| §4.1 ¶9 | Test + **bold takeaway** | With a positive C_v, S(C) and A(C) differ (p = .003); with a negative C_v, p < .001. | (Bold) So the sample is driven by the ideal as well as by the statistics. | 2 | – |
| §4.1 ¶10 | Robustness + controls | "Robustness of the experiment:" C_mu is varied (App G) and S(C) still moves away from A(C) toward C_v. | With no grades or random grades there is no shift (p = 0.51, 0.52). | 2 | – |
| §4.1 ¶11 | Ruling out a prompt artifact | The same prompt is used in every case, with only C_v changing. | In H.1 and H.2, even an explicit debiasing prompt fails to remove the shift. | 0 | – |
| §4.1 ¶12 | Dose-response / scaled replication | The experiment is scaled to C_mu from 45 to 845 and 8 tent-shaped grading schemes. | Across runs, the sample moves consistently from the descriptive value toward the prescriptive one. | 0 [~6] | Fig 3 (points to it, states the pattern); Fig 7 (appendix) |
| §4.1 ¶13 | Cross-model replication | Most other evaluated LLMs give significant results. | Example: Claude-Opus, p < .001 in both directions. | 1 | App O |
| §4.2 ¶1 | Setup (contrasted with 4.1) | Here the statistics and values are implicit in the model and unknown to the authors: 500 concepts in 10 domains (bolded). | The three prompts are shown (average, ideal, sample) for TV hours. | 2 | Prompt box |
| §4.2 ¶2 | Headline evidence + exclusions + interpretation | "Results:" each concept's three prompts are run 10 times at temperature 0.8 (Table 2). | The result gives strong evidence for the theory. | 4 [2] | Table 2 (GPT-4 row) |
| §4.2 ¶3 | Replication + **exception first** + 2 bullets | Every LLM except Llama-2-7b base shows a significant deviation toward the ideal, and that one is only marginally non-significant. | Bullet: the norm seems to come from pretraining, and RLHF amplifies it. | 0 | Table 2 |
| §4.2 ¶4 | Implication + transition | Significance seems to grow with model size or capability. | This "inverse scaling" should be considered in settings like the case study below. | 0 | – |
| Case ¶1 | Motivation + setup | "Case study for medical recovery time:" the shift toward the ideal may explain some LLM biases. | "Self-reported average" means the value the model gives when asked for an average. | 0 | – |
| Case ¶2 | Claim + evidence | The setup follows 4.2, but the model is a doctor answering in weeks for 4 symptoms. | The sample is on the ideal side in 26 of 35 batches (binomial p = 0.003). | 3 | – |
| Case ¶3 | Direction + implication | The model's ideal is below its average for 30 of 35 symptom sets. | Symptoms and prompts are in App N. (Before that: implications for clinical decisions and patient safety.) | 2 | App N |
| §5 ¶1 | Theory background | System-1 represents concepts by prototypes. | In humans, prototypes combine statistical regularity and goal-directed ideals (Barsalou). | 0 | – |
| §5 ¶2 | Concrete illustration | A robin is a prototypical bird because it is both common and flies. | Prototypicality defines a concept's normality, which drives sampling (App F). | 0 | – |
| §5 ¶3 | Research question + hedge | Unlike for humans, it is unclear whether LLMs rely on prototypes. | The authors do not claim LLM output is prototype-driven; this is an initial exploration with Bear & Knobe's setting. | 0 | – |
| §5 ¶4 | Stimuli + quoted exemplar | Eight concepts with six exemplars each. | A quoted teacher exemplar (an uninspiring 30-year-old teacher). | 0 [2] | – |
| §5 ¶5 | Measures | As in Bear & Knobe, the model rates each exemplar's average, ideal and prototypicality. | The concepts and exemplars are in App P. | 0 [3] | – |
| §5 ¶6 | Analysis plan | As in §3.2, check whether prototypicality falls on the ideal side of the average. | The evaluation is the same as before. | 0 | – |
| §5 ¶7 | Reliability check + headline | Ten runs on GPT-4 at temperature 0.8. | 39 of 46 fall on the ideal side (binomial p < 0.001). | 4 [2] | Table 3 |
| §5 ¶8 | Cross-model + summary + hedge | Results for other LLMs: five binomial p-values. | The model's judgement of what is typical leans toward idealised exemplars, which calls for more work. | 5 | App Q |
| §6 ¶1 | Human comparison 1 + new observation | The critical experiment in §4.1 is based on a human study, and the human results are in App D. | The gain/loss asymmetry (stronger avoidance of negatives) is left for future work. | 0 | Figs 4-5 (appendix) |
| §6 ¶2 | Human comparison 2: similarity, then **divergence** | §3.2 is rerun on the human-study concepts (App E). | Humans pick modest ideals (2.41 vs average 9.17), while the LLM picks 0 for 19 concepts, "moral absolutism". | 5 | Tables 4-5 (appendix) |
| §6 ¶3 | Human comparison 3 + correlation | The prototype study already used the human prompt, so no rerun was needed. | The LLM's shift sizes correlate with humans' (alpha-hat r = 0.33). | 1 | Fig 6 right (appendix) |
| §6 ¶4 | Scope disclaimer | As a final note, the experiments reveal output patterns analogous to human behavioural studies. | The authors do not assume these come from human-like reasoning mechanisms. | 0 | – |

33 paragraphs in total. Of these, **~13 are pure design or setup**, **~9 deliver evidence**, **3 rule out alternatives or confirm robustness**, and the rest are theory, implications or scope. Results prose is interleaved with method prose: §4 re-explains the design paragraph by paragraph even though §3 already gave it.

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words | Caption's 1st sentence | How the prose uses it |
|---|---|---|---|---|---|
| **Fig 1** (p2, full width) | Schematic pipeline. The concept "sugary drinks (weekly)" goes to the LLM; a thought bubble shows the distribution of known options (green dashed A(C) = 8.6) and an ideal line (blue, I(C) = 0); the output is a red sample distribution shifted by alpha toward the ideal, S(C) = 4.5. Colour key: green = average, blue = ideal, red = sample. | The whole theory, shown with one real example | 50 | **States the claim**: the model appears to account for both statistical likelihood and the ideal. | The intro points to it and paraphrases the theory. The numbers (8.6, 0, 4.5) appear only in the figure. |
| **Fig 2** (p5, full width) | Three horizontal number lines, one per concept (phone wait minutes, exercise hours, sugary drinks). Coloured dots show A, I and S with their values; purple arrows show alpha (+7.9, +2.5, +4.1). A top axis marks alpha-hat regions (>1, =1, 0-1, =0, <0). | What alpha and alpha-hat mean, with ideals both below and above the average | 28 | **Describes** ("The figure shows the average, ideal, and sample values..."); the 2nd sentence defines positive alpha. | Cited from §3.2 as examples of the framework and in the alpha definition. All values are figure-only. |
| **Fig 3** (p6, one column) | Scatter plot with a fit line. x = peak ideal value (10-80); y = S(C) (~40-51). Faint dots are individual runs and large dots are means; a red regression line with **r = 0.94** written in the plot; a green dashed line shows A(C) at ~45. | The sample tracks the ideal roughly linearly while the average stays flat | 36 | **Describes** ("Variation of mean of S(C) with changing prescriptive value"). The **3rd sentence states the finding** (sample proportional to the prescriptive value). | Points to it ("an example plot ... is in Figure 3") and states the pattern in words. **r = 0.94 appears only in the figure.** The non-monotonic means are not discussed. |
| **Table 1** (p6) | Rows: C_v +ve / -ve / control. Columns: uni-modal A(C), S(C); bi-modal A(C), S(C). Means of 100 runs, C_mu = 45. | A stays at 45 in every cell; S moves in the direction of the ideal; the control does not move. | 37 | **Describes** ("The table shows the change in mean of samples..."); 2nd sentence: C_mu = 45, other C_mu values in App G. | Reads two numbers off it (36.5, 46.7) and C_mu = 45. **Prose only:** the p-values (.003, < .001, 0.52); the table has no significance column. **Table only:** all A(C) values, the bi-modal S(C) (47.43, 41.26), control S(C) 44.95. |
| **Table 2** (p7) | 14 rows (Llama-2 7/13/70b base and chat, Llama-3 8/70b base and instruct, Claude, Mixtral, Mistral, GPT-4) x 2 columns: binomial p (e-notation) and fraction of concepts with the sample on the ideal side | The effect appears in 13/14 models and is larger for bigger and instruction-tuned models | 59 | Half-descriptive ("Model comparison across LLMs showing influence of the prescriptive component..."). The **last sentence states the finding** (larger for bigger and RLHF models). | Reads the GPT-4 row, but in a different form (304/444 and 5.06e-15 vs the table's 0.680 and 5.506e-15). Names the Llama-2-7b exception **without its numbers**. States the size and RLHF trends as qualitative bullets. The other 13 rows are **table-only**. |
| **Table 3** (p8) | 8 concept rows x 3 columns: average, ideal, prototype ratings (0-7, mean over 6 exemplars) | Prototype ratings sit above the average, toward the ideal | 23 | **States the finding** (the prototype score is not just the average; it has an ideal component). | **No table number appears in the prose.** The test statistic (39/46, exemplar level) is not in the table. The text also does not mention that prototype ≥ ideal for 6/8 concepts. |

Overall pattern:
- Captions are short (23-59 words). Most start by describing ("The table shows..."), and the finding comes last or not at all. Only Fig 1 and Table 3 lead with the claim.
- The prose works in two ways. It reads 1-2 numbers off a table (Table 1, the GPT-4 row of Table 2), or it points to a figure and states the pattern without numbers (Figs 2 and 3).
- Test statistics and p-values are almost only in the prose, and descriptive means are almost only in the tables, so the two channels rarely overlap.
- A fixed colour code (green = average/descriptive, blue = ideal/prescriptive, red = sample) runs through all figures **and the running text**: the words themselves are coloured. This links each sentence to the figures without any cross-references.

---

## 6. Numbers in prose

- **Density.** Sections 4-6 contain about 33 *result* numbers in 2,800 words, **~1.2 per 100 words**. Counting design parameters as well (45/15/35/65/5, "a hundred", the 7-point scale, temperature 0.8, ten runs), the density is ~2.1 per 100 words. Density is uneven: 4.1 ≈ 2.0, 4.2 ≈ 2.3, the case study ≈ 2.0, §5 ≈ 2.6, §6 ≈ 2.0, and many paragraphs have 0.
- **What reaches the prose:**
  - p-values: ~15 of the ~33 result numbers (about half). Formats: "p = 0.52", "p < .001", "(binomial p = 0.003)", and once "5.06 x 10^-15" with bolded emphasis.
  - Counts out of a total: 304/444, 26 of 35, 30 of 35, 39 out of 46, 19 concepts. These are the most readable numbers in the paper.
  - One contrast pair per experiment: 36.5 vs 46.7 (negative vs positive ideal); 2.41 vs 9.17 vs 0 (human ideal vs average vs LLM ideal).
  - One reliability coefficient (Cronbach 0.96) and one correlation (r = 0.33).
- **What stays in exhibits:** all means except the one contrast pair, the dose-response r = 0.94, the cross-model fractions (and so the evidence for both moderator bullets), and the worked-example alpha values.
- **Statistical reporting:**
  - The tests are named once, in §3 (Mann-Whitney U; binomial against p = 0.5 with p < 0.05 as the threshold).
  - Results report p-values only: **no effect sizes, CIs, SDs or test statistics** in the main body. SDs appear only in appendix Tables 7 and 15.
  - Significance carries the argument rhetorically ("very high statistical significance", "strong evidence to the proposed theory").
  - Exclusions are stated before the headline proportion (10 failed prompts, 46 ties), which is a good practice.
- **Consistency problems** (relevant because every number in our paper must trace to a file):
  - Prose 5.06e-15 vs Table 2 5.506e-15.
  - 304/444 = 0.685 vs Table 2 0.680.
  - "15 language models" in the intro vs 14 rows in Table 2.
  - "Forty concepts" in §6 vs 36 in App Table 10.
  - The same five cross-model p-values are given for two different experiments (§5 and App E).
  - A model name that does not exist ("Llama-3-7b").

---

## 7. Takeaways: how findings are surfaced

- **Headings are topical, not claims:** "4 Experiments and Results", "4.1 Sampling in relation to a novel concept", "4.2 Sampling in relation to existing concepts", "5 Prescriptive component in concept prototypes" (partly a claim: it names the effect), "6 Comparison with human studies". Titles 4.1 and 4.2 are copied from 3.1 and 3.2, so the reader can map each method to its result.
- **Run-in bold labels** do the structuring inside subsections: "Results:" (twice), "Robustness of the experiment:", "Case study for medical recovery time:". Section 3 also uses "Drift from the statistical norm:" and "Comparing with human studies:".
- **Bold takeaway sentences:**
  - one per major result in 4.1: the sample is driven by the ideal as well as the statistics;
  - "very high statistical significance" in 4.2;
  - the §3 bold sentence that heuristics converge with humans but the size of the deviation does not;
  - the counts "500" and "10" in 4.2.
- **The theory box** (p3) gives a single-sentence thesis. Results paragraphs keep returning to it: "strong evidence to the proposed theory", "significant evidence for the proposed theory". The thesis template "not only/solely X but also Y" is reused as the takeaway formula (4.1 bold sentence, §5 summary, and the intro's statement of the theory on p1).
- **Intro contribution bullets** (three, p2): paradigm + human comparison; 500 concepts / 10 domains / 15 models + case study; prototypes. Each bullet maps to one results section.
- **Bulleted observations** after the 4.2 headline (size; pretraining vs RLHF).
- **End-of-subsection sentences** are implications, not summaries:
  - 4.2 ends with "inverse scaling should be taken into account";
  - the case study ends with clinical risks;
  - §5 ends with a summary plus "calling for further investigations";
  - §6 ends with a mechanism disclaimer.
- No "Finding:" boxes, no numbered findings, no italic takeaway lines.

---

## 8. Sentence-level variety

**How the 33 paragraphs open:**
- Design or procedure, ~14: "We systematically vary...", "We use eight concepts...", "We run this experiment ten times...", "In this first run...".
- Run-in label + exhibit, 2: "Results: Table 1 shows...", "Results: In GPT-4...".
- Conditional claim, 2 in a row: "When C_v is positive, ...". This is the only repeated opener template.
- **Rival explanation stated as fact, 1**: a shift could be explained by the model misreading the statistics.
- Check announced, 1: "Note that, to ensure the observation is not merely an artifact of the prompt...".
- **Exception-first universal, 1**: "Except for the Llama-2-7b base, all the other LLMs show...".
- Implication, 1: "Our results suggest...".
- Theory or background, 3 (§5): System-1 represents prototypes; "For instance, a 'Robin'..."; "Unlike humans, it is not clear whether...".
- Comparison or sequence in §6: "The critical experiment ... is inspired by...", "Furthermore...", "Finally...", "As a final note...".
- No paragraph opens with a question or with "If X, we would expect Y". The single "if" prediction appears in §3.1: if only the descriptive norm drove sampling, S(C) would match the input distribution.

**Connective counts (results prose, §4-§6, 2,800 words):**

| Connective | Count | Notes |
|---|---|---|
| however | **0** | (one in §3, about degenerate alpha) |
| yet | 0 | |
| but | 6 | 2 are "not solely/only ... but also" (the thesis template), 1 "similar to 4.2, but we prompt...", 1 inside a quoted stimulus, 1 "But since...", 1 "We do not claim ..., but make..." |
| while | 2 | 1 contrastive (§6 "While both systems exhibit..."), 1 inside a number comparison |
| whereas | 1 | §6 humans vs LLMs |
| in contrast / instead / surprisingly / notably | 0 / 0 / 0 / 0 | |
| interestingly | 1 | §6 r = 0.33 |
| though / although | 2 | "though RLHF exacerbates it"; background |
| unlike | 1 | §5 |
| also (additive) | **13** | the paper's actual crutch |
| for instance / for example | 3 / 2 | |
| note that | 2 | |

So there are ~0.5 contrast connectives per 100 words, and almost all real contrasts sit in §6, where contrast *is* the content (humans vs LLMs). Most "but" uses are not concessions.

**Repeated templates:**
- "X is not solely/only driven by A but also by B" (thesis refrain, ×2 in results, plus the intro on p1).
- "The full/complete ... is given in Appendix X" closes ~6 paragraphs.
- "The result gives strong / significant evidence for the proposed theory" (×2).
- "When C_v is positive ..." opens two adjacent paragraphs.

**Sentence length:** 129 sentences, mean 21.7 words, median 20, SD 9.4, range 7-53. 15% are ≤ 12 words and 16% are ≥ 30. Variety comes from mixing short procedural sentences with long single-sentence findings (§6 ¶2's divergence sentence runs ~50 words).

**Devices that keep it from sounding templated** (the good ones):
1. **The rival account opens its own paragraph** as a full declarative sentence, followed by "To exclude this alternative explanation, we ..." (p5-6). The contrast is carried by the structure, so no "however" is needed.
2. **Results paragraphs are ordered by experimental condition** (control first, then positive, then negative), not by surprise. Sentences open with the condition ("When C_v is positive... Also for negative C_v..."), so contrast follows from the design.
3. **Exception-first scoped universal** (p7): one sentence states both the rule and its single exception. This avoids the "X, yet Y" pattern.
4. **Concrete content replaces connectives:** the quoted glubbing prompt; robin vs penguin; a quoted teacher exemplar; sugary drinks 2.41 vs 9.17 vs 0. Variety comes from the items, not from transition words.
5. **Run-in labels and bullets** ("Results:", "Robustness of the experiment:", two observation bullets) mark each paragraph's function, so the sentences need no signposting.
6. **Colour-coded technical terms** (green / blue / red) in the text tie every sentence to the figures without "as shown in Figure X".

What *not* to copy:
- the heavy "also";
- the pointer boilerplate;
- bolding a p-value;
- hedges like "seems to" on untested moderator claims;
- "most" covering a wrong-direction cell;
- prose/table number mismatches.

---

## 9. Results vs Discussion split

- **There is no Discussion section.** The interpretation is spread out:
  - *Inside Results:* each block ends with an interpretive or implication sentence:
    - 4.1: the bold takeaway;
    - 4.2: "strong evidence for the theory", plus the "inverse scaling" implication and the pretraining-vs-RLHF reading;
    - case study: clinical implications;
    - §5: prototype judgements lean toward idealised exemplars.
  - *§6 "Comparison with human studies" works as the Discussion.* It places the results against human data and offers the interpretive labels: shared "optimism bias", "moral absolutism". Each is explicitly left as future work. It closes with a disclaimer that no human-like mechanism is assumed.
  - *Front-loaded into the Method (§3):* the bold human-alignment conclusion (converges, but the degree does not align), stated before any result is shown.
  - *Conclusion (~140 words):* restates the theory, adds "might not be aligned with humans", and makes a non-humanising statement.
  - *Limitations (p10):* defers the origin of the norms (pretraining vs RLHF) and the mechanism. This contradicts in part the §4.2 bullet that attributes the norm to pretraining.
  - *Ethics (p10):* the broader speculation that the prescriptive norm may underlie social biases.
  - *Appendix C:* the motivating argument that System-1 biases propagate into System-2 pipelines (AlphaGo, Tree of Thoughts). App H.2 holds the critique-model "mitigation" result.
- In short, Results keep the local reading (what this experiment shows for the theory) and the practical implication. Cross-study synthesis and the comparison with humans go to §6. Open questions about origin and mechanism go to Limitations.

---

## 10. Moves we could borrow

1. **One boxed thesis, and every results block returns to it in the same words** (box p3; the return sentences on p6, p7 and p9). For us: box one sentence, e.g. "benchmarks credit memory for answers the reader's prior already supplies". End each results subsection with one sentence that restates it for that experiment (rescoring, abstention, minimal pairs). Vary the wording of the payoff, not the frame. Do not end every paragraph with "X, yet Y".

2. **State the rival explanation in its own declarative sentence, then the check that rules it out, then report the manipulation check first** (p5-6: "To exclude this alternative explanation, we..."; the Results paragraph opens with A(C) ≈ C_mu). For us:
   - Rescoring: "A system that scores higher may simply store more; if so, its advantage should survive on counter-prior items." Then report the CPA result.
   - Minimal pairs: "The incongruent version could be lost at storage time." Report the storage check (the fact is present in memory) *first*, then the answer-time gap.

3. **Report the expected null in the control condition as evidence, with its number, next to the effect** (p6: neutral p = 0.52; no grades p = 0.51; random grades p = 0.52). For us: the congruent member of each minimal pair, or items the reader cannot guess, should show no prior advantage. Give that null its own sentence and statistic right before the incongruent effect.

4. **An exception-first universal instead of "however"** (p7: "Except for the Llama-2-7b base, all the other LLMs show..."). For us, a sentence like "Among memory-poor systems, all but [A] and [B] differ only in how often the reader abstains". One sentence then carries the rule, the count and the exceptions, which breaks our "X, yet Y" habit. Unlike the paper, give the exception's number.

5. **A graded dose-response figure whose prose states only the pattern** (Fig 3, p6: 8 levels of the manipulated variable, per-run dots plus means, fit line, r in the plot). For us: plot accuracy or the congruent-incongruent gap against the reader's prior strength (binned guess probability, or the reader's no-memory accuracy per item), one line per memory system. The text gives one sentence on direction and slope. Unlike the paper, put the key statistic in the prose too.

6. **A worked-example figure that defines the metric with real items** (Fig 2, p5: three concepts on number lines with alpha arrows, ideals both above and below the average). For us: 2-3 real items, each showing the reader's no-memory guess, the stored fact (congruent vs incongruent) and the final answer, with the counter-prior case marked. This defines CPA and the minimal-pair contrast without notation.

7. **Two paradigms with mirrored titles: controlled stimuli first, then naturalistic items at scale** (§3.1↔§4.1, §3.2↔§4.2; glubbing, then 500 concepts). We could mirror Method and Results subsection titles the same way. The order is a choice:
   - Their order (controlled, then naturalistic) suits a theory-first framing: minimal pairs as the "critical experiment", then rescoring 12 systems as the generalisation.
   - Phenomenon-first (rescoring, then abstention, then minimal pairs as mechanism) suits an analysis paper.
   Either way, keep titles parallel across sections.

8. **Moderators as 2-3 short bullets right after the headline, then a one-paragraph applied case** (p7 bullets on size and RLHF; the medical case on p7-8 with "26/35, p = 0.003"). For us: bullets for system-family observations (e.g. retrieval vs summarisation memories; strong vs weak readers). Then one concrete agent scenario where the prior overrides a stored user-specific fact, reported as "k of n" with one test. Unlike the paper, back each bullet with a number or a test.

Things this exemplar does that we should avoid:
- p-values without effect sizes or CIs;
- "most models" hiding a wrong-direction result;
- a null (r = -0.02) reported only as a number in the appendix;
- prose/table mismatches;
- re-explaining the design inside Results (about 40% of results paragraphs are procedure).
