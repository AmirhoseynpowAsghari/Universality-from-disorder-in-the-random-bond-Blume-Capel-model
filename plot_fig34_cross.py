"""Figure 4(a): pseudo-critical crystal field Delta_cross(L) at (L, 2L) crossings of xi/L."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = np.load('/tmp/fig34_scan.npz')
PAIRS = [(8, 16), (12, 24), (16, 32), (24, 48), (32, 64), (48, 96)]
DELTAS = [1.940, 1.960, 1.970, 1.980, 1.987, 1.990, 2.000]

cross_data = {}
for L, L2 in PAIRS:
    ks = [f"{L:d}x{L2:d}_D{d:.3f}_small_xi" for d in DELTAS]
    ok = [d for d, k in zip(DELTAS, ks) if k in D.files]
    xi_small = np.array([np.mean(D[f"{L:d}x{L2:d}_D{d:.3f}_small_xi"]) for d in ok])
    xi_big = np.array([np.mean(D[f"{L:d}x{L2:d}_D{d:.3f}_big_xi"]) for d in ok])
    # error bars of diff (independent samples, sem = std/sqrt(R))
    sem_small = np.array([np.std(D[f"{L:d}x{L2:d}_D{d:.3f}_small_xi"]) / np.sqrt(len(D[f"{L:d}x{L2:d}_D{d:.3f}_small_xi"])) for d in ok])
    sem_big = np.array([np.std(D[f"{L:d}x{L2:d}_D{d:.3f}_big_xi"]) / np.sqrt(len(D[f"{L:d}x{L2:d}_D{d:.3f}_big_xi"])) for d in ok])
    sem_diff = np.sqrt(sem_small**2 + sem_big**2)
    diff = xi_small - xi_big
    idx = np.where(np.sign(diff[:-1]) != np.sign(diff[1:]))[0]
    delta_cross = None
    delta_err = None
    for i in idx:
        x0, x1 = ok[i], ok[i + 1]
        y0, y1 = diff[i], diff[i + 1]
        delta_cross = x0 - y0 * (x1 - x0) / (y1 - y0)
        # estimate crossing position error from sem_diff
        # residual noise propagates: err_in = sem_diff * dx / |slope|
        slope = (y1 - y0) / (x1 - x0)
        err = np.sqrt(sem_diff[i]**2 + sem_diff[i + 1]**2) / max(abs(slope), 1e-3)
        delta_err = err
        break
    cross_data[(L, L2)] = dict(Delta=delta_cross, Delta_err=delta_err, ok=ok,
                              xi_small=xi_small, xi_big=xi_big, diff=diff)

print("Crossing data:")
for k, v in cross_data.items():
    if v["Delta"] is not None:
        print(k, "Delta_cross = %.4f (+-%.3f)" % (v["Delta"], v["Delta_err"]))
    else:
        print(k, "Delta_cross = N/A")

fig, ax = plt.subplots(figsize=(7.8, 5.8))
Lvals = np.array([L for (L, L2), v in cross_data.items() if v["Delta"] is not None])
Dc = np.array([v["Delta"] for (L, L2), v in cross_data.items() if v["Delta"] is not None])
Dc_err = np.array([v["Delta_err"] for (L, L2), v in cross_data.items() if v["Delta"] is not None])
ax.errorbar(Lvals, Dc, yerr=Dc_err, fmt='o', markersize=8, color="#1b2451",
            capsize=5, elinewidth=1.5, label="(L, 2L) crossings (R = 64)")
ax.axhline(1.987, color="crimson", ls="--", lw=1.6,
           label="paper Δ_c = 1.987(2)")
ax.set_xlabel("L", fontsize=14)
ax.set_ylabel(r"$\Delta^{\rm cross}(L)$", fontsize=14)
ax.set_title("Figure 4(a) (reproduction): shift of the pseudo-critical crystal field", fontsize=12.5)
ax.legend(fontsize=9, loc="lower right")
ax.grid(alpha=0.25)
ax.set_xticks(Lvals)
# annotate crossing values
for x, y in zip(Lvals, Dc):
    ax.annotate(f"{y:.3f}", xy=(x, y), xytext=(0, 11), textcoords="offset points",
                ha="center", fontsize=8, color="#1b2451")
plt.tight_layout()
plt.savefig("fig4_delta_shift.png", dpi=200, bbox_inches="tight")
plt.savefig("fig4_delta_shift.pdf", bbox_inches="tight")
print("saved fig4_delta_shift")
