#!/usr/bin/env python3
"""ae_diffuse.py (run in 0210_...): is the all-electron basis QZ-AE-RADII converged? PBE and PBE0 runs of ae/ repeated with more diffuse (step 1) and also more d, f, g functions (step 2) -> ae_diffuse/<crystal>_<step>_<functional>"""
import os, re
from caf2_entry import entry
here = os.getcwd(); ae = "/scratch/.../BASIS_QZ_AE_FINAL"
E1 = {"Ca": [(0, .05), (1, .05), (2, .08)], "O": [(0, .08), (1, .07), (2, .2)], "S": [(0, .05), (1, .05), (2, .1)], "Se": [(0, .05), (1, .05), (2, .1)]}
E2 = {"Ca": [(3, .12), (4, .5)], "O": [(3, .3), (4, 1.0)], "S": [(3, .15), (4, .5)], "Se": [(3, .15), (4, .5)]}
sh = lambda x: "".join(f" 1 {l} {l} 1 1\n  {a:.6f} 1.0\n" for l, a in x)
os.makedirs("ae_diffuse", exist_ok=True)
with open("ae_diffuse/BASIS", "w") as f:
    for e in E1:
        n, l = entry(ae, e, "QZ-AE-RADII")
        for s, x in (("DIFFUSE", E1[e]), ("DIFFUSE-FG", E1[e] + E2[e])): f.write(f"{e} QZ-{s}\n {n + len(x)}\n" + "\n".join(l) + "\n" + sh(x) + "\n")
for x in ("CaO", "CaS", "CaSe"):
    for s in ("DIFFUSE", "DIFFUSE-FG"):
        for fu in ("PBE", "PBE0"):
            t = open(f"ae/{x}_{fu}/run.inp").read(); t = re.sub(r"    BASIS_SET_FILE_NAME .*\n", f"    BASIS_SET_FILE_NAME {here}/ae_diffuse/BASIS\n", t, count=1).replace("BASIS_SET QZ-AE-RADII", f"BASIS_SET QZ-{s}")
            t = re.sub(r"WFN_RESTART_FILE_NAME .*", f"WFN_RESTART_FILE_NAME ../{x}_{s}_PBE/run-RESTART.kp", t).replace("EPS_EIGVAL 1.0E-8", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-6")
            d = f"ae_diffuse/{x}_{s}_{fu}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
