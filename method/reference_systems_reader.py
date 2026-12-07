"""Track 2 (benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md A2.2): reference systems answered by a second reader.

Requests are those of reference_systems.py / reask.py 'refsys' with only the model changed:
  pi_F  : [system ANSWER_SYS_F.format(ctx), user question], T=0, max_tokens=120, judged by common.judge_rows
  pi_F+R: reask.FOLLOW turn for answers the ABS regex calls abstentions, T=0, sample_idx=100, judged again
Contexts (stage 2-0): the committed reference-system rows method/results/refsys_<system>_F.jsonl store the exact context
of every request (empty = "(nothing)"; oracle / bm25_ev / bm25_noev = the units selected by reference_systems.build with
k = 10 on LoCoMo and k = 3 on MemoryAgentBench), so they are reused verbatim; only LoCoMo categories 1-4 and
RULER-QA1/QA2 rows are kept (--bench locomo mab_ruler).
Long-context control (stage 2-4, --k-mab K --only qa1|qa2): bm25_ev on RULER with a larger k needs the raw
MemoryAgentBench document (reference_systems.mab_units -> benchmark_audit/data/mab_Accurate_Retrieval.parquet).
Output: <out>/refsys_<system>[_k<K>_<only>]_F.jsonl and ..._Freask.jsonl (tag in the name only for the k variants, so that
protocol_analysis / greedy_baseline read the stage-2-0 files under their usual names; --out defaults to method/results_llama)
usage: python reference_systems_reader.py --model M --tag T --systems empty oracle bm25_ev bm25_noev [--bench locomo mab_ruler]
                                          [--k-mab K --only qa1|qa2] [--dry-run] [--workers 16]
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import ANSWER_SYS_F, judge_rows, batch_chat, norm
from property_tests import ABS
from reask import FOLLOW
from infra.llm import estimate_cost, budget

HERE = Path(__file__).parent
KEEP = {"locomo": lambda r: r["bench"] == "LoCoMo", "mab_ruler": lambda r: r["bench"] == "MemoryAgentBench" and r["sub"] in ("ruler_qa1", "ruler_qa2")}


def saved_rows(system, benches):
    rows = [json.loads(l) for l in open(HERE / "results" / f"refsys_{system}_F.jsonl")]
    return [{k: v for k, v in r.items() if k not in ("pred", "correct", "protocol", "answerable")} for r in rows if any(KEEP[b](r) for b in benches)]


def long_rows(k, only):
    """bm25_ev on one RULER document with k chunks (stage 2-4); needs the raw MemoryAgentBench data."""
    from reference_systems import mab_units, select
    rows = []
    for ep in mab_units():
        for q in ep["questions"]:
            if q["sub"] != f"ruler_{only}" or not q["evidence"]:
                continue
            sel = select(q["scores"], q["evidence"], k, "bm25_ev", exclude=q["gold_chunks"])
            ctx = "\n\n".join(ep["units"][j] for j in sel)
            nc = norm(ctx)
            rows.append(dict(id=q["id"], bench="MemoryAgentBench", sub=q["sub"], system="bm25_ev", cluster=ep["id"], question=q["question"],
                             gold=q["gold"], ctx=ctx, has_gold=any(norm(g) and norm(g) in nc for g in q["gold"]), n_units=len(sel), k=k))
    return rows


def fr_share(tag, only):
    """Expected pi_F+R share for the long-context control: the reader's own pi_F regex-abstention share on the
    length-matched @thr64k configurations of the same RULER subset (as protocols_reader.estimate uses Qwen's share)."""
    import glob
    d = HERE / ("results_llama" if tag == "llama" else "results")
    fs = [f for f in glob.glob(str(d / ("protocols_mab_ruler_qa2_*@thr64k.jsonl" if only == "qa2" else "protocols_mab_ruler_*@thr64k.jsonl")))
          if (only == "qa2") == ("_qa2_" in f)]
    rows = [json.loads(l) for f in fs for l in open(f)]
    ans = [r for r in rows if r["answerable"]]
    return sum(bool(r.get("abst_F_regex")) for r in ans) / len(ans) if ans else 1.0


def req_F(model, r):
    return dict(model=model, messages=[{"role": "system", "content": ANSWER_SYS_F.format(ctx=r["ctx"])}, {"role": "user", "content": r["question"]}],
                temperature=0.0, max_tokens=120)


def req_FR(model, r):
    msgs = req_F(model, r)["messages"] + [{"role": "assistant", "content": r["pred"]}, {"role": "user", "content": FOLLOW}]
    return dict(model=model, messages=msgs, temperature=0.0, max_tokens=120, sample_idx=100)


def run(model, rows, workers):
    res = batch_chat([req_F(model, r) for r in rows], workers=workers, desc="answer")
    for r, x in zip(rows, res):
        r["pred"] = (x or {}).get("text", "") or ""; r["_err"] = x is None or bool((x or {}).get("error"))
    judge_rows(rows)
    for r in rows:
        if r["_err"]:
            r["correct"] = None
    fr = [dict(r) for r in rows]
    todo = [i for i, r in enumerate(fr) if ABS.search(r["pred"] or "")]
    res = batch_chat([req_FR(model, fr[i]) for i in todo], workers=workers, desc="reask")
    sub = []
    for i, x in zip(todo, res):
        fr[i] = dict(fr[i], pred_original=fr[i]["pred"], pred=(x or {}).get("text", "") or "", reasked=True, _err=x is None or bool((x or {}).get("error")))
        sub.append(fr[i])
    judge_rows(sub)
    for r in sub:
        if r["_err"]:
            r["correct"] = None
    return rows, fr, len(todo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--systems", nargs="+", default=["empty", "oracle", "bm25_ev", "bm25_noev"])
    ap.add_argument("--bench", nargs="+", default=["locomo", "mab_ruler"])
    ap.add_argument("--k-mab", type=int, default=None); ap.add_argument("--only", choices=["qa1", "qa2"], default=None)
    ap.add_argument("--out", default=str(HERE / "results_llama"))
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    out_dir = Path(a.out); out_dir.mkdir(exist_ok=True)
    jobs = []
    if a.k_mab:
        assert a.only and a.systems == ["bm25_ev"], "the long-context control is bm25_ev on one RULER document"
        jobs.append((f"bm25_ev_k{a.k_mab}_{a.only}_{a.tag}", long_rows(a.k_mab, a.only)))
    else:
        jobs += [(s, saved_rows(s, a.bench)) for s in a.systems]
    total = 0.0
    for name, rows in jobs:
        ntok = sum(len(r["ctx"]) / 4 + 120 for r in rows)
        n_j = sum(r["bench"] != "MemoryAgentBench" for r in rows)
        est = estimate_cost(a.model, 1, ntok, 40 * len(rows)) + estimate_cost("openai.gpt-oss-120b-1:0", n_j, 522, 55)
        est *= (1 + fr_share(a.tag, a.only)) if a.k_mab else 1.3   # follow-up turns resend the context
        total += est
        mean_tok = ntok / max(len(rows), 1)
        print(f"{a.tag} {name}: {len(rows)} rows, mean ~{mean_tok:.0f} input tokens, judge calls {n_j}, est ${est:.2f}")
    print(f"TOTAL est ${total:.2f}  spent ${budget()['spent_usd']:.2f}")
    if a.dry_run:
        return
    for name, rows in jobs:
        rF, rFR, n_re = run(a.model, rows, a.workers)
        for sfx, rs, proto in (("F", rF, "F"), ("Freask", rFR, "Freask")):
            with open(out_dir / f"refsys_{name}_{sfx}.jsonl", "w") as f:
                for r in rs:
                    f.write(json.dumps({k: v for k, v in r.items() if k != "_err"} | dict(protocol=proto, answerable=True, reader=a.tag), default=str) + "\n")
        print(f"{name}: {len(rF)} rows, re-asked {n_re}, unjudged F {sum(r['correct'] is None for r in rF)}, FR {sum(r['correct'] is None for r in rFR)}  "
              f"spent ${budget()['spent_usd']:.2f}", flush=True)


if __name__ == "__main__":
    main()
