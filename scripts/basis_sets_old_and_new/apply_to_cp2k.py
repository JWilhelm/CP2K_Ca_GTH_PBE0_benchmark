#!/usr/bin/env python3
"""apply_to_cp2k.py <CP2K tree>: replaces exponents and coefficients of TZVP-MOLOPT-PBE0-GTH-q10 of Ca in data/BASIS_MOLOPT_UZH_2026.2 by the set optimised on molecules (BASIS_OPT), in the number format of the file; names stay. DZVP and TZV2P stay as they are: their optimised sets give worse lattice constants."""
import re, sys
P = sys.argv[1] + "/data/BASIS_MOLOPT_UZH_2026.2"; lines = open(P).read().split("\n"); new = open("BASIS_OPT").read().split("\n")
for z in ("TZVP",):
    i = next(k for k, l in enumerate(lines) if l.startswith(f"Ca {z}-MOLOPT-PBE0-GTH-q10 ")); j = next(k for k, l in enumerate(new) if l.split() == ["Ca", f"OPT-{z}-MOLOPT-PBE0-GTH-q10"])
    assert lines[i + 2].split() == new[j + 2].split() and lines[i + 1].split() == ["1"]; n = int(lines[i + 2].split()[3])
    for k in range(3, 3 + n):
        x = iter(new[j + k].split()); assert len(lines[i + k].split()) == len(new[j + k].split()); lines[i + k] = re.sub(r" *\S+", lambda m: next(x).rjust(len(m[0])), lines[i + k].rstrip())
k = next(k for k, l in enumerate(lines) if "also has its names without -qX" in l)
lines[k + 1:k + 1] = ["# 26.12.2026 : replaced TZVP-MOLOPT-PBE0-GTH-q10 (TZVP-MOLOPT-HYB-GTH-q10) of Ca, exponents and coefficients optimized", "#              for the new potential GTH-PBE0-q10 of the same date"]
open(P, "w").write("\n".join(lines))
