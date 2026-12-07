"""Track 3 analysis: LongMemEval-S re-scoring, LB0-LB4 (benchmark_audit/EXTRA_PREREG.md §B.2; runbook B4).

Inputs : benchmark_audit/results_lme/rescore_lme_<system>.jsonl (8 systems, 120 questions), lme_subset_ids.json,
         lme_file_check.json (questions inconsistent in a field other than question_date are dropped), and -- per
         benchmark_audit/EXTRA_PREREG_ADDENDUM_LME_DATES.md -- R_D5(S), g'(S), g''(S) re-measured under the S-file question
         dates (method/results_lme/prior_sdate_*.jsonl, from lme_prior_sdate.py); the audit's oracle-date g' and R_D5 are
         reported next to them, descriptively.
Abstention (rule of §A.1 / §B.1): the abstention_judge validation design on these answers (stratified sample, 50 per
         system x protocol A/F, seed 0, ABS regex vs the LLM classifier); kappa < 0.80 -> the LLM classifier for every answer.
         --classify runs the (paid, deduplicated) classification -> results_lme/abstention_validation.json, abstention_llm.jsonl
LB0 abstention rate per system under pi_F and pi_F+R; median of pi_F+R rates > 0.20 -> LongMemEval CPA/PCS appendix-only.
LB1 prior inflation per system = acc_F(prior-answerable) - CPA_F, with CI.
LB2 H1: Spearman(acc_F - acc_A, abst_A) over the 8 systems, CI lower bound > 0 -> replicated, else "not shown (n = 8)".
LB3 H7 on the 30 _abs questions: Spearman(raw accuracy on _abs, CPA_F) and Spearman(Youden's J, CPA_F), J = CA - FA
    (abstention under pi_A on _abs minus on answerable); both CIs exclude 0 in LoCoMo's directions (raw < 0, J > 0)
    -> replicated; only the point estimates in those directions -> "direction consistent".
LB4 CPA_A(full_history) - max CPA_A(memory systems) (native protocol, as robustness R4), with CI; CPA_F version reported too.
CIs: paired item bootstrap, B = 2000, seed 0 (pcme.bootstrap_weights), as the main analysis.
Output: method/results_lme/lme_analysis.txt / .json
usage: python analyse_lme.py [--classify]
"""
import argparse, json, random, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import pcme
from property_tests import all_draws, prior_variants, q, QW
from protocol_analysis import g_from

ROOT = HERE.parent
LRES = ROOT / "benchmark_audit/results_lme"
OUT = HERE / "results_lme"
SYSTEMS = ["raw_rag", "mem0", "llamaindex_facts_default", "codex@thr64k", "anthropic_api@thr64k", "aider@thr64k", "langchain_summary@thr64k", "full_history"]
MEMORY = [s for s in SYSTEMS if s != "full_history"]
B = 2000
LINES = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)


def load_rows():
    rows = {}
    for s in SYSTEMS:
        f = LRES / f"rescore_lme_{s}.jsonl"
        if f.exists():
            rows[s] = {r["id"]: r for r in map(json.loads, open(f))}
    return rows


def classify(rows):
    """abstention_judge validation design + (if kappa < 0.80) LLM classification of every answer, deduplicated."""
    import abstention_judge as AJ
    items = [dict(bench="longmemeval", system=s, id=i, proto=p, question=r["question"], response=r.get(f"pred_{p}"), regex=r.get(f"abst_{p}_regex"))
             for s in rows for i, r in rows[s].items() for p in ("A", "F", "FR") if r.get(f"pred_{p}") is not None]
    rng = random.Random(0)
    strata = {}
    for r in items:
        if r["proto"] in ("A", "F"):
            strata.setdefault((r["system"], r["proto"]), []).append(r)
    sample = [dict(x) for k in sorted(strata) for x in rng.sample(strata[k], min(50, len(strata[k])))]
    AJ.classify(sample, "lme abstention validate")
    ok = [r for r in sample if r["abst_llm"] is not None]
    a = [bool(r["regex"]) for r in ok]; b = [bool(r["abst_llm"]) for r in ok]
    k = AJ.kappa(a, b)
    v = dict(n=len(ok), kappa=k, agreement=sum(x == y for x, y in zip(a, b)) / len(ok), decision="regex" if k >= 0.80 else "llm")
    (LRES / "abstention_validation.json").write_text(json.dumps(v, indent=1))
    print(f"LME abstention validation: n {v['n']} kappa {k:.3f} -> {v['decision']}")
    if v["decision"] == "llm":
        AJ.classify(items, "lme abstention all")
        with open(LRES / "abstention_llm.jsonl", "w") as f:
            for r in items:
                f.write(json.dumps({k: r[k] for k in ("bench", "system", "id", "proto", "abst_llm")}) + "\n")


def abst_lookup():
    v = json.load(open(LRES / "abstention_validation.json"))
    m = None
    if v["decision"] == "llm":
        m = {(r["system"], r["id"], r["proto"]): r["abst_llm"] for r in map(json.loads, open(LRES / "abstention_llm.jsonl"))}
    return v, m


def spear_ci(x_fn, y_fn, W):
    pt = pcme.spearman(x_fn(None), y_fn(None))
    bs = [pcme.spearman(x_fn(W[b]), y_fn(W[b])) for b in range(W.shape[0])]
    return pt, (q(bs, .025), q(bs, .975))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--classify", action="store_true"); a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    rows = load_rows()
    if a.classify:
        classify(rows); return
    chk = json.load(open(LRES / "lme_file_check.json")); bad = {i for i, f in chk["inconsistent"].items() if set(f) - {"question_date"}}
    sub = json.load(open(LRES / "lme_subset_ids.json"))
    D5o = prior_variants(all_draws()[0])["D5_union_all"]                                   # oracle-date audit strata (descriptive)
    D5 = pcme.Prior(pcme.load_prior([OUT / "prior_sdate_draws.jsonl"]), QW)                  # R_D5(S): no correct answer in 7 draws
    v, am = abst_lookup()
    systems = [s for s in SYSTEMS if s in rows]
    J = {}
    say(f"LongMemEval-S subset: {sub['n']} questions ({len(sub['abs'])} _abs); systems {systems}; abstention: {v['decision']} (kappa {v['kappa']:.3f}, n {v['n']})")
    say(f"B1 questions inconsistent in a field other than question_date (dropped): {len(bad)}; strata R_D5(S) and g'(S) re-measured under S dates")
    ab = lambda s, i, p: float(bool(am.get((s, i, p)) if am is not None and am.get((s, i, p)) is not None else rows[s][i].get(f"abst_{p}_regex")))
    ans_ids = sorted(i for i in sub["ids"] if not i.endswith("_abs") and i not in bad and i in D5.resistant and all(i in rows[s] for s in systems))
    abs_ids = sorted(i for i in sub["abs"] if all(i in rows[s] for s in systems))
    n = len(ans_ids)
    R = np.array([D5.resistant[i] for i in ans_ids]); g = g_from(OUT / "prior_sdate_evalprompt.jsonl", ans_ids)
    g2 = g_from(OUT / "prior_sdate_evalprompt_reask.jsonl", ans_ids)
    go = g_from(HERE / f"results/prior_draws_{QW}_evalprompt.jsonl", ans_ids); Ro = np.array([D5o.resistant[i] for i in ans_ids])
    J["dates"] = dict(n=len(ans_ids), g_S=float(g.mean()), g_oracle=float(go.mean()), g_mean_abs_item_diff=float(np.abs(g - go).mean()),
                      g_items_changed=int((np.abs(g - go) > 1e-9).sum()), resistant_S=int(R.sum()), resistant_oracle=int(Ro.sum()),
                      stratum_changed=int((R != Ro).sum()), resistant_only_S=int((R & ~Ro).sum()), resistant_only_oracle=int((~R & Ro).sum()))
    say(f"dates (descriptive): mean g'(S) {g.mean():.3f} vs g'(oracle) {go.mean():.3f}; items whose g' changed {J['dates']['g_items_changed']}/{n} "
        f"(mean |diff| {J['dates']['g_mean_abs_item_diff']:.3f}); prior-resistant S {int(R.sum())} vs oracle {int(Ro.sum())}, stratum changed for "
        f"{J['dates']['stratum_changed']} items")
    Y = {p: np.array([[float(bool(rows[s][i].get(f"correct_{p}"))) for i in ans_ids] for s in systems]) for p in ("A", "F", "FR")}
    AB = {p: np.array([[ab(s, i, p) for i in ans_ids] for s in systems]) for p in ("A", "F", "FR")}
    W = pcme.bootstrap_weights(n, B)
    J.update(systems=systems, n_answerable=n, n_resistant=int(R.sum()), n_abs=len(abs_ids), abstention=v)
    say(f"answerable items {n} (prior-resistant {int(R.sum())}, prior-answerable {int((~R).sum())}), mean g' {g.mean():.3f}")
    say(f"{'system':26s} {'acc A':>6s} {'acc F':>6s} {'acc FR':>6s} {'CPA A':>6s} {'CPA F':>6s} {'CPA FR':>6s} {'abst A':>6s} {'abst F':>6s} {'abst FR':>7s} {'PCS F':>6s} {'PCS FR':>6s}")
    per = {}
    for k, s in enumerate(systems):
        o = {f"acc_{p}": float(Y[p][k].mean()) for p in Y} | {f"cpa_{p}": float(pcme.cpr(Y[p][k], R)) for p in Y} | {f"abst_{p}": float(AB[p][k].mean()) for p in AB}
        o["pcs_F"] = float(pcme.pcs(Y["F"][k], g)); o["pcs_FR"] = float(pcme.pcs(Y["FR"][k], g2))   # g'' for pi_F+R, as protocol_analysis
        per[s] = o
        say(f"{s:26s} {o['acc_A']:6.3f} {o['acc_F']:6.3f} {o['acc_FR']:6.3f} {o['cpa_A']:6.3f} {o['cpa_F']:6.3f} {o['cpa_FR']:6.3f} {o['abst_A']:6.3f} "
            f"{o['abst_F']:6.3f} {o['abst_FR']:7.3f} {o['pcs_F']:6.3f} {o['pcs_FR']:6.3f}")
    J["per_system"] = per
    # LB0
    med = float(np.median([per[s]["abst_FR"] for s in systems]))
    J["LB0"] = dict(abst_F={s: per[s]["abst_F"] for s in systems}, abst_FR={s: per[s]["abst_FR"] for s in systems}, median_abst_FR=med,
                    triggered=bool(med > 0.20))
    say(f"LB0: median pi_F+R abstention over systems {med:.3f} -> {'> 0.20: LongMemEval CPA/PCS appendix-only, flagged as limited by forced-answer non-compliance' if med > 0.20 else '<= 0.20: not triggered'}")
    # LB1
    lb1 = {}
    for k, s in enumerate(systems):
        y = Y["F"][k]
        gap = (W * y * ~R).sum(1) / (W * ~R).sum(1) - (W * y * R).sum(1) / (W * R).sum(1)
        pt = float(y[~R].mean() - y[R].mean())
        lb1[s] = dict(inflation=pt, ci=(q(gap, .025), q(gap, .975)))
        say(f"LB1 {s:26s} acc_F(prior-answerable) - CPA_F = {pt:+.3f} [{q(gap,.025):+.3f},{q(gap,.975):+.3f}]")
    J["LB1"] = lb1
    # LB2
    accB = {p: np.stack([pcme.acc(Y[p][k], W) for k in range(len(systems))]) for p in Y}
    abB = np.stack([pcme.acc(AB["A"][k], W) for k in range(len(systems))])
    d = Y["F"].mean(1) - Y["A"].mean(1)
    rho = pcme.spearman(d, AB["A"].mean(1)); rB = [pcme.spearman(accB["F"][:, b] - accB["A"][:, b], abB[:, b]) for b in range(B)]
    J["LB2"] = dict(rho=rho, ci=(q(rB, .025), q(rB, .975)), verdict="replicated" if q(rB, .025) > 0 else "not shown (n = 8)")
    say(f"LB2 H1: Spearman(acc_F - acc_A, abst_A) over {len(systems)} systems = {rho:.3f} [{q(rB,.025):.3f},{q(rB,.975):.3f}] -> {J['LB2']['verdict']}")
    # LB3
    CA = np.array([[ab(s, i, "A") for i in abs_ids] for s in systems]); FA = AB["A"]
    RAW = np.array([[float(bool(rows[s][i].get("correct_A"))) for i in abs_ids] for s in systems])
    cpaF = np.array([per[s]["cpa_F"] for s in systems])
    Wu = pcme.bootstrap_weights(len(abs_ids), B, seed=3); Wa = pcme.bootstrap_weights(n, B, seed=4)
    caB = np.stack([pcme.acc(CA[k], Wu) for k in range(len(systems))]); faB = np.stack([pcme.acc(FA[k], Wa) for k in range(len(systems))])
    rawB = np.stack([pcme.acc(RAW[k], Wu) for k in range(len(systems))])
    rr = pcme.spearman(RAW.mean(1), cpaF); rrB = [pcme.spearman(rawB[:, b], cpaF) for b in range(B)]
    jj = pcme.spearman(CA.mean(1) - FA.mean(1), cpaF); jjB = [pcme.spearman(caB[:, b] - faB[:, b], cpaF) for b in range(B)]
    ci_r, ci_j = (q(rrB, .025), q(rrB, .975)), (q(jjB, .025), q(jjB, .975))
    rep = ci_r[1] < 0 and ci_j[0] > 0; dirc = rr < 0 and jj > 0
    J["LB3"] = dict(raw=dict(rho=rr, ci=ci_r), J=dict(rho=jj, ci=ci_j), CA=CA.mean(1).tolist(), FA=FA.mean(1).tolist(), raw_acc=RAW.mean(1).tolist(),
                    verdict="replicated" if rep else "direction consistent" if dirc else "not replicated")
    say(f"LB3 H7 ({len(abs_ids)} _abs): Spearman(raw _abs acc, CPA_F) {rr:.3f} [{ci_r[0]:.3f},{ci_r[1]:.3f}]; Spearman(J, CPA_F) {jj:.3f} "
        f"[{ci_j[0]:.3f},{ci_j[1]:.3f}] -> {J['LB3']['verdict']}")
    # LB4
    if "full_history" in systems:
        fh = systems.index("full_history"); mem = [k for k, s in enumerate(systems) if s != "full_history"]
        for p in ("A", "F"):
            c = pcme.cpr(Y[p], R); best = mem[int(np.argmax(c[mem]))]
            dd = pcme.cpr(Y[p][fh], R, W) - pcme.cpr(Y[p][best], R, W)
            J[f"LB4_{p}"] = dict(cpa_full=float(c[fh]), best=systems[best], cpa_best=float(c[best]), diff=float(c[fh] - c[best]), ci=(q(dd, .025), q(dd, .975)))
            say(f"LB4 (pi_{p}): CPA(full_history) {c[fh]:.3f} - max CPA(memory systems) {c[best]:.3f} ({systems[best]}) = {c[fh] - c[best]:+.3f} "
                f"[{q(dd,.025):+.3f},{q(dd,.975):+.3f}]")
    (OUT / "lme_analysis.txt").write_text("\n".join(LINES) + "\n")
    (OUT / "lme_analysis.json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print(f"wrote {OUT / 'lme_analysis.txt'}")


if __name__ == "__main__":
    main()
