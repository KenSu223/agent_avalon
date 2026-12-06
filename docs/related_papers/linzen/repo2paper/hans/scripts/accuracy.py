"""Per-model accuracy on the HANS evaluation set at heuristic x label, subcase and template level.

Re-implements the logic of repo/evaluate_heur_output.py (map neutral/contradiction -> non-entailment)
and adds Wilson 95% intervals and prediction-distribution statistics.
"""
import json
import math
from collections import defaultdict, Counter
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import MODELS, HEURS, OUT, load_set, load_preds, binarize


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


rows = load_set()
assert len(rows) == 30000
res = {}
for name, fname in MODELS:
    preds = load_preds(fname)
    assert set(preds) == {r["pairID"] for r in rows}, name
    raw = Counter(preds.values())
    hl = defaultdict(lambda: [0, 0])
    sub = defaultdict(lambda: [0, 0])
    tmp = defaultdict(lambda: [0, 0])
    lab = defaultdict(lambda: [0, 0])
    raw_by_gold_nonent = Counter()
    for r in rows:
        g = r["gold_label"]
        p = binarize(preds[r["pairID"]])
        c = int(p == g)
        for d, k in ((hl, (r["heuristic"], g)), (sub, r["subcase"]), (tmp, r["template"]), (lab, g)):
            d[k][0] += c
            d[k][1] += 1
        if g == "non-entailment":
            raw_by_gold_nonent[preds[r["pairID"]]] += 1
    tot = sum(v[0] for v in lab.values())
    res[name] = {
        "overall": tot / 30000,
        "by_label": {k: v[0] / v[1] for k, v in lab.items()},
        "raw_pred_counts": dict(raw),
        "frac_pred_entailment": raw.get("entailment", 0) / 30000,
        "raw_pred_on_gold_nonent": dict(raw_by_gold_nonent),
        "heur_label": {f"{h}|{g}": {"acc": v[0] / v[1], "n": v[1], "ci": wilson(v[0], v[1])}
                       for (h, g), v in hl.items()},
        "subcase": {k: {"acc": v[0] / v[1], "n": v[1]} for k, v in sub.items()},
        "template": {k: {"acc": v[0] / v[1], "n": v[1]} for k, v in tmp.items()},
    }

json.dump(res, open(f"{OUT}/accuracy.json", "w"), indent=1)

print("Overall accuracy and fraction predicted entailment")
for name, _ in MODELS:
    r = res[name]
    print(f"{name:6s} overall={r['overall']:.4f} ent={r['by_label']['entailment']:.4f} "
          f"nonent={r['by_label']['non-entailment']:.4f} fracE={r['frac_pred_entailment']:.4f} raw={r['raw_pred_counts']} rawNonEnt={r['raw_pred_on_gold_nonent']}")
print()
print("Heuristic x label")
for h in HEURS:
    for g in ["entailment", "non-entailment"]:
        line = f"{h:16s} {g:15s}"
        for name, _ in MODELS:
            x = res[name]["heur_label"][f"{h}|{g}"]
            line += f" {name}={x['acc']*100:6.2f} [{x['ci'][0]*100:.2f},{x['ci'][1]*100:.2f}]"
        print(line)
print()
print("Subcase")
subcases = []
for r in rows:
    if r["subcase"] not in subcases:
        subcases.append(r["subcase"])
for s in subcases:
    line = f"{s:34s}"
    for name, _ in MODELS:
        line += f" {name}={res[name]['subcase'][s]['acc']*100:6.1f}"
    print(line)
