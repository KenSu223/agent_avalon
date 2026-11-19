#!/usr/bin/env python3
"""Supervisor for the PaperOrchestra run: keeps relaunching until a PDF exists.

Each attempt runs run_pipeline.sh in a fresh output directory with
PO_REPLAY_DIRS set to the call logs of ALL earlier attempts (and any extra dirs
given with --replay). Every Opus answer already obtained is replayed instead of
re-requested, and verified papers come from the scholar cache, so a relaunch
resumes where the previous attempt stopped. Between attempts the supervisor
waits until a probe request to the model succeeds (e.g. after a usage-limit
reset), so it never burns attempts while Claude is unavailable.

Usage:
  supervise.py --out-base DIR/po_sup --python VENV/bin/python [--replay DIR ...] [--max-attempts 8]
On success writes <out-base>_DONE.txt containing the final PDF path.
"""
import argparse
import glob
import os
import subprocess
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "paper-orchestra"))


def log(msg):
    print(f"[supervise {datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-base", required=True)
    ap.add_argument("--python", required=True)
    ap.add_argument("--replay", nargs="*", default=[])
    ap.add_argument("--max-attempts", type=int, default=8)
    ap.add_argument("--model", default=os.environ.get("PO_MODEL", "claude-opus-5-5"))
    args = ap.parse_args()

    os.environ.setdefault("PO_CLAUDE_CWD", args.out_base + "_probe_cwd")
    from utils.claude_utils import wait_until_api_available  # noqa: E402

    replay = [d for d in args.replay if os.path.isdir(d)]
    for attempt in range(1, args.max_attempts + 1):
        out = f"{args.out_base}_a{attempt}"
        while os.path.exists(out):  # never reuse a directory
            out += "x"
        log(f"attempt {attempt}: waiting until {args.model} answers a probe ...")
        wait_until_api_available(args.model, label="supervisor")
        env = dict(os.environ, PO_REPLAY_DIRS=",".join(replay))
        log(f"attempt {attempt}: launching pipeline -> {out} (replaying {len(replay)} log dirs)")
        with open(out + ".log", "w") as fh:
            rc = subprocess.call([os.path.join(HERE, "run_pipeline.sh"), out, args.python],
                                 stdout=fh, stderr=subprocess.STDOUT, env=env)
        pdf = os.path.join(out, "final_paper.pdf")
        if os.path.exists(pdf):
            with open(args.out_base + "_DONE.txt", "w") as fh:
                fh.write(pdf + "\n")
            log(f"SUCCESS: {pdf}")
            return 0
        log(f"attempt {attempt}: pipeline exited (rc={rc}) without a PDF; will resume with replay")
        calls = os.path.join(out, "claude_calls")
        if os.path.isdir(calls):
            replay.append(calls)
        time.sleep(30)
    log("giving up after max attempts")
    return 1


if __name__ == "__main__":
    sys.exit(main())
