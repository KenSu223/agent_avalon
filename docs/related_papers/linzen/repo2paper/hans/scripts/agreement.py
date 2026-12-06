"""Cross-model agreement and where the non-entailment predictions fall."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter, defaultdict
import numpy as np
from common import MODELS, OUT, load_set, load_preds, binarize

rows = load_set()
preds = {m: load_preds(f) for m, f in MODELS}
names = [m for m, _ in MODELS]
res = {}

# number of models that predict non-entailment, on gold non-entailed and entailed items
for g in ["non-entailment", "entailment"]:
    k = Counter()
    for r in rows:
        if r["gold_label"] != g:
            continue
        k[sum(binarize(preds[m][r["pairID"]]) == "non-entailment" for m in names)] += 1
    res[f"n_models_pred_nonent|gold={g}"] = dict(sorted(k.items()))
    print(g, dict(sorted(k.items())))

# pairwise agreement (Cohen's kappa) on binary predictions, all items
def kappa(a, b):
    a, b = np.array(a), np.array(b)
    po = (a == b).mean()
    pa, pb = a.mean(), b.mean()
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe)

vec = {m: [int(binarize(preds[m][r["pairID"]]) == "non-entailment") for r in rows] for m in names}
kap = {}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        kap[f"{a}-{b}"] = kappa(vec[a], vec[b])
res["kappa_nonent_pred"] = kap
print("kappa", {k: round(v, 3) for k, v in kap.items()})

# subcase-level correlation of non-entailed accuracy across models
acc = json.load(open(f"{OUT}/accuracy.json"))
nonent_sub = [s for s in acc["BERT"]["subcase"] if s.startswith(("ln", "sn", "cn"))]
from scipy.stats import spearmanr
corr = {}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        x = [acc[a]["subcase"][s]["acc"] for s in nonent_sub]
        y = [acc[b]["subcase"][s]["acc"] for s in nonent_sub]
        rho, p = spearmanr(x, y)
        corr[f"{a}-{b}"] = (rho, p)
res["spearman_nonent_subcases"] = corr
print("spearman over 15 non-ent subcases", {k: (round(v[0], 2), round(v[1], 3)) for k, v in corr.items()})

# where do neutral predictions fall?
for m in names:
    c = Counter(r["subcase"] for r in rows if preds[m][r["pairID"]] == "neutral")
    res[f"neutral_by_subcase|{m}"] = dict(c)
    if c:
        print(m, "neutral by subcase", c.most_common(8))

# share of each model's non-entailment predictions that are correct (precision of rejection)
for m in names:
    tp = sum(1 for r in rows if binarize(preds[m][r["pairID"]]) == "non-entailment" and r["gold_label"] == "non-entailment")
    pn = sum(1 for r in rows if binarize(preds[m][r["pairID"]]) == "non-entailment")
    res[f"nonent_precision|{m}"] = (tp, pn, tp / pn)
    print(m, "non-ent predictions", pn, "of which correct", tp, round(tp / pn, 3))

# subcases with >10% non-ent accuracy per model
for m in names:
    above = [s for s in nonent_sub if acc[m]["subcase"][s]["acc"] > 0.10]
    res[f"nonent_subcases_above_10|{m}"] = above
    print(m, "non-ent subcases >10%:", len(above), above)
    below = [s for s in nonent_sub if acc[m]["subcase"][s]["acc"] < 0.05]
    print(m, "non-ent subcases <5%:", len(below))
    res[f"nonent_subcases_below_5|{m}"] = len(below)
ent_sub = [s for s in acc["BERT"]["subcase"] if not s.startswith(("ln", "sn", "cn"))]
for m in names:
    lo = [(s, round(acc[m]["subcase"][s]["acc"], 3)) for s in ent_sub if acc[m]["subcase"][s]["acc"] < 0.95]
    print(m, "ent subcases <95%:", lo)
json.dump(res, open(f"{OUT}/agreement.json", "w"), indent=1)
