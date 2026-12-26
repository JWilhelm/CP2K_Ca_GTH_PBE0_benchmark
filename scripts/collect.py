#!/usr/bin/env python3
"""collect.py (run in 0210_...): band gaps and band energies of every run with a run.bs file, total energies of the equations of state -> results_<host>.json
Band energies relative to the VBM: valence bands down to -8 eV, conduction bands up to 6 eV above the CBM, at the k points of the path."""
import glob, json, os, re, socket, sys
sys.path.insert(0, os.environ.get("PARSER", ".")); from parse_bs import read_sets
out = {}
for f in sorted(glob.glob("*/*/run.out")):
    d = os.path.dirname(f); t = open(f, errors="replace").read(); r = dict(ended="PROGRAM ENDED" in t, unconverged="SCF run NOT converged" in t)
    e = re.findall(r"ENERGY\| Total FORCE_EVAL.*?(-?\d+\.\d+)\s*$", t, re.M); s = re.findall(r"^ CP2K +1 .* ([\d.]+)$", t, re.M)
    if e: r["energy"] = float(e[-1])
    if s: r["seconds"] = float(s[-1])
    if os.path.exists(f"{d}/run.bs") and r["ended"]:
        sets = read_sets(f"{d}/run.bs"); pts = [p for x in sets.values() for p in x.values()]; vb, cb = [], []
        for p in pts:
            b = p["bands"][1]; m = max(o for _, o in b); vb.append([x for x, o in b if o > m / 2]); cb.append([x for x, o in b if o <= m / 2])
        n = {len(v) for v in vb}; vbm = max(max(v) for v in vb); cbm = min(min(c) for c in cb)
        r.update(gap=cbm - vbm, vbm_k=pts[[max(v) for v in vb].index(vbm)]["k"], cbm_k=pts[[min(c) for c in cb].index(cbm)]["k"], insulator=len(n) == 1,
                 valence=[[round(x - vbm, 5) for x in sorted(v, reverse=True) if x - vbm > -8] for v in vb], conduction=[[round(x - vbm, 5) for x in sorted(c) if x - cbm < 6] for c in cb])
    out[d] = r
json.dump(out, open(f"results_{'noctua' if socket.gethostname().startswith('n2') else 'otus'}.json", "w"))
print(len(out), "runs,", sum(r["ended"] for r in out.values()), "ended,", sum(r["unconverged"] for r in out.values()), "not converged")
