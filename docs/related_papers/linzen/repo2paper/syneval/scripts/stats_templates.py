import sys, os, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
ROOT = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo'
out = {}
for d in ['EMNLP2018/templates', 'EMNLP2018/old-templates', 'data/templates']:
    out[d] = {}
    for p in sorted(glob.glob(os.path.join(ROOT, d, '*.pickle'))):
        name = os.path.basename(p)[:-7]
        obj = load(p)
        sub = {k: len(v) for k, v in obj.items()}
        ex = {k: v[0] for k, v in obj.items()}
        out[d][name] = {'n_total': sum(sub.values()), 'subcases': sub, 'example': ex}
        print(d, name, sum(sub.values()), sub)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'template_stats.json'), 'w'), indent=1)
