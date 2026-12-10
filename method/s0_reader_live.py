"""Track 2 substitute S0, live part (benchmark_audit/EXTRA_PREREG_ADDENDUM_S0.md §1). Paid (~$1-2), Qwen3-235B only.

A random sample (seed 2026) of 150 answerable (configuration, question) pairs per benchmark -- LoCoMo categories 1-4,
RULER-QA1, RULER-QA2 -- drawn uniformly over all of the benchmark's configurations (main, @thr64k, full_history), is
re-answered under pi_F by protocols_reader.req_F with the model set to Qwen3-235B (the request of method/protocols.py)
and judged as in the main run (common.judge_rows). Reproduction = share of sampled pairs whose correct_F equals the
committed correct_F (method/results/protocols_*.jsonl); also the share with an identical answer text.
Threshold (PI, 2026-12-06): >= 0.95 pooled over the three benchmarks; below it no second-reader call is made.
Output: method/results_llama/s0_live.json
usage: python s0_reader_live.py [--dry-run]
"""
import argparse, glob, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from common import READER, judge_rows, batch_chat
import protocols_reader as PR
from infra.llm import estimate_cost, budget

N_PER_BENCH = 150
THRESHOLD = 0.95


def pairs(bench):
    out = []
    for f in sorted(glob.glob(str(HERE / f"results/protocols_{bench}_*.jsonl"))):
        system = Path(f).stem[len(f"protocols_{bench}_"):]
        if bench == "mab_ruler" and Path(f).name.startswith("protocols_mab_ruler_qa2_"):
            continue
        q = [json.loads(l) for l in open(f)]
        if not q:
            continue
        out += [(system, r["id"]) for r in q if r["answerable"]]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    rng = np.random.default_rng(2026)
    sample = []
    for bench in ("locomo", "mab_ruler", "mab_ruler_qa2"):
        P = pairs(bench)
        idx = rng.choice(len(P), N_PER_BENCH, replace=False)
        sample += [(bench, *P[i]) for i in sorted(idx)]
    ctx_cache, main_cache = {}, {}
    rows = []
    for bench, system, iid in sample:
        if (bench, system) not in ctx_cache:
            ctx_cache[(bench, system)] = {r["id"]: r for r in PR.load(bench, system)}
            main_cache[(bench, system)] = {r["id"]: r for r in map(json.loads, open(HERE / f"results/protocols_{bench}_{system}.jsonl"))}
        r = ctx_cache[(bench, system)][iid]; q = main_cache[(bench, system)][iid]
        rows.append(dict(bench=bench, system=system, id=iid, question=r["question"], gold=r["gold"], ctx=r["ctx"],
                         stored_pred=q["pred_F"], stored_correct=q["correct_F"]))
    ntok = sum(len(r["ctx"]) / 4 + 250 for r in rows)
    est = estimate_cost(READER, 1, ntok, 40 * len(rows)) + estimate_cost("openai.gpt-oss-120b-1:0", sum(r["bench"] == "locomo" for r in rows), 522, 55)
    print(f"sample {len(rows)} pairs ({N_PER_BENCH} per benchmark) over {len({(r['bench'], r['system']) for r in rows})} configurations; "
          f"~{ntok/1e6:.2f}M input tokens; est ${est:.2f}  spent ${budget()['spent_usd']:.2f}")
    if a.dry_run:
        return
    res = batch_chat([PR.req_F(READER, r) for r in rows], workers=6, desc="s0 live")
    for r, x in zip(rows, res):
        r["pred"] = (x or {}).get("text", "") or ""; r["_err"] = x is None or bool((x or {}).get("error"))
    jr = [dict(bench="LoCoMo" if r["bench"] == "locomo" else "MemoryAgentBench", question=r["question"], gold=r["gold"], pred=r["pred"]) for r in rows]
    judge_rows(jr)
    for r, j in zip(rows, jr):
        r["correct"] = None if r["_err"] else j["correct"]
    ok_rows = [r for r in rows if r["correct"] is not None]
    J = {"n": len(rows), "n_judged": len(ok_rows), "threshold": THRESHOLD, "per_bench": {}}
    for b in ("locomo", "mab_ruler", "mab_ruler_qa2", None):
        rs = [r for r in ok_rows if b is None or r["bench"] == b]
        agree = float(np.mean([bool(r["correct"]) == bool(r["stored_correct"]) for r in rs])) if rs else float("nan")
        same_text = float(np.mean([r["pred"].strip() == (r["stored_pred"] or "").strip() for r in rs])) if rs else float("nan")
        J["per_bench"][b or "pooled"] = dict(n=len(rs), correct_F_agreement=agree, identical_text=same_text)
        print(f"{b or 'pooled':14s} n={len(rs):3d}  correct_F agreement {agree:.4f}  identical answer text {same_text:.4f}")
    rate = J["per_bench"]["pooled"]["correct_F_agreement"]
    # failed calls count against the check
    J["reproduction_rate"] = rate * len(ok_rows) / len(rows)
    J["passed"] = bool(J["reproduction_rate"] >= THRESHOLD)
    J["disagreements"] = [dict(bench=r["bench"], system=r["system"], id=r["id"], stored=r["stored_pred"][:80], now=r["pred"][:80],
                               stored_correct=r["stored_correct"], now_correct=r["correct"]) for r in ok_rows if bool(r["correct"]) != bool(r["stored_correct"])]
    (PR.HERE / "results_llama").mkdir(exist_ok=True)
    (PR.HERE / "results_llama/s0_live.json").write_text(json.dumps(J, indent=1, default=str))
    print(f"S0' live (Track 2): reproduction {J['reproduction_rate']:.4f} (failed calls counted as not reproduced) -> {'PASS' if J['passed'] else 'FAIL'}; "
          f"spent ${budget()['spent_usd']:.2f}")


if __name__ == "__main__":
    main()
