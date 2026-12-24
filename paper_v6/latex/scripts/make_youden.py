"""Youden's J on LoCoMo's unanswerable questions, for both readers: macros for the abstention section and the appendix table.
No number is typed by hand; the assertions check the ranks and signs that the text states in words.

Sources (read-only, project root):
  method/results/protocols_locomo_<system>.jsonl, abstention_llm.jsonl, abstention_validation.json        Qwen reader
  method/results_llama/protocols_locomo_<system>.jsonl, abstention_validation.json                        Llama reader
  benchmark_audit/results/closed_book_{qwen3-235b-a22b-2507,llama3-3-70b-instruct}.jsonl (forced draws),
  method/results/prior_draws_qwen3-235b-a22b-2507.jsonl                          the seven no-context attempts (unguessable set)
  method/results/protocol_analysis.json                                          check of the Qwen values
Accuracy on unanswerable questions, r_u, r_a and J use free report (correct_A); CPA uses forced report (correct_F).
Abstention labels follow abstention_validation.json: gpt-oss-120b for Qwen, the abstention regex for Llama.

Writes into the Overleaf repo (default ../../../paper_overleaf):
  generated/results_youden.tex (macros), generated/app_tab_unanswerable.tex (table body)
usage: python3 paper_v6/latex/scripts/make_youden.py [--out paper_overleaf]
"""
import argparse, json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
NAMES = {"raw_rag": "Raw retrieval", "mem0": "Mem0 (append-only)", "mem0_v1": "Mem0 (update)", "langmem": "LangMem",
         "llamaindex_facts_default": "LlamaIndex", "gemini_cli": "Gemini CLI", "neutral_roll": "Neutral rewrite",
         "openhands": "OpenHands", "langchain_summary": "LangChain", "aider": "Aider", "anthropic_api": "Anthropic API",
         "codex": "Codex CLI"}
S = list(NAMES)
READERS = {"Qwen": ROOT / "method/results", "Llama": ROOT / "method/results_llama"}
B = 5000


def rows_of(path):
    with open(path) as f:
        return [json.loads(l) for l in f]


def unguessable():
    """LoCoMo answerable questions that all seven no-context attempts (six Qwen, one Llama) get wrong."""
    hit, n = {}, {}
    draws = [r for m in ("qwen3-235b-a22b-2507", "llama3-3-70b-instruct")
             for r in rows_of(ROOT / f"benchmark_audit/results/closed_book_{m}.jsonl") if r["proto"] == "forced" and not r["abstention"]]
    draws += rows_of(ROOT / "method/results/prior_draws_qwen3-235b-a22b-2507.jsonl")
    for r in draws:
        if r["bench"] == "LoCoMo":
            hit[r["id"]] = hit.get(r["id"], False) or bool(r["correct"]); n[r["id"]] = n.get(r["id"], 0) + 1
    assert set(n.values()) == {7}, set(n.values())
    return {i for i, h in hit.items() if not h}


def midrank(v):
    return [sum(x < y for x in v) + (sum(x == y for x in v) + 1) / 2 for y in v]


def spearman(a, b):
    return float(np.corrcoef(midrank(list(a)), midrank(list(b)))[0, 1])


def place(v, s):
    """1 = highest value among the systems."""
    return int(1 + sum(v > v[S.index(s)]))


def score(d, unguess):
    lab = {}
    if json.load(open(d / "abstention_validation.json"))["decision"] == "llm":
        for r in rows_of(d / "abstention_llm.jsonl"):
            if r["bench"] == "locomo" and r["proto"] == "A" and r["abst_llm"] is not None:
                lab[r["system"], r["id"]] = r["abst_llm"]
    rows = {s: {r["id"]: r for r in rows_of(d / f"protocols_locomo_{s}.jsonl")} for s in S}
    ids = sorted(rows["aider"]); assert all(sorted(rows[s]) == ids for s in S)
    u = [i for i in ids if not rows["aider"][i]["answerable"]]; a = [i for i in ids if rows["aider"][i]["answerable"]]
    ug = [i for i in a if i in unguess]
    abst = lambda s, i: float(lab.get((s, i), rows[s][i]["abst_A_regex"]))
    U = np.array([[abst(s, i) for i in u] for s in S]); A = np.array([[abst(s, i) for i in a] for s in S])
    mean = lambda k, q: np.array([np.mean([bool(rows[s][i][k]) for i in q]) for s in S])
    t = dict(n=(len(u), len(a), len(ug)), acc=mean("correct_A", u), cpa=mean("correct_F", ug), ru=U.mean(1), ra=A.mean(1))
    t["J"] = t["ru"] - t["ra"]
    # interval of J(raw retrieval) - J(Aider): conversations resampled, both question sets of a conversation together
    cu, ca = (np.array([i.split("q")[0] for i in q]) for q in (u, a)); cl = sorted(set(ca)); assert set(cu) <= set(cl)
    iu, ia = ({c: np.where(x == c)[0] for c in cl} for x in (cu, ca))
    rng = np.random.default_rng(0); k, m = S.index("raw_rag"), S.index("aider"); b = []
    for _ in range(B):
        p = rng.choice(cl, len(cl)); x = np.concatenate([iu[c] for c in p]); y = np.concatenate([ia[c] for c in p])
        j = U[:, x].mean(1) - A[:, y].mean(1); b.append(j[k] - j[m])
    t["gap"], t["ci"] = t["J"][k] - t["J"][m], np.quantile(b, [.025, .975])
    t["rho_acc"], t["rho_J"] = spearman(t["acc"], t["cpa"]), spearman(t["J"], t["cpa"])
    return t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(ROOT / "paper_overleaf"))
    gen = Path(ap.parse_args().out) / "generated"
    ug = unguessable()
    T = {k: score(d, ug) for k, d in READERS.items()}
    Q, L = T["Qwen"], T["Llama"]

    # the Qwen values are those of the committed analysis
    pa = json.load(open(ROOT / "method/results/protocol_analysis.json")); h7 = pa["H7"]; ls = pa["locomo"]["systems"]
    for j, s in enumerate(ls):
        i = S.index(s)
        for mine, ref in ((Q["acc"], h7["raw"]), (Q["ru"], h7["CA"]), (Q["ra"], h7["FA"]), (Q["J"], h7["J"]), (Q["cpa"], pa["locomo"]["cpr"]["F"])):
            assert abs(mine[i] - ref[j]) < 1e-9, (s, mine[i], ref[j])
    # statements made in words
    assert (place(Q["acc"], "aider"), place(Q["J"], "aider")) == (1, 10) and len(S) == 12
    assert (place(Q["acc"], "raw_rag"), place(Q["J"], "raw_rag"), place(Q["cpa"], "raw_rag")) == (11, 1, 1)
    for t in T.values():
        assert t["n"] == (446, 1540, 1091), t["n"]
        assert place(t["cpa"], "mem0_v1") == 5 and place(t["J"], "mem0_v1") == 12
        assert t["rho_acc"] < 0 < t["rho_J"] and t["ci"][0] > 0

    pct = lambda x: f"{100 * x:.0f}\\%"
    sgn = lambda x: f"\\mbox{{${'-' if x < 0 else '+'}${abs(x):.2f}}}"
    ai, rr = S.index("aider"), S.index("raw_rag")
    M = {"yAiderAcc": pct(Q["acc"][ai]), "yAiderRa": pct(Q["ra"][ai]), "yAiderJ": f"{Q['J'][ai]:.2f}", "yRagJ": f"{Q['J'][rr]:.2f}",
         "yRhoAccLlama": sgn(L["rho_acc"]), "yRhoJLlama": sgn(L["rho_J"])}
    for k, t in T.items():
        M.update({f"yGap{k}": f"{t['gap']:.2f}", f"yGap{k}Lo": f"{t['ci'][0]:.2f}", f"yGap{k}Hi": f"{t['ci'][1]:.2f}"})
    head = "% Generated by paper_v6/latex/scripts/make_youden.py (project repo) from committed result files. Do not edit.\n"
    (gen / "results_youden.tex").write_text(head + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))

    cells = lambda t, i: " & ".join([f"{100 * t[k][i]:.0f}" for k in ("cpa", "acc", "ru", "ra")] + [f"{t['J'][i]:.2f}"])
    body = "".join(f"{NAMES[S[i]]} & {cells(Q, i)} & {cells(L, i)}\\\\\n" for i in np.argsort(-Q["cpa"], kind="stable"))
    (gen / "app_tab_unanswerable.tex").write_text(
        head + "\\begin{tabular}{@{}lrrrrr@{\\hskip 16pt}rrrrr@{}}\n\\toprule\n"
        " & \\multicolumn{5}{c@{\\hskip 16pt}}{Qwen} & \\multicolumn{5}{c@{}}{Llama}\\\\\n\\cmidrule(r{16pt}){2-6}\\cmidrule{7-11}\n"
        "System" + " & \\cpa{} & Accuracy & $r_{\\mathrm{u}}$ & $r_{\\mathrm{a}}$ & $J$" * 2 + "\\\\\n\\midrule\n" + body + "\\bottomrule\n\\end{tabular}\n")
    print(M)


if __name__ == "__main__":
    main()
