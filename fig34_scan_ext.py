"""Extended crossing scan: only pairs with L >= 24, extra Deltas above 1.987."""
import numpy as np, time, sys
sys.path.insert(0, '.')
from measure_sweep import build_lattice, simulate_sample

T1 = 0.574
r = 0.6
therm, prod = 1200, 2500
R_SCAN = 64
DELTAS_EXTRA = [1.990, 2.000]
PAIRS = [(24, 48), (32, 64), (48, 96)]

out = {}
for L, L2 in PAIRS:
    for d in DELTAS_EXTRA:
        t = time.time()
        for size, Lcur in [("small", L), ("big", L2)]:
            samples = []
            for rep in range(R_SCAN):
                nn, J = build_lattice(Lcur, r, seed=31337 * Lcur + rep)
                nz_hist, chi, xi_L, nz_mean, nz_std, C, EJ, ED_mean = simulate_sample(
                    nn, J, Lcur, T1, d, therm, prod,
                    seed=88000 + 500 * Lcur + rep, track_ej=False)
                samples.append({"xi_L": xi_L, "chi": chi, "nz_mean": nz_mean,
                                "nz_hist": nz_hist})
            out[f"{L:d}x{L2:d}_D{d:.3f}_{size}_xi"] = np.array([s["xi_L"] for s in samples])
            out[f"{L:d}x{L2:d}_D{d:.3f}_{size}_chi"] = np.array([s["chi"] for s in samples])
            out[f"{L:d}x{L2:d}_D{d:.3f}_{size}_nz"] = np.array([s["nz_mean"] for s in samples])
        print(f"pair=({L},{L2}) Delta={d:.3f} done {time.time()-t:.1f}s", flush=True)

# merge into /tmp/fig34_scan.npz
old = np.load('/tmp/fig34_scan.npz')
merged = {k: old[k] for k in old.files}
merged.update(out)
np.savez('/tmp/fig34_scan.npz', **merged)
print("merged into /tmp/fig34_scan.npz", flush=True)
