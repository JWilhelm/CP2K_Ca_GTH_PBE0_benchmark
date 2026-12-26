#!/usr/bin/env python3
"""ae_diffuse_hse.py (run in 0210_...): all-electron HSE06 gaps of CaS and CaSe with the diffuse functions of ae_diffuse.py -> ae_diffuse/<crystal>_DIFFUSE_HSE06"""
import os, re
here = os.getcwd()
for x in ("CaS", "CaSe"):
    t = open(f"ae/{x}_HSE06/run.inp").read(); t = re.sub(r"    BASIS_SET_FILE_NAME .*\n", f"    BASIS_SET_FILE_NAME {here}/ae_diffuse/BASIS\n", t, count=1).replace("BASIS_SET QZ-AE-RADII", "BASIS_SET QZ-DIFFUSE")
    t = re.sub(r"WFN_RESTART_FILE_NAME .*", f"WFN_RESTART_FILE_NAME ../{x}_DIFFUSE_PBE/run-RESTART.kp", t).replace("EPS_EIGVAL 1.0E-8", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-6"); assert "QZ-DIFFUSE" in t and "CHOLESKY" in t
    d = f"ae_diffuse/{x}_DIFFUSE_HSE06"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
