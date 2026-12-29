# Theory

This page has the minimum needed to follow the rest of the work: what is being checked, what the solver does, and how the error is measured or estimated. The references are in the [README](../README.md#references).

## Two questions before trusting a number

A coefficient that comes out of a program carries errors from several places at once. The ASME V&V 20 approach is to look at them one at a time:

- **Code verification.** Does the program solve its own equations correctly? This needs a case with an exact solution, because only there can the error be measured.
- **Solution verification.** In the case I am really interested in there is no exact solution. The error can only be estimated, so the answer is not a number but an interval, $\phi \pm U$.

Both are about the equations of the model. Neither says how close those equations are to a real airfoil. That is a different question, and it only makes sense to ask it once the numerical error is known.

## Discretization error

The airfoil is replaced by $N$ flat panels, and the flow equations are only imposed at the middle of each one. The difference to the exact solution of the same equations is the discretization error (round-off is assumed to be negligible next to it). On a fine enough grid it behaves like a power of the panel size $h$:

```math
e(\phi) = \phi - \phi_{\text{exact}} \approx a\,h^{p}
```

Here $\phi$ is any result ($C_l$, $C_d$, ...), $a$ is a constant and $p$ is the **order of convergence**. On logarithmic axes this is a straight line with slope $p$, so there are two things to check: the error has to go to zero, and it has to do so with the slope that the method promises.

Only the ratio between panel sizes matters, so all the plots use

```math
r_i = \frac{h_i}{h_1} = \frac{N_1}{N_i}
```

where grid 1 is the finest one, with 400 panels. This means that $r = 1$ is the finest grid and $r = 8$ the coarsest, with 50 panels. It works because the grids are geometrically similar: the nodes always follow the same distribution, and the 51 nodes of the coarsest grid are also nodes of the grids with 100, 200 and 400 panels.

When the error changes along the airfoil, as it does with the pressure, I look at it with two norms:

```math
L_\infty = \max_i \lvert e_i \rvert
\qquad\qquad
L_2 = \sqrt{\frac{1}{N}\sum_{i=1}^{N} e_i^{2}}
```

$L_\infty$ is the worst point and $L_2$ is an average over all of them. When the two behave differently, the problem is local.

## The flow model

`asa2d` calculates the steady, incompressible flow around an airfoil with a panel method and a boundary layer that influence each other (weak viscous-inviscid interaction):

1. **Potential flow.** Each panel has a source of constant strength, and a distribution of vortices along the camber line gives the lift. The sources come from imposing that no flow crosses the middle of each panel, and the circulation comes from the Kutta condition at the trailing edge.
2. **Boundary layer.** With the pressure of step 1, the boundary layer is calculated on each side of the airfoil, from the stagnation point to the trailing edge. It uses Thwaites' method while the flow is laminar and Head's method when it is turbulent. Transition happens at a single point, predicted by an empirical correlation between the shape factor $H$ and $Re_x$.
3. **Potential flow with the boundary layer.** The boundary layer pushes the outer flow away from the wall by its displacement thickness $\delta^{\ast}$. This goes in as a small blowing velocity through the panels, and the pressure is calculated again. The influence of the wake is neglected.

This already says what to expect from the grid refinement. The distance between a flat panel and the curve it replaces is proportional to $h^2$, so the geometry should converge with $p = 2$. The sources are constant on each panel, which makes the method first order, so the flow should converge with $p$ close to 1.

The results I follow are:

| Result | Where it comes from |
|---|---|
| $C_l$ (circulation) | total circulation, $C_l = 2\Gamma/(V_\infty c)$ |
| $C_l$ (pressure) | integral of the pressure over the panels |
| $C_d$ ($\delta^{\ast}+\tau_w$) | integral of the pressure, with the displacement effect, plus integral of the friction |
| $C_d$ (Squire-Young) | state of the boundary layer at the trailing edge |
| $C_m$ | integral of the pressure, about mid-chord |

Lift and drag come out in two different ways, so the gap between the two values is one more check on the results. The Squire-Young formula uses the momentum thickness $\theta$, the shape factor $H$ and the outer velocity $V$ at the trailing edge, and adds the two sides of the airfoil:

```math
C_d = \sum_{\text{sides}} 2\,\frac{\theta_{te}}{c}\left(\frac{V_{te}}{V_\infty}\right)^{(H_{te}+5)/2}
```

One detail about the moment: in `asa2d`, $C_m$ is positive when it pushes the nose down, which is the opposite of the usual convention.

## Kármán-Trefftz airfoils

The potential flow around a circular cylinder with circulation has an exact solution. The Kármán-Trefftz transformation turns the circle into an airfoil, and the exact solution goes with it:

```math
\frac{z-\tau b}{z+\tau b} = \left(\frac{\zeta-b}{\zeta+b}\right)^{\tau}
```

The circle is in the plane $\zeta$ and the airfoil in the plane $z$. The circle passes through the point $\zeta = b$, which becomes the trailing edge. Three parameters define the shape:

| Parameter | What it changes | Effect on the airfoil |
|---|---|---|
| $\varepsilon$ | horizontal position of the centre of the circle | thickness |
| $\beta$ | vertical position of the centre of the circle | camber |
| $\tau$ | exponent of the transformation | trailing-edge angle, $(2-\tau)\cdot 180^\circ$ |

With $\tau = 2$ the trailing edge is a cusp and the result is a Joukowski airfoil.

## Uncertainty without an exact solution

On the NACA 4412 all I have is the same coefficient on several grids. The procedure of Eça & Hoekstra, used here through `Estimate_numerical_uncertainty`, fits the curve

```math
\phi_i = \phi_0 + a\,h_i^{p}
```

to those values with least squares. $\phi_0$ is the estimate of the result with infinitely many panels, and $\delta = a h_1^{p}$ is the estimate of the error on the finest grid. The curve has three unknowns, so with three grids it would pass through all the points and hide any scatter. That is why the procedure asks for at least four.

If $p$ comes out between 0.5 and 2.05 it is accepted. If not, it is imposed: $p = 1$, $p = 2$ or a sum of the two terms.

The error is then turned into an uncertainty with a safety factor $F_s$ and the standard deviation of the fit, $\sigma$. What decides between the two formulas is how $\sigma$ compares with the average change from one grid to the next, $\Delta_\phi = (\phi_{\max}-\phi_{\min})/(n_g-1)$, where $n_g$ is the number of grids.

For well-behaved data, $\sigma < \Delta_\phi$:

```math
U = F_s\,\lvert\delta\rvert + \sigma + \lvert\phi_1-\phi_{\text{fit}}\rvert
```

For noisy data, $\sigma \ge \Delta_\phi$:

```math
U = 3\,\frac{\sigma}{\Delta_\phi}\left(\lvert\delta\rvert + \sigma + \lvert\phi_1-\phi_{\text{fit}}\rvert\right)
```

$F_s$ is 1.25 for a clean fit and grows up to 3 as the scatter gets closer to $\Delta_\phi$. The interval $\phi_1 \pm U$ should then contain the exact solution of the equations with 95 % confidence.

---

Next: [Code verification](02_code_verification.md)
