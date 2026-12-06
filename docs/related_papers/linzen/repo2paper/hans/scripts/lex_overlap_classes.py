"""Non-entailed lexical-overlap items grouped by how the hypothesis rearranges the premise's nouns
(template classes assigned by hand from repo/templates.py):
  reversal   - the hypothesis keeps the main verb and both of its arguments but reverses their roles
               (subject/object swap, passive-as-active)
  transplant - the hypothesis gives the verb an argument that, in the premise, sat inside a modifier
               (PP or relative clause) rather than in the verb's own frame
  conjuncts  - the hypothesis re-pairs two conjoined NPs with the verb (one conjunct becomes the other argument)
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict
from common import MODELS, OUT, load_set, load_preds, binarize

CLS = {}
for t in [1, 3, 5, 9, 12, 14, 17, 20, 21]:
    CLS[f"temp{t}"] = "reversal"
for t in [2, 4, 6, 7, 8, 10, 11, 13, 15, 16, 18, 19]:
    CLS[f"temp{t}"] = "transplant"
for t in [22, 23, 24, 25]:
    CLS[f"temp{t}"] = "conjuncts"

rows = load_set()
preds = {m: load_preds(f) for m, f in MODELS}
c = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for r in rows:
    if r["heuristic"] != "lexical_overlap" or r["gold_label"] != "non-entailment":
        continue
    k = CLS[r["template"]]
    for m, _ in MODELS:
        c[k][m][0] += binarize(preds[m][r["pairID"]]) == "non-entailment"
        c[k][m][1] += 1
res = {k: {m: {"acc": v[m][0] / v[m][1], "n": v[m][1]} for m in v} for k, v in c.items()}
json.dump(res, open(f"{OUT}/lex_overlap_classes.json", "w"), indent=1)
for k, v in res.items():
    print(f"{k:11s} n={v['BERT']['n']:5d} " + " ".join(f"{m}={v[m]['acc']*100:5.1f}" for m, _ in MODELS))
