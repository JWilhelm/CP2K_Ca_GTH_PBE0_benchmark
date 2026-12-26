#!/usr/bin/env python3
"""lattice_all.py <file>: PBE lattice constants (Angstrom scale factor a/a0 of the minimum) of every scan in the file (lines: folder, energy, number of unconverged SCF)"""
import sys
import numpy as np
e = {}
for l in open(sys.argv[1]):
    w = l.split(); assert len(w) == 3 and w[2] == "0", l
    a, k = w[0].rsplit("_", 1); e.setdefault(a, {})[float(k)] = float(w[1])
for a, d in sorted(e.items()):
    k = sorted(d); assert len(k) == 5 or a.startswith("Ca_"), a
    t = np.linspace(.94, 1.06, 120001); v = np.polyval(np.polyfit(np.array(k) ** -2., [d[q] for q in k], 3), t ** -2.); m = t[v.argmin()]; print(f"{a} {m:.6f}")
