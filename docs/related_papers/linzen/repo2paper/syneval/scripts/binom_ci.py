import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, 'design_analysis.json')))
out = {}
for rid, v in res.items():
    n = v['n']
    out[rid] = {'n': n, 'ci95_halfwidth_at_50_pct_points': round(100 * 1.96 * math.sqrt(0.25 / n), 2)}
    print(rid, n, out[rid]['ci95_halfwidth_at_50_pct_points'])
json.dump(out, open(os.path.join(HERE, 'binom_ci.json'), 'w'), indent=1)
