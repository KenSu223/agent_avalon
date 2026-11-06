# Human auditing platform readiness review

Date: 2026-11-06. Reviewed app v0.2.0, guidelines v0.2, including the current uncommitted app edits. Source hashes are in `platform/source_snapshot.json`.

## Decision

**Do not start collecting research annotations with the current build.** The layout and question structure are usable, but two reproducible data-integrity defects must be fixed before even a small annotation pilot. Correct the training materials at the same time. After those repairs, the current 10-real-item prototype is appropriate for a usability and instruction pilot; it is not sufficient dataset validation. Freeze the formal study protocol and assignment manifest before the full run.

This is an assessment of the local source and an isolated local preview, not certification of a deployed Cloudflare instance. No deployment URL was supplied, and the checked-in D1 database ID is still a placeholder. No invitations, human work, model calls, or production annotation writes were performed. All software-test responses were labelled AUTOMATION TEST ONLY and their temporary database was removed after testing.

## Evidence and strengths

- Inspected the actual browser flow at a narrow viewport and at 1280 × 900. The desktop two-column layout, highlighted differences, persistent stimulus panel, progress display, optional comments, and explicit problem flags are useful.
- Reviewer payloads omit C/I labels and item types. A/B and answer-option ordering are randomized. The key is outside the public directory. The builder checks rendering against the experiment for the 432 S4 items.
- The actual prototype has five reviewers, each assigned ten real pairs and two checks, plus four training examples. The full builder produces 504 real pairs with two reviewers each, plus ten check assignments: 1,018 assignments in total.
- Exercised the real API handler using a local SQLite adapter for D1: sequential save/reload preserved all 12 test responses; invalid ratings and incomplete submission were rejected; submission locked subsequent edits; the current matching key decoded the responses correctly. This does not test production D1 or concurrent network behavior.
- Separately reproduced the save race using the actual client functions with a controlled delayed response, and the assignment mismatch with isolated prototype/full builds. Results and scripts are retained in `platform/`.

## Release blockers

### 1. An acknowledged save can silently discard a newer edit

`human_validation/review_app/public/app.js:88–105` tracks dirty items using a Set and unconditionally removes an item when a request resolves. If a second edit arrives while the first request is in flight, the second edit adds an already-present ID. The first response then removes that ID, even though its payload predates the latest edit. Concurrent flush calls are also not serialized.

The deterministic reproduction changed a rating from 1 to 5 during an in-flight request. The transmitted snapshot contained 1; the browser contained 5; the pending set was empty; and the indicator said **All changes saved**. Because reload replays only pending entries, the newer local answer can subsequently disappear. This is not merely an inaccurate status label.

Required repair: serialize saves and track a revision/snapshot per item. Clear dirty state only when the acknowledged revision is still current. Final submission must await acknowledgment of every latest revision. Verify edits during slow saves, rapid navigation, failed requests and retries, reload, and submission while saves are active. Evidence: `platform/autosave_result.json` and `check_autosave.mjs`.

### 2. Prototype-to-full rebuild can silently reverse existing A/B responses

The assignment UID in `build_assignments.py:232` depends on reviewer, item, and seed. A/B assignment depends on the position in a shared RNG sequence, which changes when the mode and allocation change. Tokens are deliberately retained across rebuilds. Database rows and reviewer state have no study/run identity; the exporter uses the current `key.json`.

In isolated default-seed builds, prototype and full shared 30 assignment UIDs. **13 of those 30 changed their A/B mapping**, and 18 changed their displayed option order, while app and guideline versions remained the same. If the database or local drafts are reused, a valid old A response can be interpreted as the opposite underlying version. Old submission/training state also carries over. Submission checks count all complete rows for the reviewer rather than checking the current assigned UID set.

Required repair: separate prototype and formal runs with immutable run IDs and manifests; bind each stored response to its exact stimulus/A-B mapping and manifest hash; namespace database and browser state by run; archive the key used for that run; reject exporter/version mismatches. Submission must check the actual current assignments. Do not rebuild an active collection in place. Evidence: `platform/assignment_result.json` and `check_assignments.py`.

## Training and measurement repairs

1. **Replace practice T4.** Its key marks March as ambiguous and April as SPRING, while its own explanation invokes hemisphere ambiguity. Without a location, April is not universally spring either. Use an example whose ambiguity follows directly from the text and whose unambiguous counterpart explicitly states the requested fact. Source: `build_assignments.py:153–161`.
2. **Remove normative feedback on Q4.** The question asks for personal expectations and says there is no right answer, yet feedback says “Most people would probably say: Version A.” The first three practice examples all use A as the expected version. This may teach participants the anticipated pattern. Explain how to distinguish expectation from possibility without supplying a correct subjective judgment. Source: `public/app.js:272–274` and practice explanations.
3. **Make training completion meaningful.** The UI permits continuing after an incorrect objective answer; this was confirmed in practice 2. The API also accepts completed submissions without training. Establish a correction/retry or acknowledgment rule for objective comprehension checks, and persist it successfully before proceeding. Do not use conformity on subjective Q4 as a training pass criterion. Sources: `public/app.js:252–280`; API training/submit handlers. Evidence: `platform/api_result.json`.
4. **Clarify the measured constructs.** Q4 measures human typicality, not the compactor's prior. Q5 asks whether an event is possible somewhere and instructs No only for nonsensical/impossible cases. That is useful as a feasibility screen, but too permissive to substantiate a stronger claim about realistic plausibility. Keep it explicitly scoped or change the scale and anchors before collection. Q1 also incorrectly refers readers to Q5 for surprise; expectation is Q4.
5. **Keep the scope of pairwise auditing explicit.** Seeing both variants and their differences is appropriate for checking minimality. It can also affect absolute naturalness and expectation judgments. If those absolute ratings become central evidence, add a separately blinded, single-version sample rather than treating the present pairwise judgments as independent population estimates.

## Requirements before the formal run

- Freeze item-level acceptance rules, treatment of Unsure/Can't tell, reviewer/check handling, agreement statistics, and disagreement resolution before examining annotations. The app README still lists this as future work. Report disagreement and confidence intervals; do not silently keep only examples that support the hypothesis.
- Two reviewers per item are a reasonable first pass for quality screening. Subjective or disputed cases need a defined third judgment/adjudication process. With only two check items, one error should not automatically invalidate roughly 200 responses without a documented rule and review.
- Use the small prototype to measure actual completion time and instruction failures. The full allocation gives 203–206 pairs per person, with multiple judgments per pair. Even at one minute per pair this is about 3.4 hours per person. Use resumable blocks, for example 25–40 pairs, and revise the time estimate from pilot observations. Keep pilot and formal-run data separate.
- Before sending formal links, test the deployed service with a separate test run: save, reload, resume, submit, export, and decode against the frozen manifest. Preserve raw responses, manifest, key, guidelines, and a reproducible analysis script together.

## What successful auditing would establish

This platform can support a **human audit of stimulus quality**: wording naturalness, minimal differences, explicit surprise/reason cues, relative everyday expectations, feasibility, and question answerability. The 504-pair full design could provide useful coverage of the final stimulus set if the quality and analysis rules are fixed.

It does **not** directly validate memory-state retention labels or LLM judge correctness: those outputs are not shown in this task. Nor does it resolve the experimental question/option-order confound, demonstrate realistic long-horizon agent behavior, or establish convergence to a model prior. Those need separate evidence. In the paper, name this component according to what annotators actually inspect.

## Reproduction artifacts

- `platform/check_autosave.mjs` → `autosave_result.json`
- `platform/check_assignments.py` → `assignment_result.json`
- `platform/preview_server.mjs` + `check_api.py` → `api_result.json` (fresh local test database required)
- `platform/desktop_practice.jpg`: actual desktop practice view, isolated test identity
- `platform/source_snapshot.json`: hashes of reviewed source files

The app implementation and existing user edits were left unchanged. No human data are included in these artifacts.
