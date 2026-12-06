"""Track 0.1 (TRACK0_ZERO_COST_RUNBOOK.md): abstention transition decomposition. No model calls.

Every answerable item, under each protocol, is classified as
  C = judged correct;  X = judged an abstention and not correct;  W = otherwise (answered, but wrong).
Abstention = protocol_analysis.abstention_lookup() (the LLM classifier when the validation selected it, regex fallback);
strata = property_tests.prior_variants(...)["D5_union_all"]; systems and items exactly as protocol_analysis.analyse
(main sets; the @thr64k and full_history configurations are reported in a separate block).

1. Per benchmark x system: 3x3 transition counts pi_A -> pi_F, for the prior-answerable and prior-resistant strata.
2. acc_F - acc_A = (X->C) + (W->C) - (C->X) - (C->W), each divided by the number of items.
3. Between-system apportionment. acc_A = (1 - abst_A) * acc_commit_A, acc_commit_A = correct / answered. Within the
   low-CPA group (CPA_F <= 0.05, as in paper §3.2; if fewer than 4 systems qualify on a benchmark, the 5 systems with
   the lowest CPA_F, flagged) and over all systems:
     var(log acc_A) = var(log(1 - abst_A)) + var(log acc_commit_A) + 2 cov
   share of abstention = (var(log(1 - abst_A)) + cov) / var(log acc_A)   (the commitment share is 1 minus it).
   CIs: pcme.bootstrap_weights(n, B=2000, seed 0), paired over items -- the resampling protocol_analysis.analyse uses
   (it passes no clusters). LoCoMo also gets an episode-cluster bootstrap as a sensitivity check (RULER-QA1/QA2 are a
   single document each, so no cluster bootstrap exists there).
Reproduction check: acc_A, acc_F and abst_A recomputed from the transition counts equal <res>/protocol_analysis.json
(|diff| < 0.001). An item that is judged correct and also classified as an abstention counts as C; such items are counted
separately so that abst_A can be recomputed exactly.

usage: python abstention_transitions.py [--res method/results] [--out <prefix>]   (default prefix <res>/abstention_transitions)
Track 2 reuses it with --res method/results_llama.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import pcme
import protocol_analysis as PA
from property_tests import all_draws, prior_variants, q

B = 2000
LOW_CPA = 0.05
LINES = []
CLS = ("C", "X", "W")


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s); LINES.append(s)


def outcomes(bench, rows, systems, ids, abst_map):
    """Y[p], AB[p] (S x n) and class labels K[p] (S x n, values in CLS) for p in A, F."""
    def ab(s, i, p):
        if abst_map is None:
            return float(bool(rows[s][i].get(f"abst_{p}_regex")))
        v = abst_map.get((bench, s, i, p))
        return float(bool(v)) if v is not None else float(bool(rows[s][i].get(f"abst_{p}_regex")))
    Y = {p: np.array([[float(bool(rows[s][i].get(f"correct_{p}"))) for i in ids] for s in systems]) for p in ("A", "F")}
    AB = {p: np.array([[ab(s, i, p) for i in ids] for s in systems]) for p in ("A", "F")}
    K = {p: np.where(Y[p] == 1, "C", np.where(AB[p] == 1, "X", "W")) for p in ("A", "F")}
    return Y, AB, K


def transitions(KA, KF, mask):
    return {a: {b: int(((KA == a) & (KF == b) & mask).sum()) for b in CLS} for a in CLS}


def decomposition(KA, KF, n):
    t = lambda a, b: float(((KA == a) & (KF == b)).sum()) / n
    d = dict(XC=t("X", "C"), WC=t("W", "C"), CX=t("C", "X"), CW=t("C", "W"))
    d["total"] = d["XC"] + d["WC"] - d["CX"] - d["CW"]
    return d


def apportion(abst, acc):
    """Arrays over systems -> (share of abstention, components) or None when a log is undefined."""
    if np.any(acc <= 0) or np.any(abst >= 1):
        return None
    la = np.log(1 - abst); lc = np.log(acc / (1 - abst)); lt = np.log(acc)
    va, vc, vt = la.var(), lc.var(), lt.var()
    cov = float(np.mean((la - la.mean()) * (lc - lc.mean())))
    if vt <= 0:
        return None
    return dict(share_abst=float((va + cov) / vt), var_log_acc=float(vt), var_log_1m_abst=float(va), var_log_commit=float(vc), cov=cov)


def boot_share(Ya, ABa, W):
    out = []
    for b in range(W.shape[0]):
        w = W[b]
        acc = (Ya * w).sum(1) / w.sum(); abst = (ABa * w).sum(1) / w.sum()
        r = apportion(abst, acc)
        out.append(np.nan if r is None else r["share_abst"])
    return np.array(out)


def group_report(label, members, systems, Y, AB, W, Wc):
    idx = [systems.index(s) for s in members]
    Ya, ABa = Y["A"][idx], AB["A"][idx]
    accA, abstA = Ya.mean(1), ABa.mean(1)
    r = apportion(abstA, accA)
    if r is None:
        bad = [members[k] for k in range(len(idx)) if accA[k] <= 0 or abstA[k] >= 1]
        say(f"  {label}: {len(members)} systems; log decomposition undefined (acc_A = 0 or abst_A = 1 for {bad})")
        return dict(systems=members, undefined_for=bad)
    bs = boot_share(Ya, ABa, W)
    r.update(systems=members, ci=(q(bs, .025), q(bs, .975)), n_boot_undefined=int(np.isnan(bs).sum()))
    s = (f"  {label}: {len(members)} systems  share(abstention + cov/2) = {r['share_abst']:.3f} [{r['ci'][0]:.3f}, {r['ci'][1]:.3f}]"
         f"  var(log acc_A) {r['var_log_acc']:.4f} = var(log(1-abst_A)) {r['var_log_1m_abst']:.4f} + var(log acc_commit) {r['var_log_commit']:.4f}"
         f" + 2*cov {2*r['cov']:+.4f}")
    if Wc is not None:
        bc = boot_share(Ya, ABa, Wc)
        r["ci_cluster"] = (q(bc, .025), q(bc, .975))
        s += f"  [episode-cluster bootstrap CI {r['ci_cluster'][0]:.3f}, {r['ci_cluster'][1]:.3f}]"
    say(s)
    return r


def analyse_bench(bench, label, rows, strata, abst_map, ref=None, apportionment=True):
    say(f"\n################ {label} ################")
    systems = sorted(rows)
    ids = sorted(set.intersection(*[{i for i, r in rows[s].items() if r["answerable"]} for s in systems]) & set(strata.resistant))
    S, n = len(systems), len(ids)
    R = np.array([strata.resistant[i] for i in ids])
    Y, AB, K = outcomes(bench, rows, systems, ids, abst_map)
    say(f"systems {S}  answerable items {n}  prior-resistant {int(R.sum())}  prior-answerable {int((~R).sum())}")
    out = dict(systems=systems, n=n, n_res=int(R.sum()), per_system={})
    say(f"{'system':26s} {'acc_A':>6s} {'acc_F':>6s} {'abst_A':>6s} {'d_acc':>7s} = {'X->C':>6s} + {'W->C':>6s} - {'C->X':>6s} - {'C->W':>6s}"
        f"   transitions A->F (rows A: C X W; cols F: C X W), answerable | resistant")
    max_diff = 0.0
    for k, s in enumerate(systems):
        tr_ans = transitions(K["A"][k], K["F"][k], ~R); tr_res = transitions(K["A"][k], K["F"][k], R)
        tot = {a: {b: tr_ans[a][b] + tr_res[a][b] for b in CLS} for a in CLS}
        n_abst_correct_A = int(((K["A"][k] == "C") & (AB["A"][k] == 1)).sum())
        accA = sum(tot["C"].values()) / n; accF = sum(tot[a]["C"] for a in CLS) / n
        abstA = (sum(tot["X"].values()) + n_abst_correct_A) / n
        dec = decomposition(K["A"][k], K["F"][k], n)
        o = dict(transitions_answerable=tr_ans, transitions_resistant=tr_res, n_abst_and_correct_A=n_abst_correct_A,
                 acc_A=accA, acc_F=accF, abst_A=abstA, cpa_F=float(Y["F"][k][R].mean()), decomposition=dec,
                 decomposition_resistant=decomposition(K["A"][k][R], K["F"][k][R], int(R.sum())),
                 decomposition_answerable=decomposition(K["A"][k][~R], K["F"][k][~R], int((~R).sum())))
        if ref is not None and s in ref["systems"]:
            j = ref["systems"].index(s)
            diffs = dict(acc_A=accA - ref["acc"]["A"][j], acc_F=accF - ref["acc"]["F"][j], abst_A=abstA - ref["abst"]["A"][j])
            o["repro_diff"] = diffs
            max_diff = max(max_diff, *map(abs, diffs.values()))
        out["per_system"][s] = o
        fmt = lambda t: " ".join(f"{t[a][b]:4d}" for a in CLS for b in CLS)
        say(f"{s:26s} {accA:6.3f} {accF:6.3f} {abstA:6.3f} {dec['total']:+7.3f} = {dec['XC']:6.3f} + {dec['WC']:6.3f} - {dec['CX']:6.3f} - {dec['CW']:6.3f}"
            f"   {fmt(tr_ans)} | {fmt(tr_res)}" + (f"   (abstained but correct under pi_A: {n_abst_correct_A})" if n_abst_correct_A else ""))
    if ref is not None:
        out["repro_max_abs_diff"] = max_diff
        say(f"reproduction check vs protocol_analysis.json: max |diff| over acc_A, acc_F, abst_A = {max_diff:.6f} -> {'PASS' if max_diff < 0.001 else 'FAIL'}")
    if not apportionment:
        return out
    W = pcme.bootstrap_weights(n, B)
    clusters = np.array([str(rows[systems[0]][i].get("cluster")) for i in ids])
    Wc = pcme.bootstrap_weights(n, B, clusters=clusters) if len(set(clusters)) > 1 else None
    cpaF = np.array([out["per_system"][s]["cpa_F"] for s in systems])
    low = [s for s in systems if out["per_system"][s]["cpa_F"] <= LOW_CPA]
    fallback = len(low) < 4
    if fallback:
        low = [systems[k] for k in np.argsort(cpaF, kind="stable")[:5]]
    say(f"apportionment of between-system differences in log acc_A (B = {B}, paired item bootstrap as in protocol_analysis"
        + ("; LoCoMo also episode-cluster bootstrap" if Wc is not None else "") + "):")
    say(f"  low-CPA group ({'FALLBACK: fewer than 4 systems with CPA_F <= 0.05, using the 5 lowest' if fallback else 'CPA_F <= 0.05'}): {low}")
    out["low_cpa_fallback"] = fallback
    out["low_cpa"] = group_report("low-CPA group", low, systems, Y, AB, W, Wc)
    out["all_systems"] = group_report("all systems", systems, systems, Y, AB, W, Wc)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default=str(HERE / "results"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    res = Path(a.res).resolve()
    PA.RES = res                                    # protocol files and abstention classifier of this reader
    out_prefix = Path(a.out) if a.out else res / "abstention_transitions"
    draws, _ = all_draws()
    strata = prior_variants(draws)["D5_union_all"]
    v, abst_map = PA.abstention_lookup()
    say(f"results dir {res}")
    say(f"abstention classifier: validation n={v['n']} kappa={v['kappa']:.3f} -> using {v['decision']}; strata D5_union_all")
    ref_path = res / "protocol_analysis.json"
    ref = json.load(open(ref_path)) if ref_path.exists() else None
    if ref is None:
        say(f"(no {ref_path.name} in the results dir: reproduction check skipped)")
    J = dict(results_dir=str(res), abstention_decision=v["decision"], strata="D5_union_all", B=B, main={}, robustness={})
    for bench, label in (("locomo", "LoCoMo categories 1-4"), ("mab_ruler", "MemoryAgentBench RULER-QA1"),
                         ("mab_ruler_qa2", "MemoryAgentBench RULER-QA2")):
        rows = PA.load_protocols(bench)
        if not rows:
            say(f"(no protocol files for {bench})"); continue
        J["main"][bench] = analyse_bench(bench, label, rows, strata, abst_map, ref.get(bench) if ref else None)
    say("\n======== separate block: robustness configurations (@thr64k, full_history); not part of the main sets ========")
    for bench, label in (("locomo", "LoCoMo categories 1-4, full_history"), ("mab_ruler", "RULER-QA1, @thr64k"),
                         ("mab_ruler_qa2", "RULER-QA2, @thr64k")):
        rows = PA.load_protocols(bench, robustness=True)
        if not rows:
            say(f"(no robustness protocol files for {bench})"); continue
        J["robustness"][bench] = analyse_bench(bench, label, rows, strata, abst_map, None, apportionment=len(rows) >= 3)
    if ref is not None:
        m = max(J["main"][b]["repro_max_abs_diff"] for b in J["main"])
        J["repro_max_abs_diff"] = m
        J["repro_pass"] = bool(m < 0.001)
        say(f"\nREPRODUCTION CHECK (all main benchmarks): max |diff| = {m:.6f} -> {'PASS' if m < 0.001 else 'FAIL'}")
    Path(str(out_prefix) + ".txt").write_text("\n".join(LINES) + "\n")
    Path(str(out_prefix) + ".json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print(f"wrote {out_prefix}.txt/.json")


if __name__ == "__main__":
    main()
