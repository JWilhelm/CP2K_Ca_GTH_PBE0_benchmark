#!/usr/bin/env python3
"""final_runs.py (run in 0210_...): the validation crystals with the final potentials Ca q10 and Ti q12 (POTENTIAL_FINAL) and the matching contractions (BASIS_FINAL, made with recontract.py).
Label "final" in gth/ and gth_eos/; not repeated: primitives of the crystals without Ca, whose potential did not change (label "new"). Lists: list_final_{login,big,small}"""
import os, sys
import crystals as c
sys.path.insert(0, "atoms"); import gth_atom as g
here = os.getcwd(); names = {"Ca": (None, "GTH-FINAL-PBE0-q10"), "Ti": (None, "GTH-FINAL-PBE0-q12")}
with open("POTENTIAL_FINAL", "w") as f:
    f.write(open("POTENTIAL_TESTS").read())
    for e, q in (("Ca", 10), ("Ti", 12)): f.write(f"{e} GTH-FINAL-PBE0-q{q}\n" + "\n".join(g.gth_lines(g.read_gth(f"atoms/fits/{e}_q{q}_final.pot", e, f"GTH-PBE0-q{q}"))) + "\n\n")
def make(d, x, f, b, **k):
    c.make(d, x, f, "gth", names, b, **k); t = open(d + "/run.inp").read().replace("POTENTIAL_TESTS", "POTENTIAL_FINAL")
    for q in (10, 12):
        i = t.find(f"&KIND {'Ca' if q == 10 else 'Ti'}\n")
        if i >= 0: j = t.index("&END KIND", i); t = t[:i] + t[i:j].replace(f"{b}-MOLOPT-GTH-q{q}-tier-1", f"{b}-REV-q{q}") + t[j:]
    t = t.replace("    BASIS_SET_FILE_NAME BASIS_AUG_MOLOPT_GTH\n", f"    BASIS_SET_FILE_NAME BASIS_AUG_MOLOPT_GTH\n    BASIS_SET_FILE_NAME {here}/BASIS_FINAL\n"); open(d + "/run.inp", "w").write(t); return d
login, big, small = [], [], []
for x in ("MgTiO3", "CaTiO3", "TiO2_rutile", "TiO2_anatase", "CaF2", "CaO", "TiS2", "CaSe", "CaS"):
    for b in ("aug-TZVP", "primitives", "aug-DZVP"):
        if b == "primitives" and "Ca" not in x: continue
        n = f"gth/{x}_{b}_final"; p = make(f"{n}_PBE", x, "PBE", b); h = []
        if b != "aug-DZVP" or x in ("CaO", "TiO2_rutile"): h = [make(f"{n}_{f}", x, f, b, restart=f"../{x}_{b}_final_PBE/run-RESTART.kp") for f in ("HSE06", "PBE0")]
        if b == "aug-TZVP" and x in ("MgTiO3", "CaTiO3", "TiO2_rutile", "TiO2_anatase"): login.append(p); big += h
        else: small.append(" ".join([p] + h))
for x, m in (("CaTiO3", (3, 3, 3)), ("CaF2", (4, 4, 4)), ("CaO", (4, 4, 4)), ("CaS", (4, 4, 4)), ("Ca_fcc", None)):
    for s in (0.97, 0.985, 1.0, 1.015, 1.03):
        if x == "Ca_fcc": small.append(make(f"gth_eos/{x}_final_PBE_{s}", x, "PBE", "primitives", scale=s, bands=False, smear=True)); continue
        small.append(make(f"gth_eos/{x}_final_PBE_{s}", x, "PBE", "primitives", mesh=m, scale=s, bands=False) + " " + make(f"gth_eos/{x}_final_PBE0_{s}", x, "PBE0", "primitives", mesh=m, scale=s, bands=False, restart=f"../{x}_final_PBE_{s}/run-RESTART.kp"))
for n, l in (("login", login), ("big", big), ("small", small)): open("list_final_" + n, "w").write("\n".join(l) + "\n"); print(n, len(l))
