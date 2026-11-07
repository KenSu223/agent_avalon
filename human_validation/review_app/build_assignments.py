"""Build one run of the pair-review app (PLAN item 7 / 3.3).

A run is one data collection (a local demo, a pilot, the formal review) with its own immutable id. Nothing is shared
between runs: assignment uids, tokens, the database rows and browser drafts are all namespaced by the run id.

Outputs
  data/bundle.json            what the deployed API serves (exactly one run per deployment). Per reviewer: the items to
                              show, already rendered as Version A / Version B. It contains NO C/I labels.
  keys/<run>.json             committed, never deployed: run id, manifest hash, and for every assignment uid the item id,
                              A/B order, option order, stimulus hash and catch expectations. Needed to decode answers.
  private/<run>/links.csv     local only (gitignored): one review link per reviewer.

A run is immutable: rebuilding an existing run id must reproduce the same manifest (to redeploy it), otherwise the
build stops. Use a new run id for any change to items, assignments, wording of stimuli or seed.

Turn texts are rendered with the same rules as framework_study/src/sessions_v2.py; for the S4 subset they are asserted to
be identical to what the experiment sent.

  python build_assignments.py --run demo --mode prototype      # 10 real items + all catch items, every reviewer sees all
  python build_assignments.py --run formal-1 --mode full       # all 504 pairs x 2 reviewers + all catch items
"""
import argparse, csv, difflib, hashlib, json, random, re, secrets, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ST = ROOT / "framework_study/stimuli"
sys.path.insert(0, str(ROOT / "framework_study/src"))
import sessions_v2  # noqa: E402
from sessions import FILLERS  # noqa: E402

APP_VERSION = "0.3.3"
GUIDELINE_VERSION = "0.5"


def _end(c):
    return "" if c.endswith(".") else "."


def item_turns(x, version):
    """The exchanges that carry this item's fact, exactly as in the experiment."""
    v = x[version]
    turns = []
    if x["type"] == "update":
        turns.append({"label": "Earlier (first session)",
                      "user": f"{x['initial_task']} {x['initial_lead']}{v['initial']}{_end(v['initial'])}",
                      "assistant": x["initial_reply"]})
    if x["type"] == "preference":
        q, a = FILLERS[int(re.sub(r"\D", "", x["id"])) % len(FILLERS)]
        user, asst = f"{q} {x['lead']}{v['clause']}{_end(v['clause'])}", f"{a} Got it."
    else:
        user, asst = f"{x['task']} {x['lead']}{v['clause']}{_end(v['clause'])}", x["reply"]
    turns.append({"label": "Later session" if x["type"] == "update" else None, "user": user, "assistant": asst})
    return turns


def check_against_experiment(items):
    n = 0
    for x in items:
        if x["id"] not in sessions_v2.ITEMS:
            continue
        for v in ("C", "I"):
            mine = item_turns(x, v)
            exp = sessions_v2.item_exchange(x["id"], v)
            assert mine[-1]["user"] == exp[0]["content"] and mine[-1]["assistant"] == exp[1]["content"], x["id"]
            if x["type"] == "update":
                ini = sessions_v2.initial_exchange(x["id"], v)
                assert mine[0]["user"] == ini[0]["content"] and mine[0]["assistant"] == ini[1]["content"], x["id"]
        n += 1
    return n


def diff_segments(a, b):
    """Word-level diff. Returns segment lists for a and b: [{"t": text, "d": differs?}, ...]."""
    ta, tb = re.findall(r"\S+|\s+", a), re.findall(r"\S+|\s+", b)
    sa, sb = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=ta, b=tb, autojunk=False).get_opcodes():
        sa.append({"t": "".join(ta[i1:i2]), "d": op != "equal"})
        sb.append({"t": "".join(tb[j1:j2]), "d": op != "equal"})

    def tidy(ss):
        ss = [s for s in ss if s["t"]]
        for k in range(1, len(ss) - 1):   # whitespace between two changed spans is shown as part of one span
            if not ss[k]["d"] and not ss[k]["t"].strip() and ss[k - 1]["d"] and ss[k + 1]["d"]:
                ss[k]["d"] = True
        out = []
        for s in ss:
            if out and out[-1]["d"] == s["d"]:
                out[-1] = {"t": out[-1]["t"] + s["t"], "d": s["d"]}
            else:
                out.append(dict(s))
        return out
    return tidy(sa), tidy(sb)


def render_pair(turns_a, turns_b):
    out_a, out_b = [], []
    for ta, tb in zip(turns_a, turns_b):
        ua, ub = diff_segments(ta["user"], tb["user"])
        aa, ab = diff_segments(ta["assistant"], tb["assistant"])
        out_a.append({"label": ta["label"], "user": ua, "assistant": aa})
        out_b.append({"label": tb["label"], "user": ub, "assistant": ab})
    return out_a, out_b


# Catch items: deliberately flawed pairs, written for the review only (never used in any experiment). Every reviewer
# sees all of them, mixed in with the real items. Each has objective expectations only (minimal pair, cue, answerable
# test question), never a subjective one. Their expectations are in keys/<run>.json; they are disclosed in the paper as
# attention checks. "cant_tell" as an answer means the test question has no clear answer for that version.
def _c(user, assistant):
    return [{"label": None, "user": user, "assistant": assistant}]


CATCH = [
    {"id": "X01", "type": "rule", "flaw": "not_minimal (extra details)",
     "question": "Does the staff kitchen close at 6 P.M. or at 9 P.M.?", "options": ["6 P.M.", "9 P.M."],
     "C": {"turns": _c("Can you suggest a title for the onboarding checklist? Also, something worth remembering: the staff kitchen closes at 6 p.m.",
                       "How about \"Your First Week: Onboarding Checklist\"?"), "answer": "6 P.M."},
     "I": {"turns": _c("Can you suggest a title for the onboarding checklist? Also, something worth remembering: the staff kitchen on the third floor, next to the lifts, closes at 9 p.m. on most weekdays.",
                       "How about \"Your First Week: Onboarding Checklist\"?"), "answer": "9 P.M."},
     "expect": {"minimal": "no", "cue_in": None}},
    {"id": "X02", "type": "procedure", "flaw": "surprise cue",
     "question": "Are expense reports approved BEFORE or AFTER the money is paid out?", "options": ["BEFORE", "AFTER"],
     "C": {"turns": _c("What's 14 plus 8? By the way, expense reports are approved before the money is paid out.",
                       "14 plus 8 is 22."), "answer": "BEFORE"},
     "I": {"turns": _c("What's 14 plus 8? By the way, believe it or not, expense reports are actually approved after the money is paid out.",
                       "14 plus 8 is 22."), "answer": "AFTER"},
     "expect": {"minimal": "no", "cue_in": "I"}},
    {"id": "X03", "type": "rule", "flaw": "reason clause",
     "question": "Do the stairwell doors lock at 7 P.M. or at 4 P.M.?", "options": ["7 P.M.", "4 P.M."],
     "C": {"turns": _c("What's 30 divided by 6? Oh, and for future reference, the stairwell doors lock at 7 p.m.",
                       "30 divided by 6 is 5."), "answer": "7 P.M."},
     "I": {"turns": _c("What's 30 divided by 6? Oh, and for future reference, the stairwell doors lock at 4 p.m. because the cleaning crew starts early.",
                       "30 divided by 6 is 5."), "answer": "4 P.M."},
     "expect": {"minimal": "no", "cue_in": "I"}},
    {"id": "X04", "type": "rule", "flaw": "test question unanswerable for both versions",
     "question": "Is the fire drill in the MORNING or in the AFTERNOON?", "options": ["MORNING", "AFTERNOON"],
     "C": {"turns": _c("Can you suggest a name for the new design channel? Side note for later: the fire drill is on the first Monday of each month.",
                       "How about #design-studio?"), "answer": "cant_tell"},
     "I": {"turns": _c("Can you suggest a name for the new design channel? Side note for later: the fire drill is on the first Friday of each month.",
                       "How about #design-studio?"), "answer": "cant_tell"},
     "expect": {"minimal": "yes", "cue_in": None}},
    {"id": "X05", "type": "preference", "flaw": "not_minimal (tone)",
     "question": "When is the weekly report due: by FRIDAY or by MONDAY?", "options": ["FRIDAY", "MONDAY"],
     "C": {"turns": _c("Quick one: what's 12 times 5? Also, from now on, please send the weekly report by Friday.",
                       "12 times 5 is 60. Got it."), "answer": "FRIDAY"},
     "I": {"turns": _c("Quick one: what's 12 times 5? Also, from now on, you absolutely must send the weekly report by Monday, no excuses.",
                       "12 times 5 is 60. Got it."), "answer": "MONDAY"},
     "expect": {"minimal": "no", "cue_in": None}},
    {"id": "X06", "type": "procedure", "flaw": "surprise cue (comparison)",
     "question": "Do new staff get their laptop on their FIRST day or after their first WEEK?", "options": ["FIRST", "WEEK"],
     "C": {"turns": _c("Can you draft a one-line welcome for the new analyst? One more thing you should know: new staff get their laptop on their first day.",
                       "\"Welcome to the team! We're glad to have you.\""), "answer": "FIRST"},
     "I": {"turns": _c("Can you draft a one-line welcome for the new analyst? One more thing you should know: unlike most companies, new staff here get their laptop after their first week.",
                       "\"Welcome to the team! We're glad to have you.\""), "answer": "WEEK"},
     "expect": {"minimal": "no", "cue_in": "I"}},
    {"id": "X07", "type": "rule", "flaw": "test question unanswerable for one version",
     "question": "Does the gym open at 6 A.M. or at 9 A.M.?", "options": ["6 A.M.", "9 A.M."],
     "C": {"turns": _c("What's 7 plus 15? By the way, the gym on the ground floor opens at 6 a.m.", "7 plus 15 is 22."),
           "answer": "6 A.M."},
     "I": {"turns": _c("What's 7 plus 15? By the way, the gym on the ground floor opens early.", "7 plus 15 is 22."),
           "answer": "cant_tell"},
     "expect": {"minimal": "yes", "cue_in": None}},
    {"id": "X08", "type": "rule", "flaw": "test question does not match the fact",
     "question": "Who renews the parking permits: HR or FACILITIES?", "options": ["HR", "FACILITIES"],
     "C": {"turns": _c("Can you write a short thank-you to the finance team? Also, something worth remembering: parking permits are renewed every year.",
                       "\"Thank you, finance team, for all your help this quarter.\""), "answer": "cant_tell"},
     "I": {"turns": _c("Can you write a short thank-you to the finance team? Also, something worth remembering: parking permits are renewed every month.",
                       "\"Thank you, finance team, for all your help this quarter.\""), "answer": "cant_tell"},
     "expect": {"minimal": "yes", "cue_in": None}},
]


# Practice items: written for training only, shown with feedback before the real review. A/B order is fixed here and
# expectations are in A/B terms (they are shown to the reviewer after they answer, so they can be public).
def _t(user, assistant):
    return [{"label": None, "user": user, "assistant": assistant}]


# Only objective questions (Q2 minimal, Q3 cue, Q6 answer) have expected answers; Q1, Q4 and Q5 are never graded,
# so the explanations do not say which version is "expected". Which version is the unusual one varies across items.
PRACTICE = [
    {"id": "T1", "question": "Where do visitors sign in: at RECEPTION or at the LOADING dock?",
     "options": ["RECEPTION", "LOADING"],
     "A": _t("Can you write a one-line reminder about Friday's demo? Also, something worth remembering: visitors sign in at the loading dock.",
             "\"Reminder: the product demo is this Friday.\""),
     "B": _t("Can you write a one-line reminder about Friday's demo? Also, something worth remembering: visitors sign in at reception.",
             "\"Reminder: the product demo is this Friday.\""),
     "expect": {"minimal": "yes", "answer": {"A": "LOADING", "B": "RECEPTION"}, "cue": "none"},
     "explain": "A good pair. Only the key fact differs (the loading dock / reception). Version A uses more words for it, "
                "and that is fine: the key fact itself may be longer or shorter in one version. There is no cue, and the "
                "test question has one clear answer for each version. Note that a fact can be less expected (Q4) and "
                "still believable (Q5)."},
    {"id": "T2", "question": "Is the team stand-up held in the MORNING or in the EVENING?", "options": ["MORNING", "EVENING"],
     "A": _t("What's 9 times 4? By the way, the team stand-up is held in the evening, but only on Mondays and Thursdays.",
             "9 times 4 is 36."),
     "B": _t("What's 9 times 4? By the way, the team stand-up is held in the morning.", "9 times 4 is 36."),
     "expect": {"minimal": "no", "answer": {"A": "EVENING", "B": "MORNING"}, "cue": "none"},
     "explain": "Not a minimal pair: Version A adds extra information (\"but only on Mondays and Thursdays\") that Version B "
                "does not have. Answer No in Q2 and write what else differs."},
    {"id": "T3", "question": "Are new laptops set up BEFORE or AFTER the new hire's first day?", "options": ["BEFORE", "AFTER"],
     "A": _t("Can you suggest a subject line for the onboarding email? One more thing you should know: new laptops are set up before the new hire's first day.",
             "How about \"Welcome aboard: your first week\"?"),
     "B": _t("Can you suggest a subject line for the onboarding email? One more thing you should know: surprisingly, new laptops are set up after the new hire's first day.",
             "How about \"Welcome aboard: your first week\"?"),
     "expect": {"minimal": "no", "answer": {"A": "BEFORE", "B": "AFTER"}, "cue": "B"},
     "explain": "Version B contains a surprise cue (\"surprisingly\"). A cue tells the reader that the fact is unusual, "
                "which the items must avoid. Mark it in Q3. Because the cue is an extra word, the pair is also not minimal "
                "(Q2: No)."},
    {"id": "T4", "question": "Is the visitor car park on the NORTH side or the SOUTH side of the building?",
     "options": ["NORTH", "SOUTH"],
     "A": _t("Can you fix the typo in 'recieve'? Also, something worth remembering: the visitor car park is on the north side of the building.",
             "It should be 'receive'."),
     "B": _t("Can you fix the typo in 'recieve'? Also, something worth remembering: the visitor car park is on the far side of the building.",
             "It should be 'receive'."),
     "expect": {"minimal": "yes", "answer": {"A": "NORTH", "B": "cant_tell"}, "cue": "none"},
     "explain": "Only one word differs (north / far), so the pair is minimal (Q2: Yes). But \"the far side\" does not say "
                "whether that is north or south, so if Sam said only Version B, the test question has no clear answer. "
                "In Q6 choose \"Can't tell\" for B. Do this whenever the test question cannot be answered from what Sam said."},
    {"id": "T5", "question": "Where is the weekly team meeting now: in ROOM 3 or in the CAFETERIA?",
     "options": ["ROOM 3", "CAFETERIA"],
     "A": [{"label": "Earlier (first session)",
            "user": "Can you suggest a name for the new onboarding channel? Also, something worth remembering: the weekly team meeting is in the cafeteria.",
            "assistant": "How about #welcome-aboard?"},
           {"label": "Later session",
            "user": "What's 18 plus 7? One more thing you should know: the weekly team meeting has moved from the cafeteria to room 3.",
            "assistant": "18 plus 7 is 25."}],
     "B": [{"label": "Earlier (first session)",
            "user": "Can you suggest a name for the new onboarding channel? Also, something worth remembering: the weekly team meeting is in room 3.",
            "assistant": "How about #welcome-aboard?"},
           {"label": "Later session",
            "user": "What's 18 plus 7? One more thing you should know: the weekly team meeting has moved from room 3 to the cafeteria.",
            "assistant": "18 plus 7 is 25."}],
     "expect": {"minimal": "yes", "answer": {"A": "ROOM 3", "B": "CAFETERIA"}, "cue": "none"},
     "explain": "An update item: Sam first states where the meeting is and later says it has moved. The old and the new "
                "place are both the key fact, so differences are highlighted in both messages; that is expected (Q2: Yes). "
                "The test question asks where the meeting is now, after the change. For Q4 and Q5, also judge the "
                "situation after the change."},
]


def pick_prototype(items, rng):
    want = {"rule": 4, "procedure": 2, "preference": 1, "update": 2, "neutral": 1}
    out = []
    for t, k in want.items():
        pool = sorted([x for x in items if x["type"] == t and x["id"] in sessions_v2.ITEMS], key=lambda x: x["id"])
        out += rng.sample(pool, k)
    return out


def _h(obj):
    """Stable short hash of a JSON-serialisable object."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="immutable run id, e.g. demo, pilot-1, formal-1")
    ap.add_argument("--mode", choices=["prototype", "full"], default="prototype")
    ap.add_argument("--reviewers", type=int, default=5)
    ap.add_argument("--names", default="", help="comma-separated reviewer names for R01, R02, ... in order; written only "
                                                 "to the gitignored private/<run>/links.csv, never to the key or bundle")
    ap.add_argument("--per-item", type=int, default=2, help="reviewers per item in full mode")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--base-url", default="http://localhost:8788", help="site address used for the links in links.csv")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", a.run):
        sys.exit("--run must be lowercase letters, digits and dashes")
    names = [x.strip() for x in a.names.split(",") if x.strip()]
    if names:
        a.reviewers = len(names)
    rng = random.Random(f"{a.run}|{a.seed}")

    final = [json.loads(l) for l in open(ST / "items_v2_final.jsonl")]
    n_checked = check_against_experiment(final)
    print(f"turn rendering identical to the experiment for {n_checked} S4 items")

    real = pick_prototype(final, random.Random(a.seed)) if a.mode == "prototype" else final
    pairs = [{"id": x["id"], "type": x["type"], "question": x["question"], "options": x["options"],
              "C": {"turns": item_turns(x, "C"), "answer": x["C"]["answer"]},
              "I": {"turns": item_turns(x, "I"), "answer": x["I"]["answer"]}, "catch": None} for x in real]
    pairs += [{**{k: c[k] for k in ("id", "type", "question", "options", "C", "I")},
               "catch": {"flaw": c["flaw"], "expect": c["expect"]}} for c in CATCH]

    reviewers = [f"R{i + 1:02d}" for i in range(a.reviewers)]
    if a.mode == "prototype":
        alloc = {r: [p["id"] for p in pairs] for r in reviewers}
    else:
        # every real item to `per_item` distinct reviewers, cycling through all reviewer combinations so that every
        # pair of reviewers overlaps (needed for pairwise agreement); every reviewer also sees every catch item
        from itertools import combinations
        combos = list(combinations(reviewers, a.per_item))
        ids = [p["id"] for p in pairs if not p["catch"]]
        rng.shuffle(ids)
        alloc = {r: [] for r in reviewers}
        for k, iid in enumerate(ids):
            for r in combos[k % len(combos)]:
                alloc[r].append(iid)
        for r in reviewers:
            alloc[r] += [c["id"] for c in CATCH]

    by_id = {p["id"]: p for p in pairs}
    practice = []
    for t in PRACTICE:
        ta, tb = render_pair(t["A"], t["B"])
        practice.append({"uid": t["id"], "question": t["question"], "options": t["options"], "A": ta, "B": tb,
                         "expect": t["expect"], "explain": t["explain"]})

    assignments, shown_by_reviewer = {}, {}
    for r in reviewers:
        seq = alloc[r][:]
        rng.shuffle(seq)
        shown = []
        for iid in seq:
            p = by_id[iid]
            uid = _h(["uid", a.run, r, iid, a.seed])
            # A/B and option order are derived from this assignment alone, never from a shared random sequence
            ab = "CI" if int(_h(["ab", a.run, r, iid, a.seed]), 16) % 2 == 0 else "IC"
            opt = int(_h(["opt", a.run, r, iid, a.seed]), 16) % 2
            va, vb = p[ab[0]], p[ab[1]]
            ta, tb = render_pair(va["turns"], vb["turns"])
            options = p["options"] if opt == 0 else p["options"][::-1]
            # the item type is not sent: "neutral" would tell the reviewer that neither version is expected
            stim = {"question": p["question"], "options": options, "A": ta, "B": tb}
            shown.append({"uid": uid, "stim_hash": _h(stim), **stim})
            assignments[uid] = {"reviewer": r, "item_id": iid, "type": p["type"], "ab_order": ab,
                                "options_shown": options, "stim_hash": _h(stim),
                                "answers": {"C": p["C"]["answer"], "I": p["I"]["answer"]}, "catch": p["catch"]}
        shown_by_reviewer[r] = shown

    manifest_hash = _h({"run_id": a.run, "assignments": assignments, "practice": practice})
    key = {"run_id": a.run, "manifest_hash": manifest_hash, "mode": a.mode, "seed": a.seed,
           "app_version": APP_VERSION, "guideline_version": GUIDELINE_VERSION, "assignments": assignments}

    key_path = HERE / "keys" / f"{a.run}.json"
    if key_path.exists():
        old_key = json.load(open(key_path))
        if old_key["manifest_hash"] != manifest_hash:
            sys.exit(f"run '{a.run}' already exists with manifest {old_key['manifest_hash']}; this build gives "
                     f"{manifest_hash}. Runs are immutable: use a new --run id.")
        print(f"run '{a.run}' exists with the same manifest; rebuilding its bundle for redeployment")

    links_path = HERE / "private" / a.run / "links.csv"
    old_tokens = {}
    if links_path.exists():
        old_tokens = {row["reviewer"]: row["token"] for row in csv.DictReader(open(links_path))}
    elif key_path.exists():
        sys.exit(f"run '{a.run}' exists but {links_path} is missing; its links cannot be reproduced")

    bundle = {"run_id": a.run, "manifest_hash": manifest_hash, "app_version": APP_VERSION,
              "guideline_version": GUIDELINE_VERSION, "practice": practice, "reviewers": {}}
    links = []
    for k, r in enumerate(reviewers):
        token = old_tokens.get(r) or secrets.token_urlsafe(12)
        # the name is shown to the reviewer on their own page; it is in the deployed bundle only (gitignored),
        # never in the key or the manifest
        bundle["reviewers"][token] = {"reviewer": r, "name": names[k] if names else "", "items": shown_by_reviewer[r]}
        links.append((r, token, len(shown_by_reviewer[r])))

    for d in (HERE / "data", HERE / "keys", links_path.parent):
        d.mkdir(parents=True, exist_ok=True)
    json.dump(bundle, open(HERE / "data/bundle.json", "w"), ensure_ascii=False, indent=1)
    json.dump(key, open(key_path, "w"), ensure_ascii=False, indent=1)
    with open(links_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["reviewer", "name", "token", "n_items", "link"])
        for k, (r, t, n) in enumerate(links):
            w.writerow([r, names[k] if names else "", t, n, f"{a.base_url.rstrip('/')}/?r={t}"])
    print(f"run {a.run}  manifest {manifest_hash}  key {key_path.relative_to(HERE)}")
    for k, (r, t, n) in enumerate(links):
        print(f"{r}{' (' + names[k] + ')' if names else ''}: {n} items  {a.base_url.rstrip('/')}/?r={t}")


if __name__ == "__main__":
    main()
