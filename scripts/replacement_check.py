#!/usr/bin/env python3
"""replacement_check.py (run in 0210_...): PBE gaps and lattice constants with the basis sets that are in CP2K (TZV2P-MOLOPT-PBE0-GTH of BASIS_MOLOPT_UZH, aug-TZVP-MOLOPT-GTH tier 1) and the published or the new potential;
folders limit/r_<crystal>_<basis>_<potential>_<scale>. Geometries of gth_eos (primitives), basis set replaced."""
import os, re
here = os.getcwd()
for x in ("CaO", "TiO2_rutile", "CaTiO3"):
    for s in ("0.97", "0.985", "1.0", "1.015", "1.03"):
        for p in ("published", "final"):
            src = f"gth_eos/{x}_{p}_PBE_{s}"
            if not os.path.exists(src): src = f"gth_eos/{x}_new_PBE_{s}"
            t0 = open(src + "/run.inp").read(); q = {"Ca": 10, "Ti": 12, "O": 6}
            for b, name, file in (("TZV2P", "TZV2P-MOLOPT-PBE0-GTH-q{}", "BASIS_MOLOPT_UZH"), ("aug-TZVP", "aug-TZVP-MOLOPT-GTH-q{}-tier-1", "BASIS_AUG_MOLOPT_GTH")):
                t = re.sub(r"&KIND (\w+)\n(.*?)BASIS_SET \S+", lambda m: f"&KIND {m[1]}\n{m[2]}BASIS_SET {name.format(q[m[1]])}", t0, flags=re.S)
                t = re.sub(r"(    BASIS_SET_FILE_NAME .*\n)+", f"    BASIS_SET_FILE_NAME {file}\n", t, count=1); assert "PRIMITIVES" not in t
                d = f"limit/r_{x}_{b}_{p}_{s}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
