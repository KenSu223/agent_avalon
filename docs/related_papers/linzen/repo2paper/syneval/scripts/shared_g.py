import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
T = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo/EMNLP2018/templates'
def G(name):
    return set(t[0] for v in load(os.path.join(T, name + '.pickle')).values() for t in v)
for a, b in [('obj_rel_across_anim','obj_rel_within_anim'),('obj_rel_across_inanim','obj_rel_within_inanim'),
             ('obj_rel_no_comp_across_anim','obj_rel_no_comp_within_anim'),('obj_rel_no_comp_across_inanim','obj_rel_no_comp_within_inanim'),
             ('reflexives_across','obj_rel_across_anim')]:
    ga, gb = G(a), G(b)
    print(a, b, len(ga), len(gb), len(ga & gb), ga == gb)
# number of distinct grammatical sentences overall
alls = set()
for fn in os.listdir(T):
    if fn.endswith('.pickle'):
        for v in load(os.path.join(T, fn)).values():
            for t in v: alls.update(t)
print('distinct sentences in suite', len(alls))
