"""Fig 3/4 data: fixed-Delta sweep + crossing scan, T=0.574, r=0.6."""
import numpy as np, time, sys
sys.path.insert(0, '.')
from measure_sweep import build_lattice, simulate_sample

T1 = 0.574
r = 0.6
LGRID_FIXED = [8, 12, 16, 24, 32, 48, 64, 96]
R = 128
therm, prod = 1200, 2500
LGRID_SCAN = [1.94, 1.96, 1.97, 1.98, 1.987]
PAIRS = [(8, 16), (12, 24), (16, 32), (24, 48), (32, 64), (48, 96)]
R_SCAN = 64

def run_fixed():
    print("=== FIXED-Delta sweep: Delta=1.987, L in", LGRID_FIXED, flush=True)
    data = {}
    for L in LGRID_FIXED:
        t = time.time()
        samples = []
        for rep in range(R):
            nn, J = build_lattice(L, r, seed=1000 * L + rep)
            nz_hist, chi, xi_L, nz_mean, nz_std, C, EJ, ED_mean = simulate_sample(
                nn, J, L, T1, 1.987, therm, prod,
                seed=90000 + 100 * L + rep, track_ej=True)
            samples.append({"nz_hist": nz_hist, "chi": chi, "xi_L": xi_L,
                            "nz_mean": nz_mean, "C": C, "EJ": EJ, "ED_mean": ED_mean})
        data[L] = samples
        print(f"  L={L:3d} done {time.time()-t:.1f}s  mean_xi/L={np.mean([s['xi_L'] for s in samples]):.3f}", flush=True)
    return data

def flatten_fixed(fixed):
    out = {}
    for L, samples in fixed.items():
        hists = np.array([s["nz_hist"] for s in samples])
        out[f"L{L}_hist"] = hists
        out[f"L{L}_xi"] = np.array([s["xi_L"] for s in samples])
        out[f"L{L}_chi"] = np.array([s["chi"] for s in samples])
        out[f"L{L}_C"] = np.array([s["C"] for s in samples])
        out[f"L{L}_nz"] = np.array([s["nz_mean"] for s in samples])
    return out

def run_scan():
    print("=== CROSSING scan: pairs", PAIRS, flush=True)
    scan = {}
    for L, L2 in PAIRS:
        for D in LGRID_SCAN:
            t = time.time()
            for size, Lcur in [("small", L), ("big", L2)]:
                samples = []
                for rep in range(R_SCAN):
                    nn, J = build_lattice(Lcur, r, seed=31337 * Lcur + rep)
                    nz_hist, chi, xi_L, nz_mean, nz_std, C, EJ, ED_mean = simulate_sample(
                        nn, J, Lcur, T1, D, therm, prod,
                        seed=88000 + 500 * Lcur + rep, track_ej=False)
                    samples.append({"nz_hist": nz_hist, "chi": chi, "xi_L": xi_L, "nz_mean": nz_mean})
                scan[f"{L:d}x{L2:d}_D{D:.3f}_{size}"] = samples
            print(f"  pair=({L},{L2}) Delta={D:.3f} done {time.time()-t:.1f}s", flush=True)
    return scan

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "fixed"):
        fixed = run_fixed()
        np.savez("/tmp/fig34_fixed.npz", **flatten_fixed(fixed))
    if which in ("all", "scan"):
        scan = run_scan()
        out = {}
        for k, samples in scan.items():
            out[k + "_xi"] = np.array([s["xi_L"] for s in samples])
            out[k + "_chi"] = np.array([s["chi"] for s in samples])
            out[k + "_nz"] = np.array([s["nz_mean"] for s in samples])
        np.savez("/tmp/fig34_scan.npz", **out)
    print("saved", flush=True)
