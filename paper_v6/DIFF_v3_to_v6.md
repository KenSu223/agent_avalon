# v3 → v6 逐句差异（自动生成）

`-` 是 v3 原句，`+` 是 v6 新句；`=` 表示中间有若干句没有变。

## 00_abstract

```
  = (8 sentences unchanged)
```

## 01_intro

```
  = (2 sentences unchanged)
  - Progress on such memory is measured by question answering over long histories: a memory system ingests the history and returns what it holds for each question, a fixed reader model answers, and the benchmark reports accuracy \citep{maharana-etal-2024-evaluating,wu2025longmemeval,hu2026memoryagentbench}.
  + To measure progress on such memory, benchmarks ask questions about a long history: a memory system ingests the history and returns what it holds for each question, a fixed reader model answers, and the benchmark reports accuracy \citep{maharana-etal-2024-evaluating,wu2025longmemeval,hu2026memoryagentbench}.
  = (1 sentences unchanged)
  - Consider a user who, while asking for help with an unrelated message, mentions one of two versions of the same remark:
  + Because the reader is the same for every system, accuracy is read as a measure of what each system kept.
  + A correct answer, however, does not show that the reader used the memory: when the answer is plausible, the reader can produce it from its prior alone.
  + The following case shows how this hides forgetting.
  + While asking for help with an unrelated message, a user mentions one of two versions of the same remark:
  = (2 sentences unchanged)
  - An agent that answers (1) correctly might do so not by remembering the remark but by answering what a model expects.
  = (1 sentences unchanged)
  - Asked whether big files upload faster or slower, the agent answers ``slower''.
  + Asked whether big files upload faster or slower, the agent falls back on what it expects and answers ``slower''.
  = (1 sentences unchanged)
  - Raw accuracy credits the reader's prior to the memory.
  + The correct answer to (1) comes from the reader's prior, much as natural language inference models can be right for the wrong reasons \citep{mccoy-etal-2019-right}, and raw accuracy credits it to the memory.
  = (2 sentences unchanged)
  - Three questions remain open for the benchmarks on which memory systems are actually compared.
  + Still, three questions remain open for the benchmarks on which memory systems are actually compared.
  = (3 sentences unchanged)
  - If a language model rewrites memory again and again, iterated learning predicts that its content drifts toward the model's prior \citep{griffiths2007language,zhu2024eliciting}.
  - If facts are instead lost evenly, the prior can enter only later, when the agent reconstructs a missing fact as it answers \citep{bartlett1932remembering}.
  - The two accounts call for different memory designs, and accuracy cannot tell them apart.
  - To answer them, we separate what the reader can guess from what memory must supply, in two steps (\S\ref{sec:method}).
  + The third question matters because two accounts predict the same loss on unexpected facts but call for different memory designs.
  + Under an iterated-learning account, a language model that rewrites memory again and again pulls the stored content toward its prior \citep{griffiths2007language,zhu2024eliciting}.
  + Under a reconstructive account, compaction loses facts evenly, and the prior enters only later, when the agent reconstructs a missing fact as it answers \citep{bartlett1932remembering}.
  + Accuracy alone cannot tell the two apart.
  + To answer these questions, we separate what the reader can guess from what memory must supply (\S\ref{sec:method}).
  = (1 sentences unchanged)
  - We then rescore 12 memory systems on the questions the reader cannot guess and correct their scores on all questions for guessing, under a common protocol that forces an answer; unanswerable questions are scored separately.
  + With these estimates we rescore 12 memory systems on the questions the reader cannot guess and correct their scores on all questions for guessing, under a common protocol that forces an answer; unanswerable questions are scored separately.
  = (1 sentences unchanged)
  - An agent that answers an I item from its prior is guaranteed to be wrong, so the I version turns a loss that the C version hides into a specific wrong answer rather than a lower average.
  + Because an agent that answers an I item from its prior is guaranteed to be wrong, the I version turns a loss that the C version hides into a specific wrong answer rather than a lower average.
  = (4 sentences unchanged)
  - \end{enumerate} Overall, our results show that a benchmark built from plausible facts measures the reader as much as the memory, and that it cannot see the facts an agent most needs to keep: those about its user that defy expectation.
  - An agent that loses them falls back on population defaults, a small-scale case of the homogenization studied as knowledge collapse \citep{peterson2025knowledge}.
  + \end{enumerate} On RULER-QA1, guessing still lifts raw scores when systems compact less often (\S\ref{sec:robust}).
  + Overall, our results show that a benchmark built from plausible facts measures the reader as much as the memory.
  + What it misses are the unexpected things a user tells an agent, and an agent that loses them falls back on population defaults, a small-scale case of the homogenization studied as knowledge collapse \citep{peterson2025knowledge}.
```

## 02_method

```
  = (5 sentences unchanged)
  - The second term is the reader answering from its prior; with an empty memory we call it the question's \emph{guess rate} $g$.
  - Comparing systems with a shared reader assumes that the second term is the same for every system.
  - That holds only if the reader guesses at rate $g$ whatever the context, and if delivery is unrelated to $g$; neither holds by design.
  + The second term, however, is the reader answering from its prior; with an empty memory we call it the question's \emph{guess rate} $g$.
  + Comparing systems with a shared reader assumes that this second term is the same for every system.
  + That would require two conditions: the reader guesses at rate $g$ whatever context a system returns, and delivery is unrelated to $g$.
  + Neither holds by design.
  = (1 sentences unchanged)
  - Delivery may also depend on $g$, as an iterated-learning account of repeated rewriting predicts \citep{griffiths2007language}.
  + And if repeated rewriting by a model keeps plausible facts more often than implausible ones, as an iterated-learning account predicts \citep{griffiths2007language}, delivery itself depends on $g$.
  = (1 sentences unchanged)
  - A question is \emph{prior-resistant} if none of seven reference answers is correct: six closed-book answers from the reader under varied prompts and samples, and one from a model of another family (Appendix~\ref{app:guess}).
  - The remaining answerable questions are \emph{prior-answerable}; a system's accuracy on them minus its accuracy on the prior-resistant questions is the \emph{inflation} of its score by the prior.
  - \paragraph{Answering protocols.} We use two protocols.
  - Under the \emph{native} protocol the reader may say that it does not know.
  - The \emph{forced} protocol adds that, if the memory lacks the answer, the reader must give its best guess (Appendix~\ref{app:prompts}).
  + To isolate the questions that the reader cannot answer without memory, we call a question \emph{prior-resistant} if none of seven reference answers is correct: six closed-book answers from the reader under varied prompts and samples, and one from a model of another family.
  + Requiring all seven to fail makes this set conservative (Appendix~\ref{app:guess}).
  + The remaining answerable questions are \emph{prior-answerable}, and a system's accuracy on them minus its accuracy on the prior-resistant questions is the \emph{inflation} of its score by the prior.
  + \paragraph{Answering protocols.} Because systems' contexts differ in how often they make the reader decline, we evaluate every system under two protocols that differ in one instruction (Appendix~\ref{app:prompts}).
  + Under the \emph{native} protocol the reader may say that it does not know; the \emph{forced} protocol adds that, if the memory lacks the answer, the reader must give its best guess.
  = (1 sentences unchanged)
  - \paragraph{Scores.} \emph{Counter-prior accuracy} (\cpa{}) is accuracy under the forced protocol on the prior-resistant questions.
  + \paragraph{Scores.} From these pieces we build two scores for answerable questions.
  + \emph{Counter-prior accuracy} (\cpa{}) is accuracy under the forced protocol on the prior-resistant questions.
  = (1 sentences unchanged)
  - The \emph{prior-corrected score} uses every answerable question:
  + Because \cpa{} uses only part of the benchmark, the \emph{prior-corrected score} uses every answerable question and subtracts each question's guess rate:
  = (1 sentences unchanged)
  - An empty memory scores 0 in expectation and a memory with which every answer is correct scores 1, as in the classical correction for guessing \citep{frary1988formula}.
  - If guessing does not depend on the context, \pcs{} equals the delivery rate, weighted toward questions that are hard to guess.
  - Unanswerable questions are scored apart, under the native protocol, with Youden's index \citep{youden1950index}: the abstention rate on unanswerable questions minus that on answerable ones.
  - A system that declines everywhere thus scores near zero.
  + An empty memory scores 0 in expectation and a memory with which every answer is correct scores 1, as in the classical correction for guessing \citep{frary1988formula}; if guessing does not depend on the context, \pcs{} equals the delivery rate, weighted toward questions that are hard to guess.
  + Unanswerable questions need a different treatment, since declining is the right response to them.
  + We score them separately, under the native protocol, with Youden's index \citep{youden1950index}: the abstention rate on unanswerable questions minus that on answerable ones, so that a system that declines everywhere scores near zero.
  = (3 sentences unchanged)
  - A reader given only the gold evidence reaches a \cpa{} of \cprOracleLocomo{} and \cprOracleMab{} on the latter two, so a low \cpa{} reflects missing memory.
  - The prior-resistant questions are also harder: with the gold evidence, the reader is \xDiffGapLocomo{} and \xDiffGapMab{} more accurate on prior-answerable ones, so part of any inflation reflects difficulty.
  - In the controlled study below, \pcs{} tracks judge-coded retention more closely than raw accuracy does (Appendix~\ref{app:checks}).
  - \subsection{Counter-prior minimal pairs} \label{sec:pairs} Benchmark questions differ in content and difficulty, so we also hold the question fixed.
  - Each minimal pair is one slot with two values (Figure~\ref{fig:example}): the \emph{congruent} version C agrees with the reader's prior, and the \emph{incongruent} version I contradicts it.
  + A reader given only the gold evidence reaches a \cpa{} of \cprOracleLocomo{} on LoCoMo and \cprOracleMab{} on MemoryAgentBench, so a low \cpa{} reflects missing memory rather than unanswerable questions.
  + The prior-resistant questions are, however, harder even with the gold evidence: the reader is \xDiffGapLocomo{} more accurate on prior-answerable questions on LoCoMo and \xDiffGapMab{} on MemoryAgentBench.
  + Part of any inflation therefore reflects difficulty, which we separate by subset in \S\ref{sec:robust}.
  + In the controlled study below, \pcs{} also tracks judge-coded retention more closely than raw accuracy does (Appendix~\ref{app:checks}).
  + \subsection{Counter-prior minimal pairs} \label{sec:pairs} Benchmark questions differ in content and difficulty, which makes it hard to see where in the memory lifecycle the prior enters.
  + To hold the question fixed, we write minimal pairs.
  + Each pair is one slot with two values (Figure~\ref{fig:example}): the \emph{congruent} version C agrees with the reader's prior, and the \emph{incongruent} version I contradicts it.
  = (3 sentences unchanged)
  - The \emph{retention gap} $\Delta R$ is the share of C items retained minus the share of I items retained.
  - The \emph{belief gap} $\Delta K$ is the share of C users answered with C minus the share of I users answered with I.
  + From these labels and answers we compute two gaps, both defined so that a pull toward the prior is positive.
  + The \emph{retention gap} $\Delta R$ is the share of C items retained minus the share of I items retained; the \emph{belief gap} $\Delta K$ is the share of C users answered with C minus the share of I users answered with I.
  + The two gaps separate the accounts of \S\ref{sec:intro}.
  = (21 sentences unchanged)
```

## 03_results

```
  = (1 sentences unchanged)
  - Forced to guess, it is expected to answer a large, benchmark-dependent share of questions (Table~\ref{tab:audit}), from \gLmePct{} of LongMemEval to \gEventqaPct{} of EventQA, and Llama's single draw guesses at similar or slightly higher rates.
  + Forced to guess, it answers on average a large, benchmark-dependent share of questions (Table~\ref{tab:audit}), from \gLmePct{} of LongMemEval to \gEventqaPct{} of EventQA, and Llama's single draw guesses at similar or slightly higher rates.
  = (5 sentences unchanged)
  - These results suggest that a benchmark rewards guessing to the extent that its answers are plausible and its protocol lets the reader answer anyway.
  - \subsection{On RULER-QA1, most memory scores are guesses} \label{sec:rescore} [FLOAT] Our primary observation is that on RULER-QA1 most memory scores are guesses (Table~\ref{tab:rescore}).
  + A benchmark thus rewards guessing to the extent that its answers are plausible and its protocol lets the reader answer anyway.
  + \subsection{On RULER-QA1, most memory scores are guesses} \label{sec:rescore} [FLOAT] If the reader answers this much without memory, part of every memory score may be guessing, and rescoring the systems shows how large that part is (Table~\ref{tab:rescore}).
  + Our primary observation is that on RULER-QA1 most memory scores are guesses:
  = (2 sentences unchanged)
  - Only the systems that keep the document's content, Mem0 (append-only) and raw retrieval, answer many prior-resistant questions.
  - These results indicate that, on this subset, raw accuracy ranks systems that store almost nothing by something other than memory; \S\ref{sec:abstention} shows what it is.
  - The summaries are near-empty partly because they are compacted after every chunk; less frequent compaction raises their \cpa{} but keeps the inflation (\S\ref{sec:robust}).
  + Only the systems that keep the document's content answer many prior-resistant questions:
  + Mem0 (append-only) reaches \xMemQaOneCpa{} and raw retrieval \xRagQaOneCpa{}.
  + On this subset, then, raw accuracy ranks systems that store almost nothing by something other than memory, and \S\ref{sec:abstention} identifies what that is.
  + One reason the summaries are near-empty is that they are compacted after every chunk; \S\ref{sec:robust} shows that compacting less often raises their \cpa{}, while on RULER-QA1 the inflation remains.
  = (1 sentences unchanged)
  - \cpa{} orders the systems much as raw accuracy does (Kendall's $\tau_b=\xTauLocomoA{}$).
  - The absolute scores still hide how far memory falls short of full recall.
  + \cpa{} ranges from \xCodexLocomoCpa{} for Codex to \xRagLocomoCpa{} for raw retrieval and orders the systems much as raw accuracy does (Kendall's $\tau_b=\xTauLocomoA{}$).
  + Even where the ranking holds, the absolute scores hide how far memory falls short of full recall.
  = (1 sentences unchanged)
  - \subsection{Abstention, not memory, separates memory-poor systems} \label{sec:abstention} [FLOAT] If a shared reader cancelled the prior, systems with equally empty memories would score alike.
  - We find that they do not.
  + \subsection{Abstention, not memory, separates memory-poor systems} \label{sec:abstention} [FLOAT] The spread among near-empty systems in Table~\ref{tab:rescore} raises the question of what separates them.
  + If a shared reader cancelled the prior, systems with equally empty memories would score alike.
  + They do not.
  = (3 sentences unchanged)
  - These results are what we would expect if raw differences among memory-poor systems reflect how the reader responds to their contexts, not what the contexts contain.
  + This is what we would expect if raw differences among memory-poor systems reflect how the reader responds to their contexts, not what the contexts contain.
  = (1 sentences unchanged)
  - We find that this does not restore a ranking by memory.
  - Replacing the native protocol with the forced one does not bring the ranking by raw accuracy closer to the ranking by \cpa{}:
  + Forcing, however, does not restore a ranking by memory.
  + Replacing the native protocol with the forced one leaves the ranking by raw accuracy no closer to the ranking by \cpa{}:
  = (1 sentences unchanged)
  - Once forced, the memory-poor systems all guess on the questions the reader can answer, and their scores converge.
  - Forcing therefore removes the abstention confound but cannot separate delivery from guessing.
  - We use it to make systems comparable, not as a measure of memory; that requires scoring the prior-resistant questions.
  - Forcing is also imperfect: under the forced protocol the reader still declines up to \xAbstFQaOneHi{} of RULER-QA1 questions for one system, so we report abstention next to every score.
  - Raw accuracy does not overturn rankings.
  - None of the pairwise rank changes between raw accuracy and \cpa{} is confirmed, in the sense that both differences' intervals exclude zero in opposite directions (Appendix~\ref{app:prereg}).
  + Once forced, the memory-poor systems all guess on the questions the reader can answer, so their scores converge instead of separating by memory.
  + Forcing therefore removes the abstention confound but cannot separate delivery from guessing; we use it to make systems comparable, and leave the measurement of memory to the prior-resistant questions.
  + Because forcing is also imperfect (the reader still declines up to \xAbstFQaOneHi{} of RULER-QA1 questions for one system), we report abstention next to every score.
  + Although raw accuracy misstates how much each system remembers, it does not overturn rankings: none of the pairwise rank changes between raw accuracy and \cpa{} is confirmed, meaning that no pair of systems clearly swaps places (Appendix~\ref{app:prereg}).
  = (4 sentences unchanged)
  - \subsection{Unanswerable items reward forgetting} \label{sec:unans} LoCoMo's unanswerable category inverts the problem.
  - We pose these questions open-ended and credit abstention, so a memoryless reader earns \xLocomoFreePoints{} points when all five categories are averaged.
  - We find that the systems that remember least score highest on this category:
  + \subsection{Unanswerable items reward forgetting} \label{sec:unans} LoCoMo's unanswerable category inverts the problem: there, declining is the right response, so forgetting can raise a score.
  + We pose these questions open-ended and credit abstention, and a memoryless reader then earns \xLocomoFreePoints{} points when all five categories are averaged.
  + Among memory systems, those that remember least score highest on this category:
  = (3 sentences unchanged)
  - \subsection{Compaction deletes both versions alike; the prior answers in their place} \label{sec:controlled} [FLOAT] One way the prior could enter is through storage: compaction might rewrite memory toward it.
  - If so, the retention gap $\Delta R$ would be positive, or I items would be flipped into C.
  + \subsection{Compaction deletes both versions alike; the prior answers in their place} \label{sec:controlled} [FLOAT] So far we have seen that the prior inflates benchmark scores; the minimal pairs let us ask where in the memory lifecycle it enters.
  + One possibility is storage: compaction might drop incongruent facts more often or rewrite them toward the prior, which would make $\Delta R$ positive or flip I items into C.
  = (2 sentences unchanged)
  - We note one exception:
  + One system departs from this pattern:
  = (1 sentences unchanged)
  - The pairs can elicit rewriting toward the prior: when a model retells them across generations, I versions turn into C in \xVthreeLo{}--\xVthreeHi{} of cases and C into I in \xVthreeRev{}, although only retelling from a gist yields an interval that excludes zero.
  - Production compaction prompts almost never do this.
  - How much a system deletes depends on the model, but systems rank alike in retention across the two families ($\rho=\rhoRetFam{}$).
  + The absence of drift is not due to weak stimuli: when a model retells the same pairs across generations, I versions turn into C in \xVthreeLo{}--\xVthreeHi{} of cases and C into I in \xVthreeRev{}, although only retelling from a gist yields an interval that excludes zero.
  + The compaction prompts used in products almost never rewrite facts this way.
  + How much a system deletes depends on the model, but systems rank alike in retention across the two families ($\rho=\rhoRetFam{}$), and a weaker memory model, Llama-3.1-8B, shows no reliable prior-directed deletion either (Appendix~\ref{app:controlled}).
  = (3 sentences unchanged)
  - Aider's agent answers C users correctly and I users with the prior.} Breaking answers down by memory state locates the prior at read time.
  + Aider's agent answers C users correctly and I users with the prior.} With storage ruled out, a breakdown of the answers by memory state locates the prior at read time.
  = (1 sentences unchanged)
  - \pending{when a stated value is later changed to one that contradicts the prior, the agent reverts to the old value more often than for an update that agrees with the prior, by \ldots{} with Qwen and \ldots{} with Llama.} \subsection{Less frequent compaction raises memory but not the inflation} \label{sec:robust} Throughout, summary systems compact after every chunk, far more often than products, which compact when the context grows long.
  + \pending{when a stated value is later changed to one that contradicts the prior, the agent reverts to the old value more often than for an update that agrees with the prior, by \ldots{} with Qwen and \ldots{} with Llama.} \subsection{Compacting less often raises memory; on RULER-QA1 the inflation remains} \label{sec:robust} The near-empty summaries above come partly from our schedule: summary systems compact after every chunk, far more often than products, which compact when the context grows long.
  = (1 sentences unchanged)
  - Each summary system then compacted RULER-QA1 \xThrCompactionsQaOne{} times, and its \cpa{} rose from at most \xThrChunkCprMax{} to between \thrCprMin{} and \thrCprMax{}: the near-empty summaries of Table~\ref{tab:rescore} are largely a product of frequent compaction.
  - We observe the inflation again.
  - Accuracy on prior-answerable questions still exceeds accuracy on prior-resistant ones, by \xInflGapQaOneLo{} to \xInflGapQaOneHi{} on RULER-QA1 and \xInflGapQaTwoLo{} to \xInflGapQaTwoHi{} on RULER-QA2, with intervals excluding zero in \inflPairs{} of \xInflConfigs{} system--subset pairs.
  - We note one exception, Codex on RULER-QA1, whose interval includes zero.
  - On RULER-QA2, \cpa{} stays at most \xThrQaTwoCpr{}, and the abstention effect holds when systems under both triggers are pooled ($\rho=\xRThreeQaOne{}$ on RULER-QA1 and \xRThreeQaTwo{} on RULER-QA2).
  - A weaker memory model, Llama-3.1-8B, shows no reliable prior-directed deletion either (Appendix~\ref{app:controlled}).
  + Each summary system then compacts RULER-QA1 \xThrCompactionsQaOne{} times, and its \cpa{} rises from at most \xThrChunkCprMax{} to between \thrCprMin{} and \thrCprMax{}, so the near-empty summaries of Table~\ref{tab:rescore} are largely a product of frequent compaction.
  + Accuracy on prior-answerable questions still exceeds accuracy on prior-resistant ones, by \xInflGapQaOneLo{} to \xInflGapQaOneHi{} on RULER-QA1 and \xInflGapQaTwoLo{} to \xInflGapQaTwoHi{} on RULER-QA2, with intervals excluding zero in \inflPairs{} of \xInflConfigs{} system--subset pairs (the exception is Codex on RULER-QA1).
  + How much of this gap comes from the prior depends on the subset.
  + Given only the gold evidence, the reader is \vDiffGapQaOne{} more accurate on prior-answerable questions of RULER-QA1 but \vDiffGapQaTwo{} more accurate on those of RULER-QA2.
  + On RULER-QA1 the remaining gap therefore reflects the prior; on RULER-QA2 difficulty accounts for most of it, and \cpa{} stays at most \xThrQaTwoCpr{}.
  + The abstention effect also holds when systems under both triggers are pooled ($\rho=\xRThreeQaOne{}$ on RULER-QA1 and \xRThreeQaTwo{} on RULER-QA2).
```

## 04_discussion

```
  = (1 sentences unchanged)
  - The problem is easy to build in.
  - Plausible facts are easy to write and easy to judge, and benchmark content is increasingly written by models:
  + The problem is easy to build in, because plausible facts are easy to write and easy to judge, and because benchmark content is increasingly written by models:
  = (2 sentences unchanged)
  - We suggest five practices.
  + Scoring them differently comes down to five practices.
  = (2 sentences unchanged)
  - (3)~Report each system's native abstention rate.
  - (4)~Score unanswerable questions apart, for instance with Youden's index.
  + (3)~Report each system's native abstention rate, so that a reluctance to guess is not mistaken for a lack of memory.
  + (4)~Score unanswerable questions apart, for instance with Youden's index, rather than averaging them into a headline score.
  = (6 sentences unchanged)
  - Our results thus point to a disconnect between what memory stores, which is blind to the prior, and what the agent answers, which is not.
  = (1 sentences unchanged)
  - A natural response is to make compaction more faithful, so that it never rewrites a fact toward the prior.
  + This changes where memory design should look.
  + A natural response to the prior's influence is to make compaction more faithful, so that it never rewrites a fact toward the prior.
  = (3 sentences unchanged)
  - Nemori, which stores what the model fails to predict \citep{nan2025nemori}, kept every item in our setting.
  + Designs that store what the model fails to predict come closer to that account, and one of them, Nemori \citep{nan2025nemori}, kept every item in our setting.
  = (3 sentences unchanged)
  - \subsection{Users who defy expectation} \label{sec:users} When a counter-expectation fact is lost, the agents we studied answer with the population default rather than with what the user said.
  + \subsection{Users who defy expectation} \label{sec:users} This asymmetry has a cost for individual users.
  + When a counter-expectation fact is lost, the agents we studied answer with the population default rather than with what the user said.
  = (5 sentences unchanged)
```

## 05_related

```
  = (12 sentences unchanged)
  - Abstention \citep{wen-etal-2025-know} enters through the native protocol.
  + Abstention \citep{wen-etal-2025-know} matters here through the native protocol: it decides whether an empty context leads to a decline or to a guess from the prior (\S\ref{sec:abstention}).
  = (2 sentences unchanged)
```

## 06_conclusion

```
  - \section{Conclusion} \label{sec:conclusion} In this work, we asked how much of an agent memory score is memory.
  - Raw accuracy counts the reader's guesses as memory, in shares that differ across benchmarks and, through abstention, across systems; scoring the questions that the reader cannot guess separates the two.
  + \section{Conclusion} \label{sec:conclusion} Raw accuracy on agent memory benchmarks mixes what a memory system kept with what a reader model can guess from its prior, in shares that differ across benchmarks and, through abstention, across systems.
  + Scoring the questions that the reader cannot guess separates the two.
  = (1 sentences unchanged)
  - Overall, our results indicate that memory benchmarks need questions that the prior cannot answer, because those are the facts about its users that an agent most needs to keep.
  + Memory benchmarks therefore need questions that the prior cannot answer; otherwise the facts that set a user apart from the average stay out of view.
```
