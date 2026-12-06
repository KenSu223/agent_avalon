import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)
rep(r"""human ratings are nearly uncorrelated with length and lexical frequency ($|r| \le 0.07$), yet a third of the minimal pairs pit a shorter unacceptable sentence against a longer acceptable one; the fitted corrections therefore describe the model, not the raters.""",
    r"""human ratings are nearly uncorrelated with length and lexical frequency ($|r| \le 0.07$), so the fitted corrections describe the model rather than the raters; yet a third of the minimal pairs pit a shorter unacceptable sentence against a longer acceptable one, so the corrections matter.""")
rep(r"""Because the removed words are frequent, the acceptable member of these pairs also has the higher mean unigram log-probability $\bar u$ in 91.8\% of them.""",
    r"""Because the missing words are mostly frequent ones, the longer, acceptable member also has the higher mean unigram log-probability $\bar u$ in 91.8\% of the 243 pairs.""")
rep(r"""We compare against three references that use no LM, evaluated in the same way:""",
    r"""We compare against three references that use no LM, scored with the same metrics:""")
rep(r"""\caption{Human ratings in LI. (a) Ratings do not vary with sentence length.""",
    r"""\caption{Human ratings in LI. (a) Ratings are uncorrelated with sentence length.""")
rep(r"""The OPT models share one unigram estimate (\S\ref{sec:unigram}), so differences among them in $\hat\beta$ cannot come from differences in their unigram tables.""",
    r"""Within each suite, all models share one unigram table (\S\ref{sec:unigram}), so differences among them in $\hat\beta$ cannot come from differences in unigram estimates.""")
rep(r"""These counts and the resulting $\uni(s)$ and $\bar u(s)$ are used only in Table~\ref{tab:data}, Table~\ref{tab:surface}, and \S\ref{sec:scale}; they are not the tokenizations used to score sentences with LMs.""",
    r"""These counts and the resulting $\uni(s)$ and $\bar u(s)$ are used only for the descriptive statistics in \S\ref{sec:data}, \S\ref{sec:scale}, and \S\ref{sec:pairs} and in Tables~\ref{tab:data} and~\ref{tab:surface}; they are not the tokenizations used to score sentences with LMs.""")
open(p, "w").write(s); print("ok")
