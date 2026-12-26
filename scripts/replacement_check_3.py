#!/usr/bin/env python3
"""replacement_check_3.py (run in 0210_...): CaSe lattice constants with the basis sets of CP2K, published and new Ca potential (limit/s_CaSe_*), from the CaSe inputs of lattice_cutoff.py"""
import os, re
SETS = (("TZV2P", "TZV2P-MOLOPT-PBE0-GTH-q{}", "BASIS_MOLOPT_UZH"), ("aug-TZVP", "aug-TZVP-MOLOPT-GTH-q{}-tier-1", "BASIS_AUG_MOLOPT_GTH")); Q = {"Ca": 10, "Se": 6}
for s in ("0.97", "0.985", "1.0", "1.015", "1.03"):
    for p in ("published", "final"):
        for b, name, file in SETS:
            t = re.sub(r"&KIND (\w+)\n(.*?)BASIS_SET \S+", lambda m: f"&KIND {m[1]}\n{m[2]}BASIS_SET {name.format(Q[m[1]])}", open(f"limit/u_CaSe_large_{p}_{s}/run.inp").read(), flags=re.S)
            t = re.sub(r"(    BASIS_SET_FILE_NAME .*\n)+", f"    BASIS_SET_FILE_NAME {file}\n", t, count=1).replace("CUTOFF 1200", "CUTOFF 800"); d = f"limit/s_CaSe_{b}_{p}_{s}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
