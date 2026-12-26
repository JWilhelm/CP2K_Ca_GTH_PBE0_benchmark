#!/usr/bin/env python3
"""gap_check_eps_filter.py (run in 0210_...): all-electron PBE0 band gaps of the figure again with EPS_FILTER 1.0E-12 (finer quadrature grid of d_lP), lattice_pbe0/gap_<crystal>, each with its PBE run (gap_<crystal>_start)"""
import os, re
for x, p, h in (("CaO", "ae/CaO_PBE", "ae/CaO_PBE0"), ("CaS", "ae_diffuse/CaS_DIFFUSE_PBE", "ae_diffuse/CaS_DIFFUSE_PBE0"), ("CaSe", "ae_diffuse/CaSe_DIFFUSE_PBE", "ae_diffuse/CaSe_DIFFUSE_PBE0"), ("CaF2", "caf2_basis/ae_diffuse", "ae/CaF2_diffuse_PBE0")):
    s = re.sub(r" *WFN_RESTART_FILE_NAME .*\n", "", open(p + "/run.inp").read()); s = re.sub(r"SCF_GUESS \w+", "SCF_GUESS ATOMIC", s); assert "&RESTART ON" in s and "&HF" not in s
    t, n = re.subn(r"WFN_RESTART_FILE_NAME .*", f"WFN_RESTART_FILE_NAME ../gap_{x}_start/run-RESTART.kp", open(h + "/run.inp").read()); t, m = re.subn(r"( *)SEPARATE_CORE_VALENCE_BASIS", r"\1EPS_FILTER 1.0E-12\n\1SEPARATE_CORE_VALENCE_BASIS", t); assert n == m == 1
    for d, q in ((f"gap_{x}_start", s), (f"gap_{x}", t)): os.makedirs("lattice_pbe0/" + d, exist_ok=True); open(f"lattice_pbe0/{d}/run.inp", "w").write(q)
