#!/usr/bin/env python3
"""figure_pr.py: figure of the pull request (errors of the old and new Ca potential against all-electron, basis set limit) from limit_results.csv -> fig_ca_old_new.png"""
import csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.linewidth": 0.8, "axes.axisbelow": True, "mathtext.fontset": "dejavusans"})
v = {(r["crystal"], r["functional"], r["quantity"].split(" (")[0], r["Ca potential"]): float(r["error"].split()[0]) for r in csv.DictReader(open("limit_results.csv"))}
T = {"CaO": "CaO", "CaS": "CaS", "CaSe": "CaSe", "CaF2": "CaF$_2$", "CaTiO3": "CaTiO$_3$"}
fig, ax = plt.subplots(1, 2, figsize=(9, 3.95), constrained_layout=True)
for a, letter, q, f, X, ylabel, step, lim in ((ax[0], "a", "lattice constant", "PBE0", ("CaO", "CaS", "CaSe", "CaF2", "CaTiO3"), "Error of the PBE0 lattice constant (mÅ)", 10, (-10, 45)), (ax[1], "b", "band gap", "PBE0", ("CaO", "CaS", "CaSe", "CaF2", "CaTiO3"), "Error of the PBE0 band gap (meV)", 100, (-100, 390))):
    for i, (p, c, n) in enumerate((("published", "#c1272d", "old Ca potential"), ("new", "#0072b2", "new Ca potential"))):
        a.bar([k + 0.38 * (i - 0.5) for k in range(len(X))], [v[x, f, q, p] for x in X], 0.36, color=c, edgecolor="black", linewidth=0.5, label=n)
    a.axhline(0, color="black", lw=0.8); a.set_xticks(range(len(X))); a.set_xticklabels([T[x] for x in X]); a.set_ylabel(ylabel); a.set_ylim(lim); a.yaxis.set_major_locator(MultipleLocator(step)); a.grid(True, color="0.85", linewidth=0.5); a.tick_params(direction="in", top=True, right=True)
    a.text(0.02, 0.97, f"({letter})", transform=a.transAxes, va="top", ha="left", bbox=dict(facecolor="white", edgecolor="none", pad=1))
    if letter == "a": a.legend(loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
fig.suptitle("Error = pseudopotential − all-electron", fontsize=11)
fig.savefig("fig_ca_old_new.png", dpi=200)
