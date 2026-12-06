"""Figure 1: human acceptability vs. sentence length, and within-pair length
differences, from repo/data/linguistic_inquiry_data.csv.  Also prints the
numbers quoted in the caption / Table 3 reference row."""
import os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/morcela"
df = pd.read_csv(os.path.join(ROOT, "repo", "data", "linguistic_inquiry_data.csv"))
gw = df["Good Sentence"].str.split().str.len().to_numpy()
bw = df["Bad Sentence"].str.split().str.len().to_numpy()
gls = df["Good Sentence LS"].to_numpy(); bls = df["Bad Sentence LS"].to_numpy()

plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix", "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "pdf.fonttype": 42})
C_GOOD, C_BAD = "#2b6cb0", "#c05621"
fig, axes = plt.subplots(1, 2, figsize=(3.2, 1.7), gridspec_kw=dict(width_ratios=[1.25, 1]))

ax = axes[0]
rng = np.random.default_rng(0)
ax.scatter(gw + rng.uniform(-.25, .25, len(gw)), gls, s=2.2, c=C_GOOD, alpha=.45, lw=0, label="acceptable")
ax.scatter(bw + rng.uniform(-.25, .25, len(bw)), bls, s=2.2, c=C_BAD, alpha=.45, lw=0, label="unacceptable")
r = stats.pearsonr(np.r_[gw, bw], np.r_[gls, bls]).statistic
ax.set_xlabel("length (words)")
ax.set_ylabel("acceptability (LS, z)")
ax.text(0.97, 0.04, f"$r={r:.2f}$", transform=ax.transAxes, ha="right", va="bottom")
ax.set_xlim(2, 30)
leg = ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False,
                handletextpad=0.05, borderpad=0.0, columnspacing=0.6, markerscale=3.5, fontsize=6.5)
for h in leg.legend_handles:
    h.set_alpha(1)
ax.text(-0.3, 1.02, "(a)", transform=ax.transAxes, fontsize=7.5)

ax = axes[1]
d = bw - gw
vals = np.arange(-2, 3)
cnt = np.array([(d == v).sum() for v in vals])
cols = ["#c53030", "#c53030", "#a0aec0", "#2b6cb0", "#2b6cb0"]
ax.bar(vals, cnt, color=cols, width=0.75)
for v, c in zip(vals, cnt):
    ax.text(v, c + 6, str(c), ha="center", va="bottom", fontsize=6)
ax.set_xticks(vals)
ax.set_xlabel("$\\Delta$length (words)\nunacc. $-$ acc.")
ax.set_ylabel("pairs")
ax.set_ylim(0, 400)
ax.text(-1.5, 300, f"{(d<0).mean()*100:.1f}%\nbad\nshorter", ha="center", va="center", fontsize=6, color="#c53030")
ax.text(-0.42, 1.02, "(b)", transform=ax.transAxes, fontsize=7.5)
for a in axes:
    a.spines["top"].set_visible(False); a.spines["right"].set_visible(False)
fig.tight_layout(pad=0.2, w_pad=0.6)
out = os.path.join(ROOT, "draft", "fig_data.pdf")
fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
print("saved", out, "r=", r, "counts", dict(zip(vals.tolist(), cnt.tolist())))
