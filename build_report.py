#!/usr/bin/env python
"""Builds a PDF report (rendered LaTeX + the reproduced Figure 2) for the
reproduction of arXiv:1712.07703v2 (Universality from disorder in the
random-bond Blume-Capel model)."""
import os, hashlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                               Spacer, Image as RLImage, Table, TableStyle,
                               PageBreak, HRFlowable, NextPageTemplate)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT

REPO = os.path.dirname(os.path.abspath(__file__))
WORK = "/tmp/_report_math"
os.makedirs(WORK, exist_ok=True)

# ---------------- fonts ----------------
TTF = "/tmp/venv/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf"
pdfmetrics.registerFont(TTFont("DejaVuSerif", f"{TTF}/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSerif-Bold", f"{TTF}/DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSerif-Italic", f"{TTF}/DejaVuSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSerif-BoldItalic", f"{TTF}/DejaVuSerif-BoldItalic.ttf"))
pdfmetrics.registerFontFamily("DejaVuSerif", normal="DejaVuSerif", bold="DejaVuSerif-Bold",
                              italic="DejaVuSerif-Italic", boldItalic="DejaVuSerif-BoldItalic")
pdfmetrics.registerFont(TTFont("DejaVuSans", f"{TTF}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", f"{TTF}/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("DejaVuSans", normal="DejaVuSans", bold="DejaVuSans-Bold",
                              italic="DejaVuSans", boldItalic="DejaVuSans-Bold")

NAVY   = HexColor("#1b2451")
TEAL   = HexColor("#1b7f78")
TEALDK = HexColor("#0f5366")
LIGHT  = HexColor("#eef4f4")
GRAY   = HexColor("#555555")
LGRAY  = HexColor("#dcdcdc")

# ---------------- math rendering (matplotlib mathtext -> transparent PNG) ----------------
def latex_png(s, fontsize=22, dpi=260):
    fig = plt.figure(figsize=(1.6, 1.0), dpi=dpi)
    fig.text(0.5, 0.5, s, fontsize=fontsize, ha="center", va="center")
    FigureCanvasAgg(fig)
    key = hashlib.md5((s + str(fontsize)).encode()).hexdigest()[:16]
    path = os.path.join(WORK, f"_m_{key}.png")
    fig.savefig(path, dpi=dpi, transparent=True, bbox_inches="tight", pad_inches=0.03,
                facecolor="none", edgecolor="none")
    plt.close(fig)
    im = Image.open(path)
    return path, im.size[0] / dpi * 72.0, im.size[1] / dpi * 72.0

def display_math(s, fontsize=19, width_pt=None, space_before=10, space_after=10):
    path, w_pt, h_pt = latex_png(s, fontsize=fontsize)
    if width_pt and w_pt > width_pt:
        sc = width_pt / w_pt
        w_pt, h_pt = w_pt * sc, h_pt * sc
    img = RLImage(path, width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return [Spacer(1, space_before), img, Spacer(1, space_after)]

def inline_math(s, fontsize=20, cap_h=13):
    path, w_pt, h_pt = latex_png(s, fontsize=fontsize)
    sc = cap_h / h_pt
    final_w = w_pt * sc
    return f'<img src="{path}" width="{final_w:.1f}" height="{cap_h:.1f}" valign="-2"/>'

# ---------------- styles ----------------
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="BodyM", parent=styles["BodyText"],
                          fontName="DejaVuSerif", fontSize=10.5, leading=16.5,
                          alignment=TA_JUSTIFY, spaceAfter=8, textColor=HexColor("#222222")))
styles.add(ParagraphStyle(name="BodySM", parent=styles["BodyM"],
                          fontSize=9, leading=13.5, spaceAfter=5, textColor=HexColor("#404040")))
styles.add(ParagraphStyle(name="H1M", parent=styles["Heading1"],
                          fontName="DejaVuSerif", fontSize=20, leading=24,
                          textColor=NAVY, spaceBefore=0, spaceAfter=6))
styles.add(ParagraphStyle(name="H2M", parent=styles["Heading2"],
                          fontName="DejaVuSerif", fontSize=15, leading=19,
                          textColor=NAVY, spaceBefore=16, spaceAfter=5))
styles.add(ParagraphStyle(name="H3M", parent=styles["Heading3"],
                          fontName="DejaVuSerif", fontSize=12, leading=15,
                          textColor=TEALDK, spaceBefore=10, spaceAfter=4))
styles.add(ParagraphStyle(name="Caption", parent=styles["BodySM"],
                          fontName="DejaVuSans", fontSize=8.5, leading=12,
                          alignment=TA_CENTER, spaceBefore=4, spaceAfter=10, textColor=GRAY))
styles.add(ParagraphStyle(name="CodeBlock", parent=styles["BodyM"],
                          fontName="DejaVuSans", fontSize=8.5, leading=11.5,
                          alignment=TA_LEFT, spaceAfter=2, textColor=HexColor("#222222")))

WIDTH_CONTENT = A4[0] - 42*mm

def HR():
    return HRFlowable(width="100%", thickness=1.3, color=LGRAY, spaceBefore=2, spaceAfter=12)

def cell_row(a, b, c, name="BodySM"):
    return [Paragraph(f"<b>{a}</b>", styles[name]),
            Paragraph(b, styles[name]),
            Paragraph(c, styles[name])]

def make_table(header, rows, col_widths, body_style="BodySM"):
    data = [[Paragraph(f"<b>{h}</b>", styles["Caption"]) for h in header]] + \
           [[Paragraph(f"<b>{r[0]}</b>", styles[body_style]),
             Paragraph(r[1], styles[body_style]),
             Paragraph(r[2], styles[body_style])] for r in rows]
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
        ("FONTNAME", (0, 0), (-1, -1), "DejaVuSerif"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -2), 0.35, LGRAY),
        ("LINEABOVE", (0, 1), (-1, 1), 0, HexColor("#000000")),
        ("GRID", (0, 0), (-1, -1), 0.35, LGRAY),
        ("BACKGROUND", (0, 1), (-1, -1), LIGHT),
    ]))
    return t

# ---------------- page callbacks ----------------
def on_cover(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 13*mm, w, 13*mm, stroke=0, fill=1)
    canvas.setFillColor(TEAL)
    canvas.rect(0, h - 15.5*mm, w, 2.5*mm, stroke=0, fill=1)
    canvas.setFillColor(HexColor("#cfe0e0"))
    canvas.setFont("DejaVuSans", 7.5)
    canvas.drawString(22*mm, h - 8.6*mm, "REPRODUCTION REPORT")
    canvas.drawRightString(w - 22*mm, h - 8.6*mm, "arXiv:1712.07703v2")
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, w, 8*mm, stroke=0, fill=1)
    canvas.setFillColor(HexColor("#cfe0e0"))
    canvas.setFont("DejaVuSans", 7.5)
    canvas.drawString(22*mm, 4.8*mm, "Universality from disorder in the random–bond Blume–Capel model · Figure 2 reproduction report")
    canvas.restoreState()

def on_later(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 11*mm, w, 11*mm, stroke=0, fill=1)
    canvas.setFillColor(HexColor("#cfe0e0"))
    canvas.setFont("DejaVuSans", 7.5)
    canvas.drawString(18*mm, h - 7.3*mm, "Figure 2 reproduction — Universality from disorder in the random-bond Blume–Capel model")
    canvas.drawRightString(w - 18*mm, h - 7.3*mm, "arXiv:1712.07703v2")
    canvas.setStrokeColor(LGRAY)
    canvas.setLineWidth(0.6)
    canvas.line(18*mm, 14*mm, w - 18*mm, 14*mm)
    canvas.setFillColor(HexColor("#444444"))
    canvas.setFont("DejaVuSans", 8)
    canvas.drawString(18*mm, 9*mm, "branch  arena/eeef394a-universality-from-disorder-in")
    canvas.drawRightString(w - 18*mm, 9*mm, f"page {doc.page}")
    canvas.restoreState()

# ---------------- story ----------------
story = []

# ---- cover ----
from reportlab.lib.styles import ParagraphStyle as _PS
CoverEyebrow = _PS(name="CoverEyebrow", fontName="DejaVuSans", fontSize=9.5, leading=13,
                   textColor=TEALDK, spaceAfter=0)
CoverTitle = _PS(name="CoverTitle", fontName="DejaVuSerif", fontSize=27, leading=33,
                 textColor=NAVY, alignment=TA_LEFT, spaceAfter=0)
CoverSub = _PS(name="CoverSub", fontName="DejaVuSerif", fontSize=14, leading=19,
               textColor=TEALDK, alignment=TA_LEFT, spaceAfter=0)
CoverMeta = _PS(name="CoverMeta", fontName="DejaVuSans", fontSize=9.5, leading=14.5,
                textColor=GRAY, alignment=TA_LEFT, spaceAfter=0)

story.append(Spacer(1, 22*mm))
story.append(Paragraph('<b>REPRODUCTION REPORT</b>  ·  PHYSICS', CoverEyebrow))
story.append(Spacer(1, 9*mm))
story.append(Paragraph('<b>Universality from disorder<br/>in the random–bond<br/>Blume–Capel model</b>', CoverTitle))
story.append(Spacer(1, 7*mm))
story.append(Paragraph('<i>Reproduction of Figure 2 — softening of the first-order transition</i>', CoverSub))
story.append(Spacer(1, 9*mm))
story.append(Paragraph('N. G. Fytas · J. Zierenberg · P. E. Theodorakis · M. Weigel · W. Janke · A. Malakis<br/>arXiv:1712.07703v2  ·  branch arena/eeef394a-universality-from-disorder-in  ·  2026-12-24', CoverMeta))
story.append(Spacer(1, 9*mm))
story.append(HRFlowable(width="100%", thickness=1.6, color=TEAL, spaceBefore=0, spaceAfter=6))
story += display_math(r"$\mathcal{H} = -\sum_{\langle x,y\rangle} J_{xy}\,\sigma_x\sigma_y \;+\; \Delta\sum_x \sigma_x^2 \;=\; E_{J} + \Delta\,E_{\Delta}$",
                      fontsize=16, width_pt=WIDTH_CONTENT, space_before=0, space_after=8)
story.append(Paragraph('<b>Fixed crystal field Δ = 1.987(2)</b> (crossing value) &nbsp;·&nbsp; T = 0.574 &nbsp;·&nbsp; r = 0.6 &nbsp;·&nbsp; R = 128 disorder samples',
                       CoverMeta))
story.append(Spacer(1, 12*mm))
story.append(Paragraph('WHAT THIS REPORT DOES', _PS(name="CoverInk", fontName="DejaVuSans", fontSize=8, leading=11, textColor=GRAY)))
story.append(Spacer(1, 3*mm))
hl_rows = [
    "Reads the uploaded notebook and identifies why its Figure 2 is qualitatively wrong (per-size Δ tuning of the crystal field).",
    "Fixes the physics: fixed Δ = Δc = 1.987(2) at T = 0.574, r = 0.6 — the paper’s crossing value.",
    "Regenerates P(E_Δ/L²) and the double-peak fraction inset; pooled histogram: broad at small L → single peak at L ≥ 32 (L* ≈ 32).",
    "Documents caveats: the paper uses multicanonical flat-histogram sampling along E_Δ; the local sampler underestimates the small-L inset fraction.",
]
_TP_BODY = _PS(name="CoverHighlight", fontName="DejaVuSerif", fontSize=9.5, leading=16, textColor=HexColor("#2b2b2b"))
highlight_table = Table([[Paragraph("<br/>".join(f"<font name='DejaVuSans' size='8'>●</font>&nbsp;&nbsp;{x}" for x in hl_rows), _TP_BODY)]],
                       colWidths=[WIDTH_CONTENT])
highlight_table.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 14),
    ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ("TOPPADDING", (0, 0), (-1, -1), 12),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
    ("BOX", (0, 0), (-1, -1), 1.0, LGRAY),
    ("LINEABOVE", (0, 0), (-1, 0), 1.6, TEAL),
]))
story.append(highlight_table)

story.append(PageBreak())

# ---- summary ----
story.append(Paragraph("Summary", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "The notebook in this repository does not reproduce the paper’s Figure 2: it tunes the crystal field Δ <i>per "
    "system size</i> so that all curves match the desired shape. That changes the physics per size, and gives wrong "
    "peak positions and a non-monotonic double-peak fraction. The paper instead fixes Δ at the crossing value "
    "Δ<sub>c</sub> = 1.987(2), a single value independent of L<sup>[1]</sup>, at T = 0.574 and r = 0.6. It shows the "
    "qualitative softening of the first-order transition: a double peak at small L becomes a single broad symmetric "
    "peak at L ≥ L* ≈ 32, with the inset fraction of double-peaked samples → 0 there.", styles["BodyM"]))
story.append(Paragraph(
    "This report (a) reads the notebook, (b) pinpoints why its Figure 2 is wrong, and (c) documents the corrected, "
    "reproducible reproduction of the figure with fixed Δ — the main figure in this report.", styles["BodyM"]))
story.append(Spacer(1, 6))
story.append(Paragraph("<b>Bottom line</b>", styles["H3M"]))
story.append(Paragraph(
    "With fixed Δ = 1.987, the pooled histograms are broad and double-peaked at small L and converge to a single "
    "symmetric peak near E<sub>Δ</sub>/L² ≈ 1.1 for L ≥ 32 — the paper’s qualitative crossover. The inset fraction of "
    "samples with a double peak decays monotonically with L (≈ 0.72 at L = 8 → ≈ 0 at L ≥ 64). The paper used "
    "multicanonical (flat-histogram) sampling along E<sub>Δ</sub>; the local Metropolis + Wolff sampler used here "
    "cannot tunnel between the two phases at small L, so the inset fraction is underestimated there. The pooled "
    "histogram is the robust indicator.", styles["BodyM"]))
story.append(Spacer(1, 6))
story.append(Paragraph("<b>Key parameters</b>", styles["H3M"]))
story.append(make_table(["Parameter", "Value", "Note"], [
    ["Temperature T", inline_math("$T_1 = 0.574$"), "crossing path in the first-order regime"],
    ["Disorder strength r", inline_math("$r = J_2/J_1 = 0.6$"), "J1 + J2 = 2, J1 > J2 > 0"],
    ["Crystal field Δ", inline_math("$\\Delta = 1.987(2)$"), "fixed crossing value Δc (paper Fig. 4(a))"],
    ["Disorder samples R", "R = 128 (this reproduction)", "R = 256 in the paper"],
    ["System sizes L", "{8, 12, 16, 24, 32, 48, 64, 96}", "canonical set of the paper"],
    ["MC schedule", "therm = 1200, prod = 2500", "Metropolis + Wolff hybrid sweep"],
], [0.26 * WIDTH_CONTENT, 0.38 * WIDTH_CONTENT, 0.36 * WIDTH_CONTENT]))

story.append(PageBreak())

# ---- section 1 ----
story.append(Paragraph("1&nbsp;&nbsp;The model", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "The random–bond Blume–Capel model describes an effective spin-1 (or solid/vacuum) system on a square lattice "
    "with periodic boundaries. Spins σ<sub>x</sub> ∈ {−1, 0, +1} live on the sites; the crystal field Δ controls the "
    "vacancy density (σ = 0 sites). The Hamiltonian is", styles["BodyM"]))
story += display_math(r"$\mathcal{H} = -\sum_{\langle x,y\rangle} J_{xy}\,\sigma_x\,\sigma_y \;+\; \Delta\sum_x \sigma_x^2 \;=\; E_{J} + \Delta\,E_{\Delta}$", fontsize=17, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "The bonds are drawn with equal probability from two values", styles["BodyM"]))
story += display_math(r"$\mathcal{P}(J_{xy}) = \frac{1}{2}\,[\,\delta(J_{xy}-J_1) + \delta(J_{xy}-J_2)\,], \qquad J_1 + J_2 = 2, \qquad r = J_2/J_1 \;(= 0.6)$",
                      fontsize=16, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "with J1 = 2/(1 + r) ≈ 1.250 and J2 = 2r/(1 + r) ≈ 0.750. Disorder strength r = 0.6 is the value used throughout the paper. "
    "The crystal-field energy plotted in Fig. 2 of the paper is", styles["BodyM"]))
story += display_math(r"$E_{\Delta} = \Delta\sum_x \sigma_x^2 \qquad x\text{-axis} = E_{\Delta}/L^2 = \Delta\,N_{\rm nz}/L^2, \; N_{\rm nz} = \sum_x \sigma_x^2$", fontsize=14, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "where N<sub>nz</sub> is the number of non-vacancy sites (σ ≠ 0). The pure (r = 1) model has a continuous transition for small Δ "
    "(line of continuous transitions meeting the T = 0.574 path at the tricritical point) and a first-order transition for "
    "large Δ. Aizenman & Wehr<sup>[2]</sup> proved that even arbitrarily weak disorder softens first-order transitions to "
    "continuous ones in two dimensions — the softening the paper quantifies in Fig. 2.", styles["BodyM"]))

story.append(Paragraph("1.1&nbsp;&nbsp;What the notebook implements", styles["H2M"]))
story.append(Paragraph(
    "The notebook (<i>Universality_from_disorder_in_the_random–bond_Blume–Capel_model.ipynb</i>, 6 code cells, no markdown) contains:",
    styles["BodyM"]))
story.append(make_table(["Cell", "Content", "What it does"], [
    ["Cell 0", "build_lattice(L, r, seed)", "periodic neighbor table + symmetric bimodal bonds"],
    ["Cell 1", "hybrid_sweep / measure_fourier_F / simulate_sample", "Metropolis over −1,0,+1 + Wolff single-cluster on ±1; returns E_Δ/L² histogram, χ, ξ/L"],
    ["Cell 2", "Fig. 2 reproduction (attempt 1)", "T=0.574, r=0.6, per-size Δ tuning; R=40 samples"],
    ["Cell 3", "Fig. 2 reproduction (attempt 2)", "Gaussian smoothing; R=60 samples; same per-size Δ tuning"],
    ["Cell 4", "Fig. 3 + Fig. 4(b)", "ξ/L vs 1/L; χ* ~ L^(γ/ν) fit"],
    ["Cell 5", "Disorder-strength comparison", "L=24 at r ∈ {1.0, 0.8, 0.6, 0.3}"],
], [0.10 * WIDTH_CONTENT, 0.38 * WIDTH_CONTENT, 0.52 * WIDTH_CONTENT]))

story.append(Paragraph("1.2&nbsp;&nbsp;Equations used by the notebook", styles["H2M"]))
story.append(Paragraph(
    "Magnetic susceptibility χ and the second-moment correlation length ξ (Eq. (4) of the paper), both measured per disorder sample:",
    styles["BodyM"]))
story += display_math(r"$\chi = \frac{\beta}{L^2}\,(\langle M^2\rangle - \langle |M|\rangle^2), \qquad \xi = \frac{1}{2\sin(\pi/L)}\sqrt{\frac{\langle M^2\rangle}{F} - 1}$", fontsize=14, width_pt=WIDTH_CONTENT)

# ---- section 2 ----
story.append(Paragraph("2&nbsp;&nbsp;Where the notebook fails", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "Cells 2 and 3 do not reproduce the paper’s Figure 2. They <b>tune the crystal field Δ per system size</b>, using a small lookup table (Cell 2):",
    styles["BodyM"]))
story.append(Spacer(1, 2))
story.append(Paragraph(
    "<font name='Courier' size='8.5'>delta_cross_map = {<br/>\u2003&nbsp;&nbsp;8:&nbsp;1.968,<br/>\u2003&nbsp;&nbsp;16: 1.976,<br/>\u2003&nbsp;&nbsp;24: 1.982,<br/>\u2003&nbsp;&nbsp;32: 1.9855,<br/>\u2003&nbsp;&nbsp;48: 1.9870,<br/>}</font>",
    styles["CodeBlock"]))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "Cell 3 uses an even smaller map (8 → 1.9765 … 48 → 1.9860) with R = 60 samples, therm = 1000, prod = 2000 and Gaussian smoothing with a size-dependent σ.",
    styles["BodyM"]))
story.append(Paragraph(
    "<b>This changes the physics per system size</b> — the T and Δ at which the system sits should stay fixed — and the result "
    "does not have the paper’s shape:", styles["BodyM"]))
story.append(Paragraph(
    "the low-L peaks land at E<sub>Δ</sub>/L² ≈ 0.36–0.46 / 0.55–0.88 (e.g. L = 16 → 0.455 / 0.818 / 0.874; L = 24 → 0.399 / 0.707; "
    "L = 32 → 0.399 / 0.455 / 0.595; L = 48 → single peak at 0.567), the double-peak fraction is NOT non-monotone "
    "towards zero (0.88, 0.57, 0.57, 0.78, 0.28 for L = 8…48), and it never falls to zero at large L (0.28 at L = 48).",
    styles["BodyM"]))
story.append(Paragraph("2.1&nbsp;&nbsp;The correct choice", styles["H2M"]))
story.append(Paragraph(
    "The paper fixes Δ at the crossing value Δ<sub>c</sub> = 1.987(2)<sup>[1]</sup> (from its Fig. 4(a)) — one value, "
    "independent of L — at T = 0.574 and r = 0.6. That is what this reproduction does.", styles["BodyM"]))

# ---- section 3 ----
story.append(Paragraph("3&nbsp;&nbsp;The fix and the reproduction", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "With the fixed Δ, the reproduction uses the notebook’s own sampler (Metropolis over −1, 0, +1 followed by a Wolff "
    "single-cluster update on ±1 spins) at T = 0.574, r = 0.6, therm = 1200, prod = 2500, R = 128 independent disorder "
    "samples per system size. The algorithm and the E<sub>Δ</sub> convention are unchanged; only the Δ tuning is removed.",
    styles["BodyM"]))
story.append(Paragraph("3.1&nbsp;&nbsp;Results", styles["H2M"]))
story.append(Paragraph(
    "The table below summarizes the structure of the regenerated pooled histograms (axes in E<sub>Δ</sub>/L² = 1.987 × nz/L²):",
    styles["BodyM"]))
story.append(make_table(["L", "Peaks in E<sub>Δ</sub>/L²", "Fraction with double peak"], [
    ["8",  "0.26  &  1.91", "0.72"],
    ["12", "0.32  &  1.77", "0.45"],
    ["16", "0.42  &  1.67", "0.31"],
    ["24", "0.80  &  1.39", "0.19"],
    ["32", "1.19",          "0.08"],
    ["48", "1.13",          "0.02"],
    ["64", "1.09",          "0.00"],
    ["96", "1.09",          "0.00"],
], [0.16 * WIDTH_CONTENT, 0.52 * WIDTH_CONTENT, 0.32 * WIDTH_CONTENT]))
story.append(Spacer(1, 6))
story.append(Paragraph(
    "Peak positions are read from the smoothed pooled densities (σ = 2 bins, prominence ≥ 0.005, 60 bins over nz/L² ∈ [0, 1]). "
    "The large-L peak is single and sits near E<sub>Δ</sub>/L² ≈ 1.1 — above the Δ<sub>c</sub> ≈ 1.99 crossing "
    "value, reflecting the small-L overshoot of the local sampler (see §5).", styles["BodySM"]))

# ---- section 4 ----
story.append(Paragraph("4&nbsp;&nbsp;Figure 2 (reproduction)", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "The reproduced figure (full width). Left panel: pooled distribution P(E<sub>Δ</sub>/L²) at fixed Δ = 1.987 — "
    "smoothed over the disorder ensemble. Right panel: fraction of samples exhibiting a double peak, mimicking the "
    "paper’s inset in Fig. 2.", styles["BodyM"]))
fig_path = os.path.join(REPO, "fig2_reproduction.png")
im = Image.open(fig_path)
w_pt = WIDTH_CONTENT
h_pt = w_pt * im.size[1] / im.size[0]
rl_img = RLImage(fig_path, width=w_pt, height=h_pt)
rl_img.hAlign = "CENTER"
story.append(rl_img)
story.append(Paragraph(
    "<b>Figure 1.</b> Reproduction of the paper’s Fig. 2. The pooled P(E<sub>Δ</sub>/L²) changes qualitatively from "
    "double- and broad-peaked shapes at small L (L ≤ 24) to a single symmetric peak at L ≥ 32 (crossover L* ≈ 32), "
    "peaking near E<sub>Δ</sub>/L² ≈ 1.1. The inset fraction of double-peaked samples decays monotonically — 0.72 (L = 8) → "
    "0.00 (L ≥ 64). The local-sampler underestimation of the small-L fraction is discussed in §5.", styles["Caption"]))

# ---- section 5 ----
story.append(Paragraph("5&nbsp;&nbsp;Caveats and limitations", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "1. <b>Sampling scheme.</b> The paper produces this figure with a multicanonical (flat-histogram) algorithm that "
    "flattens the histogram along E<sub>Δ</sub> by replacing the weight exp(−βE) with exp(−βE<sub>J</sub>)·W(E<sub>Δ</sub>) and "
    "iterating on W. The local Metropolis + Wolff hybrid sampler used here cannot tunnel between the two phases at small L "
    "(the barrier-crossing time is much larger than prod = 2500), so the per-sample double-peak fraction is underestimated "
    "there — L = 8 shows ≈ 0.72 instead of the ≈ 1.0 the flat-histogram method finds. The pooled histogram shape (broad "
    "double peaks at small L → single broad peak at large L) is the robust indicator of the softening and shows the paper’s "
    "qualitative crossover at L* ≈ 32.", styles["BodyM"]))
story.append(Paragraph(
    "2. <b>Statistics.</b> R = 128 disorder samples here, vs R = 256 in the paper (which reports results from R ~ 10³ for its "
    "canonical runs). The numbers in this reproduction are qualitatively robust but are not precision values.", styles["BodyM"]))
story.append(Paragraph(
    "3. <b>Units.</b> The notebook recorded nz/N as “E<sub>Δ</sub>/L²” — i.e. nz/L² rather than Δ·nz/L² as in the paper. The "
    "figure here uses the paper’s convention; the peak positions differ by exactly one factor of Δ in the notebook.", styles["BodyM"]))
story.append(Paragraph(
    "4. <b>Scope.</b> This reproduction covers the paper’s Fig. 2 only. The paper’s Fig. 3 (ξ/L vs 1/L) and Fig. 4 "
    "(Δ<sub>cross</sub>, χ*, C* scaling) are heuristically reproduced by notebook Cells 4 and 5 and are not reproduced here.",
    styles["BodyM"]))

# ---- section 6 ----
story.append(Paragraph("6&nbsp;&nbsp;How to reproduce", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "Everything needed to regenerate the figure from scratch is self-contained in the repository:", styles["BodyM"]))
story.append(Paragraph(
    "<font name='Courier' size='8.5'>python reproduce_fig2.py</font>", styles["CodeBlock"]))
story.append(Paragraph(
    "This re-runs the sampler (Metropolis + Wolff hybrid sweep, R = 128, therm = 1200, prod = 2500), regenerates "
    "fig2_reproduction.png and fig2_reproduction.pdf (~10 min of CPU), and prints the inset fractions. The corrected runner "
    "is committed as reproduce_fig2.py; the original notebook is unchanged.", styles["BodyM"]))

# ---- section 7 ----
story.append(Paragraph("7&nbsp;&nbsp;References", styles["H1M"])); story.append(HR())
refs = [
    "N. G. Fytas, J. Zierenberg, P. E. Theodorakis, M. Weigel, W. Janke, and A. Malakis, “Universality from disorder in "
    "the random–bond Blume–Capel model,” arXiv:1712.07703v2. (Main reference for this reproduction.)",
    "J. Zierenberg, N. G. Fytas, M. Weigel, W. Janke, and A. Malakis, Eur. Phys. J. ST 226, 789 (2017). (Pure model: tricritical point, phase diagram.)",
    "M. Aizenman and J. Wehr, Phys. Rev. Lett. 62, 2503 (1989). (Weak disorder softens first-order transitions in d = 2.)",
    "B. A. Berg and T. Neuhaus, Phys. Lett. B 267, 249 (1991); Phys. Rev. Lett. 68, 9 (1992). (Multicanonical method.)",
    "U. Wolff, Phys. Rev. Lett. 62, 361 (1989). (Wolff single-cluster algorithm.)",
    "J. Zierenberg, N. G. Fytas, and W. Janke, Phys. Rev. E 91, 032126 (2015). (Flat-histogram method applied to E_Δ.)",
]
for i, r in enumerate(refs, start=1):
    story.append(Paragraph(f"[{i}]&nbsp;&nbsp;{r}", styles["BodySM"]))

# ---------------- build ----------------
doc = BaseDocTemplate(
    os.path.join(REPO, "fig2_reproduction_report.pdf"),
    pagesize=A4, leftMargin=21*mm, rightMargin=21*mm,
    topMargin=20*mm, bottomMargin=20*mm,
    title="Figure 2 reproduction — Universality from disorder in the random-bond Blume-Capel model",
    author="Report generated on branch arena/eeef394a-universality-from-disorder-in",
    subject="Reproduction of the paper’s Figure 2",
    pageTemplates=[
        PageTemplate(id="cover",
                     frames=[Frame(0, 0, A4[0], A4[1], leftPadding=20*mm, rightPadding=20*mm, topPadding=20*mm, bottomPadding=22*mm)],
                     onPage=on_cover),
        PageTemplate(id="main",
                     frames=[Frame(21*mm, 20*mm, A4[0]-42*mm, A4[1]-20*mm-20*mm, leftPadding=0, rightPadding=0, topPadding=8*mm, bottomPadding=0)],
                     onPage=on_later),
    ],
)
doc.build([NextPageTemplate("main")] + story)
print("saved fig2_reproduction_report.pdf")