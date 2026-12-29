# Reproduce my results

This is the exact recipe for the figures in [`results/`](../results) and for the numbers in this documentation. It takes about 10 minutes, almost all of it in step 5. The commands are for PowerShell and run from the root of the repository.

What each script does is explained in [How it works and how to use it](04_how_to_use.md). Here nothing is changed: the input files and the values at the top of the scripts stay as they are.

## 0. Same starting point

| | Version |
|---|---|
| Windows | 11, 64-bit |
| Python | 3.13.7 |
| numpy | 2.5.5 |
| matplotlib | 3.11.2 |

```powershell
git clone https://github.com/leandrorsa01/naca4412-numerical-verification-validation.git
cd naca4412-numerical-verification-validation
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install numpy==2.5.5 matplotlib==3.11.2
```

If PowerShell does not let the activation script run, use `Set-ExecutionPolicy -Scope Process Bypass` first. It only affects that window.

Then create a folder called `bin` and copy the five programs of the course into it. To be sure that they are the same versions I used:

```powershell
Get-FileHash bin\*.exe | Select-Object Hash, @{n='File'; e={Split-Path $_.Path -Leaf}}
```

| Program | SHA-256 |
|---|---|
| `asa2d.exe` | `5527F54F3651969B32CBAF03C68F4B008B2FE248E06ACBD6072CBF4D8657AB56` |
| `Estimate_numerical_uncertainty.exe` | `1C93F8A73199D783767345800DE4D30980B8D56541D14DF7293EE33EA23EEB1E` |
| `grid_naca4.exe` | `643621876F92DD9B0CD68ED2B859E41E1EF4D108B6485F675EB28E43ED3DD97E` |
| `karman_treftz.exe` | `F2F5801CA8B08C9C7794507BC48A8EC21A634B4BFB97600A4AC6944F2F167F47` |
| `solution_karman_treftz.exe` | `8DC7A9A967F482F791A2A0CA2DFF378D7B0F8C080562DFAD3767C366DE22253D` |

If there is already an `outputs/` folder from other tests, delete it before starting.

## 1. Kármán-Trefftz grids

```powershell
python scripts/karman_treftz.py
```

The program prints the angle of the trailing edge, 16.2 degrees, and the script leaves 16 figures in `outputs/karman_treftz/grid_figs`.

## 2. Exact solution and `asa2d`

```powershell
python scripts/code_verification_karman_treftz.py
Get-Content outputs\code_verification\asa2d\resint_potential_0.00.dat -Tail 1
```

The last line is the grid with 400 panels. The second and third values are the two $C_l$ and the fifth is $C_d$:

```
  400     0.550837696     0.549371541     0.000330028     0.000167680    -0.008577386
```

## 3. Order of convergence

```powershell
python scripts/code_verification_postProcess.py
```

This makes 3 figures in `outputs/code_verification/postProcess`. The orders in their legends have to be:

| Figure | $p$ |
|---|---|
| `geometric_error_order.png` | 2.00 ($L_\infty$), 2.00 ($L_2$) |
| `discretization_error_order.png` | 1.15 ($L_\infty$ of $C_p$), 1.11 ($L_2$ of $C_p$), 1.27 ($C_l$, circulation), 1.03 ($C_l$, pressure), 1.02 ($C_d$) |

## 4. NACA 4412 grids

```powershell
python scripts/grid_naca4.py
```

This leaves another 16 figures, now in `outputs/grid_naca4/grid_figs`.

## 5. Simulations

```powershell
python scripts/airfoil_sim.py
Get-Content outputs\airfoil_sim\resint_final\resint_final_0.00.dat -Tail 1
```

This is the long step, with 112 runs of `asa2d`. At 0° and with 400 panels it has to give:

```
  400     0.440995514     0.437405854    -0.000173512     0.005716131     0.005542619     0.006824464    -0.018145410
```

And this command should print nothing, because there is no separation in any of the runs:

```powershell
Select-String -Path outputs\airfoil_sim\general_output\*.dat -Pattern SEPARACAO
```

## 6. Uncertainty

```powershell
python scripts/estimate_numerical_uncertainty.py
```

The script ends by printing the final table, which is also saved in `outputs/solution_verification/10_grids/postProcess/uncertainty_table.dat`. `phi` is the value with 400 panels, `phi_0` the value extrapolated to infinitely many panels and `U` the uncertainty of `phi`. In the last column, the orders with a decimal place come from the data and the others are imposed.

```
# alfa   phi           phi_0         U             U(%)     fit
# cl_circulation
 -4.00      0.008558      0.009002      0.002267     26.49     p=2
 -3.00      0.117491      0.117775      0.001286      1.09     p=2
 -2.00      0.226167      0.226537      0.001475      0.65     p=2
 -1.00      0.334221      0.333868      0.002562      0.77     p=1
  0.00      0.440996      0.439949      0.005057      1.15     p=1
  1.00      0.545988      0.544416      0.003725      0.68     p=1
  2.00      0.648103      0.646655      0.007602      1.17     p=1
# cl_pressure
 -4.00      0.005499      0.006380      0.001164     21.16     p=1.9
 -3.00      0.114323      0.115392      0.001352      1.18     p=1.5
 -2.00      0.222891      0.223562      0.000942      0.42     p=1.8
 -1.00      0.330812      0.331108      0.000526      0.16     p=2.0
  0.00      0.437406      0.437624      0.003613      0.83     p=2
  1.00      0.542139      0.541580      0.005172      0.95     p=1
  2.00      0.643862      0.643200      0.010737      1.67     p=1
# cd_total
 -4.00      0.006285      0.006004      0.000355      5.64     p=1.1
 -3.00      0.006081      0.005848      0.000303      4.98     p=1.1
 -2.00      0.005902      0.005660      0.000324      5.48     p=0.9
 -1.00      0.005709      0.005288      0.000687     12.03     p=0.6
  0.00      0.005543      0.005125      0.000654     11.81     p=0.6
  1.00      0.005514      0.005274      0.000451      8.18     p=0.9
  2.00      0.005435      0.005244      0.000584     10.75     p=1
# cd_squire_young
 -4.00      0.007258      0.007260      0.000186      2.56     p=1
 -3.00      0.007109      0.007126      0.000120      1.69     p=1
 -2.00      0.006996      0.007024      0.000267      3.81     p=0.9
 -1.00      0.006874      0.006893      0.000325      4.72     p=1.1
  0.00      0.006824      0.006865      0.000247      3.62     p=2
  1.00      0.006998      0.006953      0.000348      4.97     p=2
  2.00      0.007087      0.007082      0.000436      6.16     p=1
# cm
 -4.00      0.093934      0.094227      0.000369      0.39     p=0.8
 -3.00      0.065877      0.065970      0.000117      0.18     p=1.3
 -2.00      0.037806      0.037832      0.000035      0.09     p=1.8
 -1.00      0.009781      0.009796      0.000085      0.87     p=2
  0.00     -0.018145     -0.018166      0.000177      0.98     p=1
  1.00     -0.045896     -0.045939      0.000348      0.76     p=1
  2.00     -0.073381     -0.073465      0.000552      0.75     p=1
```

## 7. Compare the figures

The figures in `results/` are copies of the ones in `outputs/`, with the same names:

| In `results/` | Comes from `outputs/` | Script |
|---|---|---|
| `code_verification/` | `code_verification/postProcess/` | 3 |
| `code_verification/grids/` | `karman_treftz/grid_figs/` | 1 |
| `solution_verification/` | `solution_verification/10_grids/postProcess/` | 6 |
| `solution_verification/grids/` | `grid_naca4/grid_figs/` | 4 |

So the easiest check is to copy the new ones over mine and ask git what changed:

```powershell
Copy-Item outputs\code_verification\postProcess\*.png results\code_verification
Copy-Item outputs\karman_treftz\grid_figs\*.png results\code_verification\grids
Copy-Item outputs\grid_naca4\grid_figs\*.png results\solution_verification\grids
Copy-Item outputs\solution_verification\10_grids\postProcess\* results\solution_verification -Recurse -Force -Exclude *.dat
git status --short results
```

If nothing is printed, the 83 figures are identical, byte by byte. With other versions of matplotlib the files are different even when the plots are the same, because the version is written inside each PNG. In that case compare the numbers of steps 2, 3, 5 and 6, which do not depend on matplotlib. To get my figures back, use `git restore results`.

In `results/solution_verification/` the names follow a pattern:

- `<result>_convergence.png` has the result against the panel size, for the 7 angles;
- `<result>_alfa.png` has the result against the angle, with the uncertainty bars. `cl_alfa.png` and `cd_alfa.png` put the two lifts and the two drags together, and `U_alfa.png` has the uncertainty of everything in %;
- the folders have the same convergence plots one angle at a time (`m4.00` is −4°).

## If the numbers are different

1. Compare the SHA-256 of the programs with the table of step 0.
2. Run `git status --short inputs scripts`. If it prints something, a file was changed.
3. Delete `outputs/` and start again from step 1. Old files from another list of grids get mixed with the new ones.

---

Back: [How it works and how to use it](04_how_to_use.md) | [README](../README.md)
