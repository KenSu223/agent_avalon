#!/usr/bin/env bash
# Wait until a wall-clock time (HH:MM, local), then relaunch the supervised
# PaperOrchestra run. The run replays every earlier Opus answer and reads
# verified papers from the cache, so it continues where it was stopped.
#
# Usage: resume_at.sh HH:MM <scratch_dir> <python> <out_base> <replay_dir>...
set -u
TARGET="$1"; S="$2"; PY="$3"; OUT_BASE="$4"; shift 4
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "[resume_at] $(date '+%F %T') waiting until $TARGET"
# Check the wall clock every 30 s (robust to the machine sleeping in between).
until [ "$(date +%H%M)" -ge "${TARGET/:/}" ] && [ "$(date +%H%M)" -lt 1200 ]; do sleep 30; done
echo "[resume_at] $(date '+%F %T') resuming"
exec "$PY" "$HERE/supervise.py" --out-base "$OUT_BASE" --python "$PY" --replay "$@"
