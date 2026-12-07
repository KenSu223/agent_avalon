"""Export paper_v6/latex into a clean LaTeX project for Overleaf.

Usage:
  python3 -I export_overleaf.py OUT_DIR [--keep-pending] [--appendix keep|drop] [--no-split]

See OVERLEAF_SYNC.md for how the export reaches Overleaf.

Default (collaborator draft):
  * drops everything that waits on an experiment: floats and paragraphs that contain \\pending{...},
    standalone \\pending lines, and section headings left empty by that (the Limitations stub);
  * --appendix keep (default, chosen by the PI on 2026-12-06) keeps the appendix headings without the
    placeholder note, so the "(Appendix X)" pointers resolve; --appendix drop leaves out the appendix
    and those pointers;
  * removes full-line % comments from main.tex and sections/ (internal notes);
  * writes one sentence per line in sections/ (same PDF; smaller merge conflicts in git);
  * copies only the figures the text includes; leaves out scripts/ and build outputs.

--keep-pending exports everything as it is locally (for after the results are in).

When OUT_DIR is a git repository (the real export), collaborator mode also writes EXPORT_MANIFEST.md
next to this script: every removed item with its source file, line and original text, plus a hash of
each source file, so a later session knows exactly what the shared version lacks. Test exports to a
plain directory leave the manifest alone; --manifest PATH forces a location.
The export fails if any \\pending survives in collaborator mode, or any appendix pointer survives
with --appendix drop, so new placeholders cannot slip through unnoticed.
"""
import argparse
import datetime
import hashlib
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
SRC = os.path.join(HERE, "latex")
REMOVED = []  # (file, kind, line, text) for the manifest

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--keep-pending", action="store_true")
ap.add_argument("--appendix", choices=["keep", "drop"], default="keep")
ap.add_argument("--no-split", action="store_true")
ap.add_argument("--manifest", default=None)
args = ap.parse_args()
OUT = os.path.realpath(args.out)
HIDE = not args.keep_pending
DROP_APPENDIX = HIDE and args.appendix == "drop"

STRUCTURAL = re.compile(r"\\(begin|end|label|section|subsection|input|centering|small|setlength|includegraphics|"
                        r"caption|fbox|appendix|bibliography|maketitle|title|author|documentclass|usepackage|"
                        r"newcommand|definecolor|usetikzlibrary|raggedbottom|draw|node)\b")
NO_SPLIT_ENVS = ("equation", "tikzpicture", "figure", "table")


def lineno(orig, snippet):
    """Line in orig where snippet starts, anchored on the snippet's longest (most distinctive) line."""
    lines = snippet.strip("\n").splitlines()
    if not lines:
        return "?"
    idx = max(range(len(lines)), key=lambda k: len(lines[k].strip()))
    anchor = lines[idx].strip()
    olines = orig.splitlines()
    for test in (lambda l: l.strip() == anchor, lambda l: anchor in l):
        hits = [i for i, l in enumerate(olines, 1) if test(l)]
        if hits:
            return hits[0] - idx
    return "?"


def strip_comments(text, rel=None):
    for i, ln in enumerate(text.splitlines(), 1):
        if ln.lstrip().startswith("%") and rel and not re.fullmatch(r"\s*%\s*-+\s*", ln):
            REMOVED.append((rel, "comment", i, ln.strip()))
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("%")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n") + "\n"


def blocks(text):
    return re.split(r"\n\s*\n", text.strip("\n"))


def drop_pending(text, rel="?", orig=""):
    def float_rule(m):
        if "\\pending" not in m.group(0):
            return m.group(0)
        REMOVED.append((rel, "float with placeholder", lineno(orig, m.group(0)), m.group(0).strip()))
        return ""
    # 1. floats (figure/table) whose body has a placeholder
    text = re.sub(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}\n?", float_rule, text, flags=re.S)
    # 2. lines that are only a placeholder
    kept = []
    for ln in text.splitlines():
        if re.fullmatch(r"\s*(\\noindent)?\\pending\{.*\}\s*", ln):
            REMOVED.append((rel, "placeholder line", lineno(orig, ln), ln.strip()))
        else:
            kept.append(ln)
    text = "\n".join(kept)
    out = []
    for b in blocks(text):
        if "\\pending{" in b:
            REMOVED.append((rel, "paragraph with placeholder", lineno(orig, b), b.strip()))
            continue  # 3. a paragraph that still uses a placeholder goes as a whole (not the macro definition)
        if re.fullmatch(r"\s*\\section\*?\{[^}]*\}\s*", b):
            REMOVED.append((rel, "heading left empty", lineno(orig, b), b.strip()))
            continue  # 4. a heading left with nothing under it (Limitations)
        out.append(b)
    return "\n\n".join(out) + "\n"


def drop_appendix_pointers(text, rel="?", orig=""):
    for m in re.finditer(r" \((?:intervals in )?Appendix~\\ref\{app:[^}]*\}\)|; Appendix~\\ref\{app:[^}]*\}(?=\))", text):
        REMOVED.append((rel, "appendix pointer", lineno(orig, text[max(0, m.start() - 40):m.end()]), m.group(0).strip()))
    text = re.sub(r" \((?:intervals in )?Appendix~\\ref\{app:[^}]*\}\)", "", text)
    text = re.sub(r"; Appendix~\\ref\{app:[^}]*\}\)", ")", text)
    return text


ABBREV = re.compile(r"(?:\be\.g|\bi\.e|\bet al|\bvs|\bcf|\bFig|\bEq|\bSec|\bApp)\.$")


def split_sentences(text):
    out, env = [], []
    for ln in text.splitlines():
        b = re.match(r"\s*\\begin\{(\w+)\*?\}", ln)
        e = re.match(r"\s*\\end\{(\w+)\*?\}", ln)
        if b and b.group(1) in NO_SPLIT_ENVS:
            env.append(b.group(1))
        if env or not ln.strip() or STRUCTURAL.match(ln.lstrip()):
            out.append(ln)
        else:
            parts, start = [], 0
            for m in re.finditer(r"([.?!])(\)?) (?=[A-Z\\(])", ln):
                head = ln[start:m.end(2)]
                if ABBREV.search(ln[start:m.end(1)]):
                    continue
                parts.append(head)
                start = m.end()
            parts.append(ln[start:])
            out.extend(parts)
        if e and env and e.group(1) == env[-1]:
            env.pop()
    return "\n".join(out) + "\n"


def process_tex(rel, text):
    is_prose = rel.startswith("sections/") and rel not in ("sections/stubs.tex", "sections/fig_example.tex")
    if HIDE and (rel == "main.tex" or rel.startswith("sections/")):
        orig = text
        text = strip_comments(text, rel)
        text = drop_pending(text, rel, orig)
        m = re.search(r"\\newcommand\{\\pending\}\[1\]\{[^\n]*\}\n", text)
        if m:
            REMOVED.append((rel, "placeholder macro definition", lineno(orig, m.group(0)), m.group(0).strip()))
            text = text.replace(m.group(0), "")  # unused once placeholders are gone
        if DROP_APPENDIX:
            text = drop_appendix_pointers(text, rel, orig)
            if rel == "main.tex" and "\\input{sections/stubs}\n" in text:
                REMOVED.append((rel, "appendix", lineno(orig, "\\input{sections/stubs}"), "\\input{sections/stubs}"))
                text = text.replace("\\input{sections/stubs}\n", "")
    if is_prose and not args.no_split:
        text = split_sentences(text)
    return text


if os.path.exists(OUT):
    keep = {".git"}
    for name in os.listdir(OUT):
        if name in keep:
            continue
        p = os.path.join(OUT, name)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
else:
    os.makedirs(OUT)

tex_files = ["main.tex", "numbers.tex"] + \
    [f"generated/{f}" for f in sorted(os.listdir(os.path.join(SRC, "generated"))) if f.endswith(".tex")] + \
    [f"sections/{f}" for f in sorted(os.listdir(os.path.join(SRC, "sections"))) if f.endswith(".tex")]
if DROP_APPENDIX:
    tex_files.remove("sections/stubs.tex")

written = {}
for rel in tex_files:
    text = open(os.path.join(SRC, rel), encoding="utf-8").read()
    text = process_tex(rel, text)
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8").write(text)
    written[rel] = text

for rel in ("acl.sty", "acl_natbib.bst", "refs.bib"):
    shutil.copy2(os.path.join(SRC, rel), os.path.join(OUT, rel))

used_figs = set()
for t in written.values():
    used_figs.update(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]*)\}", t))
for rel in sorted(used_figs):
    os.makedirs(os.path.join(OUT, os.path.dirname(rel)), exist_ok=True)
    shutil.copy2(os.path.join(SRC, rel), os.path.join(OUT, rel))

open(os.path.join(OUT, ".gitignore"), "w").write(
    "*.aux\n*.bbl\n*.blg\n*.log\n*.out\n*.fls\n*.fdb_latexmk\n*.synctex.gz\n*.pdf\n!figures/*.pdf\n")

problems = []
for rel, t in written.items():
    if HIDE and "\\pending{" in t:  # the macro definition reads "\pending}", so it does not match
        problems.append(f"{rel}: \\pending left")
    if DROP_APPENDIX and "Appendix~\\ref" in t:
        problems.append(f"{rel}: appendix pointer left")
if problems:
    sys.exit("EXPORT FAILED:\n  " + "\n  ".join(sorted(set(problems))))

mode = "full" if not HIDE else f"collaborator (appendix {args.appendix})"
print(f"exported {len(written)} tex files, {len(used_figs)} figures to {OUT} [{mode}]")

manifest = args.manifest or (os.path.join(HERE, "EXPORT_MANIFEST.md")
                             if HIDE and os.path.isdir(os.path.join(OUT, ".git")) else None)
if manifest:
    KIND_ZH = {"float with placeholder": "整个图表（含占位）", "paragraph with placeholder": "整段（含占位）",
               "placeholder line": "单独一行的占位", "heading left empty": "删空后的标题",
               "placeholder macro definition": "占位宏的定义", "appendix pointer": "附录引用",
               "appendix": "整个附录", "comment": "注释行"}
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    L = [f"# 协作者版导出清单（自动生成，{now}）", "",
         "由 `export_overleaf.py` 在导出到 git 仓库时写出，请勿手改；每次正式导出都会覆盖。",
         f"导出目标：`{OUT}`；模式：{mode}；每句一行：{'否' if args.no_split else '是'}。",
         "怎么用实验结果补回、各项对应哪个 Track：见 `OVERLEAF_SYNC.md` 的“补回清单”。", "",
         "## 导出时的源文件（`paper_v6/latex/`，sha256 前 12 位）", ""]
    for rel in tex_files:
        h = hashlib.sha256(open(os.path.join(SRC, rel), "rb").read()).hexdigest()[:12]
        L.append(f"- `{rel}` {h}")
    content = [r for r in REMOVED if r[1] != "comment"]
    comments = [r for r in REMOVED if r[1] == "comment"]
    L += ["", f"## 去掉的正文内容（{len(content)} 项）", ""]
    for i, (rel, kind, line, text) in enumerate(content, 1):
        L += [f"### {i}. `{rel}` 第 {line} 行：{KIND_ZH.get(kind, kind)}", "", "```latex", text, "```", ""]
    L += [f"## 去掉的注释（{len(comments)} 行，不影响 PDF）", ""]
    L += [f"- `{rel}` 第 {line} 行：`{text}`" for rel, _, line, text in comments]
    open(manifest, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"manifest: {manifest} ({len(content)} content items, {len(comments)} comment lines)")
