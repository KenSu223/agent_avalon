"""Analytic properties of the EMNLP2018 test suite:
 - #pairs, sentence lengths per construction (anim+inanim joined, as in analyze_results.py)
 - distance between the nearest number cue of the controller and the target
 - fraction of pairs where an n-gram model (order n) cannot see any controller cue
   -> provable 50% (at most) on those pairs, since matched items differ only in the controller
 - accuracy of linear heuristics (nearest preceding noun, first noun)
 - accuracy of a unigram model with WSJ (CCGbank train) frequencies
"""
import sys, os, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
REPO = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo'
T = os.path.join(REPO, 'EMNLP2018/templates')
HERE = os.path.dirname(os.path.abspath(__file__))

ROWS = [  # (row id, label, [pickles])
 ('agr_simple', 'Simple', ['simple_agrmt']),
 ('agr_sent_comp', 'In a sentential complement', ['sent_comp']),
 ('agr_vp_short', 'Short VP coordination', ['vp_coord']),
 ('agr_vp_long', 'Long VP coordination', ['long_vp_coord']),
 ('agr_prep', 'Across a prepositional phrase', ['prep_anim', 'prep_inanim']),
 ('agr_subj_rel', 'Across a subject relative clause', ['subj_rel']),
 ('agr_obj_rel_across', 'Across an object relative clause', ['obj_rel_across_anim', 'obj_rel_across_inanim']),
 ('agr_obj_rel_nc_across', 'Across an object relative (no that)', ['obj_rel_no_comp_across_anim', 'obj_rel_no_comp_across_inanim']),
 ('agr_obj_rel_within', 'In an object relative clause', ['obj_rel_within_anim', 'obj_rel_within_inanim']),
 ('agr_obj_rel_nc_within', 'In an object relative (no that)', ['obj_rel_no_comp_within_anim', 'obj_rel_no_comp_within_inanim']),
 ('refl_simple', 'Simple', ['simple_reflexives']),
 ('refl_sent_comp', 'In a sentential complement', ['reflexive_sent_comp']),
 ('refl_across', 'Across a relative clause', ['reflexives_across']),
]
NPI_ROWS = [('npi_simple', 'Simple', ['simple_npi_anim', 'simple_npi_inanim']),
            ('npi_across', 'Across a relative clause', ['npi_across_anim', 'npi_across_inanim'])]

# noun lexicon (heads only; compound modifiers security/television/taxi are not heads)
SG = set('author pilot surgeon farmer manager customer officer teacher senator consultant guard chef architect skater dancer minister driver assistant executive parent movie book game song picture painting novel poem show mechanic banker journal day'.split())
PL = set(w + 's' for w in SG) | {'languages', 'colleagues', 'years', 'people', 'children'}
def noun_num(w):
    if w in SG: return 'sing'
    if w in PL: return 'plur'
    return None

# unigram counts from CCGbank train (lowercased)
uni = collections.Counter()
for line in open(os.path.join(REPO, 'data/ccg_data/train.txt'), encoding='utf-8'):
    line = line.rstrip('\n')
    if line:
        uni[line.split('\t')[0].lower()] += 1
Nuni = sum(uni.values())
def ulogp(s):
    V = len(uni) + 1
    return sum(math.log((uni[w] + 1) / (Nuni + V)) for w in s.split())

res = {}
for rid, label, pk in ROWS:
    n = 0; lens = []; dists = []; out_of_reach = collections.Counter(); near_ok = 0; first_ok = 0
    uni_ok = 0; uni_tie = 0
    for p in pk:
        obj = load(os.path.join(T, p + '.pickle'))
        for k, items in obj.items():
            ctrl_num = k.split('_')[0]
            other = ('plur_' if ctrl_num == 'sing' else 'sing_') + k[5:]
            partner = obj[other]
            for (g, u), (g2, u2) in zip(items, partner):
                n += 1
                tg, tu, tu2 = g.split(), u.split(), u2.split()
                lens.append(len(tg))
                t = [i for i in range(len(tg)) if tg[i] != tu[i]]
                assert len(t) == 1, (g, u)
                t = t[0]
                cues = [i for i in range(len(tg)) if tg[i] != tu2[i]]
                assert all(i < t for i in cues), (g, u2)
                s = max(cues)
                d = t - s
                dists.append(d)
                for order in range(2, 8):
                    if d >= order: out_of_reach[order] += 1
                nouns = [(i, noun_num(w)) for i, w in enumerate(tg[:t]) if noun_num(w)]
                if nouns[-1][1] == ctrl_num: near_ok += 1
                if nouns[0][1] == ctrl_num: first_ok += 1
                a, b = ulogp(g), ulogp(u)
                if a > b: uni_ok += 1
                elif a == b: uni_tie += 1
    ceil5 = (n - out_of_reach[5]) / n + 0.5 * out_of_reach[5] / n
    res[rid] = dict(label=label, n=n, len_min=min(lens), len_max=max(lens), len_mean=sum(lens)/n,
                    dist_min=min(dists), dist_max=max(dists), dist_mean=sum(dists)/n,
                    out_of_reach={o: out_of_reach[o]/n for o in range(2, 8)},
                    ngram5_ceiling=ceil5, nearest_noun=near_ok/n, first_noun=first_ok/n,
                    unigram_wsj=uni_ok/n, unigram_ties=uni_tie/n)

# NPI
for rid, label, pk in NPI_ROWS:
    n = 0; lens = []; bag_same = 0; gi_uni = 0; gu_uni = 0; iu_uni = 0; gi_tie = 0
    d_true = []; d_intr = []
    for p in pk:
        obj = load(os.path.join(T, p + '.pickle'))
        for k, items in obj.items():
            for g, i_, u in items:
                n += 1
                tg, ti, tu = g.split(), i_.split(), u.split()
                lens.append(len(tg))
                if sorted(tg) == sorted(ti): bag_same += 1
                a, b, c = ulogp(g), ulogp(i_), ulogp(u)
                gi_uni += a > b; gi_tie += a == b; gu_uni += a > c; iu_uni += b > c
                e = tg.index('ever')
                lic = [j for j, w in enumerate(tg) if w in ('no', 'few')]
                d_true.append(e - lic[0])
                lic_i = [j for j, w in enumerate(ti) if w in ('no', 'few')]
                if lic_i: d_intr.append(ti.index('ever') - lic_i[0])
    res[rid] = dict(label=label, n=n, len_min=min(lens), len_max=max(lens), len_mean=sum(lens)/n,
                    bag_identical_GI=bag_same/n, unigram_GI=gi_uni/n, unigram_GI_ties=gi_tie/n,
                    unigram_GU=gu_uni/n, unigram_IU=iu_uni/n,
                    dist_true_min=min(d_true), dist_true_max=max(d_true),
                    dist_intrusive=(min(d_intr), max(d_intr)) if d_intr else None,
                    frac_true_out_of_reach5=sum(1 for d in d_true if d >= 5)/n,
                    frac_intr_in_reach5=(sum(1 for d in d_intr if d < 5)/len(d_intr)) if d_intr else None)

json.dump(res, open(os.path.join(HERE, 'design_analysis.json'), 'w'), indent=1)
tot = sum(v['n'] for v in res.values())
print('TOTAL pairs/triples', tot)
for rid, v in res.items():
    print(rid, json.dumps(v))
