#!/usr/bin/env python3
"""analyse.py: errors of the GTH runs against the all-electron runs (results_noctua.json, results_otus.json) -> tables on screen and summary.json
Band errors: root mean square difference of the band energies relative to the VBM at the k points of the path (valence bands down to -8 eV, conduction bands up to 6 eV above the CBM)."""
import json, os, re
import numpy as np
r = {}
for h in ("otus", "noctua"):
    if os.path.exists(f"results_{h}.json"): r.update({k: v for k, v in json.load(open(f"results_{h}.json")).items() if v["ended"] or k not in r})
CR = ["CaO", "CaS", "CaSe", "CaF2", "CaTiO3", "TiO2_rutile", "TiO2_anatase", "MgTiO3", "TiS2"]; FU = ["PBE", "HSE06", "PBE0"]
LAPW = {("CaO", "PBE"): 3.66, ("CaO", "HSE06"): 5.34, ("CaO", "PBE0"): 6.06, ("TiO2_rutile", "PBE"): 1.79, ("TiO2_rutile", "HSE06"): 3.31, ("TiO2_rutile", "PBE0"): 4.05}
# "final" = final potentials with matching contractions; the Ti potential did not change after the first round ("new"), so the primitive runs of the crystals without Ca are the same runs
for k in list(r):
    if "_new_" in k and "primitives" in k and "Ca" not in k or k.startswith("gth_eos/") and "_new_" in k and "Ca" not in k: r[k.replace("_new_", "_final_")] = r[k]
# CaF2: all-electron reference with more diffuse functions (the state at the conduction band minimum lies in the empty cube); fcc Ca: all series with more diffuse functions
for f, k in (("PBE", "caf2_basis/ae_diffuse"), ("HSE06", "ae/CaF2_diffuse_HSE06"), ("PBE0", "ae/CaF2_diffuse_PBE0")):
    if f"ae/CaF2_{f}" in r: r[f"ae/CaF2_{f}_QZ-AE-RADII"] = r.pop(f"ae/CaF2_{f}")
    if k in r: r[f"ae/CaF2_{f}"] = r[k]
for k in [k for k in r if "eos/Ca_fcc" in k]: del r[k]
for k in [k for k in r if k.startswith("ca_metal/")]: l, s = k[len("ca_metal/Ca_fcc_"):].split("_PBE_"); r[f"ae_eos/Ca_fcc_PBE_{s}" if l == "ae" else f"gth_eos/Ca_fcc_{l}_PBE_{s}"] = r[k]
LABELS = ("published", "GTH-PBE", "new", "final")
ok = lambda d: d in r and r[d]["ended"] and not r[d]["unconverged"] and "gap" in r[d]
def bands(a, b):
    e = [y - x for part in ("valence", "conduction") for p, q in zip(a[part], b[part]) for x, y in zip(p, q)]; return 1000 * float(np.sqrt(np.mean(np.square(e))))
out = {}
print("smoothness of the energy curves: largest fourth difference / 6 of the five energies (meV), only above 5 meV")
for p in sorted({k.rsplit("_", 1)[0] for k in r if "eos/" in k and "cholesky" not in k and "tests" not in k}):
    s = [q for q in ("0.97", "0.985", "1.0", "1.015", "1.03") if f"{p}_{q}" in r and "energy" in r[f"{p}_{q}"]]
    if len(s) == 5:
        e = np.array([r[f"{p}_{q}"]["energy"] for q in s]); w = 27211.386 * np.array([1, -4, 6, -4, 1]); d = abs(float(w @ e)) / 6
        if d > 5: print("  ", p, round(d, 1))
for f in FU:
    print(f"\n{f}: gap all-electron (eV), then error in meV (rms error of the bands)")
    for x in CR:
        a = f"ae/{x}_{f}"
        if not ok(a): print(f"{x:13s} all-electron missing"); continue
        line = f"{x:13s} {r[a]['gap']:.3f}" + (f" [LAPW {LAPW[(x, f)]:.2f}]" if (x, f) in LAPW else " " * 12)
        for b in ("aug-DZVP", "aug-TZVP", "primitives"):
            for l in LABELS:
                d = f"gth/{x}_{b}_{l}_{f}"
                if ok(d): out[f"{x}|{f}|{b}|{l}"] = (r[a]["gap"], 1000 * (r[d]["gap"] - r[a]["gap"]), bands(r[a], r[d])); line += f"  {b[:8]} {l} {out[f'{x}|{f}|{b}|{l}'][1]:+.0f} ({out[f'{x}|{f}|{b}|{l}'][2]:.0f})"
        print(line)
for f in FU:
    for b in ("aug-DZVP", "aug-TZVP", "primitives"):
        for l in LABELS:
            e = [v[1] for k, v in out.items() if k.split("|")[1:] == [f, b, l]]
            if e: print(f"{f:6s} {b:10s} {l:10s} N={len(e)} mean abs. gap error {np.mean(np.abs(e)):5.0f} meV, largest {max(e, key=abs):+.0f}")
print("\nequations of state (5 points, cubic fit of E against V^(-2/3)): lattice constant relative to all-electron (%), bulk modulus (%)")
def eos(p, x, f):
    s = [0.97, 0.985, 1.0, 1.015, 1.03]; d = [f"{p}_{f}_{q}" for q in s]
    if not all(k in r and r[k]["ended"] and not r[k]["unconverged"] for k in d): return None
    s = np.array(s); e = np.array([r[k]["energy"] for k in d]); c = np.polyfit(s ** -2, e, 3); t = np.linspace(.96, 1.04, 80001); v = np.polyval(c, t ** -2); i = int(np.argmin(v))
    if i in (0, len(t) - 1): return None
    h = 1e-3; b = (np.polyval(c, (t[i] + h) ** -2) - 2 * v[i] + np.polyval(c, (t[i] - h) ** -2)) / h ** 2 / t[i]; return float(t[i]), float(b), list(27211.386 * (e - v[i]))
for x in ("CaO", "CaS", "CaF2", "CaTiO3", "TiO2_rutile", "Ca_fcc", "TiN"):
    for f in ("PBE", "PBE0"):
        a = eos(f"ae_eos/{x}", x, f)
        if not a: continue
        out[f"eos|{x}|{f}|ae"] = a; line = f"{x:12s} {f:5s} all-electron a/a0 {a[0]:.4f}"
        for l in ("published", "new", "final"):
            g = eos(f"gth_eos/{x}_{l}", x, f)
            if g: out[f"eos|{x}|{f}|{l}"] = g; line += f"   {l} {100 * (g[0] / a[0] - 1):+.2f} % (B {100 * (g[1] / a[1] - 1):+.0f} %)"
        print(line)
print("\n18 and 20 electrons:"); [print(k, round(v["gap"], 3), v.get("seconds")) for k, v in r.items() if k.startswith("q18") and "gap" in v]
json.dump(out, open("summary.json", "w"), indent=1)
