# Our results inventory (body + appendix to-do), 2026-12-10

Source: `paper_overleaf/sections/03_results.tex` and `02_method.tex` at commit d265a04, macros resolved from `numbers.tex` and `generated/`, plus `paper_v6/APPENDIX_TODO.md`.

Role codes: H headline, M mechanism, C control/sanity, R robustness/replication, N negative/null, S scope/exception. A star (*) marks a vivid single case.

## A. How much can the reader guess (audit)
- A1 H: forced guess with empty memory: LME 13%, LoCoMo 15%, QA1 35%, QA2 43%, EventQA 45%, FC-SH 19%, FC-MH 1% (Table 1, Qwen). Llama: 18/19/42/53/48/19/2.
- A2 S: native protocol (may abstain): LoCoMo 1%, LME 4%, but QA1 35%, QA2 46%, EventQA 43%. The protocol decides whether guessing reaches the score.
- A3 C: FC-MH (counterfactual) 1%: a counter-prior benchmark behaves as a memory test should.
- A4 C: PrefEval: a memoryless default complies with 7% (built against the prior).
- (in §2) C: empty memory scores about 0 on CPA/PCS; oracle CPA 0.76 LoCoMo, 0.72 MAB; prior-resistant questions are harder even with gold evidence.

## B. Rescoring 12 systems
- B1 H: QA1: 8 of 11 systems have CPA ≤ 0.05 while raw accuracy is 0.15–0.35 (Table 2).
- B2 H*: Mem0 (update) stored nothing (its extraction prompt keeps only personal facts), so its raw 0.35 is pure guessing.
- B3 S: content-keeping systems do recall: Mem0 append-only CPA 0.70, raw retrieval 0.46.
- B4 S: LoCoMo is milder: CPA 0.05–0.52, ranking preserved (τ_b 0.94).
- B5 S: headroom: full history CPA 0.66 vs the best system's 0.52; on LME the full history falls below raw retrieval (length).
- B6 N: no confirmed rank reversal between raw accuracy and CPA (0 pairs). Raw accuracy distorts scale and attribution, not rank.
- Unused: PCS is defined in §2 and never reported in Results.

## C. A shared reader does not cancel the prior: abstention
- C1 H*: Codex vs Anthropic API: both CPA 0 on QA1, raw 0.15 vs 0.24; the reader declines 78% vs 55%.
- C2 H: gain from forcing vs native abstention: ρ 0.75 LoCoMo, 0.91 QA1, 0.93 QA2 (Figure 2).
- C3 R: second reader Llama-3.3-70B: clear on RULER, weaker on LoCoMo (appendix).
- C4 H*: Aider rises from 0.15 to 0.35 when forced; nothing it stores changes.
- C5 N: forcing does not restore a ranking by memory: Δτ +0.02 QA1, −0.21 QA2, both CIs include 0.
- C6 S: forcing is imperfect: up to 46% abstention remains.
- C7 S: LlamaIndex gains +0.09 CPA when forced (the native protocol suppresses answers even with evidence).

## D. Unanswerable questions reward forgetting
- D1 H*: a memoryless reader earns 22.8 points on the LoCoMo 5-category average.
- D2 H: Aider 0.86 on cat 5; cat-5 accuracy falls as CPA rises (ρ −0.78).
- D3 M: Youden's index rises with CPA (ρ +0.73).

## E. Minimal pairs: where the prior enters
- E1 N/H: storage: ΔR ≈ 0 for all but one system; no system keeps I more often; LlamaIndex keeps C about 7 points more often in both families.
- E2 C: compaction rarely rewrites (flip asymmetry at most 0.012); positive control: iterated retelling drifts toward C (2.1–3.6% vs 0%).
- E3 H: ΔK grows with deletion (Spearman 1.00 Qwen, 0.95 Llama); Nemori 0.01/0.05; product prompts 0.83–0.93 (Figure 3).
- E4 H*: Aider retains 0 items, yet answers 97% of C users correctly and 96% of I users with the prior.
- E5 C: option order: position bias about 0.04, present with empty memory; averaging over orders leaves the gap unchanged.
- E6 M: by memory state: deleted C answered correctly 0.95, deleted I 0.05; the answer on a deleted item matches the empty-memory answer 94–97%; a delivered I is overridden only 0.7% / 2.3%.
- E7 M: updates: a counter-prior update reverts more (gap 0.50/0.55), only when lost (0.91/0.90) vs retained (≤ 0.003).
- E8 R: weak compactor Llama-3.1-8B: no reliable prior-directed deletion (+0.04 [−0.04, 0.12]).
- E9 R: retention ordering agrees across families (ρ 0.95).
- (in §2) human pair review: 92–98% of pairs valid; excluding the rest changes nothing.

## F. Compaction frequency (robustness of B)
- F1 R: threshold-triggered compaction: 3 compactions on QA1; CPA rises from ≤ 0.04 to 0.28–0.37.
- F2 R: inflation persists: prior-answerable minus prior-resistant +0.13–0.24 (QA1), +0.49–0.64 (QA2), 13 of 14 pairs.
- F3 S: difficulty control with gold evidence: +0.02 QA1 vs +0.49 QA2, so the QA1 gap is the prior and the QA2 gap is mostly difficulty.
- F4 S: QA2 CPA stays ≤ 0.025.

## Text audit of the current §3 (computed from the source)
- 1,539 words, 12 paragraphs, 71 sentences, 69 numbers (4.3 per 100 words).
- Repeated templates:
  - "…answer none / at most 5% of the prior-resistant questions, yet their raw accuracies range / are …" appears in 3.2 ¶1 and 3.3 ¶1. It is the same contrast told twice.
  - "This is what we would expect if …" appears in 3.3 ¶1 and 3.5 ¶2.
  - "by contrast" appears twice in 3.5.
  - "therefore" ×5, "thus" ×2, sentence-adverb "then" ×2 ("On this subset, then,", "Storage, then,").
  - "X makes the pattern concrete" / "X is the clearest case".
  - Almost every paragraph ends with a thus/therefore summary sentence (a coda stem).
- Process sentences inside Results:
  - "we compare the two versions at every checkpoint where enough of both remains";
  - "we use it to make systems comparable, and leave the measurement of memory to …";
  - "we therefore compute CPA under the forced protocol";
  - "we report abstention next to every score".
