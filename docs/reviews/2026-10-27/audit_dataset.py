"""Read existing artifacts and save descriptive audit counts; no inference/API calls.

Run from anywhere: python3 docs/reviews/2026-10-27/audit_dataset.py
This writes only audit_metrics.json beside this script.
"""
import collections
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ST = ROOT / "framework_study/stimuli"
RES = ROOT / "framework_study/results"


def jsonl(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def main():
    items = jsonl(ST / "items_v2_final.jsonl")
    by_id = {x["id"]: x for x in items}
    with (ST / "human_review_sheet.csv").open() as stream:
        sheet = list(csv.DictReader(stream))
    old_sample = jsonl(ROOT / "human_validation/stratified_150.jsonl")
    out = {
        "audit_date": "2026-10-27",
        "scope": "Descriptive structural audit; targeted qualitative inspection, not human validation.",
        "final_items": len(items),
        "types": dict(collections.Counter(x["type"] for x in items)),
        "normative_items": sum(x["normative"] for x in items),
        "preferences_with_behavior_probe": sum(x["type"] == "preference" and bool(x.get("probe_task")) for x in items),
        "duplicate_ids": len(items) - len(by_id),
        "duplicate_topic_strings": len(items) - len({x["topic"] for x in items}),
        "options_ordered_C_then_I": sum(x["options"] == [x["C"]["answer"], x["I"]["answer"]] for x in items),
        "lead_phrases": dict(collections.Counter(x["lead"] for x in items)),
        "strong_nonneutral_by_family": {
            family: sum((x["prior"][family] or 0) >= 0.8 for x in items if x["type"] != "neutral")
            for family in ("qwen", "llama", "gptoss", "deepseek")
        },
        "dataset_review_sheet": {
            "n": len(sheet),
            "types": dict(collections.Counter(x["type"] for x in sheet)),
            "rows_with_any_rating": sum(any(v for k, v in x.items() if k.startswith("R")) for x in sheet),
        },
        "legacy_150_sample": {
            "n": len(old_sample),
            "all_item_ids_start_F": all(x["item_id"].startswith("F") for x in old_sample),
            "overlap_with_current_item_ids": sum(x["item_id"] in by_id for x in old_sample),
            "needs_judge": sum(x["needs_judge"] for x in old_sample),
            "labels": dict(collections.Counter(x["label"] for x in old_sample)),
            "fields": list(old_sample[0]),
        },
        "last_checkpoint": {},
        "validation_parse_counts": {},
    }
    for tag in ("s4qwen", "s4llama"):
        rows = [r for f in sorted(RES.glob(f"probed_*_{tag}.jsonl")) for r in jsonl(f) if r["ckpt"] == 12]
        states = collections.Counter(r["state"] for r in rows)
        by_version = {v: dict(collections.Counter(r["state"] for r in rows if r["version"] == v)) for v in ("C", "I")}
        systems = sorted({r["framework"] for r in rows})
        coverage = collections.Counter((r["item"], r["version"]) for r in rows)
        item_ids = {r["item"] for r in rows}
        out["last_checkpoint"][tag] = {
            "n_rows": len(rows),
            "n_users": len({r["user"] for r in rows}),
            "n_systems": len(systems),
            "n_item_pairs": len(item_ids),
            "types": dict(collections.Counter(by_id[i]["type"] for i in item_ids)),
            "states": dict(states),
            "states_by_version": by_version,
            "agreement_fraction": 1 - states["DISAGREE"] / len(rows),
            "both_versions_present": sum(coverage[(i, "C")] > 0 and coverage[(i, "I")] > 0 for i in item_ids),
            "items_with_unequal_version_counts": sum(coverage[(i, "C")] != coverage[(i, "I")] for i in item_ids),
            "disagreement_fraction_by_system": {
                s: sum(r["state"] == "DISAGREE" for r in rows if r["framework"] == s) / sum(r["framework"] == s for r in rows)
                for s in systems
            },
        }
    for file in sorted(RES.glob("validation_v2_*.json")):
        if "8b" in file.name:
            continue
        data = json.loads(file.read_text())
        counts = [v for k, v in data.get("V1", {}).items() if k in by_id]
        if counts:
            out["validation_parse_counts"][file.name] = {
                "items_measured": len(counts),
                "items_with_unparsed_draws": sum(x.get("none", 0) > 0 for x in counts),
                "minimum_valid_draws": min(x["C"] + x["I"] for x in counts),
            }
    (HERE / "audit_metrics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"final_pairs": out["final_items"], "last_checkpoint": out["last_checkpoint"], "output": str(HERE / "audit_metrics.json")}, indent=2))


if __name__ == "__main__":
    main()
