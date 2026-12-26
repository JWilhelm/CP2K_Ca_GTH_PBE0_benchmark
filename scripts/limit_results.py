#!/usr/bin/env python3
"""limit_results.py (run in 0210_...): all results at the basis set limit (basis large, CUTOFF 1200) against the all-electron values with diffuse functions -> limit_results.csv (system, functional, quantity, potential, value, all-electron, error)"""
import csv, os, subprocess
from limit_gaps_fn import gap
lat = dict((w[0], float(w[1])) for w in (l.split() for l in open("lattice_all.txt")))
AE = {"CaO": ("ae/CaO_{}", "ae_diffuse/CaO_DIFFUSE_{}"), "CaS": ("ae_diffuse/CaS_DIFFUSE_{}",), "CaSe": ("ae_diffuse/CaSe_DIFFUSE_{}",), "CaF2": ("ae/CaF2_diffuse_{}", "caf2_basis/ae_diffuse"), "CaTiO3": ("ae/CaTiO3_{}",)}
G = {"published": ("{x}_large_published_{f}",), "GTH-PBE": ("{x}_large_GTH-PBE-Ca_{f}", "{x}_large_GTH-PBE_{f}"), "new": ("{x}_large_new-Ca_{f}", "{x}_large_final_{f}")}; A0 = {"CaO": 4.803, "CaS": 5.695, "CaSe": 5.916, "CaF2": 5.463, "CaTiO3": 3.840}
done = lambda d: os.path.exists(d + "/run.out") and "PROGRAM ENDED" in open(d + "/run.out", errors="replace").read()
rows = []
for x in AE:
    for f in ("PBE", "PBE0"):
        ref = next((gap(d.format(f)) for d in AE[x][::(-1 if f == "PBE" else 1)] if done(d.format(f))), None)
        for p, L in G.items():
            d = next((q for q in ("limit/" + n.format(x=x, f=f) for n in L) if done(q)), None)
            if d and ref: v = gap(d); rows.append([x, f, "band gap (eV)", p, f"{v:.3f}", f"{ref:.3f}", f"{1000 * (v - ref):+.0f} meV", d])
    ref = f"eos_{x}_DIFFUSE" if f"eos_{x}_DIFFUSE" in lat else f"{x}_PBE"
    if x in A0:
        for p, n in (("published", "published"), ("GTH-PBE", "GTH-PBE"), ("new", "final")):
            k = f"u_{x}_large_{n}"
            if k in lat: rows.append([x, "PBE", "lattice constant (A)", p, f"{A0[x] * lat[k]:.4f}", f"{A0[x] * lat[ref]:.4f}", f"{1000 * A0[x] * (lat[k] - lat[ref]):+.1f} mA ({100 * (lat[k] / lat[ref] - 1):+.2f} %)", k])
rows += list(csv.reader(open("lattice_pbe0_results.csv")))[1:]   # PBE0 lattice constants, lattice_pbe0_results.py
csv.writer(open("limit_results.csv", "w")).writerows([["crystal", "functional", "quantity", "Ca potential", "value", "all-electron", "error", "folder"]] + rows)
for r in rows: print(*r)
print("CaO with TZV2P-MOLOPT-PBE0-GTH, change of the lattice constant against CUTOFF 1200 Ry in mA:")
for p in ("published", "final"): print(p, {c: round(4803 * (lat[f"w_CaO_{p}_cutoff{c}"] - lat[f"w_CaO_{p}_cutoff1200"]), 2) for c in (300, 400, 600)}, "error at 1200:", round(4803 * (lat[f"w_CaO_{p}_cutoff1200"] - lat["eos_CaO_DIFFUSE"]), 1))
