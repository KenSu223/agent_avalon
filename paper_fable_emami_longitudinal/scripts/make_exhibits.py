"""Produce the two-family plot and the full RULER comparison from archived summaries."""
import json
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]
ROOT = PAPER.parent
SYSTEMS = {
    "raw_history": "Full history",
    "nemori": r"Nemori$^\dagger$",
    "mem0_v1": r"Mem0 1.0.11$^\dagger$",
    "mem0": r"Mem0 2.2.1$^\dagger$",
    "llamaindex_facts": "LlamaIndex facts",
    "neutral_roll": "Neutral summary",
    "codex": "Codex replica",
    "anthropic_api": "Anthropic replica",
    "aider": "Aider replica",
}


def effect_plot():
    data = json.loads((ROOT / "framework_study/results/step4_analysis.json").read_text())
    lines = [r"\begin{tikzpicture}[x=1cm,y=.47cm,font=\footnotesize]",
             r"\definecolor{record}{RGB}{33,91,133}",
             r"\definecolor{answer}{RGB}{159,67,25}"]
    for row, name in enumerate(SYSTEMS.values()):
        lines.append(rf"\node[anchor=east] at (-.43,{-row}) {{{name}}};")
    for tag, title, left in (("s4qwen", "Qwen3-235B", 0), ("s4llama", "Llama-3.3-70B", 6.0)):
        width = 4.75
        lines.append(rf"\node[font=\small\bfseries] at ({left + width/2},1.12) {{{title}}};")
        for tick in (0, 25, 50, 75, 100):
            x = left + width*tick/100
            tone = "black!50" if tick == 0 else "black!15"
            lines.append(rf"\draw[{tone}] ({x},.55) -- ({x},-8.45);")
            lines.append(rf"\node[anchor=north] at ({x},-8.48) {{{tick}}};")
        for row, key in enumerate(SYSTEMS):
            values = data[tag]["systems"][key]
            for measure, style, shift in (("dR","record",.14), ("dK","answer",-.14)):
                y = -row + shift
                x = left + width*values[measure]
                lo, hi = (left + width*v for v in values[measure + "_ci"])
                lines.append(rf"\draw[{style},line width=1pt] ({lo:.4f},{y:.2f}) -- ({hi:.4f},{y:.2f});")
                if measure == "dR":
                    lines.append(rf"\fill[{style}] ({x:.4f},{y:.2f}) circle[radius=1.6pt];")
                else:
                    lines.append(rf"\node[diamond, fill={style},inner sep=0pt,minimum size=4.3pt] at ({x:.4f},{y:.2f}) {{}};")
    lines.extend([r"\fill[record] (1.25,-10.4) circle[radius=1.6pt];",
                  r"\node[anchor=west] at (1.35,-10.4) {Recorded in notes};",
                  r"\node[diamond,fill=answer,inner sep=0pt,minimum size=4.3pt] at (5.45,-10.4) {};",
                  r"\node[anchor=west] at (5.55,-10.4) {Answered correctly};",
                  r"\node at (5.38,-9.75) {Default minus contrary (percentage points)};",
                  r"\end{tikzpicture}"])
    (PAPER / "figures/gaps.tex").write_text("\n".join(lines) + "\n")


def benchmark_table():
    panels = json.loads((ROOT / "method/results/protocol_analysis.json").read_text())
    panels = [panels[k] for k in ("mab_ruler", "mab_ruler_qa2")]
    labels = dict(SYSTEMS, raw_rag="Raw retrieval", openhands="OpenHands replica",
                  gemini_cli="Gemini CLI replica", llamaindex_facts_default="LlamaIndex facts",
                  langchain_summary="LangChain summary", mem0="Mem0 2.2.1", mem0_v1="Mem0 1.0.11")
    lines = []
    for key in panels[0]["systems"]:
        cells = [labels[key]]
        for panel in panels:
            i = panel["systems"].index(key)
            for metric, protocol in (("acc","A"), ("acc","F"), ("cpr","A"), ("cpr","F"), ("abst","A")):
                n = panel["n_res"] if metric == "cpr" else panel["n"]
                cells.append(str(round(n * panel[metric][protocol][i])))
        lines.append(" & ".join(cells) + r" \\")
    (PAPER / "tables/ruler_all.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    effect_plot()
    benchmark_table()
