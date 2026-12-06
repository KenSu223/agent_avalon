EDITS = [
(r"""A speaker of English knows that the verb in (1) must be \ex{laughs}:
\begin{enumerate}[label=(\arabic*),leftmargin=2.2em,itemsep=0pt,topsep=3pt]
\item The author that the ministers like \tgt{laughs}/\ungr\tgt{laugh}.
\end{enumerate}
The noun""",
 r"""A speaker of English knows that the verb in (1) must be \ex{laughs}:
\par\smallskip
{\raggedright\hspace*{0.6em}(1)\hspace{0.6em}The author that the ministers like \tgt{laughs}/\ungr\tgt{laugh}.\par}
\smallskip
\noindent The noun"""),
(r"""For bounded-context shortcuts we make this exact: every item has a partner that differs only in the number of the controlling noun, so a model that cannot see that noun is right on at most one of the two.""",
 r"""For bounded-context shortcuts we make this exact: every agreement and reflexive item has a partner that differs only in the number of the controller, so a model that cannot see the controller is right on at most one of the two."""),
(r"""Every item in the suite has a partner that differs only in the number of the controlling noun, and we show""",
 r"""Every agreement and reflexive item in the suite has a partner that differs only in the number of the controlling noun, and we show"""),
(r"""An item is a pair $(G, U)$ of a grammatical and an ungrammatical sentence.""",
 r"""An item is a pair $(G, U)$ of a grammatical and an ungrammatical sentence (NPI items are triples, compared pairwise; \S\ref{sec:constructions})."""),
(r"""\subsection{Constructions}
Table~\ref{tab:suite}""", r"""\subsection{Constructions}
\label{sec:constructions}
Table~\ref{tab:suite}"""),
(r"""A preference for one word form, such as""", r"""A fixed preference for one word form, such as"""),
(r"""NPI items are triples. In the across-clause test, the grammatical sentence has the licensor on the subject;""",
 r"""NPI items are triples. In the across-clause test, the licensor in the grammatical sentence is the determiner of the subject;"""),
(r"""each filled from a list of 2--10 words or phrases.""", r"""each filled from a list of up to ten words or phrases."""),
(r"""Sentences in which a word or phrase repeats (e.g., the same predicate in both conjuncts with different number) are discarded, since many of them are implausible.""",
 r"""Sentences in which a word or phrase occurs twice, possibly with different number marking (\ex{The author laughs and laughs}), are discarded, since many of them are implausible."""),
(r"""As $G_1$ and $U_1$ coincide before $t$,
$\Delta_1 = \log P(G_1) - \log P(U_1) = \sum_{i \ge t} \big[\log p(g_{1,i} \mid g_{1,i-k:i-1}) - \log p(u_{1,i} \mid u_{1,i-k:i-1})\big]$.
For""",
 r"""As $G_1$ and $U_1$ coincide before $t$, $\Delta_1 = \log P(G_1) - \log P(U_1)$ is
\[
\textstyle\sum_{i \ge t} \big[\log p(g_{1,i} \mid g_{1,i-k:i-1}) - \log p(u_{1,i} \mid u_{1,i-k:i-1})\big],
\]
where $g_{1,i}$ is the $i$-th word of $G_1$ and $g_{1,i-k:i-1}$ the $k$ words before it. For"""),
(r"""the tag records whether the clause lacks its subject or its object, and thus whether the next noun is a subject.""",
 r"""the tag records whether the clause lacks its subject or its object, and thus whether the noun that follows is the clause's own subject."""),
(r"""\paragraph{Perplexity.} Test perplexities are""", r"""\paragraph{Perplexity.} Perplexities on the test subset of the corpus are"""),
(r"""a model that prefers the former in \PH{proportion of triples in which each LM prefers the misplaced-licensor sentence to the quantifier sentence} of triples treats the misplaced licensor as partly licensing.""",
 r"""a model that prefers the former in \PH{proportion of triples in which each LM prefers the misplaced-licensor sentence to the quantifier sentence} of triples treats the misplaced licensor as partly licensing, against unigram frequency, which favors the quantifier sentence in every triple."""),
(r"""\paragraph{What accuracy shows.}
The suite measures relative probabilities of minimal pairs; this is a necessary condition for knowing a rule, but it does not show how a model represents it.""",
 r"""\paragraph{What accuracy shows.}
Preferring the grammatical member of a minimal pair is what we expect of an LM that has learned the rule, but it does not show how the model represents it."""),
]
