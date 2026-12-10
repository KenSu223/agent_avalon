# COST_LOG

Hard cap $140 (PI absolute limit $150). Budget plan: pilot <= $25, full experiments <= $90, reserve >= $15.
**2026-10-10: the PI raised the absolute limit to $500; the proxy hard cap is now $490. The current allocation is in PLAN.md.**
**2026-12-06: the PI raised the limit to $675 so that at least $365 remains for the extra experiments (`EXTRA_EXPERIMENTS_MASTER.md`). The proxy was rebuilt on this machine; its ledger opens at the $307.19 carried over from the old host.**

| Date | Purpose | Model | Calls | Est. cost | Actual cum. spend | Note |
|---|---|---|---|---|---|---|
| 2026-10-06 | infra smoke test (pre-existing) | several | 6 | - | $0.0001 | scaffold check |
| 2026-10-06 | B0 distractor generation + scrub (30 sessions x 4 drafts) | qwen3-235b | 120 | $0.022 | $0.031 | 24/30 passed the attribute scrub; frozen |
| 2026-10-06 | B1 priors P1 pairwise Bradley-Terry (50 families, 4 worlds x 2 orders x 2 samples) | qwen3-235b | 6112 | $0.191 | - | primary dose, measured on the compactor itself |
| 2026-10-06 | B1 priors P2 generative elicitation (T=1 x 30) | qwen3-235b | 1500 | $0.058 | - | second compactor-side estimate |
| 2026-10-06 | B1 priors P3 local token logprobs | local:qwen3-8b | 192 | $0 | - | robustness + O6 write-time pinning signal |
| 2026-10-06 | M2 dev pilot: O1 budget x temperature sweep (B in {150,300,600} x T in {0,1}), 5 dev chains x 2 seeds x 21 steps | qwen3-235b | 1260 | $0.74 | - | operating-point selection; O7 and the O3 slot sweep are free |
| 2026-10-06 | B3 E-SHIFT frame authoring + Half-A selection + Half-B estimation (14 drafts/family) | qwen3-235b | ~22000 | $0.75 | - | selection on Half A, estimate on Half B: winner's curse cannot reach the reported shift |
| 2026-10-06 | M2 dev pilot protocol v2 (soft word target below the hard cap; v1 had 8.2 hard trims/traj, v2 has 1.2) | qwen3-235b | ~2500 | $0.99 actual | $2.6 | v1 data kept as chains_dev_protocolv1.jsonl |
| 2026-10-06 | M2 dev E-SHIFT (8 dev families x 2 arms x 3 seeds) for A1 variance components | qwen3-235b | 1008 | $0.59 | $4.0 | feeds the power table |
| 2026-10-06 | M3 confirmatory E-SHIFT (18 families x 2 arms x 8 seeds, O1 paid + O3 free) | qwen3-235b | 6048 | $1.80 | - | the causal test |
| 2026-10-06 | M4 confirmatory main chains (7 paid operators x 11 chains x 3 seeds x 21 steps) | qwen3-235b | 4851 | $1.50 | - | C2/C3/C4/C7 |
| 2026-10-06 | B9 preferences: 8 users x 3 seeds x 21 steps + A/B/C behaviour probes | qwen3-235b | ~2200 | $0.60 | - | exploratory application (Fig 4) |
| 2026-10-06 | B8 diagnostics: llama3.3-70b second family, local qwen3-8b, T=0 (T=1.3 refused by Bedrock, cap 1.0) | llama3.3-70b / local | 1386+924 | $1.96 | - | the null replicates |
| 2026-10-06 | coding of all confirmatory + diagnostic snapshots (2 blind judges) | gpt-oss-120b + gemma-3-27b | ~40000 | ~$5 | - | kappa 0.880 (main), 0.697 (E-SHIFT targets) |

**Total: see `curl 127.0.0.1:8787/v1/budget`. Well inside the $140 cap; the pilot+full envelope
($25 + $90) was not approached because the operating point that makes compression bite is a tight
budget, which makes every call cheap.**
| 2026-10-06 | review round 1 fixes: capacity-matched control (free), blind frame-parity check | gpt-oss-120b + gemma-3-27b | ~700 | $0.10 | - | the parity check found a real confound in our own manipulation |
| 2026-10-06 | coding of the capacity-matched control arm | gpt-oss-120b + gemma-3-27b | ~2400 | $0.30 | - | |

**Final total: see the row above / `curl 127.0.0.1:8787/v1/budget`. The $140 cap was never
approached: the operating point at which compaction actually bites is a 150-word budget, which makes
every compaction call cheap, and the two prior-blind controls plus the local-model diagnostic need no
hosted calls at all.**
| 2026-12-06 | proxy rebuilt on this machine (old host retired); ledger opening balance carried over; cap $490 -> $675 | - | - | - | $307.19 | carried-over figure is the last record (STATUS.md, 2026-10-15); later spend on the old host, if any, is not included |
| 2026-12-06 | smoke test of the rebuilt proxy: 4 models + 1 tool call | qwen3-235b, llama3.3-70b, gpt-oss-120b, gemma-3-27b | 5 | <$0.001 | $307.19 | all five calls OK; 402 refusal tested on a separate test instance with no Bedrock call |
| 2026-12-06 | cap raised again $675 -> $705 (PI): substitute S0 re-runs (cache lost) + margin; proxy restarted with no run active | - | - | - | $307.19 | remaining $397.81 |
| 2026-12-06 | option-order check of the step-4 belief probe (ORDER_CHECK_DESIGN.md), arms O, tiers 1 | qwen3-235b / llama3.3-70b (the step-4 readers; must be the same models) | 13470 | $2.98 | $307.19 before | |
| 2026-12-06 | option-order check of the step-4 belief probe (ORDER_CHECK_DESIGN.md), arms R+L, tiers 1 | qwen3-235b / llama3.3-70b (the step-4 readers; must be the same models) | 26940 | $5.96 | $309.84 before | |
| 2026-12-06 | option-order check of the step-4 belief probe (ORDER_CHECK_DESIGN.md), arms R, tiers 2+3 | qwen3-235b / llama3.3-70b (the step-4 readers; must be the same models) | 32716 | $9.28 | $314.82 before | |
| 2026-12-06 | option-order check actual (Track 1: O' $2.50, E6 $0.14, tier 1 R+L $4.98, tiers 2-3 R $8.04) | qwen3-235b / llama3.3-70b | 75,718 rows | $15.66 actual | $322.85 | estimates $2.98 + $0.23 + $5.96 + $9.28 = $18.45; every step complete in one run |
| 2026-12-07 | Track 3 LME g / R_D5 re-measurement under S-file dates (addendum 5e36495): 90 items x (Qwen 6 + Llama 1 closed-book + Qwen 3 eval-prompt + follow-up) | qwen3-235b, llama3.3-70b, gpt-oss-120b judge | ~1,170 | $0.25 (upper bound) | $468.29 before | dry-run checked; running in parallel with Llama stage 2-3 (PI-approved) |
| 2026-12-07 | Track 3 B3 pilot (2 questions x 8 systems; Qwen cost from per-model proxy deltas) and extrapolation x60x1.2 | qwen3-235b (+ gpt-oss judge) | pilot ~$0.71 | full est $51.58 | $483.07 | raw_rag 0.19, mem0 19.94, llamaindex 4.06, codex/anthropic/aider/langchain @thr64k ~5.1 each, full_history 6.81; gate <= $60 and <= (221.93-15)x0.7 = $144.85: pass |
| 2026-12-07 | Track 3 actual (LME-S 120 questions x 8 systems, date re-measurement, abstention validation) | qwen3-235b (+ gpt-oss judge, 90 Llama F0 draws) | - | est \$51.58 + \$0.25 | ~\$42 (approx.; run in parallel with Track 2, attributed by model) | \$588.02 cumulative at the end of B4 |
| 2026-12-07 | Track 2 actual (Llama-3.3-70B second reader, 49 configs; S0 live; stages 2-0..2-5) | llama3.3-70b (+ gpt-oss judge, qwen S0/2-4) | - | dry-runs 10.27 + 82.53 + 98.48 + 71.92 + 8.96 + <=3.67 | ~\$224 (2-0 5.89, S0 1.30, 2-1 54.24, 2-2 77.37, 2-3 ~76, 2-4 ~9, 2-5 <1; 2-3/2-4 attributed by model, run in parallel with Track 3) | \$589.10 cumulative, \$115.90 remaining |
