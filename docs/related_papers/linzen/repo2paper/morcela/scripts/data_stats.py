"""Descriptive statistics of the Linguistic Inquiry (LI) acceptability data
and of the Pile unigram table shipped with the repository.

Outputs: scripts/out/data_stats.json and printed summary.
Run with: python3 -I data_stats.py
"""
import json
import os
import re

import numpy as np
import pandas as pd
from scipy import stats

ROOT = "/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/morcela"
DATA = os.path.join(ROOT, "repo", "data")
OUT = os.path.join(ROOT, "scripts", "out")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(os.path.join(DATA, "linguistic_inquiry_data.csv"))
res = {}

# --- basic counts -----------------------------------------------------------
df["phen"] = df["Bad ID"].str.rsplit(".", n=2).str[0]
res["n_pairs"] = int(len(df))
res["n_sentences"] = int(2 * len(df))
res["n_unique_sentences"] = int(pd.concat([df["Bad Sentence"], df["Good Sentence"]]).nunique())
res["n_phenomena"] = int(df["phen"].nunique())
res["n_phenomena_with_8_items"] = int((df["phen"].value_counts() == 8).sum())
res["gold_judgment_counts"] = df["Bad Sentence Gold Judgment"].value_counts().to_dict()
res["n_articles_volumes"] = df["Bad ID"].str.split(".").str[0].value_counts().sort_index().to_dict()

# --- human ratings ----------------------------------------------------------
g_ls, b_ls = df["Good Sentence LS"].to_numpy(), df["Bad Sentence LS"].to_numpy()
g_me, b_me = df["Good Sentence ME"].to_numpy(), df["Bad Sentence ME"].to_numpy()
res["LS_good_mean"] = float(g_ls.mean()); res["LS_good_sd"] = float(g_ls.std(ddof=1))
res["LS_bad_mean"] = float(b_ls.mean()); res["LS_bad_sd"] = float(b_ls.std(ddof=1))
ls_all = np.concatenate([g_ls, b_ls]); me_all = np.concatenate([g_me, b_me])
res["LS_all_mean"] = float(ls_all.mean()); res["LS_all_sd"] = float(ls_all.std(ddof=1))
res["frac_pairs_good_gt_bad_LS"] = float((g_ls > b_ls).mean())
res["frac_pairs_good_gt_bad_ME"] = float((g_me > b_me).mean())
res["frac_good_LS_gt0"] = float((g_ls > 0).mean())
res["frac_bad_LS_gt0"] = float((b_ls > 0).mean())
res["frac_all_LS_gt0"] = float((ls_all > 0).mean())
res["n_all_LS_gt0"] = int((ls_all > 0).sum())
res["r_LS_ME_sentences"] = float(stats.pearsonr(ls_all, me_all).statistic)
res["rho_LS_ME_sentences"] = float(stats.spearmanr(ls_all, me_all).statistic)
res["r_LS_ME_good"] = float(stats.pearsonr(g_ls, g_me).statistic)
res["r_LS_ME_bad"] = float(stats.pearsonr(b_ls, b_me).statistic)
lab = np.concatenate([np.ones_like(g_ls), np.zeros_like(b_ls)])
res["r_LS_label"] = float(stats.pearsonr(ls_all, lab).statistic)
res["LS_var_explained_by_label"] = float(res["r_LS_label"] ** 2)
res["acc_label_oracle_LS_gt0"] = float(((ls_all > 0) == (lab == 1)).mean())

# --- lengths in words ---------------------------------------------------------
def n_words(s):
    return len(s.split())

g_len = df["Good Sentence"].map(n_words).to_numpy()
b_len = df["Bad Sentence"].map(n_words).to_numpy()
len_all = np.concatenate([g_len, b_len])
res["words_mean"] = float(len_all.mean()); res["words_sd"] = float(len_all.std(ddof=1))
res["words_min"] = int(len_all.min()); res["words_max"] = int(len_all.max())
res["words_median"] = float(np.median(len_all))
d_len = b_len - g_len
res["frac_pairs_bad_shorter_words"] = float((d_len < 0).mean())
res["frac_pairs_bad_longer_words"] = float((d_len > 0).mean())
res["frac_pairs_equal_words"] = float((d_len == 0).mean())
res["n_pairs_bad_shorter_words"] = int((d_len < 0).sum())
res["n_pairs_bad_longer_words"] = int((d_len > 0).sum())
res["n_pairs_equal_words"] = int((d_len == 0).sum())
res["mean_abs_len_diff_words_unequal"] = float(np.abs(d_len[d_len != 0]).mean())
res["r_LS_words_all"] = float(stats.pearsonr(ls_all, len_all).statistic)
res["p_LS_words_all"] = float(stats.pearsonr(ls_all, len_all).pvalue)
res["r_LS_words_good"] = float(stats.pearsonr(g_ls, g_len).statistic)
res["r_LS_words_bad"] = float(stats.pearsonr(b_ls, b_len).statistic)
res["r_dLS_dwords_pairs"] = float(stats.pearsonr(g_ls - b_ls, g_len - b_len).statistic)

# --- approximate tokenisation with the Pile unigram table ---------------------
uni = json.load(open(os.path.join(DATA, "pile_unigram_logprobs.json")))
uni = {k: v for k, v in uni.items() if not k.startswith("Ġ")}
res["unigram_table_entries_decoded"] = len(uni)
res["unigram_table_mass_decoded"] = float(np.exp(list(uni.values())).sum())

PRE = re.compile(r"'s|'t|'re|'ve|'m|'ll|'d| ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\s+")
maxlen = max(len(k) for k in uni)


def tokenize(sent):
    toks, n_split = [], 0
    for pre in PRE.findall(sent):
        if pre in uni:
            toks.append(pre)
            continue
        n_split += 1
        i = 0
        while i < len(pre):
            for j in range(min(len(pre), i + maxlen), i, -1):
                if pre[i:j] in uni:
                    toks.append(pre[i:j])
                    i = j
                    break
            else:
                toks.append(None)
                i += 1
    return toks, n_split


n_pre, n_pre_split, n_unk = 0, 0, 0
rows = []
for side in ["Good", "Bad"]:
    for pid, (s, a) in enumerate(zip(df[f"{side} Sentence"], df[f"{side} Sentence LS"])):
        toks, ns = tokenize(s)
        n_pre += len(PRE.findall(s)); n_pre_split += ns
        n_unk += sum(t is None for t in toks)
        u = sum(uni[t] for t in toks if t is not None)
        rows.append(dict(pair=pid, side=side, sent=s, LS=a, n_tok=len(toks), uni=u,
                         words=n_words(s)))
tok = pd.DataFrame(rows)
res["approx_pretokens"] = n_pre
res["approx_pretokens_not_single_entry"] = n_pre_split
res["approx_frac_pretokens_single_entry"] = float(1 - n_pre_split / n_pre)
res["approx_unknown_chars"] = n_unk
res["approx_tokens_mean"] = float(tok.n_tok.mean())
res["approx_tokens_max"] = int(tok.n_tok.max())
res["approx_tokens_min"] = int(tok.n_tok.min())
tok["uni_per_tok"] = tok.uni / tok.n_tok
res["r_LS_approx_unigram_sum"] = float(stats.pearsonr(tok.LS, tok.uni).statistic)
res["r_LS_approx_unigram_per_tok"] = float(stats.pearsonr(tok.LS, tok.uni_per_tok).statistic)
res["r_LS_approx_ntok"] = float(stats.pearsonr(tok.LS, tok.n_tok).statistic)
res["r_words_approx_ntok"] = float(stats.pearsonr(tok.words, tok.n_tok).statistic)
res["r_approx_unigram_sum_ntok"] = float(stats.pearsonr(tok.uni, tok.n_tok).statistic)
g = tok[tok.side == "Good"].reset_index(drop=True)
b = tok[tok.side == "Bad"].reset_index(drop=True)
du = b.uni - g.uni
dt = b.n_tok - g.n_tok
res["frac_pairs_bad_higher_unigram_sum"] = float((du > 0).mean())
res["frac_pairs_bad_fewer_approx_tokens"] = float((dt < 0).mean())
res["frac_pairs_bad_more_approx_tokens"] = float((dt > 0).mean())
res["frac_pairs_equal_approx_tokens"] = float((dt == 0).mean())
dupt = b.uni_per_tok - g.uni_per_tok
res["frac_pairs_bad_higher_unigram_per_tok"] = float((dupt > 0).mean())
tok.to_csv(os.path.join(OUT, "approx_tokenized.csv"), index=False)

json.dump(res, open(os.path.join(OUT, "data_stats.json"), "w"), indent=1, default=str)
for k, v in res.items():
    print(f"{k}: {v}")
