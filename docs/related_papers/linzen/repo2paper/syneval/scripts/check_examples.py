import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
T = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo/EMNLP2018/templates'
EX = [
 ('simple_agrmt', ('the author laughs', 'the author laugh')),
 ('sent_comp', ('the mechanics said the author laughs', 'the mechanics said the author laugh')),
 ('vp_coord', ('the author laughs and swims', 'the author laughs and swim')),
 ('long_vp_coord', ('the author knows many different foreign languages and likes to watch television shows', 'the author knows many different foreign languages and like to watch television shows')),
 ('prep_anim', ('the author next to the ministers laughs', 'the author next to the ministers laugh')),
 ('subj_rel', ('the author that likes the ministers laughs', 'the author that likes the ministers laugh')),
 ('obj_rel_across_anim', ('the author that the ministers like laughs', 'the author that the ministers like laugh')),
 ('obj_rel_no_comp_across_anim', ('the author the ministers like laughs', 'the author the ministers like laugh')),
 ('obj_rel_within_anim', ('the author that the ministers like laughs', 'the author that the ministers likes laughs')),
 ('obj_rel_no_comp_within_anim', ('the author the ministers like laughs', 'the author the ministers likes laughs')),
 ('obj_rel_across_inanim', ('the movie that the ministers like is good', 'the movie that the ministers like are good')),
 ('simple_reflexives', ('the author hurt himself', 'the author hurt themselves')),
 ('reflexive_sent_comp', ('the mechanics said the author hurt himself', 'the mechanics said the author hurt themselves')),
 ('reflexives_across', ('the author that the ministers like hurt himself', 'the author that the ministers like hurt themselves')),
 ('simple_npi_anim', ('no authors have ever been famous', 'the authors have ever been famous', 'most authors have ever been famous')),
 ('npi_across_anim', ('no authors that the ministers like have ever been famous', 'the authors that no ministers like have ever been famous', 'most authors that the ministers like have ever been famous')),
 ('obj_rel_across_anim', ('the authors that the minister likes laugh', 'the authors that the minister likes laughs')),
 ('obj_rel_across_anim', ('the author that the minister likes laughs', 'the author that the minister likes laugh')),
 ('obj_rel_across_anim', ('the authors that the ministers like laugh', 'the authors that the ministers like laughs')),
 ('npi_across_anim', ('few authors that the ministers like will ever be famous', 'the authors that few ministers like will ever be famous', 'many authors that the ministers like will ever be famous')),
]
for name, ex in EX:
    obj = load(os.path.join(T, name + '.pickle'))
    found = [k for k, v in obj.items() if tuple(ex) in set(tuple(t) for t in v)]
    print(name, found, ex[0])
