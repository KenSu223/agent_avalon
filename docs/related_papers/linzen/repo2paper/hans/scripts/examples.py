"""Print one example per template, and per-template counts, for the evaluation set."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import OrderedDict, Counter
from common import load_set

rows = load_set()
seen = OrderedDict()
cnt = Counter()
for r in rows:
    k = (r["heuristic"], r["subcase"], r["template"])
    cnt[k] += 1
    if k not in seen:
        seen[k] = r
for k, r in seen.items():
    print(f"{k[1]:32s} {k[2]:7s} n={cnt[k]:4d} {r['gold_label'][:6]} | {r['sentence1']} || {r['sentence2']}")
print("templates:", len(seen), "subcases:", len({k[1] for k in seen}))
