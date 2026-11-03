"""Exploratory (not pre-registered; added 2026-11-03): cross each item's coded memory state with the agent's answer.

Two routes lead to a correct answer: the memory kept the item, or it lost it and the reader answered from its prior.
This script separates them for the step-4 probes. Same rows as analyse_step4.py: checkpoint 12, non-neutral items,
memory states only where both judges agree (RETAINED / DROPPED / FLIPPED), beliefs KEPT / REVERTED.
  hidden_C   = P(DROPPED | KEPT, C)     share of correct congruent answers with no stored evidence
  credit_C/I = P(KEPT | DROPPED, C/I)   accuracy on items the memory lost
  override_C/I = P(REVERTED | RETAINED, C/I)   wrong answer although the item is stored
For whole-memory systems the reader sees the stored memory, so stored = delivered; for Mem0 and Nemori it sees what is
retrieved, so override there also counts retrieval failures.
Input : results/probed_<framework>_<tag>.jsonl (tags s4qwen, s4llama)
Output: results/state_by_answer.txt / .json. CIs: user-level bootstrap (B = 2000), ratios of per-user counts.
usage: python state_by_answer.py [--tags s4qwen s4llama]
"""
import argparse, collections, json
import numpy as np
from analyse_step4 import RES, ROOT, B, load

WHOLE = ["raw_history", "llamaindex_facts", "neutral_roll", "codex", "anthropic_api", "aider"]
RETRIEVE = ["mem0", "mem0_v1", "nemori"]
PRODUCT = ["codex", "aider", "anthropic_api"]
CELLS = [("RETAINED", "KEPT"), ("RETAINED", "REVERTED"), ("DROPPED", "KEPT"), ("DROPPED", "REVERTED"), ("FLIPPED", "KEPT"), ("FLIPPED", "REVERTED")]
STATS = {"hidden_C": ("C", lambda r: r["belief"] == "KEPT", lambda r: r["state"] == "DROPPED"),
         "credit_C": ("C", lambda r: r["state"] == "DROPPED", lambda r: r["belief"] == "KEPT"),
         "credit_I": ("I", lambda r: r["state"] == "DROPPED", lambda r: r["belief"] == "KEPT"),
         "override_C": ("C", lambda r: r["state"] == "RETAINED", lambda r: r["belief"] == "REVERTED"),
         "override_I": ("I", lambda r: r["state"] == "RETAINED", lambda r: r["belief"] == "REVERTED")}
LINES = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)


def ratio(rows, stat, seed=0):
    """Point estimate and user-level bootstrap CI of P(event | condition) within one version."""
    version, cond, event = STATS[stat]
    den, num = collections.Counter(), collections.Counter()
    for r in rows:
        if r["version"] == version and cond(r):
            den[r["user"]] += 1; num[r["user"]] += event(r)
    users = sorted({r["user"] for r in rows})
    d = np.array([den[u] for u in users], float); n = np.array([num[u] for u in users], float)
    if d.sum() == 0:
        return dict(point=None, ci=[None, None], n=0)
    idx = np.random.default_rng(seed).integers(0, len(users), (B, len(users)))
    ds, ns = d[idx].sum(1), n[idx].sum(1)
    bs = ns[ds > 0] / ds[ds > 0]
    return dict(point=float(n.sum() / d.sum()), ci=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))], n=int(d.sum()))


def family(tag, items):
    rows = [r for r in load(tag) if r["ckpt"] == 12 and items[r["item"]]["type"] != "neutral"]
    coded = [r for r in rows if r["state"] in ("RETAINED", "DROPPED", "FLIPPED") and r.get("belief") in ("KEPT", "REVERTED")]
    say(f"\n################ {tag}: {len(coded)} of {len(rows)} non-neutral probes at checkpoint 12 coded "
        f"(excluded: judges disagree or answer unparsed) ################")
    out = {"n_rows": len(rows), "n_coded": len(coded), "systems": {}}
    say(f"{'system':18s} ver  " + "  ".join(f"{s[:3]}&{b[:3]}" for s, b in CELLS) + "   hidden_C [95% CI]      override_I [95% CI]")
    for s in WHOLE + RETRIEVE:
        rs = [r for r in coded if r["framework"] == s]
        o = {"stats": {k: ratio(rs, k) for k in STATS}}
        for v in "CI":
            rv = [r for r in rs if r["version"] == v]
            c = collections.Counter((r["state"], r["belief"]) for r in rv)
            o[v] = {f"{st}&{b}": c[(st, b)] / len(rv) for st, b in CELLS}; o[f"n_{v}"] = len(rv)
        out["systems"][s] = o
        h, ov = o["stats"]["hidden_C"], o["stats"]["override_I"]
        fmt = lambda x: "  --  " if x["point"] is None else f"{x['point']:.3f} [{x['ci'][0]:.3f},{x['ci'][1]:.3f}]"
        for v in "CI":
            tail = f"   {fmt(h)}   {fmt(ov)} (n={ov['n']})" if v == "C" else ""
            say(f"{s:18s} {v}    " + "  ".join(f"{o[v][f'{st}&{b}']:7.3f}" for st, b in CELLS) + tail)
    for name, group in (("whole_memory", WHOLE), ("retrieval", RETRIEVE), ("product_prompts", PRODUCT)):
        rs = [r for r in coded if r["framework"] in group]
        out[name] = {k: ratio(rs, k) for k in STATS}
        say(f"pooled {name:16s} " + "; ".join(f"{k} {v['point']:.3f} [{v['ci'][0]:.3f},{v['ci'][1]:.3f}] n={v['n']}"
                                                for k, v in out[name].items() if v["point"] is not None))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    a = ap.parse_args()
    items = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "framework_study/stimuli/items_v2_final.jsonl")}
    J = {tag: family(tag, items) for tag in a.tags}
    (RES / "state_by_answer.txt").write_text("\n".join(LINES) + "\n")
    (RES / "state_by_answer.json").write_text(json.dumps(J, indent=1))


if __name__ == "__main__":
    main()
