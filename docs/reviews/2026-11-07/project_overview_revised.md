# Prior-Controlled Memory Evaluation

When an agent answers a question correctly, how much evidence does that provide about its memory? A reader may answer from prior knowledge or other question cues even when the memory system fails to supply the relevant fact. We study this measurement problem through fixed-context answer-protocol comparisons, closed-book baselines, and controlled experiments that separately inspect stored memory and final answers.

For system s and question i, let Z_si indicate whether the context delivered to the reader contains the relevant evidence. Define D_si = P(Z_si=1), p_si = P(correct | Z_si=1), and h_si = P(correct | Z_si=0). Then

\[
\mathbb{E}[Y_{si}] = D_{si}p_{si} + (1-D_{si})h_{si}.
\]

D is an evidence-delivery rate: the evidence must be written, survive updates, and reach the reader. It is not necessarily the fraction still present in the underlying store. The equation separates correct answers with and without delivered evidence; it does not, by itself, causally attribute every answer in the first group to memory.

Using the same reader does not guarantee that the second term is equal across systems. Systems can differ in how often evidence is absent and in how the remaining context affects answering and abstention. A closed-book success rate g_i provides a useful reference, but equating missing-evidence performance in every context with g_i is an assumption to check.

## What the protocol comparison establishes

We saved system contexts and compared native answering with an instruction to give a best guess when evidence was missing. Both protocols used Qwen3-235B as the reader. On MemoryAgentBench RULER-QA1, 11 systems produced results; LangMem failed during ingestion. Eight systems answered at most 5% of the prior-resistant items under either protocol. Their native accuracies nevertheless ranged from 0.15 to 0.35.

Answer protocol substantially affected these scores without changing the saved memory. Aider's accuracy rose from 0.15 to 0.35. Across QA1 systems, native abstention was strongly associated with the gain from the forced-answer instruction (Spearman rho = 0.909). Native abstention ranged from 11% to 78%.

The instruction did not actually eliminate abstention: QA1 rates still ranged from 3% to 46%. It could also change existing answers; Mem0 1.0.11's accuracy fell from 0.35 to 0.32. Consequently, the protocol contrast cannot be interpreted as an exact count of points forfeited through abstention. The eight memory-poor systems' forced accuracies, 0.26–0.35, were broadly near the measured empty-context baseline of 0.33, but this does not prove that their memories were equally empty on every question.

The prespecified prediction that forcing answers would improve agreement between raw-accuracy and resistant-item rankings was not supported. The changes in Kendall tau were +0.016 on QA1, -0.210 on QA2, and -0.039 on LoCoMo, with all three 95% intervals including zero. These are inconclusive improvement results, not proof that rankings are random or can never improve. LoCoMo already showed high agreement under the native protocol, tau = 0.939. No pairwise rank reversal was confirmed in both directions in the saved analysis.

These results concern the implemented harness. In particular, frequent compaction creates a stress condition. A separate 64k-token trigger check substantially increased QA1 resistant-item performance for the compaction systems; the near-empty-memory examples should not be presented as general evaluations of deployed products.

## Two complementary scores

Our primary diagnostic is accuracy on empirically prior-resistant items, called CPR in the result files. These are questions answered incorrectly in all seven reference runs: six with Qwen and one with Llama, spanning prompt and decoding variants. The subset contains 46 of 100 QA1 questions and 1,091 of 1,540 answerable LoCoMo questions.

Independent empty-context checks found low residual accuracy on this subset; the largest reported one-sided bootstrap 95% upper bound across the checked benchmarks was approximately 1.1%. This supports the filter as a practical diagnostic. It does not make each selected question impossible to guess, nor guarantee resistance in every nonempty context.

Under the stronger assumption that resistant questions cannot be answered without delivered evidence, expected CPR measures successful evidence-dependent answering, mean(D_i p_i). It still depends on how well the reader uses available evidence. It is not a direct measurement of stored retention, and generalizing its ranking to all questions requires further assumptions.

The second diagnostic, the prior-corrected score, uses the full question set:

\[
\mathrm{PCS}_s =
\frac{\sum_i (Y^F_{si}-g_i)}{\sum_i(1-g_i)}
=\frac{\mathrm{Acc}^F_s-\bar g}{1-\bar g}.
\]

Here g_i is a measured no-evidence success rate for the relevant reader and evaluation conditions. Matching the baseline to the scoring prompt is essential; differences in decoding and residual abstention also need diagnostics. On a fixed shared item set, PCS is an affine transformation of forced-answer accuracy, so it does not change the ranking.

If the reader is always correct when evidence is delivered and otherwise performs exactly as it does in the matched no-evidence condition, expected PCS equals the (1-g_i)-weighted delivery rate. Interpreting it as ordinary mean delivery requires additional conditions, such as independence between delivery and guessability. Outside these conditions, PCS remains a baseline-corrected performance measure rather than an exact fraction remembered.

For example, Mem0 2.2.1 scores 0.657 on QA1 PCS and 0.696 on resistant-item accuracy. The eight memory-poor systems' PCS values range from -0.104 to +0.030. Negative estimates are diagnostically important: OpenHands' saved interval excludes zero, so these results should not all be described as statistically indistinguishable from an empty system.

## Controlled validation and its scope

The controlled study uses 432 selected item pairs, including neutral controls, in 192 simulated histories. Each history mentions eight items across four seed sessions, followed by twelve unrelated sessions. Nine memory configurations, including a full-history reference, process the same histories with two backbones: Qwen3-235B and Llama-3.3-70B, each serving as both compactor and reader.

Two model judges inspect stored memory independently of the reader's answers. Analyses use their agreed labels for retained, dropped, or changed facts. Separately, the reader answers a two-option question from the context delivered by the system. Calibration uses the checkpoints after four and twelve distractor sessions, giving 18 system–checkpoint cells per backbone.

PCS closely matches judge-coded stored retention in this setting: mean absolute error is 0.0132 for Qwen and 0.0112 for Llama, compared with 0.2051 and 0.2340 for raw accuracy. For Qwen with the Aider prompt at the final checkpoint, coded retention is zero, raw accuracy is 0.4984, and PCS is 0.0075. Thus near-half accuracy can coexist with no retained target facts in this controlled condition.

This calibration has several limits. The balanced binary design makes average guessing success close to one half: the simple correction 2 × accuracy − 1 achieves similarly small errors, 0.0117 and 0.0119. The result therefore supports correction of score scale in this regime without establishing the necessity of item-specific prior estimation or general recovery on open-answer benchmarks. Three systems retrieve from a store, so stored retention and delivered evidence are different targets. Judge agreement is a useful reference, not error-free ground truth; current human validation is incomplete.

The controlled items were selected for prior strength and immediate comprehension. Most tested rewrite conditions show small congruent–incongruent retention gaps, but universal independence is not established: one Qwen rewrite equivalence test is inconclusive, and LlamaIndex with Llama shows a positive retention gap. The scored probes also always put the congruent option first, and an order-balanced check remains pending. Prior measurement and scored answering use different prompt/decoding conditions, a limitation highlighted by the failed neutral control.

The present evidence supports a scoped evaluation claim: correct answers can conceal missing memory evidence, and protocol plus prior baselines are needed to interpret memory scores. Resistant-item performance and PCS expose different aspects of that problem, with explicit assumptions and diagnostics. The experiments do not establish a universal recovery formula for the fraction remembered or show that stored memory generally converges toward the model's prior.

Numerical provenance and corrections to the original overview are recorded in `project_overview_fact_check.md`; the S4 calibration was independently recomputed in `overview_check_recomputed.json`.
