"""Does the human rating difference within a minimal pair shrink with
sentence length?  (Evidence on whether dividing by length is psychologically
motivated.)  Also: human pairwise preference by within-pair length relation."""
import os, json
import numpy as np, pandas as pd
from scipy import stats
ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/morcela"
df = pd.read_csv(os.path.join(ROOT, "repo", "data", "linguistic_inquiry_data.csv"))
gw = df["Good Sentence"].str.split().str.len().to_numpy().astype(float)
bw = df["Bad Sentence"].str.split().str.len().to_numpy().astype(float)
gap = (df["Good Sentence LS"] - df["Bad Sentence LS"]).to_numpy()
mlen = (gw + bw) / 2
res = {}
r = stats.pearsonr(gap, mlen); res["r_gap_meanlen"] = float(r.statistic); res["p_gap_meanlen"] = float(r.pvalue)
r = stats.spearmanr(gap, mlen); res["rho_gap_meanlen"] = float(r.statistic); res["p_rho_gap_meanlen"] = float(r.pvalue)
r = stats.pearsonr(gap, 1 / mlen); res["r_gap_invmeanlen"] = float(r.statistic)
# restrict to equal-length pairs to remove the length-difference confound
eq = gw == bw
r = stats.pearsonr(gap[eq], mlen[eq]); res["r_gap_len_equalpairs"] = float(r.statistic); res["p_gap_len_equalpairs"] = float(r.pvalue)
# phenomenon-level (average within phenomenon) to avoid item non-independence
df["phen"] = df["Bad ID"].str.rsplit(".", n=2).str[0]
ph = pd.DataFrame({"phen": df.phen, "gap": gap, "mlen": mlen}).groupby("phen").mean()
r = stats.pearsonr(ph.gap, ph.mlen); res["r_gap_len_phenomenon_level"] = float(r.statistic); res["p_gap_len_phenomenon_level"] = float(r.pvalue); res["n_phen"] = int(len(ph))
# extremity of single ratings vs length
ls = np.r_[df["Good Sentence LS"], df["Bad Sentence LS"]]; w = np.r_[gw, bw]
r = stats.pearsonr(np.abs(ls), w); res["r_absLS_words"] = float(r.statistic); res["p_absLS_words"] = float(r.pvalue)
# gap by length tercile
q = pd.qcut(mlen, 3, labels=["short", "mid", "long"])
res["gap_by_len_tercile"] = {str(k): float(v) for k, v in pd.Series(gap).groupby(q, observed=True).mean().items()}
res["len_tercile_edges"] = [float(x) for x in pd.qcut(mlen, 3, retbins=True)[1]]
# human pairwise preference by length relation
d = bw - gw
for name, m in [("bad_shorter", d < 0), ("equal", d == 0), ("bad_longer", d > 0), ("all", np.ones_like(d, bool))]:
    res[f"human_LS_pref_{name}"] = float((gap[m] > 0).mean())
    res[f"human_LS_gap_{name}"] = float(gap[m].mean())
    res[f"n_{name}"] = int(m.sum())
fc = df["Bad Sentence FC Mean"].to_numpy()
for name, m in [("bad_shorter", d < 0), ("equal", d == 0), ("bad_longer", d > 0), ("all", np.ones_like(d, bool))]:
    res[f"human_FC_pref_{name}"] = float((fc[m] < 0.5).mean())
json.dump(res, open(os.path.join(ROOT, "scripts", "out", "length_dilution.json"), "w"), indent=1)
for k, v in res.items(): print(k, v)

# within-phenomenon: demean gap and length inside each phenomenon
t = pd.DataFrame({"phen": df.phen, "gap": gap, "mlen": mlen})
t["gap_c"] = t.gap - t.groupby("phen").gap.transform("mean")
t["len_c"] = t.mlen - t.groupby("phen").mlen.transform("mean")
m = t.groupby("phen").mlen.transform("std") > 0
r = stats.pearsonr(t.gap_c[m], t.len_c[m])
res2 = {"r_gap_len_within_phen": float(r.statistic), "p_within": float(r.pvalue), "n_pairs_within": int(m.sum()),
        "sd_len_within_phen_mean": float(t.groupby("phen").mlen.std().mean())}
print(res2)
res.update(res2)
json.dump(res, open(os.path.join(ROOT, "scripts", "out", "length_dilution.json"), "w"), indent=1)
