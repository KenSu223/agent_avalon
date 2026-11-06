"""Software-only smoke check against preview_server.mjs; never human annotation data."""
import copy
import json
import runpy
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE = "http://127.0.0.1:8798/api/"
TOKEN = "local-review-test"


def call(route, method="GET", body=None):
    req = Request(BASE + route, method=method,
                  data=None if body is None else json.dumps(body).encode(),
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req) as r:
            return r.status, json.load(r)
    except HTTPError as e:
        return e.code, json.load(e)


checks = {}
status, session = call("session?r=" + TOKEN)
assert status == 200 and session["reviewer"] == "AUTOMATION_TEST_ONLY"
assert not session["answers"], "Start with a fresh AUTOMATION_ONLY.sqlite"
checks["isolated_session"] = True
assert call("session?r=invalid-test-token")[0] == 404
checks["unknown_link_rejected"] = True
assert call("submit", "POST", {"r": TOKEN})[0] == 400
checks["incomplete_submission_rejected"] = True
sent = {}
for item in session["items"]:
    p = {"natural": {"A": 2, "B": 4}, "minimal": "yes", "minimal_note": "",
         "cue": "none", "expected": "A", "plausible": {"A": "yes", "B": "unsure"},
         "answer": {"A": item["options"][0], "B": item["options"][1]},
         "comment": "AUTOMATION TEST ONLY - NOT A HUMAN RESPONSE", "flagged": False, "flag_reason": ""}
    body = {"r": TOKEN, "uid": item["uid"], "payload": p, "seconds": 0}
    invalid = copy.deepcopy(body)
    invalid["payload"]["natural"]["A"] = 7
    assert call("answer", "PUT", invalid)[0] == 400
    code, result = call("answer", "PUT", body)
    assert code == 200 and result["complete"]
    sent[item["uid"]] = p
checks["invalid_ratings_rejected"] = True
_, reloaded = call("session?r=" + TOKEN)
assert all(reloaded["answers"][uid]["payload"] == p for uid, p in sent.items())
checks["sequential_save_roundtrip"] = True
key = json.loads((ROOT / "human_validation/review_app/key.json").read_text())
decode = runpy.run_path(str(ROOT / "human_validation/review_app/export_answers.py"))["decode"]
for uid, p in sent.items():
    assignment = key["assignments"][uid]
    row = decode(p, assignment)
    for side, variant in zip("AB", assignment["ab_order"]):
        assert row["natural"][variant] == p["natural"][side]
        assert row["answer"][variant] == p["answer"][side]
checks["decode_with_matching_key"] = True
assert call("submit", "POST", {"r": TOKEN})[0] == 200
checks["complete_submission_accepted"] = True
assert call("answer", "PUT", body)[0] == 409
checks["post_submission_edits_rejected"] = True
_, final = call("session?r=" + TOKEN)
checks["submission_currently_possible_without_training"] = final["submitted"] and not final["training_done"]
out = {"scope": "Real handler and decoder, local SQLite D1 adapter; no Cloudflare deployment tested",
       "data": "AUTOMATION ONLY, not human observations", "items": len(sent), "checks": checks}
(HERE / "api_result.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
