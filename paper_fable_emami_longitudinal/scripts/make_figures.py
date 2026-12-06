"""Generate the paper's data figures (figures/*.pdf) from committed result files in ../paper_scratch/repo_snapshot (read-only).

Run:  python3 scripts/make_figures.py
Every plotted point is read from a result file; nothing is typed by hand.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
SNAP = OUT.parent / "paper_scratch" / "repo_snapshot"
M = SNAP / "method/results"
F = SNAP / "framework_study/results"
FIG = OUT / "figures"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "Nimbus Roman", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
})
# colour-blind-safe palette (Okabe-Ito); each series also has its own marker
BLUE, ORANGE, GREEN, GREY = "#0072B2", "#D55E00", "#009E73", "#555555"

SHORT = {"raw_rag": "Raw retrieval", "mem0": "Mem0 2.2.1", "mem0_v1": "Mem0 1.0.11", "aider": "Aider", "codex": "Codex",
         "llamaindex_facts_default": "LlamaIndex", "anthropic_api": "Anthropic"}


def abstention():
    """Native-protocol abstention rate vs. accuracy gained by forcing an answer (the two quantities of prediction H1)."""
    pr = json.load(open(M / "protocol_analysis.json"))
    fig, ax = plt.subplots(figsize=(3.03, 2.15))
    series = [("locomo", "LoCoMo (cat. 1–4)", BLUE, "o"), ("mab_ruler", "RULER-QA1", ORANGE, "s"), ("mab_ruler_qa2", "RULER-QA2", GREEN, "^")]
    for key, label, col, mk in series:
        x = pr[key]
        ab = [100 * a for a in x["abst"]["A"]]
        gain = [f - a for f, a in zip(x["acc"]["F"], x["acc"]["A"])]
        ax.scatter(ab, gain, s=16, marker=mk, facecolor=col if key != "mab_ruler_qa2" else "none", edgecolor=col, linewidth=0.8, label=label, zorder=3)
        if key == "mab_ruler":
            for s, dx, dy, ha in (("aider", -3, 0.004, "right"), ("llamaindex_facts_default", -3, 0.004, "right"), ("mem0_v1", 3, -0.006, "left")):
                i = x["systems"].index(s)
                ax.annotate(SHORT[s], (ab[i], gain[i]), xytext=(ab[i] + dx, gain[i] + dy), fontsize=6.5, ha=ha, va="center", color=GREY)
    ax.axhline(0, color="#999999", linewidth=0.5, zorder=1)
    ax.set_xlabel("Abstention under the native protocol (% of questions)")
    ax.set_ylabel("Accuracy gain when forced")
    ax.set_xlim(0, 85); ax.set_ylim(-0.06, 0.26)
    ax.legend(loc="upper left", frameon=False, handletextpad=0.2, borderaxespad=0.1)
    fig.tight_layout(pad=0.3)
    fig.savefig(FIG / "fig_abstention.pdf")
    plt.close(fig)


def calibration():
    """Paired study: raw accuracy and PCS against judge-coded retention, one point per system x checkpoint cell."""
    s4 = json.load(open(F / "step4_analysis.json"))
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.5), sharey=True)
    for ax, (fam, title) in zip(axes, (("s4qwen", "Qwen3-235B"), ("s4llama", "Llama-3.3-70B"))):
        cells = s4[fam]["P4_7"]["per_cell"]
        R = [c["R"] for c in cells]
        ax.plot([0, 1], [0, 1], color="#999999", linewidth=0.6, zorder=1)
        ax.scatter(R, [c["acc"] for c in cells], s=18, marker="o", facecolor="none", edgecolor=ORANGE, linewidth=0.9, label="Raw accuracy", zorder=3)
        ax.scatter(R, [c["pcs"] for c in cells], s=18, marker="x", color=BLUE, linewidth=0.9, label="PCS", zorder=4)
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("Judge-coded retention of the cell")
        ax.set_xlim(-0.03, 1.03); ax.set_ylim(-0.05, 1.05)
    axes[0].set_ylabel("Score of the cell")
    axes[0].legend(loc="lower right", frameon=False, handletextpad=0.2)
    fig.tight_layout(pad=0.3)
    fig.savefig(FIG / "fig_calibration.pdf")
    plt.close(fig)


if __name__ == "__main__":
    abstention(); calibration()
    for f in sorted(FIG.glob("*.pdf")):
        print("wrote", f.relative_to(OUT))
