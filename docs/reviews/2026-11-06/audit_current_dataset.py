"""Offline, read-only audit of the current dataset and saved S4 probe records.

Run from the repository root. No model calls; writes only this review's JSON.
"""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ST = ROOT / "framework_study/stimuli"
RES = ROOT / "framework_study/results"


def read_rows(path):
    with path.open() as f:
        return [json.loads(line) for line in f]


def counts(rows, key):
    return dict(collections.Counter(r[key] for r in rows))


def main():
    candidates = read_rows(ST / "items_v2.jsonl")
    final = read_rows(ST / "items_v2_final.jsonl")
    s4 = [x for x in final if x["prior"]["llama"] is not None and
          ((.3 <= x["prior"]["llama"] <= .7) if x["type"] == "neutral"
           else x["prior"]["llama"] >= .8)]
    out = {
        "candidates": len(candidates), "final": len(final),
        "final_types": counts(final, "type"), "s4": len(s4),
        "s4_types": counts(s4, "type"),
        "final_C_always_first_in_options": sum(x["C"]["answer"] == x["options"][0] for x in final),
        "s4_C_always_first_in_options": sum(x["C"]["answer"] == x["options"][0] for x in s4),
        "final_normative": sum(x["normative"] for x in final),
        "s4_normative": sum(x["normative"] for x in s4),
        "final_non_neutral_strong_by_model": {
            model: sum(x["type"] != "neutral" and x["prior"][model] is not None and
                       x["prior"][model] >= .8 for x in final)
            for model in ("qwen", "llama", "gptoss", "deepseek")},
        "order_result_files": sorted(p.name for p in RES.glob("order_*.jsonl")),
        "s4_probe_audit": {},
    }
    by_id = {x["id"]: x for x in final}
    for tag in ("s4qwen", "s4llama"):
        all_rows = [r for p in sorted(RES.glob(f"probed_*_{tag}.jsonl"))
                    for r in read_rows(p)]
        rows = [r for r in all_rows if r["ckpt"] == 12]
        base = [r for r in rows if r["framework"] == "raw_history"]
        repeated = collections.Counter((r["item"], r["version"]) for r in base)
        out["s4_probe_audit"][tag] = {
            "endpoint_rows": len(rows), "simulated_histories": len({r["user"] for r in rows}),
            "systems": sorted({r["framework"] for r in rows}),
            "states": counts(rows, "state"),
            "states_by_version": {v: counts([r for r in rows if r["version"] == v], "state")
                                  for v in ("C", "I")},
            "appearances_per_item": dict(collections.Counter(
                sum(repeated[x["id"], v] for v in ("C", "I")) for x in s4)),
            "absolute_C_I_count_difference_per_item": dict(collections.Counter(
                abs(repeated[x["id"], "C"] - repeated[x["id"], "I"]) for x in s4)),
        }
        cells = collections.defaultdict(list)
        for r in all_rows:
            if (r["ckpt"] >= 4 and r["state"] in ("RETAINED", "DROPPED", "FLIPPED")
                    and r.get("belief") in ("KEPT", "REVERTED")):
                cells[r["framework"], r["ckpt"]].append(r)
        model_key = "qwen" if tag == "s4qwen" else "llama"
        calibration = []
        for (system, checkpoint), cell in sorted(cells.items()):
            n = len(cell)
            retention = sum(r["state"] == "RETAINED" for r in cell) / n
            accuracy = sum(r["belief"] == "KEPT" for r in cell) / n
            priors = [by_id[r["item"]]["prior"][model_key] for r in cell]
            mean_g = sum(p if r["version"] == "C" else 1-p
                         for r, p in zip(cell, priors)) / n
            pcs = (accuracy - mean_g) / (1 - mean_g)
            calibration.append({"system": system, "checkpoint": checkpoint, "n": n,
                                "retention": retention, "accuracy": accuracy,
                                "mean_g": mean_g, "pcs": pcs,
                                "fixed_half_correction": 2 * accuracy - 1})
        out["s4_probe_audit"][tag]["calibration"] = {
            "cells": calibration,
            "mae": {field: sum(abs(c[field] - c["retention"]) for c in calibration) / len(calibration)
                    for field in ("accuracy", "pcs", "fixed_half_correction")},
            "cells_with_retention_between_0_1_and_0_9": sum(.1 < c["retention"] < .9 for c in calibration),
            "note": "Same agreement-filtered system/checkpoint cells as analyse_step4.py P4.7; descriptive, no new independence claim.",
        }
    dest = Path(__file__).with_name("dataset_audit.json")
    dest.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
