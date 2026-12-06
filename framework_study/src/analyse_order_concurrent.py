"""Concurrent-O sensitivity analysis (ORDER_CHECK_ADDENDUM_V1_2.md §2; exploratory, no decision).

E1, E2 and E5 of analyse_order.py recomputed with the concurrent re-run O' (results/order_O_<tag>.jsonl, tier 1) in place of
the stored step-4 beliefs, using analyse_order's own functions and bootstrap (user-clustered, B = 2000, seed 0). Rows without
an O' belief (tiers 2-3) get no O belief here, so they enter only the deletion-rate computation (state, not belief), exactly
as in analyse_order.e1. The decision categories D1-D3 / N-* under O' are printed for comparison; the official decision is the
one in order_analysis.txt (stored O).
Output: results/order_concurrent_analysis.txt / .json
usage: python analyse_order_concurrent.py [--tags s4qwen s4llama] [--res DIR]   (--res only for tests on synthetic data)
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "framework_study/src"))
import analyse_order as AO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    ap.add_argument("--res", default=None)
    a = ap.parse_args()
    if a.res:
        AO.RES = Path(a.res)
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    fams, meta = {}, {}
    for tag in a.tags:
        rows = AO.load(tag, items)
        op = {}
        for r in map(json.loads, open(AO.RES / f"order_O_{tag}.jsonl")):
            op[(r["framework"], r["user"], r["ckpt"], r["item"])] = r["belief"]
        n_rep = 0
        for r in rows:
            k = (r["framework"], r["user"], r["ckpt"], r["item"])
            r["b"]["O_stored"] = r["b"]["O"]
            r["b"]["O"] = op.get(k)
            n_rep += k in op
        meta[tag] = dict(rows=len(rows), rows_with_O_prime=n_rep)
        AO.say(f"\n################ {tag} (concurrent O' in place of stored O; {n_rep} rows with O') ################")
        out = {"E1": {}}
        lossy = AO.e1(rows, out)
        AO.e2(rows, lossy, out)
        AO.e5(rows, out)
        fams[tag] = out
    AO.decide(fams)
    J = dict(meta=meta, families=fams, decision_E1_concurrent=AO.J.get("decision_E1"), decision_E2_concurrent=AO.J.get("decision_E2"))
    (AO.RES / "order_concurrent_analysis.txt").write_text("\n".join(AO.LINES) + "\n")
    (AO.RES / "order_concurrent_analysis.json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))
    print(f"wrote {AO.RES / 'order_concurrent_analysis.txt'}")


if __name__ == "__main__":
    main()
