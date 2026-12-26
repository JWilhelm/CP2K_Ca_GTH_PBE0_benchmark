#!/usr/bin/env python3
"""figure_basis_sets.py <output.png>: errors against all-electron PBE0 (crystals.csv of results.py). (a) lattice constants with TZVP- and TZV2P-MOLOPT-PBE0-GTH, mean absolute error of five crystals (symbols: single crystals), old and new Ca
pseudopotential, with the new basis set only for TZVP better (TZV2P: hatched, not used); (b) band gap of every crystal with aug-TZVP-MOLOPT-GTH tier 2 (not changed), old and new Ca pseudopotential"""
import csv, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.linewidth": 0.8, "axes.axisbelow": True, "mathtext.fontset": "dejavusans"})
v = {}
for r in csv.DictReader(open("crystals.csv")):
    if r["functional"] == "PBE0" and r["error (mA or meV)"]: v[r["crystal"], r["quantity"].split(" (")[0], r["basis set"], r["Ca potential"], r["Ca contraction"]] = float(r["error (mA or meV)"])
T = {"CaO": "CaO", "CaS": "CaS", "CaSe": "CaSe", "CaF2": "CaF$_2$", "CaTiO3": "CaTiO$_3$"}; RED, ORANGE, BLUE = "#c1272d", "#eda100", "#0072b2"
fig, ax = plt.subplots(1, 2, figsize=(9.6, 4.4), constrained_layout=True); a, b = ax
for i, (p, s, c, n) in enumerate((("old", "old", RED, "old pseudopotential, old basis set"), ("new", "old", ORANGE, "new pseudopotential, old basis set"), ("new", "optimised", BLUE, "new pseudopotential, new basis set"))):
    for k, z in enumerate(("TZVP", "TZV2P")):
        unused = z == "TZV2P" and s != "old"
        e = [abs(v[x, "lattice constant", z + "-MOLOPT-PBE0-GTH", p, s]) for x in T]; x = k + 0.27 * (i - 1); print("lattice", z, n, [round(y, 1) for y in e], round(sum(e) / 5, 1))
        a.bar(x, sum(e) / 5, 0.25, color="white" if unused else c, hatch="////" if unused else None, edgecolor=c if unused else "black", linewidth=0.5, label="new pseudopotential, refitted TZV2P (not used)" if unused else n if k == 0 else None); [a.plot(x, y, m, ms=5, mfc="white", mec="black", mew=0.8, zorder=3, clip_on=False) for y, m in zip(e, "osD^v")]
a.set_ylim(0, 100); a.yaxis.set_major_locator(MultipleLocator(20)); a.yaxis.set_minor_locator(MultipleLocator(10)); a.set_xticks((0, 1)); a.set_xticklabels(("TZVP-MOLOPT-PBE0-GTH\n", "TZV2P-MOLOPT-PBE0-GTH")); a.set_ylabel("Absolute error of PBE0 lattice constant (mÅ)")
for i, (p, c, n) in enumerate((("old", RED, "old pseudopotential"), ("new", ORANGE, "new pseudopotential"))):
    e = [v[x, "band gap", "aug-TZVP-MOLOPT-GTH tier 2", p, "old"] for x in T]; print("gap", n, e, round(sum(map(abs, e)) / 5, 1)); b.bar([k + 0.38 * (i - 0.5) for k in range(5)], e, 0.36, color=c, edgecolor="black", linewidth=0.5, label=n)
b.set_ylim(-100, 400); b.yaxis.set_major_locator(MultipleLocator(100)); b.yaxis.set_minor_locator(MultipleLocator(50)); b.axhline(0, color="black", lw=0.8); b.set_xticks(range(5)); b.set_xticklabels(T.values()); b.set_ylabel("PBE0 band gap, CP2K $-$ all-electron (meV)"); b.set_title("aug-TZVP-MOLOPT-GTH, tier 2 (not changed)", fontsize=11)
for x, l in zip(ax, "ab"):
    x.grid(True, color="0.85", linewidth=0.5); x.grid(True, which="minor", axis="y", color="0.93", linewidth=0.4); x.tick_params(which="both", direction="in", right=True); x.text(0.02, 0.97, f"({l})", transform=x.transAxes, va="top", ha="left", bbox=dict(facecolor="white", edgecolor="none", pad=1))
    x.legend(loc="upper right", fontsize=8.5, frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
s = [a.plot([], [], m, ms=5, mfc="white", mec="black", mew=0.8)[0] for m in "osD^v"]; a.add_artist(a.get_legend()); a.legend(s, T.values(), loc="upper right", bbox_to_anchor=(1, 0.74), ncol=5, fontsize=9, handletextpad=0.1, columnspacing=0.7, frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
fig.savefig(sys.argv[1], dpi=200)
