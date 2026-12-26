#!/usr/bin/env python3
"""results.py (run in 0213_... on Otus): lattice constants (minimum of a cubic polynomial through five energies) and band gaps of the five Ca crystals with every basis set, errors against all-electron -> crystals.csv
Basis set limit and all-electron: runs of the Ca session (0210_.../lattice_pbe0, limit_results_of_the_ca_session.csv), CaTiO3 with the Ti potential of cp2k/cp2k#7467: 0211_... and gth/CaTiO3/large_old. What is not finished is printed as '-'."""
import csv, os, sys
sys.path.insert(0, "../0210_ca_ti_pbe0_pseudopotentials")
from eos import S, energy, minimum
from parse_bs import band_gaps
A0 = {"CaO": 4.803, "CaS": 5.695, "CaSe": 5.916, "CaF2": 5.463, "CaTiO3": 3.84}; L = "../0210_ca_ti_pbe0_pseudopotentials/lattice_pbe0/"; T = "../0211_ti_pbe0_potential_and_basis/"; F = ("PBE", "PBE0")
LIMIT = {(r["crystal"], r["functional"], r["Ca potential"]): r for r in csv.DictReader(open("limit_results_of_the_ca_session.csv")) if r["quantity"].startswith("band gap")}
def lattice(pattern, f):
    e = [energy(pattern.replace("{s}", str(s)) + ("_start" if f == "PBE" else "") + "/run.out") for s in S]
    if None in e: return None
    a, _, off, _ = minimum(e); return a, off
def gap(d):
    try: t = open(d + "/run.out", errors="replace").read()
    except OSError: return None
    if "PROGRAM ENDED" not in t or "SCF run NOT converged" in t: return None
    return band_gaps(d + "/run.bs")["path"][0]
rows = []; SETS = [f"{z}-MOLOPT-PBE0-GTH" for z in ("DZVP", "TZVP", "TZV2P")] + [f"ccGRB-{z}" for z in "DTQ"]; COMBINATIONS = (("old", "old"), ("new", "old"), ("new", "new")); table = {}
for x in A0:
    for f in F:
        ref = {"a": lattice(f"{L}{x}_all-electron_{{s}}", f), "g": gap(T + f"ae_pbe0/gap/CaTiO3/{f}") if x == "CaTiO3" else gap(L + f"gap_{x}" + ("_start" if f == "PBE" else ""))}
        def add(name, p, b, a, g):
            if a: e = 10 * A0[x] * (a[0] - ref["a"][0]) if ref["a"] else None; table[x, f, "a", name, p, b] = e; rows.append((x, f, "lattice constant (A)", name, p, b, f"{A0[x] * (1 + a[0] / 100):.4f}", f"{A0[x] * (1 + ref['a'][0] / 100):.4f}" if ref["a"] else "", "" if e is None else f"{e:+.1f}", f"{a[1]:.2f}"))
            if g is not None: e = 1000 * (g - ref["g"]) if ref["g"] is not None else None; table[x, f, "g", name, p, b] = e; rows.append((x, f, "band gap (eV)", name, p, b, f"{g:.4f}", f"{ref['g']:.4f}" if ref["g"] is not None else "", "" if e is None else f"{e:+.0f}", ""))
        for p in ("old", "new"):
            if x == "CaTiO3": r = "gth/CaTiO3/large_old" if p == "old" else T + "gth/CaTiO3/large_aug_10"; add("limit", p, "-", lattice(r + "/{s}", f), gap(f"{r}/gap_{f}"))
            else: q = LIMIT.get((x, f, "published" if p == "old" else "new")); add("limit", p, "-", lattice(f"{L}{x}_{p}_{{s}}", f), float(q["value"]) if q else None)
        for p in ("old", "new"): add("aug-TZVP-MOLOPT-GTH tier 2", p, "old", None, gap(f"gth/{x}/aug-TZVP_{p}/gap_{f}"))
        for s in SETS:
            if s.startswith("TZV2P"):
                for k in ("exponents", "limit", "optf"): r = f"gth/{x}/{k}-TZV2P_new"; add(s, "new", k, lattice(r + "/{s}", f), gap(f"{r}/gap_{f}"))
            if "MOLOPT" in s: r = f"gth/{x}/opt-{s.replace('-MOLOPT-PBE0-GTH', '')}_new"; add(s, "new", "optimised", lattice(r + "/{s}", f), gap(f"{r}/gap_{f}"))
            for p, b in COMBINATIONS: r = f"gth/{x}/{'new-' if b == 'new' else ''}{s.replace('-MOLOPT-PBE0-GTH', '')}_{p}"; add(s, p, b, lattice(r + "/{s}", f), gap(f"{r}/gap_{f}"))
csv.writer(open("crystals.csv", "w")).writerows([("crystal", "functional", "quantity", "basis set", "Ca potential", "Ca contraction", "value", "all-electron", "error (mA or meV)", "largest distance from the cubic polynomial (meV)")] + rows)
for f in reversed(F):
    for q in "ag":
        print(f"\n{f} {'lattice constant, error in mA' if q == 'a' else 'band gap, error in meV'}\n{'':43s}" + "".join(f"{x:>8s}" for x in A0) + "    mean |error|")
        for s, p, b in [("limit", "old", "-"), ("limit", "new", "-")] + [("aug-TZVP-MOLOPT-GTH tier 2", p, "old") for p in ("old", "new")] + [(s, p, b) for s in SETS for p, b in COMBINATIONS + ((("new", "optimised"),) if "MOLOPT" in s else ())] + [("TZV2P-MOLOPT-PBE0-GTH", "new", "exponents"), ("TZV2P-MOLOPT-PBE0-GTH", "new", "limit"), ("TZV2P-MOLOPT-PBE0-GTH", "new", "optf")]:
            v = [table.get((x, f, q, s, p, b)) for x in A0]; w = [abs(y) for y in v if y is not None]
            print(f"{s:21s} pot {p} set {b:9s}" + "".join("       -" if y is None else f"{y:8.1f}" if q == "a" else f"{y:8.0f}" for y in v) + (f"{sum(w) / len(w):10.1f} ({len(w)})" if w else ""))
off = [float(r[-1]) for r in rows if r[-1]]; print("\nlargest distance from the cubic polynomial:", max(off) if off else "-", "meV;", len(rows), "values")
