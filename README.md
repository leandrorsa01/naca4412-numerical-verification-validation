# NACA 4412 — Verification, Validation & Numerical Uncertainty

Lift, drag and pitching moment of the **NACA 4412** airfoil at **Re = 9×10⁶**, for angles of attack from −4° to 2°, calculated with a panel method coupled to a boundary layer.

A program always gives a number. This project is about knowing how much that number is worth. I first test the code on a case with an exact solution, and then estimate the numerical error of each coefficient by refining the grid, so that every result comes as *value ± U*. The approach follows ASME V&V 20.

> Course project — Aerodynamics II, Instituto Superior Técnico, 2026/27.

<p align="center">
  <img src="results/solution_verification/cl_alfa.png" width="49%" alt="Lift coefficient against angle of attack, with uncertainty bars">
  <img src="results/solution_verification/cd_alfa.png" width="49%" alt="Drag coefficient against angle of attack, with uncertainty bars">
</p>
<p align="center"><em>Lift and drag with 400 panels. The bars are the numerical uncertainty, and in the lift they are not much bigger than the symbols.</em></p>

## Results so far

- **The code converges to the exact solution.** The error of the geometry falls with order $p = 2.00$, and the errors of the pressure, the lift and the drag with $p$ between 1.0 and 1.3, as a first-order panel method should.
- **Lift and moment are well resolved.** With 400 panels the uncertainty is below 1.7 % for the lift, from −3° up, and below 1 % for the moment.
- **Drag is the difficult one.** The uncertainty goes from 5 to 12 % when pressure and friction are integrated, and from 1.7 to 6.2 % with the Squire-Young formula. The gap between the two values is larger than both uncertainties together, so more panels will not close it.

## The model

`asa2d` is a first-order panel method, with constant sources on flat panels and vortices along the camber line, coupled to an integral boundary layer: Thwaites while the flow is laminar, Head when it is turbulent, and transition at a single point. The grids of the NACA 4412 come directly from the formula of the 4-digit airfoils.

More in [Theory](docs/01_theory.md).

## Step by step

### 1. Is the code right?

An error can only be measured where the exact answer is known, and for the NACA 4412 it is not. So I start with an airfoil that does have an exact potential-flow solution: a Kármán-Trefftz airfoil with camber, thickness and trailing-edge angle close to the ones of the 4412. An easier shape would say less about the case that matters.

`asa2d` runs without boundary layer on 16 grids, from 50 to 400 panels, and each result is compared with the exact one. The geometry goes first, because the flow cannot be better than the airfoil it sees. Then come the pressure, the lift and the drag.

<p align="center">
  <img src="results/code_verification/geometric_error_order.png" width="49%" alt="Geometric error against panel size, with p = 2.00">
  <img src="results/code_verification/discretization_error_order.png" width="49%" alt="Error of pressure, lift and drag against panel size, with p between 1.02 and 1.27">
</p>
<p align="center"><em>Error of the geometry (left) and of the flow (right) against the size of the panels. The finest grid is r = 1.</em></p>

Flat panels should give second order in the geometry, and constant sources first order in the flow. That is what comes out, so the code can now be used where the answer is not known.

More in [Code verification](docs/02_code_verification.md).

### 2. How large is the error on the NACA 4412?

Now the boundary layer is on, and `asa2d` runs on 16 grids and 7 angles, 112 runs in total. The range stops at 2° because at 3° the three finest grids already show turbulent separation, and those are the ones that count most in what comes next.

Without an exact solution, the error has to be estimated from the way each result changes with the grid. For each coefficient and each angle I fit $\phi_i = \phi_0 + a h_i^p$ to the 10 finest grids (method of Eça & Hoekstra). The curve shows where the result is going as the panels get smaller, and the scatter around it shows how far it can be trusted. The two together give the uncertainty $U$.

<p align="center">
  <img src="results/solution_verification/cd_total_convergence.png" width="49%" alt="Drag coefficient against panel size for the seven angles, with the fitted curves">
  <img src="results/solution_verification/U_alfa.png" width="49%" alt="Relative uncertainty of the five results against angle of attack">
</p>
<p align="center"><em>Fits of the drag from pressure and friction (left) and uncertainty of all the results (right).</em></p>

| Result | $U$ with 400 panels |
|---|---|
| $C_l$, from the circulation | 0.7 to 1.2 % |
| $C_l$, from the pressure | 0.2 to 1.7 % |
| $C_d$, pressure + friction | 5.0 to 12.0 % |
| $C_d$, Squire-Young | 1.7 to 6.2 % |
| $C_m$ | 0.1 to 1.0 % |

The lift at −4° is not in these ranges. There $C_l$ is almost zero and the percentage goes above 20 %, although $U$ itself is only 0.001 to 0.002.

More in [Solution verification](docs/03_solution_verification.md).

## How to run

It needs Windows, Python 3.9 or newer and the programs of the course (`asa2d` and the others are `.exe` files). They are not mine to share, so they are not here: they go in a folder called `bin` at the root of the repository.

```powershell
git clone https://github.com/leandrorsa01/naca4412-numerical-verification-validation.git
cd naca4412-numerical-verification-validation
pip install numpy matplotlib

# code verification
python scripts/karman_treftz.py
python scripts/code_verification_karman_treftz.py
python scripts/code_verification_postProcess.py

# solution verification
python scripts/grid_naca4.py
python scripts/airfoil_sim.py                       # around 8 minutes
python scripts/estimate_numerical_uncertainty.py
```

If Windows does not find `python`, use `py`. Everything is saved in `outputs/`. The full list of programs, the format of the input files and how to change the case are in [How it works and how to use it](docs/04_how_to_use.md). To get my results digit by digit, follow [Reproduce my results](docs/05_reproduce_results.md).

## Repository structure

```
├── docs/        documentation
├── inputs/      airfoils and list of grids
├── results/     figures made by the scripts, for each step
│   ├── code_verification/
│   └── solution_verification/
├── scripts/
│   ├── karman_treftz.py                      Kármán-Trefftz grids
│   ├── code_verification_karman_treftz.py    exact solution and asa2d on the same grids
│   ├── code_verification_postProcess.py      errors and order of convergence
│   ├── grid_naca4.py                         NACA 4412 grids
│   ├── airfoil_sim.py                        asa2d on every grid and every angle
│   └── estimate_numerical_uncertainty.py     uncertainty, figures and final table
├── bin/         programs of the course (not in the repository)
└── outputs/     everything the scripts save (not in the repository)
```

## Documentation

1. [Theory](docs/01_theory.md): what is being checked, the flow model and how the uncertainty is estimated
2. [Code verification](docs/02_code_verification.md): the test with the exact solution
3. [Solution verification](docs/03_solution_verification.md): the NACA 4412 and the uncertainty of each coefficient
4. [How it works and how to use it](docs/04_how_to_use.md): programs, scripts, input files and how to change the case
5. [Reproduce my results](docs/05_reproduce_results.md): versions, commands and the numbers to expect at each step

## Status

- [X] Code verification
- [X] Solution verification
- [ ] Validation
- [ ] Presentation

## References

- Abbott, von Doenhoff & Stivers, *Summary of Airfoil Data*, [NACA Report 824](https://ntrs.nasa.gov/citations/19930090976), 1945.
- Eça & Hoekstra, "A procedure for the estimation of the numerical uncertainty of CFD calculations based on grid refinement studies", *J. Comput. Phys.* 262, 104–130, 2014. [doi:10.1016/j.jcp.2014.01.006](https://doi.org/10.1016/j.jcp.2014.01.006)
- ASME V&V 20-2009, *Standard for Verification and Validation in Computational Fluid Dynamics and Heat Transfer*.
- *Numerical Calculation of the Aerodynamic Characteristics of an Airfoil*, course manual, Aerodynamics II, Instituto Superior Técnico.

## Author

Leandro Sá
