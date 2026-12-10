"""Track 2 (benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md A2.3): pi_A, pi_F and pi_F+R of a second reader on the saved
memory contexts. Only the reading model changes; the memory contexts are the ones Qwen3-235B produced and saved.

Input : benchmark_audit/results_v2/rescore_<bench>_<system>.jsonl (unpacked from results_v2_packed/; ctx saved per question)
pi_A  : every question re-answered with the request of rescore.run_episode ([system ANSWER_SYS.format(ctx), user question],
        T=0, max_tokens=120) -- the original protocols.py copied Qwen's pred_A instead -- and scored exactly as rescore.judge
        (LoCoMo: official LongMemEval answer check by openai.gpt-oss-120b, category 5 with the abstention variant;
        MemoryAgentBench: substring_em)
pi_F, pi_F+R : exactly as method/protocols.py (ANSWER_SYS_F; reask.FOLLOW with sample_idx=100 for answers the ABS regex
        calls abstentions; judged by common.judge_rows), model changed
Output: <out>/protocols_<bench>_<system>.jsonl with the fields of method/results/protocols_*.jsonl (+ "reader"), named as the
        main results so that protocol_analysis / robustness_analysis / abstention_transitions read them with RES = <out>.
usage: python protocols_reader.py --model M --tag T --bench locomo|mab_ruler|mab_ruler_qa2 --systems S [S ...] [--dry-run] [--workers 16]
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, ANSWER_SYS_F, judge_rows, batch_chat
from property_tests import ABS
from reask import FOLLOW
import rescore as RS                       # ANSWER_SYS, JUDGE, get_anscheck_prompt (benchmark_audit/rescore.py, unchanged)
from closed_book import substring_em
from infra.llm import estimate_cost, budget

V2 = ROOT / "benchmark_audit/results_v2"
HERE = Path(__file__).parent


def answerable(r, bench):
    return (r.get("category") != 5) if bench == "locomo" else True


def source(bench, system):
    return V2 / (f"rescore_mab_ruler_{system}_qa2.jsonl" if bench == "mab_ruler_qa2" else f"rescore_{bench}_{system}.jsonl")


def load(bench, system):
    rows = [json.loads(l) for l in open(source(bench, system))]
    if bench.startswith("mab_ruler"):
        rows = [r for r in rows if r.get("sub") == ("ruler_qa2" if bench == "mab_ruler_qa2" else "ruler_qa1")]
    return rows


def req_A(model, r):
    return dict(model=model, messages=[{"role": "system", "content": RS.ANSWER_SYS.format(ctx=r["ctx"])}, {"role": "user", "content": r["question"]}],
                temperature=0.0, max_tokens=120)


def req_F(model, o):
    return dict(model=model, messages=[{"role": "system", "content": ANSWER_SYS_F.format(ctx=o["ctx"])}, {"role": "user", "content": o["question"]}],
                temperature=0.0, max_tokens=120)


def req_FR(model, o):
    return dict(model=model, messages=req_F(model, o)["messages"] + [{"role": "assistant", "content": o["pred_F"]}, {"role": "user", "content": FOLLOW}],
                temperature=0.0, max_tokens=120, sample_idx=100)


def judge_A_request(r):
    """rescore.judge's LoCoMo request (returns None for MemoryAgentBench, which is scored by substring_em)."""
    if r.get("abstention"):
        p = RS.get_anscheck_prompt("single-session-user", r["question"], "The conversation does not contain this information.", r["pred"], abstention=True)
    else:
        p = RS.get_anscheck_prompt("single-session-user", r["question"], r["gold"], r["pred"])
    return dict(model=RS.JUDGE, messages=[{"role": "user", "content": p}], temperature=0.0, max_tokens=600, reasoning_effort="low")


def judge_A(rows, bench, workers):
    if bench != "locomo":
        for r in rows:
            r["correct"] = None if r["_errA"] else bool(substring_em(r["pred"], r["gold"]))
        return
    todo = [r for r in rows if not r["_errA"]]
    res = batch_chat([judge_A_request(r) for r in todo], workers=workers, desc="judge A")
    for r in rows:
        r["correct"] = None
    for r, x in zip(todo, res):
        if x is not None and not x.get("error"):
            r["correct"] = "yes" in (x.get("text") or "").lower()[:20]


def estimate(model, bench, system):
    """Upper-bound cost: context chars / 4 + 250 tokens per call; pi_F+R share from Qwen's pi_F abstention rate on this config."""
    rows = load(bench, system)
    q = HERE / "results" / f"protocols_{bench}_{system}.jsonl"
    fr = 0.5
    if q.exists():
        qr = [json.loads(l) for l in open(q)]
        ans = [r for r in qr if r["answerable"]]
        fr = sum(bool(r.get("abst_F_regex")) for r in ans) / max(len(ans), 1)
    ans = [r for r in rows if answerable(r, bench)]
    tok_A = sum(len(r["ctx"]) / 4 + 250 for r in rows); tok_F = sum(len(r["ctx"]) / 4 + 250 for r in ans)
    n_out = len(rows) + len(ans) * (1 + fr)
    e = estimate_cost(model, 1, tok_A + tok_F * (1 + fr), 0) + estimate_cost(model, int(n_out), 0, 40)
    if bench == "locomo":
        e += estimate_cost("openai.gpt-oss-120b-1:0", int(len(rows) + len(ans) * (1 + fr)), 522, 55)
    return e, len(rows), len(ans), fr, (tok_A / max(len(rows), 1))


def run(model, tag, bench, system, out_dir, workers):
    rows = load(bench, system)
    for r in rows:
        r["_errA"] = False
    res = batch_chat([req_A(model, r) for r in rows], workers=workers, desc=f"{system} pi_A")
    for r, x in zip(rows, res):
        r["pred"] = (x or {}).get("text", "") or ""; r["_errA"] = x is None or bool((x or {}).get("error"))
    judge_A(rows, bench, workers)
    out = []
    for r in rows:
        out.append(dict(id=r["id"], system=system, bench=bench, cluster=r["episode"], category=r.get("category"), sub=r.get("sub"),
                        answerable=answerable(r, bench), question=r["question"], gold=r["gold"], ctx=r["ctx"], ctx_chars=r["ctx_chars"],
                        pred_A=r["pred"], correct_A=r["correct"], abst_A_regex=bool(ABS.search(r["pred"] or "")), reader=tag))
    ans = [o for o in out if o["answerable"]]
    res = batch_chat([req_F(model, o) for o in ans], workers=workers, desc=f"{system} pi_F")
    errF = set()
    for o, x in zip(ans, res):
        o["pred_F"] = (x or {}).get("text", "") or ""
        o["abst_F_regex"] = bool(ABS.search(o["pred_F"]))
        if x is None or x.get("error"):
            errF.add(o["id"])
    jr = [dict(bench="LoCoMo" if bench == "locomo" else "MemoryAgentBench", question=o["question"], gold=o["gold"], pred=o["pred_F"]) for o in ans]
    judge_rows(jr, workers=workers, desc=f"{system} judge F")
    for o, j in zip(ans, jr):
        o["correct_F"] = None if o["id"] in errF else j["correct"]
    todo = [o for o in ans if o["abst_F_regex"] and o["id"] not in errF]
    res = batch_chat([req_FR(model, o) for o in todo], workers=workers, desc=f"{system} pi_F+R")
    errFR = set()
    for o, x in zip(todo, res):
        o["pred_FR"] = (x or {}).get("text", "") or ""
        if x is None or x.get("error"):
            errFR.add(o["id"])
    jr = [dict(bench="LoCoMo" if bench == "locomo" else "MemoryAgentBench", question=o["question"], gold=o["gold"], pred=o["pred_FR"]) for o in todo]
    judge_rows(jr, workers=workers, desc=f"{system} judge FR")
    for o, j in zip(todo, jr):
        o["correct_FR"] = None if o["id"] in errFR else j["correct"]
    for o in ans:
        if not o["abst_F_regex"] or o["id"] in errF:
            o["pred_FR"], o["correct_FR"] = o["pred_F"], o["correct_F"]
        o["abst_FR_regex"] = bool(ABS.search(o["pred_FR"]))
    with open(out_dir / f"protocols_{bench}_{system}.jsonl", "w") as f:
        for o in out:
            f.write(json.dumps({k: v for k, v in o.items() if k != "ctx"}, default=str) + "\n")
    n_unj = sum(o.get("correct_A") is None for o in out) + sum(o.get("correct_F") is None for o in ans) + sum(o.get("correct_FR") is None for o in ans)
    n_empty = sum(not (o.get("pred_A") or "").strip() for o in out) + sum(not (o.get("pred_F") or "").strip() for o in ans)
    print(f"{bench} {system}: {len(out)} rows, {len(ans)} answerable, pi_F abstained {len(todo)}, unjudged {n_unj}, empty predictions {n_empty}, "
          f"failed calls A/F/FR {sum(r['_errA'] for r in rows)}/{len(errF)}/{len(errFR)}, spent ${budget()['spent_usd']:.2f}", flush=True)
    return n_unj, n_empty


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--bench", required=True, choices=["locomo", "mab_ruler", "mab_ruler_qa2"])
    ap.add_argument("--systems", nargs="+", required=True)
    ap.add_argument("--out", default=str(HERE / "results_llama"))
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    out_dir = Path(a.out); out_dir.mkdir(exist_ok=True)
    tot = 0.0
    for s in a.systems:
        e, n, na, fr, mt = estimate(a.model, a.bench, s)
        tot += e
        print(f"{a.tag} {a.bench} {s}: {n} rows ({na} answerable), mean ~{mt:.0f} input tokens, pi_F+R share (Qwen) {fr:.2f}, est ${e:.2f}")
    print(f"TOTAL est ${tot:.2f}  spent ${budget()['spent_usd']:.2f}")
    if a.dry_run:
        return
    for s in a.systems:
        run(a.model, a.tag, a.bench, s, out_dir, a.workers)


if __name__ == "__main__":
    main()
