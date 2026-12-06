"""Shared loaders for the HANS analysis scripts (reads repo files only)."""
import os

ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/hans"
REPO = os.path.join(ROOT, "repo")
OUT = os.path.join(ROOT, "scripts", "out")
os.makedirs(OUT, exist_ok=True)

MODELS = [
    ("DA", "decomp_attn_heur_preds.txt"),
    ("ESIM", "esim_heur_preds.txt"),
    ("SPINN", "spinn_preds_heur.txt"),
    ("BERT", "bert_preds.txt"),
]

HEURS = ["lexical_overlap", "subsequence", "constituent"]


def load_set(name="heuristics_evaluation_set.txt"):
    rows = []
    with open(os.path.join(REPO, name)) as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            parts = line.rstrip("\n").split("\t")
            rows.append(dict(zip(header, parts)))
    return rows


def load_preds(fname):
    preds = {}
    with open(os.path.join(REPO, fname)) as f:
        f.readline()
        for line in f:
            pid, lab = line.strip().split(",")
            preds[pid] = lab
    return preds


def binarize(lab):
    return "entailment" if lab == "entailment" else "non-entailment"
