"""Within-subcase breakdowns: per-template accuracy and accuracy by the lexical item that
determines the label (connective, embedding verb, adverb, preposition)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict, OrderedDict
from common import MODELS, OUT, load_set, load_preds, binarize

rows = load_set()
preds = {m: load_preds(f) for m, f in MODELS}

def acc_by(key_fn, subset):
    d = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in subset:
        k = key_fn(r)
        for m, _ in MODELS:
            c = int(binarize(preds[m][r["pairID"]]) == r["gold_label"])
            d[k][m][0] += c
            d[k][m][1] += 1
    return {k: {m: (v[m][0] / v[m][1], v[m][1]) for m in v} for k, v in d.items()}

out = OrderedDict()

def show(title, res):
    print("==", title)
    for k in sorted(res, key=str):
        print(f"  {str(k):40s} n={res[k]['BERT'][1]:4d} " + " ".join(f"{m}={res[k][m][0]*100:5.1f}" for m, _ in MODELS))
    out[title] = {str(k): {m: v for m, v in res[k].items()} for k in res}

by_sub = defaultdict(list)
for r in rows:
    by_sub[r["subcase"]].append(r)

# template level for all subcases
show("template", acc_by(lambda r: r["subcase"] + "|" + r["template"], rows))

def first_word(r):
    s = r["sentence1"]
    for mw in ("Whether or not", "In case", "Without a doubt", "Of course"):
        if s.startswith(mw):
            return mw.lower()
    return s.split()[0].lower()

for sc in ["cn_embedded_under_if", "cn_after_if_clause", "ce_embedded_under_since", "ce_after_since_clause",
           "cn_adverb", "ce_adverb", "sn_NP/Z"]:
    show(sc + " by first word", acc_by(first_word, by_sub[sc]))

# embedding verbs: third token in premise
for sc in ["cn_embedded_under_verb", "ce_embedded_under_verb", "sn_NP/S"]:
    show(sc + " by verb", acc_by(lambda r: r["sentence1"].split()[2], by_sub[sc]))

# NP/Z verb (4th token after connective+the+noun)
def npz_verb(r):
    w = r["sentence1"].split()
    return w[3]
show("sn_NP/Z by verb", acc_by(npz_verb, by_sub["sn_NP/Z"]))

# prepositions
PREPS = ["in front of", "next to", "near", "behind", "by"]
def prep(r):
    s = " " + r["sentence1"] + " "
    for p in PREPS:
        if f" {p} " in s:
            return p
    return "?"
for sc in ["ln_preposition", "sn_PP_on_subject", "le_around_prepositional_phrase", "se_PP_on_obj"]:
    show(sc + " by prep", acc_by(prep, by_sub[sc]))

# relativizer
def rel(r):
    w = r["sentence1"].lower().split()
    return "who" if "who" in w else ("that" if "that" in w else "?")
for sc in ["ln_relative_clause", "le_relative_clause", "sn_relative_clause_on_subject", "se_relative_clause_on_obj", "le_around_relative_clause"]:
    show(sc + " by relativizer", acc_by(rel, by_sub[sc]))

# passive: was vs were
for sc in ["ln_passive", "le_passive"]:
    show(sc + " by aux", acc_by(lambda r: r["sentence1"].split()[2], by_sub[sc]))

# understood object by verb
show("se_understood_object by verb", acc_by(lambda r: r["sentence1"].split()[2], by_sub["se_understood_object"]))

json.dump(out, open(f"{OUT}/breakdown.json", "w"), indent=1)
