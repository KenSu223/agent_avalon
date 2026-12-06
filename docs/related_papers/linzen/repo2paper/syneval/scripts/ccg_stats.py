"""Statistics of the CCG supertagging corpus shipped in the repo (data/ccg_data)."""
import collections, json, os
D = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo/data/ccg_data'
def read(fn):
    sents, cur = [], []
    for line in open(os.path.join(D, fn), encoding='utf-8'):
        line = line.rstrip('\n')
        if line == '':
            if cur: sents.append(cur); cur = []
        else:
            w, t = line.split('\t'); cur.append((w, t))
    if cur: sents.append(cur)
    return sents
out = {}
for fn in ['train.txt', 'valid.txt', 'test.txt']:
    s = read(fn)
    toks = sum(len(x) for x in s)
    tags = collections.Counter(t for x in s for _, t in x)
    out[fn] = {'sentences': len(s), 'tokens': toks, 'tag_types': len(tags)}
    print(fn, out[fn])
train = read('train.txt')
tags = collections.Counter(t for x in train for _, t in x)
out['tags_freq_ge10'] = sum(1 for t, c in tags.items() if c >= 10)
# relative pronoun categories
SUBJ_REL = '(NP\\NP)/(S[dcl]\\NP)'
OBJ_REL = '(NP\\NP)/(S[dcl]/NP)'
relw = {'that', 'which', 'who', 'whom'}
cnt = collections.Counter(); sent_has = collections.Counter()
for x in train:
    seen = set()
    for w, t in x:
        if w.lower() in relw and t in (SUBJ_REL, OBJ_REL):
            k = 'subj_rel' if t == SUBJ_REL else 'obj_rel'
            cnt[(k, w.lower())] += 1; seen.add(k)
            if w.lower() == 'that': seen.add(k + '_that')
    for k in seen: sent_has[k] += 1
out['relpron_tokens'] = {f'{a}:{b}': c for (a, b), c in sorted(cnt.items())}
out['sentences_with'] = dict(sent_has)
# what categories does 'that' take overall
that_tags = collections.Counter(t for x in train for w, t in x if w.lower() == 'that')
out['that_top_tags'] = that_tags.most_common(8)
# reflexives, NPI ever, determiners
words = collections.Counter(w.lower() for x in train for w, _ in x)
for w in ['himself', 'herself', 'themselves', 'itself', 'ever', 'no', 'few', 'most', 'many', 'the', 'some']:
    out['count_' + w] = words[w]
out['sentences_with_ever'] = sum(1 for x in train if any(w.lower() == 'ever' for w, _ in x))
out['sentences_with_reflexive'] = sum(1 for x in train if any(w.lower() in ('himself','herself','themselves') for w, _ in x))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ccg_stats.json'), 'w'), indent=1)
for k, v in out.items():
    if not k.endswith('.txt'): print(k, v)
