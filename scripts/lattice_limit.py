#!/usr/bin/env python3
"""lattice_limit.py (run in 0210_...): PBE lattice constants at the basis set limit (basis large, CUTOFF 1200), published and new Ca potential, Ti as in CP2K (limit/u_*); all-electron CaS and CaO with the diffuse functions (ae_diffuse/eos_*)"""
import os, re
here = os.getcwd()
for s in ("0.97", "0.985", "1.0", "1.015", "1.03"):
    for x in ("CaO", "CaS", "CaF2", "CaTiO3"):
        for p in ("published", "final"):
            t = open(f"gth_eos/{x}_{p}_PBE_{s}/run.inp").read(); t = re.sub(r"BASIS_SET PRIMITIVES", "BASIS_SET large", t); t = re.sub(r"(    BASIS_SET_FILE_NAME .*\n)+", f"    BASIS_SET_FILE_NAME {here}/BASIS_LIMIT\n", t, count=1)
            t = t.replace("GTH-FINAL-PBE0-q12", "GTH-PBE0-q12").replace("EPS_EIGVAL 1.0E-9", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-7"); t = re.sub(r" CUTOFF 800", " CUTOFF 1200", t); assert "large" in t and "CHOLESKY" in t
            d = f"limit/u_{x}_large_{p}_{s}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
    for x in ("CaO", "CaS"):
        t = open(f"ae_eos/{x}_PBE_{s}/run.inp").read(); t = re.sub(r"    BASIS_SET_FILE_NAME .*\n", f"    BASIS_SET_FILE_NAME {here}/ae_diffuse/BASIS\n", t, count=1).replace("BASIS_SET QZ-AE-RADII", "BASIS_SET QZ-DIFFUSE").replace("EPS_EIGVAL 1.0E-8", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-6"); assert "QZ-DIFFUSE" in t and "CHOLESKY" in t
        d = f"ae_diffuse/eos_{x}_DIFFUSE_{s}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
