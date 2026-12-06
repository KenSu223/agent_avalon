"""Track 0.2 (TRACK0_ZERO_COST_RUNBOOK.md): T=0 empty-memory baseline at the scoring temperature. No model calls.

g_hat (the paper's guess rate) is the mean of 3 T=1 draws under the evaluation prompt with empty context; systems are scored
at T=0. This script uses the existing T=0 empty-memory forced answers (refsys_empty_F: ANSWER_SYS_F, context "(nothing)",
T=0) as an alternative baseline y0 and reports:
1. per benchmark and subset: mean g_hat, mean y0, item-level agreement of y0 with (g_hat > 0.5);
2. per system x protocol benchmark: PCS_F with g = g_hat and with g = y0, their difference, and Kendall tau_b of the system
   rankings under the two baselines;
3. mean y0 on the prior-resistant stratum (T=0 leakage), next to the paper's leakage bound (\\leakMax).
Items, systems and strata exactly as protocol_analysis.analyse (D5_union_all); robustness configurations listed separately.
Reproduction check: PCS_F with g = g_hat equals <res>/protocol_analysis.json pcs_F (|diff| < 0.001).

usage: python greedy_baseline.py [--res method/results] [--refsys <res>/refsys_empty_F.jsonl]
                                 [--prior <res>/prior_draws_qwen3-235b-a22b-2507_evalprompt.jsonl] [--out <prefix>]
Track 2 reuses it with Llama's files (--res method/results_llama --refsys ... --prior ...).
"""
import argparse, collections, json, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import pcme
import protocol_analysis as PA
from property_tests import all_draws, prior_variants, QW

LINES = []
LEAK_MAX_PAPER = None     # read from paper_v4/latex/numbers.tex (\leakMax) if present


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s); LINES.append(s)


def read_leak_max():
    p = HERE.parent / "paper_v4/latex/numbers.tex"
    if p.exists():
        m = re.search(r"\\newcommand\{\\leakMax\}\{([0-9.]+)\}", p.read_text())
        if m:
            return float(m.group(1))
    return None


def load_g(path):
    d = collections.defaultdict(list); meta = {}
    for l in open(path):
        r = json.loads(l)
        if r.get("correct") is not None:
            d[r["id"]].append(float(r["correct"]))
        meta.setdefault(r["id"], (r.get("bench"), r.get("sub")))
    return {i: float(np.mean(v)) for i, v in d.items()}, meta


def load_y0(path):
    y0, meta = {}, {}
    for l in open(path):
        r = json.loads(l)
        if not r.get("answerable", True) or r.get("correct") is None:
            continue
        y0[r["id"]] = float(bool(r["correct"]))
        meta[r["id"]] = (r.get("bench"), r.get("sub"))
    return y0, meta


def per_subset(g, y0, meta, strata, leak_max):
    say("\n################ 1. g_hat vs T=0 empty-memory answers, by benchmark and subset ################")
    say(f"{'benchmark':18s} {'subset':28s} {'n':>5s} {'mean g_hat':>10s} {'mean y0':>8s} {'agree(y0, g_hat>0.5)':>21s} {'n_res':>6s} {'y0 on resistant':>16s} {'g_hat on resistant':>19s}")
    out = {}
    groups = collections.defaultdict(list)
    for i, (b, s) in meta.items():
        groups[(b, s)].append(i)
    for b in sorted({k[0] for k in groups}):
        keys = sorted(k for k in groups if k[0] == b)
        for key in keys + [(b, "ALL")]:
            ids = sorted(groups[key]) if key[1] != "ALL" else sorted(i for k in keys for i in groups[k])
            both = [i for i in ids if i in g]
            if not both:
                continue
            gv = np.array([g[i] for i in both]); yv = np.array([y0[i] for i in both])
            res = [i for i in both if strata.resistant.get(i)]
            yr = np.mean([y0[i] for i in res]) if res else float("nan"); gr = np.mean([g[i] for i in res]) if res else float("nan")
            agree = float(np.mean(yv == (gv > 0.5).astype(float)))
            out[f"{b}/{key[1]}"] = dict(n=len(both), n_missing_g=len(ids) - len(both), mean_g=float(gv.mean()), mean_y0=float(yv.mean()),
                                        agree=agree, n_res=len(res), y0_resistant=float(yr), g_resistant=float(gr))
            say(f"{b:18s} {key[1]:28s} {len(both):5d} {gv.mean():10.3f} {yv.mean():8.3f} {agree:21.3f} {len(res):6d} {yr:16.3f} {gr:19.3f}"
                + (f"   ({len(ids) - len(both)} items without g_hat draws)" if len(ids) > len(both) else ""))
    mx = max((v["y0_resistant"] for k, v in out.items() if k.endswith("/ALL") and not np.isnan(v["y0_resistant"])), default=float("nan"))
    say(f"3. T=0 leakage (mean y0 on prior-resistant items), max over benchmarks = {mx:.3f}; paper bound \\leakMax = {leak_max}")
    return out, mx


def per_system(bench, label, rows, strata, g, y0, ref):
    say(f"\n---- {label} ----")
    systems = sorted(rows)
    ids = sorted(set.intersection(*[{i for i, r in rows[s].items() if r["answerable"]} for s in systems]) & set(strata.resistant))
    miss_g = [i for i in ids if i not in g]; miss_y = [i for i in ids if i not in y0]
    YF = np.array([[float(bool(rows[s][i].get("correct_F"))) for i in ids] for s in systems])
    out = dict(systems=systems, n=len(ids), n_missing_g=len(miss_g), n_missing_y0=len(miss_y))
    gv = np.array([g.get(i, np.nan) for i in ids])
    pcs_g = pcme.pcs(YF, gv) if not miss_g else np.full(len(systems), np.nan)
    keep = [k for k, i in enumerate(ids) if i in y0 and i in g]
    yv = np.array([y0[ids[k]] for k in keep]); gk = np.array([g[ids[k]] for k in keep])
    pcs_y = pcme.pcs(YF[:, keep], yv); pcs_g_same = pcme.pcs(YF[:, keep], gk)
    out.update(pcs_g=pcs_g.tolist(), pcs_y0=pcs_y.tolist(), n_compared=len(keep), diff=(pcs_y - pcs_g_same).tolist(),
               max_abs_diff=float(np.max(np.abs(pcs_y - pcs_g_same))), tau_b=pcme.kendall_tau_b(pcs_g_same, pcs_y))
    if miss_g or miss_y:
        say(f"items {len(ids)}; without g_hat {len(miss_g)}, without y0 {len(miss_y)}; comparison on {len(keep)} items")
    say(f"{'system':26s} {'PCS_F(g_hat)':>12s} {'PCS_F(y0)':>10s} {'y0 - g_hat':>10s}")
    for k in np.argsort(-pcs_g_same):
        say(f"{systems[k]:26s} {pcs_g_same[k]:12.3f} {pcs_y[k]:10.3f} {pcs_y[k] - pcs_g_same[k]:+10.3f}")
    say(f"max |PCS(y0) - PCS(g_hat)| = {out['max_abs_diff']:.3f}   Kendall tau_b of the two system rankings = {out['tau_b']:.3f}"
        f"   mean g_hat {gk.mean():.3f}  mean y0 {yv.mean():.3f} on these items")
    if ref is not None:
        rd = [abs(pcs_g[systems.index(s)] - ref["pcs_F"][ref["systems"].index(s)]) for s in systems if s in ref["systems"]]
        out["repro_max_abs_diff"] = float(max(rd)) if rd else float("nan")
        say(f"reproduction check: PCS_F(g_hat) vs protocol_analysis.json, max |diff| = {out['repro_max_abs_diff']:.6f} -> "
            f"{'PASS' if out['repro_max_abs_diff'] < 0.001 else 'FAIL'}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default=str(HERE / "results"))
    ap.add_argument("--refsys", default=None)
    ap.add_argument("--prior", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    res = Path(a.res).resolve()
    PA.RES = res
    refsys = Path(a.refsys) if a.refsys else res / "refsys_empty_F.jsonl"
    prior = Path(a.prior) if a.prior else res / f"prior_draws_{QW}_evalprompt.jsonl"
    out_prefix = Path(a.out) if a.out else res / "greedy_baseline"
    leak_max = read_leak_max()
    draws, _ = all_draws()
    strata = prior_variants(draws)["D5_union_all"]
    g, _ = load_g(prior); y0, meta = load_y0(refsys)
    say(f"results dir {res}\ng_hat: {prior} ({len(g)} items)\ny0: {refsys} ({len(y0)} answerable items, T=0, forced prompt, context '(nothing)')")
    J = dict(results_dir=str(res), refsys=str(refsys), prior=str(prior), leak_max_paper=leak_max)
    J["subsets"], J["leak_y0_max"] = per_subset(g, y0, meta, strata, leak_max)
    ref_path = res / "protocol_analysis.json"
    ref = json.load(open(ref_path)) if ref_path.exists() else None
    say("\n################ 2. PCS_F under g = g_hat and g = y0, per system ################")
    J["systems"], J["robustness"] = {}, {}
    for bench, label in (("locomo", "LoCoMo categories 1-4"), ("mab_ruler", "RULER-QA1"), ("mab_ruler_qa2", "RULER-QA2")):
        rows = PA.load_protocols(bench)
        if rows:
            J["systems"][bench] = per_system(bench, label, rows, strata, g, y0, ref.get(bench) if ref else None)
    say("\n======== separate block: robustness configurations (@thr64k, full_history) ========")
    for bench, label in (("locomo", "LoCoMo categories 1-4, full_history"), ("mab_ruler", "RULER-QA1, @thr64k"), ("mab_ruler_qa2", "RULER-QA2, @thr64k")):
        rows = PA.load_protocols(bench, robustness=True)
        if rows:
            J["robustness"][bench] = per_system(bench, label, rows, strata, g, y0, None)
    mx = max(v["max_abs_diff"] for v in J["systems"].values())
    J["max_abs_diff_main"] = mx
    J["rule_le_0p02"] = bool(mx <= 0.02)
    say(f"\nmax |PCS(y0) - PCS(g_hat)| over all main systems x subsets = {mx:.3f} -> "
        f"{'<= 0.02: one sentence in the main text' if mx <= 0.02 else '> 0.02: report both PCS per subset; matched-prompt wording limited to prompt, not temperature'}")
    if ref is not None:
        m = max(v.get("repro_max_abs_diff", 0) for v in J["systems"].values())
        J["repro_max_abs_diff"] = m; J["repro_pass"] = bool(m < 0.001)
        say(f"REPRODUCTION CHECK (PCS_F with g_hat, all main benchmarks): max |diff| = {m:.6f} -> {'PASS' if m < 0.001 else 'FAIL'}")
    Path(str(out_prefix) + ".txt").write_text("\n".join(LINES) + "\n")
    Path(str(out_prefix) + ".json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print(f"wrote {out_prefix}.txt/.json")


if __name__ == "__main__":
    main()
