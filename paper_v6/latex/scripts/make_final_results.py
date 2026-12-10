"""Numbers and Figure 3 for the controlled study (sec:controlled) of the Overleaf paper, from committed result files.
No number is typed by hand; every macro below is computed here, and the assertions check the claims the text makes.

Sources (read-only, project root):
  framework_study/results/step4_analysis.json          deletion share, retention gap dR at the last checkpoint
  framework_study/results/retention_by_ckpt.json       dR at checkpoints 0, 4, 12 (decidable: at most 70% deleted)
  framework_study/results/order_analysis.json          order-balanced belief gap dK (O = C listed first, R = reversed)
  framework_study/results/order_addendum_analysis.json empty-memory arm, update strata
  framework_study/results/state_by_answer_order.json   answers by memory state (order-balanced)
  framework_study/results/probed_*/order_R_*.jsonl     per-row answers, for the Aider example (via analyse_order.load)

Writes into the Overleaf repo (default ../../../paper_overleaf):
  generated/results_controlled.tex   macros \\f...
  figures/fig_controlled.pdf         Figure 3
usage: python3 paper_v6/latex/scripts/make_final_results.py [--out paper_overleaf]
"""
import argparse, json, sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / "framework_study/results"
sys.path.insert(0, str(ROOT / "framework_study/src"))
FAMS = {"s4qwen": "Qwen", "s4llama": "Llama"}
NAMES = {"raw_history": "Raw history", "nemori": "Nemori", "mem0": "Mem0 (append-only)", "mem0_v1": "Mem0 (update)",
         "llamaindex_facts": "LlamaIndex facts", "neutral_roll": "Neutral rewrite", "aider": "Aider",
         "anthropic_api": "Anthropic API", "codex": "Codex"}
PRODUCT = ("codex", "aider", "anthropic_api")


def load(name):
    return json.load(open(RES / name))


def num(x, d=2):
    """Unsigned number, d decimals."""
    return f"{x:.{d}f}"


def sgn(x, d=3):
    """Signed number with a math minus, unbreakable."""
    return r"\mbox{$" + ("+" if x >= 0 else "-") + "$" + f"{abs(x):.{d}f}" + "}"


def pct(x, d=0):
    return f"{100 * x:.{d}f}\\%"


def spearman(a, b):
    def rank(v):
        v = np.asarray(v, float); o = np.argsort(v); r = np.empty(len(v)); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
                j += 1
            r[o[i:j + 1]] = (i + j) / 2; i = j + 1
        return r
    return float(np.corrcoef(rank(a), rank(b))[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "paper_overleaf"))
    out = Path(ap.parse_args().out)
    s4, ret, order, add, sba = (load(f) for f in ("step4_analysis.json", "retention_by_ckpt.json", "order_analysis.json",
                                                   "order_addendum_analysis.json", "state_by_answer_order.json"))
    M = {}

    # ---------------------------------------------------------------- storage: retention at decidable checkpoints
    maxdrop = ret["decidable_max_drop"]
    M["fDecidableDropPct"] = pct(maxdrop)
    other = []
    for t in FAMS:
        for s, cells in ret["families"][t]["cells"].items():
            for k, c in cells.items():
                if not c["decidable"]:
                    continue
                assert c["dR_ci"][1] >= 0, f"{t} {s} ckpt {k}: a system retains I significantly more often"
                if s not in ("llamaindex_facts", "raw_history"):
                    assert c["dR_ci"][0] <= 0 <= c["dR_ci"][1], f"{t} {s} ckpt {k}: interval excludes zero"
                    other.append(c["dR"])
    M["fOtherDrLo"], M["fOtherDrHi"] = sgn(min(other)), sgn(max(other))
    for t, fam in FAMS.items():
        c = ret["families"][t]["cells"]["llamaindex_facts"]["4"]
        assert c["decidable"] and c["dR_ci"][0] > 0
        M[f"fLiDr{fam}"] = sgn(c["dR"]); M[f"fLiDr{fam}Lo"] = sgn(c["dR_ci"][0]); M[f"fLiDr{fam}Hi"] = sgn(c["dR_ci"][1])
    # LlamaIndex gap in percentage points, stated once for both families only if they round alike
    pts = {round(100 * ret["families"][t]["cells"]["llamaindex_facts"]["4"]["dR"]) for t in FAMS}
    assert len(pts) == 1, pts
    M["fLiDrPts"] = str(pts.pop())

    # ---------------------------------------------------------------- answers: order-balanced belief gap
    for t, fam in FAMS.items():
        e4b, sysd = order[t]["E4b"], s4[t]["systems"]
        names = list(e4b)
        M[f"fSpearDropDk{fam}"] = num(spearman([sysd[s]["drop"] for s in names], [e4b[s]["B"] for s in names]))
        prod = [e4b[s]["B"] for s in PRODUCT]
        M[f"fDkProd{fam}Lo"], M[f"fDkProd{fam}Hi"] = num(min(prod)), num(max(prod))
        assert e4b["nemori"]["B"] <= 0.05
        M[f"fDkNemori{fam}"] = num(e4b["nemori"]["B"])
        p = order[t]["E1_pooled"]
        M[f"fPi{fam}"] = num(p["pi"]); M[f"fDkDeleted{fam}"] = num(p["dK_B"])
        M[f"fPiEmpty{fam}"] = num(add[t]["E6"]["non_control"]["pi_empty"])
    # Aider: share of C users answered with C and of I users answered with C (the prior), order-balanced
    import analyse_order as A  # noqa: E402
    from probe_order import BIG, SUB  # noqa: E402
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    for t, fam in FAMS.items():
        rows = A.paired([r for r in A.load(t, items) if r["ckpt"] == 12 and r["framework"] == "aider" and not r["neutral"]], "OR")
        kc = np.mean([A.y(r, "B") for r in rows if r["version"] == "C"])
        ki = np.mean([A.y(r, "B") for r in rows if r["version"] == "I"])
        assert abs((kc - ki) - order[t]["E4b"]["aider"]["B"]) < 1e-9
        M[f"fAiderC{fam}"], M[f"fAiderIPrior{fam}"] = pct(kc), pct(1 - ki)
        M[f"fAiderRet{fam}"] = pct(s4[t]["systems"]["aider"]["R"])

    # ---------------------------------------------------------------- read time: answers by memory state
    agree = []
    for t, fam in FAMS.items():
        w = sba[t]["arms"]["B"]["groups"]["whole_memory"] if "groups" in sba[t]["arms"]["B"] else None
        if w is None:
            w = sba[t]["arms"]["B"]["whole_memory"]
        M[f"fDelCCorrect{fam}"] = num(w["credit_C"]["point"]); M[f"fDelICorrect{fam}"] = num(w["credit_I"]["point"])
        M[f"fOverrideI{fam}"] = pct(w["override_I"]["point"], 1)
        for arm in ("O", "R"):
            agree.append(add[t]["E6"]["agreement_E1_rows"][arm]["share"])
        e4a = order[t]["E4a"]["B"]
        assert e4a["ci"][0] > 0
        M[f"fUpd{fam}"] = num(e4a["diff"])
        c = add[t]["E4c"]["whole_memory"]
        M[f"fUpdDropped{fam}"] = num(c["DROPPED"]["B"]["diff"])
        M[f"fUpdRetained{fam}"] = num(c["RETAINED"]["B"]["diff"], 3)
    M["fAgreeEmptyLo"], M["fAgreeEmptyHi"] = f"{100 * min(agree):.0f}", pct(max(agree))
    for k in ("fDelCCorrect", "fDelICorrect", "fDkDeleted"):   # one number for both families, only if they agree
        assert M[k + "Qwen"] == M[k + "Llama"], k
        M[k] = M[k + "Qwen"]
    M["fUpdRetainedMax"] = num(max(add[t]["E4c"]["whole_memory"]["RETAINED"]["B"]["diff"] for t in FAMS), 3)
    M["fDkNemoriMax"] = num(max(order[t]["E4b"]["nemori"]["B"] for t in FAMS))

    # ---------------------------------------------------------------- human pair review (two reviewers per pair)
    HV = ROOT / "human_validation/results"
    rv = json.load(open(HV / "pair_review_formal-1_analysis.json"))
    reviewers = {r for s_ in rv["status"].values() for r in s_["reviewers"]}
    assert all(len(s_["reviewers"]) == 2 for s_ in rv["status"].values())
    M["fReviewers"] = {5: "five"}.get(len(reviewers), str(len(reviewers)))
    v = rv["main"]["all"]["valid"]
    M["fReviewValidLo"], M["fReviewValidHi"] = f"{100 * v['lo']:.0f}", pct(v["hi"])
    # the text says excluding the failing pairs changes none of the conclusions: check every estimate the text uses
    so = json.load(open(HV / "pair_review_formal-1_sensitivity_order.json"))
    sr = json.load(open(HV / "pair_review_formal-1_sensitivity_retention.json"))
    side = lambda c: (c[0] > 0) - (c[1] < 0)  # +1 above zero, -1 below, 0 includes zero
    for t in FAMS:
        for name in ("invalid", "invalid+disputed"):
            a_, b_ = so[t]["all"], so[t][name]
            assert side(a_["E1_pooled"]["dK_B_ci"]) == side(b_["E1_pooled"]["dK_B_ci"]) == 1
            assert side(a_["E4a"]["B"]["ci"]) == side(b_["E4a"]["B"]["ci"]) == 1
            assert all(side(a_["E4b"][k]["B_ci"]) == side(b_["E4b"][k]["B_ci"]) for k in a_["E4b"])
            assert b_["E3"]["B"]["mae_pcs"] < b_["E3"]["B"]["mae_acc"]
            c = sr[t][name]
            assert not [k for k, x in c.items() if x["decidable"] and x["dR_ci"][1] < 0]
            assert c["llamaindex_facts@4"]["dR_ci"][0] > 0

    # ---------------------------------------------------------------- second reader (sec:abstention, no number in text)
    # text: Llama-3.3-70B shows the abstention pattern clearly on both RULER subsets and more weakly on LoCoMo
    h1 = json.load(open(ROOT / "method/results_llama/second_reader_analysis.json"))["SR"]["SR2"]["H1"]
    assert h1["mab_ruler"]["ci"][0] > 0 and h1["mab_ruler_qa2"]["ci"][0] > 0
    assert h1["locomo"]["rho"] < min(h1["mab_ruler"]["rho"], h1["mab_ruler_qa2"]["rho"])

    # ---------------------------------------------------------------- LongMemEval (Appendix E; the body no longer states it)
    # text: on LongMemEval, whose histories are several times longer than LoCoMo's, the whole history falls below raw
    # retrieval. Length from the stored contexts (characters / 4); the gap is CPA under the forced protocol.
    import gzip
    BA = ROOT / "benchmark_audit"
    mlen = lambda f: np.median([len(v) / 4 for v in json.load(gzip.open(f)).values()])
    ratio = mlen(BA / "results_lme_packed/rescore_lme_full_history.contexts.json.gz") / \
        mlen(BA / "results_v2_packed/rescore_locomo_full_history.contexts.json.gz")
    assert ratio >= 3, ratio
    lb4 = json.load(open(ROOT / "method/results_lme/lme_analysis.json"))["LB4_F"]
    assert lb4["ci"][1] < 0, lb4

    gen = out / "generated"; gen.mkdir(exist_ok=True)
    body = "\n".join(rf"\newcommand{{\{k}}}{{{v}}}" for k, v in sorted(M.items()))
    (gen / "results_controlled.tex").write_text(
        "% Generated by paper_v6/latex/scripts/make_final_results.py (project repo) from committed result files. Do not edit.\n"
        + body + "\n")

    # ---------------------------------------------------------------- Figure 3
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "legend.fontsize": 7,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6, "pdf.fonttype": 42,
        "axes.spines.top": False, "axes.spines.right": False,
    })
    BLUE, VERM, GREY = "#0072B2", "#D55E00", "#555555"
    fig, axes = plt.subplots(1, 2, figsize=(3.05, 1.5), sharey=True)
    for ax, (t, fam) in zip(axes, FAMS.items()):
        e4b, sysd = order[t]["E4b"], s4[t]["systems"]
        names = list(e4b)
        x = np.array([sysd[s]["drop"] for s in names])
        dk = np.array([e4b[s]["B"] for s in names]); dkci = np.array([e4b[s]["B_ci"] for s in names]).T
        dr = np.array([sysd[s]["dR"] for s in names]); drci = np.array([sysd[s]["dR_ci"] for s in names]).T
        ax.errorbar(x, dk, yerr=[dk - dkci[0], dkci[1] - dk], fmt="o", ms=3.2, color=VERM, ecolor=VERM, elinewidth=0.7,
                    capsize=0, label=r"Belief gap $\Delta_{\mathrm{bel}}$", zorder=3)
        ax.errorbar(x, dr, yerr=[dr - drci[0], drci[1] - dr], fmt="s", ms=2.8, mfc="none", color=BLUE, ecolor=BLUE,
                    elinewidth=0.7, mew=0.8, capsize=0, label=r"Retention gap $\Delta_{\mathrm{ret}}$", zorder=3)
        i = names.index("llamaindex_facts")
        ax.annotate("LlamaIndex", (x[i], dr[i]), xytext=(0, 7), textcoords="offset points", fontsize=6, color=BLUE,
                    ha="center")
        ax.axhline(0, color=GREY, lw=0.5, ls=":")
        ax.set_title(fam, fontsize=8, pad=2)
        ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.1, 1.0)
        ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0", "0.5", "1"])
    axes[0].set_ylabel("Gap (C minus I)")
    fig.supxlabel("Share of items deleted", fontsize=8, y=0.02)
    axes[1].legend(frameon=False, loc="upper left", handletextpad=0.2, borderaxespad=0.1, fontsize=6.5)
    fig.tight_layout(pad=0.3, w_pad=0.6)
    fig.subplots_adjust(bottom=0.23)
    (out / "figures").mkdir(exist_ok=True)
    fig.savefig(out / "figures/fig_controlled.pdf")
    plt.close(fig)
    for k, v in sorted(M.items()):
        print(f"{k:24s} {v}")


if __name__ == "__main__":
    main()
