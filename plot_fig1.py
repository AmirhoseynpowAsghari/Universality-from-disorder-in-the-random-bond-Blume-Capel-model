"""Figure 1 — schematic reproduction of the pure 2D Blume-Capel phase diagram.
Anchors (paper, arXiv:1712.07703v2, Fig. 1 caption + text):
  T0 = 1.693 (Delta=0), tricritical (1.966, 0.608), Delta_0 = 2 (T=0).
This is a *schematic* reconstruction from the paper's stated anchor points.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon

T0 = 1.693
T_tri = 0.608
D_tri = 1.966
D0 = 2.0
T1 = 0.574
T2 = 1.398

fig, ax = plt.subplots(figsize=(8.6, 7.2))
plt.rcParams.update({"font.size": 12})

# ---- pure model continuous (solid) line: T(Delta), anchored at (0,T0) and (D_tri,T_tri)
# smooth convex interpolation, stays above the dotted line
def T_cont(D):
    u = D / D_tri
    return T_tri + (T0 - T_tri) * (1 - u) ** 1.35

# dotted first-order line: from (D_tri,T_tri) down to (D0,0), near-vertical at low T
def T_first(D):
    u = (D - D_tri) / (D0 - D_tri)
    return T_tri * (1 - u) ** 1.2

D_cont = np.linspace(0.0, D_tri, 400)
ax.fill_between(D_cont, 0.0, T_cont(D_cont), color="#fde8e4", alpha=0.55, zorder=0)
ax.axhline(0, color="#888888", lw=0.8, zorder=1)

D_first = np.linspace(D_tri, D0, 200)
ax.fill_betweenx(T_first(D_first), D_first, D0, color="#fde8e4", alpha=0.55, zorder=0)

ax.plot(D_cont, T_cont(D_cont), color="#1b2451", lw=2.6, ls="-", zorder=3)
ax.text(0.62, 1.545, "continuous", fontsize=11, style="italic", color="#1b2451",
        rotation=-24, zorder=4)
ax.plot(D_first, T_first(D_first), color="#c0392b", lw=3.0, ls=":", zorder=2)
ax.text(2.06, 0.42, "first-order", fontsize=11, style="italic", color="#c0392b",
        rotation=90, zorder=4, ha="center", va="center")

# tricritical point (black rhombus)
ax.plot([D_tri], [T_tri], marker="D", markersize=9, markerfacecolor="black",
        markeredgecolor="black", zorder=6)

ax.text(0.06, T0 + 0.05, r"$T_0 \approx 1.693$", fontsize=12, ha="left", color="#1b2451")
ax.annotate(r"$(\Delta_t,T_t)\approx(1.966,0.608)$", xy=(D_tri, T_tri), xytext=(1.02, 0.85),
            arrowprops=dict(arrowstyle="->", lw=1.4, color="#1b2451"),
            fontsize=12, ha="left", va="bottom", color="#1b2451", zorder=5)
ax.text(0.02, -0.045, r"$\Delta_0 = zJ/2 = 2$ at $T = 0$", fontsize=11.5, ha="left",
        va="top", color="#1b2451", zorder=4)

# phase labels
ax.text(0.42, 0.42, "F", fontsize=22, fontweight="bold", color="#c0392b", zorder=4)
ax.text(0.42, 1.62, "P", fontsize=22, fontweight="bold", color="#1b2451", zorder=4)
ax.text(1.72, 0.5, "F", fontsize=22, fontweight="bold", color="#c0392b", zorder=4)
ax.text(1.30, 1.54, "P", fontsize=22, fontweight="bold", color="#1b2451", zorder=4)

# ---- arrows ----
# T1 = 0.574 path: horizontal crossing toward the first-order line
u1 = (T1 - T_tri) / (T0 - T_tri)   # not used directly
D_arrow1 = np.interp(T1, T_cont(D_cont)[::-1], D_cont[::-1]) if (T1 < T0) else 0.0
ax.annotate("", xy=(D_arrow1 - 0.04, T1), xytext=(0.15, T1),
            arrowprops=dict(arrowstyle="-|>", lw=2.2, color="#1b7f78"), zorder=5)
ax.text(0.36, T1 - 0.045, "$T_1 = 0.574$", fontsize=12, color="#0f5366", ha="center")

# T2 = 1.398 path: toward the continuous line
cont_at = T_cont(D_cont)
D_arrow2 = D_cont[np.argmin(np.abs(cont_at - T2))]
ax.annotate("", xy=(D_arrow2 - 0.04, T2), xytext=(0.15, T2),
            arrowprops=dict(arrowstyle="-|>", lw=2.2, color="#1b7f78"), zorder=5)
ax.text(0.36, T2 - 0.055, "$T_2 = 1.398$", fontsize=12, color="#0f5366", ha="center")

ax.set_xlim(0.0, 2.35)
ax.set_ylim(-0.06, 1.78)
ax.set_xlabel(r"$\Delta$", fontsize=16)
ax.set_ylabel(r"$T$", fontsize=16)
ax.set_title("Figure 1 (schematic): Phase diagram of the pure 2D Blume–Capel model",
             fontsize=14, pad=14)
ax.grid(ls=":", lw=0.5, alpha=0.4)

note = ("Schematic reconstruction from the paper's stated anchor points\n"
        "(T0 ≈ 1.693, tricritical ≈ (1.966, 0.608), Δ0 = zJ/2 = 2); "
        "the exact line shape is not reproduced here.")
fig.text(0.5, 0.015, note, ha="center", va="bottom", fontsize=7.5, color="#555555")

plt.tight_layout(rect=(0, 0.05, 1, 1))
plt.savefig("fig1_pure_phase_diagram.png", dpi=220, bbox_inches="tight")
plt.savefig("fig1_pure_phase_diagram.pdf", bbox_inches="tight")
print("saved fig1")
