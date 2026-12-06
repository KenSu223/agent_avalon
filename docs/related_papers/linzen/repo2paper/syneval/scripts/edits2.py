EDITS = [
(r"""\multicolumn{7}{@{}l}{\textit{Negative polarity items} (triples: grammatical / no or misplaced licensor / non-licensing quantifier)}\\""",
 r"""\multicolumn{7}{@{}l}{\textit{Negative polarity items} (triples)}\\"""),
(r"""\caption{The suite. $N$: items (pairs, or triples for NPIs), animate and inanimate versions pooled.""",
 r"""\caption{The suite. $N$: items (pairs, or triples for NPIs: grammatical / no or misplaced licensor / non-licensing quantifier), animate and inanimate versions pooled."""),
(r"""\centering\small
\setlength{\tabcolsep}{4pt}
\begin{tabularx}{\textwidth}{@{}l X r c r r r@{}}""",
 r"""\centering\small
\setlength{\tabcolsep}{3.5pt}
\begin{tabularx}{\textwidth}{@{}l X r c r r r@{}}"""),
(r"""\centering\small
\setlength{\tabcolsep}{3.2pt}
\begin{tabular}{@{}l r r r r r@{}}""",
 r"""\centering\small
\setlength{\tabcolsep}{2.6pt}
\begin{tabular}{@{}l r r r r r@{}}"""),
(r"""Sentential complement & 100 & \PH{acc} & \PH{acc} & \PH{acc} & \PH{acc}\\
Short VP coord.""",
 r"""Sent.\ complement & 100 & \PH{acc} & \PH{acc} & \PH{acc} & \PH{acc}\\
Short VP coord."""),
(r"""Sentential complement & 100 & \PH{acc} & \PH{acc} & \PH{acc} & \PH{acc}\\
Across rel.\ clause""",
 r"""Sent.\ complement & 100 & \PH{acc} & \PH{acc} & \PH{acc} & \PH{acc}\\
Across rel.\ clause"""),
(r"""Across obj.\ rel.\ (no \ex{that}) & 90""", r"""Across obj.\ rel.\ (no \ex{that}) & 90"""),
(r"""\section{Discussion and Limitations}
%======================================================================
""",
 r"""\section{Discussion and Limitations}
%======================================================================

\paragraph{Using the suite.} Our analysis suggests three practices. First, report accuracy per construction together with the bounded-context ceiling, since an average over constructions mixes tests that a 5-gram model can and cannot pass. Second, interpret matched contrasts (across vs.\ within relatives, with vs.\ without \ex{that}, animate vs.\ inanimate) rather than single accuracies, because each member of a contrast controls for what the other leaves open. Third, treat agreement across subject relatives and in short coordination as tests of agreement in general rather than of structure sensitivity, since a nearby verb carries the subject's number.

\paragraph{What accuracy shows.}"""),
]
