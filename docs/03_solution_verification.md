# Solution verification

**How large is the numerical error in the coefficients of the NACA 4412?**

The code passed the test with an exact solution. Now comes the case I want to study, where the exact solution is not known and the error has to be estimated.

## The case

| | |
|---|---|
| Airfoil | NACA 4412 |
| Reynolds number | 9×10⁶ |
| Angle of attack | −4° to 2°, every 1° |
| Boundary layer | on, with transition predicted by `asa2d` (`ITRT = 0`) |
| Grids | 16, from 50 to 400 panels |
| Runs | 16 grids × 7 angles = 112 |

**Reynolds number.** It is one of the values at which NACA tested this airfoil (Report 824).

**Geometry.** The NACA 4-digit airfoils have a formula, so the grids come directly from it (`grid_naca4`) and not from a curve fitted to a table of points. All of them describe the same airfoil, and only the number of panels changes. The formula leaves the trailing edge slightly open, with a gap of 0.25 % of the chord, and this gap is the same in the 16 grids.

**Angles of attack.** The range starts at −4°, where the lift is almost zero, and stops at 2°. In the 112 runs there is not a single separation warning. At 3° the grids with 320, 360 and 400 panels already warn of turbulent separation on the upper surface, and these are the grids that count most for the uncertainty.

## Step by step

1. `grid_naca4.py` generates the 16 grids and draws them.
2. `airfoil_sim.py` runs `asa2d` on every grid and every angle.
3. `estimate_numerical_uncertainty.py` fits the curve $\phi_i = \phi_0 + a h_i^p$ to each coefficient at each angle, gets the uncertainty $U$ and makes the figures and the final table.

The fits use the 10 finest grids, from 120 to 400 panels. The method needs at least 4, but the results have some scatter, and more points make the fit less dependent on any one of them. The 6 coarsest grids stay out, because in the code verification those were the ones furthest from the straight line.

## Results

Values on the finest grid, with 400 panels, and their numerical uncertainty:

| $\alpha$ | $C_l$ (circulation) | $C_l$ (pressure) | $C_d$ ($\delta^{\ast}+\tau_w$) | $C_d$ (Squire-Young) | $C_m$ |
|---|---|---|---|---|---|
| −4° | 0.0086 ± 0.0023 | 0.0055 ± 0.0012 | 0.00628 ± 0.00035 | 0.00726 ± 0.00019 | 0.09393 ± 0.00037 |
| −3° | 0.1175 ± 0.0013 | 0.1143 ± 0.0014 | 0.00608 ± 0.00030 | 0.00711 ± 0.00012 | 0.06588 ± 0.00012 |
| −2° | 0.2262 ± 0.0015 | 0.2229 ± 0.0009 | 0.00590 ± 0.00032 | 0.00700 ± 0.00027 | 0.03781 ± 0.00003 |
| −1° | 0.3342 ± 0.0026 | 0.3308 ± 0.0005 | 0.00571 ± 0.00069 | 0.00687 ± 0.00032 | 0.00978 ± 0.00009 |
| 0° | 0.4410 ± 0.0051 | 0.4374 ± 0.0036 | 0.00554 ± 0.00065 | 0.00682 ± 0.00025 | −0.01815 ± 0.00018 |
| 1° | 0.5460 ± 0.0037 | 0.5421 ± 0.0052 | 0.00551 ± 0.00045 | 0.00700 ± 0.00035 | −0.04590 ± 0.00035 |
| 2° | 0.6481 ± 0.0076 | 0.6439 ± 0.0107 | 0.00543 ± 0.00058 | 0.00709 ± 0.00044 | −0.07338 ± 0.00055 |

The moment is about mid-chord and positive when it pushes the nose down. The table with all the digits is in [Reproduce my results](05_reproduce_results.md#6-uncertainty).

<p align="center">
  <img src="../results/solution_verification/U_alfa.png" width="65%" alt="Relative uncertainty of the five results against angle of attack">
</p>
<p align="center"><em>Uncertainty of each result, in percentage of its own value.</em></p>

## Lift and moment

<p align="center">
  <img src="../results/solution_verification/cl_pressure_convergence.png" width="49%" alt="Lift coefficient against panel size for the seven angles">
  <img src="../results/solution_verification/cl_alfa.png" width="49%" alt="Lift coefficient against angle of attack with uncertainty bars">
</p>

These are the easy ones. The lift is almost flat when the grid changes, it grows about 0.107 per degree, and its uncertainty stays between 0.2 and 1.7 % from −3° up. The moment stays below 1 % at every angle.

At −4° the percentage goes above 20 %, but this says more about the lift than about the error. There $C_l$ is almost zero, so any small difference looks large next to it. The uncertainty itself is 0.001 to 0.002, which is within what the other angles give.

The two ways of calculating the lift agree to between 0.003 and 0.004 at all the angles.

## Drag

<p align="center">
  <img src="../results/solution_verification/cd_total_convergence.png" width="49%" alt="Drag from pressure and friction against panel size for the seven angles">
  <img src="../results/solution_verification/cd_alfa.png" width="49%" alt="Both drag coefficients against angle of attack with uncertainty bars">
</p>

The drag is a very small number, between 0.005 and 0.007, and it is much harder to get right.

**Pressure plus friction** ($\delta^{\ast}+\tau_w$ in the figures). The uncertainty is between 5 and 12 %, and almost all of it comes from the pressure. The pressure drag is what is left after the forces on the front and on the back of the airfoil almost cancel out, so small errors on each panel weigh a lot. Over the 10 finest grids it changes by 4 to 8×10⁻⁴, while the friction changes by 1×10⁻⁴ or less.

**Squire-Young.** This formula only looks at the boundary layer at the trailing edge and does not integrate the pressure. It hardly depends on the grid, and the uncertainty drops to between 1.7 and 6.2 %. What is left is mostly scatter, and it comes from the transition point. The position predicted by `asa2d` does not move smoothly from grid to grid, it jumps. At 2°, for example, it goes back and forth between 20 and 23 % of the chord on the upper surface.

**The gap between the two.** Squire-Young always gives more drag, by 0.0010 to 0.0017, and at every angle this is more than the two uncertainties added together. So the grid does not explain it, and using more panels will not close it. It comes from the model. The pressure part of the drag points the same way: on the finest grid it is slightly negative from −1° up (−0.6 to −3.4×10⁻⁴), which has no physical meaning, and refining the grid makes it more negative, not less.

## How good the fits are

An uncertainty is only as good as the fit behind it, so these are the numbers for the 35 fits (5 results × 7 angles):

- in 15 of them the order $p$ comes from the data, with values between 0.6 and 2.0. In the other 20 it had to be imposed (1 or 2);
- 19 are marked as noisy by the program. All the Squire-Young fits are in this group, and none of the pressure plus friction ones.

In the noisy cases the safety factor goes up to 3 and $U$ grows with the scatter, so when the data is not clear the interval gets wider.

The number of grids in the fit is also a choice, so it is worth changing it to see what happens. With only the 6 finest grids the individual uncertainties go up or down, some of them by a factor of 4, but the picture is the same: below 1.5 % for the lift from −3° up, below 1 % for the moment, and between 3 and 14 % for the drag from pressure and friction.

## What this shows

With 400 panels the numerical uncertainty is about 1 % for the lift (away from zero lift) and for the moment, and up to 12 % for the drag. For the lift there is little to gain from finer grids. For the drag, the formula used to calculate it matters more than the number of panels.

---

Back: [Code verification](02_code_verification.md) | Next: [How it works and how to use it](04_how_to_use.md)
