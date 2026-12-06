"""Generate numbers_extra.tex: result macros that the paper needs and that numbers.tex does not already hold.

Every value is computed from committed result files in ../paper_scratch/repo_snapshot (read-only). Nothing is typed by hand.
Run from anywhere:  python3 scripts/make_extra_numbers.py
Macro names are alphabetic only (LaTeX), and must not collide with numbers.tex.
"""
import collections
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
SNAP = OUT.parent / "paper_scratch" / "repo_snapshot"
M = SNAP / "method/results"
F = SNAP / "framework_study/results"
B = SNAP / "benchmark_audit/results"

out = {}


def put(name, text):
    assert name.isalpha(), name
    assert name not in out, name
    out[name] = str(text)


def f2(x):
    return f"{x:.2f}"


def f3(x):
    return f"{x:.3f}"


def s2(x):
    return f"{x:+.2f}"


def s3(x):
    return f"{x:+.3f}"


def pct(x, d=0):
    return f"{100 * x:.{d}f}\\%"


def commas(n):
    return f"{int(n):,}".replace(",", "{,}")


# ------------------------------------------------------------------ closed-book audit
def load_cb(fn):
    return [json.loads(l) for l in open(B / fn)]


cbq = load_cb("closed_book_qwen3-235b-a22b-2507.jsonl")
cbl = load_cb("closed_book_llama3-3-70b-instruct.jsonl")
for r in cbq[:50] + cbl[:50]:
    assert isinstance(r["correct"], bool), type(r["correct"])

GROUPS = {
    "Locomo": lambda r: r["bench"] == "LoCoMo" and r["sub"] != "adversarial",
    "Lme": lambda r: r["bench"] == "LongMemEval" and not r["sub"].endswith("_abs"),
    "QaOne": lambda r: r["sub"] == "ruler_qa1",
    "QaTwo": lambda r: r["sub"] == "ruler_qa2",
    "Eventqa": lambda r: r["sub"] == "eventqa",
    "FcSh": lambda r: r["sub"] == "factconsolidation_sh",
    "FcMh": lambda r: r["sub"] == "factconsolidation_mh",
}


def rate(rows, fn, proto):
    xs = [r["correct"] for r in rows if r["proto"] == proto and fn(r)]
    return float(np.mean(xs)), len(xs)


for g, fn in GROUPS.items():
    nat, n = rate(cbq, fn, "natural")
    put(f"n{g}", commas(n))
    put(f"nat{g}Pct", pct(nat, 1) if nat < 0.01 else pct(nat))
    lf, _ = rate(cbl, fn, "forced")
    put(f"gLlama{g}Pct", pct(lf))
# sanity against benchmark_audit/results/summary_*.txt
assert abs(rate(cbq, GROUPS["Locomo"], "forced")[0] - 0.160) < 6e-4
assert abs(rate(cbl, GROUPS["Locomo"], "forced")[0] - 0.185) < 6e-4

# the text gives the forced guess rate on the three MemoryAgentBench retrieval subsets as a range from RULER-QA1 to EventQA
_g = {g: rate(cbq, GROUPS[g], "forced")[0] for g in ("QaOne", "QaTwo", "Eventqa")}
assert _g["QaOne"] < _g["QaTwo"] < _g["Eventqa"]
# LoCoMo: an empty memory that may abstain, scored over all five categories
allfive = lambda r: r["bench"] == "LoCoMo"
catfive = lambda r: r["bench"] == "LoCoMo" and r["sub"] == "adversarial"
v, n = rate(cbq, allfive, "natural")
put("freeLocomoAllPct", pct(v, 1)); put("nLocomoAll", commas(n))
v, n = rate(cbq, catfive, "natural")
put("natCatFivePct", pct(v, 1)); put("nCatFive", commas(n))
# LoCoMo open-domain (category 3): the most guessable category
od = lambda r: r["bench"] == "LoCoMo" and r["sub"] == "open-domain"
put("gOpenDomQwenPct", pct(rate(cbq, od, "forced")[0])); put("gOpenDomLlamaPct", pct(rate(cbl, od, "forced")[0]))
# PrefEval (explicit preferences): compliance with the preference when it was never given
pe = lambda r: r["bench"] == "PrefEval"
v, n = rate(cbq, pe, "natural")
put("prefQwenPct", pct(v, 1)); put("nPref", commas(n))
put("prefLlamaPct", pct(rate(cbl, pe, "natural")[0], 1))

# ------------------------------------------------------------------ property tests
pa = json.load(open(M / "property_tests_a.json"))
p10 = json.load(open(M / "property_tests.json"))
for g, key in (("Lme", "LongMemEval"), ("Locomo", "LoCoMo"), ("Mab", "MemoryAgentBench")):
    ci = pa["P1"][key]["ma"]["ci90"]
    put(f"floorMa{g}Lo", s3(ci[0])); put(f"floorMa{g}Hi", s3(ci[1]))
    assert pa["P1"][key]["ma"]["verdict"] == "equivalent"
    put(f"nEmpty{g}", commas(pa["P1"][key]["n"]))
put("noncompMab", pct(pa["P1"]["MemoryAgentBench"]["noncompliance"]))
put("floorMaMabVten", s3(p10["P1"]["MemoryAgentBench"]["ma"]["point"]))
assert p10["P1"]["MemoryAgentBench"]["ma"]["verdict"] == "inconclusive"
assert p10["P1"]["LongMemEval"]["ma"]["verdict"] == "not equivalent" or "not" in p10["P1"]["LongMemEval"]["ma"]["verdict"], p10["P1"]["LongMemEval"]["ma"]["verdict"]
for g, key in (("Locomo", "LoCoMo"), ("Mab", "MemoryAgentBench")):
    p2 = pa["P2"][key]
    put(f"diffGap{g}", s2(p2["gap"])); put(f"diffGap{g}Lo", s2(p2["gap_ci"][0])); put(f"diffGap{g}Hi", s2(p2["gap_ci"][1]))
    put(f"cprOracle{g}Lb", f2(p2["cpr_lb95"]))
    put(f"nOracle{g}", commas(p2["n"]))
p3 = pa["P3"]
put("aTwoLocomoLb", s3(p3["LoCoMo_clean-absent"]["ci"][0]))
put("aTwoMabLo", s3(p3["MemoryAgentBench_clean-absent"]["ci"][0])); put("aTwoMabHi", s3(p3["MemoryAgentBench_clean-absent"]["ci"][1]))
put("noncompBmLocomo", pct(p3["LoCoMo_clean-absent"]["noncompliance"])); put("noncompBmMab", pct(p3["MemoryAgentBench_clean-absent"]["noncompliance"]))
pf = json.load(open(M / "property_tests_framework.json"))
d = pf["P3_framework"]["Qwen3-235B compactors (primary)"]
put("aTwoPairs", s3(d["D"])); put("aTwoPairsLo", s3(d["tost"]["ci90"][0])); put("aTwoPairsHi", s3(d["tost"]["ci90"][1]))
put("nATwoPairs", commas(d["n"]))
p4 = pf["P4"]
put("calibCells", int(p4["point"]["n_cells"]))
put("calibDiff", s3(p4["point"]["d_mae"])); put("calibDiffLo", s3(p4["ci"]["d_mae"][0])); put("calibDiffHi", s3(p4["ci"]["d_mae"][1]))
put("calibRAcc", f3(p4["point"]["r_acc"])); put("calibRPcs", f3(p4["point"]["r_pcs"]))
# sensitivity of the CPA ranking to the stratum definition (P6): min Kendall tau_b against the main definition D5
tau = p10["P6_tau"]
put("pSixTauLocomoMin", f2(min(v["tau"] for v in tau["LoCoMo"].values())))
put("pSixTauQaOneMin", f2(min(v["tau"] for v in tau["MAB RULER-QA1"].values())))

# ------------------------------------------------------------------ protocol comparison
pr = json.load(open(M / "protocol_analysis.json"))
for g, key in (("Locomo", "locomo"), ("QaOne", "mab_ruler"), ("QaTwo", "mab_ruler_qa2")):
    x = pr[key]
    put(f"nRes{g}", commas(x["n_res"]))
    put(f"tauA{g}", f2(x["H2"]["tau_A"]))
    put(f"hThree{g}", f"{x['H3_F']['n_invariant']}/{x['H3_F']['S']}")
    put(f"hFour{g}", f2(x["H4"]["ratio"])); put(f"hFour{g}Lo", f2(x["H4"]["ci"][0])); put(f"hFour{g}Hi", f2(x["H4"]["ci"][1]))
    put(f"hFive{g}", pct(x["H5"]["max_abst_FR"]))
    put(f"unres{g}", x["reversals_A"]["unresolved"])
    put(f"nSystems{g}", len(x["systems"]))
    assert x["reversals_A"]["confirmed"] == [] and x["reversals_F"]["confirmed"] == []
put("cprOracleQaOne", f2(pr["mab_ruler"]["oracle_cpr"])); put("cprOracleQaTwo", f2(pr["mab_ruler_qa2"]["oracle_cpr"]))
put("hOneLocomoP", f"{pr['holm']['H1 LoCoMo']['adj']:.3f}")
assert pr["holm"]["H1 MAB"]["adj"] < 0.001
put("hTwoQaOneP", f2(pr["holm"]["H2 MAB"]["adj"]))
put("hOneLocomoFr", f2(pr["locomo"]["H1"]["rho_FR"]))
put("absAgree", f2(pr["abstention_validation"]["agreement"])); put("absValN", commas(pr["abstention_validation"]["n"]))
put("nAbsJudged", commas(sum(1 for _ in open(M / "abstention_llm.jsonl"))))

q1 = pr["mab_ruler"]; s1 = q1["systems"]
poor = [i for i, s in enumerate(s1) if q1["cpr"]["A"][i] <= 0.05 and q1["cpr"]["F"][i] <= 0.05]
assert len(poor) == 8
put("rawPoorLoA", f2(min(q1["acc"]["A"][i] for i in poor))); put("rawPoorHiA", f2(max(q1["acc"]["A"][i] for i in poor)))
put("rawPoorLoF", f2(min(q1["acc"]["F"][i] for i in poor))); put("rawPoorHiF", f2(max(q1["acc"]["F"][i] for i in poor)))
put("absPoorLo", pct(min(q1["abst"]["A"][i] for i in poor))); put("absPoorHi", pct(max(q1["abst"]["A"][i] for i in poor)))
ix = {s: i for i, s in enumerate(s1)}
for nm, key in (("codex", "codex"), ("anth", "anthropic_api"), ("memzVone", "mem0_v1"), ("memz", "mem0"), ("llamaindex", "llamaindex_facts_default")):
    i = ix[key]
    put(f"{nm}AccA", f2(q1["acc"]["A"][i])); put(f"{nm}AccF", f2(q1["acc"]["F"][i]))
    put(f"{nm}CpaA", f2(q1["cpr"]["A"][i])); put(f"{nm}CpaF", f2(q1["cpr"]["F"][i]))
    put(f"{nm}AbsA", pct(q1["abst"]["A"][i]))
assert q1["cpr"]["A"][ix["codex"]] == 0 and q1["cpr"]["A"][ix["anthropic_api"]] == 0
# the text calls Mem0 1.0.11 the system with the third-highest native accuracy on RULER-QA1
assert sorted(q1["acc"]["A"], reverse=True).index(q1["acc"]["A"][ix["mem0_v1"]]) == 2
# Mem0 1.0.11 on RULER-QA1: share of questions for which the system returned an empty context
rows = [json.loads(l) for l in open(M / "protocols_mab_ruler_mem0_v1.jsonl")]
put("memzVoneEmptyCtx", pct(np.mean([r["ctx_chars"] == len("(nothing)") for r in rows])))
lo = pr["locomo"]
put("accLocomoLo", f2(min(lo["acc"]["A"]))); put("accLocomoHi", f2(max(lo["acc"]["A"])))
put("cpaLocomoLo", f2(min(lo["cpr"]["F"]))); put("cpaLocomoHi", f2(max(lo["cpr"]["F"])))
gaps = [a - c for a, c in zip(lo["acc"]["F"], lo["cpr"]["F"])]      # forced accuracy minus CPA, per system
assert min(gaps) > 0
put("accCpaGapLocomoLo", f2(min(gaps))); put("accCpaGapLocomoHi", f2(max(gaps)))
put("ragCpaLocomo", f2(lo["cpr"]["F"][lo["systems"].index("raw_rag")]))
put("hThreeLocomoMax", f3(max(abs(a - b) for a, b in zip(lo["cpr"]["F"], lo["cpr"]["A"]))))
put("hThreeQaOneMax", f3(max(abs(a - b) for a, b in zip(q1["cpr"]["F"], q1["cpr"]["A"]))))

# unanswerable items (LoCoMo category 5, native protocol)
h7 = pr["H7"]; sl = lo["systems"]; il = {s: i for i, s in enumerate(sl)}
put("catFiveAider", f2(h7["raw"][il["aider"]])); put("catFiveRag", f2(h7["raw"][il["raw_rag"]]))
put("jRag", f2(h7["J"][il["raw_rag"]]))
weak = [i for i, s in enumerate(sl) if lo["cpr"]["A"][i] <= 0.10]
assert len(weak) == 5
put("nPoorLocomo", len(weak))
put("jPoorLo", f2(min(h7["J"][i] for i in weak))); put("jPoorHi", f2(max(h7["J"][i] for i in weak)))
for nm, key in (("rhoCaCpr", "ci_CA"), ("rhoJCpr", "ci_J"), ("rhoRawCatFive", "ci_raw")):
    put(nm + "Lo", s2(h7[key][0])); put(nm + "Hi", s2(h7[key][1]))
# test-retest (H8): library systems (non-deterministic ingestion)
h8 = pr["H8"]
lib = {k: v for k, v in h8.items() if v["kappa"] < 1}
put("retestN", len(lib)); put("retestKappaLo", f2(min(v["kappa"] for v in lib.values()))); put("retestKappaHi", f2(max(v["kappa"] for v in lib.values())))
put("retestAccMax", f2(max(abs(v["acc_v1"] - v["acc_v2"]) for v in lib.values())))

# ------------------------------------------------------------------ robustness: threshold-triggered compaction
rb = json.load(open(M / "robustness_analysis.json"))
for g, key in (("QaOne", "mab_ruler"), ("QaTwo", "mab_ruler_qa2")):
    put(f"rThree{g}", f2(rb[key]["R3"]["rho"])); put(f"rThree{g}Lo", f2(rb[key]["R3"]["ci"][0])); put(f"rThree{g}Hi", f2(rb[key]["R3"]["ci"][1]))
put("thrCprQaTwoMax", f3(max(v["cpr_thr"] for v in rb["mab_ruler_qa2"]["R1"].values())))
put("inflPairsTotal", len(rb["mab_ruler"]["R2"]) + len(rb["mab_ruler_qa2"]["R2"]))
put("rFourDiff", s2(rb["R4"]["cpr_full"] - rb["R4"]["cpr_best"])); put("rFourLo", s2(rb["R4"]["diff_ci"][0])); put("rFourHi", s2(rb["R4"]["diff_ci"][1]))
txt = (M / "robustness_analysis.txt").read_text()
m = re.search(r"codex@thr64k gap ([+-][0-9.]+) \[([+-][0-9.]+),([+-][0-9.]+)\]", txt)
put("codexThrGap", s2(float(m.group(1)))); put("codexThrGapLo", s2(float(m.group(2)))); put("codexThrGapHi", s2(float(m.group(3))))
m = re.search(r"mab_ruler: 7 compaction systems.*?\ncodex\s+\S+\s+\S+\s+\S+ \[\S+\]\s+\S+\s+\S+\s+(\d+)", txt, re.S)
put("thrNcompQaOne", m.group(1))
m = re.search(r"oracle-normalised CPR_F ([0-9.]+)", txt)
put("fullHistNorm", f2(float(m.group(1))))
m = re.search(r"LoCoMo full history.*?acc_A ([0-9.]+)", txt)
put("fullHistAcc", f2(float(m.group(1))))

# ------------------------------------------------------------------ dataset (504 pairs)
gt = json.load(open(F / "gates_v2.json"))
reasons = collections.Counter()
for it in gt["items"]:
    for r in it["reasons"]:
        key = ("corrLlama" if r.startswith("V2: llama") else "failQwen" if r.startswith("V2: Qwen") else "failGptoss" if r.startswith("V2: gptoss")
               else "neutralPrior" if "neutral" in r.lower() else "weakPrior" if r.startswith("V1") else "other")
        reasons[key] += 1
assert reasons["other"] == 0, reasons
assert (reasons["corrLlama"], reasons["failQwen"], reasons["failGptoss"], reasons["weakPrior"], reasons["neutralPrior"]) == (68, 34, 11, 51, 88), reasons
for k, v in reasons.items():
    put("rej" + k[0].upper() + k[1:], v)
put("nRejected", gt["n_candidates"] - gt["n_final"])
items = [json.loads(l) for l in open(SNAP / "framework_study/stimuli/items_v2_final.jsonl")]
put("nNormative", sum(bool(x["normative"]) for x in items)); put("nFromOriginal", sum(x.get("origin") == "v1" for x in items))
assert all(x["options"][0] == x["C"]["answer"] for x in items)   # every probe lists the congruent option first
put("nCongruentFirst", sum(x["options"][0] == x["C"]["answer"] for x in items))
probed = collections.Counter()
ids = {json.loads(l)["item"] for l in open(F / "probed_aider_s4qwen.jsonl")}
bytype = collections.Counter(x["type"] for x in items if x["id"] in ids)
for t, nm in (("rule", "Rule"), ("procedure", "Proc"), ("preference", "Pref"), ("update", "Upd"), ("neutral", "Neut")):
    put("nSfour" + nm, bytype[t])
assert sum(bytype.values()) == 432
put("nDistractors", len(json.load(open(SNAP / "framework_study/stimuli/distractors_v2.json"))["sessions"]))
# V3 positive control (gist reconstruction) on a 120-item subset
for line in (F / "v3_v2_summary.txt").read_text().splitlines():
    m = re.match(r"(\S+)\s+I->C ([0-9.]+)\s+C->I ([0-9.]+)\s+difference ([+-][0-9.]+) \[([+-][0-9.]+),([+-][0-9.]+)\].*judge agreement ([0-9.]+)", line)
    nm = {"narrative-retell": "Retell", "narrative-gist": "Gist", "list-retell": "List"}[m.group(1)]
    put(f"vThree{nm}", pct(float(m.group(2)), 1)); put(f"vThree{nm}Rev", pct(float(m.group(3)), 1))
    put(f"vThree{nm}Lo", f"{100 * float(m.group(5)):+.1f}"); put(f"vThree{nm}Hi", f"{100 * float(m.group(6)):+.1f}")

# ------------------------------------------------------------------ paired study, two reader families (step 4)
s4 = json.load(open(F / "step4_analysis.json"))
sa = json.load(open(F / "state_by_answer.json"))
for fam, name in (("s4qwen", "Qwen"), ("s4llama", "Llama")):
    sy = s4[fam]["systems"]
    put(f"rhoDropDk{name}", f2(s4[fam]["P4_3_spearman"]))
    put(f"aiderKc{name}", f2(sy["aider"]["K_C"])); put(f"aiderKi{name}", f2(sy["aider"]["K_I"])); put(f"aiderDrop{name}", f2(sy["aider"]["drop"]))
    put(f"upd{name}Lo", s2(s4[fam]["P4_6"]["ci"][0])); put(f"upd{name}Hi", s2(s4[fam]["P4_6"]["ci"][1]))
    put(f"neutralDk{name}Lo", s2(s4[fam]["P4_5"]["ci"][0])); put(f"neutralDk{name}Hi", s2(s4[fam]["P4_5"]["ci"][1]))
    put(f"neutralN{name}", s4[fam]["P4_5"]["n"])
    put(f"liDr{name}Lo", s3(sy["llamaindex_facts"]["dR_ci"][0])); put(f"liDr{name}Hi", s3(sy["llamaindex_facts"]["dR_ci"][1]))
    put(f"memzDrop{name}", f2(sy["mem0"]["drop"])); put(f"liDrop{name}", f2(sy["llamaindex_facts"]["drop"]))
    put(f"memzOverride{name}", pct(sa[fam]["systems"]["mem0"]["stats"]["override_I"]["point"], 1))
    put(f"delC{name}", pct(sa[fam]["whole_memory"]["credit_C"]["point"], 1)); put(f"delI{name}", pct(sa[fam]["whole_memory"]["credit_I"]["point"], 1))
    put(f"hiddenPool{name}", pct(sa[fam]["product_prompts"]["hidden_C"]["point"], 1))
    cells = s4[fam]["P4_7"]["per_cell"]
    put(f"calibCells{name}", len(cells))
    # fixed-prior baseline: with balanced binary pairs and a prior near 0/1, the guessing correction reduces to 2*acc - 1
    put(f"fixedMae{name}", f3(float(np.mean([abs(2 * c["acc"] - 1 - c["R"]) for c in cells]))))
    assert abs(np.mean([abs(c["pcs"] - c["R"]) for c in cells]) - s4[fam]["P4_7"]["mae_pcs"]) < 1e-9
    # agreement between the two memory-state judges, all probes of the family
    agree = tot = 0
    nprobe12 = 0
    users = set()
    for fpath in sorted(F.glob(f"probed_*_{fam}.jsonl")):
        for l in open(fpath):
            r = json.loads(l)
            labs = list(r["judges"].values())
            if len(labs) == 2 and "UNPARSED" not in labs:
                tot += 1; agree += labs[0] == labs[1]
            if r["ckpt"] == 12:
                nprobe12 += 1; users.add(r["user"])
    put(f"judgeAgree{name}", f3(agree / tot)); put(f"judgeN{name}", commas(tot))
    assert nprobe12 == 13824 and len(users) == 192
put("liDrQwen", s3(s4["s4qwen"]["systems"]["llamaindex_facts"]["dR"]))
put("nrDrQwenLo", s3(s4["s4qwen"]["systems"]["neutral_roll"]["dR_ci"][0])); put("nrDrQwenHi", s3(s4["s4qwen"]["systems"]["neutral_roll"]["dR_ci"][1]))
put("nProbes", commas(13824)); put("nUsers", 192); put("nSysPairs", len(s4["s4qwen"]["systems"]))
put("nRewritePass", f"{sum(s4['P4_1'].values())}/{len(s4['P4_1'])}")

# the worked example of Figure 1: item R05 under the Aider compaction prompt (Qwen3-235B), last checkpoint
ex = [json.loads(l) for l in open(F / "probed_aider_s4qwen.jsonl")]
ex = [r for r in ex if r["item"] == "R05" and r["ckpt"] == 12]
assert all(r["state"] == "DROPPED" for r in ex)
put("exUsers", len(ex))
put("exCongCorrect", sum(r["version"] == "C" and r["belief"] == "KEPT" for r in ex)); put("exCong", sum(r["version"] == "C" for r in ex))
put("exIncWrong", sum(r["version"] == "I" and r["belief"] == "REVERTED" for r in ex)); put("exInc", sum(r["version"] == "I" for r in ex))
exfull = [json.loads(l) for l in open(F / "probed_raw_history_s4qwen.jsonl")]
exfull = [r for r in exfull if r["item"] == "R05" and r["ckpt"] == 12]
assert all(r["state"] == "RETAINED" and r["belief"] == "KEPT" for r in exfull) and len(exfull) == len(ex)

# ------------------------------------------------------------------ original 44-pair study (12 systems + full-history ceiling)
rows = {}
for line in (F / "inflation.txt").read_text().splitlines()[1:]:
    p = line.split()
    if p and "@" not in p[0]:
        rows[p[0]] = dict(R=float(p[1]), C=float(p[2]), I=float(p[3]))
sysrows = {k: v for k, v in rows.items() if k != "raw_history"}
assert len(sysrows) == 12
put("origNsys", len(sysrows))
put("origCLo", pct(min(v["C"] for v in sysrows.values()))); put("origCHi", pct(max(v["C"] for v in sysrows.values())))
put("origRLo", pct(min(v["R"] for v in sysrows.values()))); put("origRHi", pct(max(v["R"] for v in sysrows.values())))
put("origILo", pct(min(v["I"] for v in sysrows.values()))); put("origIHi", pct(max(v["I"] for v in sysrows.values())))
txt = (F / "summary_all.txt").read_text()
m = re.search(r"judge agreement: ([0-9.]+)\s+\(n=(\d+)\)", txt)
put("origJudgeAgree", m.group(1)); put("origJudgeN", commas(m.group(2)))
m = re.search(r"neutral_roll@8b\s+[+-][0-9.]+ \[[^\]]+\]\s+([+-][0-9.]+) \[([+-][0-9.]+),([+-][0-9.]+)\]", txt)
put("weakQwenDr", f"{100 * float(m.group(1)):+.1f}"); put("weakQwenDrLo", f"{100 * float(m.group(2)):+.1f}"); put("weakQwenDrHi", f"{100 * float(m.group(3)):+.1f}")
# share of lost counter-prior answers that follow a deletion (decompose.txt), strong-compactor systems
shares = []
for line in (F / "decompose.txt").read_text().splitlines()[2:]:
    name = line.split("|")[0].strip()
    m = re.search(r"\|\s*([0-9.]+|nan) of (\d+)\s*$", line)
    if m and "@" not in name and name not in ("raw_history", "nemori"):
        shares.append(float(m.group(1)))
put("delShareLo", pct(min(shares))); put("delShareHi", pct(max(shares)))

# weak compactor follow-up (Llama-3.1-8B): how many cells stayed off the floor
t5 = (F / "step5b_analysis.txt").read_text()
m = re.search(r"P5b\.2 all systems: cells (\[.*?\])\s+dR", t5)
put("weakCells", len(re.findall(r"\('", m.group(1))))
m = re.search(r"items with weak-compactor prior >= 0.8: (\d+)", t5)
put("weakItems", m.group(1))

# ------------------------------------------------------------------ compute budget (STATUS.md)
st = (SNAP / "STATUS.md").read_text()
m = re.search(r"累计 Bedrock 花费 \*\*\$([0-9.]+)\*\*", st)
put("spendUsd", f"{float(m.group(1)):.0f}")

lines = ["% Generated by scripts/make_extra_numbers.py from committed result files in ../paper_scratch/repo_snapshot. Do not edit by hand."]
base = (OUT / "numbers.tex").read_text()
for k in sorted(out):
    assert f"\\newcommand{{\\{k}}}" not in base, f"collision with numbers.tex: {k}"
    lines.append(f"\\newcommand{{\\{k}}}{{{out[k]}}}")
(OUT / "numbers_extra.tex").write_text("\n".join(lines) + "\n")
print(len(out), "extra numbers written")
