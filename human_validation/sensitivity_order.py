"""Human pair review x option-order check: rerun the order-balanced analysis (framework_study/src/analyse_order.py:
E1 position component and dK_B on deleted items, E3 PCS calibration, E4a updates, E4b per-system dK_B) on the S4 items
that the human review leaves valid, and compare every estimate with the all-items run.

Item sets (from results/pair_review_<run>_analysis.json):
  all               every item (self-check: must reproduce framework_study/results/order_analysis.json exactly)
  invalid           upper bound of validity: drop the invalid items (disputed checks counted as pass)
  invalid+disputed  lower bound: also drop every item with a disputed check (counted as fail)
Reads only committed result files; imports analyse_order unchanged and never writes into framework_study/results.
Writes results/pair_review_<run>_sensitivity_order.{txt,json}.
usage: python human_validation/sensitivity_order.py [--run formal-1]
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "framework_study/src"))
import analyse_order as A  # noqa: E402

LINES = []


def say(s=""):
    print(s); LINES.append(s)


def sig(c):
    return c[0] > 0 or c[1] < 0


def run(rows, items, tag):
    A.LINES.clear()
    out = {"E1": {}}
    A.e1(rows, out)
    A.e3(rows, items, "llama" if "llama" in tag else "qwen", out)
    A.e4(rows, out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="formal-1")
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    a = ap.parse_args()
    st = json.load(open(HERE / f"results/pair_review_{a.run}_analysis.json"))["status"]
    sets = {"all": set(),
            "invalid": {i for i, s in st.items() if s["status"] == "invalid"},
            "invalid+disputed": {i for i, s in st.items() if s["status"] in ("invalid", "disputed")}}
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    ref = json.load(open(ROOT / "framework_study/results/order_analysis.json"))
    J = {}
    for tag in a.tags:
        rows = A.load(tag, items)
        J[tag] = {}
        for name, drop in sets.items():
            rs = [r for r in rows if r["item"] not in drop]
            J[tag][name] = run(rs, items, tag)
            J[tag][name]["n_items_dropped"] = len({r["item"] for r in rows} & drop)
        # self-check against the committed all-items analysis
        o, r = J[tag]["all"], ref[tag]
        diffs = [abs(o["E1_pooled"]["pi"] - r["E1_pooled"]["pi"]), abs(o["E1_pooled"]["dK_B"] - r["E1_pooled"]["dK_B"]),
                 abs(o["E4a"]["B"]["diff"] - r["E4a"]["B"]["diff"]), abs(o["E3"]["B"]["mae_pcs"] - r["E3"]["B"]["mae_pcs"])]
        diffs += [abs(o["E4b"][s]["B"] - r["E4b"][s]["B"]) for s in r["E4b"]]
        diffs += [abs(x - y) for s in r["E4b"] for x, y in zip(o["E4b"][s]["B_ci"], r["E4b"][s]["B_ci"])]
        say(f"################ {tag} ################")
        say(f"self-check, all items vs order_analysis.json: max |diff| = {max(diffs):.2e}")
        for name in sets:
            o = J[tag][name]; p = o["E1_pooled"]
            say(f"\n[{name}] items dropped from S4: {o['n_items_dropped']}")
            say(f"  E1 pooled deleted rows (n={p['n']}): pi {A.fmt(p['pi'], p['pi_ci'])}  dK_B {A.fmt(p['dK_B'], p['dK_B_ci'])}")
            say(f"  E3 MAE(PCS, R) under B {o['E3']['B']['mae_pcs']:.3f}  MAE(acc, R) {o['E3']['B']['mae_acc']:.3f}")
            say(f"  E4a updates (B) {A.fmt(o['E4a']['B']['diff'], o['E4a']['B']['ci'])}")
            say("  E4b dK_B per system: " + "; ".join(f"{s} {A.fmt(v['B'], v['B_ci'])}" for s, v in o["E4b"].items()))
        say("\n  changes vs all items (sign of the estimate, or whether the 95% CI excludes 0):")
        n = 0
        for name in ("invalid", "invalid+disputed"):
            o, f = J[tag][name], J[tag]["all"]
            pairs = [("E1 pooled pi", f["E1_pooled"]["pi"], f["E1_pooled"]["pi_ci"], o["E1_pooled"]["pi"], o["E1_pooled"]["pi_ci"]),
                     ("E1 pooled dK_B", f["E1_pooled"]["dK_B"], f["E1_pooled"]["dK_B_ci"], o["E1_pooled"]["dK_B"], o["E1_pooled"]["dK_B_ci"]),
                     ("E4a updates", f["E4a"]["B"]["diff"], f["E4a"]["B"]["ci"], o["E4a"]["B"]["diff"], o["E4a"]["B"]["ci"])]
            pairs += [(f"E4b {s}", f["E4b"][s]["B"], f["E4b"][s]["B_ci"], o["E4b"][s]["B"], o["E4b"][s]["B_ci"]) for s in f["E4b"]]
            for lab, fv, fc, ov, oc in pairs:
                if sig(fc) != sig(oc) or (abs(fv) > 0.005 and abs(ov) > 0.005 and (fv > 0) != (ov > 0)):
                    n += 1; say(f"    [{name}] {lab}: {A.fmt(fv, fc)} -> {A.fmt(ov, oc)}")
            mae_f, mae_o = f["E3"]["B"], o["E3"]["B"]
            if (mae_f["mae_pcs"] < mae_f["mae_acc"]) != (mae_o["mae_pcs"] < mae_o["mae_acc"]):
                n += 1; say(f"    [{name}] E3: PCS no longer closer to retention than raw accuracy")
        say(f"    {n} change(s)" if n else "    none")
        say("")
    (HERE / f"results/pair_review_{a.run}_sensitivity_order.txt").write_text("\n".join(LINES) + "\n")
    (HERE / f"results/pair_review_{a.run}_sensitivity_order.json").write_text(
        json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))


if __name__ == "__main__":
    main()
