import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)

rep(r"""\begin{quote}
(1)\enspace a.\enspace It is illegal for one to criticize the government.\\
\phantom{(1)}\enspace b.\enspace *It is illegal one to criticize the government.
\end{quote}""", r"""\begin{list}{}{\setlength{\leftmargin}{2.1em}\setlength{\labelwidth}{1.9em}\setlength{\labelsep}{0.2em}\setlength{\topsep}{3pt}\setlength{\itemsep}{0pt}\small}
\item[(1a)] \hphantom{*}It is illegal for one to criticize the government.
\item[(1b)] *It is illegal one to criticize the government.
\end{list}""")

rep(r"""$T$ is the maximum tokenized length of the stimuli and $K = \PH{number of sampled sequences}$.""",
    r"""$T$ is the maximum tokenized length of the stimuli, and $K$ is \PH{number of sampled sequences}.""")
rep(r"""\mathbb{1}[y^{(k)}_t = w]""", r"""\mathbf{1}[y^{(k)}_t = w]""")

rep(r"""Our linking function, MORCELA, gives SLOR two parameters:""", r"""MORCELA, our linking function, adds two parameters to SLOR:""")

# balance the beta_M argument
rep(r"""When the context makes a rare word likely, the word's conditional probability can be high whatever its frequency, which pushes $\beta_M$ below one; how far should depend on how well the model uses context, and so on its size.""",
    r"""When the context makes a rare word likely, the word's conditional probability can be high whatever its frequency, which would push $\beta_M$ below one. A model that gives rare words low probability even in contexts that predict them would instead have $\beta_M > 1$. Either way, the value should depend on how well the model uses context, and so on its size.""")

# compact data table
old_tab = s[s.index(r"""\begin{table}[t]
\centering
\small
\begin{tabular}{@{}lr@{}}"""):s.index(r"""\label{tab:data}""")]
new_tab = r"""\begin{table}[t]
\centering
\small
\begin{tabular}{@{}l@{\hspace{4pt}}r@{}}
\toprule
Pairs / phenomena / sentences & 725 / 97 / 1,450 \\
Words per sentence, mean (SD) & 9.5 (4.1) \\
Rating, acceptable members & 0.55 (0.59) \\
Rating, unacceptable members & $-$0.57 (0.49) \\
Acceptable member rated higher & 92.4\% \\
Sentences rated above zero & 47.1\% \\
Unacc.\ shorter / equal / longer & 33.5 / 47.7 / 18.8\% \\
\midrule
\multicolumn{2}{@{}l}{\emph{Correlation of ratings with}} \\
\quad length (words / tokens) & $-$0.03 / $-$0.03 \\
\quad unigram log-prob.\ (sum / mean) & 0.05 / 0.07 \\
\quad binary acceptability label & 0.72 \\
\quad ratings from the ME task & 0.93 \\
\bottomrule
\end{tabular}
\caption{The LI data. Ratings are mean z-scored Likert ratings, given as mean (SD); correlations are Pearson's $r$ over all 1,450 sentences, with tokens and unigram log-probabilities from an approximate tokenization.}
"""
s = s.replace(old_tab, new_tab)

# third property of the data
rep(r"""\paragraph{Minimal pairs are confounded with length.} The members of a pair differ in length in 52.3\% of pairs, and the unacceptable one is shorter in 33.5\% (Figure~\ref{fig:data}b). Human preferences are weaker in those pairs: the acceptable member is rated higher in 87.7\% of pairs where it is the longer one, but in 99.3\% where it is the shorter one.""",
    r"""\paragraph{Minimal pairs are confounded with length and frequency.} The members of a pair differ in length in 52.3\% of pairs, and the unacceptable one is shorter in 33.5\% (Figure~\ref{fig:data}b). Most of these are deletions: in 148 of the 243 pairs, the unacceptable sentence is the acceptable one with words removed, usually function words (\textit{that} 63 times, \textit{the} 46, \textit{to} 16, \textit{for} 9). Because the removed words are frequent, the acceptable member of these pairs also has the higher mean unigram log-probability $\bar u$ in 91.8\% of them. Human preferences are weaker in exactly these pairs: the acceptable member is rated higher in 87.7\% of pairs where it is the longer one, but in 99.3\% where it is the shorter one.""")

# pair-difference analysis
rep(r"""\subsection{Length-confounded minimal pairs}\label{sec:pairs}
Table~\ref{tab:pairs} splits the 725 pairs by which member is longer.""",
    r"""\subsection{Length-confounded minimal pairs}\label{sec:pairs}
For a minimal pair $(s^+, s^-)$ with acceptable member $s^+$, write $\Delta x = x(s^+) - x(s^-)$. Under Eq.~\eqref{eq:gen}, SLOR prefers $s^+$ when
\begin{equation}\label{eq:pair}
\Delta g + (\beta_M - 1)\,\Delta\bar u - c_M\,\Delta\tfrac{1}{|s|} > 0.
\end{equation}
In the 243 pairs whose unacceptable member is shorter, $\Delta\tfrac{1}{|s|} < 0$, and $\Delta\bar u > 0$ in 91.8\% of them (\S\ref{sec:data}). In these pairs, a fixed cost $c_M > 0$ pushes SLOR towards the acceptable member, and $\beta_M < 1$ pushes it towards the unacceptable one; the opposite signs have the opposite effects. Accuracy on these pairs is therefore a diagnostic of both residual terms, which \morcela{} is designed to remove.

Table~\ref{tab:pairs} splits the 725 pairs by which member is longer.""")
rep(r"""SLOR's accuracies on the same subsets, \PH{SLOR accuracy, shorter} and \PH{SLOR accuracy, longer}, reveal the direction of its remaining length bias: by Eq.~\eqref{eq:slor-resid}, a fixed cost $c_M > 0$ favors longer sentences.""",
    r"""SLOR's accuracies on the same subsets are \PH{SLOR accuracy, shorter} and \PH{SLOR accuracy, longer}, which by Eq.~\eqref{eq:pair} indicates that its residual terms favor \PH{the longer or the shorter member} on balance.""")

# Oh & Schuler phrasing
rep(r"""and \citet{oh-schuler-2023} link this divergence to how larger models predict infrequent words.""",
    r"""and \citet{oh-schuler-2023} trace part of this divergence to larger models underpredicting the reading times of named entities, which are mostly infrequent.""")
# Sprouse 2018 phrasing
rep(r"""\citet{sprouse-etal-2018} evaluated $n$-gram and recurrent models against the LI ratings that we use.""",
    r"""\citet{sprouse-etal-2018} compared probabilistic language models with the LI ratings that we use.""")

# appendix D SDs
rep(r"""Cross-validated numbers are means over 20 random five-fold splits; their standard deviation across splits is at most 0.008 for every entry.""",
    r"""Cross-validated numbers are means over 20 random five-fold splits; their standard deviations across splits are below 0.01 for $r$, below 1 point for accuracy, and below 1.5 points for F1. The binary label and the ME ratings are used directly as predictions, without fitting.""")
rep(r"""\caption{Predictors that use no LM. Acc.\ and F1 (\%) at threshold zero, with unacceptable sentences as the positive class for F1.}""",
    r"""\caption{Predictors that use no LM. Acc.\ and F1 (\%) at threshold zero, with unacceptable sentences as the positive class for F1. Length is the approximate token count.}""")
rep(r"""Twelve phenomena contribute fewer than eight pairs.""",
    r"""Twelve phenomena contribute fewer than eight pairs. Comparing the two members word by word, 293 pairs differ by substitutions or mixed edits, 235 by reordering alone, 148 by deletion alone (from the acceptable to the unacceptable member), and 48 by insertion alone; in one pair the two sentences differ only in punctuation or case.""")
open(p, "w").write(s)
print("done")
