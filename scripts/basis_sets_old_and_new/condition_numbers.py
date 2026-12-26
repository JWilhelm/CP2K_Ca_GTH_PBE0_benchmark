#!/usr/bin/env python3
"""condition_numbers.py <crystal> <CP2K data folder>: condition number of the overlap matrix (normalised functions, Gamma point) with the old and the new Ca contractions (Ti: always the sets of cp2k/cp2k#7467, TI_BASIS); the other atoms have the same family (PySCF)"""
import re, sys
import numpy as np
from pyscf.gto import mole
from pyscf.gto.basis import parse_cp2k
from pyscf.pbc import gto
import crystals as c
x, D = sys.argv[1:]; cell_vectors, atoms, _, _ = c.CRYSTALS[x] if hasattr(c, "CRYSTALS") else c.STRUCTURES[x]
Q = c.ELECTRONS
def entry(path, name, element):
    b = next(b for b in re.split(r"\n(?=\s*[A-Z][a-z]?\s+\S)", "\n" + open(path).read()) if name in b.split("\n")[0].split() and b.split()[0] == element); return "\n".join(l for l in b.split("\n") if l.strip() and not l.startswith("#"))
F = {"DZVP-MOLOPT-PBE0-GTH": "BASIS_MOLOPT_UZH", "TZVP-MOLOPT-PBE0-GTH": "BASIS_MOLOPT_UZH", "TZV2P-MOLOPT-PBE0-GTH": "BASIS_MOLOPT_UZH", "ccGRB-D": "BASIS_ccGRB_UZH", "ccGRB-T": "BASIS_ccGRB_UZH", "ccGRB-Q": "BASIS_ccGRB_UZH"}
for f, file in F.items():
    line = f"{x} {f:24s}"
    for new in (False, True):
        basis = {}
        for e in {a[0] for a in atoms}:
            own = e == "Ti" or (new and e == "Ca"); path = "../0211_ti_pbe0_potential_and_basis/BASIS_NEW" if e == "Ti" else "BASIS_NEW" if own else f"{D}/{file}"; basis[e] = parse_cp2k.parse(entry(path, ("NEW-" if own else "") + f"{f}-q{Q[e]}", e))
        m = gto.Cell(); m.a = np.array(cell_vectors); m.unit = "A"; r = [(a[0], np.dot(a[1:4], m.a)) for a in atoms]; m.atom = r; m.basis = basis; m.pseudo = {e: "gth-pbe" for e in basis}; m.verbose = 0; m.precision = 1e-12
        m.build(); s = m.pbc_intor("int1e_ovlp", hermi=1); d = np.diag(s) ** -.5; w = np.linalg.eigvalsh(s * d[:, None] * d); line += f"  {'new' if new else 'old'}: {len(w)} functions, condition number {w[-1] / w[0]:.1e}"
    print(line, flush=True)
