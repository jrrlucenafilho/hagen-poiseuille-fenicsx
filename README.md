# Hagen-Poiseuille flow in a circular tube

Finite element solution of pressure-driven laminar flow in FEniCSx, checked against the exact parabolic profile.

<p align="center">
  <img src="figuras/hagen_poiseuille.gif" alt="Particles carried along a tube, faster on the axis than near the wall" width="900">
</p>
<p align="center"><sub>Particles move with the local velocity, so the streaks are long on the axis and short at the wall.</sub></p>

## What this is

Course project for Fluid Mechanics at UFPB. We solve the steady, fully developed flow of a Newtonian fluid in a straight circular tube with Lagrange P1 and P2 elements, then compare the result with the analytical solution.

The parabola itself is easy. What makes the exercise worth doing is watching the error under refinement and finding the case where P2 becomes exact.

## Problem setup

<p align="center">
  <img src="figuras/esquema_hp.png" alt="Tube geometry with the parabolic profile, the pressure gradient and a cross-section speed map" width="980">
</p>
<p align="center"><sub>The tube and the variables. The right panel maps v(r)/v_max across a section.</sub></p>

A tube of radius $a = 5$ mm and length $l = 0.10$ m carries water ($\eta = 10^{-3}$ Pa·s, $\rho = 10^3$ kg/m³) under a pressure drop $\Delta p = 2$ Pa. The flow is axisymmetric and fully developed, so the velocity has a single axial component that depends only on $r$:

$$
v = v(r), \qquad G = \frac{p_1 - p_2}{l}.
$$

With no slip at the wall and symmetry on the axis, the momentum balance gives

$$
v(r) = \frac{G}{4\eta}\left(a^2 - r^2\right),
\qquad
Q = \frac{\pi a^4 G}{8\eta}.
$$

In weak form, after multiplying by a test function $w$ and by $r$:

$$
\int_0^a \eta r\, v' w'\, dr = \int_0^a G r\, w\, dr .
$$

The weight $r$ comes from the cylindrical Jacobian, $dA = 2\pi r\,dr$. It also removes the boundary term at $r = 0$ on its own, so the only Dirichlet condition is $v(a) = 0$.

<p align="center">
  <img src="figuras/esquema_hp_3d.png" alt="Three-dimensional tube with the parabolic velocity surface at the outlet" width="880">
</p>
<p align="center"><sub>The profile as a surface at the outlet. The tip is v_max, the rim is the no-slip wall.</sub></p>

## Results

| Quantity | Value |
|---|---|
| Pressure gradient $G$ | 20 Pa/m |
| Peak velocity $v_{\max}$ | 0.125 m/s |
| Exact flow rate $Q$ | 4.9087 mL/s |
| Reynolds number $Re$ | 625 |
| P1 convergence rate in $L^2$ | 1.86 → 1.98 |
| Flow-rate error, $N = 32$ | $1.63\times10^{-4}$ |
| P2 relative error | $10^{-16}$ to $10^{-15}$ |
| Radius $+10\%$ | $+46.41\%$ in $Q$ |

### Velocity profile

At $N = 8$ the P1 nodes sit on the analytical parabola. The agreement on a single mesh proves little. What tells you the method behaves is the error under refinement.

<p align="center">
  <img src="figuras/perfil_hp.png" alt="Radial velocity profile: analytical solution and P1 finite element solution" width="520">
</p>

### Mesh convergence

P1 converges at second order in $L^2$ and first order in $H^1$, as the theory predicts for a smooth solution. The measured rates are 1.86, 1.94, 1.97 and 1.98 as the mesh goes from $N=2$ to $N=32$.

<p align="center">
  <img src="figuras/convergencia.png" alt="L2 and H1 errors against mesh size" width="520">
</p>

### Why P2 is exact

The exact profile is a quadratic in $r$, so it belongs to the P2 space. Galerkin reproduces it up to round-off, and refining changes nothing because there is no discretization error left. P1 never reaches that point. It gets closer as $h \to 0$, but the error does not vanish.

<p align="center">
  <img src="figuras/comparacao_p1_p2.png" alt="P1 and P2 solutions compared with the analytical profile" width="520">
</p>

### Parameter scalings

Doubling $\Delta p$ doubles $Q$. Doubling $\eta$ halves it. A 10% increase in radius multiplies $Q$ by $1.1^4 = 1.4641$, a 46.41% gain, and the simulation matches that to six decimals.

<p align="center">
  <img src="figuras/raio.png" alt="Velocity profiles for the original radius and for a 10% larger radius" width="460">
</p>

## Repository layout

```
.
├── Aplicação_Projeto_1_Hagen_Poiseuille_FEniCSx.ipynb   # executable notebook
├── Artigo_SBC_Projeto_1_Hagen_Poiseuille_FEniCSx.pdf    # 8-page paper
├── artigo/                                              # LaTeX source
│   ├── artigo_sbc.tex
│   ├── sbc-template.sty
│   ├── sbc.bst
│   └── figuras/
└── figuras/                                             # figures and README artwork
    ├── esquema.py                                       # schematic and particle animation
    ├── esquema_3d.py                                    # 3D view
    └── *.png, *.gif
```

## Running the notebook

The notebook was built with Python 3.12 and FEniCSx 0.12, in a virtual environment called `mecflu_project`. Any FEniCSx 0.12 environment with `dolfinx`, `ufl`, `mpi4py`, `numpy` and `matplotlib` will do.

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.kernel_name=mecflu_project \
  --ExecutePreprocessor.timeout=1800 \
  "Aplicação_Projeto_1_Hagen_Poiseuille_FEniCSx.ipynb"
```

Run All from a fresh kernel and the tables and figures come out the same. The notebook does not install anything.

## Building the paper

```bash
cd artigo
pdflatex artigo_sbc.tex
pdflatex artigo_sbc.tex
```

Two passes are needed because the first one leaves the cross-references unresolved.

## Regenerating the artwork

`figuras/esquema.py` draws the tube schematic and the animation, and `figuras/esquema_3d.py` draws the 3D view. Both need only matplotlib and Pillow.

```bash
python figuras/esquema.py
python figuras/esquema_3d.py
```

## A note on the solver

This FEniCSx build has no PETSc, so the linear system goes through `dolfinx.fem.problems.LinearProblem` with SuperLU_DIST. The formulation, assembly and boundary conditions are the same. Only the linear algebra backend changes.

## Limits of the model

The entry length estimate is $L_e \approx 0.06\,Re\,D \approx 0.375$ m, about 3.75 times the tube length. The fully developed assumption is therefore an idealization. It does not weaken the verification, because the comparison is between the finite element solution and the analytical solution of the same model.

## Authors

José Ricardo Rodrigues de Lucena and José Natanael Bezerra Lopes, Federal University of Paraíba (UFPB).

## References

- Nussenzveig, H. M. *Curso de Física Básica: Fluidos, Oscilações e Ondas, Calor*, v. 2, 4th ed., Edgard Blücher, 2002.
- Rocha, J. *Mecânica dos Fluidos - Aula 3: Método dos Elementos Finitos e Introdução ao FEniCSx*. Course notes, UFPB, 2026.
- Rocha, J. *Mecânica dos Fluidos - Aula 4: Escoamento de Couette plano com FEniCSx*. Course notes, UFPB, 2026.
- Mendonça, P. T. R.; Fancello, E. A. *O Método de Elementos Finitos aplicado à Mecânica dos Sólidos*. Orsa Maggiore, 2019.
- Langtangen, H. P.; Logg, A. *Solving PDEs in Python: The FEniCS Tutorial I*. Springer, 2017.
