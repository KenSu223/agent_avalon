"""Figure: best achievable accuracy of a bounded-context model as a function of its context size k
(n-gram order n = k+1), per construction, implied by the matched-pair design."""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safeload import load
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
T = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/repo/EMNLP2018/templates'
OUT = '/private/tmp/claude-501/-Users-kensu--claude-spares-spare-eyaqu8/7aab4ff3-f653-4d9b-9166-080dc641b816/scratchpad/repo2paper/syneval/draft'
GROUPS = [
 ('Local agreement (4 constr.)', ['simple_agrmt', 'sent_comp', 'obj_rel_within_anim', 'obj_rel_within_inanim', 'obj_rel_no_comp_within_anim', 'obj_rel_no_comp_within_inanim']),
 ('Local reflexives (2)', ['simple_reflexives', 'reflexive_sent_comp']),
 ('Short VP coordination', ['vp_coord']),
 ('Across subject RC', ['subj_rel']),
 ('Across object RC, no that', ['obj_rel_no_comp_across_anim', 'obj_rel_no_comp_across_inanim']),
 ('Across PP', ['prep_anim', 'prep_inanim']),
 ('Across object RC', ['obj_rel_across_anim', 'obj_rel_across_inanim']),
 ('Long VP coord.; refl. across RC', ['long_vp_coord', 'reflexives_across']),
]
def dists(names):
    ds = []
    for name in names:
        obj = load(os.path.join(T, name + '.pickle'))
        for k, items in obj.items():
            other = ('plur_' if k.startswith('sing') else 'sing_') + k[5:]
            for (g, u), (g2, u2) in zip(items, obj[other]):
                tg, tu, tu2 = g.split(), u.split(), u2.split()
                t = [i for i in range(len(tg)) if tg[i] != tu[i]][0]
                s = max(i for i in range(len(tg)) if tg[i] != tu2[i])
                ds.append(t - s)
    return ds
K = list(range(0, 9))
data = {}
for label, names in GROUPS:
    ds = dists(names)
    n = len(ds)
    data[label] = [sum(1 for d in ds if d <= k) / n + 0.5 * sum(1 for d in ds if d > k) / n for k in K]
json.dump({'k': K, 'bounds': data}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fig_reach.json'), 'w'), indent=1)
plt.rcParams.update({'font.size': 7.5, 'font.family': 'serif', 'axes.linewidth': 0.6})
fig, ax = plt.subplots(figsize=(3.05, 2.9))
colors = ['#9e9e9e', '#bdbdbd', '#4c72b0', '#55a868', '#8172b2', '#ccb974', '#c44e52', '#000000']
styles = ['-', '--', '-', '-', '-', '-', '-', '-']
markers = ['o', 'o', 's', '^', 'v', 'D', 'P', 'X']
offs = [0.012, 0.004, -0.004, 0.0, -0.008, 0.0, -0.012, -0.016]
for (label, _), c, ls, m, o in zip(GROUPS, colors, styles, markers, offs):
    y = [100 * (v + o * 0) for v in data[label]]
    ax.plot([k + o * 4 for k in K], y, ls, color=c, marker=m, ms=3.2, lw=1.1, label=label)
ax.axvline(4, color='#666666', lw=0.6, ls=':')
ax.text(4.1, 101.5, '5-gram', fontsize=6.5, color='#444444', va='bottom')
ax.set_xlabel('Context size $k$ (preceding words visible)')
ax.set_ylabel('Best achievable accuracy (%)')
ax.set_xticks(K)
ax.set_ylim(46, 106)
ax.set_yticks([50, 60, 70, 80, 90, 100])
ax.grid(axis='y', lw=0.3, color='#dddddd')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
ax.legend(fontsize=6.0, frameon=False, loc='upper center', bbox_to_anchor=(0.42, -0.19), ncol=2, handlelength=1.8, columnspacing=0.8, borderaxespad=0.0)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(OUT, 'reach.pdf'), bbox_inches='tight', pad_inches=0.02)
for label in data: print(label, [round(100*v, 1) for v in data[label]])
