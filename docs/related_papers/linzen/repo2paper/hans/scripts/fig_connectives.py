"""Figure: % of items each model labels non-entailment, by subordinating connective and by whether
the hypothesis is the subordinate clause or the main clause. Colour = gold label."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/hans"
d = json.load(open(f"{ROOT}/scripts/out/lexical_cues.json"))["connectives"]

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times"],
                     "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42})
order = ["if", "unless", "in case", "whether or not", "after", "before", "because", "since", "although", "though", "while"]
models = ["DA", "ESIM", "SPINN", "BERT"]
C_NON, C_ENT = "#D55E00", "#0072B2"

fig, axes = plt.subplots(1, 4, figsize=(6.3, 2.05), sharey=True)
for ax, m in zip(axes, models):
    for i, c in enumerate(order):
        for pos, mk, off in (("sub", "o", -0.17), ("main", "s", 0.17)):
            v = d[f"{c}|{pos}"]
            col = C_NON if v["gold"] == "non-entailment" else C_ENT
            y = v[m] * 100
            if pos == "sub":
                ax.plot(i + off, y, mk, ms=4.2, color=col, mec=col, zorder=3)
            else:
                ax.plot(i + off, y, mk, ms=4.0, mfc="white", mec=col, mew=1.1, zorder=3)
    ax.axvline(3.5, color="0.55", lw=0.6, ls="--")
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=90, fontsize=7)
    ax.set_xlim(-0.6, len(order) - 0.4)
    ax.set_ylim(-4, 104)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.grid(axis="y", lw=0.3, color="0.85")
    ax.set_title(m, fontsize=9, pad=3)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("% labeled non-entailment")
handles = [Line2D([], [], marker="o", ls="", color="0.3", ms=4.2, label="hypothesis = subordinate clause"),
           Line2D([], [], marker="s", ls="", mfc="white", mec="0.3", mew=1.1, ms=4.0, label="hypothesis = main clause"),
           Line2D([], [], marker="s", ls="", color=C_NON, ms=5, label="gold: non-entailment"),
           Line2D([], [], marker="s", ls="", color=C_ENT, ms=5, label="gold: entailment")]
fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, 1.03),
           handletextpad=0.3, columnspacing=1.2)
fig.tight_layout(rect=(0, 0, 1, 0.92), w_pad=0.6)
os.makedirs(f"{ROOT}/draft/figures", exist_ok=True)
fig.savefig(f"{ROOT}/draft/figures/connectives.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(f"{ROOT}/scripts/out/connectives.png", dpi=200, bbox_inches="tight", pad_inches=0.02)

# summary numbers used in the text
nonver = ["if", "unless", "in case", "whether or not"]
ver = ["after", "before", "because", "since", "although", "though", "while"]
summ = {}
for m in models:
    def mean(keys):
        return sum(d[k][m] for k in keys) / len(keys) * 100
    summ[m] = {
        "sub_nonveridical": mean([f"{c}|sub" for c in nonver]),
        "sub_veridical": mean([f"{c}|sub" for c in ver]),
        "main_all": mean([f"{c}|main" for c in order]),
        "main_if_unless": mean(["if|main", "unless|main"]),
        "sub_all": mean([f"{c}|sub" for c in order]),
        "sub_nonveridical_range": [min(d[f"{c}|sub"][m] for c in nonver) * 100, max(d[f"{c}|sub"][m] for c in nonver) * 100],
        "sub_veridical_range": [min(d[f"{c}|sub"][m] for c in ver) * 100, max(d[f"{c}|sub"][m] for c in ver) * 100],
        "sub_nonveridical_excl_whether": mean([f"{c}|sub" for c in ["if", "unless", "in case"]]),
        "main_max": max(d[f"{c}|main"][m] for c in order) * 100,
        "any_max": max(max(d[f"{c}|main"][m], d[f"{c}|sub"][m]) for c in order) * 100,
    }
json.dump(summ, open(f"{ROOT}/scripts/out/connectives_summary.json", "w"), indent=1)
for m in models:
    print(m, summ[m])
