---
name: dedalus
description: >-
  Use when solving PDEs, eigenvalue problems, or boundary-value problems with
  Dedalus v3 (dedalus-project, checked on 3.0.5): coordinates, Distributor and
  MPI process meshes, Fourier/Chebyshev/disk/annulus/sphere/ball/shell bases,
  fields in grid vs coefficient space, deferred operators, equation parsing into
  M*dt(X)+L*X=F with nonlinear terms on the RHS, the manual tau method and
  pressure gauges, IVP/EVP/LBVP/NLBVP solvers, IMEX timesteppers (SBDF, CNAB,
  RK), CFL, file handlers, and checkpoint restarts, for fluid dynamics, MHD,
  convection, waves, and linear stability in Cartesian, cylindrical, or
  spherical geometry. Doctrine: one tau per boundary condition plus a pressure
  gauge; LHS linear, nonlinear terms RHS; threading off; dealias 3/2 for
  nonlinear terms; constant dimensions last; copy before you keep.
---
# Dedalus v3 as Spectral PDE Solver

Checked against Dedalus 3.0.5 (PyPI, January 2026), Python 3.12, OpenMPI 5, FFTW 3. Import convention throughout: `import numpy as np`, `import dedalus.public as d3`.

## When to Use

- Incompressible/compressible fluid dynamics with spectral accuracy in simple geometries (periodic, bounded interval, disk, annulus, ball, shell, sphere).
- MHD, convection, waves, reaction-diffusion, Cahn-Hilliard: any PDE with a few fields and a moderate equation count.
- Eigenvalue analysis (linear stability) with `d3.EVP`, or via `ivp.build_EVP(...)` from an existing IVP.
- Linear boundary-value problems (`d3.LBVP`) and nonlinear ones via Newton-Kantorovich iteration (`d3.NLBVP`).
- Spectral convergence is needed and the geometry is one of the built-in coordinate systems.

Do **not** load for unstructured meshes, finite-volume methods, or problems needing adaptive mesh refinement. Dedalus is a global spectral code: smooth solutions in supported geometries only.

---

## Doctrine — the five rules

1. **Tau fields match BC count.** Every boundary condition needs its own tau degree of freedom, lifted into a bounded-direction differential equation. The number of tau variables (counted per component) equals the number of boundary conditions. A missing tau, or a missing gauge condition on pressure, makes the LHS singular, and the solver stops with `RuntimeError: Factor is exactly singular`.

2. **Suppress threading before running.** `export OMP_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1`. Dedalus does not fully implement hybrid parallelism; run one MPI process per core. Underlying libraries spawning threads silently destroys scaling.

3. **Use dealias for nonlinear problems.** Bases default to `dealias=1` (no padding). Quadratic nonlinearities need `dealias=3/2` on every basis (a scalar or per-axis tuple). Neglecting this produces aliased solutions that look plausible but are wrong at high wavenumbers.

4. **Place constant dimensions last in Cartesian.** Dedalus distributes over the leading axes. A constant dimension (no basis) in a leading position drives all grid-space data onto a single core. Reorder the coordinates and pass `right_handed=False` so curls and cross products keep their signs. In curvilinear coordinates (fixed ordering, azimuth first), axisymmetric problems use azimuthal size 1 and prepend `1` to the process mesh.

5. **Copy before you keep.** `solver.step(dt)` overwrites the state fields in place, and `u['g']` is a view of the live buffer. Anything saved for later analysis needs `.copy()`: `u['g', 1].copy()`, not `u['g', 1]`.

---

## Install on the Box

The docs recommend conda; pip works when the C stack is present first. Tested recipe:

```bash
sudo apt-get install -y libfftw3-dev libfftw3-mpi-dev libopenmpi-dev openmpi-bin libhdf5-dev
uv venv venv --managed-python --python 3.12 && . venv/bin/activate
uv pip install setuptools wheel cython numpy mpi4py
export MPI_PATH=/usr/lib/x86_64-linux-gnu/openmpi FFTW_PATH=/usr
CC=mpicc uv pip install --no-build-isolation dedalus     # builds the Cython extensions (~1 min)
export OMP_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1
mpiexec -n 4 python script.py                             # add --oversubscribe on small machines
```

---

## Domain Setup

### Coordinates and Distributor

```python
coords = d3.CartesianCoordinates('x', 'y')
dist = d3.Distributor(coords, dtype=np.float64)            # mesh=None → 1D mesh over all processes
xc = d3.Coordinate('x'); dist1 = d3.Distributor(xc, dtype=np.float64)   # 1D problems
```

- Signature: `Distributor(coordsystems, comm=None, mesh=None, dtype=None)`.
- `mesh`: process-mesh shape, length one less than the problem dimension. Ideal load balance when each distributed size divides evenly by its mesh size.
- `dtype`: sets the dtype of every field built through this distributor. Use `np.complex128` for eigenvalue problems (complex eigenvectors are cast to real with a `ComplexWarning` otherwise).
- **Layout rule**: coefficient space distributes the leading axes; grid space keeps the first axis local and distributes the next ones. That asymmetry is why rule 4 exists.
- **Field factories**: `dist.Field(name=, bases=)` (scalar), `dist.VectorField(coords, name=, bases=)`, `dist.TensorField((coords, coords), name=, bases=)`. No `bases` means spatially constant (used for gauge taus).
- Grids: `x = dist.local_grid(xbasis)`, `x, y = dist.local_grids(xbasis, ybasis)`.

### Bases

| Basis | Dims | Geometry | Construction |
|-------|------|----------|-------------|
| `RealFourier` | 1 | Periodic, real | `RealFourier(coord, size, bounds, dealias=3/2)` |
| `ComplexFourier` | 1 | Periodic, complex | `ComplexFourier(coord, size, bounds, dealias=3/2)` |
| `Chebyshev` | 1 | Bounded | `Chebyshev(coord, size, bounds, dealias=3/2)`: shortcut for `ChebyshevT` = `Jacobi(a=-1/2, b=-1/2)`; also `ChebyshevU`, `Legendre`, `Jacobi(..., a, b)` |
| `DiskBasis` | 2 | Disk | `DiskBasis(coords, shape=(Nφ, Nr), dtype=, radius=1, dealias=(3/2, 3/2))` |
| `AnnulusBasis` | 2 | Annulus | `AnnulusBasis(coords, shape, dtype=, radii=(r_in, r_out), dealias=...)` |
| `SphereBasis` | 2 | Sphere surface | `SphereBasis(coords, shape=(Nφ, Nθ), dtype=, radius=1, dealias=...)` |
| `BallBasis` | 3 | Ball | `BallBasis(coords, shape=(Nφ, Nθ, Nr), dtype=, radius=1, dealias=...)` |
| `ShellBasis` | 3 | Shell | `ShellBasis(coords, shape, dtype=, radii=(r_in, r_out), dealias=...)` |

- **Curvilinear bases take `dtype` explicitly**: pass the same dtype as the distributor.
- **Dealias** multiplies grid resolution relative to coefficient modes. `3/2` for quadratic nonlinearities.
- **`k` is not a spin weight.** On the disk/annulus/ball/shell bases, `k` is the radial polynomial-family parameter (the basis that results after `k` derivative conversions); keep the default `k=0` unless matching a derivative basis. Spin and regularity of vector/tensor components are handled automatically from the field's tensor signature.
- **`derivative_basis(n)`**: the companion basis after `n` derivatives (Chebyshev-U for `n=1` on Chebyshev-T). Load-bearing for tau lifts.
- **FFT-friendly sizes**: powers of 2, or powers of 2 times small primes.

### Coordinate Systems

- `CartesianCoordinates('x', 'y', 'z', right_handed=True)`: reorderable; pass `right_handed=False` after permuting for half dimensions.
- `PolarCoordinates('phi', 'r')`, `S2Coordinates('phi', 'theta')`, `SphericalCoordinates('phi', 'theta', 'r')`: ordering FIXED.
- `d3.DirectProduct(coordsys1, coordsys2)` combines systems (e.g. polar × Cartesian for a cylinder).
- Access: `coords['x']`, `ex, ey = coords.unit_vector_fields(dist)`.
- In curvilinear coordinates, coefficient-space components are spin/regularity recombinations, not the grid-space components. Work with `['g']` data and coordinate-aware operators; read `['c']` there only when you know the recombination.

---

## Fields

```python
xb = d3.RealFourier(coords['x'], size=64, bounds=(0, 4), dealias=3/2)
yb = d3.Chebyshev(coords['y'], size=32, bounds=(-1, 1), dealias=3/2)
u = dist.VectorField(coords, name='u', bases=(xb, yb))
p = dist.Field(name='p', bases=(xb, yb))
tau_p = dist.Field(name='tau_p')          # no bases = spatially constant
```

### Layout and scales

Each axis is independently in grid space (`'g'`) or coefficient space (`'c'`); Dedalus transforms on access.

```python
u['g']            # grid data at the field's CURRENT scales
u['g', 1]         # grid data at nominal resolution (sets the field's scales to 1)
u['g', 3/2]       # grid data on the dealiased grid
u['c']            # coefficients
u.change_scales(3/2)   # transforms as needed; any layout is fine
u.data            # view of the buffer in its current layout; stale after any layout/scale change
```

`u['g']` shape follows the field's current scales, so after the solver has run it is often the dealiased shape. Use `u['g', 1]` when you need the nominal grid.

### Data loading and gathering

```python
u.fill_random('g', seed=42, distribution='normal', scale=1e-3)  # reproducible across MPI layouts
u.low_pass_filter(scales=0.5)                                   # keep the lowest half of modes
u.allreduce_data_norm('c', 2)                                   # global L² norm of the coefficients
u.load_from_global_grid_data(global_arr)                        # distributor slices for each rank
u.gather_data('g'); u.allgather_data('g')                       # global array on root / all ranks
```

### Tensor signature

`u.tensorsig` is the tuple of coordinate systems: `()` for scalars, `(coords,)` for vectors, `(coords, coords)` for rank-2 tensors. `grad`, `div`, `curl`, `lap` read it to produce correct curvilinear results.

---

## Operators and Equation Parsing

### Operators are deferred

`d3.Differentiate(u, coords['x'])` builds an expression tree; nothing is computed until the solver, an evaluator task, or `.evaluate()` walks it. `d3.integ(u@u).evaluate()['g']` gives a number on demand.

### Core operators (`dedalus.public`)

| Operator | Lowercase alias | Notes |
|----------|-----------|--------|
| `Differentiate(operand, coord)` | none: define `dx = lambda A: d3.Differentiate(A, coords['x'])` | partial derivative |
| `Gradient`, `Divergence`, `Curl`, `Laplacian` | `grad`, `div`, `curl`, `lap` | coordinate-aware |
| `Integrate(operand, coords)` | `integ` | over all or listed coordinates; `ave` / `Average` for means |
| `Interpolate` | call syntax | `u(y=1)`, `u(r=1)`, used in BCs |
| `Lift(operand, basis, n)` | `lift` | multiplies by mode `n` of `basis` (tau polynomial) |
| `TimeDerivative` | `dt` | only in IVPs; goes in `M` |
| `Trace`, `Skew`, `TransposeComponents` | `trace`, `skew`, `transpose` | `-div(skew(u))` is the 2D vorticity |
| `DotProduct`, `CrossProduct` | `@` / `dot`, `cross` | |
| `RadialComponent`, `AngularComponent` | `radial`, `angular` | curvilinear components |
| `Convert(operand, basis)` | none | explicit basis conversion |
| `UnaryGridFunction` | `np.sin(u)`, `np.exp(u)`, … | numpy ufuncs applied in grid space (RHS only) |
| `GeneralFunction(dist, domain, tensorsig, dtype, layout, func, args=[], kw={})` | none | arbitrary Python callback; see the General Functions page |

### Equation parsing

`problem.add_equation("LHS = RHS")` evaluates both strings in the problem's `namespace` and splits the IVP into `M·dt(X) + L·X = F(X, t)`:

- **LHS must be linear in the problem variables.** `dt(...)` terms go to `M`, other linear terms to `L`. Products of problem variables on the LHS raise `UnsupportedEquationError: IVP LHS is nonlinear in problem variables`.
- **Nonlinear and explicit terms go on the RHS** (`F`): `"dt(u) - nu*lap(u) + grad(p) = - u@grad(u)"`.
- LHS terms may carry non-constant coefficients (NCCs) that are fields of the non-variable bases, expanded spectrally (see `ncc_cutoff`).
- The namespace (usually `namespace=locals()`) supplies variables, parameters, substitutions, and any helper lambdas; the public operator aliases (`dt`, `grad`, `div`, `lap`, `curl`, `integ`, `lift`, `trace`, `skew`, …) are always available. Constants like π must be written `np.pi`.
- **Name collision trap**: a later `dt = CFL.compute_timestep()` at module scope shadows the `dt` operator inside a `locals()` namespace, and the next `add_equation` fails with `TypeError: 'float' object is not callable`. Name the step `timestep`.

---

## Problems

### IVP: `M·∂ₜX + L·X = F(X, t)` — complete tested script (2D channel flow)

```python
import numpy as np
import dedalus.public as d3

Lx, Nx, Ny, nu = 4, 64, 32, 1e-2
coords = d3.CartesianCoordinates('x', 'y')
dist = d3.Distributor(coords, dtype=np.float64)
xb = d3.RealFourier(coords['x'], size=Nx, bounds=(0, Lx), dealias=3/2)
yb = d3.Chebyshev(coords['y'], size=Ny, bounds=(-1, 1), dealias=3/2)

p = dist.Field(name='p', bases=(xb, yb))
u = dist.VectorField(coords, name='u', bases=(xb, yb))
tau_u1 = dist.VectorField(coords, name='tau_u1', bases=xb)   # tangential bases only
tau_u2 = dist.VectorField(coords, name='tau_u2', bases=xb)
tau_p = dist.Field(name='tau_p')
f = dist.VectorField(coords, name='f', bases=yb); f['g'][0] = 2*nu   # drives Poiseuille flow

x, y = dist.local_grids(xb, yb)
ex, ey = coords.unit_vector_fields(dist)
lift_basis = yb.derivative_basis(1)                 # Chebyshev-U
lift = lambda A: d3.Lift(A, lift_basis, -1)
grad_u = d3.grad(u) - ey*lift(tau_u1)               # first-order tau substitution G

problem = d3.IVP([p, u, tau_u1, tau_u2, tau_p], namespace=locals())
problem.add_equation("trace(grad_u) + tau_p = 0")
problem.add_equation("dt(u) - nu*div(grad_u) + grad(p) + lift(tau_u2) = f - u@grad(u)")
problem.add_equation("u(y=-1) = 0")
problem.add_equation("u(y=+1) = 0")
problem.add_equation("integ(p) = 0")
solver = problem.build_solver(d3.RK222)
solver.stop_sim_time = 0.5

u.fill_random('g', seed=42, distribution='normal', scale=1e-3)
u.low_pass_filter(scales=0.5)
u['g'][0] += 1 - y**2

snapshots = solver.evaluator.add_file_handler('snapshots', sim_dt=0.1, max_writes=10)
snapshots.add_task(u, name='velocity')
snapshots.add_task(-d3.div(d3.skew(u)), name='vorticity')
scalars = solver.evaluator.add_file_handler('scalars', iter=5)
scalars.add_task(d3.integ(0.5*u@u), name='KE')       # sim_time/iteration are saved automatically

CFL = d3.CFL(solver, initial_dt=1e-2, cadence=5, safety=0.5, threshold=0.05,
             max_change=1.5, max_dt=2e-2)
CFL.add_velocity(u)
flow = d3.GlobalFlowProperty(solver, cadence=10)
flow.add_property(d3.integ(0.5*u@u), name='KE')

while solver.proceed:
    timestep = CFL.compute_timestep()
    solver.step(timestep)
    if solver.iteration % 10 == 0:
        print(solver.iteration, solver.sim_time, flow.max('KE'))
```

`solver.state` is the list of variable fields. `solver.evolve(timestep_function, log_cadence=100)` runs the same loop, calling `timestep_function()` for each step.

### EVP: `λ·M·X + L·X = 0`

```python
xc = d3.Coordinate('x')
dist = d3.Distributor(xc, dtype=np.complex128)
xb = d3.Chebyshev(xc, size=64, bounds=(0, np.pi))
v = dist.Field(name='v', bases=xb)
tau_1 = dist.Field(name='tau_1'); tau_2 = dist.Field(name='tau_2')
lam = dist.Field(name='lam')                           # the eigenvalue is a constant field
dx = lambda A: d3.Differentiate(A, xc)
lift_basis = xb.derivative_basis(2)
lift = lambda A, n: d3.Lift(A, lift_basis, n)

problem = d3.EVP([v, tau_1, tau_2], eigenvalue=lam, namespace=locals())
problem.add_equation("dx(dx(v)) + lam*v + lift(tau_1,-1) + lift(tau_2,-2) = 0")
problem.add_equation("v(x=0) = 0")
problem.add_equation("v(x=np.pi) = 0")
solver = problem.build_solver()
solver.solve_sparse(solver.subproblems[0], N=4, target=0)    # -> 1, 4, 9, 16
idx = np.argmin(np.abs(solver.eigenvalues - 1))
solver.set_state(idx, solver.subsystems[0])                   # load that eigenmode into v
```

- `solve_dense(subproblem)` → all eigenpairs via `scipy.linalg.eig` (filter non-finite values). Expensive.
- `solve_sparse(subproblem, N, target, left=False, v0=None)` → `N` modes nearest `target` via `scipy.sparse.linalg.eigs`. Pass `v0` if ARPACK fails to converge; `left=True` also computes left eigenvectors.
- With Fourier directions, there is one subproblem per horizontal mode: pick it with `solver.subproblems_by_group[(kx_index, None)]` or loop over `solver.subproblems`.

**`build_EVP` from an IVP**: `ivp.build_EVP(eigenvalue=sigma, backgrounds=[...], perturbations=None)` maps `dt → sigma` and linearizes `F` around the backgrounds, giving `σ·M·X₁ + L·X₁ − F′(X₀)·X₁ = 0`, so `σ` is a growth rate (`X ∝ e^{σt}`; diffusion gives `σ = −n²`). In 3.0.5, pass `backgrounds` explicitly (use the IVP variables for a linear IVP); the default `None` raises `TypeError`.

### LBVP: `L·X = F`

```python
xc = d3.Coordinate('x'); dist = d3.Distributor(xc, dtype=np.float64)
xb = d3.Chebyshev(xc, size=64, bounds=(0, 1))
u = dist.Field(name='u', bases=xb)
tau_1 = dist.Field(name='tau_1'); tau_2 = dist.Field(name='tau_2')
f = dist.Field(bases=xb); x = dist.local_grid(xb); f['g'] = -np.pi**2*np.sin(np.pi*x)
dx = lambda A: d3.Differentiate(A, xc)
lift = lambda A, n: d3.Lift(A, xb.derivative_basis(2), n)
problem = d3.LBVP([u, tau_1, tau_2], namespace=locals())
problem.add_equation("dx(dx(u)) + lift(tau_1,-1) + lift(tau_2,-2) = f")
problem.add_equation("u(x=0) = 0")
problem.add_equation("u(x=1) = 0")
solver = problem.build_solver(); solver.solve()     # u = sin(πx) to 1e-15
```

### NLBVP: Newton-Kantorovich

```python
w = dist.Field(name='w', bases=xb)                   # reuses xb, taus, dx, lift from the LBVP block
problem = d3.NLBVP([w, tau_1, tau_2], namespace=locals())
problem.add_equation("dx(dx(w)) + lift(tau_1,-1) + lift(tau_2,-2) = -np.exp(w)")   # Bratu, λ=1
problem.add_equation("w(x=0) = 0")
problem.add_equation("w(x=1) = 0")
solver = problem.build_solver()
w['g'] = 0                                           # initial guess lives in the variables
pert_norm = np.inf
while pert_norm > 1e-10:
    solver.newton_iteration(damping=1)
    pert_norm = sum(pert.allreduce_data_norm('c', 2) for pert in solver.perturbations)
# converges in 4 iterations to w(1/2) = 0.140539
```

Each iteration builds the Fréchet derivative symbolically, solves `∂F·δX = −F(X)`, and updates `X += damping·δX`. The LHS may be nonlinear here; the guess must be in the basin of the branch you want.

---

## Tau Method, BCs, and Gauge Conditions

### Tau is manual — you add the fields and terms

- **Chebyshev directions, annuli, shells ("first-order taus")**: one tau per boundary condition. For a second-order vector equation with Dirichlet BCs at both walls: two vector taus over the tangential bases. `tau_u1` enters through the substitution `grad_u = grad(u) - ey*lift(tau_u1)`, and the momentum equation must use `div(grad_u)` (not `lap(u)`) so `tau_u1` actually appears; `tau_u2` is lifted directly into the momentum equation. See the IVP script above.
- **Scalar tracers** follow the same pattern with scalar taus (`grad_b = grad(b) - ey*lift(tau_b1)`).
- **Disk and ball**: only one (outer) boundary, so one tau term in the evolution equation and no first-order substitution. Lift with the original basis: `lift = lambda A: d3.Lift(A, disk_basis, -1)`, `tau_u = dist.VectorField(coords, bases=disk_basis.edge)`.
- Tau fields use only the tangential bases (`bases=xb` for 2D with bounded `y`).

### Gauge conditions

Whenever pressure only appears through `grad(p)`, its constant is undetermined and the mean of the divergence equation is degenerate. Fix both with a constant tau plus an integral gauge:

```python
tau_p = dist.Field(name='tau_p')     # no bases
problem.add_equation("div(u) + tau_p = 0")
problem.add_equation("integ(p) = 0")
```

This is needed for fully periodic domains **and** for bounded ones (there it also absorbs the redundancy between the integrated divergence equation and the inflow BCs). Without it, `build_solver`/`step` raises `RuntimeError: Factor is exactly singular`.

---

## Solvers and Timesteppers

### Solver state and stopping

```python
solver.stop_sim_time = 100.0      # stop at simulation time
solver.stop_wall_time = 3600.0    # stop after 1 hour wall-clock
solver.stop_iteration = 100000    # stop after iteration count
while solver.proceed:
    solver.step(timestep)
solver.log_stats()
```

`solver.proceed` checks all three. IVP solver options: `build_solver(timestepper, enforce_real_cadence=100, warmup_iterations=10, ncc_cutoff=1e-6, max_ncc_terms=None)`.

### Timestepper selection

| Family | Members | Best for |
|--------|---------|----------|
| SBDF (multistep IMEX) | SBDF1, **SBDF2**, SBDF3, SBDF4 | Stiff, diffusion-dominated problems. One solve per step. |
| CNAB (multistep IMEX) | CNAB1, CNAB2, MCNAB2 | Mixed stiff/non-stiff. MCNAB2 = modified Crank-Nicolson + Adams-Bashforth 2. |
| CNLF2 (multistep IMEX) | CNLF2 | Crank-Nicolson leap-frog; has a computational mode. |
| RK (IMEX Runge-Kutta) | RK111, **RK222**, **RK443**, RKSMR, RKGFY | Advection-dominated runs that need a larger stable step. RK443 is 3rd order with 4 stages. |

- Multistep schemes do one implicit solve per step but need a few startup steps at lower order; RK schemes do one solve per stage (RK443: 4 per step) and self-start.
- **Constant dt reuses the LHS factorizations.** Changing dt forces refactorization. Use `d3.CFL(..., threshold>0)` to ignore small changes.

---

## Output and Restarts

```python
snapshots = solver.evaluator.add_file_handler('snapshots', sim_dt=0.1, max_writes=100)
snapshots.add_task(u, name='velocity')                       # any field or expression
snapshots.add_task(u, layout='c', name='u_coeffs')
snapshots.add_task(d3.integ(0.5*u@u), name='KE')
```

- Cadence by `sim_dt=`, `wall_dt=`, or `iter=`. Files land in `snapshots/snapshots_s1.h5`, `_s2`, …; `sim_time`, `iteration`, `write_number` and the grids are written as scales automatically.
- Merge virtual parallel outputs if needed with `dedalus.tools.post` (`merge_analysis`) or read them directly with `h5py`.

### Checkpoint and restart

```python
checkpoints = solver.evaluator.add_file_handler('checkpoints', sim_dt=10, max_writes=1)
checkpoints.add_tasks(solver.state)

# restart in a new run, after building the same problem/solver:
write, initial_timestep = solver.load_state('checkpoints/checkpoints_s3.h5', index=-1)
```

`load_state` restores the variables, `sim_time` and `iteration`, and returns the write number and the last timestep. Pass `mode='append'` to `add_file_handler` to keep adding sets to existing output instead of overwriting them.

---

## Performance

| Rule | Detail |
|------|--------|
| **Suppress threading** | `OMP_NUM_THREADS=1`, `NUMEXPR_MAX_THREADS=1` |
| **FFT-friendly sizes** | Powers of 2, or powers of 2 × small primes. Avoid prime sizes. |
| **Isotropic mesh** | `mesh=(16,16)` for 3D on 256 cores, provided mode counts ≥ mesh sizes. |
| **Empty cores** | 64³ on 256 cores with the default 1D mesh or `(128,2)` leaves cores empty; use `(16,16)`. |
| **Constant dt** | Avoids LHS refactorization. |
| **Config** | `dedalus.cfg` defaults are already FFTW transforms and transposes, `group_transposes = True`, `SuperLUColamdFactorizedTranspose`. Copy the file next to the script to change them (`python3 -m dedalus get_config`). |
| **Minimize variable count** | Each variable enlarges the system; use the higher-order form with tau substitutions rather than first-order reduction variables. |
| **NCC truncation** | `ncc_cutoff` (default `1e-6`) and `max_ncc_terms` on `build_solver`. Too aggressive silently alters the PDE; multiply rational NCCs through by their denominators. |

---

## Pitfalls

| Pitfall | Fix |
|---|---|
| `RuntimeError: Factor is exactly singular` | Missing tau or missing pressure gauge; count BCs and taus per component |
| `UnsupportedEquationError: ... LHS is nonlinear` | Move products of variables to the RHS |
| `TypeError: 'float' object is not callable` in `add_equation` | A module-level `dt` variable shadows the `dt` operator; rename to `timestep` |
| `NameError: name 'pi' is not defined` in an equation | Write `np.pi` or add `pi` to the namespace |
| All data on one core | Constant dims last in Cartesian (`right_handed=False`); prepend `1` to the mesh for axisymmetric curvilinear |
| Aliased solution | `dealias=3/2` on every basis for quadratic nonlinearities |
| Tau never enters the system | With first-order taus, write `div(grad_u)`, not `lap(u)`, in the momentum equation |
| Wrong curvature terms | Use `grad`/`div`/`curl`/`lap`; skip hand-built component derivatives in curvilinear coords |
| Threading destroys scaling | Export `OMP_NUM_THREADS=1` before `mpiexec` |
| Noise growing in real-variable curvilinear runs | Lower `enforce_real_cadence` (e.g. 10) so Hermitian symmetry is enforced more often |
| `solver.step()` mutates state | `.copy()` before saving field data |
| `build_EVP` raises `TypeError` on `backgrounds` | Pass `backgrounds=[...]` explicitly (3.0.5) |
| `ComplexWarning` in an EVP | Build the distributor with `dtype=np.complex128` |
| Changing dt forces refactorization | CFL `threshold > 0` |

---

## Decision Trees

### "I want to set up a new problem."

- Periodic in all directions → `RealFourier` (or `ComplexFourier`) on every axis, plus the pressure gauge.
- Periodic × bounded → Fourier in periodic dims, `Chebyshev` in the bounded dim, first-order taus.
- Disk/annulus → `DiskBasis` / `AnnulusBasis` with `PolarCoordinates`.
- Ball/shell → `BallBasis` / `ShellBasis` with `SphericalCoordinates`.
- Cylinder-like products → `d3.DirectProduct(PolarCoordinates(...), Coordinate('z'))` with a disk basis × Fourier/Chebyshev.

### "I want to choose a timestepper."

- Diffusion-dominated (stiff) → `SBDF2`; more accuracy → `SBDF3`.
- Advection-dominated → `RK222` or `RK443`.
- Just prototyping → `RK222` (simple, robust, self-starting).

### "My solver is producing NaN or diverging."

- Check `dealias` → nonlinear problems need 3/2.
- Check the CFL → `d3.CFL(..., safety=0.5)` with `add_velocity(u)`; lower `safety` or `max_dt`.
- Check the initial condition → filter random noise with `low_pass_filter` and keep it compatible with the BCs.
- Check resolution → coefficient spectra should decay to round-off by the last modes.

### "I want to analyze eigenmodes."

- Write the linear operator directly as a `d3.EVP`, or call `ivp.build_EVP(eigenvalue=sigma, backgrounds=steady_fields)`.
- `solver.solve_sparse(subproblem, N=10, target=0.5+0.3j)` for modes near an expected growth rate; confirm with a second resolution.

---

## Verification Discipline

| Operation | Check |
|---|---|
| Tau count | taus (per component) == BCs; solver builds without a singular factor |
| Mesh distribution | every rank has nonzero `f['g'].shape` and `f['c'].shape` entries |
| Dealias | `u['g', 3/2].shape[i] / u['g', 1].shape[i]` = dealias factor |
| Resolution | `abs(u['c'])` decays by several orders of magnitude across the last modes |
| Conservation | `d3.integ(field)` tracked over time behaves as the PDE requires |
| CFL safety | logged `CFL.compute_timestep()` stays near steady state, no runaway shrink |
| EVP convergence | eigenvalues agree at two resolutions (drop spurious modes that move) |
| BVP accuracy | residual of the solved equation, or an exact solution, at two resolutions |
| Threading suppressed | `echo $OMP_NUM_THREADS` prints 1 in the job environment |

---

## Pointers Back to Source

- Docs root: `https://dedalus-project.readthedocs.io/en/latest/`
- API reference: `/autoapi/dedalus/index.html` (core modules: `distributor`, `basis`, `coords`, `field`, `operators`, `arithmetic`, `problems`, `solvers`, `timesteppers`, `evaluator`, `subsystems`, and `extras/flow_tools` for `CFL` / `GlobalFlowProperty`)
- User guide: `/pages/tau_method.html`, `/pages/gauge_conditions.html`, `/pages/half_dimensions.html`, `/pages/general_functions.html`, `/pages/performance_tips.html`, `/pages/configuration.html`, `/pages/changes_from_v2.html`
- Tutorials and example scripts (Rayleigh-Bénard, shear flow, disk/ball/shell examples): `/pages/tutorials.html`, `/pages/examples.html`, and `examples/` in `https://github.com/DedalusProject/dedalus`
- Methods paper: Burns, Vasil, Oishi, Lecoanet & Brown, "Dedalus: A flexible framework for numerical simulations with spectral methods," Phys. Rev. Research 2, 023068 (2020), https://doi.org/10.1103/PhysRevResearch.2.023068
