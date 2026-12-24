#!/usr/bin/env python
"""
Reproduction of Fig. 2 from
"Universality from disorder in the random-bond Blume-Capel model"
(arXiv:1712.07703v2).

The paper studies the random-bond Blume-Capel model
    H = -sum_<x,y> J_xy sigma_x sigma_y + Delta * sum_x sigma_x^2
with bimodal nearest-neighbor bonds J1 = 2/(1+r) (prob 1/2) and
J2 = 2r/(1+r) (prob 1/2), J1+J2 = 2, r = J2/J1.

Key point (why the notebook in this repo failed): the paper plots
P(E_Delta/L^2) at a FIXED crystal field equal to the crossing value
Delta_c = 1.987(2) (Fig. 4a) at T = 0.574, and shows the softening of
the first-order transition: a double peak for small L, becoming a
single broad peak at large L (L >= L* ~ 32).

The notebook instead scanned Delta per system size (delta_cross_map),
which changes the physics per size and produces the wrong shape.

Sampling: local Metropolis + Wolff single-cluster hybrid sweep (same
algorithm as the paper's canonical runs).  The paper used a flat
(multicanonical) histogram along E_Delta; a local canonical sampler
cannot tunnel between the two phases for small L, which is why the
inset fraction of double-peaked samples underestimates the paper's
value and why the pooled histogram is the robust indicator.

Axes/units:
    E_Delta = Delta * sum_x sigma_x^2  (crystal-field energy)
    x-axis  E_Delta/L^2  in the paper's units.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from numba import njit
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

# ---------- model (same as the notebook) ----------
def build_lattice(L, r, seed):
    rng = np.random.default_rng(seed)
    N = L * L
    nn = np.empty((N, 4), dtype=np.int64)
    J_bonds = np.empty((N, 4), dtype=np.float64)
    J1 = 2.0 / (1.0 + r)
    J2 = 2.0 * r / (1.0 + r)
    for row in range(L):
        for col in range(L):
            i = row * L + col
            nn[i, 0] = ((row - 1) % L) * L + col
            nn[i, 1] = ((row + 1) % L) * L + col
            nn[i, 2] = row * L + ((col - 1) % L)
            nn[i, 3] = row * L + ((col + 1) % L)
    for i in range(N):
        j_dn = nn[i, 1]
        val_dn = J1 if rng.random() < 0.5 else J2
        J_bonds[i, 1] = val_dn
        J_bonds[j_dn, 0] = val_dn
        j_rt = nn[i, 3]
        val_rt = J1 if rng.random() < 0.5 else J2
        J_bonds[i, 3] = val_rt
        J_bonds[j_rt, 2] = val_rt
    return nn, J_bonds


@njit
def hybrid_sweep(s, nn, J_bonds, T, Delta):
    N = s.size
    beta = 1.0 / T
    for _ in range(N):
        i = np.random.randint(N)
        old_s = s[i]
        choice = np.random.randint(2)
        if old_s == -1:
            new_s = 0 if choice == 0 else 1
        elif old_s == 0:
            new_s = -1 if choice == 0 else 1
        else:
            new_s = -1 if choice == 0 else 0
        h_loc = 0.0
        for k in range(4):
            h_loc += J_bonds[i, k] * s[nn[i, k]]
        dE = -(new_s - old_s) * h_loc + Delta * (new_s * new_s - old_s * old_s)
        if dE <= 0.0 or np.random.random() < np.exp(-beta * dE):
            s[i] = new_s
    # Wolff single-cluster update on ±1 spins
    seed = np.random.randint(N)
    orig = s[seed]
    if orig != 0:
        mask = np.zeros(N, dtype=np.bool_)
        queue = np.empty(N, dtype=np.int64)
        mask[seed] = True
        queue[0] = seed
        head, tail = 0, 1
        while head < tail:
            curr = queue[head]
            head += 1
            for k in range(4):
                nb = nn[curr, k]
                if not mask[nb] and s[nb] == orig:
                    p_bond = 1.0 - np.exp(-2.0 * beta * J_bonds[curr, k])
                    if np.random.random() < p_bond:
                        mask[nb] = True
                        queue[tail] = nb
                        tail += 1
        for idx in range(tail):
            s[queue[idx]] = -orig


@njit
def simulate_sample(nn, J_bonds, L, T, Delta, therm_sweeps, prod_sweeps, seed):
    np.random.seed(seed)
    N = L * L
    s = np.ones(N, dtype=np.int8)
    for i in range(N):
        if np.random.random() < 0.3:
            s[i] = 0
    for _ in range(therm_sweeps):
        hybrid_sweep(s, nn, J_bonds, T, Delta)
    e_delta_hist = np.empty(prod_sweeps, dtype=np.float64)
    for step in range(prod_sweeps):
        hybrid_sweep(s, nn, J_bonds, T, Delta)
        nz = 0
        for i in range(N):
            if s[i] != 0:
                nz += 1
        e_delta_hist[step] = nz / N   # sum sigma^2 / L^2
    return e_delta_hist


# ---------- parameters (paper Fig. 2) ----------
T1 = 0.574
r_disorder = 0.6
Delta = 1.987          # fixed crossing value (paper: Delta_c = 1.987(2))
R_samples = 128
therm = 1200
prod = 2500
Ls = [8, 12, 16, 24, 32, 48, 64, 96]


def main():
    data = {}
    for L in Ls:
        print(f"L = {L}  (T = {T1}, Delta = {Delta}) ...", flush=True)
        hists = []
        for rep in range(R_samples):
            nn, J_bonds = build_lattice(L, r_disorder, seed=1000 * L + rep)
            hist = simulate_sample(nn, J_bonds, L, T1, Delta, therm, prod,
                                   seed=90000 + 100 * L + rep)
            hists.append(hist)
        data[L] = np.array(hists)

    # ---------- figure ----------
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
        H = data[L]
        R = H.shape[0]
        bins = np.linspace(0, 1, 80)
        # pooled over disorder samples (average of per-sample normalized densities)
        pooled, _ = np.histogram(np.concatenate(H), bins=bins, density=True)
        c = 0.5 * (bins[:-1] + bins[1:])
        x = Delta * c                      # E_Delta/L^2 = Delta * sum sigma^2 / L^2
        s = gaussian_filter1d(pooled, sigma=2)
        ax.plot(x, s, lw=2.4, color=colors[i], label=f"L = {L}")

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
        "Figure 2 (reproduction): distribution of the crystal-field energy, per system size\n"
        f"T = {T1},  r = {r_disorder},  $\\Delta$ = 1.987 (crossing value),  R = {R_samples} disorder samples",
        fontsize=12.5)
    ax.grid(alpha=0.25)
    ax.set_xlim(0, Delta)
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
    ax_in.annotate(f"R = {R_samples}", xy=(0.5, 0.88), xycoords='axes fraction',
                   ha='center', fontsize=9, color='dimgray')

    out = "fig2_reproduction.png"
    plt.savefig(out, dpi=200, bbox_inches='tight')
    plt.savefig("fig2_reproduction.pdf", bbox_inches='tight')
    print("saved " + out)
    print("inset fractions:", dict(zip(Ls, [round(f, 3) for f in frac])))


if __name__ == "__main__":
    main()
