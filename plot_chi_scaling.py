"""Figure 4(b): magnetic susceptibility chi* ~ L^(gamma/nu)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

D = np.load('/tmp/fig34_fixed.npz')
Ls = [8, 12, 16, 24, 32, 48, 64, 96]
chi = np.array([np.mean(D[f"L{L}_chi"]) for L in Ls])
chi_err = np.array([np.std(D[f"L{L}_chi"]) / np.sqrt(len(D[f"L{L}_chi"])) for L in Ls])
Ls_arr = np.array(Ls, dtype=float)

fig, ax = plt.subplots(figsize=(7.8, 5.8))
ax.errorbar(Ls_arr, chi, yerr=chi_err, fmt="s-", color="#1b7f78", markersize=7, capsize=4.5, lw=1.8,
            label="random model, T = 0.574, fixed Δ = 1.987 (R = 128)")

# fit for L >= 32
mask = Ls_arr >= 32
popt, pcov = curve_fit(lambda L, A, g: A * L ** g, Ls_arr[mask], chi[mask],
                       sigma=chi_err[mask], p0=[0.5, 1.7], maxfev=5000)
err_g = np.sqrt(np.diag(pcov)[1])
Lfine = np.linspace(Ls_arr[mask].min(), Ls_arr[mask].max(), 100)
ax.plot(Lfine, popt[0] * Lfine ** popt[1], "r--", lw=2,
        label=f"fit: γ/ν = {popt[1]:.2f} ± {err_g:.2f}  (2D Ising: 1.75)")
ax.annotate(f"γ/ν = {popt[1]:.2f} ± {err_g:.2f}\n(L ≥ 32, excludes L ≤ 24)",
            xy=(1.0, 0.28), xycoords='axes fraction', ha='center', fontsize=9,
            color="#5a1e1e", bbox=dict(boxstyle="round,pad=0.4", fc="#fdf0f0", ec="#f2c1c1"))

ax.set_xscale('log', base=2)
ax.set_xticks(Ls)
ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
ax.set_xlabel("L", fontsize=14)
ax.set_ylabel(r"$\chi^*$", fontsize=14)
ax.set_title("Figure 4(b) (reproduction): magnetic susceptibility at fixed Δ = 1.987", fontsize=12.5)
ax.grid(alpha=0.25)
ax.legend(fontsize=8.5, loc="upper left", frameon=True)
plt.tight_layout()
plt.savefig("fig4_chi_scaling.png", dpi=200, bbox_inches="tight")
plt.savefig("fig4_chi_scaling.pdf", bbox_inches="tight")
print("saved fig4_chi_scaling; gamma/nu = %.2f +- %.2f" % (popt[1], err_g))
