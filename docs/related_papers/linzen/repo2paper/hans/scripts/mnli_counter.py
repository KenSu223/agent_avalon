"""Characterise the MNLI training examples that contradict the lexical-overlap heuristic
(repo/mnli_contradicting_examples, produced by heuristic_finder_scripts/lex_finder.py)."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from common import REPO, OUT

NEG = {"not", "n't", "no", "never", "nor", "none", "nothing", "nobody", "neither", "without", "cannot"}

def words(s):
    s = s.lower().replace("n't", " n't")
    return re.findall(r"[a-z']+|n't", s)

rows = []
with open(os.path.join(REPO, "mnli_contradicting_examples")) as f:
    for line in f:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 3:
            continue
        rows.append(parts)

cats = Counter()
bylab = Counter()
examples = {}
for p, h, lab in rows:
    pw, hw = words(p), words(h)
    neg_dropped = any(w in NEG for w in pw) and not any(w in NEG for w in hw)
    identical = [w for w in pw] == [w for w in hw]
    pset, hset = pw, hw
    # same multiset of words but different order (permutation-like)?
    is_contig = any(pw[i:i+len(hw)] == hw for i in range(len(pw)-len(hw)+1))
    if neg_dropped:
        c = "negation in premise dropped"
    elif identical:
        c = "identical strings"
    elif is_contig:
        c = "contiguous subsequence (no negation cue)"
    else:
        c = "non-contiguous, no negation cue"
    cats[c] += 1
    bylab[(c, lab)] += 1
    examples.setdefault(c, []).append((p, h, lab))

res = {"n": len(rows), "labels": dict(Counter(r[2] for r in rows)),
       "categories": dict(cats), "by_label": {f"{a}|{b}": v for (a, b), v in bylab.items()}}
json.dump(res, open(f"{OUT}/mnli_counter.json", "w"), indent=1)
print(json.dumps(res, indent=1))
for c in examples:
    print("==", c)
    for e in examples[c][:40]:
        print("   ", " || ".join(e))

# ---- word-order analysis: is the hypothesis an (order-preserving, possibly gapped) subsequence of the premise?
def gapped_subseq(h, p):
    it = iter(p)
    return all(w in it for w in h)

order = Counter()
order_ex = []
for p, h, lab in rows:
    pw, hw = words(p), words(h)
    neg_dropped = any(w in NEG for w in pw) and not any(w in NEG for w in hw)
    if neg_dropped or pw == hw:
        continue
    if not gapped_subseq(hw, pw):
        order["order changed"] += 1
        order_ex.append((p, h, lab))
    else:
        order["order preserved"] += 1
print(order)
res["order_among_nonneg_nonidentical"] = dict(order)
json.dump(res, open(f"{OUT}/mnli_counter.json", "w"), indent=1)
for e in order_ex:
    print("  ORD", " || ".join(e))
