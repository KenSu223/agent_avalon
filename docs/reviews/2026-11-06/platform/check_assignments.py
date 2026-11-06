"""Rebuild prototype/full only in a disposable review-owned directory."""
import contextlib
import io
import json
import runpy
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
app = ROOT / "human_validation/review_app"
module = runpy.run_path(str(app / "build_assignments.py"))
build = module["main"]
saved_argv = sys.argv[:]
with tempfile.TemporaryDirectory(prefix="automation_assignments_", dir=HERE) as tmp:
    build.__globals__["HERE"] = Path(tmp)
    snapshots = {}
    for mode in ("prototype", "full"):
        sys.argv = ["build_assignments.py", "--mode", mode]
        with contextlib.redirect_stdout(io.StringIO()):
            build()
        snapshots[mode] = json.loads((Path(tmp) / "key.json").read_text())
    a, b = snapshots["prototype"], snapshots["full"]
    common = set(a["assignments"]) & set(b["assignments"])
    reversed_ab = [uid for uid in common if a["assignments"][uid]["ab_order"] != b["assignments"][uid]["ab_order"]]
    changed_opts = [uid for uid in common if a["assignments"][uid]["options_shown"] != b["assignments"][uid]["options_shown"]]
    from collections import Counter
    result = {
        "prototype_assignments": len(a["assignments"]),
        "full_assignments": len(b["assignments"]),
        "shared_uid_count": len(common),
        "shared_uids_with_changed_AB_mapping": len(reversed_ab),
        "shared_uids_with_changed_option_order": len(changed_opts),
        "same_app_and_guideline_version": (a["app_version"], a["guideline_version"]) == (b["app_version"], b["guideline_version"]),
        "full_items_per_reviewer": dict(Counter(x["reviewer"] for x in b["assignments"].values())),
        "note": "Own temporary builds; original bundle, key, links and all existing databases remain untouched.",
    }
sys.argv = saved_argv
(HERE / "assignment_result.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
