"""P(model predicts non-entailment) by the word that determines the gold label.

(a) subordinating connectives, with the hypothesis being either the subordinate clause or the main clause;
(b) clause-embedding verbs; (c) sentence-initial adverbs.
Also: robustness of headline numbers to excluding the template with a duplicated determiner (temp15).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict
from common import MODELS, OUT, load_set, load_preds, binarize

rows = load_set()
preds = {m: load_preds(f) for m, f in MODELS}
names = [m for m, _ in MODELS]

def first(r):
    s = r["sentence1"]
    for mw in ("Whether or not", "In case", "Without a doubt", "Of course"):
        if s.startswith(mw):
            return mw.lower()
    return s.split()[0].lower()

# (a) connectives: position = 'sub' if hypothesis is the subordinate clause, 'main' otherwise
pos_of = {"cn_embedded_under_if": "sub", "ce_embedded_under_since": "sub",
          "cn_after_if_clause": "main", "ce_after_since_clause": "main"}
cnt = defaultdict(lambda: defaultdict(lambda: [0, 0]))
gold = {}
for r in rows:
    if r["subcase"] not in pos_of:
        continue
    key = (first(r), pos_of[r["subcase"]])
    gold[key] = r["gold_label"]
    for m in names:
        cnt[key][m][0] += binarize(preds[m][r["pairID"]]) == "non-entailment"
        cnt[key][m][1] += 1
conn = {f"{k[0]}|{k[1]}": {"gold": gold[k], **{m: v[m][0] / v[m][1] for m in names}, "n": v["BERT"][1]}
        for k, v in cnt.items()}

def simple(subcases, keyfn):
    c = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    g = {}
    for r in rows:
        if r["subcase"] not in subcases:
            continue
        k = keyfn(r)
        g[k] = r["gold_label"]
        for m in names:
            c[k][m][0] += binarize(preds[m][r["pairID"]]) == "non-entailment"
            c[k][m][1] += 1
    return {k: {"gold": g[k], **{m: v[m][0] / v[m][1] for m in names}, "n": v["BERT"][1]} for k, v in c.items()}

verbs = simple({"cn_embedded_under_verb", "ce_embedded_under_verb"}, lambda r: r["sentence1"].split()[2])
advs = simple({"cn_adverb", "ce_adverb"}, first)

res = {"connectives": conn, "verbs": verbs, "adverbs": advs}

# (d) robustness: exclude temp15
from collections import Counter
rob = {}
for m in names:
    c = Counter(); n = Counter()
    for r in rows:
        if r["template"] == "temp15":
            continue
        k = (r["heuristic"], r["gold_label"])
        c[k] += binarize(preds[m][r["pairID"]]) == r["gold_label"]
        n[k] += 1
    rob[m] = {f"{a}|{b}": c[(a, b)] / n[(a, b)] for (a, b) in n}
res["excluding_temp15"] = rob
json.dump(res, open(f"{OUT}/lexical_cues.json", "w"), indent=1)

print("Connectives: % predicted non-entailment")
for k in sorted(conn):
    v = conn[k]
    print(f"  {k:24s} gold={v['gold'][:6]} n={v['n']:4d} " + " ".join(f"{m}={v[m]*100:5.1f}" for m in names))
print("Verbs")
for k in sorted(verbs, key=lambda k: (verbs[k]['gold'], -verbs[k]['BERT'])):
    v = verbs[k]
    print(f"  {k:24s} gold={v['gold'][:6]} n={v['n']:4d} " + " ".join(f"{m}={v[m]*100:5.1f}" for m in names))
print("Adverbs")
for k in sorted(advs, key=lambda k: (advs[k]['gold'], -advs[k]['BERT'])):
    v = advs[k]
    print(f"  {k:24s} gold={v['gold'][:6]} n={v['n']:4d} " + " ".join(f"{m}={v[m]*100:5.1f}" for m in names))
print("Excluding temp15 (lexical_overlap|non-entailment):", {m: round(rob[m]["lexical_overlap|non-entailment"] * 100, 2) for m in names})
