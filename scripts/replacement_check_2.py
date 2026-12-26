#!/usr/bin/env python3
"""replacement_check_2.py (run in 0210_...): as replacement_check.py, (a) rutile with the Ti fits that were made for the present basis sets, (b) CaS and CaF2 with the published and the new Ca potential -> limit/s_*"""
import os, re, sys
sys.path.insert(0, "atoms"); import gth_atom as g
here = os.getcwd(); Q = {"Ca": 10, "Ti": 12, "O": 6, "S": 6, "F": 7}; SETS = (("TZV2P", "TZV2P-MOLOPT-PBE0-GTH-q{}", "BASIS_MOLOPT_UZH"), ("aug-TZVP", "aug-TZVP-MOLOPT-GTH-q{}-tier-1", "BASIS_AUG_MOLOPT_GTH"))
FITS = ("tzv2p_20", "tzv2p_100", "both_100")
with open("POTENTIAL_TI_FITS", "w") as f:
    f.write(open("POTENTIAL_FINAL").read())
    for n in FITS: f.write(f"\nTi GTH-{n}\n" + "\n".join(g.gth_lines(g.read_gth(f"atoms/fits/Ti_q12_{n}.pot", "Ti", "GTH-PBE0-q12"))) + "\n")
def write(src, d, change=lambda t: t):
    t0 = open(src + "/run.inp").read()
    for b, name, file in SETS:
        t = re.sub(r"&KIND (\w+)\n(.*?)BASIS_SET \S+", lambda m: f"&KIND {m[1]}\n{m[2]}BASIS_SET {name.format(Q[m[1]])}", t0, flags=re.S)
        t = change(re.sub(r"(    BASIS_SET_FILE_NAME .*\n)+", f"    BASIS_SET_FILE_NAME {file}\n", t, count=1)); n = "limit/s_" + d.format(b); os.makedirs(n, exist_ok=True); open(n + "/run.inp", "w").write(t)
for s in ("0.97", "0.985", "1.0", "1.015", "1.03"):
    for n in FITS: write(f"gth_eos/TiO2_rutile_new_PBE_{s}", f"TiO2_rutile_{{}}_{n}_{s}", lambda t: re.sub(r"GTH-NEW-PBE0-q12", f"GTH-{n}", t).replace("POTENTIAL_TESTS", "POTENTIAL_TI_FITS"))
    for x in ("CaS", "CaF2"):
        for p in ("published", "final"): write(f"gth_eos/{x}_{p}_PBE_{s}", f"{x}_{{}}_{p}_{s}")
