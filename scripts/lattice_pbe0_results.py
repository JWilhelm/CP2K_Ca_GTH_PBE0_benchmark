#!/usr/bin/env python3
"""lattice_pbe0_results.py (run in 0210_...): PBE0 lattice constants from lattice_pbe0/ (minimum of a cubic polynomial in a^-2 through five volumes) and their errors against all-electron -> lattice_pbe0_results.csv.
Also printed: largest distance of a point from the polynomial (meV), and the energy difference between the two volumes of the CaTiO3 test"""
import csv, glob, os, re
import numpy as np
A0 = {"CaO": 4.803, "CaS": 5.695, "CaSe": 5.916, "CaF2": 5.463, "CaTiO3": 3.840}; HA = 27211.386
E = {}
for f in glob.glob("lattice_pbe0/*/run.out"):
    d = f.split("/")[1]
    if d.endswith("_start") or d.startswith("gap_"): continue   # PBE start runs and band gaps
    t = open(f, errors="replace").read()
    if "PROGRAM ENDED" not in t: continue
    assert "SCF run NOT converged" not in t, d
    n, s = d.rsplit("_", 1); E.setdefault(n, {})[float(s)] = float(re.findall(r"ENERGY\| Total FORCE_EVAL.*?(-\d+\.\d+)", t)[-1])
a = {}
for n, d in sorted(E.items()):
    if n.startswith("test_"):
        if len(d) == 2: print(f"{n}: E(0.985) - E(1.0) = {HA * (d[.985] - d[1.0]):.1f} meV")
    elif len(d) == 5:
        k = np.array(sorted(d)); e = HA * (np.array([d[q] for q in sorted(d)]) - d[1.0]); c = np.polyfit(k ** -2, e, 3)
        t = np.linspace(.96, 1.04, 80001); x, p = n.split("_"); a[x, p] = A0[x] * t[np.polyval(c, t ** -2).argmin()]
        print(f"{n}: a = {a[x, p]:.4f} A, largest distance from the polynomial {abs(np.polyval(c, k ** -2) - e).max():.2f} meV")
R = [["crystal", "functional", "quantity", "Ca potential", "value", "all-electron", "error", "folder"]]
for x in A0:
    for p in ("old", "GTH-PBE", "new"):
        if (x, p) in a and (x, "all-electron") in a: v, r = a[x, p], a[x, "all-electron"]; R.append([x, "PBE0", "lattice constant (A)", {"old": "published"}.get(p, p), f"{v:.4f}", f"{r:.4f}", f"{1000 * (v - r):+.1f} mA ({100 * (v / r - 1):+.2f} %)", f"lattice_pbe0/{x}_{p}"])
csv.writer(open("lattice_pbe0_results.csv", "w")).writerows(R)
for r in R[1:]: print(*r)
