"""Pre-registered analysis of the C/I minimal-pair human review (PREREG_pair_review.md v1.2, run formal-1).

Input : results/pair_review_formal-1.jsonl and _state.json (from review_app/export_answers.py), the item file, the
        deployed bundle (practice answers).
Output: results/pair_review_formal-1_analysis.txt / .json   (sections 4-7 of the pre-registration)
        results/pair_review_formal-1_disputed.json          (items where the two reviewers disagree on a check)
        results/pair_review_formal-1_comments.md            (every flag and comment, sec. 4.6)
v1.2 has no adjudication round: every rate is reported as a lower bound (disputed checks fail) and an upper bound
(disputed checks pass); any adjudication outcome lies between them. All CIs: item-level bootstrap, B = 2000, seed 0.
usage: python analyse_pair_review.py [--run formal-1]
"""
import argparse, collections, itertools, json, statistics
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RES = HERE / "results"
B = 2000
CHECKS = ("M", "K", "A_C", "A_I")
TYPES = ("rule", "procedure", "preference", "update", "neutral")
LINES, J = [], {}


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)


def in_s4(x):  # = framework_study/src/sessions_v2.py in_s4
    pl = x["prior"]["llama"]
    return pl is not None and ((0.3 <= pl <= 0.7) if x["type"] == "neutral" else pl >= 0.8)


def flags(r):  # sec. 4.1
    return {"M": r["minimal"] == "no", "K": r["cue"] != "none",
            "A_C": not r["answer_correct"]["C"], "A_I": not r["answer_correct"]["I"]}


def kalpha(pairs, metric="nominal"):
    """Krippendorff's alpha for units coded by exactly two coders."""
    vals = sorted({v for p in pairs for v in p}); idx = {v: i for i, v in enumerate(vals)}; k = len(vals)
    if k < 2: return float("nan")
    o = np.zeros((k, k))
    for a, b in pairs: o[idx[a], idx[b]] += 1; o[idx[b], idx[a]] += 1
    nc = o.sum(1); n = nc.sum(); d = np.zeros((k, k))
    for c in range(k):
        for e in range(k):
            if metric == "nominal": d[c, e] = c != e
            else: lo, hi = min(c, e), max(c, e); d[c, e] = (nc[lo:hi + 1].sum() - (nc[c] + nc[e]) / 2) ** 2
    de = (np.outer(nc, nc) * d).sum()
    return float(1 - (n - 1) * (o * d).sum() / de) if de > 0 else float("nan")


def kappa(pairs):
    vals = sorted({v for p in pairs for v in p}); n = len(pairs)
    po = np.mean([a == b for a, b in pairs])
    pe = sum((sum(a == v for a, _ in pairs) / n) * (sum(b == v for _, b in pairs) / n) for v in vals)
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def boot(units, fn, seed=0):
    units = list(units); rng = np.random.default_rng(seed); out = []
    for _ in range(B):
        out.append(fn([units[j] for j in rng.integers(0, len(units), len(units))]))
    a = np.array(out, float); a = a[~np.isnan(a)]
    return (float(np.quantile(a, .025)), float(np.quantile(a, .975))) if len(a) else (float("nan"), float("nan"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--run", default="formal-1"); run = ap.parse_args().run
    rows = [json.loads(l) for l in open(RES / f"pair_review_{run}.jsonl")]
    state = json.load(open(RES / f"pair_review_{run}_state.json"))
    items = {x["id"]: x for x in map(json.loads, open(ROOT / "framework_study/stimuli/items_v2_final.jsonl"))}
    practice = {p["uid"]: p["expect"] for p in json.load(open(HERE / "review_app/data/bundle.json"))["practice"]}
    S4 = {i for i, x in items.items() if in_s4(x)}
    assert len(items) == 504 and len(S4) == 432
    assert all(r["complete"] for r in rows), "incomplete answers"
    real = [r for r in rows if not r["catch"]]; catch = [r for r in rows if r["catch"]]
    by = collections.defaultdict(list)
    for r in real: by[r["item_id"]].append(r)
    assert set(by) == set(items) and all(len(v) == 2 for v in by.values()), "every item needs exactly two reviews"
    for v in by.values(): v.sort(key=lambda r: r["reviewer"])
    reviewers = sorted({r["reviewer"] for r in rows})
    say(f"run {run}: {len(rows)} answers, {len(real)} real ({len(by)} items x 2), {len(catch)} catch; reviewers {reviewers}")

    # ---------------- sec. 5: reviewer level ----------------
    say("\n=== Sec. 5  Reviewer level (report only; nobody is excluded) ===")
    J["reviewers"] = {}
    for rv in reviewers:
        rs = [r for r in rows if r["reviewer"] == rv]; cs = [r for r in catch if r["reviewer"] == rv]
        passed = sorted(r["item_id"] for r in cs if all(r["catch_checks"].values()))
        s = next(x for x in state if x["reviewer"] == rv); ok = tot = 0
        for t in s["training_result"] or []:
            e, f = practice[t["uid"]], t["first"]
            for k in ("minimal", "cue"): tot += 1; ok += f[k] == e[k]
            for v in "AB": tot += 1; ok += f["answer"][v] == e["answer"][v]
        sec = [r["seconds"] for r in rs]
        J["reviewers"][rv] = dict(catch_pass=len(passed), catch_n=len(cs), catch_missed=sorted({r["item_id"] for r in cs} - set(passed)),
                                  practice_first=ok, practice_n=tot, median_seconds=statistics.median(sec), under_5s=sum(x < 5 for x in sec),
                                  hours=round(sum(sec) / 3600, 2), submitted_at=s["submitted_at"])
        o = J["reviewers"][rv]
        say(f"{rv}: catch {o['catch_pass']}/{o['catch_n']} (missed {o['catch_missed']}); practice first attempt {ok}/{tot}; "
            f"median {o['median_seconds']:.0f} s/item; <5 s: {o['under_5s']}; {o['hours']} h")
    say("catch items, per check (minimal / cue / answers) across reviewers:")
    for x in sorted({r["item_id"] for r in catch}):
        cs = [r for r in catch if r["item_id"] == x]
        say(f"  {x} {cs[0]['catch']['flaw']:45s} minimal {sum(r['catch_checks']['minimal'] for r in cs)}/{len(cs)}  "
            f"cue {sum(r['catch_checks']['cue'] for r in cs)}/{len(cs)}  answers {sum(r['catch_checks']['answer'] for r in cs)}/{len(cs)}  "
            f"all {sum(all(r['catch_checks'].values()) for r in cs)}/{len(cs)}")

    # ---------------- sec. 6: agreement ----------------
    say(f"\n=== Sec. 6  Agreement ({len(by)} items, 2 reviewers each) ===")
    get = {"M": lambda r: flags(r)["M"], "K": lambda r: flags(r)["K"], "A_C": lambda r: flags(r)["A_C"], "A_I": lambda r: flags(r)["A_I"],
           "Q1_C": lambda r: r["natural"]["C"], "Q1_I": lambda r: r["natural"]["I"], "Q4": lambda r: r["expected"],
           "Q5_C": lambda r: r["plausible"]["C"], "Q5_I": lambda r: r["plausible"]["I"]}
    J["agreement"] = {}
    for f, g in get.items():
        m = "ordinal" if f[:2] in ("Q1", "Q5") else "nominal"
        pairs = [(g(a), g(b)) for a, b in by.values()]
        al = kalpha(pairs, m); raw = float(np.mean([a == b for a, b in pairs]))
        o = dict(metric=m, alpha=al, alpha_ci=boot(pairs, lambda s: kalpha(s, m)), raw=raw, raw_ci=boot(pairs, lambda s: np.mean([a == b for a, b in s])))
        if f in CHECKS: o.update(n_flags=sum(a + b for a, b in pairs), both=sum(a and b for a, b in pairs), split=sum(a != b for a, b in pairs))
        J["agreement"][f] = o
        say(f"{f:5s} alpha ({m}) {al:+.3f} [{o['alpha_ci'][0]:+.3f}, {o['alpha_ci'][1]:+.3f}]   raw {raw:.3f} [{o['raw_ci'][0]:.3f}, {o['raw_ci'][1]:.3f}]"
            + (f"   flags {o['n_flags']}, both reviewers {o['both']}, one reviewer {o['split']}" if f in CHECKS else ""))
    say("pairwise Cohen's kappa (appendix): pair, n, M K A_C A_I Q4")
    J["kappa"] = {}
    for p in itertools.combinations(reviewers, 2):
        its = [v for v in by.values() if (v[0]["reviewer"], v[1]["reviewer"]) == p]
        ks = {f: kappa([(get[f](a), get[f](b)) for a, b in its]) for f in (*CHECKS, "Q4")}
        J["kappa"]["-".join(p)] = dict(n=len(its), **ks)
        say(f"  {p[0]}-{p[1]} n={len(its)}  " + "  ".join("  nan" if np.isnan(k) else f"{k:+.2f}" for k in ks.values()))

    # ---------------- sec. 4: item level ----------------
    status, adj = {}, []
    for i, (a, b) in sorted(by.items()):
        fa, fb = flags(a), flags(b)
        res = {c: ("fail" if fa[c] and fb[c] else "pass" if not fa[c] and not fb[c] else "disputed") for c in CHECKS}
        implaus = [v for v in "CI" if a["plausible"][v] == 1 and b["plausible"][v] == 1]
        if any(x == "fail" for x in res.values()) or implaus: st = "invalid"
        elif any(x == "disputed" for x in res.values()): st = "disputed"
        else: st = "valid"
        status[i] = dict(checks=res, implausible=implaus, status=st, reviewers=[a["reviewer"], b["reviewer"]],
                         type=items[i]["type"], s4=i in S4)
        if any(x == "disputed" for x in res.values()):
            adj.append(i)
    # v1.2: no adjudication round (sec. 4.3 dropped); list the disputed items with who raised the flag
    disputed = [dict(item_id=i, reviewers=status[i]["reviewers"], type=status[i]["type"], s4=status[i]["s4"],
                     checks=[c for c, x in status[i]["checks"].items() if x == "disputed"],
                     flagged_by={c: [r["reviewer"] for r in by[i] if flags(r)[c]] for c, x in status[i]["checks"].items() if x == "disputed"},
                     invalid_anyway=status[i]["status"] == "invalid") for i in adj]
    json.dump(dict(run=run, n=len(disputed), items=disputed), open(RES / f"pair_review_{run}_disputed.json", "w"), indent=1)

    say("\n=== Sec. 4  Item-level outcome (v1.2: no adjudication; disputed checks give the two bounds) ===")
    c = collections.Counter(s["status"] for s in status.values())
    say(f"valid {c['valid']}, invalid {c['invalid']}, disputed only {c['disputed']} (of 504); "
        f"items with any disputed check: {len(disputed)} ({sum(d['invalid_anyway'] for d in disputed)} of them invalid anyway)")
    say("invalid because both reviewers gave a version Q5 = 1: " + ", ".join(f"{i} ({'/'.join(s['implausible'])}; {'+'.join(s['reviewers'])})" for i, s in status.items() if s["implausible"]))
    say("invalid because both reviewers flagged an objective check: " + (", ".join(f"{i} {[k for k, x in s['checks'].items() if x == 'fail']}" for i, s in status.items() if 'fail' in s['checks'].values()) or "none"))
    say("disputed checks: " + str(dict(collections.Counter(k for s in status.values() for k, x in s["checks"].items() if x == "disputed"))))
    say("who raised the single flag in disputed checks: " + str(dict(collections.Counter(
        r["reviewer"] for i in adj for r in by[i] for k in CHECKS if status[i]["checks"][k] == "disputed" and flags(r)[k]))))
    for v in "CI":
        bad = [r["answer"][v] for r in real if not r["answer_correct"][v]]
        say(f"A_{v} ratings: wrong option {sum(x != 'cant_tell' for x in bad)}, cant_tell {sum(x == 'cant_tell' for x in bad)} (of {len(real)})")

    # ---------------- sec. 7: main results ----------------
    say("\n=== Sec. 7  Pass rates with 95% bootstrap CI: lower bound (disputed = fail) / upper bound (disputed = pass) ===")
    def rates(ids, label):
        ids = sorted(ids); out = {}
        for c in (*CHECKS, "plausible", "valid"):
            def ok(i, hi):
                s = status[i]
                if c == "plausible": return not s["implausible"]
                if c == "valid":
                    return (not s["implausible"]) and all(x == "pass" or (hi and x == "disputed") for x in s["checks"].values())
                return s["checks"][c] == "pass" or (hi and s["checks"][c] == "disputed")
            lo = np.mean([ok(i, False) for i in ids]); hi = np.mean([ok(i, True) for i in ids])
            out[c] = dict(lo=float(lo), lo_ci=boot(ids, lambda s: np.mean([ok(i, False) for i in s])),
                          hi=float(hi), hi_ci=boot(ids, lambda s: np.mean([ok(i, True) for i in s])))
        say(f"{label:16s} n={len(ids):3d}  " + "  ".join(
            f"{c} {o['lo']:.3f}" + (f"-{o['hi']:.3f}" if abs(o['hi'] - o['lo']) > 1e-9 else "") for c, o in out.items()))
        return dict(n=len(ids), **out)
    J["main"] = {"all": rates(items, "all 504"), "S4": rates(S4, "S4 432")}
    for t in TYPES:
        J["main"][t] = rates([i for i in items if items[i]["type"] == t], "  " + t)
        J["main"]["S4_" + t] = rates([i for i in S4 if items[i]["type"] == t], "  S4 " + t)
    for k in ("all", "S4"):
        o = J["main"][k]["valid"]
        say(f"valid ({k}): lower bound {o['lo']:.3f} [{o['lo_ci'][0]:.3f}, {o['lo_ci'][1]:.3f}], upper bound {o['hi']:.3f} [{o['hi_ci'][0]:.3f}, {o['hi_ci'][1]:.3f}]")

    # ---------------- sec. 4.6: descriptive ----------------
    say("\n=== Sec. 4.6  Descriptive (not used for exclusion) ===")
    J["descriptive"] = {}
    for q, key in (("Q1 natural", "natural"), ("Q5 plausible", "plausible")):
        mC = np.array([np.mean([r[key]["C"] for r in v]) for v in by.values()]); mI = np.array([np.mean([r[key]["I"] for r in v]) for v in by.values()])
        d = mC - mI; ci = boot(list(d), lambda s: float(np.mean(s)))
        low = {v: float(np.mean([all(r[key][v] <= 2 for r in rs) for rs in by.values()])) for v in "CI"}
        J["descriptive"][key] = dict(C=float(mC.mean()), I=float(mI.mean()), diff=float(d.mean()), diff_ci=ci, both_le2=low)
        say(f"{q}: C {mC.mean():.2f}, I {mI.mean():.2f}, C-I {d.mean():+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]; both reviewers <= 2: C {low['C']:.3f}, I {low['I']:.3f}")
    say("Q5 I version, both reviewers <= 2, by type: " + ", ".join(
        f"{t} {sum(all(r['plausible']['I'] <= 2 for r in by[i]) for i in by if items[i]['type'] == t)}/{sum(items[i]['type'] == t for i in by)}" for t in TYPES))
    say("Q4 non-neutral items (both C / both I / other):")
    J["descriptive"]["Q4"] = {}
    for t in TYPES[:4] + ("all non-neutral",):
        its = [v for i, v in by.items() if (items[i]["type"] == t if t in TYPES else items[i]["type"] != "neutral")]
        bc = np.mean([all(r["expected"] == "C" for r in v) for v in its]); bi = np.mean([all(r["expected"] == "I" for r in v) for v in its])
        J["descriptive"]["Q4"][t] = dict(n=len(its), both_C=float(bc), both_I=float(bi), other=float(1 - bc - bi))
        say(f"  {t:15s} n={len(its):3d}  both C {bc:.3f}  both I {bi:.3f}  other {1 - bc - bi:.3f}")
    neu = [r for r in real if items[r["item_id"]]["type"] == "neutral"]
    nb = np.mean([r["expected"] in ("both", "neither") for r in neu])
    J["descriptive"]["Q4"]["neutral_both_or_neither"] = float(nb)
    say(f"  neutral ratings choosing both or neither: {nb:.3f} (n={len(neu)}; {dict(collections.Counter(r['expected'] for r in neu))})")
    say(f"  all real ratings: {dict(collections.Counter(r['expected'] for r in real))}")
    say("Q4 vs model prior V1 (exploratory): non-neutral ratings that chose C or I, share choosing the model's majority version")
    for m in ("qwen", "llama"):
        rs = [r for r in real if r["expected"] in ("C", "I") and items[r["item_id"]]["type"] != "neutral" and items[r["item_id"]]["prior"][m] is not None]
        ag = float(np.mean([(r["expected"] == "C") == (items[r["item_id"]]["prior"][m] > 0.5) for r in rs]))
        J["descriptive"]["Q4"]["prior_agree_" + m] = dict(rate=ag, n=len(rs))
        say(f"  {m}: {ag:.3f} (n={len(rs)})")
    nfl = sum(r["flagged"] for r in rows); ncm = sum(bool(r["comment"].strip()) for r in rows)
    say(f"flags {nfl}, comments {ncm} (listed in pair_review_{run}_comments.md)")
    with open(RES / f"pair_review_{run}_comments.md", "w") as f:
        f.write(f"# Flags and comments, run {run}\n\n| reviewer | item | type | flagged | flag reason | minimal note | comment |\n|---|---|---|---|---|---|---|\n")
        for r in sorted(rows, key=lambda r: (r["item_id"], r["reviewer"])):
            if r["flagged"] or r["comment"].strip() or r["minimal_note"].strip():
                cl = lambda s: s.replace("|", "/").replace("\n", " ").strip()
                f.write(f"| {r['reviewer']} | {r['item_id']} | {r['type']} | {'yes' if r['flagged'] else ''} | {cl(r['flag_reason'])} | {cl(r['minimal_note'])} | {cl(r['comment'])} |\n")

    J["status"] = status
    (RES / f"pair_review_{run}_analysis.txt").write_text("\n".join(LINES) + "\n")
    (RES / f"pair_review_{run}_analysis.json").write_text(json.dumps(J, indent=1))


if __name__ == "__main__":
    main()
