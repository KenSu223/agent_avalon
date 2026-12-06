import sys,re
W=sys.argv[1]
def sub(path, pairs):
    p=f"{W}/{path}"; s=open(p).read()
    for a,b in pairs:
        assert a in s, (path, a[:60]); s=s.replace(a,b)
    open(p,'w').write(s)
sub('hans/repo/README.md',[
 ("introduced in our paper, [Right for the Wrong Reasons: Diagnosing Syntactic Heuristics in Natural Language Inference](https://arxiv.org/abs/1902.01007).","introduced in our paper."),
 ("each heuristic has 10 subcases, described in the appendix to the paper","each heuristic has 10 subcases"),
 ("data augmentation experiments in Section 7 of [the HANS paper](https://arxiv.org/pdf/1902.01007.pdf)","data augmentation experiments in the paper"),
 ("\n## Citing\n\nIf you use data from this repository, please cite our [paper](https://www.aclweb.org/anthology/P19-1334/) (BibTex [here](https://www.aclweb.org/anthology/P19-1334.bib)).\n","\n"),
])
sub('hans/repo/heuristic_finder_scripts/README.md',[
 ("These numbers should match the table\nnear the start of Section 2 of the HANS paper\n(https://arxiv.org/pdf/1902.01007.pdf).","These numbers are the ones reported in the paper."),
])
sub('syneval/repo/README.md',[
 ("# Targeted Syntactic Evaluation of LMs\nThis repository contains data and evaluation code for the following paper:\n\nR. Marvin and T. Linzen. 2018. Targeted Syntactic Evaluation of Language Models. Proceedings of EMNLP. \n","# LM syntactic evaluation\nThis repository contains data and evaluation code for our paper.\n"),
])
sub('morcela/repo/README.md',[
 ("This repository contains code to reproduce experiments from *What Goes Into an LM Acceptability Judgment? Rethinking the Impact of Frequency and Length* (Tjuatja et al., 2024).","This repository contains code to reproduce the experiments from our paper."),
])
print('ok')
