"""Figure R (sec:audit) of the Overleaf paper: raw accuracy next to counter-prior accuracy for every memory system,
with the empty-memory score and the full-history ceiling as reference lines. Replaces the old rescoring table,
which moves to Appendix E. No number is typed by hand; the assertions check the claims Section 3.1 makes.

Sources (read-only, project root):
  method/results/protocol_analysis.json                       raw accuracy (native, "A") and CPA (forced, "F")
  benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl empty-memory answers ("natural" = native protocol)
  paper_overleaf/generated/extra_v6_fullhist.tex              full-history CPA on LoCoMo (scripts/full_history_cpa.py)
  paper_overleaf/generated/extra_v6.tex                       gold-evidence difficulty gap (scripts/oracle_gap_by_subset.py)
  paper_overleaf/numbers.tex, generated/extra_numbers.tex     threshold-compaction counts used in the text

Writes into the Overleaf repo (default ../../../paper_overleaf):
  figures/fig_rescore.pdf (Figure 2), figures/fig_abstention.pdf (Figure 3), generated/results_rescore.tex (macros)
usage: python3 paper_v6/latex/scripts/make_fig_rescore.py [--out paper_overleaf]
"""
import argparse, json, re
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
NAMES = {"raw_rag": "Raw retrieval", "mem0": "Mem0 (append-only)", "mem0_v1": "Mem0 (update)", "langmem": "LangMem",
         "llamaindex_facts_default": "LlamaIndex facts", "gemini_cli": "Gemini CLI", "neutral_roll": "Neutral rewrite",
         "openhands": "OpenHands", "langchain_summary": "LangChain summary", "aider": "Aider",
         "anthropic_api": "Anthropic API", "codex": "Codex"}
POOR = 0.05  # "answers almost none of the prior-resistant questions": CPA at most this value (grey band)


def macro(path, name):
    m = re.search(r"\\newcommand\{\\" + name + r"\}\{(?:\\mbox\{\$([+-])\$)?([0-9.]+)\}?\}", Path(path).read_text())
    assert m, (path, name)
    return float(m.group(2)) * (-1 if m.group(1) == "-" else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "paper_overleaf"))
    out = Path(ap.parse_args().out)

    pa = json.load(open(ROOT / "method/results/protocol_analysis.json"))
    S = {k: {s: dict(raw=pa[k]["acc"]["A"][i], cpa=pa[k]["cpr"]["F"][i]) for i, s in enumerate(pa[k]["systems"])}
         for k in ("locomo", "mab_ruler")}
    lo, q1 = S["locomo"], S["mab_ruler"]

    # empty memory under the native protocol, same prompt with the memory replaced by "(nothing)"
    cb = [json.loads(l) for l in open(ROOT / "benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl")]
    def empty(fn):
        v = [float(bool(r["correct"])) for r in cb if r["proto"] == "natural" and fn(r) and r.get("correct") is not None]
        return float(np.mean(v)), len(v)
    e_q1, n_q1 = empty(lambda r: r["sub"] == "ruler_qa1")
    e_lo, _ = empty(lambda r: r["bench"] == "LoCoMo" and r.get("category") != 5)
    assert n_q1 == pa["mab_ruler"]["n"] == 100, (n_q1, pa["mab_ruler"]["n"])

    full_hist = macro(out / "generated/extra_v6_fullhist.tex", "vFullHistCpa")

    # ------------------------------------------------------------------ claims of Section 3.1
    # 8 of 11 systems answer almost none of the prior-resistant RULER-QA1 questions ...
    poor = [s for s in q1 if q1[s]["cpa"] <= POOR]
    assert (len(poor), len(q1)) == (8, 11), (poor, len(q1))
    assert "mem0_v1" in poor and "langmem" not in q1
    # ... and score no higher than an empty memory
    assert all(q1[s]["raw"] <= e_q1 + 1e-9 for s in poor), {s: q1[s]["raw"] for s in poor}
    # Mem0 (update) scores the same as an empty memory (both printed to two decimals)
    assert f"{q1['mem0_v1']['raw']:.2f}" == f"{e_q1:.2f}", (q1["mem0_v1"]["raw"], e_q1)
    # the systems that keep the document's text: CPA stays close to raw accuracy
    for s in ("mem0", "raw_rag"):
        assert q1[s]["cpa"] > POOR and q1[s]["raw"] - q1[s]["cpa"] <= 0.10, (s, q1[s])
    # LoCoMo: raw retrieval is the best system by CPA and stays below the full-history ceiling
    assert max(lo, key=lambda s: lo[s]["cpa"]) == "raw_rag" and lo["raw_rag"]["cpa"] < full_hist
    # gold-evidence difficulty gap on RULER-QA1 is small ("answers both kinds almost equally well")
    assert abs(macro(out / "generated/extra_v6.tex", "vDiffGapQaOne")) <= 0.05
    # threshold compaction: the inflation gap holds in all but one system-subset pair
    n_pairs = int(macro(out / "numbers.tex", "inflPairs")); n_cfg = int(macro(out / "generated/extra_numbers.tex", "xInflConfigs"))
    assert n_cfg - n_pairs == 1, (n_pairs, n_cfg)

    # ------------------------------------------------------------------ figure
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "legend.fontsize": 6.5,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6, "pdf.fonttype": 42,
        "axes.spines.top": False, "axes.spines.right": False,
    })
    BLUE, GREY, VERM = "#0072B2", "#555555", "#D55E00"
    order = sorted(lo, key=lambda s: -lo[s]["cpa"])  # same row order as the old table: LoCoMo CPA, descending
    y = np.arange(len(order))[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(3.05, 2.05), sharey=True)
    for ax, (title, d, e) in zip(axes, (("RULER-QA1", q1, e_q1), ("LoCoMo", lo, e_lo))):
        if d is q1:
            ax.axvspan(0, POOR, color="0.88", lw=0, zorder=0)
        for yi, s in zip(y, order):
            if s not in d:
                continue
            ax.plot([d[s]["cpa"], d[s]["raw"]], [yi, yi], color="0.6", lw=0.7, zorder=1)
            ax.plot(d[s]["raw"], yi, "o", ms=3.2, mfc="white", mec=GREY, mew=0.8, zorder=3)
            ax.plot(d[s]["cpa"], yi, "o", ms=3.2, color=BLUE, zorder=3)
        ax.axvline(e, color=VERM, lw=0.8, ls="--", zorder=2)
        ax.text(e + 0.015, y[0] + 0.9, "no\nmemory", color=VERM, fontsize=6, va="bottom", ha="left", linespacing=0.9)
        if d is lo:
            ax.axvline(full_hist, color=GREY, lw=0.8, ls=":", zorder=2)
            ax.text(full_hist - 0.015, y[0] + 0.9, "full\ncontext", color=GREY, fontsize=6, va="bottom", ha="right",
                    linespacing=0.9)
        ax.set_title(title, fontsize=8, pad=14)
        ax.set_xlim(0, 0.82); ax.set_xticks([0, 0.25, 0.5, 0.75]); ax.set_xticklabels(["0", ".25", ".50", ".75"])
        ax.set_ylim(-0.7, len(order) - 0.3)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(y); axes[0].set_yticklabels([NAMES[s] for s in order])
    h = [plt.Line2D([], [], ls="", marker="o", ms=3.2, mfc="white", mec=GREY, mew=0.8),
         plt.Line2D([], [], ls="", marker="o", ms=3.2, color=BLUE)]
    fig.legend(h, ["Raw accuracy", "CPA"], loc="lower center", ncol=2, frameon=False, handletextpad=0.1,
               columnspacing=1.0, bbox_to_anchor=(0.62, -0.02))
    fig.tight_layout(pad=0.3, w_pad=0.8)
    fig.subplots_adjust(bottom=0.15)
    (out / "figures").mkdir(exist_ok=True)
    fig.savefig(out / "figures/fig_rescore.pdf")
    plt.close(fig)
    print(f"empty memory, native: RULER-QA1 {e_q1:.3f} (n={n_q1}), LoCoMo 1-4 {e_lo:.3f}; full history CPA {full_hist}")
    print("RULER-QA1 memory-poor:", {NAMES[s]: (q1[s]["raw"], q1[s]["cpa"]) for s in poor})

    # ------------------------------------------------------------------ Figure 3 (sec:abstention), two panels
    # (a) gain from forcing vs native abstention, as in scripts/make_exhibits.py; (b) LoCoMo category 5 (unanswerable,
    # open-ended, abstention credited) accuracy vs CPA. Claims of Section 3.2 checked below.
    # with an empty memory, forcing changes nothing on RULER-QA1 (Table 1: native and forced both print as 35%)
    forced_q1 = [float(bool(r["correct"])) for r in cb if r["proto"] == "forced" and r["sub"] == "ruler_qa1" and r.get("correct") is not None]
    print(f"empty memory RULER-QA1: native {e_q1:.3f}, forced (single draw) {np.mean(forced_q1):.3f}")
    h7 = pa["H7"]; ls = pa["locomo"]["systems"]
    cat5 = dict(zip(ls, h7["raw"])); cpa_lo = dict(zip(ls, pa["locomo"]["cpr"]["F"]))
    def rank(v):
        v = np.asarray(v, float); o = np.argsort(v, kind="mergesort"); r = np.empty(len(v)); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
                j += 1
            r[o[i:j + 1]] = (i + j) / 2; i = j + 1
        return r
    sp = lambda u, v: float(np.corrcoef(rank(u), rank(v))[0, 1])
    # protocol_analysis.json stores these correlations against CPA under the native protocol; the paper defines CPA
    # under the forced protocol, so the text and the figure use forced CPA. The stored native versions (with bootstrap
    # intervals) serve as the check that the sign is reliable.
    xF = [cpa_lo[s] for s in ls]; xA = pa["locomo"]["cpr"]["A"]
    assert abs(sp(xA, h7["raw"]) - h7["rho_raw"]) < 1e-9 and abs(sp(xA, h7["J"]) - h7["rho_J"]) < 1e-9
    rho5, rhoJ = sp(xF, [cat5[s] for s in ls]), sp(xF, h7["J"])
    assert rho5 < 0 and h7["ci_raw"][1] < 0 and rhoJ > 0 and h7["ci_J"][0] > 0, (rho5, rhoJ)
    assert max(cat5, key=cat5.get) == "aider"                       # "Aider ... leads"
    M = {"rhoCatFiveF": f"\\mbox{{$-${abs(rho5):.2f}}}", "rhoYoudenF": f"\\mbox{{$+${rhoJ:.2f}}}"}
    # forcing does not restore the ranking: both delta-tau intervals include zero
    for k in ("mab_ruler", "mab_ruler_qa2"):
        ci = pa[k]["H2"]["ci"]; assert ci[0] <= 0 <= ci[1], (k, ci)
    # Aider: forced minus native accuracy on RULER-QA1 is not the largest gain (text calls it an example, not the extreme)
    q = pa["mab_ruler"]; gain = {s: f - a for s, f, a in zip(q["systems"], q["acc"]["F"], q["acc"]["A"])}
    print("RULER-QA1 forcing gains:", {NAMES[s]: round(g, 2) for s, g in sorted(gain.items(), key=lambda x: -x[1])})

    GREEN = "#009E73"
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(3.05, 1.75), gridspec_kw=dict(width_ratios=[1.45, 1]))
    series = [("locomo", "LoCoMo", BLUE, "o"), ("mab_ruler", "QA1", VERM, "s"), ("mab_ruler_qa2", "QA2", GREEN, "^")]
    for key, label, col, mk in series:
        d = pa[key]
        x = d["abst"]["A"]; yv = [f - a for f, a in zip(d["acc"]["F"], d["acc"]["A"])]
        ax.scatter(x, yv, s=11, marker=mk, facecolor="none" if mk == "^" else col, edgecolor=col, linewidth=0.7,
                   label=f"{label}, $\\rho$ = {d['H1']['rho']:.2f}", zorder=3)
    ax.axhline(0, color=GREY, lw=0.5, ls=":")
    ax.set_xlabel("Abstention rate (free report)"); ax.set_ylabel("Gain from forcing")
    ax.set_xlim(0, 0.85); ax.set_xticks([0, 0.4, 0.8])
    ax.legend(frameon=False, loc="upper left", handletextpad=0.1, borderaxespad=0.0, fontsize=5.8, labelspacing=0.25)
    ax.set_title("(a) Answerable", fontsize=7.5, pad=3)
    xs = [cpa_lo[s] for s in ls]; ys = [cat5[s] for s in ls]
    bx.scatter(xs, ys, s=11, color=BLUE, zorder=3)
    for s, off, ha in (("aider", (4, -2), "left"), ("raw_rag", (3, 6), "right")):
        bx.annotate(NAMES[s], (cpa_lo[s], cat5[s]), xytext=off, textcoords="offset points", fontsize=6, color=BLUE, ha=ha)
    bx.text(0.97, 0.93, f"$\\rho$ = {rho5:.2f}".replace("-", "\u2212"), transform=bx.transAxes, ha="right", va="top", fontsize=6.5)
    bx.set_xlabel("CPA"); bx.set_ylabel("Accuracy, unanswerable")
    bx.set_xlim(0, 0.6); bx.set_xticks([0, 0.25, 0.5]); bx.set_xticklabels(["0", ".25", ".50"])
    bx.set_ylim(0.5, 0.9)
    bx.set_title("(b) Unanswerable", fontsize=7.5, pad=3)
    fig.tight_layout(pad=0.3, w_pad=0.9)
    fig.savefig(out / "figures/fig_abstention.pdf")
    plt.close(fig)
    (out / "generated").mkdir(exist_ok=True)
    (out / "generated/results_rescore.tex").write_text(
        "% Generated by paper_v6/latex/scripts/make_fig_rescore.py (project repo) from committed result files. Do not edit.\n"
        + "\n".join(rf"\newcommand{{\{k}}}{{{v}}}" for k, v in sorted(M.items())) + "\n")
    print(M)


if __name__ == "__main__":
    main()
