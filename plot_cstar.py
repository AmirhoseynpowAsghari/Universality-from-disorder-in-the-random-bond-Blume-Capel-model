"""Specific heat C* vs L and log-ln fit."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = np.load('/tmp/fig34_fixed.npz')
Ls = [8, 12, 16, 24, 32, 48, 64, 96]
C = np.array([np.mean(D[f"L{L}_C"]) for L in Ls])
C_err = np.array([np.std(D[f"L{L}_C"]) / np.sqrt(len(D[f"L{L}_C"])) for L in Ls])
Ls_arr = np.array(Ls, dtype=float)

fig, ax = plt.subplots(figsize=(8.0, 5.8))
ax.errorbar(Ls_arr, C, yerr=C_err, fmt="^-", color="#0f5366", markersize=8, capsize=5,
            lw=1.8, label="random model, T = 0.574, fixed Δ = 1.987")

# fit for L >= 32: C ~ a * ln ln L + b
mask = Ls_arr >= 32
lnln = np.log(np.log(Ls_arr[mask]))
slope, intercept = np.polyfit(lnln, C[mask], 1)
Lfine = np.linspace(Ls_arr[mask].min(), Ls_arr[mask].max(), 100)
ax.plot(Lfine, slope * np.log(np.log(Lfine)) + intercept, "r--", lw=2,
        label=f"fit: {slope:.1f} · ln ln L + {intercept:.1f}  (L ≥ 32)")
ax.set_xscale('log', base=2)
ax.set_xticks(Ls)
ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
ax.set_title("Specific heat C* vs system size (fixed Δ = 1.987)", fontsize=12.5, pad=14)
ax.set_xlabel("L", fontsize=14)
ax.set_ylabel("C*", fontsize=14)
ax.grid(alpha=0.25)
ax.legend(fontsize=8.5, loc="upper left")
plt.tight_layout()
plt.savefig("fig4_specific_heat.png", dpi=200, bbox_inches="tight")
plt.savefig("fig4_specific_heat.pdf", bbox_inches="tight")
print("saved fig4_specific_heat; chi* fit L>=32: %.1f ln ln L + %.1f" % (slope, intercept))
