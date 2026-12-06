"""Substitute S0, part b (ORDER_CHECK_ADDENDUM_V1_2.md §1): reproduction of the stored step-4 beliefs by a concurrent
re-run of arm O on tier 1 (results/order_O_<tag>.jsonl, written by the unchanged probe_order.py --arms O --tiers 1).

Reproduction rate = share of tier-1 rows whose O' belief equals the stored step-4 belief (KEPT / REVERTED / UNPARSED);
denominator = all tier-1 rows (a row missing from order_O counts as not reproduced). Threshold: >= 0.95 per family.
Also: rate per system, and the direction of disagreements by version.
Output: results/order_s0_live.txt / .json
usage: python s0_live_order.py [--tags s4qwen s4llama] [--res DIR]   (--res only for tests on synthetic data)
"""
import argparse, collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "framework_study/src"))
import probe_order as PO

THRESHOLD = 0.95


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    ap.add_argument("--res", default=None)
    a = ap.parse_args()
    if a.res:
        PO.RES = Path(a.res)
    lines, J = [], {}
    say = lambda s: (print(s), lines.append(s))
    ok = True
    for tag in a.tags:
        f = PO.RES / f"order_O_{tag}.jsonl"
        op = {PO.key(r): r for r in map(json.loads, open(f))} if f.exists() else {}
        n = same = miss = 0
        per = collections.defaultdict(lambda: [0, 0])
        flips = collections.Counter()
        for r, _ in PO.rows_for(tag, {1}):
            k = PO.key(r); n += 1
            o = op.get(k)
            if o is None:
                miss += 1; per[r["framework"]][0] += 1; continue
            s = o["belief"] == r.get("belief")
            same += s; per[r["framework"]][0] += 1; per[r["framework"]][1] += s
            if not s:
                flips[(r["version"], f"{r.get('belief')}->{o['belief']}")] += 1
        rate = same / max(n, 1)
        passed = rate >= THRESHOLD
        ok &= passed
        J[tag] = dict(rows=n, reproduced=same, missing=miss, rate=rate, passed=passed,
                      per_system={s: dict(rows=v[0], reproduced=v[1], rate=v[1] / max(v[0], 1)) for s, v in sorted(per.items())},
                      disagreements={f"{v} {t}": c for (v, t), c in sorted(flips.items())})
        say(f"{tag}: {n} tier-1 rows, O' present {n - miss}, belief reproduced {same} ({rate:.4f}) -> {'PASS' if passed else 'FAIL'} (threshold {THRESHOLD})")
        say("   per system: " + "; ".join(f"{s} {v['rate']:.3f} (n={v['rows']})" for s, v in J[tag]["per_system"].items()))
        say("   disagreements (version stored->O'): " + "; ".join(f"{k} {c}" for k, c in J[tag]["disagreements"].items()))
    J["passed"] = bool(ok)
    say(f"S0'b {'PASS' if ok else 'FAIL'}")
    (PO.RES / "order_s0_live.txt").write_text("\n".join(lines) + "\n")
    (PO.RES / "order_s0_live.json").write_text(json.dumps(J, indent=1))


if __name__ == "__main__":
    main()
