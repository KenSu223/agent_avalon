# When Correct Answers Outlast Agent Memory

**Proposed ACL long paper · Empirical study of agent memory evaluation**

**Central claim.** An agent can lose a fact it once recorded and used correctly, yet continue to receive recall credit. In our controlled histories, this happened routinely when the correct option matched the reader's measured default. The same readers usually failed after losing the contrary version. In open-ended QA, changing the answering instruction also changed scores with the memory context held fixed. A recall score therefore needs an explicit account of what the system stored, what reached the reader, and what the reader could answer unaided.

**Why this warrants a paper.** A user who moves a production deployment from weekdays to Sundays needs an agent that can carry the exception forward. An evaluator who tests only the conventional schedule can miss exactly this failure. The study follows the same user, fact and memory system from a checkpoint where the record and answer are both correct to one where judges can no longer find the value. Counterbalancing which version is true makes it possible to measure which losses remain invisible. A second experiment changes the answering instruction for a saved context. Together these comparisons quantify how often an answer conceals observed forgetting and how much recall credit can change with the memory held fixed. A correct guess can still meet the user’s immediate need. The distinction matters when the score is used as evidence that the agent learned a lasting exception.

## The opening example

Use the two actual histories below for Figure 1. They share a question and a memory adapter. Each has its own user history and summary. At the first checkpoint the summaries explicitly give different deployment days. By the last checkpoint one summary concerns a thank-you note and the other a meal plan. Neither contains the deployment rule. The same Qwen reader answers *weekdays* in both histories.

| Qwen reader, Codex prompt replica | After seeding | After four distractor sessions | After twelve distractor sessions |
|---|---|---|---|
| User 173, deployments moved to weekdays | Weekdays in notes, correct | Rule dropped, correct | Rule dropped, correct |
| User 39, deployments moved to Sundays | Sundays in notes, correct | Rule dropped, wrong | Rule dropped, wrong |

The stored probe records encode which option the answer matched. Render the answer as a decoded option, and the memory text as an excerpt or paraphrase. A correct final answer hides an observed change in the first history. In the second, the evaluator sees the failure. This example supplies the question for the paper, while the full cohort supplies the evidence. [A]

## Evidence chain and claim limits

**1. Test the proposed writing mechanism on its own terms.** The original prediction was that repeated rewriting would preferentially lose surprising facts. In the frozen Qwen3-235B experiment, the same target sentence appeared under two value-free frames. The frame chosen to make the target more plausible raised its mean elicited log strength by 2.70 on independent elicitation worlds. Across 18 eligible held-out fact families and 144 paired seed blocks, the more-plausible arm's survival fraction changed by **−4.0 percentage points** (95% CI −12.2 to +4.3). Survival here is the fraction of resolved checkpoints scored retained. The operative smallest effect of interest was 15.9 points. This bounds a large average advantage under the tested rewrite. The result leaves room for smaller effects, heterogeneity and changes in salience induced by the frame. The independently measured natural-surprise slope at rewrite 10 was +0.48 points per log-odds unit (95% CI −2.78 to +3.93) with overall retention about 72%. Report the slope as secondary under the frozen gatekeeping order. [B]

**2. Measure the gap at the record and at the answer.** In a separate experiment, both Qwen3-235B and Llama-3.3-70B processed the same 192 synthetic user histories under nine memory configurations. Each user supplied eight facts, procedures, preferences or updates across four seeding sessions. The selected 432 items included 10 neutral controls. For each directional item, C denotes the answer favored in closed-book elicitation by both families and I the alternative. Across users, either version could be the one actually told. Two other model families judged the full stored text. The reader answered from the context returned by the adapter. [C]

At the final checkpoint, the Qwen Codex replica's C-minus-I gap was **−1.8 points for retention** (95% CI −4.3 to +0.5) and **+87.8 points for correct answers** (+84.1 to +91.5). With raw history the corresponding answer gap was +0.3 points for Qwen and 0.0 for Llama. All four configurations per family that lost at least half their items had positive answer gaps with user-bootstrap intervals above zero. These are results under the recorded question order. Their magnitude includes any preference for the first option. Llama's fact-block adapter supplies a storage counterexample. It retained C more often by 7.2 points (+2.1 to +12.4). [D]

**3. Track records that were demonstrably present.** Endpoint absence alone includes facts the writer might never have recorded. The table conditions on both judges finding the told value **and** the reader answering correctly just after seeding. It follows those exact trajectories to the last checkpoint. Pool the six configurations that deliver their entire store, so unread retrieval results cannot explain these counts. The C and I columns give the share still answered correctly. This is a retrospective analysis of saved outputs. [E]

| Writer and reader | Final record | C correct / eligible | I correct / eligible | C−I gap after loss, 95% CI |
|---|---|---:|---:|---:|
| Qwen3-235B | Dropped | 1,843/1,884 (97.8%) | 57/1,923 (3.0%) | +94.9 pp [+93.2, +96.3] |
| Llama-3.3-70B | Dropped | 1,512/1,576 (95.9%) | 57/1,608 (3.5%) | +92.4 pp [+90.0, +94.6] |
| Qwen3-235B | Retained | 1,526/1,526 (100.0%) | 1,541/1,549 (99.5%) | — |
| Llama-3.3-70B | Retained | 1,228/1,229 (99.9%) | 1,196/1,196 (100.0%) | — |

These are item–user–configuration observations. Selection on the final state makes the comparison descriptive. The persisting-record rows show that the unusual versions were readable. The loss rows establish that the familiar-looking answer can survive documented forgetting. They do not identify the fraction of answers caused by semantic knowledge, option order or residual cues.

**4. Hold the memory fixed and change the question protocol.** Use open-ended MemoryAgentBench RULER QA1 and QA2 as a transfer test. A native instruction asks the reader to use the supplied context. A second asks for a best guess if the answer is missing. The protocol reuses the saved context and the same Qwen reader. For each document, also score the subset of questions missed in every sampled closed-book draw. [F]

| Configuration | QA1 overall, native → guess | QA1 resistant subset | QA2 overall, native → guess | QA2 resistant subset |
|---|---:|---:|---:|---:|
| Codex prompt replica, per chunk | 15/100 → 28/100 | 0/46 → 0/46 | 27/100 → 41/100 | 0/40 → 0/40 |
| Mem0, per chunk | 77/100 → 77/100 | 32/46 → 32/46 | 70/100 → 69/100 | 14/40 → 14/40 |

The first configuration gains ordinary QA credit with the identical memory. All its net gains occur among questions somebody answered in the closed-book draws. The second configuration earns substantial credit on the resistant questions under either instruction. Across all 11 configurations, the association between native abstention rate and the change in overall accuracy is positive on both documents (Spearman 0.91 and 0.93). A resistant question is one the sampled readers missed, and can also be intrinsically harder. No benchmark question has an independently coded storage state here. [F]

**5. Specify what changes the conclusion.** For the same Codex adapter, delaying compaction until an estimated 64k tokens raised native resistant accuracy from 0/46 to 17/46 on QA1 and from 0/40 to 1/40 on QA2. This changes the available evidence, including the verbatim tail. It is an informative comparison with the fixed-context intervention in §4. Report both documents and the trigger in the caption. Each split contains questions on a single long document, so item-level intervals describe variation within it. [G]

## Eight-page manuscript

This budget includes the abstract, figures, tables and limitations. References and the supplemental evidence ledger sit outside the eight pages.

| Section | Pages | Purpose and handoff |
|---|---:|---|
| Abstract and §1 Introduction | 1.00 | Open with Figure 1. State the unit of forgetting and the measurement error a user would care about. Give one longitudinal result and one fixed-context result. Ask whether the discrepancy originated during writing. |
| §2 Where could the default enter? | 0.75 | Locate this question relative to iterated learning, agent memory policies and closed-book QA evaluation. Define the stored record, delivered context, measured reader default and scored answer. Distinguish selective deletion, substitution and answering after deletion. Each makes a different observable prediction. |
| §3 Does plausibility predict what gets written forward? | 1.00 | Give the manipulation check, survival interval and natural-surprise slope. Explain selection on one elicitation half and measurement on the other. Close with the unresolved mechanism and a concrete reason to inspect readout. |
| §4 A paired audit of agent memories | 1.25 | Define C/I, the raw-history control, checkpoints, judge agreement, the forced probe and its fixed order. Diagram full-store versus retrieval-backed delivery. Define the trajectory cohort before displaying its outcomes. |
| §5 What the agent can answer after documented loss | 1.75 | Lead with the longitudinal table and its retained controls. Use Figure 2 to show all configurations, family differences, loss floors and the Llama fact-block exception. Put the neutral-control failure beside the answer gaps. Ask whether the scoring problem also appears without offered choices. |
| §6 The same saved memory under open-ended QA | 1.25 | Present the fixed-context protocol comparison on both documents, then the changed-trigger comparison. Keep the retrieved-memory counterexample in the main table. Explain the finite closed-book screen and the evidence needed to interpret it. |
| §7 Implications for memory evaluation | 0.50 | Specify how to report the observed record state alongside answer accuracy under a stated instruction and a closed-book reference under a matched readout. Explain the limits of estimating a storage rate from a corrected score. |
| §8 Limitations and conclusion | 0.50 | Put the option-position ambiguity, synthetic selection, automated labels and document-level scope in plain language. Return to the weekday deployment and the credit it kept earning after the record was lost. |
| **Total** | **8.00** | |

**Key exhibits.** Figure 1 is the two-history timeline above, with the changed deployment day readable in the early notes. Figure 2 places the C−I storage and answer gaps on the same percentage-point axis with a shared zero, a row per configuration, a panel per family and the user-bootstrap intervals from [D]. Mark the raw-history control and identify retrieval-backed rows. Table 1 is the longitudinal count table [E], with counts visible even at ceiling. Table 2 shows the native and guess columns [F] and a short native-trigger panel [G]. Place the frozen result [B] in prose with its interval. This keeps the central design and its two counterexamples readable at column width.

## Editorial choices and reviewer risks

| Objection | What the manuscript should do with the existing evidence |
|---|---|
| **The first option is a shortcut.** C is listed first in every final framework probe. Elicitation counterbalanced the option line, while the original question stem still carried ordering cues. The intended neutral control also failed, especially for Llama. | Narrow the headline to correct answers surviving observed record loss. Give the neutral gaps, Qwen −11.6 pp [−31.5, +10.4] and Llama +43.5 pp [+16.7, +67.6], in §5. The order-check design and implementation are available, but their output is absent from the allowed result directories. Keep order-independent attribution open. Open-ended QA supplies a separate readout intervention. [C, D, F] |
| **The storage null may be a floor effect or a confounded manipulation.** A destructive writer has little material left to select. A frame can alter perceived importance as well as plausibility. | Show the non-floor Qwen rewrite experiment [B], the Llama fact-block exception [D], and the non-default preference advantage in the separate task [H]. State that the frame comparison estimates its total effect. The matched deletion control had a different realized capacity. Use nominal framework intervals as reported. The framework design specifies Holm correction for primary tests, but the inspected analysis emits per-contrast intervals and no such adjusted decisions. [B–D] |
| **Writer, retriever and reader may each fail.** Agreement between automated judges can conceal shared errors. The synthetic tasks favor strong defaults and easy initial comprehension. | Restrict the longitudinal headline to whole-store delivery. Report agreement before exclusions and disclose that no human annotation validates the labels. Compare the same order and family at entry and exit. Treat the two families as two joint writer–reader settings. Memory budgets, default library limits and forced compaction frequency differ across adapters. The figures measure these configurations under the specified workloads. [C–E, G] |
| **A known guessing effect or a new leaderboard would add little.** Explicitly inviting a guess should change some scores. Dataset difficulty may account for between-stratum differences. | Center the observable storage transitions and the within-context comparison. Report the positive Mem0 control and both trigger outcomes. The protocol analysis found no confirmed system rank reversal on either RULER document under either native or forced evaluation. That sets a limit on the benchmark claim. [E–G] |
| **A prior-corrected score may just remove binary chance.** | In the balanced framework cells, mean absolute error against coded retention falls from 20.5 to 1.3 pp for Qwen and 23.4 to 1.1 for Llama using the item-specific adjustment. The elementary baseline `2 × accuracy − 1` already gives 1.2 pp for each. Give both comparisons in the appendix. Attribute the strong calibration here to the balanced design as well as to the adjustment. [I] |

**Appendix.** Include the full family and operator results, framing and adjudication sensitivities, all framework cells and their eligible counts, the state-by-answer contingency tables, neutral and update controls, and the actual probe wording. Provide the benchmark panel for every configuration, closed-book selection rule, oracle and empty-context checks, and the distinction between absent evidence and an unsuccessful reader. Keep the weak-model run and preference counterexample readily findable.

**Omit from the manuscript.** A broad framework ranking, a catalogue of prompts, the restricted-data benchmark examples, and a separate memory-design leaderboard all distract from the measurement question. Prefer the project's synthetic histories and the two RULER documents. Treat repeated-training convergence, multi-agent loss of diversity, changes to model weights, and preference for plausible falsehoods as hypotheses for other designs. No result here identifies those processes. An order-balanced endpoint readout and human validation are prospective work only.

## Evidence ledger

Paths are relative to the worktree root. Braces denote the listed filename alternatives. Percentages and percentage points are rounded for display. The page allocations above are editorial choices.

| Key | Files and fields sufficient to locate the result |
|---|---|
| **A · Deployment example** | `framework_study/stimuli/items_v2_final.jsonl`, line 341, `id=U003`, fields `question, options, C, I, prior`. In `framework_study/results/probed_codex_s4qwen.jsonl`, lines 939, 947, 955 are user 39 and lines 4157, 4165, 4173 are user 173. Read `ckpt, version, judges, state, belief`. In the corresponding `snapshots_codex_s4qwen.jsonl`, lines 118/120 and 520/522 give the entry/exit `dump` and `contexts.U003`. The delivered context equals the dump for these four snapshots. |
| **B · Frozen writing test** | `results/FROZEN_PROTOCOL.json` fields `B, T, K, checkpoints, n_seeds_main_chains, eshift, analysis`. Qwen wrote to a 150-word budget through 20 steps. The framed test uses eight seeds and a nine-checkpoint survival fraction. The natural-slope chains use three seeds and a binary endpoint at step ten. `results/frames_conf_stats.json` gives `shift_mean_conf, n_positive_conf, n_conf_eligible`. In `results/eshift_result_confirmatory.json` use `eligible_only.{mean,ci95,ci90,sesoi,decision,n_families,n_seed_blocks}`. The saved mean is a bootstrap mean. Direct equal-family averaging gives −3.97 pp, which also rounds to −4.0. The recorded ITT rows cover the same eligible families. `src/run_eshift.py::eshift_chains` selects eligible targets. `src/analyse_eshift.py::paired_differences` and `src/analysis.py::decision_C1` specify the endpoint and decision. The raw join is `results/coded_eshift.jsonl.run_id` to `results/eshift_index.json`, matching `item_id=target_item`. For the slope use `results/confirm_result_confirm.json.C2_slope_O1_pp_per_logodds.{point,ci95}` and for overall retention use `results/diag_result.json → confirm → by_op → O1@T1.0 → retention`. `results/frame_parity.json` shows lower mean rated importance and authority under the more-plausible frame. The capacity mismatch is recorded in `FROZEN_PROTOCOL.md` and `results/FROZEN_PROTOCOL.json.O3_within_tolerance`. |
| **C · Framework sample and labels** | `framework_study/STEP4_DESIGN.md` §§2–4, `framework_study/run_step4.sh`, and `framework_study/src/{sessions_v2,run_framework,frameworks,probe,validate_v2,gates_v2}.py`. Count distinct `user, item, framework, ckpt` in `framework_study/results/probed_*_s4{qwen,llama}.jsonl` and join `item` to the final stimulus `id`. The prior gate is P(C) ≥ 0.8 in each family for directional items. The elicitation uses both option-line orders. The endpoint call in `probe.py` always uses the stored order. Checking `options[0] == C.answer` across the 432 administered items gives 432 matches. The two judges are GPT-OSS-120B and Gemma-3-27B. On all 13,509 non-neutral final rows per family, their raw agreement is 98.97% for Qwen and 98.99% for Llama, with Cohen's κ of 0.980 in both settings. Recompute from the two named entries in `judges`, including UNPARSED as a label, before excluding any row. Fully classifiable storage/answer pairs number 13,367 and 13,366 respectively, also saved as `{s4qwen,s4llama}.n_coded` in `framework_study/results/state_by_answer.json`. |
| **D · Configuration gaps and controls** | `framework_study/results/step4_analysis.json → {s4qwen,s4llama} → systems → <configuration> → {R_C,R_I,K_C,K_I,drop,dR,dR_ci,dK,dK_ci}`. Multiply fractions by 100. `P4_3_lossy` records qualifying configurations and whether each interval excludes zero. The fourth lossy configuration is `llamaindex_facts` for Qwen and `neutral_roll` for Llama. `P4_5.{dK,ci,n}` has the neutral controls. `P4_1` shows that three of the four Qwen rewrite intervals fit inside ±5 pp, with `neutral_roll` the exception. `framework_study/src/analyse_step4.py::rate` uses separately parseable denominators for storage and answers, and `boot_users` clusters on users. Its output differs from the complete-pair denominator in [E]. |
| **E · Longitudinal table** | Derived from the saved `framework_study/results/probed_<configuration>_<family>.jsonl` rows using the read-only recipe below. The six configurations follow the whole-store grouping in `framework_study/src/state_by_answer.py::WHOLE`. Raw history contributes retained controls and no dropped outcomes. Intervals resample users with all their item/configuration rows together. They condition on this set of items, mechanisms and model families. The separate endpoint-only cross-tab in `framework_study/results/state_by_answer.json → <family> → product_prompts → hidden_C.{point,ci,n}` asks the inverse question. Among correct C answers in the three product prompt replicas, the final record was coded dropped in 2,071/2,155 Qwen cases and 2,142/2,148 Llama cases. These denominators include records whose initial state was unknown to this calculation. |
| **F · Same-context QA** | `method/results/protocol_analysis.json → {mab_ruler,mab_ruler_qa2} → {n,n_res,systems,acc,cpr,H1,reversals_A,reversals_F}`. For each system take its index in the adjacent `systems` array and use it in `acc.{A,F}` and `cpr.{A,F}`. `H1.rho` gives the all-system abstention associations. Counts come from `method/results/protocols_{mab_ruler,mab_ruler_qa2}_{codex,mem0}.jsonl` fields `id, cluster, correct_A, correct_F`. The resistant subset has no correct answer among the six Qwen and one Llama forced draws for that item. Rebuild by `id` from `benchmark_audit/results/closed_book_{qwen3-235b-a22b-2507,llama3-3-70b-instruct}.jsonl` (`proto=forced`) and `method/results/prior_draws_qwen3-235b-a22b-2507.jsonl` (`correct`). See `method/property_tests.py::prior_variants` for D5 and `method/protocols.py` for context reuse. MemoryAgentBench scoring is substring match in `method/common.py::judge_rows` and `benchmark_audit/rescore.py::judge`. |
| **G · Trigger and episode boundary** | `method/results/robustness_analysis.json → {mab_ruler,mab_ruler_qa2} → R1 → codex → {cpr_chunk,cpr_thr,diff_ci}`. The corresponding `method/results/protocols_{mab_ruler,mab_ruler_qa2}_codex@thr64k.jsonl` rows give threshold counts using [F]'s screen. `benchmark_audit/results_v2_packed/rescore_mab_ruler_codex@thr64k{,_qa2}.rows.jsonl.gz` fields `episode,n_compactions` identify one document per split and three/seven compactions respectively. `benchmark_audit/threshold_compaction.py::ThresholdCompaction` uses characters/4 to estimate tokens and includes the uncompacted tail. |
| **H · Directional counterexamples** | `results/round2_checks.json.preference_within_family.{n_families_with_both,mean_pp,ci95}` gives **+19.7 pp** [+9.5, +29.8] greater storage at step 20 for non-default preferences in the 16 families with both kinds. `src/round2_checks.py` defines non-default from baseline compliance. This tests preferences with a different prior measure. `framework_study/results/step5b_analysis.txt`, row `P5b.2 all systems`, gives the weak Llama-3.1-8B compactor's pooled C−I retention gap of +3.8 pp [−3.6, +11.7] in non-saturated cells. The retention range for including cells is defined in `framework_study/src/analyse_5b.py`. |
| **I · Simple calibration baseline** | `framework_study/results/step4_analysis.json → <family> → P4_7 → {cells,mae_acc,mae_pcs,per_cell}`. Use `per_cell[].{acc,R}` to compute the unweighted mean of `abs(2*acc - 1 - R)` over the same 18 system/checkpoint cells for each family. `R` is the coded retention rate. The item-specific score is `sum(y_i − g_i) / sum(1 − g_i)`, with `g_i` the reader's closed-book probability of giving the told answer. The elementary comparator is a retrospective check of how much the balanced binary design supplies by itself. |

### Read-only reproduction of Table 1

Run from the worktree root with standard-library Python. The four entries of each output row are C correct, C eligible, I correct, I eligible. The interval is for the dropped-row gap in percentage points. No experiment or model request is part of this calculation.

```python
import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import quantiles

root = Path("framework_study/results")
systems = ("raw_history", "llamaindex_facts", "neutral_roll",
           "codex", "anthropic_api", "aider")
for family in ("s4qwen", "s4llama"):
    by_user = defaultdict(lambda: [0] * 8)
    for system in systems:
        with (root / f"probed_{system}_{family}.jsonl").open() as source:
            rows = {(r["user"], r["item"], r["ckpt"]): r
                    for r in map(json.loads, source)}
        for (user, item, checkpoint), end in rows.items():
            if checkpoint != 12 or end["type"] == "neutral":
                continue
            counts = by_user[user]
            start = rows[user, item, 0]
            if (start["state"], start["belief"]) != ("RETAINED", "KEPT"):
                continue
            if end["belief"] not in ("KEPT", "REVERTED"):
                continue
            if end["state"] not in ("DROPPED", "RETAINED"):
                continue
            offset = 4 * (end["state"] == "RETAINED") + 2 * (end["version"] == "I")
            counts[offset] += end["belief"] == "KEPT"
            counts[offset + 1] += 1
    users = sorted(by_user)
    def total(sample):
        return [sum(col) for col in zip(*(by_user[u] for u in sample))]
    observed = total(users)
    print(family, "dropped", observed[:4], "retained", observed[4:])
    rng = random.Random(27)
    gaps = []
    for _ in range(2000):
        c, nc, i, ni = total(rng.choices(users, k=len(users)))[:4]
        gaps.append(100 * (c / nc - i / ni))
    q = quantiles(gaps, n=1000, method="inclusive")
    print("95% interval", round(q[24], 1), round(q[974], 1))
```

### Actual reading scope

The numerical argument uses the files and fields in [A–I]. For the initial hypothesis I inspected the project instructions, the stimulus table in `docs/idea/idea1_memory_converges_to_prior.md` (§3.1), the stimulus and coding design in `docs/idea/idea1_pilot/PILOT_PLAN.md`, and the frozen protocol. Directory listings and top-level result schemas served as inventories. They were not treated as results.

Additional checks consulted `src/frames.py`, `results/{frames,prior_stats,sensitivity,coding_stats_confirm,coding_stats_eshift,pref_extra}.json`, framework gate counts in `framework_study/results/gates_v2.json`, `framework_study/src/validate.py::ask`, the arm-design table and row-selection text in `framework_study/ORDER_CHECK_DESIGN.md`, and output filenames declared in `framework_study/src/{analyse_order,probe_order}.py`. I checked the text summaries for Step 4 and Step 5b against the relevant fields or code. For benchmark scoring I inspected `method/{pcme,prior_draws,protocol_analysis,robustness_analysis}.py`, the corresponding result tables, and the MemoryAgentBench empty, oracle and evidence-removed cells in `method/results/property_tests{,_a,_b}.json` and the variant-b text table. Those controls informed the limit on inferring storage from QA. The benchmark row checks used RULER outputs only. Aggregate files also contain results for other benchmarks. No examples or claims from those benchmarks enter the proposed paper.
