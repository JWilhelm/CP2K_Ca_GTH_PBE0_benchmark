#!/usr/bin/env python3
"""lattice_cutoff.py (run in 0210_...): (a) CaSe lattice constant at the basis set limit (limit/u_CaSe_*) and all-electron (ae_diffuse/eos_CaSe_*), made from the CaS inputs; (b) CaO with TZV2P-MOLOPT-PBE0-GTH and CUTOFF 300 to 1200, published and new Ca potential (limit/w_*)"""
import os, re
a = 5.916 / 2; S = ("0.97", "0.985", "1.0", "1.015", "1.03")
def put(d, t): os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
def case(t, s):
    c = f"{a * float(s):.8f}"; t = re.sub(r"\n      (A|B|C) +(\S+) +(\S+) +(\S+)", lambda m: "\n      " + m[1] + "".join(" 0.00000000" if float(m[k]) == 0 else f" {c}" for k in (2, 3, 4)), t)
    t, n = re.subn(r"\n( +)Se +\S+ +\S+ +\S+", rf"\n\1Se {c} {c} {c}", t); assert n == 1; return t
for s in S:
    for p in ("published", "final", "GTH-PBE"):
        t = open(f"limit/u_CaS_large_{p}_{s}/run.inp").read(); g = open("limit/CaSe_large_final_PBE/run.inp").read()
        t = re.sub(r"&KIND S\n.*?&END KIND", re.search(r"&KIND Se\n.*?&END KIND", g, re.S)[0], t, flags=re.S); t = re.sub(r"\n( +)S ", r"\n\1Se ", t); put(f"limit/u_CaSe_large_{p}_{s}", case(t, s))
    t = open(f"ae_diffuse/eos_CaS_DIFFUSE_{s}/run.inp").read(); g = open("ae_diffuse/CaSe_DIFFUSE_PBE/run.inp").read()
    t = re.sub(r"&KIND S\n.*?&END KIND", re.search(r"&KIND Se\n.*?&END KIND", g, re.S)[0], t, flags=re.S); t = re.sub(r"\n( +)S ", r"\n\1Se ", t); put(f"ae_diffuse/eos_CaSe_DIFFUSE_{s}", case(t, s))
for p in ("published", "final"):
    for c in (300, 400, 600, 1200):
        for s in S: put(f"limit/w_CaO_{p}_cutoff{c}_{s}", re.sub(r" CUTOFF \d+", f" CUTOFF {c}", open(f"limit/r_CaO_TZV2P_{p}_{s}/run.inp").read()))
