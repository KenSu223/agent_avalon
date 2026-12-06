"""Characterise how the two members of each LI minimal pair differ:
word-level edit type (deletion / insertion / substitution / reordering) and
which words are deleted; and the within-pair difference in mean unigram
log-probability per (approximate) token."""
import os, json, re, difflib, collections
import numpy as np, pandas as pd
ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/morcela"
df = pd.read_csv(os.path.join(ROOT, "repo", "data", "linguistic_inquiry_data.csv"))
tok = pd.read_csv(os.path.join(ROOT, "scripts", "out", "approx_tokenized.csv"))

def words(s):
    return re.findall(r"[A-Za-z']+|[^\sA-Za-z']", s.lower())

res = {}
kinds = collections.Counter(); deleted = collections.Counter(); inserted = collections.Counter()
pure_del = []
for g, b in zip(df["Good Sentence"], df["Bad Sentence"]):
    gw, bw = words(g), words(b)
    sm = difflib.SequenceMatcher(a=gw, b=bw, autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    tags = set(o[0] for o in ops)
    if not ops:
        k = "identical"
    elif tags == {"delete"}:
        k = "deletion"
        for o in ops: deleted.update(gw[o[1]:o[2]])
    elif tags == {"insert"}:
        k = "insertion"
        for o in ops: inserted.update(bw[o[3]:o[4]])
    elif sorted(gw) == sorted(bw):
        k = "reordering"
    else:
        k = "substitution/mixed"
    kinds[k] += 1
    pure_del.append(k == "deletion")
pure_del = np.array(pure_del)
res["edit_kinds"] = dict(kinds)
res["top_deleted_words"] = deleted.most_common(12)
res["top_inserted_words"] = inserted.most_common(12)
gwn = df["Good Sentence"].str.split().str.len().to_numpy(); bwn = df["Bad Sentence"].str.split().str.len().to_numpy()
short = bwn < gwn
res["n_bad_shorter"] = int(short.sum())
res["n_bad_shorter_pure_deletion"] = int((short & pure_del).sum())
res["frac_bad_shorter_pure_deletion"] = float((short & pure_del).sum() / short.sum())

g = tok[tok.side == "Good"].reset_index(drop=True); b = tok[tok.side == "Bad"].reset_index(drop=True)
dub = g.uni_per_tok - b.uni_per_tok   # >0: acceptable member has higher mean unigram log-prob
res["frac_good_higher_ubar"] = float((dub > 0).mean())
for name, m in [("bad_shorter", short), ("equal", bwn == gwn), ("bad_longer", bwn > gwn)]:
    res[f"frac_good_higher_ubar_{name}"] = float((dub[m] > 0).mean())
json.dump(res, open(os.path.join(ROOT, "scripts", "out", "pair_edits.json"), "w"), indent=1)
for k, v in res.items(): print(k, v)
