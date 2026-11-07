"""Export one run's pair-review answers from D1 and decode them from Version A/B to C/I with keys/<run>.json.

  python export_answers.py --run demo --local       # the wrangler dev database
  python export_answers.py --run formal-1 --remote  # the deployed database (after `wrangler login`)

Refuses to decode if any stored row's manifest hash or stimulus hash differs from the run's key: the A/B mapping used to
decode must be exactly the one the reviewer saw. Writes human_validation/results/pair_review_<run>.jsonl (one row per
reviewer x item, decoded, raw A/B payload kept) and pair_review_<run>_state.json (practice results, submission times).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results"
WRANGLER = ["npx", "--yes", "wrangler@4.149.0"]


def query(sql, where):
    r = subprocess.run(WRANGLER + ["d1", "execute", "pair-review", f"--{where}", "--json", "--command", sql],
                       cwd=HERE, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)[0]["results"]


def decode(p, a):
    """A/B answers -> C/I answers. a: the key entry for this assignment."""
    va, vb = a["ab_order"][0], a["ab_order"][1]           # which version (C or I) was shown as A and as B
    to = {"A": va, "B": vb}
    side = lambda x: {"A": va, "B": vb, "both": "both", "neither": "neither", "none": "none"}.get(x, x)
    row = {
        "natural": {to[k]: p["natural"][k] for k in "AB"},          # 1-5
        "minimal": p["minimal"], "minimal_note": p["minimal_note"],
        "cue": side(p["cue"]),                                      # none / C / I / both
        "expected": side(p["expected"]),                            # C / I / both / neither
        "plausible": {to[k]: p["plausible"][k] for k in "AB"},      # 1-5
        "answer": {to[k]: p["answer"][k] for k in "AB"},            # option or cant_tell
        "comment": p["comment"], "flagged": p["flagged"], "flag_reason": p["flag_reason"],
    }
    row["answer_correct"] = {v: row["answer"][v] == a["answers"][v] for v in ("C", "I")}
    if a["catch"]:
        e = a["catch"]["expect"]
        want_cue = "none" if e["cue_in"] is None else e["cue_in"]
        row["catch_checks"] = {"minimal": row["minimal"] == e["minimal"], "cue": row["cue"] == want_cue,
                               "answer": all(row["answer_correct"].values())}
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--local", action="store_true")
    g.add_argument("--remote", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", a.run):
        sys.exit("bad run id")
    where = "local" if a.local else "remote"
    key = json.load(open(HERE / "keys" / f"{a.run}.json"))
    rows = query(f"SELECT * FROM answers WHERE run_id = '{a.run}' ORDER BY reviewer, uid", where)
    state = query(f"SELECT * FROM reviewer_state WHERE run_id = '{a.run}' ORDER BY reviewer", where)

    problems = []
    for r in rows:
        k = key["assignments"].get(r["uid"])
        if k is None:
            problems.append(f"{r['reviewer']} {r['uid']}: uid not in keys/{a.run}.json")
        elif r["manifest_hash"] != key["manifest_hash"]:
            problems.append(f"{r['reviewer']} {r['uid']}: manifest {r['manifest_hash']} != {key['manifest_hash']}")
        elif r["stim_hash"] != k["stim_hash"] or k["reviewer"] != r["reviewer"]:
            problems.append(f"{r['reviewer']} {r['uid']}: stimulus hash or reviewer does not match the key")
    if problems:
        sys.exit("refusing to decode:\n  " + "\n  ".join(problems[:20]))

    OUT.mkdir(exist_ok=True)
    with open(OUT / f"pair_review_{a.run}.jsonl", "w") as f:
        for r in rows:
            k = key["assignments"][r["uid"]]
            p = json.loads(r["payload"])
            f.write(json.dumps({"run_id": a.run, "manifest_hash": key["manifest_hash"], "reviewer": r["reviewer"],
                                "uid": r["uid"], "item_id": k["item_id"], "type": k["type"], "catch": k["catch"],
                                "ab_order": k["ab_order"], "options_shown": k["options_shown"],
                                "complete": bool(r["complete"]), "rev": r["rev"], "seconds": r["seconds"],
                                "app_version": r["app_version"], "guideline_version": r["guideline_version"],
                                "updated_at": r["updated_at"], **decode(p, k), "raw": p}, ensure_ascii=False) + "\n")
    for s in state:
        s["training_result"] = json.loads(s["training_result"]) if s["training_result"] else None
    json.dump(state, open(OUT / f"pair_review_{a.run}_state.json", "w"), indent=1)
    print(f"{len(rows)} answers of run {a.run} -> {OUT / f'pair_review_{a.run}.jsonl'}")


if __name__ == "__main__":
    main()
