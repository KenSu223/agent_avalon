"""Track 2, stage 2-0 (benchmark_audit/EXTRA_EXPERIMENTS_RUNBOOK.md A2.1): closed-book draws of a second reader.

Based on method/prior_draws.py: the request construction is the same code (prior_draws.messages / eval_question, the same
temperature, max_tokens and sample_idx); only the model differs.
  --variant default : F1_T0, F2_T0, F0_T1_s1-3 (with the existing F0_T0 closed-book draw: the reader's 6 draws, for R_reader)
                      -> <out>/prior_draws_<tag>.jsonl
  --variant eval    : E_T1_s1-3 under the pi_F evaluation prompt with context "(nothing)" (g')
                      -> <out>/prior_draws_<tag>_evalprompt.jsonl
                      then the compliance follow-up of reask.py on the abstained draws (g'' for PCS under pi_F+R, which
                      protocol_analysis.analyse reads) -> <out>/prior_draws_<tag>_evalprompt_reask.jsonl
Items: answerable items of the selected benchmarks (--bench locomo mab_ruler = LoCoMo categories 1-4 and MemoryAgentBench
RULER-QA1/QA2). The raw benchmark files (benchmark_audit/data/) are not on this machine, so the items are rebuilt from the
committed closed-book audit rows (benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl, proto "forced"), which
store the item dicts of closed_book.load_* (id, bench, sub, q, gold, qtype, abstention). items() checks the rebuild against
the committed files (see s0_reader_identity.py).
usage: python prior_draws_reader.py --model M --tag T --variant default|eval [--bench locomo mab_ruler] [--dry-run] [--workers 16]
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import ROOT, judge_rows, batch_chat
from prior_draws import DRAWS, EVAL_DRAWS, messages, eval_question
from property_tests import ABS
from reask import FOLLOW
from infra.llm import estimate_cost, budget

OUT = Path(__file__).parent / "results_llama"
CB = ROOT / "benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl"
BENCH = {"locomo": lambda x: x["bench"] == "LoCoMo", "mab_ruler": lambda x: x["bench"] == "MemoryAgentBench" and x["sub"] in ("ruler_qa1", "ruler_qa2"),
         "longmemeval": lambda x: x["bench"] == "LongMemEval", "mab_all": lambda x: x["bench"] == "MemoryAgentBench"}


def items(benches=None):
    """Answerable closed-book items (= common.answerable_items()), rebuilt from the committed audit rows."""
    out = []                     # no de-duplication: like answerable_items(), the 5 EventQA documents share ids
    for l in open(CB):
        r = json.loads(l)
        if r["bench"] == "PrefEval" or r["proto"] != "forced" or r["abstention"]:
            continue
        x = {k: r[k] for k in ("bench", "sub", "id", "q", "gold", "qtype", "abstention") if k in r}
        if benches is None or any(BENCH[b](x) for b in benches):
            out.append(x)
    return out


def requests(model, variant, its):
    draws = EVAL_DRAWS if variant == "eval" else DRAWS
    reqs, meta = [], []
    for x in its:
        for draw, T, s in draws:
            q = eval_question(x) if variant == "eval" else x["q"]
            reqs.append(dict(model=model, messages=messages(draw, q), temperature=T, max_tokens=120 if variant == "eval" else 150, sample_idx=s))
            meta.append((x, draw))
    return reqs, meta


def reask_requests(model, rows, item_by_id):
    """reask.py 'evalprior' with the model as a parameter: follow-up turn on draws the ABS regex calls abstentions."""
    todo = [i for i, r in enumerate(rows) if ABS.search(r["pred"] or "")]
    reqs = []
    for i in todo:
        r = rows[i]; x = item_by_id[r["id"]]
        msgs = messages(r["draw"], eval_question(x)) + [{"role": "assistant", "content": r["pred"]}, {"role": "user", "content": FOLLOW}]
        reqs.append(dict(model=model, messages=msgs, temperature=1.0, max_tokens=120, sample_idx=int(r["draw"][-1]) + 100))
    return todo, reqs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--variant", default="default", choices=["default", "eval"])
    ap.add_argument("--bench", nargs="+", default=["locomo", "mab_ruler"])
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    its = items(a.bench)
    reqs, meta = requests(a.model, a.variant, its)
    n_j = sum(x["bench"] != "MemoryAgentBench" for x, _ in meta)
    est = estimate_cost(a.model, len(reqs), 130, 40) + estimate_cost("openai.gpt-oss-120b-1:0", n_j, 522, 55)
    if a.variant == "eval":   # follow-up on abstained draws: at most all draws again with ~2x input (upper bound)
        est += estimate_cost(a.model, len(reqs), 300, 40) + estimate_cost("openai.gpt-oss-120b-1:0", n_j, 522, 55)
    print(f"{a.tag} variant {a.variant}: items {len(its)} ({', '.join(a.bench)})  answer calls {len(reqs)}  judge calls {n_j}  "
          f"est ${est:.2f} (upper bound)  spent ${budget()['spent_usd']:.2f}")
    if a.dry_run:
        return
    res = batch_chat(reqs, workers=a.workers, desc="draws")
    rows = [dict(id=x["id"], bench=x["bench"], sub=x["sub"], qtype=x.get("qtype"), question=x["q"], gold=x["gold"], model=a.tag, draw=draw,
                 pred=(r or {}).get("text", "") or "", _err=(r is None or bool((r or {}).get("error")))) for (x, draw), r in zip(meta, res)]
    judge_rows(rows)
    for r in rows:
        if r["_err"]:
            r["correct"] = None                         # failed call: unjudged, a rerun fills it from the cache
    sfx = "_evalprompt" if a.variant == "eval" else ""
    out = OUT / f"prior_draws_{a.tag}{sfx}.jsonl"
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps({k: r[k] for k in ("id", "bench", "sub", "model", "draw", "pred", "correct")}, default=str) + "\n")
    miss = sum(r["correct"] is None for r in rows)
    print(f"wrote {out} ({len(rows)} rows, {miss} unjudged)  spent ${budget()['spent_usd']:.2f}")
    if a.variant == "eval":
        by_id = {x["id"]: x for x in its}
        todo, rq = reask_requests(a.model, rows, by_id)
        print(f"follow-up: {len(todo)}/{len(rows)} draws abstained by the ABS regex; re-asking", flush=True)
        res = batch_chat(rq, workers=a.workers, desc="reask")
        sub = []
        for i, x in zip(todo, res):
            rows[i] = dict(rows[i], pred_original=rows[i]["pred"], pred=(x or {}).get("text", "") or "", reasked=True,
                           question=eval_question(by_id[rows[i]["id"]]), _err=(x is None or bool((x or {}).get("error"))))
            sub.append(rows[i])
        judge_rows(sub)
        for r in sub:
            if r["_err"]:
                r["correct"] = None
        out2 = OUT / f"prior_draws_{a.tag}_evalprompt_reask.jsonl"
        with open(out2, "w") as f:
            for r in rows:
                f.write(json.dumps({k: r.get(k) for k in ("id", "bench", "sub", "model", "draw", "pred", "correct", "reasked")}, default=str) + "\n")
        print(f"wrote {out2} ({len(rows)} rows, {sum(r['correct'] is None for r in rows)} unjudged)  spent ${budget()['spent_usd']:.2f}")


if __name__ == "__main__":
    main()
