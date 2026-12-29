# Code verification

**Does `asa2d` solve the potential-flow equations correctly?**

To answer this I have to measure an error, so I need a case where the exact solution is known.

## The test case

The NACA 4412 has no exact solution. The Kármán-Trefftz airfoils do, and their shape can be adjusted with three parameters. The order of convergence should not depend on the shape, but the size of the error does, so I looked for an airfoil as demanding as the one I want to study. With $\beta = 4.5^\circ$, $\varepsilon = 0.07$ and $\tau = 1.91$ it comes out like this:

| | Kármán-Trefftz | NACA 4412 |
|---|---|---|
| Camber | 3.8 % | 4 % |
| Thickness | 14.4 % | 12 % |
| Trailing-edge angle | 16.2° | 16° |

<p align="center">
  <img src="../results/code_verification/grids/kt_b4.5_e0.07_t1.91_50.png" width="90%" alt="Kármán-Trefftz airfoil with 50 panels">
</p>
<p align="center"><em>The test airfoil on the coarsest grid, with 50 panels.</em></p>

The calculation has no boundary layer (`ITRT = -1`), because potential flow is what the exact solution describes. The angle of attack is 0°, where the camber already gives $C_l = 0.551$. It is repeated on 16 grids, from 50 to 400 panels.

## Step by step

1. `karman_treftz.py` generates the 16 grids and draws them, so that I can look at the geometry before using it.
2. `code_verification_karman_treftz.py` gets the exact solution for the panels of each grid and runs `asa2d` on the same grids.
3. `code_verification_postProcess.py` compares the two, panel by panel, and fits the order of convergence.

## First the geometry

The flow cannot be better than the airfoil it sees, so the geometry comes first. For each panel, the error $e_g$ is the distance between its middle point, where `asa2d` imposes the flow condition, and the corresponding point on the real airfoil.

<p align="center">
  <img src="../results/code_verification/geometric_error_xc.png" width="49%" alt="Geometric error along the upper surface for 50, 100 and 200 panels">
  <img src="../results/code_verification/geometric_error_order.png" width="49%" alt="Geometric error against panel size, both norms with p = 2.00">
</p>
<p align="center"><em>Geometric error along the upper surface (left) and its order of convergence (right).</em></p>

The error is largest around the middle of the chord, where the panels are longest, and it drops to a quarter every time the number of panels doubles. The fit over the 16 grids gives $p = 2.00$ in both norms, which is what flat panels should give.

## Then the flow

The pressure, the lift and the drag are compared with the exact values. For the lift it is $C_l = 0.5510$. For the drag it is zero, because there is no drag in potential flow, so everything that `asa2d` gives is error.

<p align="center">
  <img src="../results/code_verification/discretization_error_order.png" width="65%" alt="Error of the pressure, lift and drag coefficients against panel size, with the order of convergence of each one">
</p>
<p align="center"><em>Error of the flow results. The norms of the pressure use the points with x/c &lt; 0.99 and the lines are fitted to r ≤ 2.5.</em></p>

| Error | 50 panels | 100 | 200 | 400 | $p$ |
|---|---|---|---|---|---|
| Geometry, $L_\infty$ | 5.9e-4 | 1.5e-4 | 3.7e-5 | 9.2e-6 | 2.00 |
| Geometry, $L_2$ | 2.7e-4 | 6.8e-5 | 1.7e-5 | 4.2e-6 | 2.00 |
| $C_p$, $L_\infty$ | 3.7e-2 | 1.5e-2 | 6.4e-3 | 3.2e-3 | 1.15 |
| $C_p$, $L_2$ | 1.4e-2 | 6.3e-3 | 2.9e-3 | 1.3e-3 | 1.11 |
| $C_l$ (circulation) | 3.3e-3 | 1.1e-3 | 4.1e-4 | 1.8e-4 | 1.27 |
| $C_l$ (pressure) | 1.5e-2 | 6.9e-3 | 3.3e-3 | 1.6e-3 | 1.03 |
| $C_d$ | 1.3e-3 | 6.8e-4 | 3.4e-4 | 1.7e-4 | 1.02 |

All of them go to zero with $p$ close to 1, as expected from sources that are constant on each panel. Three details behind these numbers:

- **Only the 8 finest grids are in the fit** ($r \le 2.5$, from 160 panels up). The points of the coarse grids leave the straight line, mainly in $L_\infty$ and in the $C_l$ from the circulation. They are still in the plot, but the order is about what happens when $h$ goes to zero.
- **The norms of the pressure leave out the last 1 % of the chord.** `asa2d` applies the Kutta condition by giving the same pressure to the two panels at the trailing edge, and in the exact solution those two values are not equal. On the finest grids the maximum error ends up there and stops following the others. With all the points $L_\infty$ gives $p = 0.55$, while $L_2$ barely changes (1.04 instead of 1.11), so the problem is local. $C_l$ and $C_d$ always use the whole airfoil.
- **The lift from the circulation is the most accurate**, with an error of 0.03 % on the finest grid against 0.30 % from the pressure. Its $p = 1.27$ is still on the way to 1: with only the 4 finest grids it drops to 1.16.

## What this shows

The geometry converges with second order and the flow with first order, which is what the method promises. I found no sign of a mistake in the potential-flow part of `asa2d`, so I can use it on the NACA 4412.

There is one limit to keep in mind. This test says nothing about the boundary layer, because there is no exact solution for the two parts together.

---

Back: [Theory](01_theory.md) | Next: [Solution verification](03_solution_verification.md)
