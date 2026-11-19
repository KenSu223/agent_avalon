# Provenance of the PaperOrchestra input bundle

PaperOrchestra receives **only** `raw_materials/idea.md` and `raw_materials/experimental_log.md`, plus the ACL template (`paper-orchestra/templates/acl2027/`). It receives nothing else from this repository.

Both files were written on 2026-11-18 from research artifacts and results files, not from any paper draft.

## Used (research artifacts, not drafts)
- `method/METHOD.md`: estimands, assumptions, protocol, statistics. The change log covers v1.1–v1.3 and the 2026-10-13 terminology note (delivery rate, CPA).
- `framework_study/FINDINGS_AND_DIRECTION.md`: the research log (§0–§4, §7–§19). Its §5 "论文框架草案" (tentative titles and section structure) was **deliberately not used**.
- `framework_study/RESULTS.md`, `framework_study/STEP4_DESIGN.md`, `framework_study/stimuli/datasheet.md`, `framework_study/stimuli/items_v2_final.jsonl` (5 example items).
- Results files, read directly:
  - `framework_study/results/{step4_analysis,state_by_answer,step5b_analysis,inflation,decompose}.txt`;
  - `framework_study/results/gates_v2.json`;
  - `method/results/{protocol_analysis,robustness_analysis,property_tests_a,property_tests_framework}.txt`;
  - `benchmark_audit/results/{summary_qwen3-235b,summary_rescore,fixed_model_check}.txt`.
- `STATUS.md`, `PLAN.md`, `PIPELINE_STATUS.md`. These were read only to find the current direction and the source-of-truth files.

## Deliberately excluded (drafts or draft-derived)
- `paper/`, `paper_v2/` (including its generated `numbers.tex`, tables and figures), `paper_v2_rev/`, `paper_scratch/`.
- `docs/reviews/`, `docs/independent_acl_plan/`, `review-stage/`, `refine-logs/`.
- The original Idea-1 ARIS study (`results/`, `src/`): it is superseded and is not the current paper.

## Not given to the pipeline but worth knowing
- The option-order check (C listed first in belief probes) has **not** been run. The log discloses this as a threat to validity.
- No human validation results exist. The log says so.
