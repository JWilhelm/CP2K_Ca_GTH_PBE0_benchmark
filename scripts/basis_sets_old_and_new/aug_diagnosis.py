#!/usr/bin/env python3
"""aug_diagnosis.py (run in 0213_...): why are the gaps with aug-TZVP-MOLOPT-GTH tier 2 on Ca too large? PBE gaps with (a) the same set and GTH-PBE for Ca (potential it was made for), (b) its single Gaussians without contraction and the new potential. Writes gth/<crystal>/aug-TZVP_GTH-PBE/gap_PBE, gth/<crystal>/aug-TZVP-uncontracted_new/gap_PBE and list_aug_diagnosis."""
import os, re
l = open(os.environ["CP2K_DATA_DIR"] + "/BASIS_AUG_MOLOPT_GTH").read().split("\n"); i = next(k for k, x in enumerate(l) if "aug-TZVP-MOLOPT-GTH-q10-tier-2" in x.split() and x.split()[0] == "Ca"); i += 1; n = int(l[i]); p = i + 1; g = set()
for _ in range(n):
    h = list(map(int, l[p].split())); rows = [list(map(float, x.split())) for x in l[p + 1:p + 1 + h[3]]]; k = 1
    for L, c in zip(range(h[1], h[2] + 1), h[4:]): g |= {(L, r[0]) for r in rows if any(r[k:k + c])}; k += c
    p += 1 + h[3]
g = sorted(g, key=lambda x: (x[0], -x[1])); print(len(g), "single Gaussians", g)
open("BASIS_AUG_SINGLE", "w").write(f"Ca AUG-SINGLE\n {len(g)}\n" + "".join(f" {L + 1} {L} {L} 1 1\n  {a:.12f} 1.0\n" for L, a in g) + "\n"); todo = []
for x in ("CaO", "CaS", "CaSe", "CaF2"):
    t = open(f"gth/{x}/aug-TZVP_new/gap_PBE/run.inp").read()
    a = t.replace("POTENTIAL GTH-FINAL-PBE0-q10", "POTENTIAL GTH-PBE-q10")
    b = re.sub(r"(    BASIS_SET_FILE_NAME BASIS_AUG_MOLOPT_GTH\n)", r"\1    BASIS_SET_FILE_NAME " + os.getcwd() + "/BASIS_AUG_SINGLE\n", t, count=1).replace("BASIS_SET aug-TZVP-MOLOPT-GTH-q10-tier-2", "BASIS_SET AUG-SINGLE").replace("EPS_EIGVAL 1.0E-9", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-7")
    for name, u in (("aug-TZVP_GTH-PBE", a), ("aug-TZVP-uncontracted_new", b)): assert u != t; d = f"gth/{x}/{name}/gap_PBE"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(u); todo.append(d)
open("list_aug_diagnosis", "w").write("\n".join(todo) + "\n")
