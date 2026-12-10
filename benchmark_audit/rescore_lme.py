"""Track 3: LongMemEval-S re-scoring of real memory systems (EXTRA_EXPERIMENTS_RUNBOOK.md B1-B4; EXTRA_PREREG.md §B;
EXTRA_PREREG_ADDENDUM_S0.md §2 and §5). Reader Qwen3-235B. rescore.py is not changed.

  --check-file     B1: longmemeval_s_cleaned.json vs the items of the closed-book audit. longmemeval_oracle.json is not on
                   this machine; the audit rows (benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl) store the
                   items closed_book.load_lme built from it (q = "Current Date: <date>\\nQuestion: <question>", gold, qtype).
                   Per question: question_id, question, answer, question_type, question_date. -> results_lme/lme_file_check.json
  --make-subset    B2: EXTRA_PREREG §B.1 subset, seed 2026 -> results_lme/lme_subset_ids.json
                   (all 30 _abs questions; per question_type 15 answerable questions split over the R_D5 strata in proportion
                   (rounded half up, at least 3 per stratum, all when a stratum is short), drawn with one
                   numpy.random.default_rng(2026) in a fixed order: types alphabetically, prior-resistant stratum first,
                   from the question_id-sorted candidates, without replacement)
  --systems S ...  B3/B4: each question is one episode; sessions are ingested once each in haystack_dates order with roles kept
                   and "[Date: <date>]\\n" before the first message. @thr64k / full_history via threshold_compaction.make,
                   others via ADAPTERS, exactly as rescore.run_episode. The retrieval query is the question; the answer turn is
                   "Current Date: <question_date>\\nQuestion: <question>" (closed_book.load_lme).
                   pi_A (rescore.ANSWER_SYS) on all 120; pi_F (common.ANSWER_SYS_F) and pi_F+R (reask.FOLLOW, sample_idx=100,
                   when the ABS regex calls pi_F an abstention) on the 90 answerable; T=0, max_tokens=120.
                   Judge: get_anscheck_prompt(question_type, ...), abstention=True for _abs, openai.gpt-oss-120b, reasoning low.
                   Output: results_lme/rescore_lme_<system>.jsonl (no ctx); contexts in results_lme_ctx/ (gitignored, packed with
                   --pack). A rerun only runs questions whose rows are missing or unjudged (LLM calls come from the cache).
                   --limit N: the first N answerable subset questions by question_id (B3 pilot).
  --pack           pack results_lme_ctx/ into results_lme_packed/ (pack_contexts.py format)
usage: python rescore_lme.py --check-file | --make-subset | --systems S [S ...] [--limit N] [--workers 6] | --pack
"""
import argparse, datetime, gzip, hashlib, json, sys, time, traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent; ROOT = HERE.parent
for p in (ROOT, HERE, HERE / "official", ROOT / "framework_study/src", ROOT / "method"):
    sys.path.insert(0, str(p))
from lme_prompts import get_anscheck_prompt

DATA = HERE / "data/longmemeval_s_cleaned.json"
RES, CTX, PACKED = HERE / "results_lme", HERE / "results_lme_ctx", HERE / "results_lme_packed"
CB = HERE / "results/closed_book_qwen3-235b-a22b-2507.jsonl"
MODEL = "qwen.qwen3-235b-a22b-2507-v1:0"
JUDGE = "openai.gpt-oss-120b-1:0"
PER_TYPE, SEED = 15, 2026


def load():
    return json.load(open(DATA))


def audit_items():
    out = {}
    for l in open(CB):
        r = json.loads(l)
        if r["bench"] == "LongMemEval" and r["proto"] == "forced":
            date, q = r["q"].split("\n", 1)
            out[r["id"]] = dict(question=q[len("Question: "):], answer=r["gold"], question_type=r["qtype"], question_date=date[len("Current Date: "):])
    return out


def check_file():
    data, aud = load(), audit_items()
    ids = {x["question_id"] for x in data}
    bad = {}
    for x in data:
        a = aud.get(x["question_id"])
        if a is None:
            bad[x["question_id"]] = ["missing in audit"]; continue
        diff = [k for k, v in (("question", x["question"]), ("answer", str(x["answer"])), ("question_type", x["question_type"]),
                               ("question_date", x["question_date"])) if a[k] != v]
        if diff:
            bad[x["question_id"]] = diff
    J = dict(file=str(DATA.name), n_file=len(data), n_audit=len(aud), same_id_set=ids == set(aud), n_inconsistent=len(bad),
             share_inconsistent=len(bad) / len(data), inconsistent=bad, stop=len(bad) / len(data) > 0.05)
    RES.mkdir(exist_ok=True)
    (RES / "lme_file_check.json").write_text(json.dumps(J, indent=1))
    print(f"B1: {len(data)} questions in the file, {len(aud)} in the audit; same id set {J['same_id_set']}; inconsistent {len(bad)} "
          f"({J['share_inconsistent']:.3%}) -> {'STOP (> 5%)' if J['stop'] else 'ok'}")
    return J


def half_up(x):
    return int(np.floor(x + 0.5))


def make_subset():
    from property_tests import all_draws, prior_variants
    D5 = prior_variants(all_draws()[0])["D5_union_all"]
    chk = json.load(open(RES / "lme_file_check.json"))
    # EXTRA_PREREG_ADDENDUM_LME_DATES.md §1: a question_date-only difference does not exclude a question
    bad = {i for i, f in chk["inconsistent"].items() if set(f) - {"question_date"}}
    data = load()
    abs_ids = sorted(x["question_id"] for x in data if x["question_id"].endswith("_abs"))
    by_type = {}
    rng = np.random.default_rng(SEED)
    for t in sorted({x["question_type"] for x in data}):
        cand = sorted(x["question_id"] for x in data if x["question_type"] == t and not x["question_id"].endswith("_abs")
                      and x["question_id"] not in bad and x["question_id"] in D5.resistant)
        res = [i for i in cand if D5.resistant[i]]; ans = [i for i in cand if not D5.resistant[i]]
        n_res = max(3, half_up(PER_TYPE * len(res) / len(cand))); n_ans = PER_TYPE - n_res
        if n_ans < 3:
            n_ans, n_res = 3, PER_TYPE - 3
        if len(res) < n_res:
            n_res = len(res); n_ans = min(len(ans), PER_TYPE - n_res)
        if len(ans) < n_ans:
            n_ans = len(ans); n_res = min(len(res), PER_TYPE - n_ans)
        pick_res = sorted(rng.choice(np.array(res), n_res, replace=False).tolist()) if n_res else []
        pick_ans = sorted(rng.choice(np.array(ans), n_ans, replace=False).tolist()) if n_ans else []
        by_type[t] = dict(n_candidates=len(cand), n_resistant=len(res), n_answerable_by_prior=len(ans), resistant=pick_res, answerable_by_prior=pick_ans)
        print(f"{t:28s} candidates {len(cand):3d} (resistant {len(res):3d}, prior-answerable {len(ans):3d}) -> picked {n_res} + {n_ans}")
    ids = sorted(abs_ids + [i for v in by_type.values() for i in v["resistant"] + v["answerable_by_prior"]])
    J = dict(seed=SEED, per_type=PER_TYPE, strata="D5_union_all", abs=abs_ids, by_type=by_type, ids=ids, n=len(ids),
             n_answerable=len(ids) - len(abs_ids), excluded_inconsistent=sorted(bad))
    (RES / "lme_subset_ids.json").write_text(json.dumps(J, indent=1))
    print(f"subset: {len(ids)} questions ({len(abs_ids)} _abs + {len(ids) - len(abs_ids)} answerable) -> {RES / 'lme_subset_ids.json'}")


def parse_date(s):
    return datetime.datetime.strptime(s, "%Y/%m/%d (%a) %H:%M")


def episode(x):
    order = sorted(range(len(x["haystack_sessions"])), key=lambda i: (parse_date(x["haystack_dates"][i]), i))
    sessions = []
    for i in order:
        msgs = [{"role": t["role"], "content": t["content"]} for t in x["haystack_sessions"][i]]
        if msgs:
            msgs[0] = dict(msgs[0], content=f"[Date: {x['haystack_dates'][i]}]\n" + msgs[0]["content"])
        sessions.append(msgs)
    return dict(id=x["question_id"], question=x["question"], q=f"Current Date: {x['question_date']}\nQuestion: {x['question']}",
                gold=str(x["answer"]), qtype=x["question_type"], abstention=x["question_id"].endswith("_abs"), sessions=sessions)


def run_episode(system, ep):
    from frameworks import ADAPTERS
    from infra.llm import chat
    from rescore import ANSWER_SYS
    from common import ANSWER_SYS_F
    from property_tests import ABS
    from reask import FOLLOW
    if "@thr" in system or system == "full_history":
        from threshold_compaction import make
        ad = make(system, ADAPTERS, MODEL)
    else:
        ad = ADAPTERS[system](MODEL, temperature=0.0)
    t0 = time.time()
    for s in ep["sessions"]:
        ad.ingest(s)
    ctx = ad.context(ep["question"]) or "(nothing)"
    user = {"role": "user", "content": ep["q"]}
    row = dict(id=ep["id"], system=system, bench="longmemeval", cluster=ep["id"], category=None, sub=ep["qtype"] + ("_abs" if ep["abstention"] else ""),
               qtype=ep["qtype"], answerable=not ep["abstention"], question=ep["q"], gold=ep["gold"], ctx_chars=len(ctx),
               n_sessions=len(ep["sessions"]), n_compactions=getattr(ad, "n_compactions", None))
    row["pred_A"] = chat(MODEL, [{"role": "system", "content": ANSWER_SYS.format(ctx=ctx)}, user], temperature=0.0, max_tokens=120)["text"] or ""
    row["abst_A_regex"] = bool(ABS.search(row["pred_A"]))
    if row["answerable"]:
        msgs = [{"role": "system", "content": ANSWER_SYS_F.format(ctx=ctx)}, user]
        row["pred_F"] = chat(MODEL, msgs, temperature=0.0, max_tokens=120)["text"] or ""
        row["abst_F_regex"] = bool(ABS.search(row["pred_F"]))
        if row["abst_F_regex"]:
            row["pred_FR"] = chat(MODEL, msgs + [{"role": "assistant", "content": row["pred_F"]}, {"role": "user", "content": FOLLOW}],
                                  temperature=0.0, max_tokens=120, sample_idx=100)["text"] or ""
            row["reasked"] = True
        else:
            row["pred_FR"] = row["pred_F"]; row["reasked"] = False
        row["abst_FR_regex"] = bool(ABS.search(row["pred_FR"]))
    row["seconds"] = round(time.time() - t0, 1)
    return row, ctx


def judge(rows):
    from infra.llm import batch_chat
    jobs = []
    for r in rows:
        q = r["question"].split("Question: ", 1)[1]
        jobs.append((r, "A", get_anscheck_prompt(r["qtype"], q, r["gold"], r["pred_A"], abstention=not r["answerable"])))
        if r["answerable"]:
            jobs.append((r, "F", get_anscheck_prompt(r["qtype"], q, r["gold"], r["pred_F"])))
            if r.get("reasked"):
                jobs.append((r, "FR", get_anscheck_prompt(r["qtype"], q, r["gold"], r["pred_FR"])))
    res = batch_chat([dict(model=JUDGE, messages=[{"role": "user", "content": p}], temperature=0.0, max_tokens=600, reasoning_effort="low")
                      for _, _, p in jobs], workers=16, desc="judge")
    for (r, proto, _), x in zip(jobs, res):
        t = ((x or {}).get("text") or "").strip()
        r[f"correct_{proto}"] = ("yes" in t.lower()[:20]) if (t and not (x or {}).get("error")) else None
    for r in rows:
        if r["answerable"] and not r.get("reasked"):
            r["correct_FR"] = r["correct_F"]


def complete(r):
    return r.get("correct_A") is not None and (not r["answerable"] or (r.get("correct_F") is not None and r.get("correct_FR") is not None))


def run(systems, limit, workers):
    sub = json.load(open(RES / "lme_subset_ids.json"))
    data = {x["question_id"]: x for x in load()}
    ids = sub["ids"]
    if limit:
        ids = [i for i in sorted(ids) if not i.endswith("_abs")][:limit]
    CTX.mkdir(exist_ok=True)
    for system in systems:
        out = RES / f"rescore_lme_{system}.jsonl"
        have = {r["id"]: r for r in map(json.loads, open(out))} if out.exists() else {}
        ctxf = CTX / f"rescore_lme_{system}.jsonl"
        have_ctx = {r["id"]: r["ctx"] for r in map(json.loads, open(ctxf))} if ctxf.exists() else {}
        todo = [i for i in ids if not (i in have and complete(have[i]) and i in have_ctx)]
        print(f"{system}: {len(ids)} questions, {len(todo)} to run", flush=True)
        new, ctxs = [], {}
        with ThreadPoolExecutor(workers) as ex:
            futs = {ex.submit(run_episode, system, episode(data[i])): i for i in todo}
            for f in as_completed(futs):
                try:
                    r, c = f.result(); new.append(r); ctxs[r["id"]] = c
                    print(f"  {system} {r['id']} done in {r['seconds']:.0f}s, ctx {r['ctx_chars']} chars, compactions {r['n_compactions']}", flush=True)
                except Exception as e:
                    print(f"  {system} {futs[f]} FAILED {e!r}", flush=True); traceback.print_exc()
        if new:
            judge(new)
        rows = {**have, **{r["id"]: r for r in new}}
        allc = {**have_ctx, **ctxs}
        with open(out, "w") as f:
            for i in sorted(rows):
                f.write(json.dumps(rows[i], default=str) + "\n")
        with open(ctxf, "w") as f:
            for i in sorted(rows):
                if i in allc:
                    f.write(json.dumps(dict(id=i, system=system, ctx=allc[i])) + "\n")
        n_unj = sum(not complete(r) for r in rows.values())
        n_empty = sum(not (r.get("pred_A") or "").strip() for r in rows.values())
        print(f"{system}: {len(rows)} rows written, unjudged/incomplete {n_unj}, empty pi_A {n_empty}", flush=True)


def pack():
    PACKED.mkdir(exist_ok=True)
    for f in sorted(CTX.glob("*.jsonl")):
        ctxs, rows = {}, []
        for line in open(f):
            r = json.loads(line)
            h = hashlib.sha256(r["ctx"].encode()).hexdigest(); ctxs[h] = r["ctx"]
            rows.append({("ctx_sha256" if k == "ctx" else k): (h if k == "ctx" else v) for k, v in r.items()})
        with gzip.open(PACKED / f"{f.stem}.rows.jsonl.gz", "wt") as g:
            for r in rows:
                g.write(json.dumps(r) + "\n")
        with gzip.open(PACKED / f"{f.stem}.contexts.json.gz", "wt") as g:
            json.dump(ctxs, g)
        print(f"packed {f.name}: {len(rows)} rows, {len(ctxs)} unique contexts")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-file", action="store_true"); ap.add_argument("--make-subset", action="store_true"); ap.add_argument("--pack", action="store_true")
    ap.add_argument("--systems", nargs="+"); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    RES.mkdir(exist_ok=True)
    if a.check_file:
        check_file()
    elif a.make_subset:
        make_subset()
    elif a.pack:
        pack()
    elif a.systems:
        run(a.systems, a.limit, a.workers)


if __name__ == "__main__":
    main()
