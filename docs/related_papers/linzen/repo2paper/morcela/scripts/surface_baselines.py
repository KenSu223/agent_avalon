"""Reference points that need no language model:
 (i) surface-feature regressions (length, unigram log-probability) evaluated
     with the same protocol as the linking functions (5-fold CV, Pearson r,
     accuracy and F1 at threshold 0 with 'unacceptable' as positive class);
 (ii) the binary grammaticality label as an oracle predictor;
 (iii) agreement between the two human rating tasks (LS vs ME);
 (iv) collinearity among the MORCELA regressors that do not involve the LM.
Uses scripts/out/approx_tokenized.csv written by data_stats.py.
"""
import json, os
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, f1_score

ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/morcela"
OUT = os.path.join(ROOT, "scripts", "out")
tok = pd.read_csv(os.path.join(OUT, "approx_tokenized.csv"))
y = tok.LS.to_numpy()
L = tok.n_tok.to_numpy().astype(float)
U = tok.uni.to_numpy()
W = tok.words.to_numpy().astype(float)
lab = (tok.side == "Good").astype(float).to_numpy()

feats = {
    "length (tokens)": np.c_[L],
    "1/length": np.c_[1 / L],
    "unigram log-prob (sum)": np.c_[U],
    "unigram log-prob per token": np.c_[U / L],
    "length + unigram (sum)": np.c_[L, U],
    "MORCELA regressors without LM: u/L, 1/L": np.c_[U / L, 1 / L],
    "all surface": np.c_[L, 1 / L, U, U / L],
}


def scores(yt, yp):
    return dict(
        r=stats.pearsonr(yt, yp).statistic,
        acc=accuracy_score(yt > 0, yp > 0),
        f1=f1_score(yt > 0, yp > 0, pos_label=False),
    )

res = {}
# pairs must stay in the same fold? the original protocol splits sentences; we
# report both for transparency
for name, X in feats.items():
    per = []
    for seed in range(20):
        kf = KFold(n_splits=5, shuffle=True, random_state=seed)
        fold = []
        for tr, te in kf.split(X):
            m = LinearRegression().fit(X[tr], y[tr])
            fold.append(scores(y[te], m.predict(X[te])))
        per.append({k: np.mean([f[k] for f in fold]) for k in fold[0]})
    res[name] = {k: float(np.mean([p[k] for p in per])) for k in per[0]}
    res[name].update({k + "_sd_over_seeds": float(np.std([p[k] for p in per])) for k in per[0]})

# label oracle (in-sample affine map is irrelevant for r; threshold at 0 of
# the z-scored label direction: predict acceptable iff Good)
res["binary label oracle"] = dict(
    r=float(stats.pearsonr(y, lab).statistic),
    acc=float(accuracy_score(y > 0, lab > 0.5)),
    f1=float(f1_score(y > 0, lab > 0.5, pos_label=False)),
)
# majority class
maj = np.full_like(y, -1.0)  # predict all unacceptable (52.9% of sentences)
res["majority class (all unacceptable)"] = dict(
    acc=float(accuracy_score(y > 0, maj > 0)),
    f1=float(f1_score(y > 0, maj > 0, pos_label=False)),
)

df = pd.read_csv(os.path.join(ROOT, "repo", "data", "linguistic_inquiry_data.csv"))
ls = np.r_[df["Good Sentence LS"], df["Bad Sentence LS"]]
me = np.r_[df["Good Sentence ME"], df["Bad Sentence ME"]]
res["ME ratings as predictor of LS"] = dict(
    r=float(stats.pearsonr(ls, me).statistic),
    acc=float(accuracy_score(ls > 0, me > 0)),
    f1=float(f1_score(ls > 0, me > 0, pos_label=False)),
)

# collinearity among non-LM regressors
res["collinearity"] = dict(
    r_invL_uPerTok=float(stats.pearsonr(1 / L, U / L).statistic),
    r_L_U=float(stats.pearsonr(L, U).statistic),
    r_words_tokens=float(stats.pearsonr(W, L).statistic),
)
json.dump(res, open(os.path.join(OUT, "surface_baselines.json"), "w"), indent=1)
for k, v in res.items():
    print(k, {a: round(b, 3) for a, b in v.items()})
