#!/usr/bin/env python3
"""make_figures.py: figures of the report at the printed width of 6.5 in (Times-like STIX, 10 pt); input check_*.json (atoms) and summary.json (analyse.py)"""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 10, "axes.linewidth": 0.6, "legend.fontsize": 9, "axes.axisbelow": True})
COL = {"published": "#c1272d", "GTH-PBE": "#e69f00", "final": "#0072b2", "ae": "black"}; MARK = {"published": "s", "GTH-PBE": "^", "final": "o"}
NAME = {"published": "GTH-PBE0 of CP2K", "GTH-PBE": "GTH-PBE of CP2K", "final": "this work"}
LEG = dict(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
CHEM = {"CaO": "CaO", "CaS": "CaS", "CaSe": "CaSe", "CaF2": "CaF$_2$", "CaTiO3": "CaTiO$_3$", "TiO2_rutile": "TiO$_2$ rutile", "TiO2_anatase": "TiO$_2$ anatase", "MgTiO3": "MgTiO$_3$", "TiS2": "TiS$_2$"}
def grid(a, axis="both"): a.grid(True, axis=axis, color="0.85", linewidth=0.5)
def label(a, t): a.text(0.02, 0.97, t, transform=a.transAxes, va="top", ha="left", bbox=dict(facecolor="white", edgecolor="none", pad=1))
def atom():
    ions = {"Ca_q10": ["4s2", "4s1", ""], "Ti_q12": ["4s2 3d2", "4s1 3d2", "3d2", "3d1", ""]}
    fig, ax = plt.subplots(2, 3, figsize=(6.5, 4.3), constrained_layout=True)
    for i, v in enumerate(ions):
        d = json.load(open(f"check_{v}_PBE0.json"))
        for j, q in enumerate(("3p", "3d", "4p")):
            a = ax[i, j]; grid(a)
            for l in ("published", "GTH-PBE", "final"):
                y = [next(1000 * (r[4] - r[3]) for r in d[f"{l}|free"] if r[0] == c and r[1] == q) for c in ions[v]]
                a.plot(range(len(y)), y, marker=MARK[l], ms=4, lw=1, color=COL[l], label=NAME[l])
            a.set_xticks(range(len(y))); e = v[:2]; a.set_xticklabels([e] + [f"{e}$^{{{k if k > 1 else ''}+}}$" for k in range(1, len(y))]); a.axhline(0, color="black", lw=0.5)
            a.set_ylim((-120, 620)); a.yaxis.set_major_locator(MultipleLocator(100)); label(a, f"({'abcdef'[3 * i + j]}) {e} {q[0]}$\\it{{{q[1]}}}$")
            if j == 0: a.set_ylabel("Eigenvalue error (meV)")
            else: a.set_yticklabels([])
    ax[0, 0].legend(loc="center", bbox_to_anchor=(0.5, 0.55), **LEG); fig.savefig("fig_atom.pdf"); fig.savefig("fig_atom.png", dpi=200)
def gaps(name, basis, labels, functionals=("PBE", "HSE06", "PBE0")):
    s = json.load(open("summary.json")); x = [c for c in CHEM if any(f"{c}|{f}|{basis}|final" in s for f in functionals)]
    fig, ax = plt.subplots(1, len(functionals), figsize=(6.5, 3.3), sharey=True, sharex=True, constrained_layout=True)
    for k, f in enumerate(functionals):
        a = ax[k]; grid(a, "x"); h = 0.8 / len(labels)
        for i, l in enumerate(labels):
            y = [(n + (i - (len(labels) - 1) / 2) * h, s[f"{c}|{f}|{basis}|{l}"][1]) for n, c in enumerate(x) if f"{c}|{f}|{basis}|{l}" in s]
            a.barh([p for p, _ in y], [q for _, q in y], height=h, color=COL[l], label=NAME[l])
        a.axvline(0, color="black", lw=0.6); a.set_xlim(-120, 345); a.xaxis.set_major_locator(MultipleLocator(100)); a.xaxis.set_minor_locator(MultipleLocator(20)); a.set_yticks(range(len(x))); a.set_yticklabels([CHEM[c] for c in x]); a.set_title(f"({'abc'[k]}) {f}", loc="left", fontsize=10)
    ax[0].invert_yaxis(); ax[1].set_xlabel("Band gap error against all-electron (meV)"); fig.legend(*ax[0].get_legend_handles_labels(), loc="outside upper center", ncol=len(labels), **LEG); fig.savefig(name + ".pdf"); fig.savefig(name + ".png", dpi=200)
def eos():
    # CaTiO3 with PBE0 is left out: its all-electron energies are not converged with the auxiliary basis (STATUS.txt, 24 Dec 20:25); rutile with PBE0 has no all-electron curve
    s = json.load(open("summary.json")); x = [c for c in ("CaO", "CaS", "CaF2") if f"eos|{c}|PBE0|final" in s]
    if not x: return
    fig, ax = plt.subplots(1, len(x), figsize=(6.5, 2.6), sharey=True, constrained_layout=True); ax = np.atleast_1d(ax); t = [97, 98.5, 100, 101.5, 103]
    for k, c in enumerate(x):
        a = ax[k]; grid(a)
        for l in ("ae", "published", "final"):
            q = s[f"eos|{c}|PBE0|{l}"]; fine = np.linspace(97, 103, 200); p = np.polyfit((np.array(t) / 100) ** -2, q[2], 3)
            a.plot(fine, np.polyval(p, (fine / 100) ** -2), color=COL[l], lw=1.6 if l == "ae" else 1, ls="-" if l != "final" else "--", label="all-electron" if l == "ae" else NAME[l])
            a.plot(t, q[2], ls="", marker={"ae": "x"}.get(l, MARK.get(l)), ms=4, color=COL[l])
        a.set_xlim(96.5, 103.5); a.set_ylim(-10, 160); a.yaxis.set_major_locator(MultipleLocator(50)); a.yaxis.set_minor_locator(MultipleLocator(10)); a.xaxis.set_major_locator(MultipleLocator(2)); label(a, f"({'abcde'[k]}) {CHEM[c].replace(' rutile', '')}")
    ax[0].set_ylabel("Energy above the minimum (meV)"); ax[len(x) // 2].set_xlabel("Lattice constant (% of the starting value)"); h = [plt.Line2D([], [], color=COL[l], lw=1.6 if l == "ae" else 1, ls="-" if l != "final" else "--", marker={"ae": "x"}.get(l, MARK.get(l)), ms=4) for l in ("ae", "published", "final")]; n = ["all-electron", NAME["published"], NAME["final"]]; fig.legend(h, n, loc="outside upper center", ncol=3, **LEG); fig.savefig("fig_eos.pdf"); fig.savefig("fig_eos.png", dpi=200)
atom()
if os.path.exists("summary.json"):
    gaps("fig_gaps_primitives", "primitives", ("published", "final")); gaps("fig_gaps_aug_TZVP", "aug-TZVP", ("published", "GTH-PBE", "final")); eos()
