"""Apply exact, unique string replacements to a file. Usage: python3 -I apply_edits.py FILE EDITS.py
EDITS.py defines EDITS = [(old, new), ...]."""
import sys, runpy
path, edits_file = sys.argv[1], sys.argv[2]
edits = runpy.run_path(edits_file)['EDITS']
s = open(path, encoding='utf-8').read()
for i, (old, new) in enumerate(edits):
    c = s.count(old)
    if c != 1:
        sys.exit(f'edit {i}: expected 1 occurrence, found {c}: {old[:80]!r}')
    s = s.replace(old, new)
open(path, 'w', encoding='utf-8').write(s)
print(f'applied {len(edits)} edits')
