# paper_v2_rev: four parallel skill-based revisions of the same draft

Created 2026-11-07. Each subfolder started as a byte-identical copy of `../paper_v2/` (sections as of commit d59452d,
build artifacts and the stale main.pdf removed). Four separate Claude Code sessions, each with a fresh context and the
same brief, revise one folder each using one writing methodology:

| folder | methodology (skill(s) used) |
|---|---|
| `emami/` | `emami-acl-writing` |
| `rpc/` | `research-paper-composition` |
| `supervisor/` | Supervisor-Skills chain: `tech-paper-template` -> `intro-drafter` -> `paper-writer` -> `paper-polish` -> `pre-submission-reviewer` |
| `mlpw/` | `ml-paper-writing` (Orchestra-Research 20-ml-paper-writing) |

Baseline for comparison: `../paper_v2/`. Each session leaves `REVISION_NOTES.md` and a compiled `main.pdf` in its folder.
`../paper_v2/` itself is not modified by any of the four sessions.

Comparison of the four results: `COMPARISON.md` (written 2026-11-07 after independent verification).
