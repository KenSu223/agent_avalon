"""PNG previews for figure_data/README.md: every figure of the current Overleaf paper, and the figures the
GPT-written drafts drew (acl_*_2026121x/, overleaf_figures_997c047/, paper_eval_gpt_emami/). Each preview is cropped
from a compiled PDF page around its "Figure N:" caption, so it shows the figure as a reader sees it, caption included.

The GPT drafts are untracked local workspaces; the previews are static copies of their figures. The numbers behind the
data figures are recomputed from committed result files by export_figure_data.py, not taken from these PDFs.

usage: python3 paper_v6/latex/scripts/render_figure_previews.py --paper-pdf <compiled paper_overleaf/main.pdf>
"""
import argparse
import re
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parents[3]
DPI = 200

# (preview name, pdf relative to the project root, page, figure number in that pdf)
GPT = [
    ("gpt_main_fig1_payslips", "acl_main_20261215/Reader_Priors_ACL.pdf", 1, 1),
    ("gpt_main_fig2_reader_instruction", "acl_main_20261215/Reader_Priors_ACL.pdf", 5, 2),
    ("gpt_main_fig3_trajectories", "acl_main_20261215/Reader_Priors_ACL.pdf", 6, 3),
    ("gpt_visuals_fig1_upload", "acl_visuals_20261214/release/Reader_Priors.pdf", 1, 1),
    ("gpt_visuals_fig2_design", "acl_visuals_20261214/release/Reader_Priors.pdf", 3, 2),
    ("gpt_visuals_fig3_instruction_schedule", "acl_visuals_20261214/release/Reader_Priors.pdf", 5, 3),
    ("gpt_visuals_fig4_trajectories", "acl_visuals_20261214/release/Reader_Priors.pdf", 7, 4),
    ("gpt_rewrite_fig3_schedule", "acl_rewrite_20261214/Remembered_or_Guessed.pdf", 6, 3),
    ("gpt_ovf_fig1_two_histories", "overleaf_figures_997c047/release/Remembered-or-Guessed.pdf", 1, 1),
    ("gpt_ovf_fig2_two_tests", "overleaf_figures_997c047/release/Remembered-or-Guessed.pdf", 2, 2),
    ("gpt_ovf_fig3_rescore", "overleaf_figures_997c047/release/Remembered-or-Guessed.pdf", 5, 3),
    ("gpt_ovf_fig4_abstention", "overleaf_figures_997c047/release/Remembered-or-Guessed.pdf", 6, 4),
    ("gpt_ovf_fig5_controlled", "overleaf_figures_997c047/release/Remembered-or-Guessed.pdf", 6, 5),
    ("gpt_eval_fig1_two_histories", "paper_eval_gpt_emami/main.pdf", 2, 1),
    ("gpt_eval_fig2_delivery", "paper_eval_gpt_emami/main.pdf", 4, 2),
    ("gpt_eval_fig3_endpoint_gaps", "paper_eval_gpt_emami/main.pdf", 6, 3),
]
# standalone pages, rendered whole
GPT_WHOLE = [
    ("gpt_visuals_graphical_abstract", "acl_visuals_20261214/release/graphical_abstract.pdf"),
    ("gpt_ovf_study_overview", "overleaf_figures_997c047/release/study_overview.pdf"),
]
PAPER = [("fig1_example", 1), ("fig2_rescore", 2), ("fig3_abstention", 3), ("fig4_controlled", 4)]


def caption_rect(page, n):
    """Bounding box of the caption paragraph that starts with 'Figure n:'."""
    blocks = [fitz.Rect(b[:4]) for b in page.get_text("blocks")]
    for b in page.get_text("blocks"):
        if re.match(rf"\s*Figure {n}:", b[4]):
            cap = fitz.Rect(b[:4])
            grown = True
            while grown:                                      # the caption may continue in further text blocks
                grown = False
                for r in blocks:
                    if 0 <= r.y0 - cap.y1 < 4 and r.x0 < cap.x1 and r.x1 > cap.x0:
                        cap |= r; grown = True
            return cap
    raise ValueError(f"no caption 'Figure {n}:' on page {page.number + 1}")


def crop(page, n):
    """Caption plus everything drawn or written above it in the same column, stopping at the first vertical gap wider
    than GAP points (the float separation from body text). Line numbers in the margin fall outside the column."""
    GAP = 16
    cap = caption_rect(page, n)
    W = page.rect.width
    if cap.width > 0.6 * W:                                   # figure*: full text width
        x0, x1 = cap.x0 - 4, cap.x1 + 4
    elif cap.x0 < W / 2:
        x0, x1 = cap.x0 - 4, W / 2 - 2
    else:
        x0, x1 = W / 2 + 2, cap.x1 + 4
    els = [(fitz.Rect(d["rect"]), "") for d in page.get_drawings()]
    els += [(fitz.Rect(b[:4]), b[4]) for b in page.get_text("blocks")]
    els += [(fitz.Rect(i["bbox"]), "") for i in page.get_image_info()]
    els = [(r, t) for r, t in els
           if r.y1 <= cap.y0 + 1 and r.x1 > x0 + 2 and r.x0 < x1 - 2 and r.height < 0.8 * page.rect.height]
    top = cap.y0
    for r, t in sorted(els, key=lambda e: -e[0].y1):
        if top - r.y1 > GAP or re.match(r"\s*(Table|Figure) \d+:", t):   # body text, or another float's caption
            break
        top = min(top, r.y0)
    return fitz.Rect(x0, max(top - 3, 0), x1, cap.y1 + 3)


def save(page, rect, path):
    page.get_pixmap(dpi=DPI, clip=rect).save(path)
    print("wrote", path.name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper-pdf", required=True, help="compiled paper_overleaf/main.pdf")
    ap.add_argument("--out", default=str(ROOT / "figure_data/previews"))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(a.paper_pdf)
    for name, n in PAPER:
        page = next(p for p in doc if re.search(rf"Figure {n}:", p.get_text()))
        save(page, crop(page, n), out / f"{name}.png")
    for name, pdf, pg, n in GPT:
        page = fitz.open(ROOT / pdf)[pg - 1]
        save(page, crop(page, n), out / f"{name}.png")
    for name, pdf in GPT_WHOLE:
        page = fitz.open(ROOT / pdf)[0]
        page.get_pixmap(dpi=110).save(out / f"{name}.png")
        print("wrote", f"{name}.png")


if __name__ == "__main__":
    main()
