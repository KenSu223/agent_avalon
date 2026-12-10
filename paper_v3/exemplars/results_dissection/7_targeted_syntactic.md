# Exemplar 7: Marvin & Linzen, "Targeted Syntactic Evaluation of Language Models" (EMNLP 2018): Results dissection

Page references give the PDF page with the printed proceedings page in brackets, e.g. p6 [1197].
Abbreviations used below: ST = single-task LSTM LM (the "RNN" column of Table 1), MT = multi-task LSTM (LM + CCG supertagging), NG = 5-gram baseline, H = human MTurk participants. Table 1 reports proportions; the prose reports percentages.

---

## 1. Basics

- **Title / venue**: *Targeted Syntactic Evaluation of Language Models*, EMNLP 2018 (Brussels), pp. 1192–1202. The PDF has 11 pages; the Supplementary Materials are not in it.
- **Main-body length**: PDF pp. 1–9 [1192–1200]. The Discussion ends about 80% of the way down the left column of p9 and is followed by a short Acknowledgments. References run from the right column of p9 to p11. The body is about **8.4 pages**.
- **Section layout** (approximate page area):
  - §1 Introduction: p1–2, about 1.3 pp.
  - §2 Overview of the approach: p2–3.
  - §3 Related work: p3.
  - §4 Data set composition: p3–5, about 1.8 pp.
  - §5 Experimental setup: p5–6, about 0.55 pp.
  - **§6 Results**: p6 [1197] to p8 [1199]. It starts about 60% of the way down the left column of p6 and ends in the upper left column of p8. That is about 1.45 pp of prose plus Table 1, which covers the top ~36% of p7.
  - **§7 Case study: agreement and object relative clauses**: p8 [1199], about 0.4 pp of prose plus Table 2, which covers the top ~28% of p8.
  - §8 Discussion: p8–9, about 0.7 pp.
- **Share taken by results**: §6+§7 with both tables come to about **2.5 pp, roughly 30% of the body area**.
  - By words: §6 has 1,016 words plus a 50-word footnote, and §7 has 296 words. That is about 1,360 of ~5,700 body tokens (abstract, examples and table cells included), or **about 24%**.
  - Design and materials (§2 + §4) take about 3 pp, more than the results. The minimal pairs themselves carry the argument.
- **Main-body exhibits**: **2 tables, 0 figures.**
  - There are also 17 numbered minimal-pair examples, (1)–(17), in §2/§4. The Results prose refers back to one of them ("see (11)").
  - Results also cite three supplementary figures (A.1–A.3, word-by-word log-probability plots) that are not in the paper.

---

## 2. Result inventory (reconstructed)

Table 1 carries 15 conditions × 4 accuracy columns plus `# sents`, which ranges from 280 to 44,800 pairs per condition. No CIs or tests are reported anywhere in the main body.

| ID | Experiment / comparison | Key numbers | Where | Role |
|---|---|---|---|---|
| R1 | NG on local agreement (simple; sentential complement) | 0.79 / 0.79. Explanation: subject–verb combinations unseen in the 90M-word corpus make it back off to unigrams, so it picks the more frequent verb form | text §6¶1 p6 [1197]; T1 p7 | control (baseline as diagnostic) + explanation |
| R2 | RNNs on simple agreement | ST 0.94, MT 1.00 (H 0.96, NG 0.79); "much better" than NG | §6¶2 p6; T1 | headline (positive: generalizes beyond seen bigrams) |
| R3 | Agreement in a sentential complement | ST 0.99, MT 0.93 (H 0.93, NG 0.79) | §6¶2 p6; T1 | ruling out an alternative (no first-noun-is-subject heuristic) |
| R4 | Short VP coordination | ST 0.90, MT 0.90 (NG 0.51, H 0.94) | §6¶2 p6; T1 | scope (local, but across *and*) |
| R5 | NG on the 5 non-local agreement conditions (long VP coord.; across PP; across subject RC; across object RC; across object RC without *that*) | 0.50 in all five; prose: "very close to 50%" | §6¶3 p6; T1 | control (local collocations are useless here, so the condition needs structure) |
| R6 | ST on the same 5 conditions | 0.61 / 0.57 / 0.56 / 0.50 / 0.52; prose: much worse than local, mostly above chance | §6¶3 p6; T1 | headline (failure on non-local dependencies) |
| R7 | Humans on the same 5 conditions | 0.82 / 0.85 / 0.88 / 0.85 / 0.82; prose: "ranged from 82% to 88%", they drop less than the RNNs | §6¶3 p6; T1 | human reference |
| R8 | Multi-task gain on non-local agreement | long VP 0.61→0.81 (the only one in prose); PP 0.57→0.69; subj RC 0.56→0.74; obj RC 0.50→0.57; obj RC (no *that*) 0.52→0.52. Prose: "very helpful" in most cases | §6¶3 p6; T1 | intervention / mechanism (syntactic supervision helps) |
| R9 | Across an object RC stays poor for both RNNs, "especially without *that*"; humans flat across non-local conditions | ST 0.50 / 0.52, MT 0.57 / 0.52; H 0.85 / 0.82. Note: "especially without *that*" fits MT (0.57→0.52) but not ST (0.50→0.52) | §6¶3 p6; T1 | exception |
| R10 | Agreement *inside* an object RC (local dependency, interference from the distant first noun) vs sentential complement | ST 0.84, MT 0.89, H 0.78; without *that*: ST 0.71, MT 0.81, H 0.79. All below sentential complement (0.99 / 0.93 / 0.93). RNNs beat humans when *that* is present. Prose gives no numbers | §6¶4 p6; T1 | dissociation / mechanism (RNN interference tracks proximity, human interference tracks syntactic status; Wagers et al. 2009) |
| R11 | Simple reflexive vs simple agreement | ST 0.83 vs 0.94 ("significantly worse", no test given); MT 0.86 vs 1.00; ST ≈ MT ("did not differ"); H 0.96 vs 0.96 (no difference) | §6¶5 p6; T1 | headline surprise + model–human dissociation |
| R12 | Item asymmetry within reflexives | *himself*/*themselves* 100% (MT) vs *herself* 49%. Text only, in no table. Footnote 5 gives two candidate causes: frequency, or gender bias (Rudinger et al. 2018) | §6¶5 p6 + fn5 p6–7 | mechanism / explanation (item level) |
| R13 | Reflexive across a relative clause | ST 0.55 (MT 0.56, NG 0.50) vs H 0.87 | §6¶5 p7 [1198]; T1 | headline failure (structural case at chance) |
| R14 | Reflexive in a sentential complement | ST 0.86, MT 0.83, NG 0.50, H 0.91 | T1 only | not mentioned in prose |
| R15 | NG on simple NPI | 0.06, stated in words only ("systematically selected the wrong answer"). Explanation: it backs off to the bigrams *no students* vs *most students* | §6¶6 p7; T1 | control / diagnostic |
| R16 | NG on NPI across a relative clause | 0.60, stated as "higher than 50%" and marked "Surprisingly"; explained by bigram frequencies (*that the*, *the chef* > *that no*, *no chef*) | §6¶6 p7; T1 | confound (upgraded to a stated limitation in §8) |
| R17 | RNNs on NPIs | ST 0.40 / 0.41 ("around 40%"); MT 0.48 (simple), 0.73 (across RC); H 0.98 / 0.81, which are never mentioned in prose | §6¶7 p7; T1 | headline failure + MT gain |
| R18 | Word-by-word log-probability, ST on NPIs | ST separates the pair at the NPI, but that does not overturn the ungrammatical sentence's overall advantage, attributed to collocational factors. No numbers | §6¶7 p7; Supp. Fig. A.1 | mechanism / nuance (a finer measure partly reverses the coarse score) |
| R19 | Caveat drawn from R16 | NG above chance means non-syntactic cues exist, which complicates reading every LM's NPI score | §6¶7 last sentence, p7 | negative / self-critical control |
| R20 | Perplexity on Wikipedia test data | NG 157.5, ST 78.65, MT 61.10. Perplexity tracked syntactic accuracy (no dissociation). Called unsatisfying for the paper's goal but expected; cites prior partial dissociation | §6¶8 p7; text only | negative relative to the motivation; sanity check |
| R21 | Lexical variation, ST, simple agreement | accuracy by verb: *is*/*are* 100%, *swims* 60%, mean 94%; possible frequency effect | §6¶9 p7–8; text only | robustness / scope (item heterogeneity) |
| R22 | Unigram-frequency normalization (Pauls & Klein 2012) | "preliminary experiments", no significant overall gain, no numbers; dismissed on principle (a grammatical LM should not need it) | §6¶9 p8 [1199] | null |
| R23 | Across an object RC by number configuration (animate main subject, *that* present), in order SS / SP / PS / PP | ST 0.83 / 0.51 / 0.18 / 0.50; MT 0.77 / 0.30 / 0.53 / 0.73; H 0.96 / 0.90 / 0.77 / 0.80. Prose has no numbers: both RNNs make attraction errors; MT is more symmetric between SS and PP; ST is poor even in PP and defaults to singular, like young children (Franck et al. 2004) | §7¶2 p8; T2 | mechanism |
| R24 | Within an object RC by number configuration, SS / SP / PS / PP | ST 0.73 / 0.91 / 0.81 / 0.87; MT 0.92 / 0.81 / 0.97 / 0.84; H 0.94 / 0.72 / 0.73 / 0.76. Prose: better than across; ST errs most in SS (plural-if-many-nouns heuristic); MT biased toward singular; humans err "even when both subjects were plural" (unexpected) | §7¶3 p8; T2 | mechanism + unexpected human result |
| R25 | Word-level probability in object RCs | ST usually gives the grammatical word higher probability despite poor sentence-level accuracy. No numbers | §7¶4 p8; Supp. Figs A.2–A.3 | nuance / robustness |

Other numbers and gaps:
- **Discussion only**: Gulordava et al.'s 81% (corpus sentences) and 74% (constructed sentences). These are external numbers used for a cross-paper contrast (§8¶3, p9), not the paper's own results.
- **Designed but not reported in the main body**: the inanimate-subject variants of the object-RC and NPI templates (§4.2 example (13), p5; §4.4, p5). No separate result appears for them, and Table 2 is restricted to animate subjects with *that*.
- **Human experiment**: the main body gives no participant N. Item counts per condition are in `# sents`.

---

## 3. From inventory to section: selection and order

**Grouping.**
- §6 walks through Table 1 condition by condition, in table order (agreement → reflexives → NPIs).
- The 10-row agreement block is regrouped by a variable the table does not print:
  - **local**: rows 1–3;
  - **non-local**: rows 4–8;
  - **local with distant interference**: rows 9–10, inside an object RC.
- §6 then adds two cross-cutting checks that are in no table: **perplexity** and **lexical variation**.
- §7 zooms into one row family, object RCs, broken down by number configuration in Table 2. Its stated purpose is to explain why the models fail and which heuristics they use.

**Order.**
- Within a phenomenon the order is easy → hard → special case: success on local agreement, failure on non-local, then the inside-RC case where models and humans diverge informatively.
- Reflexives open with a surprise on the simplest case. NPIs come last of the phenomena because they are the worst and least clean.
- Next come the checks that bear on the paper's motivation (perplexity), then item heterogeneity with a null fix, then the diagnostic deep-dive (§7).
- Most phenomenon paragraphs follow a fixed internal order: **NG baseline** (can surface statistics solve it?) → **RNNs** → **humans** → **multi-task effect** → exception. The reflexive paragraph skips NG; for NPIs, the NG result gets its own paragraph.

**What gets how much space.**

| Space given | Results |
|---|---|
| Own run-in paragraph | each phenomenon class; the NG anomaly on NPIs (separated from the RNN NPI results); perplexity; lexical variation |
| About one sentence | short VP coordination; the MT gain (one worked example, 61→81); reflexives across an RC; the normalization null; Fig. A.1; Figs A.2–A.3 |
| Zero sentences | the whole reflexive-in-sentential-complement row; both human NPI cells; most MT non-local cells; `# sents`; the animacy manipulation |

**Where controls, human baselines and nulls sit.**
- **NG baseline**: there is no separate control section. NG opens most paragraphs as a diagnostic.
  - At ~50%, surface co-occurrence does not solve the condition, so structure is needed.
  - Above 50% (NPIs across an RC, 0.60), the paragraph flags a confound.
- **Humans**: woven into every paragraph as a comparison. §5 (p6) frames them in advance as *not* an upper bound: what matters is whether model and human errors look alike. The Results prose can therefore use human contrasts to infer mechanism without hedging.
- **Nulls and negatives**: at the end of §6, each with a stated reason.
  - Perplexity tracked accuracy: one paragraph.
  - Normalization gave no gain: one sentence.
- **Intro preview** (p2) states the global pattern before any numbers: NG near chance, RNNs good on simple cases and weak on complex ones, MT helps but stays far from humans. The Results section can therefore stay local.

---

## 4. Paragraph map (§6 and §7)

First and last sentences are paraphrased.

| Loc | Function sequence | First sentence (paraphrase) | Last sentence (paraphrase) | # result numbers | Exhibit |
|---|---|---|---|---|---|
| §6¶1 "Local agreement:" | evidence (baseline) → explanation | Pointer only: per-condition accuracy is in Table 1. This is the first sentence of Results and carries no finding | NG has not seen many subject–verb combinations, backs off to unigrams, and so picks the more frequent verb form | 1 (79%) + corpus size (90M) | Table 1 |
| §6¶2 | claim → evidence → interpretation → ruling out an alternative → scope | Both RNNs far outperform NG on simple agreement (94 / 100), which shows they generalize beyond seen bigrams | Short VP coordination is slightly lower but still high (both 90%); it is also local, just across *and* | 5 | Table 1 |
| §6¶3 "Non-local agreement:" | evidence (baseline) → interpretation → claim → human comparison → intervention (MT) → exception ("Still,") | NG is at about 50% on every non-local condition | Both RNNs stay poor across an object RC, especially without *that*, whereas humans are flat across non-local conditions | 5 | Table 1 |
| §6¶4 "Agreement inside an object RC:" | framing (why this condition is diagnostic) → qualitative evidence → reversal ("However,") → interpretation with a psycholinguistic citation | The case is especially informative: the dependency is local and the interference comes from a distant noun | Interference tracks linear proximity in RNNs and syntactic role in humans; humans seem to confuse the two subjects | 0 | Table 1 (implicit); example (11) |
| §6¶5 "Reflexive anaphora:" | claim with numbers → human contrast ("By contrast,") → item-level explanation (+fn5) → structural case | RNNs are clearly worse on simple reflexives than on simple agreement (83 vs 94), with no ST/MT difference | Accuracy is very low for reflexives across an RC (55 vs 87 for humans) | 6 | Table 1, fn5 |
| §6¶6 "NPIs:" (NG) | expectation from the design → outcome ("In practice,") → explanation → surprise ("Surprisingly,") → explanation | A simple NPI spans only four words, so an n-gram could in principle capture it | The frequent-bigram advantage outweighed the rare bigram at the start of the sentence | 1 (+ two spelled-out span lengths) | Table 1 |
| §6¶7 (RNN NPIs) | verdict → evidence → intervention → nuance from a finer measure ("At the same time,") → caveat ("In any case,") | A 7-word verdict: the RNNs did poorly | Because NG is above chance, non-syntactic cues exist, which complicates reading all LMs' NPI scores | 3 | Table 1; Supp. Fig. A.1 |
| §6¶8 "Perplexity:" | evidence → restatement ("In other words,") + candid evaluation → literature | The three perplexities (157.5 / 78.65 / 61.10) | Prior work found perplexity and syntactic accuracy partly dissociable | 3 | text only |
| §6¶9 "Lexical variation and frequency:" | claim + back-reference → mini case study → evidence → explanation → alternative method → null + principled dismissal | There was considerable lexical variation; this recalls the *himself*/*herself* asymmetry | Normalization did not significantly help, and a truly grammatical LM should not need it | 3 | text only |
| §7¶1 | transition / rationale for zooming in | Table 1 averages over number configurations | A finer breakdown can explain the failures and expose the models' heuristics | 0 | Table 2 (pointer) |
| §7¶2 | verdict → mechanism (attraction defined in plain words) → model contrast ("whereas") → link to child language | 9 words: agreement across an object RC was poor | The default-singular preference resembles young children's behaviour | 0 | Table 2 |
| §7¶3 | verdict + exception ("still,") → contrast ("By contrast,") → unexpected human result ("Incidentally,") | Within the RC it was better, but ST erred most when both subjects were singular, perhaps from a plural-if-many-nouns heuristic | Humans were unexpected too: many errors even when both subjects were plural | 0 | Table 2 |
| §7¶4 | concession → supplementary evidence | One sentence: despite poor accuracy, ST usually gives the grammatical word higher probability (Figs A.2–A.3) | (same sentence) | 0 | Supp. Figs A.2–A.3 |

---

## 5. Exhibits

### Table 1 (p7 [1198], full width, top of page)

- **Encoding**: a plain matrix.
  - Rows: 15 test conditions under three small-caps group headers (subject-verb agreement, reflexive anaphora, negative polarity items). Within each group, rows run roughly from simple to structurally complex.
  - Columns, in this order: RNN, Multitask, *n*-gram, Humans, # sents.
  - Cells: accuracy as a two-decimal proportion. No bold, no CIs, no SDs.
- **Single message**: every model falls toward chance as the dependency becomes structural, while humans stay between 0.78 and 0.98.
- **Caption**: 13 words, purely descriptive: "Overall accuracies for the LSTMs, n-gram model and humans on each test case." It states no finding.

**How the prose walks through it without reading every cell:**
1. **One pointer, then never named again.** The first sentence of §6 only says the per-condition accuracies are in Table 1. After that, the prose names conditions, not "Table 1, row k".
2. **The prose supplies the grouping variable.** The run-in heads *Local agreement* / *Non-local agreement* / *Agreement inside an object RC* split the table's single agreement block by locality. The heads are the reader's key to the table.
3. **A fixed reading order across columns**: NG → RNNs → humans → MT. This differs from the table's column order.
4. **Selective quoting, at three densities, out of 60 accuracy cells:**
   - about **15 cells quoted** as exact values;
   - about **12 more** compressed into three aggregate statements: "very close to 50%" for 5 NG cells, "82% to 88%" for 5 human cells, "around 40%" for 2 ST cells;
   - some **described only verbally**: 0.06 becomes "systematically selected the wrong answer", 0.60 becomes "higher than 50%", ST non-local becomes "for the most part better than chance";
   - about **15 not mentioned**: the whole reflexive-in-sentential-complement row, the human NPI cells, most MT non-local cells, `# sents`.
5. **Recurring anchors.** Simple agreement at 94% is cited in ¶2, ¶5 and ¶9 as a yardstick, and chance (50%) is the second anchor.
6. **One worked example per pattern.** The MT benefit is shown by a single cell pair (long VP coordination, 61→81) and generalized with "in most of these cases".
7. **Every quoted number is followed immediately by a mechanism sentence** (see §8 below).
8. **The prose adds numbers found in no exhibit**: item-level accuracies (*himself* / *herself*; *is* / *are* / *swims*) and perplexity. Prose is the only home for these.

### Table 2 (p8 [1199], full width, top of page)

- **Encoding**: a breakdown table.
  - Two panels: across vs within an object RC.
  - Four rows per panel, one per Main × Embedded number configuration. The agreement controller is underlined.
  - Columns: Single-task, Multi-task, Humans, plus an **Example sentence** column that prints the minimal pair for every row.
- **Single message**: errors depend on the number configuration (attraction and default-number biases), and models and humans differ in which configurations hurt.
- **Caption**: 37 words in two sentences. The first sentence describes the content and restricts scope (animate main subject, *that* present). The second is a notation key (underlining). It is descriptive and states no finding. A minor flaw: the panel labels say "objective relative clause".
- **Prose use**:
  - Pointed to once ("see Table 2") in the §7 intro.
  - **Zero cells are quoted.** All three findings paragraphs of §7 state the pattern in words: attraction errors, greater symmetry for MT, ST's default singular, most errors when both subjects are singular, humans erring even when both are plural.
  - The reader checks those claims against the table.

### Numbered examples (1)–(17), §2 and §4

- Each is a labelled minimal pair whose label becomes a Table 1 row name (e.g. (10) *Agreement across an object relative clause*).
- The Results prose can therefore lean on a sentence the reader has already seen ("see (11)").
- In effect, the paper puts its "qualitative examples" exhibit before the results.

---

## 6. Numbers in prose

**Density.**

| Section | Words | Result numbers | Per 100 words | Notes |
|---|---|---|---|---|
| §6 | ~1,016 | 27 | ≈ 2.7 | per paragraph: 1, 5, 5, 0, 6, 1, 3, 3, 3; years, example references and corpus size excluded |
| §7 | 296 | 0 | 0 | |
| §6 + §7 | ~1,312 | 27 | ≈ 2.1 | |
| §8 Discussion | 409 | 3 | — | two from prior work, one is the 100% ceiling; the paper's own results are restated with no numbers |

**What gets into prose:**
- **anchor cells**: simple agreement, chance;
- **theory-critical baseline cells**: NG at 79% on local, NG at ~50% on non-local;
- **human performance** as a single range;
- **one example of an effect**;
- **numbers that exist nowhere else**: item-level accuracies and perplexities.

**What stays in exhibits**: most cells for the less central model in each comparison, every Table 2 cell, and the item counts.

**Placement.** Numbers nearly always sit in parentheses after a verbal comparative claim. Example: the RNNs did "much better than the n-gram model (single-task: 94%; multi-task: 100%)". The sentence reads as a claim; the number is its evidence.

**Magnitude words do part of the work**:
- "only 79%", "very close to 50%";
- "slightly worse but still very well", "much more poorly";
- "somewhat better" vs "much better" (MT on the two NPI conditions).

**Statistics: none.**
- No CIs, significance tests, seeds or variance, and no participant N in the main body.
- "significantly" appears twice in §6 without any test: "significantly worse" (83 vs 94), and a null result that "did not significantly improve".
- Precision: tables use two-decimal proportions, prose uses integer percentages, and perplexities have two decimals.
- `# sents` is the only uncertainty proxy.
- **Do not copy this.** ARR reviewers will expect CIs. Borrow the *placement* of numbers, not the missing statistics.

**Hedging gradient on explanations**: "This is because" (certain) → "indicates" → "suggests" (5×) → "seems to be due to" → "may be" / "perhaps" / "apparently" / "presumably".

---

## 7. Takeaways

**Headings, verbatim:**
- "6 Results"
- "7 Case study: agreement and object relative clauses"
- "8 Discussion"

**Run-in heads in §6**: "Local agreement:", "Non-local agreement:", "Agreement inside an object RC:", "Reflexive anaphora:", "NPIs:", "Perplexity:", "Lexical variation and frequency:". §7 has no run-in heads.

**What the heads do.** They are **topic labels** (condition names), not findings. Findings surface in three places:
1. **The interpretive sentence right after the numbers** (sentence 2 or 3), e.g. local collocational information does not help in non-local conditions; the RNNs do not use a first-noun heuristic.
2. **Short verdict sentences that open a paragraph**: "The RNNs did poorly on this task." (7 words); "Performance in agreement across an object RC was poor." (9 words).
3. **Paragraph-final contrasts with humans** that name a mechanism. The sharpest takeaway in §6 is the closing line of ¶4: interference is "sensitive to proximity in RNNs but to syntactic status in humans".

**No section summary.** Neither §6 nor §7 ends with a summary. The global takeaways live in the Intro's last paragraph (p2) and in Discussion ¶2 (p8–9), which compresses the results into four claims: the task is viable; lexical sensitivity means the representations are not fully abstract; non-local agreement is near chance across object RCs; MT helps on some dependencies.

**Relevance to the PI's complaint.** On explicit takeaways, this is the weakest exemplar. Borrow its local claim → number → mechanism rhythm. Use finding-stating lead sentences or headings, which this paper does not have.

---

## 8. Sentence-level variety

**Method.** Text came from `pdftotext` per page. Tables, the footnote, page numbers and headers were removed, then words were counted with case-insensitive word-boundary regexes over §6+§7 (1,312 words, 51 sentences).

| Connective | §6+§7 | §8 Discussion |
|---|---|---|
| however | 1 (sentence-initial, at the RNN-beats-humans reversal, §6¶4) | 1 |
| yet | 0 | 0 |
| but | 5 (all in §6, all mid-sentence) | 2 |
| while | 1 (§7, subordinate clause) | 0 |
| whereas | 2 | 0 |
| in contrast / by contrast | 0 / 2 (both sentence-initial) | 0 |
| instead | 0 | 0 |
| surprisingly | 2 (one "Surprisingly," opener, one "surprisingly poor"); plus adjective "surprising" 1 | 0 |
| interestingly | 0 ("particularly interesting" 1) | 0 |
| notably | 0 | 0 |
| others | still 3, although 1, though 1, albeit 1, despite 1, at the same time 1, on the other hand 1, in other words 1, in any case 1, incidentally 1, in practice 1, also 4, as well 1, for example 2 | on the other hand 1, also 1 |

**What the counts show.**
- There is **one "however" in 1,300 words**, and it is saved for the most interesting reversal.
- Contrast is carried mostly inside the sentence ("but", "whereas", "albeit"), or by "By contrast," for a model–human contrast.
- Many discourse markers signal the **kind of move** rather than opposition: "In practice" (prediction vs outcome), "In other words" (restatement), "In any case" (bottom line), "Incidentally" (side finding), "At the same time" (nuance), "As another case study".

**Templates.**
- The only recurring template is a two-beat pattern: [number sentence]. *This* [is because / indicates / suggests / may be] [mechanism].
- 8 of 51 sentences (16%) start with "This".
- The template stays fresh because:
  - the verb changes and carries a calibrated hedge;
  - it is often folded into a participle instead ("reflecting…", "suggesting that…", "complicating…").
- Sentence openers: *The* 8, *This* 8, *In* 7, *Accuracy* 3; nothing else more than twice.
- There is no "X, yet Y" pattern at all.

**Sentence length.**
- 51 sentences: mean 25.7 words, median 24, SD 10.9, range 7–68.
- 4 sentences have ≤ 12 words; 7 have ≥ 35.
- The short sentences are verdicts at paragraph starts. The longest (68 words, §6¶7) packs evidence plus a nuance from the supplementary plot.

**Paragraph openings** (13 paragraphs):

| Opening type | Count | Paragraphs |
|---|---|---|
| exhibit pointer | 1 | §6¶1 |
| comparative claim with numbers | 2 | §6¶2, §6¶5 |
| baseline number | 2 | §6¶3, §6¶8 |
| why this condition is diagnostic | 1 | §6¶4 |
| expectation from the design | 1 | §6¶6 |
| bare verdict | 3 | §6¶7, §7¶2, §7¶3 |
| general claim + back-reference | 1 | §6¶9 |
| rationale for zooming in | 1 | §7¶1 |
| concession ("Despite") | 1 | §7¶4 |

**Devices that keep the prose from sounding templated:**
1. **Expectation → outcome.** "...could in principle capture it. In practice, ..." (§6¶6, p7). The surprise comes from a prediction the design made, so it does not need to be announced.
2. **Calibrated magnitude words instead of extra numbers**: "only", "very close to", "slightly worse but still very well", "somewhat" vs "much".
3. **A mechanism right after each number, with graded hedges**: "This is because", "indicates", "suggests", "seems to be due to", "may be".
4. **Concrete lexical items as evidence**: *himself*/*herself*; *is*/*are*/*swims*; the bigrams *no students* vs *most students*. The text moves from the aggregate to a case the reader can check in their head.
5. **Model–human contrasts phrased as two mechanisms, not a scoreboard**: proximity in RNNs vs syntactic status in humans; the default singular compared with child language.
6. **Candid evaluative asides.** The perplexity result is called unsatisfying for the paper's goal but expected, and an unexpected human pattern is introduced with "Incidentally".

---

## 9. Results vs Discussion split

**Kept in Results:**
- every **per-condition mechanism**:
  - unigram back-off;
  - the first-noun heuristic ruled out;
  - collocations useless for non-local dependencies;
  - interference by proximity vs by syntactic status;
  - frequency or gender bias for *herself*;
  - bigram confounds for NPIs;
  - default singular;
  - plural-if-many-nouns;
- **links to psycholinguistics** (Wagers et al. 2009; Franck et al. 2004);
- **caveats tied to a specific result** (NPI non-syntactic cues; perplexity not dissociating).

**Deferred to Discussion** (409 words, 5 paragraphs):
1. a restatement of the evaluation criterion;
2. a compression of Results into four claims, each with its implication (e.g. lexical sensitivity means representations are not fully abstract), plus an explicitly labelled **conjecture** that the MT benefit grows when data are scarce (untested);
3. a **cross-paper comparison** (Gulordava et al. 81% / 74%) and why the numbers differ;
4. a **limitation** that promotes the Results' NG-above-chance anomaly into a design flaw (the NPI pairs are not minimal at the n-gram level);
5. a **scope statement**: the paper does not advocate LSTMs; they are far from naive annotators, let alone 100%; plus the future use of the dataset.

**Pattern.** Results interprets locally and mechanistically. Discussion generalizes, compares across papers, states limitations and states what the dataset is for. Discussion introduces no new numbers of the paper's own.

---

## 10. Moves we could borrow

1. **Name the alternatives in the design section, then resolve them in Results** (p4 [1195] → p6, p8).
   - §4.1 names two heuristics a model might use: plural-if-many-nouns, and a default singular because singular is more frequent. §4.2 predicts that dropping *that* makes the task harder.
   - §6¶3 and §7¶2–3 then report exactly those heuristics.
   - *For us*: in Setup, name the competing accounts: the reader guesses from its prior, the reader abstains, the fact was lost at storage time. Results can then say "the abstention account predicts X; we observe X" instead of stacking "however".
2. **Open each comparison with the baseline as a diagnostic** (p6–7 [1197–1198]).
   - NG at chance means surface statistics cannot solve the condition. NG above chance means a confound, flagged on the spot.
   - *For us*: open each block with the no-memory, prior-only reader. Where it scores ~0 on counter-prior items, the item set is clean. Where it scores above 0, say so in that paragraph. Our "reader can guess" baseline plays the same role as their n-gram.
3. **Let the prose supply the organizing variable the table lacks** (p6 [1197]).
   - The agreement rows are read as local / non-local / local-with-distant-interference.
   - *For us*: read the 12-system table by a variable it does not print, such as memory-rich vs memory-poor, or high vs low abstention. Use run-in leads that name the group and state the finding, which goes further than their neutral heads.
4. **Claim first, number in parentheses, mechanism next** (p6).
   - Pattern: "much better than X (a: 94%; b: 100%), reflecting…" and then a "This indicates…" sentence.
   - *For us*: this replaces the "X, yet Y" template. Vary the inference verb and the hedge, and quote only anchor cells plus one worked example per pattern.
5. **Add a zoom-in case study with a breakdown table that prints the stimulus next to each row** (§7, Table 2, p8 [1199]).
   - *For us*: a minimal-pair table in which each row shows the congruent and incongruent version of one fact, with accuracy when stored vs when answered.
   - The prose then states patterns only; it does not read cells off the table.
6. **Use the reference comparison to separate mechanisms, not to keep score** (§6¶4, p6).
   - Their example: proximity in RNNs vs syntactic status in humans.
   - *For us*: if memory systems make the *same* counter-prior errors as the no-memory reader, the prior enters at answer time. Say it in one sentence that names the two mechanisms.
7. **Use a finer measure to qualify a coarse score** (Fig. A.1, p7; Figs A.2–A.3, p8).
   - Their example: the probability at the critical word is right even when the sentence-level choice is wrong.
   - *For us*: for failed counter-prior questions, show from the retrieval or memory logs that the fact was stored. "Stored, but overridden when the agent answers" is the same move, and it is our storage-vs-answer claim.
8. **Report results that undercut your motivation, briefly and with a reason** (Perplexity paragraph, p7; normalization null, p8). Give each one short paragraph that says what was expected and why the outcome is or is not a problem. Do not scatter caveats through the section.

**What not to copy:**
- neutral topic-only heads, where the PI wants findings surfaced;
- the absence of CIs and tests;
- "significantly" with no test;
- no end-of-section synthesis. Ours should close each subsection with a one-sentence takeaway.
