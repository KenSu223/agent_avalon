import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
REPO = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo'
T = os.path.join(REPO, 'EMNLP2018/templates')
uni = collections.Counter()
for line in open(os.path.join(REPO, 'data/ccg_data/train.txt'), encoding='utf-8'):
    line = line.rstrip('\n')
    if line: uni[line.split('\t')[0].lower()] += 1
vocab = set()
for fn in os.listdir(T):
    if fn.endswith('.pickle'):
        for k, items in load(os.path.join(T, fn)).items():
            for tup in items:
                for s in tup: vocab.update(s.split())
cov = sorted(w for w in vocab if uni[w] > 0)
miss = sorted(w for w in vocab if uni[w] == 0)
rare = sorted((uni[w], w) for w in vocab if 0 < uni[w] < 5)
print('types', len(vocab), 'covered', len(cov), 'missing', len(miss))
print('missing:', miss)
print('rare (<5):', rare)
pairs = [('is','are'),('laughs','laugh'),('swims','swim'),('smiles','smile'),('likes','like'),('admires','admire'),('hates','hate'),('loves','love'),('brings','bring'),('interests','interest'),('knows','know'),('enjoys','enjoy'),('writes','write'),('himself','themselves'),('herself','themselves')]
for a,b in pairs: print(a, uni[a], b, uni[b])
json.dump({'types': len(vocab), 'covered': len(cov), 'missing': miss, 'rare': rare,
           'pairs': {f'{a}/{b}': [uni[a], uni[b]] for a,b in pairs}},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vocab_cov.json'), 'w'), indent=1)
