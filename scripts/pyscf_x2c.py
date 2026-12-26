"""Independent check: scalar X2C all-electron atom of PySCF (PBE0, spherical average, fractional occupation) against DKH(3) of CP2K, eigenvalues in eV"""
import json, sys, numpy as np
from pyscf import gto, dft
HA = 27.211386245988; el, conf = sys.argv[1], sys.argv[2]
ref = json.load(open(f"reference_{'Ca_q10' if el == 'Ca' else 'Ti_q12'}_PBE0.json"))["free|" + conf][1]
occ_l = {0: [2.0] * 3, 1: [6.0] * 2, 2: []}                      # 1s 2s 3s, 2p 3p
for w in conf.split(): occ_l["spd".index(w[1])].append(float(w[2:]))
m = gto.M(atom=f"{el} 0 0 0", charge=gto.charge(el) - int(sum(map(sum, occ_l.values()))), spin=None, verbose=0,
          basis={el: [[l, [0.01 * 1.8 ** k, 1.0]] for l, n in enumerate((34, 30, 25)) for k in range(n)]})
mf = dft.rks.RKS(m).x2c()  # dft.RKS would return the open-shell ROKS for an odd number of electrons, CP2K KOHN-SHAM is spin-restricted
print(type(mf).__mro__[1].__name__, end=" "); mf.xc = "PBE0"; mf.grids.level = 7; mf.conv_tol = 1e-9; mf.max_cycle = 100
l_of_ao = np.concatenate([[m.bas_angular(b)] * ((2 * m.bas_angular(b) + 1) * m.bas_nctr(b)) for b in range(m.nbas)]); s = m.intor("int1e_ovlp")
def l_of_mo(c): return np.argmax([np.einsum("pi,pi->i", c, (s @ c) * (l_of_ao == l)[:, None]) for l in range(3)], axis=0)
def occupation(e=None, c=None):
    lm = l_of_mo(c); o = np.zeros(len(e))
    for l in range(3):
        idx = [i for i in np.argsort(e) if lm[i] == l]
        for k, q in enumerate(occ_l[l]): o[idx[k * (2 * l + 1):(k + 1) * (2 * l + 1)]] = q / (2 * l + 1)
    return o
mf.get_occ = occupation; mf.kernel(dm0=mf.get_init_guess(key="hcore"))
lm = l_of_mo(mf.mo_coeff); out = []
for l, n, name in ((0, 3, "3s"), (1, 2, "3p"), (0, 4, "4s"), (1, 3, "4p"), (2, 1, "3d")):
    e = np.sort(mf.mo_energy[lm == l])[(n - 1) * (2 * l + 1)] * HA; a = ref[f"{l},{n}"][1]; out.append(f"{name} {e:.3f} / {a:.3f} ({1000 * (a - e):+.0f} meV)")
print(el, f"[{conf}]", "converged" if mf.converged else "NOT converged", "PySCF X2C / CP2K DKH3:", "; ".join(out), flush=True)
