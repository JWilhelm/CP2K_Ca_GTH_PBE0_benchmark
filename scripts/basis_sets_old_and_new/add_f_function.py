#!/usr/bin/env python3
"""add_f_function.py: appends OPTF-TZV2P-MOLOPT-PBE0-GTH-q10 to BASIS_OPT: s, p, d of the optimised set and the f function optimised on the molecules (basis_opt/Ca_q10_f/BASIS_OPTIMISED)."""
import shutil
import numpy as np
import recontract as r
def get(t, name): i = next(k for k, x in enumerate(t) if x.upper().split() == ["CA", name]); h = list(map(int, t[i + 2].split())); return h, np.array([[float(x) for x in l.split()] for l in t[i + 3:i + 3 + h[3]]])
h, d = get(open("basis_opt/Ca_q10_f/BASIS_OPTIMISED").read().split("\n"), "TZV2P-NEW-Q10"); a = d[:, 0]; k = 1; c = []
for l, n in zip(range(h[1], h[2] + 1), h[4:]): o = d[:, k:k + n]; c.append(o / np.sqrt(np.einsum("ik,ij,jk->k", o, r.overlap(a, l), o))); k += n
c = np.hstack(c); shutil.copy("BASIS_OPT_oldstart", "BASIS_OPT"); _, old = get(open("BASIS_OPT").read().split("\n"), "OPT-TZV2P-MOLOPT-PBE0-GTH-Q10")
print("largest change of s, p, d:", abs(c[:, :9] - old[:, 1:]).max(), "of the exponents:", abs(a - old[:, 0]).max(), "f:", c[:, 9]); assert abs(c[:, :9] - old[:, 1:]).max() < 1e-8
open("BASIS_OPT", "a").write("\n".join(["Ca OPTF-TZV2P-MOLOPT-PBE0-GTH-q10", " 1", " 2 0 3 6 4 3 2 1"] + [f"{x:24.14f}" + "".join(f"{v:25.14E}" for v in list(o[1:]) + [f]) for x, o, f in zip(a, old, c[:, 9])]) + "\n\n")
