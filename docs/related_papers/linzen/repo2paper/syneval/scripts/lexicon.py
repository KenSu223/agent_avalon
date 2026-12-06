import sys, os, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
T = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo/EMNLP2018/templates'
def slots(name, key, regex):
    obj = load(os.path.join(T, name + '.pickle'))
    vals = collections.defaultdict(set)
    for g, *_ in obj[key]:
        m = re.fullmatch(regex, g)
        assert m, g
        for k, v in m.groupdict().items(): vals[k].add(v)
    return {k: sorted(v) for k, v in vals.items()}
print(slots('obj_rel_across_anim', 'sing_MS_MV_sing_ES_EV', r'the (?P<MS>.+?) that the (?P<ES>.+?) (?P<EV>likes|admires|hates|loves) (?P<MV>.+)'))
print(slots('obj_rel_across_inanim', 'sing_IS_IV_sing_ES_EV', r'the (?P<IS>.+?) that the (?P<ES>.+?) (?P<EV>likes|admires|hates|loves) (?P<IV>.+)'))
print(slots('prep_anim', 'sing_MS_MV_sing_ES', r'the (?P<MS>\w+) (?P<P>.+?) the (?P<ES>(security |taxi )?\w+) (?P<MV>laughs|swims|smiles|is .+)'))
print(slots('prep_inanim', 'sing_IS_IV_sing_ES', r'the (?P<IS>(television )?\w+) (?P<P>from|by) the (?P<ES>(security |taxi )?\w+) (?P<IV>.+)'))
print(slots('sent_comp', 'sing_MS_MV_sing_BS', r'the (?P<BS>\w+) (?P<BV>\w+) the (?P<MS>\w+) (?P<MV>.+)'))
print(slots('simple_reflexives', 'sing_MS_ANPHR', r'the (?P<MS>\w+) (?P<RMV>\w+) (?P<A>\w+)'))
print(slots('long_vp_coord', 'sing_MS_LMV_LMV', r'the (?P<MS>\w+) (?P<LMV>.+?) and (?P<LMV2>.+)'))
print(slots('npi_across_anim', 'past', r'(?P<NO>no|few) (?P<MS>\w+) that the (?P<ES>.+?) (?P<EV>like|admire|hate|love) have ever (?P<APMV>.+)'))
print(slots('npi_across_inanim', 'future', r'(?P<NO>no|few) (?P<IS>.+?) that the (?P<ES>.+?) (?P<EV>like|admire|hate|love) will ever (?P<IFMV>.+)'))
