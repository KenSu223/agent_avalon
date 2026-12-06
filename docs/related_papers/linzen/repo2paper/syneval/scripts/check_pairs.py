"""Check matched-pair structure: for agreement/reflexive tests, item i of condition with
controller number 'sing' should match item i of the condition with controller 'plur'
(same attractor number) such that G_sing[i] and U_plur[i] differ only in controller tokens."""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
ROOT = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo/EMNLP2018/templates'
AGR = ['simple_agrmt','sent_comp','vp_coord','long_vp_coord','prep_anim','prep_inanim','subj_rel',
       'obj_rel_across_anim','obj_rel_across_inanim','obj_rel_no_comp_across_anim','obj_rel_no_comp_across_inanim',
       'obj_rel_within_anim','obj_rel_within_inanim','obj_rel_no_comp_within_anim','obj_rel_no_comp_within_inanim',
       'simple_reflexives','reflexive_sent_comp','reflexives_across']
for name in AGR:
    obj = load(os.path.join(ROOT, name + '.pickle'))
    keys = list(obj.keys())
    bad = 0; tot = 0; ndiff = collections.Counter(); lens_equal = 0
    for k in keys:
        if not k.startswith('sing_'): continue
        k2 = 'plur_' + k[5:]
        A, B = obj[k], obj[k2]
        assert len(A) == len(B)
        for (ga, ua), (gb, ub) in zip(A, B):
            ta, tb = ga.split(), ub.split()
            tot += 1
            if len(ta) != len(tb):
                bad += 1; continue
            d = [i for i in range(len(ta)) if ta[i] != tb[i]]
            ndiff[len(d)] += 1
            # also check G and U within item have same length
            if len(ga.split()) == len(ua.split()): lens_equal += 1
    print(f'{name:32s} matched={tot} lenmismatch={bad} ndiff={dict(ndiff)} GU_same_len={lens_equal}')
