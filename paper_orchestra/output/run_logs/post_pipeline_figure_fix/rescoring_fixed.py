
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patheffects as patheffects
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FormatStrFormatter, MultipleLocator

# ---------------------------------------------------------------- rcParams
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'Liberation Sans', 'DejaVu Sans'],
    'mathtext.fontset': 'custom',
    'mathtext.rm': 'sans',
    'mathtext.it': 'sans:italic',
    'mathtext.bf': 'sans:bold',
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'axes.linewidth': 0.6,
    'axes.edgecolor': '#333333',
    'legend.frameon': False,
})

# ---------------------------------------------------------------- data
labels_a = ['raw_rag', 'Mem0 2.2.1', 'LangMem', 'LlamaIndex facts', 'Mem0 1.0.11',
            'Gemini CLI', 'neutral rewrite', 'OpenHands', 'Aider', 'LangChain summary',
            'Anthropic API', 'Codex']
class_a = ['retrieval', 'append', 'local', 'fact', 'local', 'rewrite', 'rewrite',
           'rewrite', 'rewrite', 'rewrite', 'rewrite', 'rewrite']
accA_a = [0.586, 0.405, 0.346, 0.292, 0.206, 0.181, 0.150, 0.095, 0.083, 0.094, 0.075, 0.071]
accF_a = [0.590, 0.419, 0.362, 0.312, 0.218, 0.190, 0.171, 0.119, 0.106, 0.121, 0.095, 0.097]
cpaF_a = [0.515, 0.353, 0.288, 0.258, 0.164, 0.139, 0.129, 0.071, 0.071, 0.065, 0.054, 0.049]
abstA_a = [0.119, 0.244, 0.329, 0.384, 0.471, 0.521, 0.578, 0.634, 0.726, 0.638, 0.698, 0.616]
empty_a = 0.105
oracle_a = 0.762

labels_b = ['Mem0 2.2.1', 'raw_rag', 'LlamaIndex facts', 'Gemini CLI', 'Aider',
            'LangChain summary', 'Mem0 1.0.11†', 'Anthropic API', 'neutral rewrite',
            'Codex', 'OpenHands']
class_b = ['append', 'retrieval', 'fact', 'rewrite', 'rewrite', 'rewrite', 'local',
           'rewrite', 'rewrite', 'rewrite', 'rewrite']
accA_b = [0.770, 0.490, 0.190, 0.180, 0.150, 0.210, 0.350, 0.240, 0.250, 0.150, 0.180]
accF_b = [0.770, 0.520, 0.420, 0.290, 0.350, 0.330, 0.320, 0.300, 0.350, 0.280, 0.260]
cpaF_b = [0.696, 0.457, 0.152, 0.043, 0.022, 0.022, 0.022, 0.022, 0.000, 0.000, 0.000]
abstA_b = [0.110, 0.370, 0.670, 0.670, 0.780, 0.630, 0.200, 0.550, 0.530, 0.780, 0.620]
empty_b = None  # post-pipeline fix: the log has no RULER-QA1-specific Empty forced accuracy (0.262 is the pooled MemoryAgentBench value)
oracle_b = 0.978

band = {'retrieval': '#E3EEF9', 'append': '#E5F3E5', 'local': '#FDF1DC',
        'fact': '#EFE6F5', 'rewrite': '#EDEDED'}
class_order = ['retrieval', 'append', 'local', 'fact', 'rewrite']
class_names = ['Retrieval over raw history', 'Append-only', 'Local update/delete',
               'Fact block', 'Whole-memory rewrite']

CMAP = 'YlOrRd'
VMIN, VMAX = 0.0, 0.8
CONN = '#555555'
FORCED = '#1F3B73'
EMPTY_C = '#8C8C8C'
ORACLE_C = '#01665E'

# ---------------------------------------------------------------- figure
fig = plt.figure(figsize=(5.5, 4.0), facecolor='white')
ax_a = fig.add_axes([0.178, 0.30, 0.313, 0.60])
ax_b = fig.add_axes([0.673, 0.30, 0.313, 0.60])
cax = fig.add_axes([0.70, 0.12, 0.25, 0.022])


def draw_panel(ax, labels, classes, accA, accF, cpaF, abstA, empty, oracle,
               title1, title2):
    n = len(labels)
    ys = list(range(n))

    # 1. limits (inverted y; header strip from -1.15 to -0.5)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(n - 0.5, -1.15)

    # 2. row bands and separators
    for y, cl in zip(ys, classes):
        ax.axhspan(y - 0.5, y + 0.5, facecolor=band[cl], edgecolor='none', zorder=0)
    for y in range(n - 1):
        ax.axhline(y + 0.5, color='white', lw=0.5, zorder=0.3)

    # 3. gridlines
    for x in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        ax.axvline(x, color='#D0D0D0', lw=0.45, zorder=0.5)

    # 4. reference lines
    if empty is not None:
        ax.axvline(empty, color=EMPTY_C, lw=0.9, linestyle=(0, (4, 2)), zorder=1)
    ax.axvline(oracle, color=ORACLE_C, lw=1.2, linestyle=(0, (1, 1.5)),
               dash_capstyle='round', zorder=1)

    # 5. reference-line labels in header strip
    halo_w = [patheffects.withStroke(linewidth=1.5, foreground='white')]
    if empty is not None:
        ax.text(empty + 0.015, -0.83, 'Empty {:.3f}'.format(empty), fontsize=6,
                color='#6E6E6E', ha='left', va='center', zorder=6, path_effects=halo_w)
    ax.text(oracle - 0.015, -0.83, 'Oracle {:.3f}'.format(oracle), fontsize=6,
            color=ORACLE_C, ha='right', va='center', zorder=6, path_effects=halo_w)

    # 6. forcing-gain connectors
    for y, a, f in zip(ys, accA, accF):
        gain = round(f - a, 3)
        if abs(gain) >= 0.09:
            ax.annotate('', xy=(f, y), xytext=(a, y),
                        arrowprops=dict(arrowstyle='-|>,head_length=0.5,head_width=0.25',
                                        mutation_scale=6, color=CONN, lw=0.8,
                                        shrinkA=4, shrinkB=2.5),
                        zorder=2)
        elif abs(gain) > 0:
            ax.plot([a, f], [y, y], color=CONN, lw=0.8, solid_capstyle='butt', zorder=2)

    # 7. markers
    ax.scatter(accA, ys, s=56, marker='o', c=abstA, cmap=CMAP, vmin=VMIN, vmax=VMAX,
               edgecolors='black', linewidths=0.8, zorder=3, clip_on=False)
    ax.scatter(cpaF, ys, s=24, marker='s', c='black', edgecolors='white',
               linewidths=0.4, zorder=4, clip_on=False)
    ax.scatter(accF, ys, s=20, marker='o', c=FORCED, edgecolors='white',
               linewidths=0.4, zorder=5, clip_on=False)

    # 8. axes styling
    for side in ['top', 'right', 'left']:
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_linewidth(0.6)
    ax.spines['bottom'].set_color('#333333')

    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.xaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    ax.xaxis.set_minor_locator(MultipleLocator(0.1))
    ax.tick_params(axis='x', which='major', direction='out', length=2.5, width=0.6,
                   color='#333333', labelsize=6.5)
    ax.tick_params(axis='x', which='minor', length=1.5, width=0.5, color='#333333')
    ax.set_xlabel('Score (raw accuracy or CPA)', fontsize=7, labelpad=2)

    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=7)
    ax.tick_params(axis='y', length=0, pad=3)

    # 9. panel titles
    ax.annotate(title1, xy=(0, 1), xycoords='axes fraction', xytext=(0, 15),
                textcoords='offset points', ha='left', va='bottom', fontsize=8,
                fontweight='bold', annotation_clip=False)
    ax.annotate(title2, xy=(0, 1), xycoords='axes fraction', xytext=(0, 4),
                textcoords='offset points', ha='left', va='bottom', fontsize=7,
                color='#333333', annotation_clip=False)

    # re-apply limits (safety)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(n - 0.5, -1.15)


draw_panel(ax_a, labels_a, class_a, accA_a, accF_a, cpaF_a, abstA_a, empty_a, oracle_a,
           '(a) LoCoMo cat. 1–4', '(12 systems; 1,091 prior-resistant items)')
draw_panel(ax_b, labels_b, class_b, accA_b, accF_b, cpaF_b, abstA_b, empty_b, oracle_b,
           '(b) MemoryAgentBench RULER-QA1', '(11 systems; 46 prior-resistant items)')


# ---------------------------------------------------------------- annotations
def note(ax, x, y, lines, color, halo, **kw):
    ax.text(x, y, '\n'.join(lines), fontsize=6, linespacing=1.15, zorder=6,
            clip_on=False, ha='left', va='center', color=color,
            path_effects=[patheffects.withStroke(linewidth=1.5, foreground=halo)], **kw)


def bracket(ax, x, y0, y1):
    ax.plot([x - 0.015, x, x, x - 0.015], [y0, y0, y1, y1], color=CONN, lw=0.7,
            zorder=6, clip_on=False)


# Panel (a)
bracket(ax_a, 0.25, 4.65, 11.35)
note(ax_a, 0.27, 8.0,
     ['Rewrite systems (7):',
      r'CPA$_\mathrm{F}$ 0.05–0.14;',
      r'acc$_\mathrm{F}$ 0.095–0.19,',
      '5 of 7 within ±0.016',
      'of Empty floor'],
     '#333333', '#EDEDED')
note(ax_a, 0.30, 4.0,
     ['Forcing gain',
      '≤ +0.027 (all 12)'],
     FORCED, '#FDF1DC', fontstyle='italic')

# Panel (b)
note(ax_b, 0.45, 2, ['+0.23 (forcing only)'], FORCED, '#EFE6F5')
note(ax_b, 0.38, 4, ['+0.20'], FORCED, '#EDEDED')
bracket(ax_b, 0.57, 2.62, 10.38)
note(ax_b, 0.59, 8.5,
     ['8 of 11 systems:',
      r'CPA$_\mathrm{F}$ ≤ 0.05,',
      r'acc$_\mathrm{A}$ 0.15–0.35'],
     '#333333', '#EDEDED')

# ---------------------------------------------------------------- K1 legend
handles = [
    Line2D([], [], ls='none', marker='o', markersize=7.5,
           markerfacecolor=plt.get_cmap(CMAP)(0.5), markeredgecolor='black',
           markeredgewidth=0.8),
    Line2D([], [], ls='none', marker='o', markersize=4.5, markerfacecolor=FORCED,
           markeredgecolor='white', markeredgewidth=0.4),
    Line2D([], [], color=CONN, lw=0.8, marker='>', markersize=3.5,
           markerfacecolor=CONN, markeredgewidth=0),
    Line2D([], [], ls='none', marker='s', markersize=4.9, markerfacecolor='black',
           markeredgecolor='white', markeredgewidth=0.4),
    Line2D([], [], color=EMPTY_C, lw=0.9, linestyle=(0, (4, 2))),
    Line2D([], [], color=ORACLE_C, lw=1.2, linestyle=(0, (1, 1.5))),
]
leg_labels = [
    r'Native acc. (acc$_\mathrm{A}$); fill = abstention',
    r'Forced acc. (acc$_\mathrm{F}$)',
    'Forcing gain (memory unchanged)',
    r'CPA$_\mathrm{F}$ (prior-resistant items)',
    'Empty system, forced acc. (a only)',
    r'Oracle CPA$_\mathrm{F}$',
]
fig.legend(handles, leg_labels, loc='upper left', bbox_to_anchor=(0.01, 0.19), ncol=2,
           fontsize=6.5, handlelength=1.8, handletextpad=0.5, columnspacing=1.2,
           labelspacing=0.35, borderaxespad=0)

# ---------------------------------------------------------------- K2 colourbar
sm = matplotlib.cm.ScalarMappable(norm=matplotlib.colors.Normalize(vmin=VMIN, vmax=VMAX),
                                  cmap=CMAP)
sm.set_array([])
cb = fig.colorbar(sm, cax=cax, orientation='horizontal', ticks=[0, 0.2, 0.4, 0.6, 0.8])
cb.ax.tick_params(labelsize=6, length=1.5, width=0.5)
cb.set_label(r'Native abstention rate (abst$_\mathrm{A}$)', fontsize=6.5, labelpad=2)
cb.ax.xaxis.set_label_position('top')
cb.outline.set_linewidth(0.4)
cb.outline.set_edgecolor('#333333')

# ---------------------------------------------------------------- K3 class legend
fig.legend(handles=[Patch(facecolor=band[k], edgecolor='#BDBDBD', linewidth=0.5)
                    for k in class_order],
           labels=class_names, loc='lower center', bbox_to_anchor=(0.5, 0.01), ncol=5,
           fontsize=6.5, handlelength=1.0, handleheight=1.0, handletextpad=0.4,
           columnspacing=1.0, borderaxespad=0)

# ---------------------------------------------------------------- save
