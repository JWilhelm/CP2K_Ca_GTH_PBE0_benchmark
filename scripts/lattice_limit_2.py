#!/usr/bin/env python3
"""lattice_limit_2.py (run in 0210_...): (a) all-electron PBE lattice constants of CaF2 and CaTiO3 with diffuse functions (ae_diffuse/eos_*), (b) lattice constants and PBE0 gaps at the basis set limit with GTH-PBE for Ca, Ti as in CP2K (limit/u_*_GTH-PBE_*, limit/*_large_GTH-PBE-Ca_PBE0)"""
import os, re
from caf2_entry import entry
here = os.getcwd(); ae = "/scratch/.../BASIS_QZ_AE_FINAL"
E = {"Ca": [(0, .05), (1, .05), (2, .08)], "O": [(0, .08), (1, .07), (2, .2)], "F": [(0, .08), (1, .07), (2, .2)], "Ti": [(0, .05), (1, .05), (2, .08)]}
with open("ae_diffuse/BASIS_2", "w") as f:
    for e, x in E.items(): n, l = entry(ae, e, "QZ-AE-RADII"); f.write(f"{e} QZ-DIFFUSE\n {n + len(x)}\n" + "\n".join(l) + "\n" + "".join(f" 1 {k} {k} 1 1\n  {a:.6f} 1.0\n" for k, a in x) + "\n")
S = ("0.97", "0.985", "1.0", "1.015", "1.03")
def put(d, t): os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
for s in S:
    for x in ("CaF2", "CaTiO3"):
        t = open(f"ae_eos/{x}_PBE_{s}/run.inp").read(); t = re.sub(r"    BASIS_SET_FILE_NAME .*\n", f"    BASIS_SET_FILE_NAME {here}/ae_diffuse/BASIS_2\n", t, count=1).replace("BASIS_SET QZ-AE-RADII", "BASIS_SET QZ-DIFFUSE").replace("EPS_EIGVAL 1.0E-8", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-6"); assert "QZ-DIFFUSE" in t and "CHOLESKY" in t
        put(f"ae_diffuse/eos_{x}_DIFFUSE_{s}", t)
    for x in ("CaO", "CaS", "CaF2", "CaTiO3"):
        t = open(f"limit/u_{x}_large_final_{s}/run.inp").read(); assert "GTH-FINAL-PBE0-q10" in t; put(f"limit/u_{x}_large_GTH-PBE_{s}", t.replace("GTH-FINAL-PBE0-q10", "GTH-PBE-q10"))
for x, src in (("CaO", "CaO_large_final"), ("CaF2", "CaF2_large_final"), ("CaTiO3", "CaTiO3_large_new-Ca")):
    for f in ("PBE", "PBE0"):
        t = open(f"limit/{src}_{f}/run.inp").read(); assert "GTH-FINAL-PBE0-q10" in t; put(f"limit/{x}_large_GTH-PBE-Ca_{f}", t.replace("GTH-FINAL-PBE0-q10", "GTH-PBE-q10").replace(src + "_PBE/", f"{x}_large_GTH-PBE-Ca_PBE/"))
