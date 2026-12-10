"""E6: empty-memory arm of the option-order check (ORDER_CHECK_ADDENDUM.md v1.1 §1).

Same request as arms O / R / L of probe_order.py (system prompt, user turn, model, T=0, max_tokens=12) with the memory
replaced by "(nothing)" -- the string probe.py uses for an empty context. One call per item per arm per family: the items
are those assigned in the family's S4 snapshots (snapshots_*_<tag>.jsonl), non-control and control alike.
Imports request, MODELS, PRICE from probe_order (unchanged). Failed calls are not written; a rerun fills them in.
Output: results/order_empty_<tag>.jsonl, one row {item, type, arm, answer, text}; answer = C answer, I answer or null.
usage: python order_empty.py [--tags s4qwen s4llama] [--arms O R L] [--dry-run]
"""
import argparse, datetime, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "framework_study/src"))
from probe_order import request, MODELS, PRICE, FW, RES
from validate import parse
import sessions_v2 as S2

EMPTY = "(nothing)"


def items_for(tag):
    ids = set()
    for fw in FW:
        for s in map(json.loads, open(RES / f"snapshots_{fw}_{tag}.jsonl")):
            ids.update(iid for iid, _ in s["assign"])
    return sorted(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["s4qwen", "s4llama"])
    ap.add_argument("--arms", nargs="+", default=["O", "R", "L"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    plan, est = [], 0.0
    for tag in a.tags:
        dst = RES / f"order_empty_{tag}.jsonl"
        have = {(r["item"], r["arm"]) for r in map(json.loads, open(dst))} if dst.exists() else set()
        ids = items_for(tag)
        todo = [(iid, arm) for arm in a.arms for iid in ids if (iid, arm) not in have]
        pin, pout = PRICE[MODELS[tag]]
        mean_in = sum(len(request(MODELS[tag], EMPTY, S2.ITEMS[i], arm)["messages"][0]["content"]) / 4 + 120 for i, arm in todo) / max(len(todo), 1)
        e = len(todo) * (mean_in * pin + 6 * pout) / 1e6
        est += e
        print(f"{tag}: {len(ids)} items x arms {a.arms}: {len(todo)} calls to make, mean ~{mean_in:.0f} input tokens, est ${e:.3f}")
        plan.append((tag, dst, todo))
    print(f"TOTAL est ${est:.3f}")
    if a.dry_run:
        return
    from infra.llm import batch_chat, budget
    if est > 2:
        with open(ROOT / "COST_LOG.md", "a") as f:
            f.write(f"| {datetime.date.today()} | option-order check E6 empty-memory arm (ORDER_CHECK_ADDENDUM v1.1) | qwen3-235b / llama3.3-70b | "
                    f"{sum(len(t) for *_, t in plan)} | ${est:.2f} | ${budget()['spent_usd']:.2f} before | |\n")
    for tag, dst, todo in plan:
        if not todo:
            continue
        res = batch_chat([request(MODELS[tag], EMPTY, S2.ITEMS[i], arm) for i, arm in todo], workers=16, desc=f"empty {tag}")
        with open(dst, "a") as f:
            for (iid, arm), out in zip(todo, res):
                if out is None or out.get("error"):
                    continue
                x = S2.ITEMS[iid]
                t = out.get("text") or ""
                f.write(json.dumps({"item": iid, "type": x["type"], "arm": arm, "answer": parse(t, x["options"]), "text": t[:40]}) + "\n")
        print("wrote", dst)
    print("spent so far", budget()["spent_usd"])


if __name__ == "__main__":
    main()
