"""Figure 2 (corrected): pooled P(E_Delta/L^2) at fixed Delta=1.987.
x-axis is E_Delta/L^2 = nz/N (paper convention, E_Delta = sum sigma^2)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

D = np.load('/tmp/fig34_fixed.npz')
T1 = 0.574
r_disorder = 0.6
Delta = 1.987
Ls = [8, 12, 16, 24, 32, 48, 64, 96]

plt.rcParams.update({
    "figure.dpi": 160, "font.size": 11,
    "axes.titlesize": 12.5, "axes.labelsize": 13, "legend.fontsize": 9,
})

fig = plt.figure(figsize=(12.5, 6.4))
gs = fig.add_gridspec(1, 2, width_ratios=[2.5, 1.0], wspace=0.22)
ax = fig.add_subplot(gs[0, 0])
ax_in = fig.add_subplot(gs[0, 1])

cm = LinearSegmentedColormap.from_list(
    "Lgrad", ["#7fc6bd", "#41a191", "#1b7f78", "#0f5366", "#183d6b", "#1b2451"])
colors = [cm(i / (len(Ls) - 1)) for i in range(len(Ls))]

frac = []
for i, L in enumerate(Ls):
    H = D[f"L{L}_hist"]     # shape (R, prod), nz/L^2 values
    R = H.shape[0]
    bins = np.linspace(0, 1, 80)
    pooled, _ = np.histogram(np.concatenate(H), bins=bins, density=True)
    c = 0.5 * (bins[:-1] + bins[1:])
    s = gaussian_filter1d(pooled, sigma=2)
    ax.plot(c, s, lw=2.4, color=colors[i], label=f"L = {L}")
    fr = 0
    for h in H:
        c2, _ = np.histogram(h, bins=60, density=True, range=(0, 1))
        s2 = gaussian_filter1d(c2, sigma=2)
        pks, _ = find_peaks(s2, prominence=0.005)
        if len(pks) >= 2:
            fr += 1
    frac.append(fr / R)

ax.set_xlabel(r"$E_\Delta/L^2$", fontsize=14)
ax.set_ylabel(r"$P(E_\Delta/L^2)$", fontsize=14)
ax.set_title(
    "Figure 2 (reproduction): distribution of the crystal-field energy per size\n"
    f"T = {T1},  r = {r_disorder},  $\\Delta$ = 1.987 (crossing value),  R = 128 disorder samples",
    fontsize=12.5)
ax.grid(alpha=0.25)
ax.set_xlim(0, 1)
ax.set_ylim(bottom=0)
ax.legend(frameon=True, loc="upper right", bbox_to_anchor=(1.0, 0.99), ncol=2, fontsize=9)

ax_in.plot(Ls, frac, marker='o', color='#112e51', lw=2.0, markersize=5.5)
ax_in.set_xscale('log', base=2)
ax_in.set_xticks([8, 16, 32, 64])
ax_in.get_xaxis().set_major_formatter(plt.ScalarFormatter())
ax_in.set_yticks([0.0, 0.5, 1.0])
ax_in.grid(alpha=0.3)
ax_in.set_ylim(-0.05, 1.0)
ax_in.set_xlabel(r"$L$", fontsize=12)
ax_in.set_ylabel(r"$R_{\mathrm{2peaks}}/R$", fontsize=11.5)
ax_in.set_title("fraction with double peak", fontsize=11.5)
ax_in.tick_params(labelsize=9)
ax_in.annotate("R = 128", xy=(0.5, 0.88), xycoords='axes fraction', ha='center', fontsize=9, color='dimgray')

plt.savefig('fig2_corrected.png', dpi=200, bbox_inches='tight')
plt.savefig('fig2_corrected.pdf', bbox_inches='tight')
print("saved fig2")
print("inset:", dict(zip(Ls, [round(f, 3) for f in frac])))
