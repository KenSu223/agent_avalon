#!/usr/bin/env bash
# Full PaperOrchestra pipeline (outline -> literature review + plotting -> section
# writing -> content refinement with reviewer loop -> formatting) for the ACL 2027
# submission. Every agent runs on Claude Opus 5.5 with xhigh effort via the
# headless Claude Code CLI (see paper-orchestra/utils/claude_utils.py).
#
# Usage: paper_orchestra/run_pipeline.sh <output_dir> [python]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${1:?usage: run_pipeline.sh <output_dir> [python]}"
PY="${2:-python3}"
MODEL="${PO_MODEL:-claude-opus-5-5}"

mkdir -p "$OUT" "$OUT/claude_cwd"
export PO_CLAUDE_EFFORT="${PO_CLAUDE_EFFORT:-xhigh}"
export PO_CLAUDE_MAX_PARALLEL="${PO_CLAUDE_MAX_PARALLEL:-6}"
export PO_CLAUDE_MAX_OUTPUT_TOKENS="${PO_CLAUDE_MAX_OUTPUT_TOKENS:-128000}"
export PO_CALL_LOG_DIR="$OUT/claude_calls"
export PO_CLAUDE_CWD="$OUT/claude_cwd"     # empty dir: the agent sees no project files
export PO_REPLAY_DIRS="${PO_REPLAY_DIRS:-}"   # resume: replay logged calls of earlier runs
export PO_SCHOLAR_CACHE="${PO_SCHOLAR_CACHE:-$HERE/scholar_cache.json}"   # verified-paper cache
export PO_LATEX_ENGINE=tectonic
export PYTHONUNBUFFERED=1
export MPLBACKEND=Agg

cd "$HERE/paper-orchestra"
exec "$PY" paper_writing_cli.py \
  --raw_materials_dir "$HERE/inputs/raw_materials" \
  --idea_filename idea.md \
  --experimental_log_filename experimental_log.md \
  --latex_template_dir templates/acl2027 \
  --output_dir "$OUT" \
  --use_plotting true \
  --writer_model_name "$MODEL" \
  --reflection_model_name "$MODEL" \
  --plotting_model_name "$MODEL" \
  --image_model_name "$MODEL" \
  --research_cutoff "${PO_RESEARCH_CUTOFF:-2026-11}"
