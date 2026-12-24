"""Shared Monte-Carlo module (mirrors the notebook, plus energy/C* tracking)."""
import numpy as np
from numba import njit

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
def measure_fourier_F(s, L, cos_table, sin_table):
    re_x, im_x = 0.0, 0.0
    re_y, im_y = 0.0, 0.0
    for r in range(L):
        for c in range(L):
            val = s[r * L + c]
            if val != 0:
                re_x += val * cos_table[c]
                im_x += val * sin_table[c]
                re_y += val * cos_table[r]
                im_y += val * sin_table[r]
    return 0.5 * (re_x * re_x + im_x * im_x + re_y * re_y + im_y * im_y)


@njit
def energy_of_bonds(s, nn, J_bonds):
    N = s.size
    E = 0.0
    for i in range(N):
        E += J_bonds[i, 1] * s[i] * s[nn[i, 1]] + J_bonds[i, 3] * s[i] * s[nn[i, 3]]
    return -E


@njit
def simulate_sample(nn, J_bonds, L, T, Delta, therm_sweeps, prod_sweeps, seed,
                    track_ej=False):
    """Returns tuple (nz_hist, chi, xi_L, nz_mean, nz_std, C, EJ, ED_mean)."""
    np.random.seed(seed)
    N = L * L
    beta = 1.0 / T
    s = np.ones(N, dtype=np.int8)
    for i in range(N):
        if np.random.random() < 0.3:
            s[i] = 0

    cos_t = np.cos(2.0 * np.pi * np.arange(L) / L)
    sin_t = np.sin(2.0 * np.pi * np.arange(L) / L)

    for _ in range(therm_sweeps):
        hybrid_sweep(s, nn, J_bonds, T, Delta)

    nz_hist = np.empty(prod_sweeps, dtype=np.float64)
    sum_abs_m = 0.0
    sum_m2 = 0.0
    sum_F = 0.0
    sum_EJ = 0.0
    sum_ED = 0.0
    sum_EJ_ED = 0.0

    for step in range(prod_sweeps):
        hybrid_sweep(s, nn, J_bonds, T, Delta)
        m = 0.0
        nz = 0
        for i in range(N):
            val = s[i]
            m += val
            if val != 0:
                nz += 1
        ed_delta = nz / N           # E_Delta/L^2
        nz_hist[step] = ed_delta
        sum_abs_m += abs(m)
        sum_m2 += m * m
        sum_F += measure_fourier_F(s, L, cos_t, sin_t)
        if track_ej:
            EJ = energy_of_bonds(s, nn, J_bonds)
            sum_EJ += EJ
            sum_ED += nz
            sum_EJ_ED += EJ * nz

    mean_abs_m = sum_abs_m / prod_sweeps
    mean_m2 = sum_m2 / prod_sweeps
    mean_F = sum_F / prod_sweeps
    chi = beta * (mean_m2 - mean_abs_m * mean_abs_m) / N
    ratio = mean_m2 / mean_F if mean_F > 0 else 1.0
    xi = (1.0 / (2.0 * np.sin(np.pi / L))) * np.sqrt(max(0.0, ratio - 1.0))
    xi_over_L = xi / L

    C = -1.0
    EJ = 0.0
    ED_mean = 0.0
    if track_ej:
        mean_EJ = sum_EJ / prod_sweeps
        mean_ED = sum_ED / prod_sweeps
        mean_EJ_ED = sum_EJ_ED / prod_sweeps
        C = -beta * (mean_EJ_ED - mean_EJ * mean_ED) / N
        EJ = mean_EJ
        ED_mean = mean_ED
    return (nz_hist, chi, xi_over_L, np.mean(nz_hist), np.std(nz_hist),
            C, EJ, ED_mean)
