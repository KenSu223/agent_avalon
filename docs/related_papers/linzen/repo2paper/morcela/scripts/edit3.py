import sys
p = sys.argv[1]
s = open(p).read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)
rep(r"""\LP{} correlates with ratings at \PH{mean $r$ of \LP{} over the 16 models}, far below the binary-label reference. SLOR raises this to""",
    r"""\LP{} correlates with ratings at \PH{mean $r$ of \LP{} over the 16 models}, and SLOR at""")
rep(r"""The two readings of these numbers are distinct. A gain from""", r"""The two gains mean different things. A gain from""")
rep(r"""Message: SLOR's corrections are not constants of the problem; $\hat\beta$ \PH{moves away from / towards 1} as models grow.}""",
    r"""Message: how far each model's fitted corrections lie from SLOR's fixed values, and whether that distance changes with scale ($\hat\beta$ \PH{moves away from / towards 1} as models grow).}""")
rep(r"""On LI these quantities alone predict ratings at $r = 0.07$. Any gain must come from""", r"""On LI these quantities alone predict ratings at $r = 0.07$, so any gain must come from""")
rep(r"""Linking functions should be fitted per model rather than fixed in advance.""", r"""We therefore argue that the corrections in a linking function should be fitted per model rather than fixed in advance.""")
open(p, "w").write(s); print("ok")
