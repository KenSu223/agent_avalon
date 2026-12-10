# PIPELINE_STATUS

Unattended ARIS run. Started 2026-10-06. Branch `memory-prior-paper`.
Settings: effort balanced, assurance conference-ready, AUTO_PROCEED true, human checkpoint false, venue ACL.

## Stage ledger

| Stage | Status | Notes |
|---|---|---|
| /research-refine | **done** | 5 rounds w/ GPT-5.6-Sol xhigh. 6.4 -> 8.6 -> 9.1 -> 8.9 -> **9.5 READY**. Output: `refine-logs/FINAL_PROPOSAL.md` |
| /experiment-plan | **done** | `refine-logs/EXPERIMENT_PLAN.md`, 11 blocks, 6 milestones, ~$40 projected |
| /experiment-bridge M0 instrument | **done** | regexes tightened, distractors scrubbed, coder unit + metamorphic tests pass |
| /experiment-bridge M1 priors | **done** | compactor-side Bradley-Terry, split-half rho 0.948 |
| /experiment-bridge M2 dev pilot | **done** | operating point B=150 T=1.0 frozen; O3 calibrated to 60 slots; coding kappa 0.854 |
| claim-selection (was go/no-go) | **done** | adequacy met at B=150 only; see D10 |
| /experiment-bridge M3 E-SHIFT | **done** | BOUNDARY EVIDENCE: -4.0 pp, 95% CI [-12.2,+4.3], effects >=15.9 pp excluded |
| /experiment-bridge M4 main chains | **done** | dose-response flat (+0.48 pp/log-odds, CI [-2.8,+3.9]); O4-O1 = +20.6 pp |
| /experiment-bridge M5 diagnostics + prefs | **done** | null replicates on llama3.3-70b, local 8B, T=0; preferences anti-homogenise |
| figures + paper draft | **done** | 5 figures, 3 tables, 8-page ACL body compiles |
| /auto-review-loop | **done** | 3 rounds, GPT-5.6-Sol xhigh. 4/10 -> 6/10 -> **8/10 ready** |
| /paper-writing — venue ACL | **done** | `paper/main.pdf`, 8-page body + limitations + references + appendices |
| citation audit | **done** | all 23 references verified against arXiv / ACL Anthology / publisher records on 2026-10-06 |
| go/no-go | pending | |
| /experiment-bridge (full) | pending | |
| /auto-review-loop | pending | |
| /paper-writing | pending | |

## Infrastructure (checked at start)
- Bedrock budget proxy up. Spend $0.0001 / cap $140.
- vLLM `local:qwen3-8b` up at 127.0.0.1:8001. logprobs verified via `score_continuations`.

## Decisions log

**D1 (infra).** The Codex MCP reviewer was broken on arrival: `/home/ubuntu/.local/bin/codex-code-mode-host`
was a dangling symlink to a removed VS Code extension build. Repointed it at the installed
`openai.chatgpt-26.930.51102-linux-x64` host. That cleared "host is missing" but exposed a protocol mismatch
(`unknown field code_mode_host_duration_ns`) between the Sept-30 host and the Aug-29 `codex` CLI, so the
reviewer has **no file access**. Workaround: every review round is run with the material **inlined in the
prompt**. Verified the model itself answers normally. No other file outside the worktree was touched.

**D2 (scope, from review round 1).** Deleted the external-validity datasets (MemoryAgentBench
FactConsolidation, CounterFact) and the Aider-style decay operator. They do not manipulate the causal
variable, so they cost pages and calls without supporting the claim.

**D3 (design, from review round 1).** Added **E-SHIFT**, a same-item prior manipulation: the target sentence
and its value are held fixed and only a value-free contextual base-rate frame changes. This is now the
headline causal evidence; the graded minimal-pair dose-response is demoted to *ecological* evidence.

**D4 (theory correction).** The original "stationary distribution = prior" claim is formally wrong once
deletion is near-absorbing. Replaced by a value-level copy/drop/replace kernel over measured-prior-rank
states, with the claim stated about the **quasi-stationary distribution conditional on survival**. The
thesis survives; the overclaim does not.

**D5 (prior measurement).** The dose is now measured on the **compactor itself** via randomized-order
pairwise choice fitted with Bradley-Terry. Local Qwen3-8B logprobs are demoted to a robustness check and the
small-model contrast, because an 8B model's prior is not a 235B model's prior.

**D6 (PI directive 2 vs reviewer drift warning).** The reviewer asked to delete the multi-agent null-result
fallback as unfalsifiable drift. CLAUDE.md makes it a standing PI directive, which overrides. Reconciled:
the fallback stays a *project* contingency, but a clean null is written up and submitted as a scoped boundary
result for *this* paper, the claim-selection criteria are preregistered and reported either way, and the
multi-agent direction would be a separate paper. The reviewer withdrew the objection.

**D8 (infrastructure, cross-model code review).** GPT-5.6-Sol xhigh reviewed the measurement code
before any confirmatory spend and found real bugs that could have manufactured the predicted result:
(i) the coder let regex coverage veto a blind judge's RETAINED, so levels with richer format
coverage would be scored as retained more often; (ii) over-budget rewrites were prefix-truncated,
which censors by position, applies only to rewriting operators, and destroyed line structure in the
carried state; (iii) O6 pins were requested of the model rather than enforced; (iv) snapshots logged
raw generation length instead of carried-state length, so capacity matching would have targeted the
wrong number. All fixed; see commit c9f741d.

**D9 (frames).** The first frame generator produced only 9/39 usable manipulations. Rewriting the
prompt to describe *the system the fact is about* (rather than Sam's generic role) and drawing 14
drafts per family raised this to 26/35. Draft selection happens on elicitation Half A and the
reported shift comes from the independent Half B, so selecting the strongest draft cannot inflate
the result.

**D10 (the strong compactor barely compresses at normal budgets).** The dev sweep shows
`qwen3-235b` retains 97.5-100% of seeded items at k=10 under B=300 and B=600 word budgets. The
prespecified empirical adequacy condition (O1 retention at least 10 pp below the O7 access ceiling
and inside [0.10, 0.90]) is met **only at B=150**, which was therefore selected. This is itself a
reportable result and directly answers the *Faithful, Not Corrective* counter-evidence: the effect
has a compression regime, and we state what it is rather than quietly tuning until something appears.

**D11 (loss is deletion, not corruption).** Of 16,200 coded dev cases, 10,981 are RETAINED, 4,892
DROPPED and only **7** CHANGED. For this compactor at this regime the *selection* channel does
essentially all the work and the *rewriting* channel almost none. That makes the round-1 reframe from
"memory converges to the prior" to "prior-shaped selective survival" not just a correctness fix but
the empirically right description, and it means the C5 replacement-direction claim has almost no
events to test -- which will be reported as a scoped null rather than hidden.

**D12 (amendment A4: endpoint changed on dev data).** Binary retention at k=10 discards eight ninths
of each E-SHIFT trajectory; its dev minimum detectable effect is 37.8 pp. The survival fraction over
all nine checkpoints gives 15.9 pp at identical cost and is the quantity the claim is about. The
endpoint was changed on dev data **before any confirmatory E-SHIFT trajectory was run**, binary@k=10
is kept as a secondary endpoint, and the operative SESOI is frozen at X=15.9 pp. Power at the
original 8 pp target is 0.32; reaching 0.80 would need roughly 60 eligible families, which is a
follow-up rather than something to search for after seeing the data.

**D7 (rigour).** Fact families split dev F01-F12 / confirmatory F13-F40 (preferences P01-P06 / P07-P20).
All operating-point choices are made on dev families only and frozen into `FROZEN_PROTOCOL.md` with a commit
hash before any confirmatory family is touched. "go/no-go" renamed **claim-selection criteria**, since the
paper is submitted under either outcome.

## Bedrock spend
$2.49 of $140 (see COST_LOG.md). Projected total ~$40.

## Key measured numbers so far
- **Coder validation**: strict per-level regex recognition 0.973-0.993 (spread 0.020); every
  unrecognised variant is routed to the blind judges rather than mis-coded. The coder therefore
  cannot itself produce a retention-vs-surprise gradient.
- **Prior (P1, compactor-side pairwise Bradley-Terry)**: split-half Spearman mean 0.948, 97% of
  families >= 0.7; within-family log-odds range mean 5.12.
- **P1 vs local Qwen3-8B logprobs**: Spearman 0.55 only. Measuring the dose on the compactor rather
  than transferring it from the small model was therefore load-bearing, not cosmetic.
- **Designed level order is wrong often**: the designed L1 is the measured modal level in only
  19 of 36 five-level families, which is why the analysis uses measured surprise as a continuous
  variable rather than the designed rank.
- **E-SHIFT manipulation works**: 26/35 families eligible (r=0.74) at a >=0.5 log-odds threshold on
  elicitation Half A; achieved shift on the INDEPENDENT Half B is +2.63 log-odds on average, and
  26/26 are in the predicted direction. 18 of the eligible families are confirmatory, 8 are dev.
- **Protocol v2**: asking for 80% of the word cap and enforcing the cap cut hard trims from 8.2 to
  1.2 per 21-step trajectory. Trimming drops trailing lines, which censors by position and applies
  only to the rewriting operators, so leaving it high would have risked manufacturing both the
  gradient and the operator interaction.

## Headline results (all traceable to results/*.json)

| claim | outcome |
|---|---|
| **C1** prior-fit *causes* loss (E-SHIFT) | **BOUNDARY EVIDENCE**. -4.0 pp, 95% CI [-12.2, +4.3]; effects >=15.9 pp excluded. Frame control +1.5 pp, equivalent to 0. |
| **C2** graded dose-response | **flat**. +0.48 pp per log-odds, CI [-2.78, +3.93], over an IQR of 3.35 log-odds. Terciles 70.5 / 73.4 / 72.0. |
| **C3** operator specificity | interaction -1.44, CI [-7.01, +3.90]; the O3 equivalence test does not clear its margin, so reported as inconclusive. |
| **positive finding** | **iteration, not compression, is the mechanism**: O4 (rewrite from raw sessions) 92.6% vs O1 (rewrite own memory) 72.0% at k=10, +20.6 pp CI [+5.4, +35.6]; at k=20, 88.9% vs 48.0%. |
| **C5** replacement direction | only 26 CHANGED of 32,076 coded cases (0.08%); 4 usable events. Reported as a scoped null: loss is **deletion, not corruption**. |
| **C6** kernel | TVD 0.177 at k=10 vs 0.201 constant-hazard baseline; gain +0.024. Deletion near-absorbing (3.2% regeneration). |
| **C7** mitigation | the **deployed** Codex anti-drift prompt gives +22.2 pp CI [+9.5, +35.5]; **surprise-pinning is net harmful** (-14.0 pp) and indistinguishable from token-matched random pinning. |
| **A1** preferences | **anti-homogenisation**: non-default preferences survive 74.3% vs 53.4% for default-matching ones at k=20 (+20.8 pp). Stored profiles get *more* distinctive. |
| robustness | every surprise slope CI contains zero on llama3.3-70b, local qwen3-8b and at T=0. |

## Review outcome

| Round | Score | Verdict | What changed |
|---|---|---|---|
| 1 | 4/10 | not ready | Nine findings. Two new runs (capacity-matched prior-blind control; blind frame-parity check) and a full sensitivity suite. |
| 2 | 6/10 | almost | Seven findings. Title de-dichotomised, bounds restated one-sided, ANCHOR rescoped, within-family preference contrast. |
| 3 | **8/10** | **ready** | Three minor corrections. "I see no remaining scientific blocker." |

**The single most consequential review outcome** was the frame-parity check in round 1. It showed
that our own E-SHIFT frames move the target's judged importance (-0.69, CI [-1.36,-0.03]) and
authority (-0.50, CI [-0.84,-0.16]) as well as expectation, in the direction that would depress
retention in the expected-value arm. The paper therefore reports C1 as bounding a *compound context
manipulation*, not as isolating prior-fit, and calls it an informative failed test rather than a
refutation of the mechanism. That is a weaker claim than the one we set out to make, and it is the
honest one.

**Two errors the review caught in my own work**, both corrected: I had asserted that ANCHOR's extra
trimming "works against it" without checking (more trimming is in fact associated with *higher*
retention), and I had quoted a bootstrap mean where a confidence-interval upper bound belongs.

## Final artifacts
- Paper: `paper/main.pdf` (8-page ACL body + Limitations + References + 6 appendices)
- Frozen protocol: `FROZEN_PROTOCOL.md` / `results/FROZEN_PROTOCOL.json`
- Review log: `review-stage/AUTO_REVIEW.md`
- Every number in the paper is generated into `paper/numbers.tex` by `src/make_paper.py` from files
  in `results/`; no result number is typed by hand anywhere in the prose.
- Human-validation sample archived unused in `human_validation/` per PI directive 4.

## 2026-11-06: independent project and dataset review

The current research direction is the PCME evaluation paper in `paper_v2/`; the earlier ledger above describes the original prior-drift study. Current project context is in `STATUS.md` and `PLAN.md`.

- Completed a source-based review of the current manuscript, dataset construction, saved results, and related primary literature. Report: `docs/reviews/2026-11-06/project_dataset_review.md`; offline audit: `audit_current_dataset.py` and `dataset_audit.json` in that directory. Five role-separated assessments are retained, with their execution/validation limits disclosed in the report.
- Independently verified 724 candidates, 504 final pairs, and the 432-pair S4 subset (only 10 neutral controls). All 504 pairs place C first in the explicit options; the registered order-check results remain absent from this checkout.
- Recomputed calibration MAE: measured-prior PCS 0.01320 (Qwen) / 0.01120 (Llama); fixed `2*accuracy-1` baseline 0.01174 / 0.01195 on the same cells. This limits what balanced-binary calibration establishes about the prior estimator; it is not a statistical equivalence claim.
- Review judgment: promising evaluation/audit contribution requiring substantive validity and scope repairs; the current dataset is a controlled diagnostic, not established evidence for general prior convergence or a comprehensive memory benchmark. Recommended next work: complete order/decoding controls, correct delivery estimands, strengthen calibration and judge validation, and bound claims by the selected population and tested resource regime.
- No new model experiments or human work; no paper/source implementation changes. Bedrock spend for this review: **$0**. Cumulative spend was not refreshed; the last current-project record is $307.19 as of 2026-10-15 in `STATUS.md`.

## 2026-11-06: human audit platform release assessment

- Reviewed the current v0.2.0 app and guideline v0.2, including the existing uncommitted app edits, in an isolated local browser/API preview. Report: `docs/reviews/2026-11-06/platform_readiness_review.md`; reproducible software checks: `docs/reviews/2026-11-06/platform/`.
- Release judgment: do not collect research annotations yet. Reproduced lost edits during an in-flight autosave and unstable prototype/full A/B mappings (13 flips among 30 reused UIDs). Also identified ambiguous training feedback and missing formal-run protocol decisions.
- Basic sequential save/reload, input validation, submit/lock, and matching-key decode checks passed. Production Cloudflare deployment was not tested. Next: repair save/run integrity and training, freeze the protocol, then conduct a separate small usability pilot before the full 504-pair audit.
- No human work, model calls, deployment, invitations, or production writes. App source and existing edits remain unchanged; the isolated automation database was removed. Incremental Bedrock spend: **$0**; cumulative spend not refreshed.

## 2026-11-19: PaperOrchestra paper (independent pipeline run)

- Ran Google's PaperOrchestra end to end (outline → literature → figures → section writing → refinement → formatting), with every agent on Claude Opus 5.5 at xhigh effort via the headless Claude Code CLI. It was given only `paper_orchestra/inputs/raw_materials/` (idea + experimental log built from results files), with no existing drafts.
- Output: `paper_orchestra/output/submission/paper.pdf` (main content 7.7 of 8 pages, 46 pages in total, 169 verified references). Provenance, backend changes (including the ACL page-limit gate) and post-pipeline fixes are documented in `paper_orchestra/output/README.md`.
- The simulated AgentReview panel scored all versions 5/10. Three independent checkers compared about 2,100 numbers with the experimental log: no table cell or plotted value was wrong. One figure label and about 30 wording or scope issues were fixed.
- Remaining before submission: recompile with pdflatex and recheck the page count, plus the pending order-balanced check and human audit (already listed as limitations). Incremental Bedrock spend: **$0** (the pipeline used the Claude subscription via Claude Code).

## 2026-12-06: paper_v6 shared with a collaborator (GitHub + Overleaf)

- **Current draft is `paper_v6/latex/`** (v3 base, added transitions, one academic-humanizer pass; see `paper_v6/CHANGES.md`). Results from the extra experiments (Tracks 0–4) go into **paper_v6**, not into `paper_v4/` as section 5 of `EXTRA_EXPERIMENTS_MASTER.md` says.
- A collaborator version without placeholders is produced by `paper_v6/export_overleaf.py` into `paper_overleaf/`. That is a separate git repo, private on GitHub as `KenSu223/memory_prior_paper` and linked to Overleaf through GitHub Sync. Branch `export` holds our exports; `main` is synced with Overleaf and holds the collaborator's edits. The PI does the pushing, because the project guard blocks it for Claude.
- **What the shared version leaves out**: the answer-side results of §3.5 (Figure 3, belief gap, read-time breakdown, updates), the Limitations stub, the appendix contents (headings kept), and internal comments. The exact list, with source file, line and original text, is `paper_v6/EXPORT_MANIFEST.md`, which the script regenerates on every real export. Which Track fills each gap, and which kept claims depend on the order check, is in `paper_v6/OVERLEAF_SYNC.md`, section "补回清单".
- **Rule**: once the collaborator edits, the wording in `main` of the paper repo is authoritative. `paper_v6` only receives new results, numbers, figures and paragraphs, which reach `main` by exporting to `export` and merging.
- Bedrock spend for this step: **$0**.

## 2026-12-06: budget proxy rebuilt; cap raised to $675

- The old proxy host no longer exists. The proxy was rebuilt on this machine in `/home/ubuntu/llm_infra/`, from the archived source. The request translation is unchanged; the changes are the cap, a test-only state-dir override and an opening-balance entry. Source: `prompts/infra/bedrock_proxy_rebuilt_2026-12-06.py`.
- The hard cap went from $490 to **$675** (PI, 2026-12-06). The ledger opens at the $307.19 carried over from the old host, so **$367.81 remains** (≥ $365 for the extra experiments).
- Checks: a 402 refusal and a 400 for an unpriced model, both on a separate test instance; one live call each to qwen3-235b, llama3.3-70b, gpt-oss-120b and gemma-3-27b; one tool call. Cost < $0.001.
- The local vLLM server (Qwen3-8B, :8001) is not running. Another project's training job is using the GPU.
- Next: the extra experiments per `EXTRA_EXPERIMENTS_MASTER.md`.

## 2026-12-06: extra experiments v2 (EXTRA_EXPERIMENTS_PROMPT.md): Track 0 done; Track 1 stopped at step 2

- **Track 0** (zero cost, no model calls): done. All three reproduction checks match the original analyses exactly. FINDINGS §20; commit d077786.
  - 0.1: the share of abstention in the low-CPA groups is 0.147 on LoCoMo (fallback definition, so the narrowing rule triggers), 1.426 on RULER-QA1 and 1.183 on RULER-QA2.
  - 0.2: the largest PCS difference between the T=0 empty baseline and g_hat is 0.021 (just above the 0.02 rule). Rankings are unchanged (tau_b >= 0.991), and T=0 leakage is <= 0.006.
  - 0.3: the product compaction prompts are decidable only at checkpoint 0, and equivalence is not established there. LlamaIndex facts retains the C version more often (CI excludes 0 in both families).
- **Track 1 stopped at runbook step 2 (registered stop condition).** `cache/llm_cache.sqlite` does not exist on this machine. It is gitignored and lived only on the retired proxy host.
  - Without it, E0 cannot run and the S0 byte-identity check cannot pass, so no R, L or E6 calls are allowed.
  - Track 2's S0 (A2.5) depends on the same cache.
  - Waiting for a PI decision: recover the cache, or register a substitute S0.
- Bedrock spend this session: < $0.001 (proxy smoke test only). Remaining $367.81.

## 2026-12-06 (cont.): Track 1 done under the substitute S0; Track 2 started

- PI decisions: the cache cannot be recovered, so a substitute S0 replaces it (offline byte identity + concurrent O re-run >= 0.95); the original-order arm is re-run in full; the cap is raised to $705.
- Commits: v1.1 scripts 4dbbdb1; registration addendum v1.2 0ce044b; results 34e0a22.
- **Track 1 result: E1 D2.**
  - Pooled pi: +0.044 [+0.033, +0.054] for Qwen and +0.029 [+0.018, +0.041] for Llama; dK_B is about 0.91 in both.
  - E2: N-pos for Qwen, N-mixed for Llama.
  - P4.7 is robust; pcsMaeLlama changes to 0.020. P4.6 holds under B.
  - E6: pi_empty +0.050 / +0.033, so the position preference is present with empty memory.
  - E3+: PCS and the constant-1/2 correction perform comparably.
  - Two items need the PI (FINDINGS §18.1).
  - Spend: $15.66.
- Track 2/3 registration addendum: 8889e3c. Track 2 S0' (a) and (b) PASS; (c) the live sample is running.
- Environment rebuilt on this machine:
  - fw-env for analysis;
  - fwlib-env for the memory libraries (sha256 verified against prompts/library/MANIFEST.json);
  - embed-env with infra/embed_server.py (bge-small-en-v1.5 on :8002).
- The LongMemEval-S cleaned file was downloaded as authorized: 277,383,467 bytes, sha256 d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442.
- Bedrock spend: $322.85 cumulative; $382.15 remaining.

## 2026-12-07: extra experiments v2 complete (Tracks 0-3)

- Track 2 (Llama-3.3-70B second reader, 49 configs), commit 1848927.
  - Reproduced: SR1, SR3, SR4, SR5, SR6, SR7. Partially reproduced: SR2 (LoCoMo H1 rho 0.382 [-0.007, 0.622]).
  - SR8 is <= 0.10 on both subsets. SR9: max |dPCS| 0.21.
  - Spend: about $224.
- Track 3 (LongMemEval-S, 120 questions x 8 systems), commit 25c7a61.
  - B1 stopped on question_date. The PI chose option 2: re-measure g and R_D5 under the S dates (addendum 5e36495).
  - LB0 not triggered; LB2 not shown (n = 8); LB3 direction consistent; LB4 full_history - raw_rag = -0.093.
  - Spend: about $42. It ran in parallel with Track 2 (PI-approved).
- Final spend: $589.10 cumulative, $115.90 remaining of the $705 cap.
- Items for the PI before revising the paper:
  - Qwen E2 under the concurrent O' is N-mixed;
  - upd* macros: the row-range issue;
  - Limitations "single reader": SR2 is only partially reproduced;
  - LongMemEval LB4 goes the opposite way to LoCoMo.
- Infra changes (CLAUDE.md, PIPELINE_STATUS.md, .claude/hooks/guard.py, prompts/infra/*rebuilt*) committed on 2026-12-08 at the PI's request.

## 2026-12-10: notes for the paper revision

- `paper_v4/REVISION_NOTES.md` collects the arguments and wording the PI confirmed for the revision, each with its numbers and source files. The revision agent should read it before editing `paper_v4/`.
- Entry 1 (PI, 2026-12-10): the core claim rests on two layers of evidence.
  - Write layer: no tested memory design protects the counter-prior version; LlamaIndex keeps the congruent version more often.
  - Read layer: deleted items are answered from the prior, so every deletion costs the counter-prior facts (0.95 vs 0.05 correct, order-balanced).
