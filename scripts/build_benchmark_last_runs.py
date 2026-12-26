#!/usr/bin/env python3
"""build_benchmark_last_runs.py <unpacked runs>: adds the band gaps with GTH-PBE for Ca and the all-electron HSE06 gaps of CaS and CaSe with diffuse functions to benchmark_repository/"""
import csv, glob, gzip, os, re, shutil, sys
src = open("build_benchmark.py").read(); exec(src[src.index("def neutral"):src.index("def rename")])
X = sys.argv[1]; B = "benchmark_repository"
for g in sorted(os.listdir(f"{X}/limit")):
    x, f = re.match(r"(\w+?)_large_GTH-PBE-Ca_(PBE0?)$", g).groups(); put(f"{X}/limit/{g}", f"{B}/crystals/basis_set_limit/band_gaps/{x}_large_GTH-PBE_{f}")
for g in os.listdir(f"{X}/ae_diffuse"): put(f"{X}/ae_diffuse/{g}", f"{B}/crystals/basis_set_limit/all-electron/{g}")
p = f"{B}/table_basis_set_limit.csv"; T = list(csv.reader(open(p)))
for r in csv.reader(open("limit_results.csv")):
    if r[2] != "band gap (eV)" or r[3] != "GTH-PBE" or any(t[:4] == r[:4] and t[7] == "large" for t in T): continue
    i = next(k for k, t in enumerate(T) if t[:4] == r[:3] + ["GTH-PBE0"] and t[7] == "large"); T.insert(i + 1, r[:7] + ["large"]); print("added", *r[:7])
csv.writer(open(p, "w")).writerows(T)
old, new = {"CaS": 3.48817, "CaSe": 3.05920}, {"CaS": 3.44874, "CaSe": 2.99687}
p = f"{B}/table_all_test_cases.csv"; T = list(csv.reader(open(p)))
for r in T:
    if r[0] == "crystal: band gap" and r[1] in old and r[2] == "HSE06" and r[6] == f"{old[r[1]]:.3f} eV":
        e = r[7]; r[6] = f"{new[r[1]]:.3f} eV"; r[7] = f"{float(e) + 1000 * (old[r[1]] - new[r[1]]):+.0f}"; print(*r[1:5], e, "->", r[7])
csv.writer(open(p, "w")).writerows(T)
p = f"{B}/README.md"; t = open(p).read()
for a, b in (("Its PBE0 band gaps of CaS and CaSe are closer to the all-electron values than those of the new pseudopotential.", "Its PBE0 band gaps of CaS and CaSe are closer to the all-electron values than those of the new pseudopotential; for CaO, CaF₂ and CaTiO₃ the two pseudopotentials differ by at most 17 meV."),
             (" The PBE and PBE0 values in the tables are the corrected ones. The HSE06 values of CaS and CaSe in `table_all_test_cases.csv` still refer to the first all-electron calculations.", " The values in the tables (PBE, HSE06, PBE0) are the corrected ones.")):
    assert t.count(a) == 1, a[:50]; t = t.replace(a, b)
open(p, "w").write(t)
