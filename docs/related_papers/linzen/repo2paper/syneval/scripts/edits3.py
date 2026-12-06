EDITS = [
(r"""\bibliography{refs}
\bibliographystyle{acl_natbib}""", r"""\bibliography{refs}"""),
(r"""Across subj.\ rel. & 100""", r"""Across SRC & 100"""),
(r"""Across obj.\ rel. & 50""", r"""Across ORC & 50"""),
(r"""Across obj.\ rel.\ (no \ex{that}) & 90""", r"""Across ORC, no \ex{that} & 90"""),
(r"""In obj.\ rel. & 100""", r"""In ORC & 100"""),
(r"""In obj.\ rel.\ (no \ex{that}) & 100""", r"""In ORC, no \ex{that} & 100"""),
(r"""Across rel.\ clause & 50""", r"""Across RC & 50"""),
(r"""\caption{Accuracy (\%). Bnd: upper bound for any 5-gram model (Proposition~\ref{prop:bound}). Multi: multitask LSTM. Humans judged a random sample of pairs (\S\ref{sec:models}).}""",
 r"""\caption{Accuracy (\%). Bnd: upper bound for any 5-gram model (Proposition~\ref{prop:bound}). Multi: multitask LSTM. SRC/ORC: subject/object relative clause; RC: relative clause. Humans judged a random sample of pairs (\S\ref{sec:models}).}"""),
]
