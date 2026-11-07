# Pair Review app (human audit of the C/I minimal pairs)

A small web app for the human audit of stimulus quality in `framework_study/stimuli/items_v2_final.jsonl` (PLAN item
7 / 3.3). Each reviewer opens a personal link, reads the guidelines, does five practice items, then reviews their
assigned pairs. Answers are saved to a Cloudflare D1 database after every change.

What it measures: wording naturalness, whether a pair is minimal, surprise/reason cues, which fact people expect,
how believable each fact is, and whether the test question has one clear answer per version. It does **not** validate
the LLM judges' memory-state labels or the experiments' option order; those need separate evidence.

**Status: v0.3.3, guidelines v0.5.** Local `demo` run: 10 real items (stratified by type) + 8 catch items; each of 5
reviewers sees all 18. v0.3 addresses the platform review in `docs/reviews/2026-11-06/platform_readiness_review.md`.

## Changes

- **v0.3.3**: each reviewer's page shows their name (the name is only in the deployed bundle, never in the key);
  after submitting, reviewers can look through their answers read-only; `--base-url` writes the real site address
  into `private/<run>/links.csv`. Items, questions and rules unchanged.
- **v0.3.2 / guidelines v0.5**: update items (14% of the dataset) are explained on the welcome page, have their own
  practice item (T5: highlights in both messages are expected; Q4, Q5 and the test question concern the value after
  the change), and show a reminder directly under Q4 and Q5.
- **v0.3.1 / guidelines v0.4** (after the PI's trial): practice T1 now shows that a key fact may be longer in one
  version and still be minimal; T4 differs by one word and teaches only Q6 ("Can't tell"); Q2's help text states that
  length differences inside the key fact are fine and only differences beyond it count.
- **v0.3.0 / guidelines v0.3**: fixes from the platform review (save revisions, run separation, practice correction,
  Q5 on a 1–5 scale, 8 catch items, blocks of 30).

## Runs

A **run** is one data collection with an immutable id: `demo` (local trial), `pilot-1` (a few real reviewers, to measure
time and find unclear instructions), `formal-1` (the full review). Nothing is shared between runs:

- assignment uids, A/B order and option order are derived from (run, reviewer, item, seed) alone;
- each run has its own key `keys/<run>.json` (committed) and links `private/<run>/links.csv` (gitignored);
- every database row carries the run id, the run's manifest hash and the hash of the exact stimulus shown;
  browser drafts are namespaced by run and manifest;
- rebuilding an existing run id must reproduce its manifest, otherwise the build stops; any change needs a new run id;
- the exporter refuses to decode rows whose manifest or stimulus hash differs from the key.

One deployment serves one run (`data/bundle.json`). Do not redeploy a different run while one is collecting.

## What a reviewer sees

- On the left, always in view: both versions of the item's turn(s) as **Version A / Version B** (the words that
  differ are highlighted; knowledge updates show the earlier and the later turn) and the test question.
- On the right, seven questions in three parts, plus "Flag this item":
  - *About the wording*: Q1 naturalness of the wording, 1–5 per version (`natural`); Q2 only the key fact differs
    (`minimal`, with a note if not); Q3 surprise or reason cues (`cue`).
  - *About the fact*: Q4 which fact is expected at a typical workplace (`expected`); Q5 how believable each fact is,
    1–5 per version (`plausible`; 1 = impossible or nonsensical … 5 = completely ordinary).
  - *About the test question*: Q6 answer the test question as if Sam had said only that version (`answer`, per
    version); Q7 optional comment (`comment`).
- Items come in blocks of 30 with a suggested break at each block end; work can be resumed any time with the same link.
- Designed for a full-screen desktop window; below 1000 px the columns stack.

**Blinding.** Which version is C and which is I is never sent to the browser. A/B order and the order of the answer
options are randomised per assignment. The item type is not shown.

**Practice.** Five items written for training only. After "Check my answers" the expected answers to the objective
questions (Q2, Q3, Q6) are shown; any answer marked ✗ must be changed before moving on. Q1, Q4 and Q5 are never graded
and no "expected" answer is shown for them. The first attempt and the final answers are stored; the server only accepts
answers and submission after the practice has been completed correctly.

**Catch items.** Eight deliberately flawed pairs (`X01`–`X08`: extra details, tone change, surprise cues, a reason
clause, test questions that cannot be answered for one or both versions). Every reviewer sees all of them. They have
objective expectations only, are scored by the exporter (`catch_checks`), and must be disclosed in the paper as
attention checks. The rule for using them is set in the pre-registration, not here.

**Saving.** Each edit raises the item's revision; one save loop sends the latest revision of each changed item in turn,
and an item counts as saved only when the server has acknowledged that revision. The server ignores late requests with
an older revision. Submission waits until every latest revision is acknowledged and checks exactly the assigned items.

**Turn texts** are rendered with the experiment's own rules and asserted identical to `sessions_v2.py` for all 432
items of the S4 subset.

## Files

| Path | What it is | In git? |
|---|---|---|
| `build_assignments.py` | builds a run: bundle, key, links | yes |
| `public/` | static front end (`index.html`, `app.js`, `style.css`) | yes |
| `functions/api/[[path]].js` | API: `GET session`, `PUT answer`, `POST training`, `POST submit`; validates every request | yes |
| `schema.sql` | D1 tables: `answers` (latest revision), `answer_log` (every request), `reviewer_state` | yes |
| `keys/<run>.json` | run id, manifest hash; per uid: item id, A/B order, option order, stimulus hash, catch expectations | yes |
| `export_answers.py` | pulls one run from D1, checks hashes, decodes A/B → C/I into `human_validation/results/` | yes |
| `data/bundle.json` | what the API serves; contains the tokens | **no** |
| `private/<run>/links.csv` | one link per reviewer | **no** |

## Run locally

```bash
cd human_validation/review_app
python build_assignments.py --run demo --mode prototype
npx --yes wrangler@4.149.0 d1 execute pair-review --local --file schema.sql
npx --yes wrangler@4.149.0 pages dev --port 8788
```

Then open a link from `private/demo/links.csv`.

## Deploy to Cloudflare

You do these steps yourself; they need your Cloudflare login. Build the run you want to collect first.

```bash
cd human_validation/review_app
python build_assignments.py --run pilot-1 --mode prototype
npx --yes wrangler@4.149.0 login
npx --yes wrangler@4.149.0 d1 create pair-review          # once; copy the printed database_id into wrangler.toml
npx --yes wrangler@4.149.0 d1 execute pair-review --remote --file schema.sql
npx --yes wrangler@4.149.0 pages project create pair-review --production-branch main
npx --yes wrangler@4.149.0 pages deploy
```

Each reviewer's link is `https://<project>.pages.dev/?r=<token>`, with the token taken from `private/<run>/links.csv`.
Before sending links, go through the deployed app once with a separate test run: save, reload, resume, submit, export.

## Export

```bash
python export_answers.py --run pilot-1 --remote    # or --local
```

Each decoded row has `natural`, `plausible`, `answer` and `answer_correct` keyed by C/I; `expected` and `cue` in C/I
terms; `catch_checks` for catch items; revision, time on item, and the raw A/B payload.

## Before the formal run

- Pilot (`pilot-1`) with a few real reviewers; use it to measure time per item and to fix unclear instructions. Keep its
  data separate from the formal run.
- Pre-register in METHOD/PLAN, before any formal reviewer starts: item acceptance rules (including how Unsure-type
  answers and "Can't tell" count), the catch-item rule, agreement statistics, and third-reviewer adjudication of
  disagreements. Bump `GUIDELINE_VERSION` if any wording changes after that.
- Build `formal-1` with `--mode full` (504 pairs × 2 reviewers, every pair of reviewers overlaps, 8 catch items each).
- Practice items (`T1`–`T5`) are never part of the data.
