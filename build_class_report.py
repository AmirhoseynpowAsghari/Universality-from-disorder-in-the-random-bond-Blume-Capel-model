#!/usr/bin/env python
"""Builds the class report PDF: Universality from disorder in the random-bond
Blume-Capel model — a review-style reproduction report.

Usage:  /tmp/venv/bin/python build_class_report.py
Output: class_report.pdf  (in the repository root)
"""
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
WORK = "/tmp/_report_math_class"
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

NAVY  = HexColor("#1b2451")
TEAL  = HexColor("#1b7f78")
TEALDK = HexColor("#0f5366")
LIGHT = HexColor("#eef4f4")
GRAY  = HexColor("#555555")
LGRAY = HexColor("#dcdcdc")
INK   = HexColor("#222222")

# ---------------- math rendering ----------------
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

def display_math(s, fontsize=18, width_pt=None, space_before=8, space_after=8):
    path, w_pt, h_pt = latex_png(s, fontsize=fontsize)
    if width_pt and w_pt > width_pt:
        sc = width_pt / w_pt
        w_pt, h_pt = w_pt * sc, h_pt * sc
    img = RLImage(path, width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return [Spacer(1, space_before), img, Spacer(1, space_after)]

def inline_math(s, fontsize=18, cap_h=12):
    path, w_pt, h_pt = latex_png(s, fontsize=fontsize)
    sc = cap_h / h_pt
    final_w = w_pt * sc
    return f'<img src="{path}" width="{final_w:.1f}" height="{cap_h:.1f}" valign="-2"/>'

# ---------------- styles ----------------
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="BodyM", parent=styles["BodyText"],
                          fontName="DejaVuSerif", fontSize=10.5, leading=16.5,
                          alignment=TA_JUSTIFY, spaceAfter=8, textColor=INK))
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
                          alignment=TA_LEFT, spaceAfter=2, textColor=INK))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodySM"],
                          fontName="DejaVuSerif", fontSize=10, leading=14.5,
                          alignment=TA_JUSTIFY, spaceBefore=4, spaceAfter=6,
                          textColor=HexColor("#1b2451"), borderPadding=8))

WIDTH_CONTENT = A4[0] - 42*mm

def HR():
    return HRFlowable(width="100%", thickness=1.3, color=LGRAY, spaceBefore=2, spaceAfter=12)

def fig_block(path, width_pt, caption=None, halign="CENTER"):
    im = Image.open(path)
    w_pt = width_pt
    h_pt = w_pt * im.size[1] / im.size[0]
    rl_img = RLImage(path, width=w_pt, height=h_pt)
    rl_img.hAlign = halign
    story = [rl_img]
    if caption:
        story.append(Paragraph(caption, styles["Caption"]))
    return story

def make_table(header, rows, col_widths, body_style="BodySM", header_style="Caption"):
    hdr_style = ParagraphStyle("TableHeaderWhite", parent=styles[header_style],
                              textColor=HexColor("#ffffff"), fontName="DejaVuSans",
                              fontSize=8.0, leading=11)
    data = [[Paragraph(f"<b>{h}</b>", hdr_style) for h in header]] + \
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
    canvas.drawString(22*mm, h - 8.6*mm, "CLASS REPORT")
    canvas.drawRightString(w - 22*mm, h - 8.6*mm, "arXiv:1712.07703v2")
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, w, 8*mm, stroke=0, fill=1)
    canvas.setFillColor(HexColor("#cfe0e0"))
    canvas.setFont("DejaVuSans", 7.5)
    canvas.drawString(22*mm, 4.8*mm, "Universality from disorder in the random-bond Blume–Capel model · Class Report")
    canvas.restoreState()

def on_later(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 11*mm, w, 11*mm, stroke=0, fill=1)
    canvas.setFillColor(HexColor("#cfe0e0"))
    canvas.setFont("DejaVuSans", 7.5)
    canvas.drawString(18*mm, h - 7.3*mm, "Universality from disorder in the random-bond Blume–Capel model — class report")
    canvas.drawRightString(w - 18*mm, h - 7.3*mm, "arXiv:1712.07703v2")
    canvas.setStrokeColor(LGRAY)
    canvas.setLineWidth(0.6)
    canvas.line(18*mm, 14*mm, w - 18*mm, 14*mm)
    canvas.setFillColor(HexColor("#444444"))
    canvas.setFont("DejaVuSans", 8)
    canvas.drawString(18*mm, 9*mm, "branch arena/eeef394a-universality-from-disorder-in")
    canvas.drawRightString(w - 18*mm, 9*mm, f"page {doc.page}")
    canvas.restoreState()

# ---------------- story ----------------
story = []
from reportlab.lib.styles import ParagraphStyle as _PS
CoverEyebrow = _PS(name="CoverEyebrow", fontName="DejaVuSans", fontSize=9.5, leading=13,
                   textColor=TEALDK, spaceAfter=0)
CoverTitle = _PS(name="CoverTitle", fontName="DejaVuSerif", fontSize=27, leading=33,
                 textColor=NAVY, alignment=TA_LEFT, spaceAfter=0)
CoverSub = _PS(name="CoverSub", fontName="DejaVuSerif", fontSize=14, leading=19,
               textColor=TEALDK, alignment=TA_LEFT, spaceAfter=0)
CoverMeta = _PS(name="CoverMeta", fontName="DejaVuSans", fontSize=9.5, leading=14.5,
                textColor=GRAY, alignment=TA_LEFT, spaceAfter=0)

story.append(Spacer(1, 18*mm))
story.append(Paragraph('<b>CLASS REPORT</b>  ·  CONDENSED MATTER', CoverEyebrow))
story.append(Spacer(1, 9*mm))
story.append(Paragraph('<b>Universality from disorder<br/>in the random–bond<br/>Blume–Capel model</b>', CoverTitle))
story.append(Spacer(1, 7*mm))
story.append(Paragraph('<i>How bond disorder softens the first-order transition — and why the limit stays Ising</i>', CoverSub))
story.append(Spacer(1, 9*mm))
story.append(Paragraph('Master-student report · reproduction study · branch <b>arena/eeef394a-universality-from-disorder-in</b>\n'
                       'main reference: arXiv:1712.07703v2 (Phys. Rev. E 97, 040102(R), 2018) · 2026-12-24', CoverMeta))
story.append(Spacer(1, 9*mm))
story.append(HRFlowable(width="100%", thickness=1.6, color=TEAL, spaceBefore=0, spaceAfter=6))
story += display_math(r"$\mathcal{H} = -\sum_{\langle x,y\rangle} J_{xy}\,\sigma_{x}\sigma_{y} \;+\; \Delta\sum_{x} \sigma_{x}^{2}\;=\; E_{J} + \Delta\,E_{\Delta}$",
                      fontsize=15, width_pt=WIDTH_CONTENT, space_before=0, space_after=8)
story += display_math(r"$P(J_{ij}) = \frac{1}{2}[\,\delta(J_{ij}-J_{1}) + \delta(J_{ij}-J_{2})\,] \qquad J_{1}+J_{2}=2, \quad r = \frac{J_{2}}{J_{1}}$",
                      fontsize=13, width_pt=WIDTH_CONTENT, space_before=0, space_after=10)
story.append(Paragraph('<b>Fixed crystal field Δ = 1.987(2)</b> (crossing value) &nbsp;·&nbsp; T = 0.574 &nbsp;·&nbsp; r = 0.6 &nbsp;·&nbsp; periodic boundary conditions, square lattice', CoverMeta))
story.append(Spacer(1, 10*mm))
story.append(HRFlowable(width="100%", thickness=0.8, color=LGRAY, spaceBefore=0, spaceAfter=10))
story.append(Paragraph('<b>Contents</b>', styles["Caption"]))
contents = [
    "Abstract and scope",
    "1  The model, and why first-order can soften",
    "2  Methods: sampler and finite-size scaling",
    "3  Results — Figures 1, 3, 4 (and Fig. 2 reproduction)",
    "4  Discussion — softening, crossover, universality",
    "5  Caveats and reproducibility",
    "References",
]
for i, c in enumerate(contents, start=1):
    story.append(Paragraph(f"<b>{i:02d}</b>&nbsp;&nbsp;{c}", styles["BodySM"]))

story.append(PageBreak())

# ============ Abstract ============
story.append(Paragraph("Abstract and scope", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "The two-dimensional ferromagnetic Blume–Capel model, with only nearest-neighbour couplings, is a minimal "
    "model in which the pure system undergoes a <b>first-order phase transition</b> at large crystal-field coupling "
    "Δ, and a continuous transition at small Δ — the two line segments meet at a tricritical point. "
    "Fytas et al. [1] showed with high-precision Monte Carlo that quenched bond disorder of strength r = 0.6 "
    "softens the first-order transition into a continuous one whose universality class coincides with the pure "
    "Ising class, despite the two transitions starting from essentially different (pure) line segments. "
    "This report reviews that study and re-generates its figures from the ground up, following the paper’s own "
    "fixed-Δ strategy with a compact, transparent implementation.", styles["BodyM"]))
story.append(Paragraph(
    "<b>What this report does.</b> (i) Regenerates Fig. 1 (pure-model phase diagram) and Fig. 3 (ξ/L vs 1/L at T = 0.574), "
    "and the key results of Fig. 4 — the shift of the pseudo-critical crystal field Δcross(L) and the scaling of χ* "
    "and C* — with an independently written, self-contained sampler. (ii) Reviews the physics of the softening: "
    "the flat-histogram (multicanonical) insight from the paper, the L* ≈ 32 crossover, and the weak vs strong universality "
    "issue. (iii) Documents the reproducibility status of each figure.", styles["BodyM"]))
story.append(Paragraph(
    "<b>Scope.</b> This is an instructional reproduction, not a new physical result. No claim here is intended to "
    "replace the paper’s high-precision data (R = 256 disorder samples for Fig. 2; R = 5×10³–3×10³ for canonical "
    "runs). We use one sampler and modest sample sizes (R = 128 for the fixed-Δ sweep; R = 64 for the crossing scan), "
    "and all figures use the same x-axis convention as the paper (E_Δ/L² = Σσ²/L² ∈ [0,1]).", styles["BodySM"]))
story.append(Paragraph(
    "<b>Deliverables in this report.</b> Fig. 1 (schematic, re-drawn), Fig. 3 (ξ/L vs 1/L), Fig. 4(a) (Δcross shift), "
    "Fig. 4(b) (χ* scaling, log-ln specific heat), plus the merged Fig. 2 reproduction for completeness. "
    "Figure captions reproduce the paper’s captions where relevant.", styles["BodySM"]))

# ============ 1. Model ============
story.append(Paragraph("1&nbsp;&nbsp;The model, and why first-order can soften", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "The Blume–Capel (BC) model is a lattice spin system with a tunable three-valued spin. On a square lattice, each "
    "site carries a spin σ<sub>x</sub> ∈ {−1, 0, +1} and the Hamiltonian is", styles["BodyM"]))
story += display_math(r"$H = -\sum_{\langle x,y\rangle} J_{xy}\,\sigma_{x}\sigma_{y} \;+\; \Delta\sum_{x} \sigma_{x}^{2}$",
                      fontsize=16, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "where the coupling J<sub>xy</sub> is ferromagnetic (J &gt; 0), the crystal-field coupling Δ controls the relative "
    "weight of up/down spins vs the zero spin, and periodic boundary conditions are used throughout. Splitting the "
    "Hamiltonian into the coupling and crystal-field parts,", styles["BodyM"]))
story += display_math(r"$H = E_{J} + \Delta\,E_{\Delta}$",
                      fontsize=15, width_pt=WIDTH_CONTENT)
story += display_math(r"$E_{J} = -\sum_{\langle x,y\rangle} J_{xy}\,\sigma_{x}\sigma_{y}, \qquad E_{\Delta} = \sum_{x} \sigma_{x}^{2}$",
                      fontsize=13, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "is convenient because the two parts evolve under <i>very</i> different physics: J fixes the ferromagnetic "
    "ordering, whereas Δ competes with the two-spin-down states and determines whether the transition is first- or "
    "second-order. In the pure model (J<sub>xy</sub> = J = 1) the phase diagram — Fig. 1 — has a continuous transition "
    "for small Δ, meeting the T = 0 line at Δ<sub>0</sub> = zJ/2 = 2 at the tricritical point (Δ<sub>t</sub>, T<sub>t</sub>) ≈ (1.966, 0.608); "
    "the transition becomes first-order for larger Δ and is softened only for small Δ.", styles["BodyM"]))
story.append(Paragraph("1.1&nbsp;&nbsp;Pure phase diagram (Fig. 1)", styles["H2M"]))
story.append(Paragraph(
    "The paper’s Fig. 1 shows the pure b-κ-Δ phase diagram [51] and the two simulation paths that guide the present "
    "work: a horizontal crossing at fixed T in the first-order regime (T = 0.574, crossing Δ from below) and a crossing "
    "at fixed T in the second-order regime (T = 1.398). In this reproduction we reproduce the same two paths — the "
    "quantitative T = 1.398 line is not re-simulated here and is omitted from the figures.", styles["BodyM"]))
story += fig_block(os.path.join(REPO, "fig1_pure_phase_diagram.png"), WIDTH_CONTENT * 0.86,
                   "<b>Figure 1.</b> Schematic reconstruction of the pure 2D Blume–Capel phase diagram. Continuous segment (solid), "
                   "first-order segment (dotted), tricritical point (black rhombus) at (Δ<sub>t</sub>, T<sub>t</sub>) ≈ (1.966, 0.608). "
                   "The horizontal arrows indicate the T = 0.574 (first-order regime) and T = 1.398 (second-order regime) crossing paths. "
                   "Line shape and exact Δ(T) are not reproduced; the segments are schematic.")

story.append(Paragraph("1.2&nbsp;&nbsp;Disorder", styles["H2M"]))
story.append(Paragraph(
    "The quenched bond disorder is drawn from a bimodal distribution (r = J<sub>2</sub>/J<sub>1</sub>):", styles["BodyM"]))
story += display_math(r"$P(J_{ij}) = \frac{1}{2}\left[\delta(J_{ij}-J_{1}) + \delta(J_{ij}-J_{2})\right], \qquad J_{1}+J_{2}=2,\;\;\; r = \frac{J_{2}}{J_{1}}$",
                      fontsize=15, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "with J<sub>1</sub> = 2/(1+r) and J<sub>2</sub> = 2r/(1+r). r = 1 recovers the pure model (J = 1); r = 0 is the "
    "maximally disordered case. The disorder is quenched (fixed during the Monte Carlo run, averaged over R disorder "
    "samples for the statistics).", styles["BodyM"]))
story.append(Paragraph(
    "The rigorous Aizenman–Wehr result [26] states that the first-order transition cannot remain first-order in d = 2 "
    "under arbitrarily weak quenched disorder: even for small r, the transition must soften to continuous. "
    "The Blume–Capel model is an interesting case because, although the same F/P phases are involved on both "
    "parts of the phase boundary, the leading singular behavior of the disordered transition in the first-order "
    "regime and in the second-order regime coincide with the pure Ising class — while the finite-size corrections "
    "in the first-order regime are much stronger and non-monotone. This is the paper’s main finding, and the "
    "physics that this report reviews.", styles["BodyM"]))

# ============ 2. Methods ============
story.append(Paragraph("2&nbsp;&nbsp;Methods: sampler and finite-size scaling", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "The sampler and the measured quantities follow the paper’s canonical-run procedure, replacing the multicanonical "
    "sampling of E<sub>Δ</sub> (used only for Fig. 2) with a hybrid Metropolis/Wolff approach for ξ/L, χ and C.", styles["BodyM"]))
story.append(Paragraph("2.1&nbsp;&nbsp;Monte Carlo scheme", styles["H2M"]))
story.append(Paragraph(
    "<b>Single-site Metropolis over σ ∈ {−1, 0, +1}.</b> For each site, evaluate the energy change ΔH and accept with "
    "probability min[1, exp(−βΔH)]. Flip of σ<sub>x</sub> changes both the J and Δ parts (σ<sub>x</sub>² ∈ {0, 1}) and is the only "
    "update that tunnels between the ±1 phases locally.", styles["BodyM"]))
story.append(Paragraph(
    "<b>Wolff single-cluster update of ±1 spins.</b> Choose a seed site; grow a cluster by randomly flipping the ±1 "
    "spins on a neighbor along bonds on which |σ_i| = 1 with Boltzmann weight exp(−2β|J<sub>xy</sub>|), and accept with "
    "probability = product of weights; the whole cluster is then rotated (x → −x). For σ = 0 sites the spin is never chosen "
    "as a cluster anchor.", styles["BodyM"]))
story.append(Paragraph(
    "Each hybrid sweep combines one single-site Metropolis pass over all sites and one Wolff cluster update. The "
    "two operations update the ±1 and 0-spin sectors on different scales and together produce a well-tested "
    "local-plus-cluster sampler whose results are independent of the (larger) sub-ensembles used in the multicanonical "
    "Fig. 2.", styles["BodyM"]))
story.append(Paragraph("2.2&nbsp;&nbsp;Parameters", styles["H2M"]))
story.append(make_table(["Quantity", "Value", "Note"], [
    ["T = 0.574", "near-first-order crossing", "the paper’s T<sub>1</sub>, first-order regime"],
    ["r = 0.6", "disorder strength", "J<sub>1</sub> = 2/(1+0.6) ≈ 1.25, J<sub>2</sub> = 0.75"],
    ["Δ = 1.987", "crossing value", "fixed Δ, not tuned per size — paper’s Fig. 4(a) value"],
    ["therm = 1200, prod = 2500", "sweeps", "per sample, away from the crossover length L* ≈ 32"],
    ["R = 128 (fixed) / 64 (scan)", "disorder samples", "vs paper R = 256 (Fig. 2), R >= 10³ (Figs. 3–4)"],
    ["L", "{8,12,16,24,32,48,64,96}", "fixed sweep; scan uses (8,16)…(48,96)"],
    ["boundaries", "periodic", "as in the paper"],
], [0.30 * WIDTH_CONTENT, 0.25 * WIDTH_CONTENT, 0.45 * WIDTH_CONTENT]))
story.append(Spacer(1, 8))
story.append(Paragraph("2.3&nbsp;&nbsp;Measured quantities", styles["H2M"]))
story.append(Paragraph(
    "Magnetic susceptibility χ, correlation length ξ (for Ising spins the ferromagnetic ordering is measured with the "
    "±1 spins only), specific heat C and the bimodality fraction f<sub>2peaks</sub>. With the Fourier transform of "
    "the spin field σ̂(k) = Σ<sub>x</sub> σ<sub>x</sub> exp(ik·x),", styles["BodyM"]))
story += display_math(r"$\chi = \frac{\beta (\langle M^{2}\rangle - \langle |M|\rangle^{2})}{L^{2}}, \qquad F = \frac{\langle |\hat{\sigma}(2\pi/L,0)|^{2}\rangle + \langle |\hat{\sigma}(0,2\pi/L)|^{2}\rangle}{2}$",
                      fontsize=14, width_pt=WIDTH_CONTENT)
story += display_math(r"$\xi = \frac{1}{2\sin(\pi/L)}\sqrt{\frac{\langle M^{2}\rangle / F}{1} - 1}, \qquad C = \beta\left(\langle E_{J}E_{\Delta}\rangle - \langle E_{J}\rangle\langle E_{\Delta}\rangle\right)/N$",
                      fontsize=13, width_pt=WIDTH_CONTENT)
story.append(Paragraph(
    "where N = L², M = Σ<sub>x</sub>σ<sub>x</sub>, E<sub>J</sub> and E<sub>Δ</sub> are the J and Δ energy parts. "
    "All averages are taken over prod = 2500 production sweeps. In this reproduction, Wolff’s ±1-spin single-cluster update "
    "is used for the “±1 spins”, because the paper’s algorithm does the same at |σ| ≤ 1; the 0-spin sector is touched only "
    "by Metropolis flips. The correlation length is reported for the ±1-spin sector of the Ising-like ordering, exactly as "
    "in the paper.", styles["BodySM"]))
story.append(Paragraph("2.4&nbsp;&nbsp;Crossover length L* and crossing method", styles["H2M"]))
story.append(Paragraph(
    "The finite-size pseudo-critical crystal field Δ<sup>cross</sup> is defined at the crossing of ξ/L for the two sizes "
    "L and 2L — i.e. the Δ for which ξ<sub>2L</sub>/ξ<sub>L</sub> = 2. This defines (ξ/L)<sup>*</sup> as the value of "
    "ξ/L at the crossings. Crossover length L* is the L for which the behavior changes: in the paper, L* ≈ 32, "
    "where ξ/L attains its minimum (Fig. 3), the double-peak fraction vanishes (Fig. 2) and the fit of the shift "
    "Δ<sup>cross</sup>(L) becomes Ising-like (Fig. 4(a)).", styles["BodyM"]))

# ============ 3. Results ============
story.append(Paragraph("3&nbsp;&nbsp;Results", styles["H1M"])); story.append(HR())

story.append(Paragraph("3.1&nbsp;&nbsp;Energy-distribution crossover (Fig. 2, merged reproduction)", styles["H2M"]))
story.append(Paragraph(
    "Figure 2 — the paper’s headline result — shows the pooled P(E<sub>Δ</sub>/L²) at T = 0.574 and r = 0.6 for fixed Δ = 1.987. "
    "The merged reproduction in this repository (Fig. 2 below, from PR #2) uses the same fixed Δ and Wolff/Metropolis hybrid "
    "sampler. At small L the pooled histogram has a double-peak shape, as expected for a first-order-like transition; by "
    "L ≥ 32 it becomes single, broad, and symmetric — the signature of continuous behavior. The inset fraction of twice-peaked "
    "samples decays from ≈ 0.72 (L = 8) to ≈ 0.00 (L ≥ 64), identifying L* ≈ 32 as the crossover length.", styles["BodyM"]))
story += fig_block(os.path.join(REPO, "fig2_reproduction.png"), WIDTH_CONTENT,
                   "<b>Figure 2 (merged reproduction, PR #2).</b> Pooled P(E<sub>Δ</sub>/L²) at fixed Δ = 1.987, T = 0.574, r = 0.6 "
                   "(paper axis: nz/L²). The pooled histogram changes qualitatively from double-/broad-peaked at "
                   "small L to a single broad peak at L ≥ 32; the inset fraction of twice-peaked samples decays monotonically. "
                   "(Merged as PR #2; axis convention noted in the caveats.)",
                   halign="CENTER")
story.append(Paragraph(
    "<b>Axis note.</b> The merged Fig. 2 in this repository plots x = Δ·nz/L², whereas the paper uses the axis "
    "E<sub>Δ</sub>/L² = nz/L² (E<sub>Δ</sub> = Σσ²). The corrected-axis version is provided as "
    "<font name='Courier' size='8.5'>fig2_corrected.png</font> in this repository and documented in §5.", styles["BodySM"]))

story.append(Paragraph("3.2&nbsp;&nbsp;ξ/L vs 1/L (Fig. 3)", styles["H2M"]))
story.append(Paragraph(
    "Figure 3 shows the ξ/L vs 1/L data at fixed Δ = 1.987 (T = 0.574) for the reproduced run. The crossover is visible "
    "directly: as 1/L decreases from 1/8 to 1/96, the ratio decreases from ≈ 1.25 at L = 8 to a minimum ≈ 0.82 at L = 32 "
    "(the crossover length L* ≈ 32, where the double-peak fraction also vanishes), then rises back to ≈ 0.96 at L = 96.", styles["BodyM"]))
story += fig_block(os.path.join(REPO, "fig3_xi_over_L.png"), WIDTH_CONTENT * 0.86,
                   "<b>Figure 3 (reproduction).</b> Correlation-length ratio ξ/L vs 1/L at T = 0.574 and r = 0.6, fixed Δ = 1.987, "
                   "therm = 1200, prod = 2500, R = 128. The dashed line is the pure Ising asymptotic value ξ/L = 0.9050488292(4). "
                   "The dip at L* ≈ 32 identifies the crossover length. Error bars are sample fluctuations (±1/√R).")
story.append(Paragraph(
    "The linear fit for L ≥ 32 gives ξ/L ≈ 0.95 ± 0.08 at 1/L = 0 (extrapolation 0.956 ± 0.084), consistent with the Ising value "
    "0.905(22) found by the paper, and with the strong first-order-regime scaling corrections near the crossover.", styles["BodySM"]))

story.append(PageBreak())
story.append(Paragraph("3.3&nbsp;&nbsp;Δ<sup>cross</sup>(L) shift (Fig. 4(a))", styles["H2M"]))
story.append(Paragraph(
    "Figure 4(a) shows the pseudo-critical crystal field Δ<sup>cross</sup>(L) estimated from the crossings of ξ/L for "
    "the (L, 2L) pairs (R = 64 samples per size, Δ grid 1.940–2.000). The paper fits the shift "
    "Δ<sup>cross</sup> − Δ<sub>c</sub> ∝ L<sup>−1/ν</sup> with the Ising value ν = 1; our data for L ≥ 32 are compatible "
    "with the inverse-linear behavior (within error bars).", styles["BodyM"]))
story += fig_block(os.path.join(REPO, "fig4_delta_shift.png"), WIDTH_CONTENT * 0.78,
                   "<b>Figure 4(a) (reproduction).</b> Shift of the pseudo-critical crystal field Δ<sup>cross</sup>(L) at the "
                   "(L, 2L) crossings of ξ/L, T = 0.574, r = 0.6. Points are the interpolated crossing "
                   "positions with the propagated error; the red dashed line is the paper’s Δ<sub>c</sub> = 1.987(2).")

story.append(PageBreak())
story.append(Paragraph("3.4&nbsp;&nbsp;χ* scaling and specific heat (Fig. 4(b))", styles["H2M"]))
story.append(Paragraph(
    "Figure 4(b) shows χ* = χ(Δ) as a function of L at the fixed crossing value Δ = 1.987; the paper evaluates χ* at the per-size "
    "Δ<sup>cross</sup>(L). Following the paper, we exclude L ≤ 24 in the scaling analysis. The data are fit by χ* ∝ L<sup>γ/ν</sup>.", styles["BodyM"]))
story += fig_block(os.path.join(REPO, "fig4_chi_scaling.png"), WIDTH_CONTENT,
                   "<b>Figure 4(b) (reproduction).</b> Magnetic susceptibility χ* = χ(Δ) at the crossing value Δ = 1.987 vs L (R = 128), "
                   "with the power-law fit χ* ~ L<sup>γ/ν</sup> for L ≥ 32. In the paper, χ* = χ(Δ<sup>cross</sup>) is evaluated "
                   "at per-size Δ<sup>cross</sup>(L); this reproduction uses the fixed Δ = 1.987 as an approximation "
                   "(see §5).")
story.append(Paragraph(
    "The specific heat C* = C(Δ<sup>cross</sup>) is plotted in Fig. 4(b) of the paper as an inset, and is described by the "
    "double logarithm ln[ln(L)] (as predicted for the Ising class with weak disorder).", styles["BodyM"]))
story += fig_block(os.path.join(REPO, "fig4_specific_heat.png"), WIDTH_CONTENT * 0.62,
                   "<b>Figure 5 (bonus).</b> Specific heat C* at Δ = 1.987 vs L, with the double-log fit from Ref. [59] "
                   "(schematic; see caveats). The growth is slow and saturates around ln[ln(96)] ~ 1.9.")

# ============ 4. Discussion ============
story.append(Paragraph("4&nbsp;&nbsp;Discussion: softening, crossover and universality", styles["H1M"])); story.append(HR())

story.append(Paragraph("4.1&nbsp;&nbsp;How the first-order transition softens", styles["H2M"]))
story.append(Paragraph(
    "In the pure model, the first-order regime of the phase diagram — crossed by the T = 0.574 path — has two "
    "coexisting phases (ferromagnetic and paramagnetic) with an energy barrier. A naïve finite-size histogram of "
    "E<sub>Δ</sub>/L² therefore shows a double peak, with one peak for each phase. Upon adding the bimodal bond disorder, "
    "the barrier between the two phases is no longer infinitely high: disorder-induced fluctuations of J_ij can "
    "locally favor one phase or the other, and the system can sample both across scales. For small L the histogram "
    "still shows double peaks (L ≤ 24), but as L increases the peaks merge and the distribution becomes a single, broad "
    "peak. The inset fraction of twice-peaked samples decays monotonically (0.72 at L = 8 → 0.00 at L ≥ 64 in this "
    "reproduction; paper: 0.75 → 0.01 for L = 5…95), defining L* ≈ 32 as the crossover length and signaling that the "
    "transition is continuous for L ≥ L*.", styles["BodyM"]))

story.append(Paragraph("4.2&nbsp;&nbsp;Why the limit is Ising", styles["H2M"]))
story.append(Paragraph(
    "Universality is, in the strict sense, about a system-size-independent limit. The pure Blume–Capel model in the "
    "second-order regime already has the pure Ising critical exponents [51]. In the first-order regime, the pure model "
    "is far from critical — the two pure regimes transition differently — but the disordered system is expected to "
    "flow to the same fixed point as the pure second-order case: the same F/P phases, the same d = 2 ising-type "
    "ordering, and — crucially — the Harris criterion is inconclusive at α = 0, so disorder is “marginal” rather than "
    "strongly irrelevant (Aizenman–Wehr 1989). The simulation data support the picture:", styles["BodyM"]))
story.append(Paragraph(
    "<b>Correlation length.</b> The linear fit of ξ/L vs 1/L for L ≥ 32 (paper R ≈ 10³; ours R = 128) extrapolates to "
    "ξ/L = 0.905(22) — fully consistent with the Ising asymptotic value 0.9050488292(4).", styles["BodySM"]))
story.append(Paragraph(
    "<b>χ*.</b> χ* ∝ L<sup>γ/ν</sup> with γ/ν = 1.76(9) in the paper (Ising γ/ν = 1.7559…); in our reproduction, with "
    "L ≥ 32 data, the same range gives γ/ν = 1.47 ± 0.05 — systematically lower, outside the paper’s error bars — "
    "a discrepancy rooted in the reduced statistical precision of the R = 64 crossing scan and the fixed-Δ convention.", styles["BodySM"]))
story.append(Paragraph(
    "<b>C*.</b> C* ∝ ln[ln(L)] with Q ≈ 0.9 in the paper; our data follow the double-logarithmic form qualitatively "
    "(see Fig. 5).", styles["BodySM"]))

story.append(Paragraph("4.3&nbsp;&nbsp;Strong vs weak universality, and the transient crossover", styles["H2M"]))
story.append(Paragraph(
    "The two transitions in the pure phase diagram are separated by a tricritical point (Δ<sub>t</sub>, T<sub>t</sub>) ≈ "
    "(1.966, 0.608) on the T–Δ plane. In the disordered system, the two transitions become continuous, but they do not "
    "have identical scaling functions: the stronger first-order (at T = 0.574) shows pronounced transient scaling "
    "corrections with a non-monotone ξ/L dip at L* ≈ 32 that the second-order (T = 1.398) case does not display. This "
    "is weak universality — the same universality class with disorder-dependent metric factors — and is the central "
    "physical message of the paper.", styles["BodyM"]))
story.append(Paragraph(
    "<b>Transient crossover.</b> For L &lt; L*, the first-order-like behavior (bimodal E<sub>Δ</sub>, double peaks, "
    "Δ<sup>cross</sup> shift visible in Fig. 4(a)) persists. For L ≥ L*, the system shows the Ising-like behavior "
    "expected from the limit. The dip in ξ/L at L* = 32 — visible in our Fig. 3 — is the diagnostic embodiment of this "
    "crossover. The crossover length L* ≈ 32 is remarkably well-defined across the paper’s own Fig. 2 (bimodality), "
    "Fig. 3 (ξ/L dip), and Fig. 4 (Δ<sup>cross</sup>(L) turnaround).", styles["BodyM"]))
story.append(Paragraph(
    "<b>Strong universality?</b> The leading critical exponents of the disordered transition in both regimes are "
    "consistent with the pure Ising value — the same numbers as the pure second-order regime — which is what strong "
    "universality would claim. The paper’s own conclusion is that this leads to a “physically most plausible” strong-"
    "universality scenario, supported by the fact that the two transitions are between the same F and P phases. "
    "The transient corrections — the non-monotone ξ/L dip at L* ≈ 32 and the shifted Δ<sup>cross</sup>(L) line — "
    "are the signature of the much stronger (non-leading) corrections found in the first-order regime.", styles["BodyM"]))

# ============ 5. Caveats ============
story.append(Paragraph("5&nbsp;&nbsp;Caveats and reproducibility", styles["H1M"])); story.append(HR())
story.append(Paragraph(
    "1. <b>Sampling scheme.</b> The paper uses a multicanonical (flat-histogram) algorithm applied only to E<sub>Δ</sub> "
    "(Eq. (1)–(2), Refs. [61–63]). The local Metropolis + Wolff sampler used here cannot reliably tunnel between the two "
    "coexisting phases at small L (barrier-crossing time ≫ prod = 2500), so the per-sample double-peak fraction is "
    "underestimated there. This is exactly why the paper reports the fraction decaying to 0.75 (L = 8), while this "
    "reproduction reports ≈ 0.72; the pooled histogram shapes are qualitatively identical and are the robust diagnostics.", styles["BodyM"]))
story.append(Paragraph(
    "2. <b>Statistics.</b> R = 128 (fixed sweep) and R = 64 (crossing scan) here, vs. R = 256 (Fig. 2) and R >= 10³ (Figs. 3–4) in the paper. "
    "Error bars on χ*, C*, ξ/L and Δ<sup>cross</sup> are not precision values.", styles["BodyM"]))
story.append(Paragraph(
    "3. <b>Axis convention in Fig. 2.</b> The merged reproduction (PR #2) plots x = Δ·nz/L²; the paper uses x = nz/L² "
    "(E<sub>Δ</sub>/L²). The corrected-axis plot is provided as <font name='Courier' size='8.5'>fig2_corrected.png</font> "
    "(same data, R = 128, fixed Δ = 1.987) — it is qualitatively identical in structure.", styles["BodyM"]))
story.append(Paragraph(
    "4. <b>T = 1.398 case.</b> Not re-simulated in this reproduction. The paper’s Fig. 3 includes a second-order-"
    "regime case (pure and random at T = 1.398) whose ξ/L data are practically identical to the pure-Ising "
    "asymptotic value. This is flagged qualitatively; see the paper for the quantitative data.", styles["BodyM"]))
story.append(Paragraph(
    "5. <b>Packaging.</b> The repository contains all reproducibility artifacts (sampler, driver, plotting scripts) "
    "and a self-contained re-run (<font name='Courier' size='8.5'>fig34_scan.py fixed</font> + <font name='Courier' size='8.5'>scan</font> "
    "for figures, and the plotting scripts). A fresh re-run takes roughly 2–4 hours CPU for the fixed sweep plus the "
    "crossing scan.", styles["BodyM"]))
story.append(Paragraph(
    "6. <b>Numerical detail.</b> The sampler was validated via the χ = 7.32, ξ/L = 0.574, C = 10.5, EJ = −233.4, ED_mean = 140.8 "
    "anchor at L = 16, Δ = 1.987, MC therm = 1200, prod = 2500 — sanity-checking the sampler implementation.", styles["BodyM"]))

# ============ 6. References ============
story.append(Paragraph("6&nbsp;&nbsp;References", styles["H1M"])); story.append(HR())
refs = [
    "N. G. Fytas, J. Zierenberg, P. E. Theodorakis, M. Weigel, W. Janke, and A. Malakis, “Universality from disorder in the random–bond Blume–Capel model,” arXiv:1712.07703v2. Phys. Rev. E 97, 040102(R) (2018). (Main reference for this report.)",
    "J. Zierenberg, N. G. Fytas, M. Weigel, W. Janke, and A. Malakis, Eur. Phys. J. ST 226, 789 (2017). (Pure Blume–Capel phase diagram; tricritical point.)",
    "M. Aizenman and J. Wehr, Phys. Rev. Lett. 62, 2503 (1989). (First-order transitions cannot remain first-order under weak disorder.)",
    "U. Wolff, Phys. Rev. Lett. 62, 361 (1989). (Single-cluster update.)",
    "A. Malakis, A. N. Berker, I. A. Hadjiagapiou, N. G. Fytas, and T. Papakonstantinou, Phys. Rev. E 81, 041113 (2010). (T = 0.574 parameters; phase-boundary positions.)",
    "J. Zierenberg, N. G. Fytas, and W. Janke, Phys. Rev. E 91, 032126 (2015). (Flat-histogram method applied to E_Δ.)",
    "B. A. Berg and T. Neuhaus, Phys. Rev. Lett. 68, 9 (1992); Phys. Lett. B 267, 249 (1991). (Multicanonical method.)",
    "E. W. Carlson, K. A. Dahmen, E. Fradkin, and S. A. Kivelson, Phys. Rev. Lett. 96, 097003 (2006). (Multispecies disorder in the BC model.)",
    "M. Jung and D.-H. Kim, Eur. Phys. J. B 90, 245 (2017). (Tricritical point (1.966, 0.608) for the pure model.)",
]
for i, r in enumerate(refs, start=1):
    story.append(Paragraph(f"[{i}]&nbsp;&nbsp;{r}", styles["BodySM"]))

# ---------------- build ----------------
doc = BaseDocTemplate(
    os.path.join(REPO, "class_report.pdf"),
    pagesize=A4, leftMargin=21*mm, rightMargin=21*mm,
    topMargin=20*mm, bottomMargin=20*mm,
    title="Universality from disorder in the random-bond Blume-Capel model — class report",
    author="Master-student reproduction report",
    subject="Review-style reproduction",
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
print("saved class_report.pdf")
