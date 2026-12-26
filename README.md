# Benchmark of the new CP2K pseudopotential GTH-PBE0-q10 and basis set TZVP-MOLOPT-PBE0-GTH-q10 of Ca

Inputs, outputs, scripts and tables (without the all-electron basis sets of the crystals, see the end) behind the pull request https://github.com/cp2k/cp2k/pull/7433, which replaces the pseudopotential `GTH-PBE0-q10` of Ca (10 valence electrons) in `data/POTENTIAL_UZH_2026.2` and the basis set `TZVP-MOLOPT-PBE0-GTH-q10` of Ca in `data/BASIS_MOLOPT_UZH_2026.2`.

![Errors with the old and the new pseudopotential and basis set](figures/fig_ca_basis_sets.png)

PBE0 errors against all-electron calculations with basis sets that are in CP2K: (a) absolute errors of the lattice constants (bars: mean of the five compounds, symbols: single compounds), (b) band gaps. All values are in `table_basis_sets_old_and_new.csv`, see "Old and new basis sets".

![Errors of the old and the new pseudopotential with a converged basis set](figures/fig_ca_old_new.png)

In the second figure, errors are pseudopotential minus all-electron values, calculated with a converged basis set: (a) lattice constants and (b) band gaps, both with PBE0. In this repository

- `GTH-PBE0` is the old pseudopotential,
- `GTH-PBE0-new` is the new one (in the pull request it has the name `GTH-PBE0-q10`),
- `GTH-PBE` is the pseudopotential made for PBE, for comparison.

In every comparison of the second figure and of `table_basis_set_limit.csv` (same compound, functional, quantity and basis set) only the Ca pseudopotential changes; Ti has the pseudopotential that is in CP2K. `table_basis_set_limit.csv` lists the values of the second figure, the same quantities with PBE, the values with `GTH-PBE`, and PBE lattice constants and some PBE0 band gaps with two basis sets that are in CP2K. `table_all_test_cases.csv` lists the remaining tests except for the preliminary molecular calculations described below.

## Results that do not favour the new pseudopotential

- `GTH-PBE` gives PBE0 lattice constants of similar accuracy: the mean absolute error of the five compounds is 9 mÅ, compared with 8 mÅ for the new and 27 mÅ for the old pseudopotential. `GTH-PBE` is closer to the all-electron value for CaO, CaF₂ and CaTiO₃, the new pseudopotential for CaS and CaSe. The mean absolute error of the PBE0 band gaps is smaller with `GTH-PBE` (5 meV) than with the new pseudopotential (8 meV; old: 133 meV).
- CaTiO₃ with aug-TZVP-MOLOPT-GTH: the error of the PBE lattice constant is -0.12 % with the old and -0.32 % with the new pseudopotential.
- The lattice constant of CaTiO₃ hardly improves at the basis set limit (PBE0: +0.68 to +0.58 %, PBE: +0.66 to +0.55 %). In a separate PBE calculation with the basis set `PRIMITIVES` and new pseudopotentials for both Ca and Ti, the error is +0.06 %.
- The occupied levels of the neutral Ca atom have errors of up to 6.1 meV (old: 3.6 meV). The empty 3d level improves from +327 to +0.4 meV.
- With aug-TZVP-MOLOPT-GTH tier 2 the PBE0 band gaps of CaO, CaS and CaSe are still 0.26, 0.09 and 0.13 eV too large with the new pseudopotential (old: 0.31, 0.18 and 0.17 eV). The contraction of the Ca set was made for `GTH-PBE`: with its single Gaussians without contraction the PBE errors of CaO, CaS, CaSe and CaF₂ are 39, 11, 34 and 16 meV (contracted: 312, 117, 202 and 2 meV).

## Old and new basis sets

Folder `crystals/basis_sets_old_and_new`, table `table_basis_sets_old_and_new.csv`: five crystals (CaO, CaS, CaSe, CaF₂, CaTiO₃), PBE and PBE0, lattice constants from five volumes and band gaps. Only the pseudopotential and the basis set of Ca change; CaTiO₃ uses the Ti pseudopotential and Ti basis sets of https://github.com/cp2k/cp2k/pull/7467 (exception: the DZVP rows use a new contraction of the Ti set that is not in that pull request). Mean absolute error of the PBE0 lattice constants in mÅ:

| Ca basis set | old potential, old set | new potential, old set | new potential, optimised set | set in the pull request |
|---|---|---|---|---|
| DZVP-MOLOPT-PBE0-GTH | 46.6 | 26.0 | 29.1 | old |
| TZVP-MOLOPT-PBE0-GTH | 40.9 | 22.5 | 18.8 | optimised |
| TZV2P-MOLOPT-PBE0-GTH | 34.7 | 7.2 | 12.8 | old |

- `_optimised`: exponents and coefficients optimised with the new pseudopotential on CaH, CaO, CaF, CaS, CaSe, Ca₂, CaH₂, CaF₂ and CaCl₂ (`OPTIMIZE_BASIS` of CP2K, `scripts/basis_sets_old_and_new/basis_training.py`, result in `potentials_and_basis_sets/BASIS_CA_OPTIMISED_ON_MOLECULES`). No crystal entered the optimisation; the PBE0 lattice constants of the crystals only decided, set by set, whether the optimised set replaces the old one. The PBE0 band gaps would favour the optimised TZV2P set (mean absolute error 10 instead of 27 meV).
- With the optimised TZVP set the lattice constant of CaO gets slightly worse (error 20.9 to 22.9 mÅ), the other four get better.
- `_contracted_for_the_atom`: old exponents, new coefficients from the Ca atom and its ions. Their mean errors of the PBE0 lattice constants are 21.2 mÅ (DZVP) and 17.0 mÅ (TZVP), smaller than with the optimised sets. They are not in the pull request, because the basis sets of this family are optimised on molecules, because the lattice constant of CaF₂ gets much worse with DZVP (26.6 to 39.6 mÅ), and because the band gap errors of CaS and CaSe grow (TZVP, PBE0: by about 0.2 eV).
- `_optimised_with_f_function`: one f function added to the optimised TZV2P set after the crystal results of that set were known: 6.9 mÅ, no real gain over the old set.
- ccGRB-D, ccGRB-T: new contractions for the new pseudopotential give larger errors in every crystal, so these sets are not changed. With ccGRB-Q the new contraction shows no gain for CaS and CaSe; the runs of CaO and CaF₂ are not complete yet, and in CaTiO₃ the PBE0 calculations did not finish.
- Band gaps should only be compared with the augmented basis set (aug-TZVP-MOLOPT-GTH tier 2) or the converged one. The sets without diffuse functions have gap errors of up to 0.9 eV.
- `run_time_PBE0` are the runs of the table of run times in the pull request (one run each, the three runs of a crystal side by side on one node). CaO is faster with the new TZVP set because one setup step of the RI-RS exchange, the integration of its fit coefficients, takes 25 instead of 97 s.

## Ti

A new Ti pseudopotential with 12 valence electrons was fitted and tested in the same way. With a converged basis set it gives a more accurate PBE0 band gap of TiS₂ (+4 instead of -40 meV), but with the basis sets in CP2K the lattice constant of TiO₂ rutile gets 2 to 3 % too small (`crystals/basis_sets_of_CP2K`, `new_Ti`). It is therefore not part of the pull request. Its tests are kept here (`GTH-PBE0-new` in the folders and tables of Ti compounds; in the older tests of CaTiO₃, `GTH-PBE0-new` means the new pseudopotentials of both Ca and Ti).

## Tests

The tests follow the UZH protocol (H. Mirhosseini, T. M. A. Müller, M. Krack, T. D. Kühne, J. Hutter, J. Chem. Phys. 165, 104103 (2026), arXiv:2606.11064, data: https://github.com/DCM-Uni-Paderborn/UZH-protocol).

| Folder | Test | All-electron reference |
|---|---|---|
| `atoms` | PBE0 levels and total-energy differences of atoms and ions up to Ca²⁺ and Ti⁴⁺, free and confined | CP2K ATOM code, DKH3 |
| `elements` | Ca and Ti in the fcc, bcc, simple cubic and diamond structure, PBE, seven volumes from 94 to 106 % | published average of FLEUR and WIEN2k (`scripts/acwf_all_electron_PBE_elements.json`, from github.com/aiidateam/acwf-verification-scripts) |
| `molecules` | metal-ligand bond length, stretching frequency and HOMO-LUMO gap of ten of the eleven molecules with Ca or Ti of the UZH protocol, PBE0, nine distances each | PySCF, scalar-relativistic (spin-free X2C), uncontracted def2-QZVPP |
| `crystals/basis_set_limit` | band gaps and lattice constants (PBE, PBE0) with the converged basis set `large` (single Gaussians, CUTOFF 1200); `huge` is a still larger set, which changes the band gaps by at most 2 meV | CP2K GAPW, X2C, with additional diffuse functions |
| `crystals/basis_sets_of_CP2K` | PBE lattice constants of all five compounds and PBE0 band gaps of CaO, CaS and CaSe with TZV2P-MOLOPT-PBE0-GTH and aug-TZVP-MOLOPT-GTH (tier 1; no CaSe band gap with TZV2P-MOLOPT-PBE0-GTH) | as above |
| `crystals/basis_sets_old_and_new` | old and new Ca basis sets, see above | CP2K GAPW, X2C, with additional diffuse functions |
| `crystals/band_gaps` | nine crystals (CaO, CaS, CaSe, CaF₂, CaTiO₃, TiO₂ rutile, TiO₂ anatase, MgTiO₃, TiS₂), PBE, HSE06, PBE0 | CP2K GAPW, X2C (`all-electron`) |
| `crystals/lattice_constants` | CaO, CaS, CaF₂, CaTiO₃, TiO₂ rutile (PBE and PBE0), fcc Ca, TiN (PBE), five lattice constants each | CP2K GAPW, X2C (`all-electron`) |
| `crystals/plane_wave_cutoff` | band gaps of CaO and CaTiO₃ with CUTOFF 400 to 1600 Ry, lattice constant of CaO with 300 to 1200 Ry; from 400 Ry on, the PBE band gap of CaO changes by less than 1 meV and that of CaTiO₃ by less than 3 meV with the new pseudopotential | - |

## Basis sets

`crystals/band_gaps` and `crystals/lattice_constants` are the first tests. They use the single Gaussians `PRIMITIVES`, which are not converged for band gaps, and aug-DZVP-MOLOPT and aug-TZVP-MOLOPT. The aug-DZVP-MOLOPT and aug-TZVP-MOLOPT runs with `GTH-PBE0-new` have contractions made for the new pseudopotentials (`aug-TZVP-REV` in `BASIS_FINAL`), which are not in CP2K. For the comparison of the pseudopotentials use `crystals/basis_set_limit`.

The first all-electron band gaps of CaS and CaSe were too large by 0.03 to 0.07 eV, because the all-electron basis set had too few diffuse functions. The values in the tables (PBE, HSE06, PBE0) are the corrected ones.

## Molecules

Only Ca or Ti has a pseudopotential; all other atoms are treated with all electrons. Every atom has the uncontracted def2-QZVPP functions (without the steepest ones on Ca and Ti, which only describe 1s, 2s and 2p). Starting from the geometry of the UZH protocol, all metal-ligand distances are changed together. `molecules/energies` holds the energies, `molecules/outputs` the printed outputs, `molecules/all-electron_Gaussian16_UZH_protocol` the Gaussian 16 outputs of the UZH protocol that give the starting geometries.

The all-electron reference is scalar-relativistic because the pseudopotentials contain scalar-relativistic effects; the Gaussian 16 values of the UZH protocol are non-relativistic. The non-relativistic energies are included for comparison.

An earlier attempt calculated the molecules with CP2K, GTH potentials on all atoms and TZV2P-MOLOPT-PBE0-GTH on the other atoms, and compared with the Gaussian 16 values. It was stopped after five molecules, because the Ca bonds came out too short with all three potentials in nearly every case. The origin of this error was not found. In that setup the mean absolute bond length error of CaH₂, CaF₂ and CaCl₂ was 9.3 mÅ (`GTH-PBE0`), 15.8 mÅ (`GTH-PBE`) and 11.2 mÅ (`GTH-PBE0-new`), so it did not favour the new Ca potential. These runs are not in the table.

## Names in the inputs

`GTH-FINAL-PBE0-q10` (Ca) is `GTH-PBE0-new`, and has the name `GTH-PBE0-q10` in the pull request. `GTH-FINAL-PBE0-q12` and `GTH-NEW-PBE0-q12` are the new Ti pseudopotential. `GTH-NEW-PBE0-q10` (Ca) is an earlier version of the fit and is not used in any table. Paths in the inputs and outputs were replaced by `/scratch/...`.

## What was not tested or could not be used

- TiO, the eleventh molecule, has no evaluated bond length: the SCF changes between electronic states along the distance scan, also in the all-electron calculations. Its energies are in `molecules/energies`.
- The first all-electron PBE0 energies of CaTiO₃ did not lie on a smooth curve, because the integration grid of the RI-RS exchange was too coarse for the core electrons. All PBE0 lattice constants in `table_basis_set_limit.csv` therefore use all-electron calculations with a finer grid (`EPS_FILTER 1.0E-12` in `&HF &RI_RS`). The all-electron PBE0 band gaps of CaO, CaS, CaSe and CaF₂ change by at most 0.5 meV with this setting. The all-electron PBE0 lattice constant of TiO₂ rutile was not calculated.
- The all-electron basis sets of the crystals (`QZ-AE-RADII`, `QZ-DIFFUSE`) belong to a manuscript in preparation and are not included; the outputs do not print their exponents and coefficients.
- The element test uses PBE, because the all-electron reference curves used here are for PBE.

## Scripts

Tests at the basis set limit and with the basis sets in CP2K: `basis_set_limit.py`, `lattice_limit.py`, `lattice_limit_2.py`, `ca_only.py`, `ae_diffuse.py`, `replacement_check.py`, `lattice_cutoff.py`, `lattice_pbe0.py`, `lattice_pbe0_results.py`, `gap_check_eps_filter.py`, `limit_results.py`, `figure_pr.py`. First tests:

`fit.py` (fit of all parameters), `check.py` (atoms), `element_crystals.py` and `element_epsilon.py` (elements, ε as in the UZH protocol), `molecules_mixed.py` and `molecules_errors.py` (molecules), `crystals.py`, `final_runs.py`, `analyse.py` (crystals), `recontract.py` (contractions), `make_figures.py`.
