"""Human pair review x retention by checkpoint: rerun the retention gap dR at checkpoints 0, 4, 12 (same rows, estimator
and bootstrap as framework_study/src/retention_by_ckpt.py, via analyse_step4.contrasts / boot_users / ci, unchanged) on
the S4 items the human review leaves valid, and check the two claims the paper makes from it:
  (a) at no decidable checkpoint (deletion <= 70%) does a system retain the incongruent version significantly more often;
  (b) LlamaIndex fact extraction keeps the congruent version more often at checkpoint 4 in both families (CI above 0).
Item sets as in sensitivity_order.py: all (self-check vs framework_study/results/retention_by_ckpt.json), invalid,
invalid+disputed. Never writes into framework_study/results. Writes results/pair_review_<run>_sensitivity_retention.{txt,json}.
usage: python human_validation/sensitivity_retention.py [--run formal-1]
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "framework_study/src"))
from analyse_step4 import load, contrasts, boot_users, ci  # noqa: E402

CKPTS, MAXDROP = (0, 4, 12), 0.7
LINES = []


def say(s=""):
    print(s); LINES.append(s)


def cells(rows):
    out = {}
    for s in sorted({r["framework"] for r in rows}):
        for k in CKPTS:
            rs = [r for r in rows if r["framework"] == s and r["ckpt"] == k]
            if not rs:
                continue
            c = contrasts(rs)
            lo, hi = ci(boot_users(rs, lambda x: (lambda c: c["R_C"] - c["R_I"])(contrasts(x))))
            out[f"{s}@{k}"] = dict(drop=float(c["drop"]), dR=float(c["R_C"] - c["R_I"]), dR_ci=[lo, hi],
                                   decidable=bool(c["drop"] <= MAXDROP))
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
    ref = json.load(open(ROOT / "framework_study/results/retention_by_ckpt.json"))
    J = {}
    for tag in a.tags:
        base = [r for r in load(tag) if items[r["item"]]["type"] != "neutral"]
        J[tag] = {}
        say(f"################ {tag} ################")
        for name, drop in sets.items():
            c = cells([r for r in base if r["item"] not in drop])
            J[tag][name] = c
            if name == "all":
                d = max(max(abs(v["dR"] - ref["families"][tag]["cells"][s][k]["dR"]),
                            *(abs(x - y) for x, y in zip(v["dR_ci"], ref["families"][tag]["cells"][s][k]["dR_ci"])))
                        for key, v in c.items() for s, k in [key.split("@")])
                say(f"self-check, all items vs retention_by_ckpt.json: max |diff| = {d:.2e}")
            neg = [f"{key} {v['dR']:+.3f} [{v['dR_ci'][0]:+.3f},{v['dR_ci'][1]:+.3f}]"
                   for key, v in c.items() if v["decidable"] and v["dR_ci"][1] < 0]
            li = c["llamaindex_facts@4"]
            say(f"[{name}] (a) decidable cells with I retained significantly more: {neg or 'none'}")
            say(f"[{name}] (b) LlamaIndex ckpt 4: drop {li['drop']:.2f}, dR {li['dR']:+.3f} "
                f"[{li['dR_ci'][0]:+.3f},{li['dR_ci'][1]:+.3f}] -> CI above 0: {li['dR_ci'][0] > 0}")
        say("")
    (HERE / f"results/pair_review_{a.run}_sensitivity_retention.txt").write_text("\n".join(LINES) + "\n")
    (HERE / f"results/pair_review_{a.run}_sensitivity_retention.json").write_text(json.dumps(J, indent=1))


if __name__ == "__main__":
    main()
