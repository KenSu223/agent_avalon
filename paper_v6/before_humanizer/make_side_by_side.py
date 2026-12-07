"""Paragraph-aligned, word-level side-by-side diff of two LaTeX section files -> HTML.

Usage: python3 make_side_by_side.py BEFORE.tex AFTER.tex OUT.html [SECTION_NUMBER] [TITLE]
"""
import difflib
import os
import html
import re
import sys

before_path, after_path, out_path = sys.argv[1:4]
SECTION = sys.argv[4] if len(sys.argv) > 4 else ""
TITLE = sys.argv[5] if len(sys.argv) > 5 else "introduction"


def lines(path):
    """Return [(label, text)]. Paragraphs are blank-line-separated blocks; numbering restarts per subsection.
    Equation environments are collapsed into one row, \\paragraph{} titles are joined to the next line."""
    keep, par, sub, prev_blank, mode, item = [], 0, 0, True, None, 0
    in_eq, eq_buf, pending_title = False, [], ""
    in_float, float_kind, float_buf = False, "", []
    for ln in open(path, encoding="utf-8").read().splitlines():
        s = ln.strip()
        if in_float:
            if re.match(r"\\end\{(table|figure)\*?\}", s):
                in_float = False
                cap = next((l for l in float_buf if l.startswith("\\caption")), "")
                cap = re.sub(r"^\\caption\{(.*)\}$", r"\1", cap)
                keep.append((f"{prefix(sub)}{float_kind}", f"[{float_kind} caption] " + cap))
            else:
                float_buf.append(s)
            continue
        if in_eq:
            eq_buf.append(s)
            if s.startswith("\\end{equation"):
                in_eq = False
                keep.append((f"{prefix(sub)}¶{par} eq.", "[equation] " + " ".join(eq_buf[1:-1])))
            continue
        if not s:
            prev_blank = True
            continue
        if s.startswith("%") or s.startswith("\\input") or s.startswith("\\label") or s.startswith("\\section") \
                or s in ("\\begin{abstract}", "\\end{abstract}"):
            continue
        if s.startswith("\\subsection"):
            sub, par, prev_blank = sub + 1, 0, True
            keep.append((f"{prefix(sub)}heading", s))
            continue
        if s.startswith("\\begin{equation"):
            in_eq, eq_buf = True, [s]
            continue
        m = re.match(r"\\begin\{(table|figure)\*?\}", s)
        if m:
            in_float, float_kind, float_buf = True, m.group(1), []
            continue
        if in_float:
            if re.match(r"\\end\{(table|figure)\*?\}", s):
                in_float = False
                cap = next((l for l in float_buf if l.startswith("\\caption")), "")
                cap = re.sub(r"^\\caption\{(.*)\}$", r"\1", cap)
                keep.append((f"{prefix(sub)}{float_kind}", f"[{float_kind} caption] " + cap))
            else:
                float_buf.append(s)
            continue
        if prev_blank:
            par += 1
            prev_blank = False
        if s.startswith("\\paragraph{") and s.endswith("}"):
            pending_title = s
            continue
        if pending_title:
            s, pending_title = pending_title + " " + s, ""
        if s.startswith("\\begin{enumerate"):
            mode, item = ("example" if "label=(" in s else "finding"), 0
            continue
        if s.startswith("\\end{enumerate"):
            mode = None
            continue
        if s.startswith("\\item"):
            item += 1
            keep.append((f"{prefix(sub)}¶{par} example ({item})" if mode == "example" else f"{prefix(sub)}¶{par} finding {item}", s))
        else:
            keep.append((f"{prefix(sub)}¶{par}", s))
    return keep


def prefix(sub):
    return f"{SECTION}.{sub} " if sub else ""


def load_macros(after):
    """Macro values from the paper's own number files, used only to make the page readable."""
    latex = os.path.dirname(os.path.dirname(os.path.realpath(after)))
    vals = {"cpa": "CPA", "pcs": "PCS"}
    files = [os.path.join(latex, "numbers.tex")]
    gen = os.path.join(latex, "generated")
    if os.path.isdir(gen):
        files += [os.path.join(gen, f) for f in sorted(os.listdir(gen)) if f.endswith(".tex")]
    for f in files:
        if os.path.exists(f):
            text = open(f, encoding="utf-8").read()
            for name, val in re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{\\mbox\{\$([+-])\$([^{}]*)\}\}", text) and \
                    [(n, sgn + v) for n, sgn, v in re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{\\mbox\{\$([+-])\$([^{}]*)\}\}", text)]:
                vals.setdefault(name, val)
            for name, val in re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{([^{}]*)\}", text):
                vals.setdefault(name, val.replace("\\%", "%"))
    return vals


MACROS = load_macros(after_path)


def short(key):
    m = re.match(r"([a-z]+)\D*?(\d{4})", key.strip())
    return f"{m.group(1).capitalize()} {m.group(2)}" if m else key.strip()


def cite(m):
    notes = [n.rstrip(";").strip() for n in re.findall(r"\[([^]]*)\]", m.group(1)) if n.strip()]
    keys = "; ".join(short(k) for k in m.group(2).split(","))
    return "[" + "; ".join(notes + [keys]) + "]"


MATH = {r"\Delta ": "Δ", r"\Delta": "Δ", r"\approx": "≈", r"\hat g": "ĝ", r"\kappa": "κ", r"\tau_b": "τ_b",
        r"\Pr": "Pr", r"\mid": "|", r"\,": " ", r"\quad": " ", r"\\": " "}


def tidy(s):
    s = re.sub(r"\\cite[pt]?((?:\[[^]]*\])*)\{([^}]*)\}", cite, s)
    s = re.sub(r"\\S\\ref\{([^}]*)\}", r"§\1", s)
    s = re.sub(r"Figure~\\ref\{([^}]*)\}", r"Figure \1", s)
    s = re.sub(r"\\textcolor\{[^}]*\}\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\emph\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(sub)?section\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\\paragraph\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\pending\{", "[PENDING: ", s)
    s = re.sub(r"\\ref\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\([A-Za-z]+)\{\}", lambda m: "⟨" + MACROS[m.group(1)] + "⟩" if m.group(1) in MACROS else m.group(0), s)
    s = re.sub(r"\\(cpa|pcs)\b", lambda m: MACROS[m.group(1)], s)
    s = s.replace("\\item", "•").replace("~", " ").replace("``", "“").replace("''", "”")
    s = s.replace("\\dots", "…").replace("--", "–")
    for k, v in MATH.items():
        s = s.replace(k, v)
    s = s.replace("$", "")
    return s


def diff_html(a, b):
    ta, tb = tidy(a).split(" "), tidy(b).split(" ")
    left, right = [], []
    sm = difflib.SequenceMatcher(a=ta, b=tb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        A = html.escape(" ".join(ta[i1:i2]))
        B = html.escape(" ".join(tb[j1:j2]))
        if op == "equal":
            left.append(A)
            right.append(B)
        else:
            if A:
                left.append(f"<del>{A}</del>")
            if B:
                right.append(f"<ins>{B}</ins>")
    return " ".join(left), " ".join(right)


la, lb = lines(before_path), lines(after_path)
assert [l for l, _ in la] == [l for l, _ in lb], "paragraph structure differs"
labels = [l for l, _ in la]
la, lb = [t for _, t in la], [t for _, t in lb]

rows, n_changed = [], 0
for lab, a, b in zip(labels, la, lb):
    L, R = diff_html(a, b)
    changed = a != b
    n_changed += changed
    cls = "chg" if changed else "same"
    tag = "changed" if changed else "unchanged"
    rows.append(f'<tr class="{cls}"><td class="lab">{lab}<br><span>{tag}</span></td>'
                f'<td>{L}</td><td>{R}</td></tr>')

page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{TITLE}: before vs after</title>
<style>
body{{font:15px/1.55 Georgia,serif;margin:24px;color:#222;background:#fff}}
h1{{font:600 18px system-ui,sans-serif;margin:0 0 4px}}
p.note{{font:13px system-ui,sans-serif;color:#555;margin:0 0 16px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed}}
th{{font:600 13px system-ui,sans-serif;text-align:left;padding:6px 10px;border-bottom:2px solid #ccc;position:sticky;top:0;background:#fff}}
td{{overflow-wrap:anywhere;vertical-align:top;padding:10px;border-bottom:1px solid #e5e5e5}}
td.lab{{width:84px;font:600 12px system-ui,sans-serif;color:#444}}
td.lab span{{font-weight:400;color:#888}}
tr.same td:not(.lab){{color:#888}}
tr.chg td.lab{{border-left:3px solid #d98e04}}
del{{background:#fde2e1;color:#9b1c1c;text-decoration:line-through}}
ins{{background:#dcf5e3;color:#14532d;text-decoration:none}}
</style></head><body>
<h1>paper_v6 {TITLE}: before vs after academic-humanizer</h1>
<p class="note">Left: {html.escape(os.path.realpath(before_path).split('/paper_v6/')[-1])}. Right: {html.escape(os.path.realpath(after_path).split('/paper_v6/')[-1])}. Red = removed, green = added.
{n_changed} of {len(rows)} blocks changed. For readability only: citations shown as [Author year], and number macros replaced by their current values in ⟨angle brackets⟩. The .tex files still use the macros.</p>
<table><tr><th></th><th>Before</th><th>After</th></tr>
{''.join(rows)}
</table></body></html>"""
open(out_path, "w", encoding="utf-8").write(page)
print(f"wrote {out_path}: {n_changed}/{len(rows)} blocks changed")
