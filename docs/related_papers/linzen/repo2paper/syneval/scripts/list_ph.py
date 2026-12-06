import re, collections
src = open('/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/draft/main.tex', encoding='utf-8').read()
body = src.split(r'\begin{document}')[1]
# placeholders via \PH{...} (allow one level of nested braces)
pat = re.compile(r'\\PH\{((?:[^{}]|\{[^{}]*\})*)\}')
items = [(m.start(), m.group(1)) for m in pat.finditer(body)]
print('PH macro uses:', len(items))
c = collections.Counter(t for _, t in items)
for t, n in c.items(): print(n, '|', t)
print('phbox figures:', body.count(r'\phbox{'))
