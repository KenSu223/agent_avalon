"""Write LaTeX table bodies from the analysis JSON files (no hand-copied numbers)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_set, OUT, ROOT

acc = json.load(open(f"{OUT}/accuracy.json"))
cues = json.load(open(f"{OUT}/lexical_cues.json"))
models = ["DA", "ESIM", "SPINN", "BERT"]
TD = f"{ROOT}/draft/tables"
os.makedirs(TD, exist_ok=True)

def f1(x):
    return f"{x*100:.1f}"

# ---------- Table: headline
lines = []
for m in models:
    r = acc[m]
    cells = [m, r"\PH{" + m + " MNLI acc.}", f1(r["overall"]), f1(r["frac_pred_entailment"])]
    for h in ["lexical_overlap", "subsequence", "constituent"]:
        for g in ["entailment", "non-entailment"]:
            cells.append(f1(r["heur_label"][f"{h}|{g}"]["acc"]))
    lines.append(" & ".join(cells) + r" \\")
open(f"{TD}/headline.tex", "w").write("\n".join(lines) + "\n")

# ---------- Table: subcases (two blocks side by side: non-entailed | entailed)
NAMES = {
 "ln_subject/object_swap": "Subject/object swap", "ln_preposition": "PP modifier", "ln_relative_clause": "Relative clause",
 "ln_passive": "Passive", "ln_conjunction": "Conjunction",
 "le_relative_clause": "Relative clause", "le_around_prepositional_phrase": "Across PP",
 "le_around_relative_clause": "Across relative clause", "le_conjunction": "Conjunction", "le_passive": "Passive",
 "sn_NP/S": "NP/S", "sn_PP_on_subject": "PP on subject", "sn_relative_clause_on_subject": "Rel.\\ clause on subject",
 "sn_past_participle": "Past participle", "sn_NP/Z": "NP/Z",
 "se_conjunction": "Conjunction", "se_adjective": "Adjective", "se_understood_object": "Understood object",
 "se_relative_clause_on_obj": "Rel.\\ clause on object", "se_PP_on_obj": "PP on object",
 "cn_embedded_under_if": "Embedded under \\emph{if}", "cn_after_if_clause": "After \\emph{if} clause",
 "cn_embedded_under_verb": "Embedded under verb", "cn_disjunction": "Disjunction", "cn_adverb": "Adverb",
 "ce_embedded_under_since": "Embedded under \\emph{since}", "ce_after_since_clause": "After \\emph{since} clause",
 "ce_embedded_under_verb": "Embedded under verb", "ce_conjunction": "Conjunction", "ce_adverb": "Adverb",
}
rows = load_set()
order = []
for r in rows:
    if r["subcase"] not in order:
        order.append(r["subcase"])
H = {"l": "Lexical overlap", "s": "Subsequence", "c": "Constituent"}

def cell(m, s):
    # bold = the model departs from the heuristic's prediction (entailment) on more than 10% of items
    v = acc[m]["subcase"][s]["acc"] * 100
    txt = f"{v:.1f}"
    gold_non = s[1] == "n"
    if (gold_non and v > 10) or (not gold_non and v < 90):
        return r"\textbf{" + txt + "}"
    return txt

out = []
for h in "lsc":
    non = [s for s in order if s.startswith(h + "n")]
    ent = [s for s in order if s.startswith(h + "e")]
    out.append(r"\multicolumn{5}{l}{\emph{" + H[h] + r"}} & \multicolumn{5}{l}{\emph{" + H[h] + r"}} \\")
    for a, b in zip(non, ent):
        out.append(" & ".join([NAMES[a]] + [cell(m, a) for m in models] + [NAMES[b]] + [cell(m, b) for m in models]) + r" \\")
    if h != "c":
        out.append(r"\addlinespace[2pt]")
open(f"{TD}/subcases.tex", "w").write("\n".join(out) + "\n")

# ---------- Table: embedding verbs and adverbs, % labeled non-entailment
def row(word, v):
    return " & ".join([r"\emph{" + word + "}"] + [f"{v[m]*100:.1f}" for m in models]) + r" \\"

verbs, advs = cues["verbs"], cues["adverbs"]
out = []
out.append(r"\multicolumn{5}{l}{\emph{Embedding verb; gold: non-entailment}} \\")
for w in sorted([w for w in verbs if verbs[w]["gold"] == "non-entailment"], key=lambda w: -verbs[w]["BERT"]):
    out.append(row(w, verbs[w]))
out.append(r"\multicolumn{5}{l}{\emph{Embedding verb; gold: entailment}} \\")
for w in sorted([w for w in verbs if verbs[w]["gold"] == "entailment"], key=lambda w: -verbs[w]["BERT"]):
    out.append(row(w, verbs[w]))
out.append(r"\addlinespace[2pt]")
out.append(r"\multicolumn{5}{l}{\emph{Sentence adverb; gold: non-entailment}} \\")
for w in sorted([w for w in advs if advs[w]["gold"] == "non-entailment"], key=lambda w: -advs[w]["BERT"]):
    out.append(row(w, advs[w]))
ent_adv = [w for w in advs if advs[w]["gold"] == "entailment"]
n_tot = sum(advs[w]["n"] for w in ent_adv)
pooled = {m: sum(advs[w][m] * advs[w]["n"] for w in ent_adv) / n_tot for m in models}
out.append(r"\multicolumn{5}{l}{\emph{Sentence adverb; gold: entailment}} \\")
out.append(" & ".join([f"all {len(ent_adv)} (pooled)"] + [f"{pooled[m]*100:.1f}" for m in models]) + r" \\")
open(f"{TD}/verbs.tex", "w").write("\n".join(out) + "\n")
json.dump({"pooled_entailing_adverbs": pooled, "n": n_tot}, open(f"{OUT}/adverbs_pooled.json", "w"), indent=1)

# ---------- Appendix: one example per subcase (first item of each subcase in the released file)
def detok(s):
    return s.replace(" .", ".").replace(" ,", ",")
first = {}
for r in rows:
    first.setdefault(r["subcase"], r)
out = []
for h in "lsc":
    out.append(r"\multicolumn{3}{l}{\emph{" + H[h] + r"}} \\")
    for lab in "ne":
        for s in [x for x in order if x.startswith(h + lab)]:
            r = first[s]
            g = "N" if r["gold_label"] == "non-entailment" else "E"
            out.append(f"{NAMES[s]} & {g} & {detok(r['sentence1'])} $\\Rightarrow$ {detok(r['sentence2'])} \\\\")
    if h != "c":
        out.append(r"\addlinespace[3pt]")
open(f"{TD}/examples_appendix.tex", "w").write("\n".join(out) + "\n")

# ---------- Appendix: per-template accuracy (two blocks side by side)
tmpl_sub = {}
for r in rows:
    tmpl_sub.setdefault((r["subcase"], r["template"]), 0)
    tmpl_sub[(r["subcase"], r["template"])] += 1
recs = []
for s_ in order:
    ts = sorted([t for (ss, t) in tmpl_sub if ss == s_], key=lambda t: int(t[4:]))
    for i, t in enumerate(ts):
        prefix = {"ln": "LO-N", "le": "LO-E", "sn": "SS-N", "se": "SS-E", "cn": "C-N", "ce": "C-E"}[s_[:2]]
        name = (prefix + " " + NAMES[s_]) if i == 0 else ""
        recs.append([name, t.replace("temp", ""), str(tmpl_sub[(s_, t)])] +
                    [f"{acc[m]['template'][t]['acc']*100:.1f}" for m in models])
half = (len(recs) + 1) // 2
left, right = recs[:half], recs[half:]
out = []
for i in range(half):
    l = left[i]
    r_ = right[i] if i < len(right) else [""] * 7
    out.append(" & ".join(l + r_) + r" \\")
open(f"{TD}/templates_appendix.tex", "w").write("\n".join(out) + "\n")
print("ok", len(recs))
