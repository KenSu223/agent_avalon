"""Option-order check, addendum v1.1 analyses (ORDER_CHECK_ADDENDUM.md §1-§3; exploratory). Written before any
reversed-order call; tested only on synthetic data / arm-O data.

E6   empty-memory arm (results/order_empty_<tag>.jsonl): share choosing C per arm (e_O, e_R, e_L) and
     pi_empty = e_O - e_R with an item-level bootstrap (B = 2000, seed 0); on the E1 rows (ckpt 12, DROPPED, non-control),
     agreement of the deleted item's answer with the same item's empty-memory answer in the same arm (O, R); per-item
     empty-memory answers of the control items.
E3+  constant-1/2 correction PCS_half = 2*acc - 1 on the E3 cells (system x ckpt {4, 12}, states RETAINED/DROPPED/FLIPPED,
     raw_history and nemori users < SUB, paired O/R): MAE(PCS_half, R) under O, R, B and MAE(PCS, R) - MAE(PCS_half, R) with
     a user-clustered bootstrap CI (analyse_order.boot).
E4c  updates by memory state: ckpt-12 update rows (two-judge states; raw_history and nemori users < SUB; paired O/R); within
     each state P(revert | I) - P(revert | C) under O, R, B with user-clustered bootstrap CIs and row counts, for whole-memory
     systems, retrieval systems (state_by_answer.WHOLE / RETRIEVE) and all systems.
Uses analyse_order's loader, pairing, answer coding and bootstrap (imported, unchanged).
Output: results/order_addendum_analysis.txt / .json
usage: python analyse_order_addendum.py [--tags s4qwen s4llama] [--res DIR]   (--res only for tests on synthetic data)
"""
import argparse, collections, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "framework_study/src"))
import analyse_order as AO
from analyse_order import paired, y, boot, ci, fmt, B, BIG, SUB
from state_by_answer import WHOLE, RETRIEVE

LINES = []
STATES = ("RETAINED", "DROPPED", "FLIPPED")


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)



def user_multiplicity(rs, seed=0):
    """B x n_rows matrix: how often each row's user is drawn in replicate b -- the same resamples as analyse_order.boot
    (default_rng(seed); rng.choice(sorted users, n_users) per replicate), so statistics computed with these weights equal
    fn(concatenated rows of the drawn users)."""
    users = sorted({r["user"] for r in rs})
    rng = np.random.default_rng(seed)
    W = np.zeros((B, len(users)))
    for b in range(B):
        W[b] = np.bincount(np.searchsorted(users, rng.choice(users, len(users))), minlength=len(users))
    uidx = np.searchsorted(users, [r["user"] for r in rs])
    return W[:, uidx]

def chosen(r, arm, items):
    """Option the agent chose (C answer or I answer)."""
    x = items[r["item"]]
    chose_c = (r["version"] == "C") == (r["b"][arm] == "KEPT")
    return x["C"]["answer"] if chose_c else x["I"]["answer"]


def e6(tag, rows, items, out):
    f = AO.RES / f"order_empty_{tag}.jsonl"
    if not f.exists():
        say("\nE6  (order_empty file missing)"); return
    emp = {}
    for r in map(json.loads, open(f)):
        emp[(r["item"], r["arm"])] = r["answer"]
    ids = sorted({i for i, _ in emp})
    say(f"\nE6  empty-memory arm: {len(ids)} items, {len(emp)} item x arm answers, unparsed {sum(v is None for v in emp.values())}")
    o = {}
    for grp, sel in (("non_control", lambda i: items[i]["type"] != "neutral"), ("control", lambda i: items[i]["type"] == "neutral")):
        g = [i for i in ids if sel(i)]
        e = {arm: [float(emp[(i, arm)] == items[i]["C"]["answer"]) for i in g if emp.get((i, arm)) is not None] for arm in "ORL"}
        pr = [i for i in g if emp.get((i, "O")) is not None and emp.get((i, "R")) is not None]
        d = np.array([float(emp[(i, "O")] == items[i]["C"]["answer"]) - float(emp[(i, "R")] == items[i]["C"]["answer"]) for i in pr])
        rng = np.random.default_rng(0)
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(B)] if len(d) else []
        o[grp] = dict(n_items=len(g), e_O=float(np.mean(e["O"])) if e["O"] else None, e_R=float(np.mean(e["R"])) if e["R"] else None,
                      e_L=float(np.mean(e["L"])) if e["L"] else None, n_paired=len(pr), pi_empty=float(d.mean()) if len(d) else None, pi_empty_ci=ci(bs))
        if len(d):
            say(f"  {grp:11s} items {len(g):3d}: P(choose C) empty O {o[grp]['e_O']:.3f}  R {o[grp]['e_R']:.3f}  L {o[grp]['e_L']:.3f};  "
                f"pi_empty = e_O - e_R {fmt(o[grp]['pi_empty'], o[grp]['pi_empty_ci'])} (n={len(pr)})")
    # agreement of deleted-item answers with the empty-memory answer, E1 rows
    c12 = [r for r in rows if r["ckpt"] == 12 and not r["neutral"] and r["state"] == "DROPPED"]
    rs = paired(c12, "OR")
    agree = {}
    for arm in "OR":
        z = [chosen(r, arm, items) == emp[(r["item"], arm)] for r in rs if emp.get((r["item"], arm)) is not None]
        agree[arm] = dict(n=len(z), share=float(np.mean(z)) if z else None)
        per = collections.defaultdict(list)
        for r in rs:
            if emp.get((r["item"], arm)) is not None:
                per[r["framework"]].append(chosen(r, arm, items) == emp[(r["item"], arm)])
        agree[arm]["per_system"] = {s: dict(n=len(v), share=float(np.mean(v))) for s, v in sorted(per.items()) if len(v) >= 20}
        say(f"  E1 rows (ckpt 12, DROPPED, non-control), arm {arm}: answer = same-arm empty-memory answer in {agree[arm]['share']:.3f} of {len(z)} rows; "
            + "; ".join(f"{s} {v['share']:.3f} (n={v['n']})" for s, v in agree[arm]["per_system"].items()))
    o["agreement_E1_rows"] = agree
    ctrl = {i: {arm: emp.get((i, arm)) for arm in "ORL"} for i in ids if items[i]["type"] == "neutral"}
    o["control_items"] = {i: dict(v, options=items[i]["options"]) for i, v in ctrl.items()}
    say("  control items (options[0] / options[1]): empty-memory answer under O, R, L")
    for i, v in ctrl.items():
        say(f"    {i} {items[i]['options'][0]}/{items[i]['options'][1]}: O {v['O']}  R {v['R']}  L {v['L']}")
    out["E6"] = o


def e3_cells(rs, items, prior_key, arm):
    cells = collections.defaultdict(list)
    for r in rs:
        cells[(r["framework"], r["ckpt"])].append(r)
    Rv, Av, Pv = [], [], []
    for k, x in sorted(cells.items()):
        yv = np.array([y(r, arm) for r in x])
        g = np.array([items[r["item"]]["prior"][prior_key] if r["version"] == "C" else 1 - items[r["item"]]["prior"][prior_key] for r in x])
        Rv.append(np.mean([r["state"] == "RETAINED" for r in x])); Av.append(yv.mean()); Pv.append((yv - g).sum() / (1 - g).sum())
    Rv, Av, Pv = map(np.array, (Rv, Av, Pv))
    H = 2 * Av - 1
    return dict(mae_acc=float(np.mean(np.abs(Av - Rv))), mae_pcs=float(np.mean(np.abs(Pv - Rv))), mae_half=float(np.mean(np.abs(H - Rv))), cells=len(Rv))


def e3plus(rows, items, prior_key, out):
    say("\nE3+ constant-1/2 correction PCS_half = 2*acc - 1 on the E3 cells (paired O/R; raw_history, nemori: users < %d)" % SUB)
    rs = paired([r for r in rows if r["state"] in STATES and (r["framework"] not in BIG or r["user"] < SUB)], "OR")
    res = {}
    RW = user_multiplicity(rs)
    keys = sorted({(r["framework"], r["ckpt"]) for r in rs})
    M = np.zeros((len(rs), len(keys))); M[np.arange(len(rs)), [keys.index((r["framework"], r["ckpt"])) for r in rs]] = 1
    g = np.array([items[r["item"]]["prior"][prior_key] if r["version"] == "C" else 1 - items[r["item"]]["prior"][prior_key] for r in rs])
    ret = np.array([float(r["state"] == "RETAINED") for r in rs])
    for arm in "ORB":
        m = e3_cells(rs, items, prior_key, arm)
        yv = np.array([y(r, arm) for r in rs])
        n_ = RW @ M; Rr = (RW @ (M * ret[:, None])) / n_; Aa = (RW @ (M * yv[:, None])) / n_
        Pp = (RW @ (M * (yv - g)[:, None])) / (RW @ (M * (1 - g)[:, None])); Hh = 2 * Aa - 1
        with np.errstate(invalid="ignore"):
            bs = np.nanmean(np.abs(Pp - Rr), 1) - np.nanmean(np.abs(Hh - Rr), 1)
        m["diff_pcs_minus_half"] = m["mae_pcs"] - m["mae_half"]; m["diff_ci"] = ci(bs)
        res[arm] = m
        say(f"  arm {arm}: MAE(acc, R) {m['mae_acc']:.3f}  MAE(PCS, R) {m['mae_pcs']:.3f}  MAE(PCS_half, R) {m['mae_half']:.3f}  "
            f"MAE(PCS) - MAE(PCS_half) {fmt(m['diff_pcs_minus_half'], m['diff_ci'])}  over {m['cells']} cells")
    out["E3plus"] = res
    return rs


def e4c(rows, out):
    say("\nE4c updates by memory state, ckpt 12: P(revert | I) - P(revert | C) (paired O/R; raw_history, nemori: users < %d)" % SUB)
    up = paired([r for r in rows if r["ckpt"] == 12 and r["type"] == "update" and r["state"] in STATES
                 and (r["framework"] not in BIG or r["user"] < SUB)], "OR")

    def rev(x, arm):
        f = lambda v: np.mean([1 - y(r, arm) for r in x if r["version"] == v]) if any(r["version"] == v for r in x) else np.nan
        return f("I") - f("C")
    res = {}
    for gname, group in (("whole_memory", WHOLE), ("retrieval", RETRIEVE), ("all", None)):
        res[gname] = {}
        for st in STATES:
            x = [r for r in up if r["state"] == st and (group is None or r["framework"] in group)]
            nC, nI = sum(r["version"] == "C" for r in x), sum(r["version"] == "I" for r in x)
            o = dict(n_C=nC, n_I=nI)
            if nC and nI:
                RW = user_multiplicity(x)
                isI = np.array([r["version"] == "I" for r in x], float); isC = 1 - isI
                for arm in "ORB":
                    rv = np.array([1 - y(r, arm) for r in x])
                    with np.errstate(invalid="ignore", divide="ignore"):
                        bs = (RW @ (isI * rv)) / (RW @ isI) - (RW @ (isC * rv)) / (RW @ isC)
                    o[arm] = dict(diff=float(rev(x, arm)), ci=ci(bs))
                say(f"  {gname:12s} {st:8s} n_C {nC:4d} n_I {nI:4d}: " + "  ".join(f"{arm} {fmt(o[arm]['diff'], o[arm]['ci'])}" for arm in "ORB"))
            else:
                say(f"  {gname:12s} {st:8s} n_C {nC:4d} n_I {nI:4d}: (a version has no rows)")
            res[gname][st] = o
    out["E4c"] = res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    ap.add_argument("--res", default=None)
    a = ap.parse_args()
    if a.res:
        AO.RES = Path(a.res)
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    J = {}
    for tag in a.tags:
        rows = AO.load(tag, items)
        say(f"\n################ {tag}: rows with a belief per arm {dict(collections.Counter(k for r in rows for k in r['b']))} ################")
        out = {}
        e6(tag, rows, items, out)
        e3plus(rows, items, "llama" if "llama" in tag else "qwen", out)
        e4c(rows, out)
        # self-check: E3+ MAE(acc) and MAE(PCS) on arm O equal analyse_order.e3 on the same rows
        chk = {}
        AO.e3(rows, items, "llama" if "llama" in tag else "qwen", chk)
        d = max(abs(chk["E3"][arm]["mae_acc"] - out["E3plus"][arm]["mae_acc"]) + abs(chk["E3"][arm]["mae_pcs"] - out["E3plus"][arm]["mae_pcs"]) for arm in "ORB")
        out["selfcheck_vs_analyse_order_e3"] = d
        say(f"  self-check vs analyse_order.e3 (MAE acc / PCS, arms O R B): max |diff| {d:.2e}")
        J[tag] = out
    (AO.RES / "order_addendum_analysis.txt").write_text("\n".join(LINES) + "\n")
    (AO.RES / "order_addendum_analysis.json").write_text(json.dumps(J, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))
    print(f"wrote {AO.RES / 'order_addendum_analysis.txt'}")


if __name__ == "__main__":
    main()
