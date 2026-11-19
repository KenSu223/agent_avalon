"""Post-pipeline bibliography clean-up for the submission copy.
1. Replace non-ASCII characters with LaTeX commands (portable to pdflatex, and
   avoids missing glyphs such as U+2010 with the Times T1 font).
2. Brace each title so acl_natbib.bst keeps the source capitalization
   (otherwise acronyms such as LLM, LoCoMo or GPT are lowercased).
No entry content (authors, years, venues, titles) is changed otherwise."""
import re, sys, unicodedata
SPECIAL = {"’": "'", "‘": "`", "“": "``", "”": "''", "‐": "-",
           "‑": "-", "–": "--", "—": "---", "æ": "{\\ae}", "Æ": "{\\AE}",
           "ø": "{\\o}", "Ø": "{\\O}", "ß": "{\\ss}", "ı": "{\\i}", " ": "~",
           "∞": "$\\infty$", "α": "$\\alpha$"}
ACC = {"́": "'", "̀": "`", "̈": '"', "̂": "^", "̃": "~", "̌": "v",
       "̧": "c", "̄": "=", "̆": "u", "̊": "r", "̨": "k", "̋": "H"}
def latexify(ch):
    if ch in SPECIAL: return SPECIAL[ch]
    d = unicodedata.normalize("NFD", ch)
    if len(d) == 2 and d[1] in ACC:
        a = ACC[d[1]]
        return "{\\%s%s}" % (a, d[0]) if a in "'`\"^~=" else "{\\%s{%s}}" % (a, d[0])
    raise ValueError("no mapping for %r (U+%04X)" % (ch, ord(ch)))
src = open(sys.argv[1], encoding="utf-8").read()
out = re.sub(r"[^\x00-\x7f]", lambda m: latexify(m.group(0)), src)
def brace(m):
    t = m.group(2)
    return m.group(1) + (t if t.startswith("{") and t.endswith("}") else "{" + t + "}") + m.group(3)
out = re.sub(r"(\btitle\s*=\s*\{)(.*?)(\},?\s*\n)", brace, out)
open(sys.argv[2], "w", encoding="ascii").write(out)
print("ok", len(re.findall(r"[^\x00-\x7f]", src)), "non-ASCII chars converted")
