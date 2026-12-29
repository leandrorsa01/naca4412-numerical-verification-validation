# How it works and how to use it

This page explains what each part of the repository does and how to change the case. To get exactly the same results as me, follow [Reproduce my results](05_reproduce_results.md) instead.

## What you need

- **Windows.** The course programs are `.exe` files and the scripts call them directly.
- **Python 3.9 or newer** (I use 3.13), with two packages:

```powershell
pip install numpy matplotlib
```

- **The course programs**, in a folder called `bin` at the root of the repository. They are given to the students of Aerodynamics II (Instituto Superior Técnico) on the course page. They are not mine to share, so they are not in the repository.

| Program | What it does |
|---|---|
| `karman_treftz.exe` | grids of Kármán-Trefftz airfoils |
| `solution_karman_treftz.exe` | exact pressure and lift of those airfoils |
| `grid_naca4.exe` | grids of NACA 4-digit airfoils |
| `asa2d.exe` | flow solver, a panel method with boundary layer |
| `Estimate_numerical_uncertainty.exe` | least-squares fits and uncertainty |

## How the scripts work

Each script does one step: it reads the input file or the results of a previous step, runs the program it needs and saves everything in `outputs/`. They find the folders from their own location, so it does not matter where they are called from.

1. **`karman_treftz.py`** reads `inputs/karman_treftz.in`, runs `karman_treftz.exe` and saves the 16 grids and their figures in `karman_treftz/`.
2. **`code_verification_karman_treftz.py`** reads the same input file, runs `solution_karman_treftz.exe` for the exact solution and `asa2d.exe` on the same grids, and saves both in `code_verification/`.
3. **`code_verification_postProcess.py`** reads the results of 2 and saves the 3 figures with the errors in `code_verification/postProcess/`.
4. **`grid_naca4.py`** reads `inputs/grid_naca4.in`, runs `grid_naca4.exe` and saves the 16 grids and their figures in `grid_naca4/`.
5. **`airfoil_sim.py`** reads the same input file, runs `asa2d.exe` on the 16 grids and 7 angles, and saves the results in `airfoil_sim/`, with one folder for each type of file.
6. **`estimate_numerical_uncertainty.py`** reads the coefficients of 5, runs `Estimate_numerical_uncertainty.exe` for each angle and saves everything in `solution_verification/10_grids/`, with the figures and the final table in `postProcess/`.

Scripts 1 and 4 are there to look at the grids before using them. Scripts 2 and 5 generate their own copy, so they do not depend on 1 and 4, but 3 needs the results of 2, and 6 needs the results of 5.

Number 5 is the long one, around 8 minutes. Each of the others takes less than half a minute.

The programs were made to be used by hand, with questions in the terminal. The scripts answer them, so there is nothing to type, but the questions still show up on the screen.

## Input files

There is one file for each airfoil, with one value per line. The comments below are only an explanation, they cannot be in the file.

`inputs/karman_treftz.in`

```
4.5          beta, in degrees (camber)
0.07         epsilon (thickness)
1.91         tau (trailing-edge angle, (2 - tau) x 180 degrees)
51           number of nodes of the first grid: panels + 1, always odd
kt_51        name of the grid
1            1 = there is another grid, 0 = this is the last one
61
kt_61
1
...
401
kt_401
0
```

`inputs/grid_naca4.in`

```
4            maximum camber, in % of the chord
4            position of the maximum camber, in tenths of the chord
12           maximum thickness, in % of the chord
51           from here on it is the same as above
naca4412_51
1
...
```

The same file is used for the grids and for the simulations, so the list of grids only has to be changed in one place.

## Settings

The values that define the case are at the top of the scripts:

| Script | Variable | Value | Meaning |
|---|---|---|---|
| `code_verification_karman_treftz.py` | `alfa` | `0.0` | angle of attack of the test, in degrees |
| | `ITRT` | `-1` | potential flow only |
| `airfoil_sim.py` | `alfa` | `[-4, ..., 2]` | angles of attack, in degrees |
| | `ITRT` | `0` | boundary layer with predicted transition |
| | `Re` | `9e6` | Reynolds number |
| `estimate_numerical_uncertainty.py` | `alfa_list` | `['m4.00', ..., '2.00']` | the same angles, written as in the names of the files (`m` is the minus sign) |
| | `number_grids` | `'10'` | how many grids go into the fits, starting from the finest (at least 4) |

`ITRT` tells `asa2d` how to deal with transition:

| `ITRT` | Transition |
|---|---|
| −1 | no boundary layer, potential flow only |
| 0 | predicted from $H$ and $Re_x$ |
| 1 | predicted from $Re_x$ and $Re_\theta$ |
| 2, 3, 4 | imposed on the upper surface, on the lower surface or on both |

With 2, 3 and 4 the program also needs the position of the transition, in % of the chord, and the scripts do not write that line yet.

## Results worth opening

Everything is in text files. The most useful ones, inside `outputs/`:

| File | What is inside, column by column |
|---|---|
| `airfoil_sim/resint_final/resint_final_<angle>.dat` | panels, $C_l$ (circulation), $C_l$ (pressure), $C_d$ from pressure, $C_d$ from friction, sum of the two, $C_d$ (Squire-Young), $C_m$ |
| `airfoil_sim/resloc_final/resloc_final_<angle>.dat` | panels, minimum $C_p$, its position, stagnation point, transition on the lower surface, transition on the upper surface (positions in % of the chord) |
| `airfoil_sim/panel/panel_<angle>_<panels>.dat` | $x/c$, $y/c$, $-C_p$ and blowing velocity on each panel, without and with the boundary layer |
| `airfoil_sim/camlim/camlim_<angle>_<panels>.dat` | boundary layer on each side: $s/c$, $C_f$, $\delta^{\ast}$, $\theta$, $H$ |
| `airfoil_sim/general_output/general_output_<panels>.dat` | log of the runs, including the separation warnings |
| `solution_verification/10_grids/alfa_<angle>/report_std.out` | details of each fit: order, safety factor, uncertainty |
| `solution_verification/10_grids/postProcess/uncertainty_table.dat` | final table |

## Changing the case

**Other angles of attack.** Change `alfa` in `airfoil_sim.py` and `alfa_list` in `estimate_numerical_uncertainty.py`, always both. The figures with all the angles have 7 symbols (`alfa_markers`), so with more than 7 angles some symbols have to be added, otherwise the last angles do not appear.

After the runs, and before using the results, check if there was separation:

```powershell
Select-String -Path outputs\airfoil_sim\general_output\*.dat -Pattern SEPARACAO
```

- If nothing comes out, there was no separation.
- `APESAR DE TER OCORRIDO SEPARACAO ...` means that `asa2d` found separation but carried on. There is a result, to be used with care.
- `SEPARACAO DE CAMADA LIMITE TURBULENTA` alone means that the boundary layer could not be finished. That grid has no line in `resint_final`.

For the NACA 4412 at this Reynolds number and with 400 panels, the first message already appears at 3° and the second one at 3.5°.

**Another Reynolds number.** Change `Re` in `airfoil_sim.py`.

**Another NACA 4-digit airfoil.** Change the first three lines of `inputs/grid_naca4.in` and the names of the grids.

**Other grids.** Add or remove blocks in the input files. The number of nodes has to be odd. The course manual says that a grid with 501 nodes cannot be used with `asa2d`, and mine stop at 401. Before running again, delete the old folder in `outputs/`, because `code_verification_postProcess.py` uses every file it finds there. That script also needs the grids with 50, 100 and 200 panels, which are the ones in its first figure, and the figures of step 6 always draw the 10 finest grids, so there should be at least 10.

**Another angle in the code verification.** `code_verification_postProcess.py` has the names of the files written for 0°, so they have to be changed together with `alfa`.

**Another number of grids in the fits.** Change `number_grids`. The results go to a new folder (`6_grids`, for example), so nothing is lost and the two can be compared.

## If something fails

| What happens | Why |
|---|---|
| `Python was not found` | Windows is opening the shortcut to the Store. Use `py` instead of `python`. |
| `FileNotFoundError: [WinError 2]` | a program is missing in `bin` |
| `FileNotFoundError` with the name of a `.dat` file | the previous step was not run |
| `ValueError: 50 is not in list` | step 3 did not find the results of step 2, or the grid with 50 panels is missing |
| `CalledProcessError` | the program stopped halfway. With `asa2d` it can happen when there is strong separation, so try a smaller angle |

---

Back: [Solution verification](03_solution_verification.md) | Next: [Reproduce my results](05_reproduce_results.md)
