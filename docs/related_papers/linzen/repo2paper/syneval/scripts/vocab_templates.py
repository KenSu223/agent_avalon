import sys, os, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
ROOT = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo'
d = sys.argv[1] if len(sys.argv) > 1 else 'EMNLP2018/templates'
allwords = collections.Counter()
for p in sorted(glob.glob(os.path.join(ROOT, d, '*.pickle'))):
    name = os.path.basename(p)[:-7]
    obj = load(p)
    print('=====', name)
    for k, v in obj.items():
        print('  ', k, '| e.g.', ' || '.join(v[0]), '| last:', ' || '.join(v[-1]))
    # vocabulary of grammatical sentences
    words = collections.Counter()
    for k, v in obj.items():
        for tup in v:
            for s in tup:
                words.update(s.split())
    allwords.update(words)
    print('   vocab size', len(words))
print('TOTAL vocab', len(allwords))
print(sorted(allwords))
