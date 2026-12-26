#!/usr/bin/env python3
"""ca_only.py (run in 0210_...): CaTiO3 with the new Ca potential and the Ti potential that is in CP2K (GTH-PBE0-q12): gaps at the basis set limit (limit/CaTiO3_large_new-Ca_*), PBE lattice constants with single Gaussians and with the basis sets of CP2K (limit/t_*)"""
import os, re
swap = lambda t: t.replace("GTH-FINAL-PBE0-q12", "GTH-PBE0-q12")
for f in ("PBE", "PBE0"):
    t = swap(open(f"limit/CaTiO3_large_final_{f}/run.inp").read()).replace("CaTiO3_large_final_PBE/", "CaTiO3_large_new-Ca_PBE/"); d = f"limit/CaTiO3_large_new-Ca_{f}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(t)
for s in ("0.97", "0.985", "1.0", "1.015", "1.03"):
    for b, src in (("TZV2P", f"limit/r_CaTiO3_TZV2P_final_{s}"), ("aug-TZVP", f"limit/r_CaTiO3_aug-TZVP_final_{s}"), ("primitives", f"gth_eos/CaTiO3_final_PBE_{s}")):
        t = open(src + "/run.inp").read(); assert "GTH-FINAL-PBE0-q12" in t, src; d = f"limit/t_CaTiO3_{b}_new-Ca_{s}"; os.makedirs(d, exist_ok=True); open(d + "/run.inp", "w").write(swap(t))
