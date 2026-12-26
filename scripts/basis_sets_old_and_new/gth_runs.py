#!/usr/bin/env python3
"""gth_runs.py <list file> <crystal>:<basis>:<Ca potential>[:gap|:lattice|:all] ... (run in 0213_...): GTH runs gth/<crystal>/<basis>_<potential>/, one chain per line of <list file>.
gap: gap_PBE, gap_PBE0 (meshes of crystals.py); lattice: PBE0 energies at five lattice constants (meshes of the all-electron curves of the Ca session), <scale>_start = PBE energy.
The run at 1.0 makes RI basis and RI-RS grid, the others read them. Basis: DZVP, TZVP, TZV2P (= -MOLOPT-PBE0-GTH), ccGRB-D/T/Q, aug-TZVP (aug-TZVP-MOLOPT-GTH, tier 2, for band gaps), large (single Gaussians, limit); "new-" in front: Ca contraction from the atom (BASIS_NEW); "opt-": Ca set optimised on molecules (BASIS_OPT); "optf-": the same with one f function; "exponents-"/"limit-" in front: Ca with the single exponents of TZV2P / with the basis set limit, other atoms as named.
Ca potential: old (GTH-PBE0-q10 of CP2K), new (cp2k/cp2k#7433). Ti: potential and basis sets of cp2k/cp2k#7467 in every run. All other atoms GTH-PBE0 of CP2K."""
import os, re, sys
import crystals as c
MESH = {"CaO": (4, 4, 4), "CaS": (4, 4, 4), "CaSe": (4, 4, 4), "CaF2": (4, 4, 4), "CaTiO3": (3, 3, 3)}; SCALES = (1.0, 0.985, 1.015, 0.97, 1.03)
here = os.getcwd(); O = c.P0 + "/0210_ca_ti_pbe0_pseudopotentials"; T = c.P0 + "/0211_ti_pbe0_potential_and_basis"; Q = c.ELECTRONS
POTENTIAL = {"old": "GTH-PBE0-q10", "new": "GTH-FINAL-PBE0-q10"}
def family(b): return ("BASIS_ccGRB_UZH", b + "-q{}") if "ccGRB" in b else ("BASIS_AUG_MOLOPT_GTH", "aug-TZVP-MOLOPT-GTH-q{}-tier-2") if b == "aug-TZVP" else ("BASIS_MOLOPT_UZH", b + "-MOLOPT-PBE0-GTH-q{}")
def write(d, x, functional, basis, p, **kw):
    c.make(d, x, functional, "gth", {"Ca": (0, POTENTIAL[p]), "Ti": (0, "GTH-aug_10")}, **kw); t = open(d + "/run.inp").read(); b = basis.replace("new-", "").replace("exponents-", "").replace("limit-", "").replace("optf-", "").replace("opt-", "")
    def kind(m):
        e = m[1]; name = "large" if b == "large" or (e == "Ca" and basis.startswith("limit-")) else "EXPONENTS-TZV2P-q10" if e == "Ca" and basis.startswith("exponents-") else ("OPTF-" if e == "Ca" and basis.startswith("optf-") else "OPT-" if e == "Ca" and basis.startswith("opt-") else "" if b == "aug-TZVP" else "NEW-" if e == "Ti" or (e == "Ca" and basis != b) else "") + family(b)[1].format(Q[e])
        return f"&KIND {e}\n      ELEMENT {e}\n      BASIS_SET {name}\n"
    t = re.sub(r"&KIND (\w+)\n      ELEMENT \w+\n      BASIS_SET \S+\n", kind, t)
    files = [O + "/BASIS_LIMIT"] if b == "large" else [family(b)[0]] + {"n": [here + "/BASIS_NEW"], "e": [here + "/BASIS_EXPONENTS"], "l": [O + "/BASIS_LIMIT"], "o": [here + "/BASIS_OPT"]}.get(basis[0] if basis != b else "", []) + ([T + "/BASIS_NEW"] if x == "CaTiO3" else [])
    t = re.sub(r"(    BASIS_SET_FILE_NAME .*\n)+", "".join(f"    BASIS_SET_FILE_NAME {f}\n" for f in files), t, count=1)
    t = re.sub(r"    POTENTIAL_FILE_NAME .*\n", f"    POTENTIAL_FILE_NAME {O}/POTENTIAL_FINAL\n    POTENTIAL_FILE_NAME POTENTIAL_UZH\n" + (f"    POTENTIAL_FILE_NAME {T}/POTENTIAL_NEW\n" if x == "CaTiO3" else ""), t, count=1)
    if b == "large" or basis[:6] in ("expone", "limit-"): t = t.replace(" CUTOFF 800", " CUTOFF 1200")
    if b in ("large", "ccGRB-Q") or basis[:6] in ("expone", "limit-"): t = t.replace("EPS_EIGVAL 1.0E-9", "CHOLESKY OFF\n      EPS_EIGVAL 1.0E-7")     # nearly singular overlap matrix (condition number up to 4E8): with Cholesky the density does not converge
    return t
def put(d, t): open(d + "/run.inp", "w").write(t)
if __name__ == "__main__":
    chains = []
    for a in sys.argv[2:]:
        x, b, p, what = (a.split(":") + ["all"])[:4]; root = f"gth/{x}/{b}_{p}"
        if what in ("gap", "all"):
            put(f"{root}/gap_PBE", write(f"{root}/gap_PBE", x, "PBE", b, p)); put(f"{root}/gap_PBE0", write(f"{root}/gap_PBE0", x, "PBE0", b, p, restart="../gap_PBE/run-RESTART.kp")); chains.append(f"{root}/gap_PBE {root}/gap_PBE0")
        if what in ("lattice", "all"):
            chain = []
            for s in SCALES:
                put(f"{root}/{s}_start", write(f"{root}/{s}_start", x, "PBE", b, p, mesh=MESH[x], scale=s, bands=False))
                t = write(f"{root}/{s}", x, "PBE0", b, p, mesh=MESH[x], scale=s, bands=False, restart=f"../{s}_start/run-RESTART.kp")
                if s != 1.0: t = t.replace("        &RI_RS\n", "        &RI_RS\n          RESTART_FILE_NAME ../1.0/run-HF_RI_RS.restart\n")
                put(f"{root}/{s}", t); chain += [f"{root}/{s}_start", f"{root}/{s}"]
            chains.append(" ".join(chain))
    open(sys.argv[1], "w").write("\n".join(chains) + "\n"); print(len(chains), "chains", sum(len(x.split()) for x in chains), "runs")
