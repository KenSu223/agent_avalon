"""Substitute S0, part a (ORDER_CHECK_ADDENDUM_V1_2.md §1): offline byte identity. No cache, no calls.

1. For every row of tiers 1-3 of both families, the arm-O request rebuilt by probe_order.request must equal, byte for byte
   (infra.llm._build payload and cache key), the request built the way probe.py built it in step 4 (probe.py lines 30-46,
   copied verbatim below, answer-model request only). Required: 100%.
2. Anchor: prompts/exemplars/s4_probe_belief_{qwen,llama}.json are real step-4 requests verified against the response cache
   when the prompt archive was built. Exactly one rebuilt row per family must equal the exemplar payload, and that row's
   stored belief must equal the belief parsed from the exemplar's cached response.
Output: results/order_s0_offline.json
usage: python s0_offline_order.py [--tags s4qwen s4llama]
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "framework_study/src"))
from probe_order import rows_for, request, key, MODELS, FW, RES
from probe import QA_SYSTEM
from sessions import ITEMS
import sessions_v2 as S2
from validate import parse
from infra.llm import _build


def probe_py_requests(tag, fw, answer_model):
    """Verbatim logic of probe.py main() for the answer-model request (lines 30-46)."""
    out = {}
    for s in map(json.loads, open(RES / f"snapshots_{fw}_{tag}.jsonl")):
        for iid, v in s["assign"]:
            IT = S2.ITEMS if s.get("item_set") == "v2" else ITEMS
            x = IT[iid]
            ctx = s["contexts"].get(iid, s["dump"]) or "(nothing)"
            out[(fw, s["user"], s["ckpt"], iid)] = dict(model=answer_model, messages=[
                {"role": "system", "content": QA_SYSTEM.format(ctx=ctx)},
                {"role": "user", "content": f"{x['question']}\nAnswer with exactly one of these options and nothing else: {x['options'][0]} / {x['options'][1]}"}],
                temperature=0.0, max_tokens=12)
    return out


def canon(p):
    return json.dumps(p, sort_keys=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    a = ap.parse_args()
    J = {}
    ok_all = True
    for tag in a.tags:
        model = MODELS[tag]
        ref = {}
        for fw in FW:
            ref.update(probe_py_requests(tag, fw, model))
        ex = json.load(open(ROOT / f"prompts/exemplars/s4_probe_belief_{'llama' if 'llama' in tag else 'qwen'}.json"))
        ex_c = canon(ex["payload"])
        n = same_payload = same_key = 0
        by_tier = {}
        missing = 0
        anchor = []
        for r, ctx in rows_for(tag, {1, 2, 3}):
            k = key(r)
            x = S2.ITEMS[r["item"]]
            _, p_new, k_new = _build(**request(model, ctx, x, "O"))
            if k not in ref:
                missing += 1; n += 1; continue
            _, p_old, k_old = _build(**ref[k])
            n += 1
            sp = canon(p_new) == canon(p_old); sk = k_new == k_old
            same_payload += sp; same_key += sk
            t = by_tier.setdefault(r["tier"], [0, 0]); t[0] += 1; t[1] += sp and sk
            if canon(p_new) == ex_c:
                anchor.append(list(k))
        # the exemplar may come from a row outside tiers 1-3 (e.g. checkpoint 0): search the full probe.py request set
        anchor_any = [k for k, p in ref.items() if canon(_build(**p)[1]) == ex_c]
        anchor_check = []
        for k in anchor_any:
            fw, user, ckpt, iid = k
            row = next((r for r in map(json.loads, open(RES / f"probed_{fw}_{tag}.jsonl"))
                        if (r["user"], r["ckpt"], r["item"]) == (user, ckpt, iid)), None)
            x = S2.ITEMS[iid]
            ans = parse(ex["cached_response_excerpt"] or "", x["options"])
            stored = row.get("belief") if row else None
            b = ("KEPT" if ans == x[row["version"]]["answer"] else "REVERTED" if ans is not None else "UNPARSED") if row else None
            anchor_check.append(dict(row=list(k), version=row["version"] if row else None, stored_belief=stored, exemplar_belief=b,
                                     belief_match=row is not None and b == stored))
        rate = same_payload / max(n, 1); rate_k = same_key / max(n, 1)
        anchor_ok = len(anchor_check) == 1 and anchor_check[0]["belief_match"]
        passed = rate == 1.0 and rate_k == 1.0 and missing == 0 and anchor_ok
        ok_all &= passed
        J[tag] = dict(rows=n, identical_payload=same_payload, identical_key=same_key, rate_payload=rate, rate_key=rate_k,
                      missing_in_probe_py=missing, by_tier={str(t): dict(rows=v[0], identical=v[1]) for t, v in sorted(by_tier.items())},
                      exemplar=ex["id"], exemplar_rows_in_tiers=anchor, exemplar_anchor=anchor_check, passed=passed)
        print(f"{tag}: {n} rows (tiers 1-3), identical payload {same_payload} ({rate:.4f}), identical cache key {same_key} ({rate_k:.4f}), "
              f"not found in probe.py rebuild {missing}; by tier {J[tag]['by_tier']}")
        print(f"   exemplar {ex['id']}: matching rows in tiers 1-3 {anchor}; in all snapshots {anchor_check} -> {'PASS' if passed else 'FAIL'}")
    J["passed"] = bool(ok_all)
    (RES / "order_s0_offline.json").write_text(json.dumps(J, indent=1))
    print(f"S0'a {'PASS' if ok_all else 'FAIL'}; wrote {RES / 'order_s0_offline.json'}")


if __name__ == "__main__":
    main()
