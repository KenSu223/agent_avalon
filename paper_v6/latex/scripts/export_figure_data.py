"""The numbers behind every figure, as tidy CSV files for redrawing: the four figures of the current Overleaf paper and
the data figures the GPT-written drafts drew (acl_main_20261215, acl_visuals_20261214, acl_rewrite_20261214).

Every value is computed here from committed result files, with the same expressions as the paper's figure scripts
(make_fig_rescore.py for Figures 2-3, make_final_results.py for Figure 4). For the GPT figures the computation follows
the drafts' own analysis code and is checked against the numbers those drafts printed, when their folders are present.
Rates are proportions between 0 and 1; counts are integers.

Sources (read-only, project root):
  method/results/protocol_analysis.json                     Fig 2, Fig 3: raw accuracy, CPA, abstention, Spearman rho
  benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl  Fig 2: no-memory score
  paper_overleaf/generated/extra_v6_fullhist.tex            Fig 2: full-context CPA on LoCoMo
  framework_study/results/step4_analysis.json, order_analysis.json   Fig 4, G5: deletion share, retention and belief gaps
  method/results{,_llama}/protocols_mab_ruler*_<system>{,@thr64k}.jsonl  G1, G2: per-question answers, both readers
  method/property_tests.py (prior draws)                    G2: the screened (prior-resistant) questions
  framework_study/results/probed_<system>_<reader>.jsonl, order_R_<reader>.jsonl   G3, G4: matched user histories

Writes figure_data/data/*.csv (project root)
usage: python3 paper_v6/latex/scripts/export_figure_data.py [--out figure_data]
"""
import argparse, csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
M, FS = ROOT / "method", ROOT / "framework_study/results"
NAMES = {"raw_rag": "Raw retrieval", "mem0": "Mem0 (append-only)", "mem0_v1": "Mem0 (update)", "langmem": "LangMem",
         "llamaindex_facts_default": "LlamaIndex facts", "llamaindex_facts": "LlamaIndex facts", "gemini_cli": "Gemini CLI",
         "neutral_roll": "Neutral rewrite", "openhands": "OpenHands", "langchain_summary": "LangChain summary",
         "aider": "Aider", "anthropic_api": "Anthropic API", "codex": "Codex", "raw_history": "Raw history",
         "nemori": "Nemori"}
READERS = {"s4qwen": "Qwen", "s4llama": "Llama"}
SETS = {"mab_ruler": "QA1", "mab_ruler_qa2": "QA2", "locomo": "LoCoMo"}
ROLLING = ["aider", "anthropic_api", "codex", "gemini_cli", "langchain_summary", "neutral_roll", "openhands"]


def r6(x):
    return round(float(x), 6)


def write(out, name, rows):
    path = out / "data" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"wrote data/{name} ({len(rows)} rows)")
    return rows


def jl(path):
    with open(path) as f:
        return [json.loads(l) for l in f]


def macro(path, name):
    m = re.search(r"\\newcommand\{\\" + name + r"\}\{(?:\\mbox\{\$([+-])\$)?([0-9.]+)\}?\}", Path(path).read_text())
    assert m, (path, name)
    return float(m.group(2)) * (-1 if m.group(1) == "-" else 1)


def spearman(u, v):
    def rank(x):
        x = np.asarray(x, float); o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); i = 0
        while i < len(x):
            j = i
            while j + 1 < len(x) and x[o[j + 1]] == x[o[i]]:
                j += 1
            r[o[i:j + 1]] = (i + j) / 2; i = j + 1
        return r
    return float(np.corrcoef(rank(u), rank(v))[0, 1])


# ---------------------------------------------------------------------------------------------- paper, Figures 2-4
def paper_figures(out):
    pa = json.load(open(M / "results/protocol_analysis.json"))
    cb = jl(ROOT / "benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl")

    def empty(fn):
        v = [float(bool(r["correct"])) for r in cb if r["proto"] == "natural" and fn(r) and r.get("correct") is not None]
        return float(np.mean(v)), len(v)
    e_q1, n_q1 = empty(lambda r: r["sub"] == "ruler_qa1")
    e_lo, n_lo = empty(lambda r: r["bench"] == "LoCoMo" and r.get("category") != 5)
    full = macro(ROOT / "paper_overleaf/generated/extra_v6_fullhist.tex", "vFullHistCpa")

    # Figure 2: one row per system and panel, rows ordered by LoCoMo CPA as in the figure
    lo = dict(zip(pa["locomo"]["systems"], pa["locomo"]["cpr"]["F"]))
    order = sorted(lo, key=lambda s: -lo[s])
    rows = []
    for key, panel in (("mab_ruler", "RULER-QA1"), ("locomo", "LoCoMo")):
        d = pa[key]
        for s in order:
            if s not in d["systems"]:
                continue
            i = d["systems"].index(s)
            rows.append(dict(panel=panel, row_from_top=order.index(s) + 1, system=s, label=NAMES[s],
                             raw_accuracy=r6(d["acc"]["A"][i]), cpa=r6(d["cpr"]["F"][i]),
                             n_questions=d["n"], n_screened=d["n_res"]))
    write(out, "fig2_rescore.csv", rows)
    write(out, "fig2_rescore_reference_lines.csv", [
        dict(panel="RULER-QA1", line="no_memory", value=r6(e_q1), n_questions=n_q1,
             note="reader with an empty memory, free report"),
        dict(panel="LoCoMo", line="no_memory", value=r6(e_lo), n_questions=n_lo,
             note="reader with an empty memory, free report, categories 1-4"),
        dict(panel="LoCoMo", line="full_context", value=r6(full), n_questions="",
             note="CPA when the reader gets the whole conversation"),
        dict(panel="RULER-QA1", line="grey_band_upper_edge", value=0.05, n_questions="",
             note="CPA at most this value counts as answering almost none of the screened questions")])

    # Figure 3a: gain from forcing an answer vs abstention under free report
    rows, corr = [], []
    for key in ("locomo", "mab_ruler", "mab_ruler_qa2"):
        d = pa[key]
        for i, s in enumerate(d["systems"]):
            rows.append(dict(set=SETS[key], system=s, label=NAMES[s], abstention_free=r6(d["abst"]["A"][i]),
                             accuracy_free=r6(d["acc"]["A"][i]), accuracy_forced=r6(d["acc"]["F"][i]),
                             gain_from_forcing=r6(d["acc"]["F"][i] - d["acc"]["A"][i])))
        x = d["abst"]["A"]; y = [f - a for f, a in zip(d["acc"]["F"], d["acc"]["A"])]
        assert abs(spearman(x, y) - d["H1"]["rho"]) < 0.005, key
        corr.append(dict(panel="a", set=SETS[key], x="abstention_free", y="gain_from_forcing", spearman_rho=r6(d["H1"]["rho"]),
                         ci_low=r6(d["H1"]["ci"][0]), ci_high=r6(d["H1"]["ci"][1])))
    write(out, "fig3a_abstention_gain.csv", rows)

    # Figure 3b: LoCoMo category 5 (unanswerable) accuracy vs CPA; Youden's J for the GPT restyle
    h7, ls = pa["H7"], pa["locomo"]["systems"]
    rows = [dict(system=s, label=NAMES[s], cpa_locomo=r6(lo[s]), accuracy_unanswerable=r6(h7["raw"][i]),
                 youden_j=r6(h7["J"][i])) for i, s in enumerate(ls)]
    write(out, "fig3b_unanswerable.csv", rows)
    rho5 = spearman([lo[s] for s in ls], h7["raw"]); rhoJ = spearman([lo[s] for s in ls], h7["J"])
    corr += [dict(panel="b", set="LoCoMo", x="cpa_locomo", y="accuracy_unanswerable", spearman_rho=r6(rho5), ci_low="", ci_high=""),
             dict(panel="b (GPT restyle)", set="LoCoMo", x="cpa_locomo", y="youden_j", spearman_rho=r6(rhoJ), ci_low="", ci_high="")]
    write(out, "fig3_correlations.csv", corr)
    gen = (ROOT / "paper_overleaf/generated/results_rescore.tex").read_text()   # same rho the paper prints
    assert f"{abs(rho5):.2f}" in gen and f"{abs(rhoJ):.2f}" in gen

    # Figure 4: per memory system at checkpoint 12, both readers
    s4 = json.load(open(FS / "step4_analysis.json")); order_a = json.load(open(FS / "order_analysis.json"))
    rows = []
    for t, fam in READERS.items():
        e4b, sysd = order_a[t]["E4b"], s4[t]["systems"]
        for s in e4b:
            rows.append(dict(reader=fam, system=s, label=NAMES[s],
                             delivery="retrieval" if s in ("mem0", "mem0_v1", "nemori") else "whole memory",
                             control=s == "raw_history", share_deleted=r6(sysd[s]["drop"]),
                             retention_gap=r6(sysd[s]["dR"]), retention_gap_ci_low=r6(sysd[s]["dR_ci"][0]),
                             retention_gap_ci_high=r6(sysd[s]["dR_ci"][1]), belief_gap=r6(e4b[s]["B"]),
                             belief_gap_ci_low=r6(e4b[s]["B_ci"][0]), belief_gap_ci_high=r6(e4b[s]["B_ci"][1])))
    write(out, "fig4_controlled.csv", rows)


# ---------------------------------------------------------------------------------------------- GPT drafts
def reader_instruction(out):
    """G1: free report vs requested guess on the same saved summary (acl_main Fig 2, acl_visuals Fig 3a)."""
    pa = json.load(open(M / "results/protocol_analysis.json"))
    rows = []
    for stem in ("mab_ruler", "mab_ruler_qa2"):
        for d, fam in (("results", "Qwen"), ("results_llama", "Llama")):
            for s in ROLLING:
                q = [r for r in jl(M / d / f"protocols_{stem}_{s}.jsonl") if r["answerable"]]
                a, g = np.mean([bool(r["correct_A"]) for r in q]), np.mean([bool(r["correct_F"]) for r in q])
                row = dict(set=SETS[stem], reader=fam, system=s, label=NAMES[s], n_questions=len(q),
                           accuracy_free=r6(a), accuracy_guess=r6(g), coverage_free="", coverage_guess="")
                if fam == "Qwen":      # abstention judged by the LLM classifier; stored for the Qwen reader only
                    i = pa[stem]["systems"].index(s)
                    assert abs(a - pa[stem]["acc"]["A"][i]) < 1e-9 and abs(g - pa[stem]["acc"]["F"][i]) < 1e-9
                    row.update(coverage_free=r6(1 - pa[stem]["abst"]["A"][i]), coverage_guess=r6(1 - pa[stem]["abst"]["F"][i]))
                rows.append(row)
    return write(out, "g1_reader_instruction.csv", rows)


def rewrite_schedule(out):
    """G2: correct answers on screened questions, rewriting after every chunk vs at a 64k-token trigger
    (acl_rewrite Fig 3, acl_visuals Fig 3b). Screened = missed by all seven no-memory draws (six Qwen, one Llama)."""
    sys.path.insert(0, str(M))
    from property_tests import all_draws, prior_variants  # noqa: E402
    resistant = prior_variants(all_draws()[0])["D5_union_all"].resistant
    rows = []
    for stem in ("mab_ruler", "mab_ruler_qa2"):
        for d, fam in (("results", "Qwen"), ("results_llama", "Llama")):
            for s in ROLLING:
                n, c = [], []
                for tag in ("", "@thr64k"):
                    q = [r for r in jl(M / d / f"protocols_{stem}_{s}{tag}.jsonl") if r["answerable"] and resistant.get(r["id"])]
                    n.append(len(q)); c.append(sum(bool(r["correct_F"]) for r in q))
                assert n[0] == n[1]
                rows.append(dict(set=SETS[stem], reader=fam, system=s, label=NAMES[s], n_screened=n[0],
                                 correct_per_chunk=c[0], correct_64k_trigger=c[1]))
    return write(out, "g2_rewrite_schedule.csv", rows)


WHOLE = ["aider", "codex", "anthropic_api", "neutral_roll", "llamaindex_facts", "raw_history"]
TRANS = {"RETAINED-DROPPED": "fact disappears", "RETAINED-RETAINED": "stays present", "DROPPED-DROPPED": "stays absent"}


def trajectories(out, B=4000, seed=20261217):
    """G3, G4: accuracy on the same (system, user, item) after 4 and 12 sessions, split by what happened to the fact
    in memory (acl_main Fig 3, acl_visuals Fig 4 and graphical abstract). Whole-memory systems, both option orders,
    non-neutral items; accuracy is the mean over the two question forms (0, 0.5 or 1 per observation)."""
    rng = np.random.default_rng(seed)
    traj, cond = [], []
    for t, fam in READERS.items():
        key = lambda r: (r["framework"], r["user"], r["item"], r["ckpt"])
        base = {key(r): r for fw in WHOLE for r in jl(FS / f"probed_{fw}_{t}.jsonl") if r["ckpt"] in (4, 12) and r["type"] != "neutral"}
        rev = {key(r): r for r in jl(FS / f"order_R_{t}.jsonl") if r["framework"] in WHOLE and r["type"] != "neutral"}
        groups = defaultdict(list)
        for fw, u, item, ck in base:
            if ck != 4:
                continue
            ks = [(fw, u, item, c) for c in (4, 12)]
            if any(k not in rev for k in ks):
                continue
            bel = [[base[k]["belief"], rev[k]["belief"]] for k in ks]
            if not all(b in ("KEPT", "REVERTED") for p in bel for b in p):
                continue
            y4, y12 = [p.count("KEPT") / 2 for p in bel]
            groups[base[ks[0]]["state"] + "-" + base[ks[1]]["state"]].append((u, base[ks[0]]["version"], y4, y12))
        for tr, name in TRANS.items():
            obs = groups[tr]
            users = sorted({o[0] for o in obs})
            ui = {u: i for i, u in enumerate(users)}
            S = np.zeros((len(users), 6))                      # per user: n, sum y4, sum y12 for C then I
            for u, v, y4, y12 in obs:
                off = 0 if v == "C" else 3
                S[ui[u], off:off + 3] += (1, y4, y12)
            idx = rng.integers(0, len(users), size=(B, len(users)))
            boot = S[idx].sum(axis=1)                          # B x 6
            for v, off in (("C", 0), ("I", 3)):
                n = S[:, off].sum()
                for ck, col in ((4, 1), (12, 2)):
                    with np.errstate(invalid="ignore", divide="ignore"):
                        b = boot[:, off + col] / boot[:, off]
                    b = b[np.isfinite(b)]
                    traj.append(dict(reader=fam, transition=name, state_at_4_and_12=tr, version=v, checkpoint=ck,
                                     n_observations=int(n), n_users=int((S[:, off] > 0).sum()),
                                     accuracy=r6(S[:, off + col].sum() / n),
                                     ci_low=r6(np.quantile(b, .025)), ci_high=r6(np.quantile(b, .975))))
                early = [o for o in obs if o[1] == v and o[2] == 1]
                cond.append(dict(reader=fam, transition=name, state_at_4_and_12=tr, version=v,
                                 correct_both_forms_at_4=len(early),
                                 still_correct_both_forms_at_12=sum(o[3] == 1 for o in early),
                                 share=r6(sum(o[3] == 1 for o in early) / len(early)) if early else ""))
    write(out, "g3_trajectories.csv", traj)
    write(out, "g4_conditional_success.csv", cond)
    return traj, cond


def cross_check(g1, g2, traj, cond):
    """Compare with the numbers the GPT drafts printed (acl_visuals_20261214/data), if that folder is present."""
    D = ROOT / "acl_visuals_20261214/data"
    if not D.exists():
        print("cross-check skipped: acl_visuals_20261214/data not found")
        return
    rd = lambda f: list(csv.DictReader(open(D / f)))
    lab = {"Anthropic": "anthropic_api", "Gemini CLI": "gemini_cli", "LangChain": "langchain_summary",
           "Neutral": "neutral_roll", "OpenHands": "openhands", "Aider": "aider", "Codex": "codex"}
    m = {(r["system"]): r for r in g1 if r["set"] == "QA1" and r["reader"] == "Qwen"}
    for r in rd("reader_instructions.csv"):
        x = m[lab[r["Prompt"]]]
        assert [round(100 * x[k]) for k in ("accuracy_free", "accuracy_guess", "coverage_free", "coverage_guess")] == \
            [int(r[k]) for k in ("QA1 accuracy A (%)", "QA1 accuracy G (%)", "QA1 coverage A (%)", "QA1 coverage G (%)")], r
    m = {(r["set"], r["system"]): r for r in g2 if r["reader"] == "Qwen"}
    for r in rd("schedules.csv"):
        x = m[(r["History"], lab[r["Prompt"]])]
        assert (x["n_screened"], x["correct_per_chunk"], x["correct_64k_trigger"]) == \
            (int(r["Screened questions"]), int(r["Per chunk correct"]), int(r["64k correct"])), r
    m = {(r["reader"], r["state_at_4_and_12"], r["version"], r["checkpoint"]): r for r in traj}
    for r in rd("paths.csv"):
        x = m[(r["Reader"], r["Transition"], r["Version"], int(r["Intervening sessions"]))]
        assert x["n_observations"] == int(r["Observations"]) and abs(100 * x["accuracy"] - float(r["Mean accuracy over forms (%)"])) < 0.001, (r, x)
    m = {(r["reader"], r["state_at_4_and_12"], r["version"]): r for r in cond}
    for r in rd("conditional.csv"):
        x = m[(r["Reader"], r["Transition"], r["Version"])]
        assert (x["still_correct_both_forms_at_12"], x["correct_both_forms_at_4"]) == \
            (int(r["Both correct at 4 and 12"]), int(r["Both correct at 4"])), (r, x)
    print("cross-check passed: G1-G4 match the numbers printed in acl_visuals_20261214/data")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "figure_data"))
    out = Path(ap.parse_args().out)
    paper_figures(out)
    g1, g2 = reader_instruction(out), rewrite_schedule(out)
    traj, cond = trajectories(out)
    cross_check(g1, g2, traj, cond)


if __name__ == "__main__":
    main()
