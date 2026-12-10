# Exemplar 1: "Hidden in plain sight" (Fu, Bonnen, Guillory, Darrell; COLM 2025): how the Results section is built

Source: `paper_v3/exemplars/1_hidden_in_plain_sight_COLM25.pdf` (arXiv 2506.08008v1). Page numbers below are the paper's own (main body pp. 1–9). "Derived" marks numbers I computed from the paper's tables to check its prose; the paper does not report them.

---

## 1. Basics

- **Title**: *Hidden in plain sight: VLMs overlook their visual representations*.
- **Venue**: COLM 2025 (the file is the arXiv v1 preprint, 24 PDF pages).
- **Layout**:
  - Main body: pp. 1–9.
  - References: pp. 10–13.
  - Supplement: 11 pages, numbered 1–11.
  - There is no separate Conclusion or Limitations section.
- **Section order**:
  1. Introduction (pp. 1–2, ending in a numbered list of key findings).
  2. Evaluation Setup (pp. 3–4, about 1.3 pages; subsections 2.1–2.4 describe one task each).
  3. **Initial Observations** (pp. 4–5).
  4. **Analysis of VLM performance** (pp. 6–8).
  5. Related Work (pp. 8–9).
  6. Discussion (p. 9).
- **Results sections**:

  | Section | Title (verbatim) | Pages | Subsections |
  |---|---|---|---|
  | 3 | Initial Observations | p. 4 (lower half) to p. 5 | 3.1–3.4 |
  | 4 | Analysis of VLM performance | p. 6 to p. 8 (top third, ends with Table 2) | 4.1, 4.2, 4.3, 4.3.1 |

- **Share of the body**:
  - Sections 3–4 run about 3.7 of 9 pages (~40%).
  - The main results exhibits (Figs. 2–3, Table 1) sit earlier, on pp. 2–4. Counting them, results material is about half the body.
  - In words, the results prose is ~1,530 words in 13 paragraphs, about 27% of the ~5,600 words before the references.
- **Exhibits**:
  - Main body: 8 figures and 2 tables.
    - Fig. 1 is a teaser (schematic plus a mini plot).
    - Figs. 2–7 are data plots.
    - Fig. 8 shows qualitative attention maps.
    - Tables 1–2 are numeric.
  - Supplement: 9 figures (Figs. 9–17, all qualitative examples or attention maps), 1 numbered table (Table 3) and 1 unnumbered table listing model configurations.

---

## 2. Result inventory (main body)

Setup:
- Four frozen-encoder VLMs (Prismatic checkpoints with the same Vicuna LLM) differ only in the vision encoder: DINOv2, IN-1k, CLIP and SigLIP.
- Six "vision-centric" multiple-choice tasks:
  - Semantic Correspondence, Low-level Matching and Object Affordance have 4 options (chance 0.25).
  - Depth Estimation and Art Style have 2 options (chance 0.5).
  - 3D Object Awareness has 3–4 options (chance ~0.33).
- "Visual" is a direct readout of the encoder (cosine similarity, a DPT depth head, or Gram matrices).
- "VLM" is the multiple-choice VQA answer.
- "Blind" is the VLM given a blank image.

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R1 | Encoder readout vs chance | Prose says the readout is "well above chance on all tasks" and gives one example: DINOv2 depth = 88.7%. Visual accuracies in Table 1 range from 0.248 (SigLIP, Affordance) to 0.887 (DINOv2, Depth). *Note*: SigLIP at 0.248 and CLIP at 0.295 on 4-way Affordance are at or near chance, so "all tasks" overstates. | Text §3.1 p. 4; Table 1 p. 4; Fig. 2 p. 2 | Control / premise (the ceiling) |
| R2 | Ranking of encoders under the readout | DINOv2 is best on every task except Art Style, where CLIP is best (0.761 vs DINOv2 0.675). Vision-only pretraining beats vision-language pretraining on spatial tasks, which replicates prior work. | Text §3.1 p. 4; Table 1 (bold = best Visual) | Sanity check (agrees with the literature) |
| R3 | **Headline: visual readout → VLM answer** | VLM is lower than Visual in all 24 encoder×task cells, "often" falling to chance. Largest mean drop: Low-level Matching, 45.5%. Smallest: Depth, 21.7%. *Derived*: both numbers reproduce exactly as the mean absolute drop over the 4 encoders (45.45 and 21.75 pp), yet the paper never defines them, and they appear in no exhibit. By the same measure Semantic Correspondence (15.2 pp) and Object Affordance (17.1 pp) drop less than Depth, so "depth drops the least" does not hold as stated. Largest single drop: DINOv2 Low-level, 0.819 → 0.170. | Text §3.2 ¶1 p. 5; Fig. 2 p. 2; Table 1 p. 4 | Headline |
| R4 | Replication on off-the-shelf VLMs whose encoders were co-trained (InternVL, Phi-3-V, QwenVL) | Same drop. Read from the figure: Phi-3-V Depth ~0.88 → ~0.75; QwenVL Art Style ~0.68 → ~0.47; QwenVL Low-level ~0.70 → ~0.38. No numbers in the prose. | Text §3.2 ¶2 p. 5; Fig. 3 p. 3 | Robustness / replication |
| R5 | Exception within R4: InternVL | Where InternVL's own readout is near chance (from the figure, Art Style ~0.51 and 3D ~0.32), the VLM stays near chance and cannot "rescue" the task. | Text §3.2 ¶2 p. 5; Fig. 3 | Scope / exception |
| R6 | **Rank order flips from readout to VLM** | DINOv2 is the best readout on 5 of 6 tasks and the best VLM on 0 of 6 (stated only in the Table 1 caption). The prose says "almost every task" and "several tasks". *Derived*: DINOv2's Low-level drop is 64.9 pp vs 35.1–43.2 pp for the other encoders. The within-task rank correlation (Visual vs VLM, n = 4) ranges from −0.2 to 0.4; the paper does not compute one. Implication drawn: VLM-based claims that CLIP-style encoders are best may be premature. | Text §3.3 p. 5 (no exhibit cited); Table 1 caption; Fig. 2 caption | Second headline + implication for the literature |
| R7 | Blind baseline accuracy (blank image) | A "VLM blind" column in Table 1, e.g. Semantic Correspondence with DINOv2: VLM 0.225 vs blind 0.298. *Derived*: the VLM with the image scores below blind in 9 of 24 cells, and every VLM–blind difference is within ±0.10. The prose never discusses this column; only the caption mentions it ("visual beats both VLM and blind by a wide margin"). | Table 1 p. 4 (red = best blind, legend not given) | Control (in the main table, not separate) |
| R8 | Answer-choice distributions with vs without an image | Both are non-uniform, and the with-image distribution is "uncannily similar" to the blind one in all 6 tasks. No numbers. The model or aggregation behind Fig. 4 is not stated. | Text §3.4 p. 5; Fig. 4 p. 5 | Mechanism preview (behavioural signature of the prior) |
| R9 | Layer-wise probing of visual information through the projector and 32 LLM layers | Probe accuracy stays roughly flat, so the information is "intact". Read from the figure: Semantic Correspondence ~0.33–0.47, Low-level ~0.50–0.62, Affordance ~0.23–0.34, Art Style ~0.57–0.75. Only 4 of 6 tasks are plotted (Depth and 3D are left out without comment). The probe values start below the Table 1 readouts (e.g., DINOv2 Low-level ~0.55 vs 0.819), which is not discussed. | Text §4.1 ¶1 p. 6; Fig. 5 p. 6 | Rules out alternative A (representation degradation); a null framed as a positive finding |
| R10 | Final-layer drop | DINOv2 keeps signal on Affordance and Art Style until the last LLM layer, then declines sharply. There is a smaller drop in the final layers for Low-level. Offered hypothesis: the final layer switches priority to producing language. | Text §4.1 ¶2 p. 6; Fig. 5 | Exception / nuance + hypothesis |
| R11 | IN-1k on Art Style | Encodes style better in late LLM layers (~0.75 by eye), "yet its final performance is only 53%" (Table 1: 0.530). | Text §4.1 ¶2 p. 6 | Mechanism illustration (one vivid contrast) |
| R12 | Prompt tuning: 1, 5 and 10 learnable prefix embeddings, 1,000 training examples | A single embedding helps "only marginally"; 5 and 10 add nothing. Every curve stays far below the per-encoder visual ceiling drawn in the same plot (by eye, gains ≤ ~0.03). No numbers in the prose. | Text §4.2 p. 6; Fig. 6 p. 6 | Rules out alternative B (prompt sensitivity); negative result |
| R13 | **Component-wise LoRA fine-tuning (ViT vs projector vs LLM)**, equal parameter count (16.7M), 5,000 examples per task | Fine-tuning the LLM gives the largest gains. Read from the figure (DINOv2): Low-level VLM ~0.17 → FT(LLM) ~0.35 vs FT(ViT) ~0.20 and FT(proj) ~0.14; Affordance ~0.155 → ~0.30 vs ~0.14 and ~0.20. FT(LLM) stays far below the visual readout on every task (Low-level ~0.35 vs 0.82); the prose does not mention this. No numbers in the prose. | Text §4.3 ¶1–2 p. 7; Fig. 7 p. 7 | Mechanism / localization (the positive result) |
| R14 | Attention difference maps after LLM tuning | More attention on the REF and A–D points in layers 4–6. Projector and ViT tuning do not do this consistently. Qualitative, two examples. | Text §4.3 ¶2 p. 7; Fig. 8 p. 7 (not cited in the text; only the Fig. 7 caption points to it) | Mechanism (qualitative) |
| R15 | Exception: 3D Object Awareness gains less from fine-tuning | By eye ~0.315 → ~0.355. Two untested hypotheses are given: the task needs abstract features, and the ShapeNet fine-tuning data differ from MOCHI. | Text §4.3 ¶2 p. 7 | Scope / exception + hypotheses |
| R16 | Total-variation distance between the predicted answer distribution and the ground-truth distribution, by condition | FT(LLM) is lowest on 5 of 6 tasks (0.078, 0.121, 0.190, 0.071, 0.069) vs Original (0.337, 0.494, 0.521, 0.259, 0.386). Exception, Depth: Original 0.043, FT(proj) 0.040 (lowest), FT(LLM) 0.103. FT(ViT) is often no better than or worse than Original (Art Style 0.474 vs 0.259). Blind row: 0.399, 0.380, 0.101, 0.488, 0.427, 0.195. *Note*: §3.4 says this table quantifies the with-vision vs no-vision similarity, but it reports distance to the ground truth, not between the two conditions. | Text §4.3.1 p. 7; Table 2 p. 8 | Mechanism (closes the loop with R8) + exception |
| R17 | Synthesis across R13–R16 | The LLM is the limiting factor, for two reasons: too little attention to salient regions, and reliance on answer biases. The authors also state that fine-tuning is a diagnostic tool, not a proposed fix. | Text §4.3.1 ¶2 pp. 7–8 | Interpretation / synthesis (no new data) |

**Results that appear only in the supplement**:
- **B, Table 3**: VLMs with native multi-image input on 3D Object Awareness. LLaVA-Next 0.340±0.02, Phi-3 0.320±0.02, Qwen-VL 0.430±0.02, Qwen-VL 1-shot 0.452±0.02 (chance 0.325). Only Qwen-VL is clearly above chance, and the gap to the visual readout remains. This is the only result in the paper with an error term.
- **A, Fig. 9**: qualitative failure cases per task (VLM-only, encoder-only, both). Common failure modes are similar local structure and object parts too small to encode.
- **C.4, Fig. 10**: a neural-style-transfer demo that validates the Gram-matrix style readout.
- **C.5**: details of a few-shot evaluation on 3D Object Awareness (logistic regression; one prompt embedding) whose results are said to be "in the main paper" but do not appear there. This looks like an orphan from an earlier draft.
- **C.6, Fig. 11**: more attention-difference maps for ViT, projector and LLM tuning.
- **D, Figs. 12–17**: non-cherry-picked failure examples per task (DINOv2).
- **C (unnumbered table)**: evaluation details, prompts and the mapping from backbones to checkpoints.

---

## 3. From inventory to section: selection and order

**Two-tier grouping.**
- Section 3, "Initial Observations", holds the *phenomena*:
  - the premise (the readout works);
  - the headline drop and its replication;
  - the second consequence (rankings flip);
  - a behavioural signature that hints at the mechanism (answers follow the blind prior).
- Section 4, "Analysis", holds the *diagnosis*: candidate causes are eliminated in the order of the architecture, from the encoder through the projector to the LLM, and then the cause is located positively.

**Order logic.**
1. Premise or ceiling (3.1).
2. Headline phenomenon (3.2 ¶1).
3. Generality (3.2 ¶2).
4. A second consequence with an implication for the literature (3.3).
5. A signature that points to the cause (3.4).
6. Rule out A, representation loss (4.1).
7. Rule out B, prompt sensitivity (4.2).
8. Locate the cause in the LLM by intervening on each component (4.3).
9. Return to the signature from step 5 with a new metric (4.3.1).

The three candidates tested in Section 4 are the three "failure points" announced in the introduction. The reader knows the plan before Results starts.

**Each claim gets its own subsection, even a small one.**
- The unsurprising premise (3.1) has its own subsection, explicitly labelled as expected.
- Both null results (4.1 no degradation, 4.2 no prompt fix) have full subsections with headings phrased as positive findings.
- The headline (3.2) is one subsection; its replication is a second paragraph inside it, not a separate subsection.

**One sentence each** (mostly exceptions):
- the InternVL exception (R5);
- the final-layer drop (R10);
- the IN-1k Art Style contrast (R11);
- the 3D fine-tuning exception (R15);
- the Depth exception in Table 2 (R16).

Each exception comes with a hypothesis in the next sentence.

**Moved to the supplement**:
- multi-image VLMs (a robustness check that could not use the controlled encoder swap);
- all qualitative failure cases;
- extra attention maps;
- method-validation demos.

Rule they seem to follow: if a result does not use the controlled four-encoder design, or is qualitative, it goes to the supplement.

**Where controls, replication and nulls sit.**
- The blind control is not its own experiment section. It is a column in the main table (Table 1) and the orange bars in Fig. 4, so it is always shown next to the measurement it controls.
- Replication (Fig. 3) sits in the headline subsection.
- Nulls are reframed as eliminations, and each ends by naming the explanation it rules out ("eliminating sensitivity to input prompt as a performance bottleneck").

**What is under-used.** Some important numbers never reach the prose:
- the blind-vs-VLM accuracy comparison (VLM below blind in 9 of 24 cells, derived);
- the gap that remains after LLM fine-tuning.

The paper also never quantifies how much the rankings flip, although the introduction claims "no correlation".

---

## 4. Paragraph map (Sections 3–4)

| # | Loc. | Function | First sentence (paraphrase) | Last sentence (paraphrase) | Numbers | Exhibit |
|---|---|---|---|---|---|---|
| 1 | §3.1 ¶1 | Claim → evidence → support from prior work → setup for the next claim | Points to Fig. 2 and "Tab. 3" (a broken reference to Table 1). Encoders are far above chance, e.g. 88.7% on depth. | Since these representations are readable zero-shot, downstream models should be able to use them easily. | 1 (88.7%) | Fig. 2, Table 1 |
| 2 | §3.2 ¶1 | **Headline claim** → range → interpretation | The main observation is a universal drop from readout to VLM, often from near-ceiling to chance. | Something, either representation quality or its use, is lost between encoder and output, so the information seems to "disappear". | 2 (45.5%, 21.7%: largest and smallest drop) | Fig. 2, "Table 3" (broken) |
| 3 | §3.2 ¶2 | Design reminder → replication → exception → why the replication is strong | Recalls that the main suite freezes the encoder, so only *how* fixed representations are used varies. | The replication is all the more convincing because these encoders were trained for use inside their own VLMs. | 0 | Fig. 3 |
| 4 | §3.3 ¶1 | Second claim (ranking flips) → consistency with prior work → contrast → implication for the literature | The next observation concerns how model rankings change between the readout and the VLM. | Short verdict: the prior conclusion that CLIP-style encoders are best for VLMs may be premature. | 0 ("almost every task") | none cited |
| 5 | §3.4 ¶1 | Hypothesis raised by earlier results → test 1 → test 2 → interpretation → pointer to quantification | Chance-level VLMs next to near-ceiling encoders suggest that VLMs may not be using the image at all. | Points forward to total-variation distances in "Table 4.3.1" (a broken reference to Table 2). | 0 | Fig. 4, Table 2 (forward reference) |
| 6 | §4.1 ¶1 | Rules out alternative A: names the explanation, states the inference rule and its limit, then gives the evidence | One possible explanation is that the projector or LLM layers degrade the visual information. | The condition holds: Fig. 5 shows the representations intact, so the drop is not loss of information. | 0 | Fig. 5 |
| 7 | §4.1 ¶2 | Exceptions/nuance (enumerated "first … second") + hypothesis | Two trends: first, the biggest changes happen at the final LLM layer. | This further shows the gap between good internal representations and poor VQA output. | 1 (53%) | Fig. 5 (implicit), Table 1 |
| 8 | §4.2 ¶1 | Rhetorical question naming alternative B → method | If representations are not the culprit, could the models simply be sensitive to the prompt? | Results are in Fig. 6; training details are in the supplement. | 1 (1,000 examples; setup) | Fig. 6 |
| 9 | §4.2 ¶2 | Evidence → elimination (negative result) | One prefix embedding helps only marginally, given accuracy near chance. | VLMs still fail although they encode the task, so prompt sensitivity is ruled out as the bottleneck. | 0 result numbers (5, 10 are conditions) | Fig. 6 |
| 10 | §4.3 ¶1 | Transition that recaps the eliminations → method for the positive test | Having ruled out §4.1 and §4.2, the authors now examine the LLM itself. | Training details are in the supplement. | 2 (5,000; 16.7M; setup) | none |
| 11 | §4.3 ¶2 | Claim → mechanism probe (attention) → exception → two hypotheses | Fig. 7 shows that tuning the LLM gives the largest gains over tuning the projector or ViT. | More attention visualizations are in the supplement. | 0 result numbers ("layer 4") | Fig. 7 (Fig. 8 not cited) |
| 12 | §4.3.1 ¶1 | Return to §3.4 → new metric → result → exception | Recalls from §3.4 that VLMs inherit language biases. | The only exception is Depth, where the original VLM already matched the ground-truth distribution. | 0 | Table 2 (as "Table 4.3.1") |
| 13 | §4.3.1 ¶2 | Synthesis across subsections + scope statement about the method | Combining §4.3 and §4.3.1, the LLM is the limiting factor, through attention and answer bias. | Fine-tuning is a way to localize the failure, not a proposed solution. | 0 | none |

Observations:
- Neither section has an opening or closing paragraph.
- Paragraphs average ~118 words (70–176).
- 8 of 13 paragraphs end on an interpretive or verdict sentence. 4 end on a pointer to an exhibit or the supplement (§3.4, §4.2 ¶1, §4.3 ¶1, §4.3 ¶2), and 1 ends on an exception (§4.3.1 ¶1). None ends on a number.

---

## 5. Exhibits

| Exhibit | Type and encoding | Single message | Caption words | Caption's first sentence | How the prose uses it |
|---|---|---|---|---|---|
| **Fig. 1** (p. 1) | Teaser: task example + two pipeline schematics (Visual readout vs VLM) + an inset slopegraph (x = Visual/VLM, y = accuracy; lines for DINOv2 and CLIP; chance line) | Accuracy collapses and the encoder ranking flips, both headline phenomena in one inset | 91 | **States the finding** (bold): evaluating VLMs next to their encoders shows they fail to use visual information | Not cited in the intro; cited once in Related Work as a task example. *Note*: the inset's DINOv2 line (~0.82 → ~0.17) matches Table 1 Low-level Matching, but the line labelled CLIP (~0.63 → ~0.25) matches the SigLIP row (0.632 → 0.246), not CLIP (0.532 → 0.181). |
| **Fig. 2** (p. 2) | Small multiples, 6 task panels. Slopegraph: x = {Visual, VLM}, y = accuracy; one line per encoder (4); dotted chance line | Every line falls, mostly to chance, and the lines cross (rank flip) | 51 | **Describes** (bold title: comparing standard visual evaluation to VLMs); the 2nd sentence states the finding | Points to it and states the pattern ("near-ceiling to chance"). The two prose numbers are derived averages, not readable from the plot. |
| **Fig. 3** (p. 3) | Same slopegraph format for InternVL, Phi-3-V and QwenVL | The same drop holds for off-the-shelf VLMs with co-trained encoders | 65 | **States the finding** (the same trends as Fig. 2), then explains why that is notable | Points to it ("As seen in Figure 3"); pattern only, no numbers |
| **Table 1** (p. 4) | Rows = 4 encoders. Columns = 6 tasks × {Visual, VLM, VLM blind}, 72 cells. Bold = best Visual, blue = best VLM, red = best blind; the colour legend is not given | Readout ≫ VLM ≈ blind; the best encoder (DINOv2) never gives the best VLM | 76 | **Describes** (bold: results of visual, VLM and blind evaluation); sentences 2–3 state two findings, including "5 of 6 tasks" | Cited only with a broken label ("Tab. 3"/"Table 3"). The prose reads off one cell (88.7) and one more for the IN-1k Art Style aside (53%). The blind column is never discussed in the prose. |
| **Fig. 4** (p. 5) | Grouped bars, 6 panels. x = answer option (A, B, C, D, …), y = frequency; blue = with image, orange = blank image | Answers follow the language prior, not the image | 62 | **States the finding** (bold): choice behaviour reflects the biases of the LLM | Pattern only ("uncannily similar"); no numbers |
| **Fig. 5** (p. 6) | Line plots, 4 task panels. x = layer (projector in a grey band, then LLM layers 0–32), y = probe accuracy; one line per encoder; dashed chance line | Flat lines: the visual information survives every layer | 32 | **Describes** (bold: visual evaluations for intermediate VLM layers); the 2nd sentence states the finding | Pattern plus details about the final-layer behaviour; no number read off the figure (the 53% comes from Table 1) |
| **Fig. 6** (p. 6) | Line plots, 6 panels. x = number of prefix embeddings (0, 1, 5, 10), y = accuracy; one line per encoder; dashed per-encoder **visual ceiling** in the same panel | Prompt tuning barely moves accuracy and stays far below the ceiling | 33 | **Describes** (bold: prompt-tuning evaluation); the last sentence states the finding | Pattern only ("only marginally"). Drawing the ceiling in the plot makes "marginal" visible without numbers. |
| **Fig. 7** (p. 7) | Bars, 6 panels: Visual, VLM, FT(ViT), FT(Proj), FT(LLM); dotted chance line. The encoder (DINOv2, inferred from the values) is not stated | Fine-tuning the LLM helps most | 57 | **States the finding** (no bold title) and links it to Fig. 8 | Pattern only; no numbers |
| **Fig. 8** (p. 7) | Qualitative heat maps of attention after LLM tuning minus before, LLM layer 4, two examples | Tuning moves attention to the answer-relevant points | 53 | **States the finding** | Not cited in the body text; reached only through the Fig. 7 caption |
| **Table 2** (p. 8) | Rows = Original, Blind, FT(ViT), FT(projector), FT(LLM). Columns = 6 tasks; total-variation distance to the ground-truth answer distribution; bold = lowest | Fine-tuning the LLM removes the answer bias | 55 | **Describes** (bold title); sentences 2–3 state the findings | Pattern plus the one exception (Depth); no numbers. Cited as "Table 4.3.1" (a broken label). |

Summary:
- **Captions** average ~57 words (32–91).
- In 5 of 10 exhibits the caption's first sentence states the finding (Figs. 1, 3, 4, 7, 8). The other 5 open with a bold descriptive title and state the finding in the next sentence.
- Every caption contains at least one finding sentence.
- **Numbers in both prose and exhibit**: 88.7% (Table 1 shows 0.887; note the switch from proportion to percent) and 53% (Table 1: 0.530).
- **Numbers only in prose**: 45.5% and 21.7%. These are derived means, undefined, and absent from every exhibit.
- **Numbers only in exhibits**: everything else, i.e. 70 of the 72 cells of Table 1, all 30 cells of Table 2, every plotted value, and the "5 of 6 tasks" count, which appears only in the Table 1 caption.

---

## 6. Numbers in prose

- **Density**: in ~1,530 words of results prose there are 4 result numbers (88.7%, 45.5%, 21.7%, 53%), about 0.26 per 100 words. Including setup numbers (1,000 and 5,000 examples; 16.7M parameters; 5 and 10 embeddings; layer 4), it is still under 0.7 per 100 words. 10 of 13 paragraphs contain no result number at all; the 4 numbers sit in §3.1, §3.2 ¶1 and §4.1 ¶2.
- **Kinds of numbers that reach the prose**:
  - one illustrative ceiling value (88.7% for depth);
  - the endpoints of the range of the headline effect (largest and smallest drop);
  - one striking contrast value (IN-1k encodes style well internally, "yet" scores 53%);
  - counts appear in words ("almost every task", "several tasks"), while the exact "5 of 6" goes in a caption.
- **Kinds that stay in exhibits**: per-encoder values, every comparison between conditions (fine-tuning variants, prompt-tuning sizes, layer curves), all total-variation distances, and all blind accuracies.
- **Statistics**:
  - None in the main body: no CIs, p-values, seeds, standard deviations or item counts.
  - "Significant" is used informally ("significant variation" in §3.1; "no significant degradation" in the Fig. 5 caption) with no test behind it.
  - The only error terms are in supplement Table 3 (±0.02).
  - Our paper should not copy this: ACL reviewers will ask for CIs. Copy the *selectivity*, not the missing statistics.

---

## 7. Takeaways: how findings are surfaced

- **Claim-sentence subsection headings** (verbatim). Every leaf heading is a full declarative finding:
  - 3 Initial Observations
    - 3.1 Large-scale vision encoders perform well
    - 3.2 VLMs perform far worse than their encoders
    - 3.3 VLMs change rank ordering of vision encoders
    - 3.4 VLM choices reflect their 'blind' baselines
  - 4 Analysis of VLM performance
    - 4.1 Vision features maintain their integrity throughout VLM layers
    - 4.2 Prompt-tuning results in minimal improvements
    - 4.3 The language model underutilizes its vision representations
      - 4.3.1 Tuning the LLM alleviates the language prior

  Reading only the headings gives the argument.
- **A numbered list of findings in the introduction** (p. 2): 3 numbered findings plus 2 sub-bullets.
  - Grouped by claim:
    1. Universal drop + rank change (sub-bullet: representations do not degrade).
    2. Prompt tuning is marginal.
    3. The LLM is the bottleneck (sub-bullet: answers mirror the blind answers, and LLM tuning fixes this best).
  - The sections are grouped by inference order (observations, then analysis), so the list and the sections index the same results in two different ways.
- **Finding-first captions**: half the captions open with the finding (Fig. 1 and Fig. 4 in bold), and the rest state it in the second sentence. The exhibits carry the takeaway, so the prose can stay light on numbers.
- **One interpretive closing sentence per paragraph** instead of summary boxes: no "Finding:" or "Takeaway:" boxes, no bold lead sentences in paragraphs, no italic summaries.
- **One synthesis paragraph** at the end of Results (§4.3.1 ¶2) combines the two mechanism results into a single statement and limits what the method claims.

---

## 8. Sentence-level variety

**Paragraph openers vary by function.** Among the 13 openers:
- signposted ordinal claims: "Our primary observation…", "Our next observation…";
- a hypothesis raised by earlier results ("…raises the possibility that…");
- a named alternative ("One possible explanation … is…");
- a rhetorical question (§4.2);
- a transition that recaps what was ruled out ("Having ruled out … we now examine…");
- a return to an earlier section ("We observed in Section 3.4…");
- a synthesis ("Taking the results from Sections 4.3 and 4.3.1…");
- 3 openers that go straight to a finding, two of them tied to an exhibit ("We report results in Fig. 2; …", "As shown in Fig. 7, …", "We find that…").

The most common opener form, going straight to a finding, is used only 3 times.

**Connectives** (results prose, ~1,530 words; counted with a script and then checked by hand):

| Word | Count | Notes |
|---|---|---|
| however | 2 | §3.2 ¶2 (introducing the replication); §3.3 (the rank flip) |
| yet | 1 | §4.1 ¶2 (the 53% contrast) |
| but | 2 | both inside a phrase ("sufficient but not necessary", "similar but smaller"), not sentence-level contrast |
| while | 2 | both non-contrastive ("while inheriting", "while controlling") |
| whereas, in contrast, instead, surprisingly, notably | 0 | |
| interestingly | 1 | §3.4 |
| other contrastive markers | nonetheless 1, despite 1, unlike 2, rather 1 | |

Sentence-level contrast markers come to ~9 in total, about 0.6 per 100 words.

**Repeated templates (the paper is not template-free).**
- Paragraphs often close on "These/Our results suggest/indicate…": §3.2 ¶1, §3.2 ¶2 ("These results are especially compelling…"), §3.3, §3.4, §4.2 ¶2, and a variant in §4.1 ¶2 ("This observation further emphasizes…"). That is 6 of 13 paragraphs.
- "Exception" sentences recur 4 times ("We note one exception…", "We also note an exception…", "The only exception is…").
- "As shown in / As seen in Fig." appears 5 times.
- The repetition is mostly in the closers. The variety comes from the openers and from the logic of each paragraph.

**Sentence length**: 64 sentences, mean 24.5 words, median 22.5, range 9–59, SD 9.8. Each long, compound interpretive sentence (45–59 words) is followed by short ones. The shortest (9 words) is the verdict that ends §3.3.

**Devices that keep the prose from sounding templated**:
1. **The contrast is in the design, not in connectives.** Visual vs VLM, with vs without an image, and ViT vs projector vs LLM tuning are built into headings, exhibits and conditions. The prose seldom needs "however", and when it uses it, it marks a real turn: from replicating prior work to departing from it.
2. **The inference rule comes before the evidence.**
   - §4.1 first says what result would count as evidence ("If visual evaluation strategies remain effective…, it would indicate…").
   - It then admits the test is sufficient but not necessary.
   - Only then does it report that "this condition is met".
   - The paragraph reads as an argument, not as a list of results.
3. **The question form is used once, where it is most natural**: the second alternative, introduced as a question (§4.2). The first alternative is a declarative and the third a recap-transition. Three alternatives, three different openers.
4. **One vivid word per claim, used once**: 'disappear', "uncannily similar", 'blind', "rescue", "premature conclusion". These replace adjectives like "substantial" or "significant".
5. **Exceptions are named and explained**: each is followed immediately by a "We hypothesize…" sentence. This breaks the rhythm of claim and evidence and reads as candour, not hedging.
6. **A short verdict closes a long paragraph**: the 9-word sentence ending §3.3 is the strongest line in the section.

---

## 9. Results vs Discussion

**Interpretation kept in Results**:
- **Every subsection ends on a one-sentence reading of the result**: information is lost between encoder and output; the earlier ranking conclusion is premature; VLMs ignore the image and inherit the LLM's biases; drops are not caused by information loss; prompt sensitivity is eliminated.
- **Hypotheses for exceptions** (final-layer priority shift; the abstractness of the 3D task; the training-data mismatch) stay local to the result they explain.
- **The mechanistic synthesis** (the LLM is the bottleneck through attention and answer bias) and the scope statement about fine-tuning (§4.3.1 ¶2) sit at the end of Results, not in the Discussion.
- **One implication for the literature** is already in Results (§3.3: VLM-based rankings of encoders may be premature).

**Deferred to the Discussion (§6, four paragraphs, no numbers)**:
1. The headline restated in plain language: VLMs are "unaware of their own 'sight'".
2. Field-level implications. Ensembling stronger encoders will not fix VLMs, because the encoder is not the bottleneck. Do not judge vision encoders through VLM benchmarks that show near-chance accuracy or a flipped ranking. The claim that CLIP/SigLIP beat DINOv2 is challenged.
3. A limit on scope: the result does not mean encoders are good enough, and humans still beat them on 3D shape.
4. A constructive close: language is still a valuable interface for evaluation, but use it with caution.

**Split rule**: the Results section says what a result means *for the mechanism*. The Discussion says what it means *for practice and for the literature*, without numbers. The one exception is §3.3, which flags the implication for the literature early, then expands it in the Discussion.

---

## 10. Moves we could borrow

1. **Two-tier Results: "Observations" (what happens) and "Analysis" (where it comes from), with claim-sentence headings** (pp. 4–8). For us:
   - Observations: (a) benchmarks credit answers that the reader can guess from its prior; (b) counter-prior accuracy changes the ranking of the 12 systems; (c) among memory-poor systems, score differences come from how often the reader abstains.
   - Analysis: rule out storage, then locate the prior at answering time, using the minimal pairs.
   - Each leaf heading should be a finding sentence, so that the table of contents states the argument.

2. **Give the premise or ceiling its own short subsection before the headline** (§3.1, p. 4: the encoders can do the task). For us, first show the ceiling: with the gold evidence in context (or in memory), the reader answers counter-prior questions correctly. A low counter-prior score can then only be blamed on the memory, not on the reader. Say plainly when the premise is unsurprising, as they do.

3. **Put the control inside the main exhibit, not in a separate section** (Table 1's "VLM blind" column; Fig. 4's paired bars).
   - For us: a "no-memory reader" column next to every system's score, and a paired plot of answer or abstention distributions with vs without memory.
   - Unlike them, discuss that column in the prose. Their most damaging comparison (VLM below blind in 9 of 24 cells, derived) never reaches the text. Our equivalent, "a memory-poor system ≈ the no-memory reader", is the sentence a reviewer will remember.

4. **State the inference rule, and its limit, before the evidence** (§4.1, p. 6: if the probes stay accurate, the information is preserved; sufficient, not necessary; "Nonetheless, this condition is met"). For the minimal pairs:
   - If the prior entered at storage, the stored memories for the congruent and incongruent versions would differ.
   - If it enters at answering, the stored content matches but the answers diverge.
   - Then report which condition is met. This turns a list of numbers into an argument.

5. **Eliminate alternatives in a visible sequence, with a recap-transition** (§4.3, p. 7: "Having ruled out … (Sec. 4.1) and … (Sec. 4.2), we now examine…").
   - For us: rule out retrieval failure and storage or compaction loss before naming the reader's prior.
   - Write each null result as a positive heading ("Stored memories keep the incongruent fact") and end it by naming the explanation it removes.

6. **In prose, give one headline number with its endpoints; leave the grid to the exhibit** (§3.2, p. 5: the largest and smallest drop instead of 24 values).
   - For us: "counter-prior accuracy is X points below standard accuracy on average, from Y for system A to Z for system B", with the 12-system table carrying the rest.
   - Unlike them, define how each prose number is computed and make sure it traces to a results file: their "45.5%" and "21.7%" appear in no exhibit, and "depth drops the least" is false by their own measure.

7. **Aim a result at a specific claim in the literature, in one short closing sentence** (§3.3, p. 5: the earlier conclusion about CLIP-style encoders "might be a premature conclusion"). For us, end the reranking subsection by naming the leaderboard claim it overturns ("published rankings that put system X above Y do not survive counter-prior scoring") and leave the wider consequences to the Discussion.

8. **Draw the ceiling (and floor) inside the figure of a null result, so "marginal" needs no number** (Fig. 6, p. 6: dashed per-encoder visual ceiling over flat prompt-tuning curves). For us, in the abstention and reader-variant plots, draw the oracle-context ceiling and the no-memory floor as reference lines. A system sitting on the floor then shows the claim without a sentence of numbers.

9. **End Results with a return to the earlier signature and a two-sentence synthesis** (§4.3.1, pp. 7–8: they revisit the blind-bias observation from §3.4 with a new metric, then combine the findings and limit the claim). For us, close the minimal-pair section by returning to the abstention finding: the same prior that makes the reader guess on congruent items makes it abstain or override on incongruent ones. Add one sentence on what the analysis does not claim.

**What not to copy**:
- **Mechanics**: broken cross-references ("Tab. 3", "Table 4.3.1"); a colour code in Table 1 with no legend; an exhibit (Fig. 8) never cited in the text; tasks silently left out of a figure (Fig. 5).
- **Numbers and claims**:
  - Prose numbers that cannot be traced and use an ambiguous unit ("%" for percentage points).
  - A claim of quantification (§3.4) that the cited table does not give: it reports distance to the ground truth, not similarity between the with-image and blank-image answers.
  - No CIs anywhere.
- **Style**: a repeated closing template ("These/Our results suggest/indicate…" in 6 of 13 paragraphs).
