"""Track 2 analysis: the second reader (benchmark_audit/EXTRA_PREREG.md §A; EXTRA_EXPERIMENTS_RUNBOOK.md A2.4 and A8).

No statistic is rewritten. The registered analysis code (protocol_analysis.analyse / h7 / g_from / abstention_lookup and
robustness_analysis.matrices, with R1-R4 computed as in robustness_analysis.main) runs on the reader's result directory by
repointing its path constants in memory (protocol_analysis.RES and .QW, robustness_analysis.RES and .QW); no source file is
changed. Bootstrap: B = 2000, seed 0, paired over items, as in the main analysis.

  --reader qwen   main results (method/results): S0 part (b) of benchmark_audit/EXTRA_PREREG_ADDENDUM_S0.md -- every key
                  number must reproduce protocol_analysis.json and robustness_analysis.json (|diff| < 0.001).
                  Output: results_llama/second_reader_qwencheck.{txt,json}
  --reader llama  method/results_llama: SR1-SR9 of EXTRA_PREREG §A.2, plus the two Track 0 analyses on the Llama results.
                  Output: results_llama/second_reader_analysis.{txt,json}
  --l0            stage 2-0: leakage threshold L0 (§A.1) = Llama's T=0 forced empty-memory accuracy on R_D5 items, per
                  benchmark, and the resulting primary stratification; reads only results_llama/refsys_empty_F.jsonl.
                  Output: results_llama/l0.json
Stratification: R_D5 (D5_union_all) unless l0.json switched a benchmark to R_llama (no correct answer in Llama's own six
closed-book draws: F0_T0 from closed_book_llama3-3-70b-instruct.jsonl + F1_T0, F2_T0, F0_T1_s1-3 from stage 2-0).
SR4 follows the registration (Spearman with CPA_F); the CPA_A version that protocol_analysis's H7 block computes is
reported next to it.
"""
import argparse, glob, json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import pcme
import protocol_analysis as PA
import robustness_analysis as RA
from property_tests import all_draws, prior_variants, q, QW, BA

LLTAG = "llama3-3-70b-instruct"
MAIN, LLAMA = HERE / "results", HERE / "results_llama"
BENCHES = [("locomo", "LoCoMo categories 1-4"), ("mab_ruler", "MemoryAgentBench RULER-QA1"), ("mab_ruler_qa2", "MemoryAgentBench RULER-QA2")]
B = 2000
LINES = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)


def point(reader):
    res, tag = (MAIN, QW) if reader == "qwen" else (LLAMA, LLTAG)
    PA.RES = res; PA.QW = tag; RA.RES = res; RA.QW = tag
    return res, tag


def d5():
    return prior_variants(all_draws()[0])["D5_union_all"]


def r_llama():
    draws = pcme.load_prior([BA / f"closed_book_{LLTAG}.jsonl", LLAMA / f"prior_draws_{LLTAG}.jsonl"])
    return pcme.Prior(draws, LLTAG)


def bench_of(r):
    if r["bench"] == "LoCoMo":
        return "locomo"
    return {"ruler_qa1": "mab_ruler", "ruler_qa2": "mab_ruler_qa2"}.get(r.get("sub"))


def l0():
    D5 = d5()
    acc = {b: [] for b, _ in BENCHES}
    for r in map(json.loads, open(LLAMA / "refsys_empty_F.jsonl")):
        b = bench_of(r)
        if b and D5.resistant.get(r["id"]) and r.get("correct") is not None:
            acc[b].append(float(bool(r["correct"])))
    out = {}
    for b, label in BENCHES:
        v = float(np.mean(acc[b])) if acc[b] else float("nan")
        out[b] = dict(n_resistant=len(acc[b]), L0=v, primary="R_llama" if v > 0.05 else "R_D5")
        say(f"L0 {label}: Llama T=0 forced empty-memory accuracy on R_D5 items = {v:.4f} (n={len(acc[b])}) -> primary stratification {out[b]['primary']}")
    (LLAMA / "l0.json").write_text(json.dumps(out, indent=1))
    return out


def strata_for(reader):
    D5 = d5()
    if reader == "qwen":
        return {b: D5 for b, _ in BENCHES}, {b: "R_D5" for b, _ in BENCHES}
    f = LLAMA / "l0.json"
    prim = {b: "R_D5" for b, _ in BENCHES}
    if f.exists():
        prim = {b: v["primary"] for b, v in json.load(open(f)).items()}
    RL = r_llama() if "R_llama" in prim.values() else None
    return {b: (RL if prim[b] == "R_llama" else D5) for b, _ in BENCHES}, prim


def oracle_map():
    return {r["id"]: float(bool(r["correct"])) for r in map(json.loads, open(PA.RES / "refsys_oracle_F.jsonl"))}


def main_analysis(strata):
    v, abst_map = PA.abstention_lookup()
    say(f"abstention classifier: validation n={v['n']} kappa={v['kappa']:.3f} -> using {v['decision']}")
    oracle = oracle_map()
    res = {}
    for bench, label in BENCHES:
        res[bench] = PA.analyse(bench, label, PA.load_protocols(bench), strata[bench], abst_map, oracle)
    # H7 exactly as protocol_analysis.main (category-5 bootstrap seeds 3 and 4), with CPA_A (code) and CPA_F (EXTRA_PREREG SR4)
    rows = PA.load_protocols("locomo")
    systems, u_ids, a_ids, CA, FA, RAW = PA.h7(rows, "LoCoMo category 5", abst_map)
    assert systems == res["locomo"]["systems"]
    ca, fa, raw = CA.mean(1), FA.mean(1), RAW.mean(1); Jd = ca - fa
    Wu = pcme.bootstrap_weights(len(u_ids), B, seed=3); Wa = pcme.bootstrap_weights(len(a_ids), B, seed=4)
    caB = np.stack([pcme.acc(CA[s], Wu) for s in range(len(systems))]); faB = np.stack([pcme.acc(FA[s], Wa) for s in range(len(systems))])
    rawB = np.stack([pcme.acc(RAW[s], Wu) for s in range(len(systems))])
    h7 = dict(CA=ca.tolist(), FA=fa.tolist(), J=Jd.tolist(), raw=raw.tolist())
    for name in ("A", "F"):
        cpr = np.array(res["locomo"]["cpr"][name])
        r1 = [pcme.spearman(caB[:, b], cpr) for b in range(B)]; r2 = [pcme.spearman(caB[:, b] - faB[:, b], cpr) for b in range(B)]
        r3 = [pcme.spearman(rawB[:, b], cpr) for b in range(B)]
        h7[name] = dict(rho_CA=pcme.spearman(ca, cpr), ci_CA=(q(r1, .025), q(r1, .975)), rho_J=pcme.spearman(Jd, cpr), ci_J=(q(r2, .025), q(r2, .975)),
                        rho_raw=pcme.spearman(raw, cpr), ci_raw=(q(r3, .025), q(r3, .975)))
        say(f"H7 (cat 5, vs CPA_{name}): Spearman(J, CPA_{name}) {h7[name]['rho_J']:.3f} [{h7[name]['ci_J'][0]:.3f},{h7[name]['ci_J'][1]:.3f}]  "
            f"Spearman(cat5 raw acc, CPA_{name}) {h7[name]['rho_raw']:.3f} [{h7[name]['ci_raw'][0]:.3f},{h7[name]['ci_raw'][1]:.3f}]  "
            f"Spearman(CA, CPA_{name}) {h7[name]['rho_CA']:.3f}")
    res["H7"] = h7
    res["robustness"] = robustness(strata, abst_map)
    return res, abst_map


def robustness(strata, abst_map):
    """R1-R4 computed as in robustness_analysis.main."""
    out = {}
    for bench in ("mab_ruler", "mab_ruler_qa2"):
        main_rows, thr_rows = PA.load_protocols(bench), PA.load_protocols(bench, robustness=True)
        pairs = [s for s in RA.COMP if s in main_rows and f"{s}@thr64k" in thr_rows]
        if not pairs:
            say(f"{bench}: no paired @thr64k runs"); continue
        rows = {**{s: main_rows[s] for s in pairs}, **{f"{s}@thr64k": thr_rows[f"{s}@thr64k"] for s in pairs}}
        systems = pairs + [f"{s}@thr64k" for s in pairs]
        ids, Y, AB, R = RA.matrices(bench, systems, rows, strata[bench], abst_map)
        W = pcme.bootstrap_weights(len(ids), B)
        k = len(pairs); r1 = {}
        for j, s in enumerate(pairs):
            c0 = pcme.cpr(Y["A"][j], R); c1 = pcme.cpr(Y["A"][k + j], R)
            d = pcme.cpr(Y["A"][k + j], R, W) - pcme.cpr(Y["A"][j], R, W)
            r1[s] = dict(cpr_chunk=float(c0), cpr_thr=float(c1), diff_ci=(q(d, .025), q(d, .975)))
        r2 = []
        r2_detail = {}
        for j, s in enumerate(pairs):
            y = Y["A"][k + j]
            if pcme.cpr(y, R) >= 0.5:
                r2_detail[s] = "CPR >= 0.5, not tested"; continue
            gap = (W * y * ~R).sum(1) / (W * ~R).sum(1) - (W * y * R).sum(1) / (W * R).sum(1)
            pt = y[~R].mean() - y[R].mean()
            r2.append(bool(q(gap, .025) > 0)); r2_detail[s] = dict(gap=float(pt), ci=(q(gap, .025), q(gap, .975)))
        accA, accF = Y["A"].mean(1), Y["F"].mean(1)
        rho = pcme.spearman(accF - accA, AB.mean(1))
        rB = [pcme.spearman(pcme.acc(Y["F"], W[b]) - pcme.acc(Y["A"], W[b]), pcme.acc(AB, W[b])) for b in range(B)]
        out[bench] = dict(R1=r1, R1_holds=all(o["cpr_thr"] - o["cpr_chunk"] >= 0 for o in r1.values()),
                          R1_count=sum(o["cpr_thr"] - o["cpr_chunk"] >= 0 for o in r1.values()), R2=r2, R2_detail=r2_detail,
                          R3=dict(rho=rho, ci=(q(rB, .025), q(rB, .975))))
        say(f"{bench}: R1 {out[bench]['R1_count']}/{len(r1)}; R2 CI excluding 0 {sum(r2)}/{len(pairs)}; R3 rho {rho:.3f} [{q(rB,.025):.3f},{q(rB,.975):.3f}]")
    main_rows, thr_rows = PA.load_protocols("locomo"), PA.load_protocols("locomo", robustness=True)
    if "full_history" in thr_rows and main_rows:
        rows = {**main_rows, "full_history": thr_rows["full_history"]}
        systems = sorted(main_rows) + ["full_history"]
        ids, Y, AB, R = RA.matrices("locomo", systems, rows, strata["locomo"], abst_map)
        W = pcme.bootstrap_weights(len(ids), B)
        cpr = pcme.cpr(Y["A"], R); fh = len(systems) - 1; best = int(np.argmax(cpr[:-1]))
        d = pcme.cpr(Y["A"][fh], R, W) - pcme.cpr(Y["A"][best], R, W)
        gF = PA.g_from(PA.RES / f"prior_draws_{PA.QW}_evalprompt.jsonl", ids)
        out["R4"] = dict(cpr_full=float(cpr[fh]), best=systems[best], cpr_best=float(cpr[best]), diff=float(cpr[fh] - cpr[best]),
                         diff_ci=(q(d, .025), q(d, .975)), pcs_F_full=float(pcme.pcs(Y["F"][fh], gF)), cpr_F_full=float(pcme.cpr(Y["F"][fh], R)))
        say(f"R4: CPA_A(full_history) {cpr[fh]:.3f} - CPA_A(best = {systems[best]}) {cpr[best]:.3f} = {cpr[fh] - cpr[best]:+.3f} [{q(d,.025):+.3f},{q(d,.975):+.3f}]")
    return out


def maxdiff(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.nanmax(np.abs(a - b))) if a.size else 0.0


def reproduce(res):
    """S0 (b): compare the Qwen run with the committed main-analysis JSONs."""
    P = json.load(open(MAIN / "protocol_analysis.json")); Rj = json.load(open(MAIN / "robustness_analysis.json"))
    diffs = {}
    for bench, _ in BENCHES:
        a, p = res[bench], P[bench]
        assert a["systems"] == p["systems"]
        for k in ("acc", "cpr", "abst"):
            for proto in ("A", "F", "FR"):
                diffs[f"{bench}.{k}.{proto}"] = maxdiff(a[k][proto], p[k][proto])
        for k in ("pcs_F", "pcs_FR"):
            diffs[f"{bench}.{k}"] = maxdiff(a[k], p[k])
        diffs[f"{bench}.H1"] = maxdiff([a["H1"]["rho"], *a["H1"]["ci"]], [p["H1"]["rho"], *p["H1"]["ci"]])
        diffs[f"{bench}.H2"] = maxdiff([a["H2"]["dtau"], *a["H2"]["ci"]], [p["H2"]["dtau"], *p["H2"]["ci"]])
    h = res["H7"]["A"]
    diffs["H7"] = maxdiff([h["rho_CA"], *h["ci_CA"], h["rho_J"], *h["ci_J"], h["rho_raw"], *h["ci_raw"]],
                          [P["H7"]["rho_CA"], *P["H7"]["ci_CA"], P["H7"]["rho_J"], *P["H7"]["ci_J"], P["H7"]["rho_raw"], *P["H7"]["ci_raw"]])
    rob = res["robustness"]
    for bench in ("mab_ruler", "mab_ruler_qa2"):
        diffs[f"{bench}.R1"] = max(maxdiff([o["cpr_chunk"], o["cpr_thr"], *o["diff_ci"]], [Rj[bench]["R1"][s]["cpr_chunk"], Rj[bench]["R1"][s]["cpr_thr"],
                                                                                   *Rj[bench]["R1"][s]["diff_ci"]]) for s, o in rob[bench]["R1"].items())
        diffs[f"{bench}.R2_equal"] = 0.0 if rob[bench]["R2"] == Rj[bench]["R2"] else 1.0
        diffs[f"{bench}.R3"] = maxdiff([rob[bench]["R3"]["rho"], *rob[bench]["R3"]["ci"]], [Rj[bench]["R3"]["rho"], *Rj[bench]["R3"]["ci"]])
    r4 = rob["R4"]
    diffs["R4"] = maxdiff([r4["cpr_full"], r4["cpr_best"], *r4["diff_ci"]], [Rj["R4"]["cpr_full"], Rj["R4"]["cpr_best"], *Rj["R4"]["diff_ci"]])
    diffs["R4_best_equal"] = 0.0 if r4["best"] == Rj["R4"]["best"] else 1.0
    m = max(diffs.values())
    say("\n################ S0 (b): reproduction of the committed main analysis ################")
    for k, v in diffs.items():
        if v >= 0.001:
            say(f"  MISMATCH {k}: {v:.6f}")
    say(f"max |diff| over {len(diffs)} checks = {m:.6f} -> {'PASS' if m < 0.001 else 'FAIL'}")
    return dict(checks=diffs, max_abs_diff=m, passed=bool(m < 0.001))


def configs(bench):
    """(main rows, robustness rows) of the current PA.RES."""
    return PA.load_protocols(bench), PA.load_protocols(bench, robustness=True)


def cross_reader(strata_l):
    """SR7 (Kendall tau_b of system-level CPA_F, Qwen vs Llama) and SR9 (PCS_F and oracle-normalised CPA_F per configuration)."""
    D5 = d5()
    data = {}
    for reader in ("qwen", "llama"):
        point(reader)
        v, am = PA.abstention_lookup()
        orc = oracle_map()
        data[reader] = dict(rows={b: {**configs(b)[0], **configs(b)[1]} for b, _ in BENCHES}, oracle=orc,
                            g={b: None for b, _ in BENCHES}, tag=PA.QW, res=PA.RES)
    sr7, sr9 = {}, {}
    for bench, label in BENCHES:
        sysq, sysl = sorted(data["qwen"]["rows"][bench]), sorted(data["llama"]["rows"][bench])
        systems = [s for s in sysq if s in sysl]
        Rq, Rl = D5, strata_l[bench]
        ids = sorted(set.intersection(*[{i for i, r in data[rd]["rows"][bench][s].items() if r["answerable"]} for rd in ("qwen", "llama") for s in systems])
                     & set(Rq.resistant) & set(Rl.resistant))
        Y = {rd: np.array([[float(bool(data[rd]["rows"][bench][s][i].get("correct_F"))) for i in ids] for s in systems]) for rd in ("qwen", "llama")}
        R = {"qwen": np.array([Rq.resistant[i] for i in ids]), "llama": np.array([Rl.resistant[i] for i in ids])}
        W = pcme.bootstrap_weights(len(ids), B)
        cq, cl = pcme.cpr(Y["qwen"], R["qwen"]), pcme.cpr(Y["llama"], R["llama"])
        tau = pcme.kendall_tau_b(cq, cl)
        tb = [pcme.kendall_tau_b(pcme.cpr(Y["qwen"], R["qwen"], W[b]), pcme.cpr(Y["llama"], R["llama"], W[b])) for b in range(B)]
        sr7[bench] = dict(n_configs=len(systems), systems=systems, n_items=len(ids), tau_b=tau, ci=(q(tb, .025), q(tb, .975)),
                          cpa_F_qwen=cq.tolist(), cpa_F_llama=cl.tolist())
        say(f"SR7 {label}: Kendall tau_b(CPA_F Qwen, CPA_F Llama) over {len(systems)} configurations = {tau:.3f} [{q(tb,.025):.3f},{q(tb,.975):.3f}] (n items {len(ids)})")
        per = {}
        for rd in ("qwen", "llama"):
            g = PA.g_from(data[rd]["res"] / f"prior_draws_{data[rd]['tag']}_evalprompt.jsonl", ids)
            o_ids = [k for k, i in enumerate(ids) if i in data[rd]["oracle"] and R[rd][k]]
            cpr_o = np.mean([data[rd]["oracle"][ids[k]] for k in o_ids]) if o_ids else float("nan")
            per[rd] = dict(pcs_F=pcme.pcs(Y[rd], g).tolist(), cpa_F=pcme.cpr(Y[rd], R[rd]).tolist(), oracle_cpr=float(cpr_o),
                           cpa_F_oracle_norm=(pcme.cpr(Y[rd], R[rd]) / cpr_o).tolist())
        dp = np.abs(np.array(per["qwen"]["pcs_F"]) - np.array(per["llama"]["pcs_F"]))
        dn = np.abs(np.array(per["qwen"]["cpa_F_oracle_norm"]) - np.array(per["llama"]["cpa_F_oracle_norm"]))
        sr9[bench] = dict(systems=systems, **{f"{rd}_{k}": v for rd in per for k, v in per[rd].items()},
                          max_abs_diff_pcs_F=float(dp.max()), max_abs_diff_oracle_norm_cpa_F=float(dn.max()),
                          argmax_pcs=systems[int(dp.argmax())], argmax_norm=systems[int(dn.argmax())])
        say(f"SR9 {label}: max |PCS_F Qwen - PCS_F Llama| = {dp.max():.3f} ({systems[int(dp.argmax())]}); max |oracle-normalised CPA_F diff| = "
            f"{dn.max():.3f} ({systems[int(dn.argmax())]}); oracle CPR_F Qwen {per['qwen']['oracle_cpr']:.3f}, Llama {per['llama']['oracle_cpr']:.3f}")
    point("llama")
    return sr7, sr9


def sr8():
    D5 = d5()
    out = {}
    for only in ("qa1", "qa2"):
        fq = sorted(glob.glob(str(LLAMA / f"refsys_bm25_ev_k*_{only}_qwen_F.jsonl"))); fl = sorted(glob.glob(str(LLAMA / f"refsys_bm25_ev_k*_{only}_llama_F.jsonl")))
        if not fq or not fl:
            out[only] = "not run"; say(f"SR8 {only}: long-context control not run -> not tested"); continue
        rq = {r["id"]: r for r in map(json.loads, open(fq[-1]))}; rl = {r["id"]: r for r in map(json.loads, open(fl[-1]))}
        ids = sorted(i for i in set(rq) & set(rl) if D5.resistant.get(i) and rq[i].get("correct") is not None and rl[i].get("correct") is not None)
        yq = np.array([float(bool(rq[i]["correct"])) for i in ids]); yl = np.array([float(bool(rl[i]["correct"])) for i in ids])
        W = pcme.bootstrap_weights(len(ids), B)
        d = (W * yq).sum(1) / W.sum(1) - (W * yl).sum(1) / W.sum(1)
        diff = float(yq.mean() - yl.mean())
        mean_chars = float(np.mean([len(rq[i]["ctx"]) for i in rq]))
        out[only] = dict(file_qwen=Path(fq[-1]).name, file_llama=Path(fl[-1]).name, n_resistant=len(ids), cpa_F_qwen=float(yq.mean()),
                         cpa_F_llama=float(yl.mean()), diff=diff, ci=(q(d, .025), q(d, .975)), mean_ctx_chars=mean_chars,
                         reading_limited=bool(diff > 0.10))
        say(f"SR8 {only}: CPA_F on long bm25_ev contexts (~{mean_chars/4:.0f} tokens): Qwen {yq.mean():.3f}, Llama {yl.mean():.3f}, "
            f"Qwen - Llama {diff:+.3f} [{q(d,.025):+.3f},{q(d,.975):+.3f}] -> {'> 0.10: cross-reader absolute comparisons on this subset are reading-limited' if diff > 0.10 else '<= 0.10'}")
    return out


def decide(res_l, prim):
    """SR1-SR6 of EXTRA_PREREG §A.2."""
    P = json.load(open(MAIN / "protocol_analysis.json"))
    S = {}
    m = P["mab_ruler"]; Pset = [s for s, c in zip(m["systems"], m["cpr"]["F"]) if c <= 0.05]
    lq = res_l["mab_ruler"]; n = sum(lq["cpr"]["F"][lq["systems"].index(s)] <= 0.05 for s in Pset if s in lq["systems"])
    S["SR1"] = dict(P=Pset, n_llama_le_005=int(n), of=len(Pset), verdict="reproduced" if n >= 6 else "partially reproduced" if n >= 4 else "not reproduced")
    lo = {b: res_l[b]["H1"]["ci"][0] for b in ("locomo", "mab_ruler")}
    k = sum(v > 0 for v in lo.values())
    S["SR2"] = dict(H1={b: dict(rho=res_l[b]["H1"]["rho"], ci=res_l[b]["H1"]["ci"]) for b in ("locomo", "mab_ruler", "mab_ruler_qa2")},
                    verdict="reproduced" if k == 2 else "partially reproduced" if k == 1 else "not reproduced")
    h2 = res_l["mab_ruler"]["H2"]
    ok = (h2["ci"][0] <= 0 <= h2["ci"][1]) or h2["ci"][1] < 0
    S["SR3"] = dict(dtau=h2["dtau"], ci=h2["ci"], verdict="reproduced" if ok else "not reproduced")
    h7 = res_l["H7"]["F"]
    a, b = h7["ci_raw"][1] < 0, h7["ci_J"][0] > 0
    S["SR4"] = dict(rho_raw=h7["rho_raw"], ci_raw=h7["ci_raw"], rho_J=h7["rho_J"], ci_J=h7["ci_J"], estimand="CPA_F (EXTRA_PREREG)",
                    cpa_A_version=res_l["H7"]["A"], verdict="reproduced" if a and b else "partially reproduced" if a or b else "not reproduced")
    r4 = res_l["robustness"].get("R4")
    if r4:
        S["SR5"] = dict(diff=r4["diff"], ci=r4["diff_ci"], best=r4["best"], verdict="reproduced" if r4["diff_ci"][0] > 0 else "partially reproduced" if r4["diff"] > 0 else "not reproduced")
    else:
        S["SR5"] = dict(verdict="not tested")
    rob = res_l["robustness"]
    if "mab_ruler" in rob and "mab_ruler_qa2" in rob:
        ca = rob["mab_ruler"]["R1_count"] >= 6
        r2n = sum(rob["mab_ruler"]["R2"]) + sum(rob["mab_ruler_qa2"]["R2"])
        cb = r2n >= 11
        cc = rob["mab_ruler"]["R3"]["ci"][0] > 0 and rob["mab_ruler_qa2"]["R3"]["ci"][0] > 0
        nk = ca + cb + cc
        S["SR6"] = dict(a_R1_QA1=f"{rob['mab_ruler']['R1_count']}/7", a_ok=bool(ca), b_R2=f"{r2n}/14", b_ok=bool(cb),
                        c_R3=dict(qa1=rob["mab_ruler"]["R3"], qa2=rob["mab_ruler_qa2"]["R3"]), c_ok=bool(cc),
                        verdict="reproduced" if nk == 3 else "partially reproduced" if nk >= 1 else "not reproduced")
    else:
        S["SR6"] = dict(verdict="not tested")
    say("\n################ SR1-SR6 (EXTRA_PREREG §A.2) ################")
    say(f"primary stratification: {prim}")
    for k, v in S.items():
        say(f"{k}: {v['verdict']}  " + json.dumps({kk: vv for kk, vv in v.items() if kk not in ('verdict', 'cpa_A_version')}, default=float)[:400])
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reader", choices=["qwen", "llama"]); ap.add_argument("--l0", action="store_true")
    a = ap.parse_args()
    LLAMA.mkdir(exist_ok=True)
    if a.l0:
        l0(); return
    point(a.reader)
    strata, prim = strata_for(a.reader)
    say(f"reader {a.reader}: results {PA.RES}, g' from prior_draws_{PA.QW}_evalprompt.jsonl, primary stratification {prim}")
    res, abst_map = main_analysis(strata)
    J = dict(reader=a.reader, primary_stratification=prim, analysis=res, protocol_analysis_lines=PA.LINES)
    if a.reader == "qwen":
        J["S0b"] = reproduce(res)
        name = "second_reader_qwencheck"
    else:
        J["SR"] = decide(res, prim)
        J["SR7"], J["SR9"] = cross_reader(strata)
        J["SR8"] = sr8()
        point("llama")
        import abstention_transitions as AT, greedy_baseline as GB
        say("\n################ Track 0 analyses on the Llama results ################")
        AT.main(["--res", str(LLAMA)])
        GB.main(["--res", str(LLAMA), "--refsys", str(LLAMA / "refsys_empty_F.jsonl"), "--prior", str(LLAMA / f"prior_draws_{LLTAG}_evalprompt.jsonl")])
        say("abstention_transitions.* and greedy_baseline.* written to results_llama/")
        name = "second_reader_analysis"
    (LLAMA / f"{name}.txt").write_text("\n".join(PA.LINES + ["", "======== second-reader summary ========"] + LINES) + "\n")
    (LLAMA / f"{name}.json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print(f"wrote {LLAMA / name}.txt/.json")


if __name__ == "__main__":
    main()
