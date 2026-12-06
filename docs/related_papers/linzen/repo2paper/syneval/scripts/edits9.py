EDITS = [
(r"""\newtheorem{prop}{Proposition}""", r"""\newtheorem{prop}{Proposition}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}"""),
(r"""\begin{tabularx}{\textwidth}{@{}l X r c r r r@{}}""", r"""\begin{tabularx}{\textwidth}{@{}l Y r c r r r@{}}"""),
(r"""\begin{tabularx}{\textwidth}{@{}l X@{}}""", r"""\begin{tabularx}{\textwidth}{@{}l Y@{}}"""),
(r"""\begin{table}[h]
\centering\small
\begin{tabular}{@{}l r r r@{}}""", r"""\begin{table}[!ht]
\centering\small
\begin{tabular}{@{}l r r r@{}}"""),
(r"""\begin{figure}[h]
\centering
\phbox{3.6cm}""", r"""\begin{figure}[!ht]
\centering
\phbox{3.6cm}"""),
(r"""\begin{figure}[h]
\centering
\phbox{3.2cm}""", r"""\begin{figure}[!ht]
\centering
\phbox{3.2cm}"""),
]
