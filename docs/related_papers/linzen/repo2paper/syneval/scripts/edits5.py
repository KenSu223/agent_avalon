EDITS = [
(r"""Let $(G_1,U_1)$ and $(G_2,U_2)$ be partners with the target at position $t$ and all number cues at positions $\le t-d$. As $G_1$ and $U_1$ coincide before $t$, $\Delta_1 = \log P(G_1) - \log P(U_1)$ is
\[
\textstyle\sum_{i \ge t} \big[\log p(g_{1,i} \mid g_{1,i-k:i-1}) - \log p(u_{1,i} \mid u_{1,i-k:i-1})\big],
\]
where $g_{1,i}$ is the $i$-th word of $G_1$ and $g_{1,i-k:i-1}$ the $k$ words before it. For $i \ge t$, the window $[i-k, i-1]$ starts after $t-d$, so it contains no number cue and is the same in $G_1$ as in $U_2$, and in $U_1$ as in $G_2$. Hence every term of $\Delta_1$ equals the negated corresponding term of $\Delta_2$, so $\Delta_1 = -\Delta_2$, and at most one of them is positive.""",
 r"""Let $(G_1,U_1)$ and $(G_2,U_2)$ be partners with the target at position $t$ and all number cues at positions $\le t-d$. For a sentence $S = s_1 \dots s_m$, write $\ell_i(S) = \log p(s_i \mid s_{i-k}, \dots, s_{i-1})$. As $G_1$ and $U_1$ coincide before $t$,
\[
\Delta_1 = \log P(G_1) - \log P(U_1) = \textstyle\sum_{i \ge t} \big[\ell_i(G_1) - \ell_i(U_1)\big].
\]
For $i \ge t$, positions $i-k, \dots, i$ all lie after $t-d$, so they hold no number cue and the same words in $G_1$ as in $U_2$, and in $U_1$ as in $G_2$. Hence $\ell_i(G_1) = \ell_i(U_2)$ and $\ell_i(U_1) = \ell_i(G_2)$, so $\Delta_1 = -\Delta_2$, and at most one of the two is positive."""),
]
