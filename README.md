# NACA 4412 — Verification, Validation & Numerical Uncertainty

Numerical calculation of the aerodynamic coefficients of the **NACA 4412** airfoil
at **Re = 3×10⁶**, following the ASME V&V 20 philosophy: code verification,
solution verification and validation against wind-tunnel data.

> Course project — Aerodynamics II, Instituto Superior Técnico, 2026/27.

## Goals
- **Code verification:** show that the discretization error → 0 as the grid is
  refined, and measure the observed order of convergence *p*, using the
  Karman–Trefftz airfoil (exact potential-flow solution).
- **Solution verification:** estimate the numerical uncertainty *U_num* of
  C_l, C_d and C_m for each angle of attack (least-squares power-law fits,
  Eça & Hoekstra method).
- **Validation:** compare with NACA Report 824 experiments and estimate the
  modelling error, given *U_val = √(U_num² + U_input² + U_D²)*.

## Model
- `asa2d`: first-order panel method (sources + vortices on the camber line)
  coupled with an integral boundary layer (Thwaites laminar, Head turbulent,
  instantaneous transition).
- Grids: `grid_naca4` (analytic NACA 4-digit geometry), 50–400 panels.

## Repository structure


## How to run


## Status
- [ ] Code verification
- [ ] Solution verification
- [ ] Validation
- [ ] Presentation

## References
- Abbott, von Doenhoff & Stivers, *NACA Report 824*, 1945.
- Eça & Hoekstra, "A procedure for the estimation of the numerical
  uncertainty of CFD calculations based on grid refinement studies",
  *J. Comput. Phys.*, 2014.
- ASME V&V 20-2009, *Standard for Verification and Validation in CFD and Heat Transfer*.

## Author
Leandro Sá 