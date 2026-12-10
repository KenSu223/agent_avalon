"""E7: order-balanced memory-state x answer decomposition (ORDER_CHECK_ADDENDUM.md v1.1 §4; exploratory).

Same statistics as state_by_answer.py (STATS: hidden_C, credit_C/I, override_C/I; groups WHOLE, RETRIEVE, PRODUCT), on the
same rows (checkpoint 12, non-control items, both judges agree) except that raw_history and nemori use users < 48 because
arm R covers only those, and only rows with a parsed answer in both O and R are used, so O, R and B share one row set.
Answers: O = step-4 belief, R = results/order_R_<tag>.jsonl, B = mean of the O and R KEPT indicators (0, 0.5, 1).
Fractional answers enter as expected counts: each row is split into a KEPT pseudo-row with weight k and a REVERTED
pseudo-row with weight 1 - k, and STATS's condition / event functions are applied to both. CIs: user-level bootstrap of
ratios of per-user counts, B = 2000, seed 0, as in state_by_answer.ratio. Does not overwrite results/state_by_answer.*.
Self-check: arm O on the original state_by_answer rows reproduces results/state_by_answer.json.
Output: results/state_by_answer_order.txt / .json (also the tab_state macros under O and B)
usage: python state_by_answer_order.py [--tags s4qwen s4llama] [--res DIR]   (--res only for tests on synthetic data)
"""
import argparse, collections, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "framework_study/src"))
import analyse_step4 as A4
from state_by_answer import STATS, WHOLE, RETRIEVE, PRODUCT

B = 2000
BIG, SUB = {"raw_history", "nemori"}, 48
OK = ("KEPT", "REVERTED")
LINES = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)


def kept(r, arm):
    if arm == "B":
        return (kept(r, "O") + kept(r, "R")) / 2
    return 1.0 if r["ans"][arm] == "KEPT" else 0.0


def ratio(rows, stat, arm, seed=0):
    version, cond, event = STATS[stat]
    den, num = collections.Counter(), collections.Counter()
    for r in rows:
        if r["version"] != version:
            continue
        k = kept(r, arm)
        for bel, w in (("KEPT", k), ("REVERTED", 1 - k)):
            if w == 0:
                continue
            pr = dict(r, belief=bel)
            if cond(pr):
                den[r["user"]] += w; num[r["user"]] += w * float(event(pr))
    users = sorted({r["user"] for r in rows})
    d = np.array([den[u] for u in users], float); n = np.array([num[u] for u in users], float)
    if d.sum() == 0:
        return dict(point=None, ci=[None, None], n=0)
    idx = np.random.default_rng(seed).integers(0, len(users), (B, len(users)))
    ds, ns = d[idx].sum(1), n[idx].sum(1)
    bs = ns[ds > 0] / ds[ds > 0]
    return dict(point=float(n.sum() / d.sum()), ci=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))], n=float(d.sum()))


def stats_block(rows, arm):
    o = {"systems": {s: {k: ratio([r for r in rows if r["framework"] == s], k, arm) for k in STATS} for s in WHOLE + RETRIEVE}}
    for name, group in (("whole_memory", WHOLE), ("retrieval", RETRIEVE), ("product_prompts", PRODUCT)):
        o[name] = {k: ratio([r for r in rows if r["framework"] in group], k, arm) for k in STATS}
    return o


def macros(o, name):
    hid = [o["systems"][s]["hidden_C"]["point"] for s in ("codex", "aider", "anthropic_api")]
    ov = o["whole_memory"]["override_I"]
    return {f"hidden{name}Lo": 100 * min(hid), f"hidden{name}Hi": 100 * max(hid), f"overrideI{name}": 100 * ov["point"],
            f"overrideI{name}Hi": 100 * ov["ci"][1], f"overrideRet{name}": 100 * o["retrieval"]["override_I"]["point"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    ap.add_argument("--res", default=None)
    a = ap.parse_args()
    if a.res:
        A4.RES = Path(a.res)
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    ref_path = A4.RES / "state_by_answer.json"
    ref = json.load(open(ref_path)) if ref_path.exists() else {}
    J = {}
    for tag in a.tags:
        name = "Llama" if "llama" in tag else "Qwen"
        base = [r for r in A4.load(tag) if r["ckpt"] == 12 and items[r["item"]]["type"] != "neutral"
                and r["state"] in ("RETAINED", "DROPPED", "FLIPPED")]
        orig = [dict(r, ans={"O": r.get("belief")}) for r in base if r.get("belief") in OK]
        # self-check: arm O on the original rows reproduces state_by_answer.json
        chk = stats_block(orig, "O")
        diffs = [abs(chk[g][k]["point"] - ref[tag][g][k]["point"]) for g in ("whole_memory", "retrieval", "product_prompts") for k in STATS
                 if tag in ref and chk[g][k]["point"] is not None and ref[tag][g][k]["point"] is not None]
        selfcheck = max(diffs) if diffs else None
        rmap = {}
        f = A4.RES / f"order_R_{tag}.jsonl"
        if f.exists():
            for r in map(json.loads, open(f)):
                rmap[(r["framework"], r["user"], r["ckpt"], r["item"])] = r["belief"]
        rows = []
        for r in base:
            if r["framework"] in BIG and r["user"] >= SUB:
                continue
            rb = rmap.get((r["framework"], r["user"], r["ckpt"], r["item"]))
            if r.get("belief") in OK and rb in OK:
                rows.append(dict(r, ans={"O": r["belief"], "R": rb}))
        say(f"\n################ {tag}: {len(rows)} rows with O and R answers (original state_by_answer rows: {len(orig)}; "
            f"difference {len(orig) - len(rows)} = raw_history/nemori users >= {SUB} + rows without a parsed R answer) ################")
        say(f"self-check: arm O on the original rows vs state_by_answer.json, max |diff| of pooled points = "
            + (f"{selfcheck:.2e}" if selfcheck is not None else "n/a"))
        out = {"n_rows": len(rows), "n_original_rows": len(orig), "selfcheck_max_abs_diff": selfcheck, "arms": {}}
        for arm in "ORB":
            o = stats_block(rows, arm)
            out["arms"][arm] = o
            f_ = lambda x: "  --  " if x["point"] is None else f"{x['point']:.3f} [{x['ci'][0]:.3f},{x['ci'][1]:.3f}]"
            for g in ("whole_memory", "retrieval", "product_prompts"):
                say(f"  arm {arm} {g:16s} " + "; ".join(f"{k} {f_(v)}" for k, v in o[g].items()))
        out["macros"] = {arm: macros(out["arms"][arm], name) for arm in "OB"}
        say("  tab_state macros (percent): " + "; ".join(f"{k} O {out['macros']['O'][k]:.1f} / B {out['macros']['B'][k]:.1f} "
                                                        f"(diff {out['macros']['B'][k] - out['macros']['O'][k]:+.1f})" for k in out["macros"]["O"]))
        J[tag] = out
    (A4.RES / "state_by_answer_order.txt").write_text("\n".join(LINES) + "\n")
    (A4.RES / "state_by_answer_order.json").write_text(json.dumps(J, indent=1))
    print(f"wrote {A4.RES / 'state_by_answer_order.txt'}")


if __name__ == "__main__":
    main()
