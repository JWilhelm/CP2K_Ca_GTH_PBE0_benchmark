#!/usr/bin/env python3
"""basis_set_limit.py (run in 0210_...): band gaps of the nine crystals at the basis set limit, folders limit/<crystal>_<basis>_<potential>_<functional>.
Bases of single Gaussians, all larger than PRIMITIVES of crystals.py (exponents: smallest one, ratio, number):
large: s and p with ratio 1.6, d with ratio 1.7, four f, one g; huge: s and p with ratio 1.45, d with ratio 1.5, six f, three g, larger largest exponents. CUTOFF 1200.
The overlap matrix is nearly singular: CHOLESKY OFF with EPS_EIGVAL 1E-7 leaves out the combinations with a smaller overlap eigenvalue, the same ones for all potentials."""
import os, re
import crystals as c
here = os.getcwd(); LOW = {"Ca": (.111, .111, .12, .25), "Ti": (.13, .13, .11, .25), "O": (.18, .15, .25, .6), "S": (.10, .10, .17, .3), "Se": (.10, .10, .17, .3), "F": (.18, .16, .3, .7), "Mg": (.12, .12, .18, .35)}
HIGH = {"Ca": (9., 9., 9.), "Ti": (13., 13., 16.), "O": (18., 11., 3.5), "S": (7.5, 7.5, 2.5), "Se": (7.5, 7.5, 2.5), "F": (20., 12., 5.), "Mg": (16., 16., 4.)}
def basis(size):
    r, rd, nf, rf, ng, up = {"large": (1.6, 1.7, 4, 1.9, 1, 1.0), "huge": (1.45, 1.5, 6, 1.6, 3, 1.6)}[size]; t = ""
    for e in LOW:
        lo, hi = LOW[e], HIGH[e]; f = [lo[3] * rf ** i for i in range(nf)]; mid = lo[3] * 2.2
        sets = [c.even(lo[0], r, hi[0] * up), c.even(lo[1], r, hi[1] * up), c.even(lo[2], rd, hi[2] * up), f, [mid * 2.0 ** (i - (ng - 1) / 2) for i in range(ng)]]
        t += f"{e} {size}\n {sum(map(len, sets))}\n" + "".join(f" {l + 1} {l} {l} 1 1\n  {x:16.10f} 1.0\n" for l, s in enumerate(sets) for x in s) + "\n"
        print(size, e, [len(s) for s in sets], "functions", sum(len(s) * (2 * l + 1) for l, s in enumerate(sets)))
    return t
open("BASIS_LIMIT", "w").write(basis("large") + basis("huge"))
for x in ("CaO", "CaS", "CaSe", "CaF2", "CaTiO3", "TiO2_rutile", "TiO2_anatase", "MgTiO3", "TiS2"):
    for p in ("published", "GTH-PBE", "final"):
        for size in ("large", "huge"):
            for f in ("PBE", "PBE0"):
                t = open(f"gth/{x}_aug-TZVP_{p}_{f}/run.inp").read(); n = f"limit/{x}_{size}_{p}_{f}"; os.makedirs(n, exist_ok=True)
                t = re.sub(r"BASIS_SET (aug-TZVP\S+)", f"BASIS_SET {size}", t); t = re.sub(r"(    BASIS_SET_FILE_NAME .*\n)+", f"    BASIS_SET_FILE_NAME {here}/BASIS_LIMIT\n", t, count=1)
                t = re.sub(r" CUTOFF 800", " CUTOFF 1200", t).replace("EPS_EIGVAL 1.0E-9", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-7"); t = re.sub(r"WFN_RESTART_FILE_NAME .*", f"WFN_RESTART_FILE_NAME ../{x}_{size}_{p}_PBE/run-RESTART.kp", t); open(n + "/run.inp", "w").write(t)
