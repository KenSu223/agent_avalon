"""Audit the HANS evaluation and training sets.

1. Does every example satisfy the heuristic it targets (and which stronger/weaker heuristics hold)?
2. Template bugs (e.g. duplicated determiners).
3. Train/eval disjointness.
4. Descriptive statistics (lengths, vocabulary).
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter, defaultdict
from common import load_set, OUT, HEURS

PUNCT = {".", ","}


def toks(s):
    return [t.lower() for t in s.split() if t not in PUNCT]


def is_subseq(h, p):
    n = len(h)
    return any(p[i:i + n] == h for i in range(len(p) - n + 1))


def parse_tree(s):
    """Parse a PTB bracketed string into nested lists [label, children...]."""
    tokens = s.replace("(", " ( ").replace(")", " ) ").split()
    pos = 0

    def rec():
        nonlocal pos
        assert tokens[pos] == "("
        pos += 1
        label = tokens[pos]
        pos += 1
        children = []
        while tokens[pos] != ")":
            if tokens[pos] == "(":
                children.append(rec())
            else:
                children.append(tokens[pos])
                pos += 1
        pos += 1
        return [label] + children

    return rec()


def constituents(tree):
    out = []

    def rec(t):
        if isinstance(t, str):
            return [t]
        words = []
        for c in t[1:]:
            words += rec(c)
        out.append((t[0], words))
        return words

    rec(tree)
    return out


def is_constituent(h, parse, clause_only=False):
    tree = parse_tree(parse)
    for lab, c in constituents(tree):
        cw = [w.lower() for w in c if w not in PUNCT]
        if cw == h and (not clause_only or lab in ("S", "ROOT")):
            return True
    return False


ev = load_set("heuristics_evaluation_set.txt")
tr = load_set("heuristics_train_set.txt")

report = {}
for nm, data in (("eval", ev), ("train", tr)):
    sat = defaultdict(Counter)
    bug = Counter()
    bug_ex = {}
    lens_p, lens_h = [], []
    vocab = Counter()
    labels = Counter()
    for r in data:
        p, h = toks(r["sentence1"]), toks(r["sentence2"])
        lens_p.append(len(r["sentence1"].split()))
        lens_h.append(len(r["sentence2"].split()))
        vocab.update(p)
        vocab.update(h)
        labels[r["gold_label"]] += 1
        lo = all(w in p for w in h)
        ss = is_subseq(h, p)
        co = is_constituent(h, r["sentence1_parse"])
        cs = is_constituent(h, r["sentence1_parse"], clause_only=True)
        key = r["subcase"]
        sat[key]["n"] += 1
        sat[key]["lex"] += lo
        sat[key]["subseq"] += ss
        sat[key]["const"] += co
        sat[key]["const_clause"] += cs
        if re.search(r"\bthe the\b", (r["sentence1"] + " || " + r["sentence2"]).lower()):
            bug[(r["subcase"], r["template"])] += 1
            bug_ex[f"{r['subcase']}|{r['template']}"] = r["sentence1"] + " || " + r["sentence2"]
    report[nm] = {
        "n": len(data),
        "labels": dict(labels),
        "satisfaction": {k: dict(v) for k, v in sat.items()},
        "the_the_bug": {f"{a}|{b}": c for (a, b), c in bug.items()},
        "the_the_examples": bug_ex,
        "mean_len_premise": sum(lens_p) / len(lens_p),
        "mean_len_hyp": sum(lens_h) / len(lens_h),
        "min_max_len_premise": [min(lens_p), max(lens_p)],
        "min_max_len_hyp": [min(lens_h), max(lens_h)],
        "vocab_size": len(vocab),
        "n_unique_pairs": len({(r["sentence1"], r["sentence2"]) for r in data}),
        "n_unique_premises": len({r["sentence1"] for r in data}),
    }

ev_pairs = {(r["sentence1"], r["sentence2"]) for r in ev}
tr_pairs = {(r["sentence1"], r["sentence2"]) for r in tr}
ev_prem = {r["sentence1"] for r in ev}
tr_prem = {r["sentence1"] for r in tr}
report["overlap"] = {
    "pairs_shared": len(ev_pairs & tr_pairs),
    "premises_shared": len(ev_prem & tr_prem),
    "eval_premises": len(ev_prem),
}
# shared pairs by subcase
ev_sub = {(r["sentence1"], r["sentence2"]): r["subcase"] for r in ev}
report["overlap"]["pairs_shared_by_subcase"] = dict(Counter(ev_sub[p] for p in ev_pairs & tr_pairs))
# train subcase/label structure identical?
report["train_subcase_counts"] = {f"{a}|{b}": c for (a, b), c in Counter((r["subcase"], r["gold_label"]) for r in tr).items()}
json.dump(report, open(f"{OUT}/audit.json", "w"), indent=1)

for nm in ("eval", "train"):
    R = report[nm]
    print(nm, "n", R["n"], R["labels"], "lenP %.2f lenH %.2f" % (R["mean_len_premise"], R["mean_len_hyp"]),
          R["min_max_len_premise"], R["min_max_len_hyp"], "vocab", R["vocab_size"],
          "uniq pairs", R["n_unique_pairs"], "uniq prem", R["n_unique_premises"])
    print(" the-the bug:", R["the_the_bug"])
print("overlap", report["overlap"])
print()
print("Heuristic satisfaction on eval (fraction lex / subseq / const):")
for k, v in report["eval"]["satisfaction"].items():
    n = v["n"]
    print(f"{k:32s} lex={v['lex']/n:.3f} subseq={v['subseq']/n:.3f} const={v['const']/n:.3f} const_clause={v['const_clause']/n:.3f}")
