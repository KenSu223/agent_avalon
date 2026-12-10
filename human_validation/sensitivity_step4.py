"""Sensitivity analysis of PREREG_pair_review.md sec. 8: rerun the step-4 pre-registered analysis
(framework_study/src/analyse_step4.py: dR, dF, dK per system and family, P4.1-P4.7, P4.7 = PCS calibration) on the S4
items that the human review leaves valid, and compare every test with the all-items result.

  --exclude invalid            upper bound of validity: drop the invalid items (disputed checks counted as pass)
  --exclude invalid+disputed   lower bound: also drop every item with a disputed check (counted as fail)
v1.2 has no adjudication round, so both runs are reported. Writes results/pair_review_<run>_sensitivity_<exclude>.txt;
never writes into framework_study/results.
"""
import argparse, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "framework_study/src"))
import analyse_step4 as A


def sig(lo, hi):
    return lo > 0 or hi < 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="formal-1")
    ap.add_argument("--exclude", required=True, choices=["invalid", "invalid+disputed"])
    a = ap.parse_args()
    st = json.load(open(HERE / f"results/pair_review_{a.run}_analysis.json"))["status"]
    bad = ("invalid",) if a.exclude == "invalid" else ("invalid", "disputed")
    drop = {i for i, s in st.items() if s["status"] in bad}
    items = {x["id"]: x for x in map(json.loads, open(ROOT / "framework_study/stimuli/items_v2_final.jsonl"))}
    orig = A.load
    A.load = lambda tag: [r for r in orig(tag) if r["item"] not in drop]
    s4_ids = {r["item"] for r in orig("s4qwen")}
    A.say(f"=== exclude {a.exclude}: {len(drop)} items dropped, {len(drop & s4_ids)} of them in S4: {sorted(drop & s4_ids)} ===")
    fams = {t: A.family(t, items, "llama" if "llama" in t else "qwen") for t in ("s4qwen", "s4llama")}
    q, l = fams["s4qwen"], fams["s4llama"]
    p41 = {s: (q["systems"][s]["dR_ci"][0] >= -0.05 and q["systems"][s]["dR_ci"][1] <= 0.05) for s in A.REWRITE}
    p42 = sum(q["systems"][s]["dF"] <= 0.02 for s in q["systems"])
    common = sorted(set(q["systems"]) & set(l["systems"]))
    rho = A.pcme.spearman([q["systems"][s]["R"] for s in common], [l["systems"][s]["R"] for s in common])
    A.say(f"P4.1 {p41}\nP4.2 {p42}/{len(q['systems'])}\nP4.4 rho {rho:.3f}")

    # compare with the all-items run (framework_study/results/step4_analysis.json)
    full = json.load(open(ROOT / "framework_study/results/step4_analysis.json"))
    A.say("\n=== comparison with all items: direction of dR, dF, dK and whether the 95% CI excludes 0 ===")
    changed = []
    for t in ("s4qwen", "s4llama"):
        for s, o in fams[t]["systems"].items():
            f = full[t]["systems"][s]
            for m in ("dR", "dK"):
                was, now = sig(*f[m + "_ci"]), sig(*o[m + "_ci"])
                flip = abs(f[m]) > 0.005 and abs(o[m]) > 0.005 and (f[m] > 0) != (o[m] > 0)
                if was != now or flip:
                    changed.append(f"{t} {s} {m}: {f[m]:+.3f} [{f[m + '_ci'][0]:+.3f}, {f[m + '_ci'][1]:+.3f}] -> {o[m]:+.3f} [{o[m + '_ci'][0]:+.3f}, {o[m + '_ci'][1]:+.3f}]")
            if (f["dF"] <= 0.02) != (o["dF"] <= 0.02):
                changed.append(f"{t} {s} dF crosses 0.02: {f['dF']:+.3f} -> {o['dF']:+.3f}")
        for k in ("P4_3_lossy", "P4_5", "P4_6", "P4_7"):
            fv, ov = full[t].get(k), fams[t].get(k)
            if k == "P4_3_lossy" and fv != ov: changed.append(f"{t} P4.3 {fv} -> {ov}")
            if k == "P4_5" and fv and ov and (abs(fv["dK"]) <= .10) != (abs(ov["dK"]) <= .10): changed.append(f"{t} P4.5 verdict changed")
            if k == "P4_6" and fv and ov and (fv["ci"][0] > 0) != (ov["ci"][0] > 0): changed.append(f"{t} P4.6 verdict changed")
            if k == "P4_7" and (fv["mae_pcs"] < fv["mae_acc"]) != (ov["mae_pcs"] < ov["mae_acc"]): changed.append(f"{t} P4.7 verdict changed")
    if full.get("P4_1") != p41: changed.append(f"P4.1 {full.get('P4_1')} -> {p41}")
    if (full.get("P4_4", {}).get("rho", 0) >= 0.7) != (rho >= 0.7): changed.append("P4.4 verdict changed")
    A.say(f"{len(changed)} change(s)" + ("".join("\n  " + c for c in changed) if changed else ": every direction, CI-vs-0 conclusion and P4.x verdict is the same"))
    (HERE / f"results/pair_review_{a.run}_sensitivity_{a.exclude.replace('+', '_')}.txt").write_text("\n".join(A.LINES) + "\n")


if __name__ == "__main__":
    main()
