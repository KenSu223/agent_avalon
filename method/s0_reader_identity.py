"""Track 2 substitute S0, offline part (benchmark_audit/EXTRA_PREREG_ADDENDUM_S0.md §1). No cache, no calls.

(1) Item rebuild: the answerable items rebuilt from the committed closed-book rows (prior_draws_reader.items) equal the item
    set of the committed Qwen draws, and reproduce the question text and gold of every committed Empty reference-system row.
(2) Exemplar identity: every archived real request of the call sites Track 2 reuses (prompts/exemplars/, verified against
    the response cache when the archive was built) is rebuilt byte for byte (infra.llm._build payload) by the new scripts
    with the model set to Qwen3-235B: prior draws F1/F2/F0_T1/E_T1, reference systems (pi_F and the follow-up), protocols
    pi_F / pi_F+R, the native pi_A answer (main, @thr64k and full_history), the pi_A judge, and the abstention classifier.
(3) Context integrity, every row of all 49 configurations: the unpacked context (benchmark_audit/results_v2/) has exactly the
    length recorded at run time in method/results/protocols_<bench>_<system>.jsonl (ctx_chars), with the same ids,
    questions and golds; the saved Qwen pi_A answer equals the committed pred_A.
Output: method/results_llama/s0_identity.json
usage: python s0_reader_identity.py
"""
import collections, glob, json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from common import ROOT, READER
from infra.llm import _build
import prior_draws_reader as PDR
import reference_systems_reader as RSR
import protocols_reader as PR
from abstention_judge import PROMPT as ABST_PROMPT, JUDGE as ABST_JUDGE
from prior_draws import eval_question

EX = ROOT / "prompts/exemplars"
OUT = HERE / "results_llama"


def canon(req):
    return json.dumps(_build(**req)[1], sort_keys=True)


def main():
    OUT.mkdir(exist_ok=True)
    J, ok = {}, True
    # (1) items
    its = PDR.items(None)
    by_id = {x["id"]: x for x in its}
    drawn = {json.loads(l)["id"] for l in open(HERE / "results/prior_draws_qwen3-235b-a22b-2507.jsonl")}
    emp = [json.loads(l) for l in open(HERE / "results/refsys_empty_F.jsonl")]
    # reference_systems.build iterated answerable_items() in order: compare row by row
    bad_q = [r["id"] for x, r in zip(its, emp) if x["id"] != r["id"] or eval_question(x) != r["question"] or x["gold"] != r["gold"]]
    bad_q += ["length"] * abs(len(its) - len(emp))
    J["items"] = dict(n_items=len(its), n_draw_ids=len(drawn), same_id_set=set(by_id) == drawn, n_empty_rows=len(emp), empty_rows_mismatch=len(bad_q))
    ok &= J["items"]["same_id_set"] and not bad_q
    print(f"(1) items rebuilt {len(its)}; id set equal to the committed Qwen draws: {J['items']['same_id_set']}; "
          f"Empty reference rows with a different question/gold: {len(bad_q)} of {len(emp)}")
    # (2) exemplars
    cand = collections.defaultdict(set)       # exemplar-id prefix -> set of canonical payloads rebuilt by the new code
    for variant in ("default", "eval"):
        for r in PDR.requests(READER, variant, its)[0]:
            cand["pcme_prior"].add(canon(r))
    for s in ("empty", "oracle", "bm25_ev", "bm25_noev"):
        for r in map(json.loads, open(HERE / f"results/refsys_{s}_F.jsonl")):
            cand["pcme_refsys"].add(canon(RSR.req_F(READER, r)))
            cand["pcme_followup_refsys"].add(canon(RSR.req_FR(READER, r)))
    qmain = {}
    for f in glob.glob(str(HERE / "results/protocols_*.jsonl")):
        for r in map(json.loads, open(f)):
            qmain[(r["bench"], r["system"], r["id"])] = r
    integ = {}
    for f in sorted(glob.glob(str(ROOT / "benchmark_audit/results_v2/*.jsonl"))):
        name = Path(f).stem
        if name.endswith("_qa2"):
            bench, system = "mab_ruler_qa2", name[len("rescore_mab_ruler_"):-len("_qa2")]
        elif name.startswith("rescore_mab_ruler_"):
            bench, system = "mab_ruler", name[len("rescore_mab_ruler_"):]
        else:
            bench, system = "locomo", name[len("rescore_locomo_"):]
        rows = PR.load(bench, system)
        n = bad_len = bad_meta = bad_predA = missing = 0
        for r in rows:
            n += 1
            q = qmain.get((bench, system, r["id"]))
            if q is None:
                missing += 1; continue
            bad_len += len(r["ctx"]) != q["ctx_chars"] or r["ctx_chars"] != q["ctx_chars"]
            bad_meta += r["question"] != q["question"] or r["gold"] != q["gold"]
            bad_predA += r["pred"] != q["pred_A"]
            cand["rescore_answer_piA"].add(canon(PR.req_A(READER, r)))
            if bench == "locomo":
                cand["judge_locomo_rescore"].add(canon(PR.judge_A_request(r)))
            if q["answerable"]:
                o = dict(r, pred_F=q.get("pred_F") or "")
                cand["pcme_protocol_piF"].add(canon(PR.req_F(READER, o)))
                cand["pcme_protocol_piFR"].add(canon(PR.req_FR(READER, o)))
            for p in ("A", "F", "FR"):
                if q.get(f"pred_{p}") is not None:
                    cand["pcme_abstention_judge"].add(canon(dict(model=ABST_JUDGE, messages=[{"role": "user", "content": ABST_PROMPT.format(
                        question=q["question"], response=q[f"pred_{p}"])}], temperature=0.0, max_tokens=400, reasoning_effort="low")))
        integ[f"{bench}/{system}"] = dict(rows=n, missing_in_main=missing, ctx_length_mismatch=bad_len, question_gold_mismatch=bad_meta, predA_mismatch=bad_predA)
    J["contexts"] = dict(n_configs=len(integ), per_config=integ,
                         total=dict(rows=sum(v["rows"] for v in integ.values()), **{k: sum(v[k] for v in integ.values())
                                                                                    for k in ("missing_in_main", "ctx_length_mismatch", "question_gold_mismatch", "predA_mismatch")}))
    t = J["contexts"]["total"]
    ok &= len(integ) == 49 and t["missing_in_main"] == 0 and t["ctx_length_mismatch"] == 0 and t["question_gold_mismatch"] == 0 and t["predA_mismatch"] == 0
    print(f"(3) contexts: {len(integ)} configurations, {t['rows']} rows; missing in main results {t['missing_in_main']}, context length mismatches "
          f"{t['ctx_length_mismatch']}, question/gold mismatches {t['question_gold_mismatch']}, pi_A answer mismatches {t['predA_mismatch']}")
    exs = {}
    prefixes = ["pcme_prior", "pcme_refsys", "pcme_followup_refsys", "pcme_protocol_piFR", "pcme_protocol_piF", "rescore_answer_piA",
                "judge_locomo_rescore", "pcme_abstention_judge"]
    for f in sorted(EX.glob("*.json")):
        d = json.load(open(f))
        if not isinstance(d, dict) or "id" not in d or "payload" not in d:
            continue
        pre = next((p for p in prefixes if d["id"].startswith(p)), None)
        if pre is None:
            continue
        hit = json.dumps(d["payload"], sort_keys=True) in cand[pre]
        exs[d["id"]] = dict(verified_in_cache=d.get("verified_in_cache"), rebuilt=hit)
    J["exemplars"] = exs
    n_hit = sum(v["rebuilt"] for v in exs.values())
    ok &= n_hit == len(exs) and len(exs) > 0
    print(f"(2) exemplars of the reused call sites: {n_hit}/{len(exs)} rebuilt byte for byte; not rebuilt: {[k for k, v in exs.items() if not v['rebuilt']]}")
    J["passed"] = bool(ok)
    (OUT / "s0_identity.json").write_text(json.dumps(J, indent=1))
    print(f"S0' offline (Track 2) {'PASS' if ok else 'FAIL'}; wrote {OUT / 's0_identity.json'}")


if __name__ == "__main__":
    main()
