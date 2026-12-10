"""Track 3: closed-book g and R_D5 of the LongMemEval subset under the S-file question dates
(benchmark_audit/EXTRA_PREREG_ADDENDUM_LME_DATES.md §1). Same design as the audit; only the date in the question changes.

Items : the answerable questions of benchmark_audit/results_lme/lme_subset_ids.json, question text
        "Current Date: <S question_date>\\nQuestion: <question>" (closed_book.load_lme format, longmemeval_s_cleaned.json).
Draws : Qwen3-235B F0_T0 (closed_book.py: FORCED_SYS, T=0, max_tokens=150) + F1_T0, F2_T0, F0_T1_s1-3 (prior_draws.DRAWS);
        Llama-3.3-70B F0_T0 (closed_book.py)                                   -> results_lme/prior_sdate_draws.jsonl
        Qwen3-235B E_T1_s1-3 (prior_draws EVAL_DRAWS)                          -> results_lme/prior_sdate_evalprompt.jsonl
        + reask.py 'evalprior' follow-up on ABS-regex abstentions                -> results_lme/prior_sdate_evalprompt_reask.jsonl
Judge : common.judge_rows (get_anscheck_prompt by question_type, openai.gpt-oss-120b).
R_D5(S) = no correct answer among the 7 draws; g(S) = mean of the 3 E_T1 draws; g''(S) = after the follow-up.
usage: python lme_prior_sdate.py [--dry-run]
"""
import argparse, datetime, json, sys
from pathlib import Path
HERE = Path(__file__).parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from common import judge_rows, batch_chat, FORCED_SYS
from prior_draws import DRAWS, EVAL_DRAWS, messages, eval_question
from property_tests import ABS
from reask import FOLLOW
from infra.llm import estimate_cost, budget

QWEN, LLAMA = "qwen.qwen3-235b-a22b-2507-v1:0", "meta.llama3-3-70b-instruct-v1:0"
QW_TAG, LL_TAG = "qwen3-235b-a22b-2507", "llama3-3-70b-instruct"
LRES = ROOT / "benchmark_audit/results_lme"
OUT = HERE / "results_lme"


def items():
    sub = json.load(open(LRES / "lme_subset_ids.json"))
    ids = set(i for i in sub["ids"] if not i.endswith("_abs"))
    out = []
    for x in json.load(open(ROOT / "benchmark_audit/data/longmemeval_s_cleaned.json")):
        if x["question_id"] in ids:
            out.append(dict(bench="LongMemEval", sub=x["question_type"], id=x["question_id"], qtype=x["question_type"], gold=str(x["answer"]),
                            q=f"Current Date: {x['question_date']}\nQuestion: {x['question']}", abstention=False))
    return sorted(out, key=lambda x: x["id"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    its = items()
    reqs, meta = [], []
    for x in its:
        reqs.append(dict(model=QWEN, messages=[{"role": "system", "content": FORCED_SYS}, {"role": "user", "content": x["q"]}], temperature=0.0, max_tokens=150))
        meta.append((x, QW_TAG, "F0_T0"))
        for draw, T, s in DRAWS:
            reqs.append(dict(model=QWEN, messages=messages(draw, x["q"]), temperature=T, max_tokens=150, sample_idx=s)); meta.append((x, QW_TAG, draw))
        reqs.append(dict(model=LLAMA, messages=[{"role": "system", "content": FORCED_SYS}, {"role": "user", "content": x["q"]}], temperature=0.0, max_tokens=150))
        meta.append((x, LL_TAG, "F0_T0"))
    ereqs, emeta = [], []
    for x in its:
        for draw, T, s in EVAL_DRAWS:
            ereqs.append(dict(model=QWEN, messages=messages(draw, eval_question(x)), temperature=T, max_tokens=120, sample_idx=s)); emeta.append((x, draw, T, s))
    est = (estimate_cost(QWEN, 6 * len(its), 150, 60) + estimate_cost(LLAMA, len(its), 150, 60) + estimate_cost(QWEN, 2 * len(ereqs), 300, 60)
           + estimate_cost("openai.gpt-oss-120b-1:0", len(reqs) + 2 * len(ereqs), 522, 55))
    print(f"items {len(its)}; closed-book draws {len(reqs)} (Qwen 6 + Llama 1 each); eval-prompt draws {len(ereqs)} (+ follow-up on abstentions); "
          f"est ${est:.2f} (upper bound)  spent ${budget()['spent_usd']:.2f}")
    if a.dry_run:
        return
    res = batch_chat(reqs, workers=16, desc="closed-book draws")
    rows = [dict(id=x["id"], bench=x["bench"], sub=x["sub"], qtype=x["qtype"], question=x["q"], gold=x["gold"], model=m, draw=d,
                 pred=(r or {}).get("text", "") or "", _err=r is None or bool((r or {}).get("error"))) for (x, m, d), r in zip(meta, res)]
    judge_rows(rows)
    with open(OUT / "prior_sdate_draws.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(dict({k: r[k] for k in ("id", "bench", "sub", "model", "draw", "pred")}, correct=None if r["_err"] else r["correct"])) + "\n")
    res = batch_chat(ereqs, workers=16, desc="eval-prompt draws")
    erows = [dict(id=x["id"], bench=x["bench"], sub=x["sub"], qtype=x["qtype"], question=eval_question(x), gold=x["gold"], model=QW_TAG, draw=d, _T=T, _s=s,
                  pred=(r or {}).get("text", "") or "", _err=r is None or bool((r or {}).get("error"))) for (x, d, T, s), r in zip(emeta, res)]
    judge_rows(erows)
    keep = ("id", "bench", "sub", "model", "draw", "pred")
    with open(OUT / "prior_sdate_evalprompt.jsonl", "w") as f:
        for r in erows:
            f.write(json.dumps(dict({k: r[k] for k in keep}, correct=None if r["_err"] else r["correct"])) + "\n")
    todo = [i for i, r in enumerate(erows) if not r["_err"] and ABS.search(r["pred"] or "")]
    rq = [dict(model=QWEN, messages=messages(erows[i]["draw"], erows[i]["question"]) + [{"role": "assistant", "content": erows[i]["pred"]}, {"role": "user", "content": FOLLOW}],
               temperature=erows[i]["_T"], max_tokens=120, sample_idx=erows[i]["_s"] + 100) for i in todo]
    print(f"follow-up: {len(todo)}/{len(erows)} eval-prompt draws abstained; re-asking", flush=True)
    res = batch_chat(rq, workers=16, desc="reask")
    sub = []
    for i, r in zip(todo, res):
        erows[i] = dict(erows[i], pred_original=erows[i]["pred"], pred=(r or {}).get("text", "") or "", reasked=True, _err=r is None or bool((r or {}).get("error")))
        sub.append(erows[i])
    judge_rows(sub)
    with open(OUT / "prior_sdate_evalprompt_reask.jsonl", "w") as f:
        for r in erows:
            f.write(json.dumps(dict({k: r[k] for k in keep}, correct=None if r["_err"] else r["correct"], reasked=r.get("reasked", False))) + "\n")
    n_unj = sum(r["_err"] or r.get("correct") is None for r in rows + erows)
    print(f"wrote results_lme/prior_sdate_*.jsonl: {len(rows)} closed-book rows, {len(erows)} eval-prompt rows, unjudged {n_unj}; "
          f"spent ${budget()['spent_usd']:.2f}")


if __name__ == "__main__":
    main()
