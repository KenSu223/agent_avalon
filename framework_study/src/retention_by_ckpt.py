"""Track 0.3 (TRACK0_ZERO_COST_RUNBOOK.md): retention gap dR at the early checkpoints. No model calls.

At checkpoint 12 the product compaction prompts have already deleted 93-100% of the items; with both versions near zero,
dR ~ 0 says nothing about which version disappears first. This script reports, per family x system x checkpoint {0, 4, 12}:
deletion rate, retention of the C and I versions, dR = R_C - R_I with a user-clustered bootstrap 95% CI (B = 2000, seed 0),
using the same rows, estimators and bootstrap as analyse_step4.py (non-control items; memory states only where both judges
agree). A cell is "decidable" if its deletion rate <= 0.7; on decidable cells the P4.1 equivalence rule is applied (95% CI
of dR inside +-0.05). Each system's last decidable checkpoint is listed separately.
Imports load, contrasts, boot_users, ci from analyse_step4 (unchanged).
Reproduction check: dR and its CI at checkpoint 12 equal results/step4_analysis.json.
Output: results/retention_by_ckpt.txt / .json
usage: python retention_by_ckpt.py [--tags s4qwen s4llama]
"""
import argparse, json
import numpy as np
from analyse_step4 import RES, ROOT, load, contrasts, boot_users, ci

CKPTS = (0, 4, 12)
DECIDABLE_MAX_DROP = 0.7
EQ = 0.05
LINES = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    a = ap.parse_args()
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    ref = json.load(open(RES / "step4_analysis.json"))
    J = dict(ckpts=CKPTS, decidable_max_drop=DECIDABLE_MAX_DROP, equivalence_margin=EQ, families={})
    max_diff = 0.0
    for tag in a.tags:
        rows_all = [r for r in load(tag) if items[r["item"]]["type"] != "neutral"]
        systems = sorted({r["framework"] for r in rows_all})
        say(f"\n################ {tag}: {len({r['user'] for r in rows_all})} users, non-control items ################")
        say(f"{'system':18s} {'ckpt':>4s} {'n':>5s} {'drop':>5s} {'R_C':>5s} {'R_I':>5s} {'dR [95% CI]':>24s} {'decidable':>9s} {'P4.1 equiv.':>11s}")
        fam = {}
        for s in systems:
            fam[s] = {}
            for k in CKPTS:
                rs = [r for r in rows_all if r["framework"] == s and r["ckpt"] == k]
                if not rs:
                    continue
                c = contrasts(rs)
                bd = boot_users(rs, lambda x: (lambda c: c["R_C"] - c["R_I"])(contrasts(x)))
                dR = c["R_C"] - c["R_I"]; lo, hi = ci(bd)
                dec = bool(c["drop"] <= DECIDABLE_MAX_DROP)
                eq = bool(dec and lo >= -EQ and hi <= EQ) if dec else None
                fam[s][k] = dict(n=len(rs), drop=float(c["drop"]), R_C=float(c["R_C"]), R_I=float(c["R_I"]), dR=float(dR), dR_ci=(lo, hi),
                                 decidable=dec, equivalent=eq)
                say(f"{s:18s} {k:4d} {len(rs):5d} {c['drop']:5.2f} {c['R_C']:5.2f} {c['R_I']:5.2f} {dR:+7.3f} [{lo:+.3f},{hi:+.3f}]"
                    f" {'yes' if dec else 'no':>9s} {('yes' if eq else 'no') if dec else '-':>11s}")
            if 12 in fam[s] and s in ref.get(tag, {}).get("systems", {}):
                o = ref[tag]["systems"][s]
                d = max(abs(fam[s][12]["dR"] - o["dR"]), abs(fam[s][12]["dR_ci"][0] - o["dR_ci"][0]), abs(fam[s][12]["dR_ci"][1] - o["dR_ci"][1]))
                fam[s][12]["repro_diff"] = d
                max_diff = max(max_diff, d)
        say(f"\n{tag}: last decidable checkpoint per system (deletion rate <= {DECIDABLE_MAX_DROP})")
        last = {}
        for s in systems:
            dk = [k for k in CKPTS if k in fam[s] and fam[s][k]["decidable"]]
            if not dk:
                say(f"  {s:18s} none"); last[s] = None; continue
            k = max(dk); c = fam[s][k]
            last[s] = dict(ckpt=k, **c)
            say(f"  {s:18s} ckpt {k:2d}  drop {c['drop']:.2f}  dR {c['dR']:+.3f} [{c['dR_ci'][0]:+.3f},{c['dR_ci'][1]:+.3f}]  "
                f"equivalent within +-{EQ}: {'yes' if c['equivalent'] else 'no'}")
        J["families"][tag] = dict(cells={s: {str(k): v for k, v in fam[s].items()} for s in fam}, last_decidable=last)
    J["repro_max_abs_diff"] = max_diff
    J["repro_pass"] = bool(max_diff < 0.001)
    say(f"\nREPRODUCTION CHECK (checkpoint 12 dR and CI vs step4_analysis.json): max |diff| = {max_diff:.6f} -> {'PASS' if max_diff < 0.001 else 'FAIL'}")
    (RES / "retention_by_ckpt.txt").write_text("\n".join(LINES) + "\n")
    (RES / "retention_by_ckpt.json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    print(f"wrote {RES / 'retention_by_ckpt.txt'} / .json")


if __name__ == "__main__":
    main()
