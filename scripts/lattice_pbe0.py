#!/usr/bin/env python3
"""lattice_pbe0.py <all-electron|GTH> (run in 0210_...): inputs for the PBE0 lattice constants at the basis set limit (lattice_pbe0/), made from the inputs of the PBE scans:
all-electron ae_diffuse/eos_* (basis QZ-DIFFUSE), GTH limit/u_* (basis large, CUTOFF 1200; published, new, GTH-PBE for Ca, all other atoms GTH-PBE0). Each PBE0 run starts from the PBE run beside it (<folder>_start).
All volumes use the RI basis and the RI-RS grid of the run at 1.0 (RESTART_FILE_NAME), so that their energies lie on one curve; the run at 1.0 therefore comes first."""
import os, re, sys
S = ("0.97", "0.985", "1.0", "1.015", "1.03"); X = ("CaO", "CaS", "CaSe", "CaF2", "CaTiO3")
RI, RS = 5, 15   # RI functions and grid points per atomic orbital, pseudopotentials
RI_AE, RS_AE = 3, 10   # the same with all electrons
EPS_FILTER_AE = "1.0E-12"   # sets the quadrature grid of d_lP with all electrons; with the default 1.0E-8 the energies of CaTiO3 jump by up to 18 meV from volume to volume

def hybrid(t, ri, rs, separate, first):
    x = ("    &XC\n      &HF\n        FRACTION 0.25\n        &INTERACTION_POTENTIAL\n          POTENTIAL_TYPE COULOMB\n        &END INTERACTION_POTENTIAL\n        &RI_RS\n"
         + (f"          RESTART_FILE_NAME ../{first}/run-HF_RI_RS.restart\n" if first else "")
         + (f"          EPS_FILTER {EPS_FILTER_AE}\n          SEPARATE_CORE_VALENCE_BASIS {separate}\n" if separate else "          D_LP_COMPUTATION AUTO\n")
         + f"          &AUTO_RI\n            RI_AO_RATIO {ri}\n          &END AUTO_RI\n          &GRID_OPTIMIZATION\n            RS_AO_RATIO {rs}\n          &END GRID_OPTIMIZATION\n        &END RI_RS\n      &END HF\n"
         "      &XC_FUNCTIONAL\n        &PBE\n          SCALE_X 0.75\n          SCALE_C 1.0\n        &END PBE\n      &END XC_FUNCTIONAL\n    &END XC\n")
    t, n = re.subn(r"    &XC\n.*?    &END XC\n", x, t, flags=re.S); assert n == 1
    return t

def write(folder, pbe, ri, rs, separate):
    for d in (folder + "_start", folder): os.makedirs("lattice_pbe0/" + d, exist_ok=True)
    pbe = re.sub(r" *WFN_RESTART_FILE_NAME .*\n", "", pbe); pbe = re.sub(r"SCF_GUESS \w+", "SCF_GUESS ATOMIC", pbe)
    if "&RESTART ON" not in pbe:
        pbe = re.sub(r"( *)&END MIXING\n", r"\1&END MIXING\n\1&PRINT\n\1  &RESTART ON\n\1    BACKUP_COPIES 0\n\1  &END RESTART\n\1&END PRINT\n", pbe, count=1)
    assert "&RESTART ON" in pbe
    open(f"lattice_pbe0/{folder}_start/run.inp", "w").write(pbe)
    scan, s = folder.rsplit("_", 1)
    t = hybrid(pbe, ri, rs, separate, None if s == "1.0" else scan + "_1.0").replace("SCF_GUESS ATOMIC", "SCF_GUESS RESTART")
    t = re.sub(r"(    BASIS_SET_FILE_NAME .*\n)", rf"\1    WFN_RESTART_FILE_NAME ../{folder}_start/run-RESTART.kp\n", t, count=1); assert "SCF_GUESS RESTART" in t
    open(f"lattice_pbe0/{folder}/run.inp", "w").write(t)

for x in X:
    for s in S:
        if sys.argv[1] == "all-electron":
            pbe = open(f"ae_diffuse/eos_{x}_DIFFUSE_{s}/run.inp").read(); write(f"{x}_all-electron_{s}", pbe, RI_AE, RS_AE, 5)
            if x in ("CaO", "CaTiO3"): write(f"{x}_all-electron-RI5_{s}", pbe, 5, 15, 5)   # check of the auxiliary basis
        else:
            for p, q in (("published", "old"), ("final", "new"), ("GTH-PBE", "GTH-PBE")): write(f"{x}_{q}_{s}", open(f"limit/u_{x}_large_{p}_{s}/run.inp").read(), RI, RS, None)
