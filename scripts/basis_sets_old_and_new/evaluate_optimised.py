#!/usr/bin/env python3
"""evaluate_optimised.py <potential file:entry> <cores> <variant> ...: Ca sets optimised on molecules (basis_opt/Ca_q10_<variant>/BASIS_OPTIMISED).
Writes BASIS_OPT_<variant> (names OPT-<set of CP2K>, normalised contractions) and prints exponents, objective and the energy (meV) lost in Ca 4s2, 4s1 4p1, 4s1 3d1, Ca+ 4s1, Ca+ 3d1, Ca2+."""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import basis_loss as b, gth_atom as g, new_contractions as n, recontract as r
path, entry = sys.argv[1].split(":"); pot = g.read_gth(path, "Ca", entry); pool = ThreadPoolExecutor(int(sys.argv[2]))
def loss(name, t):
    f = f"{os.getcwd()}/atoms/tmp_{name}"; open(f, "w").write(t); y = g.run(b.contracted(g.deck("Ca_q10", "PBE0", False, n.CONF, None, pot), t.split()[1], f))
    return [1000 * (q[0] - x[0]) for q, x in zip(y, full)]
full = g.run(g.deck("Ca_q10", "PBE0", False, n.CONF, None, pot)); jobs = {}
for v in sys.argv[3:]:
    lines = open(f"basis_opt/Ca_q10_{v}/BASIS_OPTIMISED").read().split("\n"); out = ""
    for z in ("DZVP", "TZVP", "TZV2P"):
        i = next(k for k, l in enumerate(lines) if l.upper().split() == ["CA", f"{z}-NEW-Q10"]); h = list(map(int, lines[i + 2].split())); data = np.array([[float(x) for x in l.split()] for l in lines[i + 3:i + 3 + h[3]]])
        data = data[np.argsort(-data[:, 0])]; a = data[:, 0]; sets = {}; k = 1
        for l, c in zip(range(h[1], h[2] + 1), h[4:]): s = r.overlap(a, l); o = data[:, k:k + c]; sets[l] = o / np.sqrt(np.einsum("ik,ij,jk->k", o, s, o)); k += c
        t = n.text(f"OPT-{z}-MOLOPT-PBE0-GTH-q10", 1, h[0], a, sets, []); out += t; jobs[(v, z)] = t
    open(f"BASIS_OPT_{v}", "w").write(out); print(f"{v:10s} exponents", " ".join(f"{x:.4f}" for x in a), "objective", re.findall(r"Total residuum value:\s+(\S+)", open(f"basis_opt/Ca_q10_{v}/opt.out").read())[-1])
for (v, z), y in zip(jobs, pool.map(lambda k: loss("_".join(k), jobs[k]), jobs)): print(f"{v:10s} {z:6s}" + " ".join(f"{x:7.0f}" for x in y), flush=True)
