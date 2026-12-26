#!/usr/bin/env python3
"""reference.py <cores>: all-electron atoms (DKH(3)) of all variants, functionals, configurations and confinements -> reference_<variant>_<functional>.json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import gth_atom as g
jobs = [(v, f, c) for v in ("Ca_q10", "Ti_q12", "Ca_q18", "Ti_q20") for f in ("PBE0", "PBE") for c in g.CONFINEMENT]
def one(j):
    v, f, c = j; conf = g.VARIANTS[v]["fit"] + g.VARIANTS[v]["test"]
    r = g.run(g.deck(v, f, True, conf, g.CONFINEMENT[c]))
    if len(r) != len(conf) or None in r: r = [(g.run(g.deck(v, f, True, [x], g.CONFINEMENT[c])) or [None])[0] for x in conf]
    return r
with ThreadPoolExecutor(int(sys.argv[1])) as ex: results = list(ex.map(one, jobs))
for v in g.VARIANTS:
    for f in ("PBE0", "PBE"):
        conf = g.VARIANTS[v]["fit"] + g.VARIANTS[v]["test"]; d = {}
        for (a, b, c), r in zip(jobs, results):
            if (a, b) != (v, f): continue
            for x, y in zip(conf, r):
                if y is None: print("NOT CONVERGED", v, f, c, x); continue
                d[f"{c}|{x}"] = [y[0], {f"{l},{n}": list(q) for (l, n), q in y[1].items()}]
        json.dump(d, open(f"reference_{v}_{f}.json", "w")); print(v, f, len(d))
