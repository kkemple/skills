---
name: sympy
description: >-
  Use when doing real symbolic math or physics in Python with SymPy: proving or
  refuting identities, locking in a paper's algebra before claims are written,
  GR tensor and index gymnastics, differential geometry on manifolds, QM
  operator and gamma-matrix algebra, Lie algebras, exact polynomial work over
  chosen domains, solving ODEs/PDEs/systems with structure-preserving hints,
  asymptotics and series, mechanics, units, or generating numeric code from
  symbolic models. Doctrine: stay symbolic; choose the basis before computing;
  simplify with the targeted tool, not the catch-all; truncate last.
---
# SymPy as a Structure Manipulation Engine

Checked against SymPy 1.14.0, the current release as of Nov 2026. Install with `pip install sympy`; the snippets were run and checked before inclusion.

## When to Use

- Proving or refuting an algebraic identity by hand-guided manipulation rather than numeric eval.
- Locking in the algebra of a research paper (Smarr-style derivations, Kerr-Newman index gymnastics, Bekenstein-Hawking via Cardy, etc.) before claims are written.
- Tensor algebra in general relativity, gauge theory, gravity — index gymnastics with `TensorHead`, `canon_bp`, `metric_to_Christoffel_2nd`, `metric_to_Riemann_components`.
- Operator algebra in quantum mechanics — non-commuting symbols, `Commutator`, `Dagger`, `TensorProduct`, gamma-matrix traces, Pauli/Dirac algebras.
- Differential geometry — manifolds, charts, base scalar/vector/form fields, exterior derivative `Differential`, `LieDerivative`, covariant derivative.
- Solving ODEs, PDEs, recurrences, Diophantine and inequality systems with the right named hint to keep structure visible.
- Exact polynomial work over chosen domains: factor over `QQ(α)`, Groebner-basis elimination, resultants, `galois_group`.
- Asymptotic analysis: Gruntz limits, Richardson/Shanks acceleration, Euler-Maclaurin, formal power series, residues.
- Generating fast numeric code (`lambdify` + numpy/jax/cupy, `autowrap`, `ufuncify`, `ccode`/`fcode`) from a model held symbolically.

Do **not** load this skill for one-off `expr.subs(x, 3)` arithmetic, basic plotting, or pretty-printing tasks.

---

## Doctrine — the four rules

1. **Choose the basis before computing.** The "basis" can be assumption regime (`positive=True`, `Q.real`, `assuming(...)`), polynomial domain (`QQ`, `QQ.algebraic_field(sqrt(2))`, `GF(p)`, `extension=`), coordinate chart on a manifold (`CoordSystem`), reference frame (`ReferenceFrame`), commutation group (`TensorManager.set_comm`), or function basis (`rewrite(exp)`, `rewrite(gamma)`). Pick deliberately. Pick *first*.
2. **Stay symbolic, truncate last.** `Integral`, `Sum`, `Product`, `Derivative`, `Limit`, `RootSum`, `MatrixExpr`, `TensExpr`, `FormalPowerSeries`, `FourierSeries`, `Series` of `Order` — all are first-class structural nodes. Do algebra on them; call `.doit()` / `.truncate(n)` / `.evalf()` only at the end (or never).
3. **Reach for the targeted tool, not the catch-all.** `simplify` is interactive triage; in pipeline code use the named operator (`cancel`, `factor`, `collect`, `trigsimp`, `radsimp`, `powsimp`, `logcombine`, `hyperexpand`, `combsimp`, `gammasimp`, `expand_trig`, …). Each named op has a defined invariant; `simplify` does not.
4. **Three substitutions, three semantics.** `xreplace` (structural, exact-node, no math), `subs` (mathematical substitution that may rebuild — handles `x**2 → y` inside `x**4`), `replace(query, value)` (pattern matching with `Wild`). Mixing them silently corrupts math. See §"Substitution Layer" below.

---

## The Two Assumption Systems

SymPy ships two parallel systems. They coexist; they are *not* fully unified.

### Old assumptions — symbol-attached, drives internal evaluation

```python
from sympy import Symbol, sqrt, sin, pi, posify, exp
x  = Symbol('x')                  # only commutative=True
y  = Symbol('y', positive=True)
n2 = Symbol('n2', integer=True)

sqrt(x**2)              # sqrt(x**2)   refused — vanilla x is "anything commutative"
sqrt(y**2)              # y            assumption gates the simplification
sin(n2*pi)              # 0            integer assumption fires identity

# When you don't own symbol creation, posify wraps with positive Dummies:
expr = exp(sqrt(x**2))
e2, rep = posify(expr)
e2.subs(rep)            # restore identity downstream
```

- Be **maximally specific at symbol birth**. `Symbol('n', integer=True)` auto-derives `rational, real, complex, finite, hermitian, algebraic, extended_real`. One declaration unlocks `sin(n*pi)→0`, `(-1)**(2*n)→1`, gamma reductions, trig periodicity.
- `is_*` queries are three-valued: `True | False | None`. Always test `is True` / `is False`, never plain truthiness.
- Two `Symbol('x', ...)` with different assumption sets are *not equal*. Reuse the same Symbol object across an expression.
- Numeric-tower predicates (`real`, `integer`, ...) imply `commutative=True` and conflict with `commutative=False`. Operators / Grassmann / matrices need bare `commutative=False`.

### New assumptions — `Q.` predicates + `ask` / `refine` / `assuming`

```python
from sympy import Q, ask, refine, assuming, symbols, Eq, sqrt, Abs, atan2, MatrixSymbol
x, y, z = symbols('x y z')

# Disjunctive assumptions — old system can't express |
ask(Q.real(z), Q.real(x) | Q.imaginary(x))        # propositional algebra works

# Branch selection of multivalued functions via refine
refine(sqrt(x**2), Q.real(x))           # Abs(x)        canonical real invariant
refine(sqrt(x**2), Q.positive(x))       # x             branch picked
refine(Abs(x), Q.negative(x))           # -x
refine(atan2(y, x), Q.negative(y) & Q.negative(x))  # atan(y/x) - pi

# Local regime
with assuming(Q.positive(a := symbols('a')), Q.positive(b := symbols('b'))):
    ask(Q.positive(2*a + b))            # True

# Matrix-algebra closure facts
A = MatrixSymbol('A', 4, 4); U = MatrixSymbol('U', 4, 4)
ask(Q.symmetric(A*U), Q.symmetric(A) & Q.symmetric(U))   # True
ask(Q.invertible(A), Q.orthogonal(A))                    # True
```

- **`refine` is not `simplify`.** It applies assumption-aware *rewrites* (branch selection, sign resolution, parity reduction); it does not algebraically simplify. Run `simplify`/`expand`/`factor` afterwards if needed.
- **`ask` returns `None`** when undecidable. Three-valued, always.
- Custom predicates: subclass `Predicate`, instantiate, then `@Q.<name>.register(*Types)`. `multipledispatch`-based.
- **Relational assumptions like `ask(Q.positive(x), x > 0)` do NOT work yet.** Encode as `Q.positive(x)` directly.
- `global_assumptions.add(...)` is process-wide; pair with `remove`/`clear`, or prefer `with assuming(...)`.

### Picking a system

| Need | Use |
|---|---|
| Tag a Symbol so every internal evaluation benefits | `Symbol('x', positive=True)` (old) |
| Disjunctive / compound assumption (`A ∨ B`) | `ask(prop, A \| B)` (new) |
| Branch-select a multivalued expression | `refine(expr, assumption)` (new) |
| Local regime block (e.g. real-positive parameter section of a derivation) | `with assuming(...)` (new) |
| Test consistency of a hypothesis set | `ask(...)` raises on inconsistency (new) |
| Custom predicate over user types | subclass `Predicate`, register handlers (new) |

---

## Simplification Discipline

**Never call bare `simplify` in a pipeline.** It runs many strategies, picks the smallest by `count_ops`, and silently *erases structure you wanted preserved* — collapses Galois traces, hides symmetries, rewrites `sin²+cos²→1` mid-derivation, factors out invariants you were tracking. Use the named operator that has a defined invariant.

### Targeted simplifiers and their invariants

| Operator | Invariant / structural action |
|---|---|
| `cancel(p/q)` | Lowest-terms rational normal form; preserves rational-function structure. |
| `factor(f, *, extension=, modulus=, gaussian=, domain=)` | Irreducible factorization over chosen ring. **Domain is gating.** |
| `expand(deep, mul, log, complex, power_base, power_exp, multinomial, basic, force, trig)` | Distribution rewriter; each flag controls one rewrite. Set every other flag `False` to isolate one. |
| `expand_log` / `expand_power_base` / `expand_power_exp` | Targeted rewrites; assumption-gated. `force=True` bypasses gates (silently lies on negative reals / branch cuts). |
| `collect(expr, syms, func=None, exact=False)` | Group by powers of chosen variable / `Wild`. The natural inverse-in-spirit of `expand`. |
| `together(expr, deep=False)` | Combine into single fraction without expansion; symbolic only — does not minimize degree. |
| `apart(f, x, full=False)` | Partial fractions. `full=True` switches to Bronstein for non-rational roots (returns `RootSum`). |
| `trigsimp(method='matching'\|'groebner'\|'combined'\|'fu'\|'old')` | Trig normal form; default heuristic, `'fu'` runs the full Hongguang Fu transformation list with op-count minimization. |
| `expand_trig` | Sum/double-angle outward (opposite of `trigsimp`). |
| `radsimp(symbolic=True, max_terms=4)` | Rationalize denominator by clearing surds. **Pass `symbolic=False` to refuse rationalization of symbolic denominators** (otherwise the substitution-corruption hazard fires — see Pitfalls below). |
| `sqrtdenest(max_iter=3)` | Denest nested radicals (Borodin/Fateman). |
| `nthroot(expr, n, max_len=4, prec=15)` | Find closed-form $n$-th root in $\mathbb{Q}(\sqrt d)$ via `nsimplify` + minimal polynomial. |
| `powsimp(combine='all'\|'base'\|'exp', force=False, deep=False)` | Combine $x^a x^b$ / $x^a y^a$. **`force=True` is unsafe** — `sqrt(x)*sqrt(y) ≠ sqrt(x*y)` for negatives. |
| `powdenest(force=False, polar=False)` | Denest $(b^{e_1})^{e_2}$ when $b>0$, $e_1$ integer, or $|e_1|<1$. |
| `logcombine(force=False)` | $\log(xy)\leftarrow\log x + \log y$ only when arguments are known positive / coefficients real. |
| `combsimp` | Combinatorial atoms via gamma → simplify → rebuild. Restricted to integer arguments; falls through to `gammasimp` otherwise. |
| `gammasimp` | Gamma-function reflection $\Gamma(x)\Gamma(1-x) = \pi/\sin(\pi x)$ and integer-shift collapses. |
| `hyperexpand(allow_hyper=False, rewrite='default', place=None)` | Convert `hyper(...)` and `meijerg(...)` into elementary/special closed forms when reachable. |
| `nsimplify(rational=False, constants=())` | Recover symbolic form from a numeric value (e.g. `0.6180339887 → (-1+sqrt(5))/2`). |

### When `simplify` is acceptable

Only as **interactive triage** to suggest a named operator path. Pipeline code that depends on `simplify` output shape is unsound — the strategy set changes between versions.

If `simplify` finds a smaller form you don't want (e.g. it factored out an invariant you're tracking, collapsed `Φ² + Φ⁻² → 3`, rewrote `sin²+cos²→1` mid-derivation), supply a `measure`:

```python
from sympy import simplify, count_ops, Symbol, S
def keep_pow(expr):
    POW = Symbol('POW')
    c = count_ops(expr, visual=True).subs(POW, 10)
    return c.replace(Symbol, type(S.One))
simplify(g, measure=keep_pow)
```

Or replace it with the explicit pipeline you actually wanted (`trigsimp ∘ cancel`, `radsimp ∘ collect`, …).

### Pitfalls of named simplifiers

- `radsimp` on a symbolic denominator is **not equivalent under all substitutions** — pattern $a + b\sqrt{c}$ presupposes $a \neq \pm b\sqrt{c}$. Pass `symbolic=False` if downstream `subs` may land on the zero locus.
- `powsimp(force=True)` lies on negative-real branches: $\sqrt{-1}\cdot\sqrt{-1} = -1 \neq \sqrt{1} = 1$.
- `logcombine(force=True)` over imaginary coefficients silently misses splits unless preceded by `.expand()`.
- `combsimp` won't recognize a binomial hidden as factorials unless the index symbol is `integer=True`.
- `gammasimp` collapsing $\Gamma(x)\Gamma(1-x) \to \pi/\sin(\pi x)$ produces poles that match the original gamma poles — algebraically equal, but `subs(x=integer)` flips ∞ to ZeroDivisionError.

---

## Expansion / Rewriting / Substitution

### Substitution — the three semantics (DO NOT MIX)

| Op | Semantics |
|---|---|
| `xreplace({old: new})` | **Structural** exact-node swap. Fastest. Renames bound variables. |
| `subs(old, new)` | **Mathematical** — finds $x^2$ inside $x^4$. Simultaneous with `simultaneous=True`. |
| `replace(query, value)` | **Pattern** — `Wild`, type filters, predicates. |

```python
(x**2 + x**4).xreplace({x**2: y})       # x**4 + y       — node-only
(x**2 + x**4).subs(x**2, y)             # y**2 + y       — math: x**4 = (x**2)**2
```

Critical: `==` is **structural**, not mathematical. `cos(x)**2 + sin(x)**2 == 1` is `False`. Use `expr.equals(other)` or `simplify(a-b)==0`. `Wild` accepts `exclude=[...]` and `properties=[...]`; `exact=True` (default) requires nonzero captures.

### expand / rewrite / factor / collect

`expand(flag1=True, flag2=False,...)` — flag-driven distribution. Key flags: `mul`, `power_base` (assumption-gated), `log` (assumption-gated), `trig`, `complex`, `func` (calls `_eval_expand_func`), `force=True` (bypass gates — branch responsibility on you).

`rewrite(target)` — basis change. `cos(x).rewrite(exp)`, `gamma(n+1).rewrite(factorial)`. If unimplemented, returns input silently — always verify result changed.

`factor(expr, extension=..., gaussian=True, modulus=...)` — factor over chosen domain.

`collect(expr, sym_or_Wild, func=factor)` — group by symbol or pattern. With `as_independent`, `as_coefficients_dict`, `coeff(x,n)` — the standard way to isolate an invariant.

### func / args — structural recursion

Every non-leaf: `expr == expr.func(*expr.args)`. Internal forms: `1/y` is `Pow(y,-1)`, `x-y` is `Add(x, Mul(-1,y))`. Use `isinstance` not `func ==`.

### Unevaluated forms

`Integral`, `Sum`, `Product`, `Derivative`, `Limit` are first-class nodes. Build, manipulate symbolically, call `.doit()` last. `Add(..., evaluate=False)` survives creation but collapses on next op. `UnevaluatedExpr(x)` survives further interaction.

---

## Calculus & Series

### Series & Order arithmetic

`series(expr, x, x0, n)` — $n$ is excluded power. `dir='+'/'-'`. `.removeO()` strips (info loss), `.getO()` inspects.

```python
O(x + x**2)                                      # O(x)         leading-term collapse
O(x) - O(x)                                      # O(x)         NOT zero (set algebra)
```

### Limits

`limit(expr, x, 0, dir='+'/'-'/'+-')` where `'+-'` → `zoo` for sign-ambiguous blowups. **Multivariate limits not supported** — iterating `limit(limit(...))` is iterated not joint; expand in radial gauge for joint behavior. `gruntz` uses MRV gauge $\omega$ before expanding — the right invariant for asymptotic regimes.

### FormalPowerSeries (`fps`) & Fourier series

`fps(expr, x)` returns closed-form coefficient sequences. Returns input *unchanged* if no closed form found — always check `isinstance(result, FormalPowerSeries)`. `.product()`, `.compose()`, `.inverse()` via Bell polynomials.

`fourier_series(f, (x, a, b))` — `.shift/shiftx/scale/scalex` reuse computed coefficients (no fresh integrals). `.truncate(n)` counts nonzero terms; `.sigma_approximation(n)` counts by degree (Lanczos-σ for Gibbs suppression).

### Sum / Product — Karr convention

SymPy limits are **inclusive**: `Sum(f, (i, m, n))` is $\sum_{i=m}^{n} f$, so `Sum(i, (i, 3, 3))` is 3. Karr's convention defines reversed limits, $\sum_{i=m}^{n} = -\sum_{i=n+1}^{m-1}$ for $m > n$ (so $\sum_{m}^{m-1} = 0$), e.g. `Sum(i, (i, 5, 2)).doit()` is −7. `Sum.is_convergent()`, `is_absolutely_convergent()`. Euler-Maclaurin: exact for polynomial degree $\le 2n+1$. Gosper pipeline: `is_hypergeometric` → `hypersimp` (consecutive-ratio) → `gosper_normal` ($A,B,C$ factorization) → `gosper_term` (discrete antiderivative) → `gosper_sum`. Each stage exposes a different invariant.

Acceleration: `richardson`/`shanks` on truncated symbolic-in-$n$ sum, then `evalf`. `residue(f, x, x0)` for Laurent coefficient via series.

[docs: series.html, limits.html, formal.html, fourier.html, concrete.html]

---

## Solvers — choose the entry point by problem class

| Class | Entry point |
|---|---|
| 1 equation, 1 unknown over real/complex | `solveset(eq, x, domain=S.Reals \| S.Complexes)` |
| Linear system | `linsolve(eqs, [x1,...])` or `linear_eq_to_matrix` first |
| Polynomial / mixed nonlinear system | `nonlinsolve(eqs, [x1,...])` (Groebner-backed) |
| ODE | `dsolve(eq, f(x), hint='...')` or `dsolve_system(eqs, funcs, ics=)` |
| PDE (limited: 1st-order linear in 3 classes) | `pdsolve(eq)`; for general: `pde_separate_*` then ODE |
| Linear recurrence with rational/hypergeometric coefficients | `rsolve(eq, y(n), init=)` |
| Inequality | `solve_univariate_inequality` / `reduce_inequalities` / `reduce_rational_inequalities` |
| Diophantine (integer) | `diophantine(eq, syms=, permute=False)` |

### Why `solveset` over `solve`

- Returns a `Set` (`FiniteSet`, `Interval`, `ImageSet`, `ComplexRegion`, `ConditionSet`, `EmptySet`, `Union`). Distinguishes "no solution" (`EmptySet`) from "solver gave up" (`ConditionSet`).
- Domain is an explicit argument, decoupled from symbol assumptions. Same `Symbol('x')` can be solved in $\mathbb{R}$ vs $\mathbb{C}$ without re-declaration.
- Symbol assumptions narrow `solve` results but **not** `solveset` — opposite conventions.

```python
solveset(exp(x) - 1, x)                       # {2*n*I*pi | n in Integers}
solveset(exp(x) - 1, x, domain=S.Reals)       # {0}
solveset(x**2 + 1, x, domain=S.Reals)         # EmptySet
solveset((x**2-1)*(x**5+x*y+1), x)
# {-1, 1} ∪ ConditionSet(x, x**5+x*y+1=0, Complexes)
```

Treat `ConditionSet` as a first-class object — the set-theoretic record that the solver did not eliminate the predicate. Do NOT silently coerce to `[]`.

### Physics-derivation pattern

```python
from sympy import symbols, Symbol, Eq, S, linear_eq_to_matrix, linsolve, nonlinsolve, solveset, checksol, checkodesol, checkpdesol
from sympy.solvers.ode.systems import dsolve_system   # not exported at top level

# Schematic: E, S_b, unknown_list, eq, sym, ode, pde stand for your own objects.
# 1. Declare with the assumptions that gate transformations
m, c, T = symbols('m c T', positive=True)
r = Symbol('r', real=True)

# 2. Assemble equations — one per physical law, no premature simplification
eqs = [Eq(E, m*c**2),
       Eq(S_b, k*A/4),
       Eq(dE, T*dS)]

# 3. Pick solver by structure (linear → linsolve, polynomial → nonlinsolve, …)
A_mat, rhs = linear_eq_to_matrix(eqs, [unknown_list])
sol = linsolve((A_mat, rhs), unknown_list)

# 4. Verify — failure is the only honest failure signal
checksol(eq, sym, sol)                  # True / False / None
checkodesol(ode, dsolve(ode))           # (bool, residual)
checkpdesol(pde, sol)                   # (bool, residual)

# 5. Preserve structure — pass dict=True/set=True; name free parameters explicitly
```

Empty `[]` from `solve` is ambiguous (no roots? unsupported class? all roots filtered by `check=True`?). Migrate to `solveset` whenever the distinction matters.

### ODE: pick the hint by structure

```python
from sympy import Function, dsolve, classify_ode
f = Function('f')
eq = f(x).diff(x) - x*f(x)
classify_ode(eq, f(x))                # ordered tuple of applicable hints
```

Pick the hint that matches the structure you want preserved:
- `'1st_exact'` → keeps conserved form $F(x,y) = C$.
- `'separable'` → produces $\int P\,dy = \int Q\,dx$.
- `'2nd_linear_bessel'` / `'2nd_linear_airy'` → keeps Bessel/Airy functions instead of integral representations.
- `'nth_linear_euler_eq_*'` → exposes the Euler indicial equation cleanly.
- `'lie_group'` → preserves the symmetry in integrating coordinates $r, s$.
- `_Integral` suffix → leave integrals unevaluated (preserves first integral when you don't want SymPy to attempt evaluation that destroys it).

Pass ICs through `ics={f(0): 1, f(x).diff(x).subs(x, 0): 0}`, not via post-`subs` — `dsolve` solves for `C1, C2, ...` cleanly.

### Linear systems via `linear_eq_to_matrix`

```python
A, rhs = linear_eq_to_matrix([a*x + b*y - c, d*x + e*y - f], [x, y])
linsolve((A, rhs), [x, y])
# {((-b*f + c*e)/(a*e - b*d), (a*f - c*d)/(a*e - b*d))}
```

Underdetermined systems return parametric tuples in the trailing variables; pass desired free parameters last.

`linsolve` does **not** simplify — `linsolve([x*(1/x-1)], x)` raises `NonlinearError` even though it expands to `1-x`. `.expand()` first.

### Diophantine — preserve algebraic structure

```python
from sympy.solvers.diophantine.diophantine import find_DN, transformation_to_DN, parametrize_ternary_quadratic
find_DN(x**2 - 3*x*y + y**2 - 7*x + 5*y - 3)              # (5, 920) — Pell form
parametrize_ternary_quadratic(45*x**2 - 7*y**2 - 8*x*y - z**2)
# 2- or 3-parameter polynomial map — Galois-theoretic factorization as a rational map
```

Use `syms=[...]` to lock variable order (default is alphabetic — silent reordering is the most common bug).

---

## Linear Algebra & Matrix Expressions

### Concrete matrices

```python
M = Matrix([[4, 2, 0], [2, 5, 1], [0, 1, 3]])  # symmetric positive-definite
P, D = M.diagonalize()                      # M = P D P^-1
M.charpoly()                                # PurePoly via Berkowitz, division-free
M.eigenvals(rational=True, simplify=False)  # exact, no Galois mangling

# Decompositions: pick by domain
M.LUdecompositionFF()                       # fraction-free over integral domains
M.QRdecomposition()
M.cholesky(hermitian=True)
M.LDLdecomposition(hermitian=True)
# M.bidiagonal_decomposition()              # exists, but did not finish in 20 s on this exact 3×3
M.connected_components_decomposition()      # (PermutationMatrix, BlockDiagMatrix)

# Solvers
A, b = Matrix([[1, 2], [2, 4]]), Matrix([3, 6])
A.gauss_jordan_solve(b)                     # underdetermined → (sol, params, free_idx?)
Matrix([[1, 2], [3, 4]]).cramer_solve(Matrix([1, 1]), det_method='laplace')   # no pivoting divisions on symbolic entries
```

`det(method='bareiss')` is fraction-free; `'lu'` introduces divisions and fails on rank-deficient symbolics. `'domain-ge'` routes through `DomainMatrix` and respects polynomial domain.

### MatrixSymbol & matrix-expression algebra

```python
A = MatrixSymbol('A', 3, 3); B = MatrixSymbol('B', 3, 3)
expr = (A.T*A).I * B                        # symbolic; no entry expansion
(A*B)[1, 2]                                 # specific entry
Matrix(A)                                   # 3x3 ImmutableMatrix of A[i,j]

# Block algebra — preserve block structure during manipulation
A_, B_, C_, D_ = [MatrixSymbol(n, 2, 2) for n in 'ABCD']
X = BlockMatrix([[A_, B_], [C_, D_]])
X.schur('A')                                # -C*A**-1*B + D
L, D, U = X.LDUdecomposition()
block_collapse(L*D*U)                       # reconstructs X
```

Stay in `MatrixSymbol` + `MatMul` algebra — avoid `as_explicit()` until you need component output. `block_collapse` is the "simplify" of block algebra; preserves block structure while flattening identities `I*B = B`, `0*B = 0`.

### Index gymnastics — bridge between matrix algebra and Einstein summation

```python
from sympy.matrices.expressions import MatrixExpr
from sympy.tensor.array.expressions import convert_indexed_to_array, convert_matrix_to_array, convert_array_to_matrix

# Σ_j A[i,j] B[j,k] — express in matrix form
i, j, k, N = symbols('i j k N', integer=True)
A, B = MatrixSymbol('A', N, N), MatrixSymbol('B', N, N)
MatrixExpr.from_index_summation(Sum(A[i,j]*B[j,k], (j, 0, N-1)))   # A*B
MatrixExpr.from_index_summation(Sum(A[j,i]*B[j,k], (j, 0, N-1)))   # A.T*B
MatrixExpr.from_index_summation(Sum(A[i,i], (i, 0, N-1)))          # Trace(A)

A3, B3 = MatrixSymbol('A', 3, 3), MatrixSymbol('B', 3, 3)
convert_indexed_to_array(Sum(A3[i,j]*B3[j,k], (j,0,2)), [i, k])
# ArrayContraction(ArrayTensorProduct(A, B), (1, 2))
```

Stay in array-expression layer for symbolic tensor algebra over `MatrixSymbol`/`ArraySymbol`; `as_explicit()` blows up combinatorially.

---

## Tensor Algebra — `sympy.tensor.tensor`

The serious tool. Index-typed, BSGS canonicalization, multiterm-symmetry-aware.

```python
from sympy.tensor.tensor import (
    TensorIndexType, TensorHead, TensorSymmetry,
    tensor_indices, tensor_heads, riemann_cyclic, TensorManager
)

Lorentz = TensorIndexType('Lorentz', dummy_name='L')   # symmetric metric (default)
m0, m1, m2 = tensor_indices('m0 m1 m2', Lorentz)

# Antisymmetric F_{μν}
asym = TensorSymmetry.fully_symmetric(-2)   # negative rank → antisymmetric
F = TensorHead('F', [Lorentz, Lorentz], asym)

# Canonicalize: F^{μν} F_{νμ} = -F^{μν} F_{μν}
A = TensorHead('A', [Lorentz, Lorentz], asym)
(A(m0, -m1) * A(m1, -m0)).canon_bp()
# -A(L_0, L_1)*A(-L_0, -L_1)

# Cyclic trace of antisymmetric is zero
(A(m0,-m1) * A(m1,-m2) * A(m2,-m0)).canon_bp()         # 0

# Riemann monoterm symmetries; cyclic (Bianchi) identity is multiterm — apply separately
i, j, k, l = tensor_indices('i j k l', Lorentz)
R = TensorHead('R', [Lorentz]*4, TensorSymmetry.riemann())
expr = R(i,j,k,l) * (R(-i,-j,-k,-l) - 2*R(-i,-k,-j,-l))
riemann_cyclic(expr)                                    # 0

# Component evaluation: F_{μν} in Lorentz signature
from sympy import diag, symbols
i0, i1 = tensor_indices('i0 i1', Lorentz)
Ex, Ey, Ez, Bx, By, Bz, c = symbols('E_x E_y E_z B_x B_y B_z c')
repl = {Lorentz: diag(1, -1, -1, -1),
        F(-i0, -i1): [[0, Ex/c, Ey/c, Ez/c],
                      [-Ex/c, 0, -Bz, By],
                      [-Ey/c, Bz, 0, -Bx],
                      [-Ez/c, -By, Bx, 0]]}
F(i0, i1).replace_with_arrays(repl, [i0, i1])           # raised form via metric

# Custom commutation (graded algebras, BRST, supersymmetry)
G  = TensorHead('G',  [Lorentz], TensorSymmetry.no_symmetry(1), 'Gcomm')
GH = TensorHead('GH', [Lorentz], TensorSymmetry.no_symmetry(1), 'GHcomm')
TensorManager.set_comm('Gcomm', 'GHcomm', 0)            # commute with each other
(GH(m1)*G(m0)).canon_bp()                                # G(m0)*GH(m1)
```

- **`canon_bp()` is the single canonical-form operation.** Monoterm slot symmetries + dummy renaming + sign tracking through Butler-Portugal. Never compare two `TensMul` for equality before `canon_bp`.
- `TensorSymmetry.fully_symmetric(rank)` — positive rank symmetric, negative antisymmetric.
- `TensorSymmetry.direct_product(2, -2)` — first pair symmetric, second pair antisymmetric. Mixed-symmetry tensors.
- `TensorSymmetry.riemann()` — monoterm Riemann symmetries only (cyclic identity is multiterm — `riemann_cyclic` handles separately).
- Metric is **symmetric by default** (`metric_symmetry=1`); for symplectic / antisymmetric use `metric_symmetry=-1` and read sign conventions carefully.
- Multiterm symmetries (Bianchi I/II, generalized Killing) are not in BSGS — apply by hand on top of `canon_bp`.

### N-dim Array — explicit components

```python
from sympy import Array, tensorproduct, tensorcontraction, tensordiagonal, derive_by_array, permutedims

C = Array([[x,y],[z,t]]); D = Array([[2,1],[0,-1]])
tensorcontraction(tensorproduct(C, D), (1, 2))  # = C·D
tensorcontraction(C, (0, 1))                    # trace(C) = x+t
tensordiagonal(C, (0, 1))                       # [x, t] — diagonal as new axis (no sum)

basis = [x, y, z]
ax = derive_by_array([exp(x), sin(y*z), t], basis)   # Jacobian, shape (3, 3)
tensorcontraction(ax, (0, 1))                         # divergence

T3 = Array(range(8)).reshape(2, 2, 2)
permutedims(T3, index_order_old="cba", index_order_new="abc")   # reverse axes
```

Differentiation prepends derivative axes: `B[j_M ... j_1, i_1 ... i_N]`.

---

## Differential Geometry — `sympy.diffgeom`

```python
from sympy.diffgeom import (Manifold, Patch, CoordSystem, TensorProduct as TP,
                            Differential, LieDerivative, Commutator,
                            metric_to_Christoffel_2nd, metric_to_Riemann_components,
                            metric_to_Ricci_components)
from sympy.diffgeom.rn import R2, R2_r, R2_p, R3_r, R3_s

# Build chart with explicit transformation
m = Manifold('M', 2); p = Patch('P', m)
x, y = symbols('x y', real=True); r, th = symbols('r theta', nonnegative=True)
rel = {('Car','Pol'): [(x,y), (sqrt(x**2+y**2), atan2(y,x))],
       ('Pol','Car'): [(r,th), (r*cos(th), r*sin(th))]}
Car = CoordSystem('Car', p, (x,y), rel)
Pol = CoordSystem('Pol', p, (r,th), rel)
Car.jacobian(Pol)                            # symbolic Jacobian
Car.jacobian_determinant(Pol)                # 1/sqrt(x**2+y**2)

# Forms and fields
fx, fy = R2_r.base_scalars()
e_x, e_y = R2_r.base_vectors()
e_rho, e_theta = R2_p.base_vectors()
g = Function('g')
Differential(g(fx, fy))                      # exterior derivative
Differential(Differential(fx*fy))            # 0  — d² = 0 hard-wired
LieDerivative(e_x, e_rho)                    # = Commutator(e_x, e_rho) on vector fields
Commutator(e_x, e_y)                         # 0

# Metric → Christoffel → Riemann → Ricci
g_m = exp(2*R2.r)*TP(R2.dr, R2.dr) + R2.r**2 * TP(R2.dtheta, R2.dtheta)
Gamma2 = metric_to_Christoffel_2nd(g_m)      # NDimArray indexed [up, down, down]
Rmn    = metric_to_Riemann_components(g_m)
Ric    = metric_to_Ricci_components(g_m)

# Schwarzschild-style 2D r-t slab (extend to 4D the same way)
M = symbols('M', positive=True)
m = Manifold('Sch', 2); p = Patch('U', m)
t, r = symbols('t r', real=True)
S = CoordSystem('S', p, (t, r))
dt, dr = S.base_oneforms()
fr = S.base_scalar(1)                        # r as scalar field
g_sch = -(1 - 2*M/fr)*TP(dt, dt) + (1 - 2*M/fr)**(-1)*TP(dr, dr)
metric_to_Christoffel_2nd(g_sch)             # symbolic Γ^a_{bc}
```

Build metric as `TP` of base 1-forms; run `metric_to_Christoffel_*` / `metric_to_Riemann_components`. Geometric content stays as forms; descend to component arrays last. `metric_to_Christoffel_*` returns an `ImmutableDenseNDimArray` — index with `Gamma[a, b, c]` (upper index first); `.tolist()` gives nested lists.

`CoordinateSymbol.rewrite(other_chart)` switches expression between charts while preserving algebraic identity.

---

## Lie Algebras — `sympy.liealgebras`

```python
from sympy.liealgebras.cartan_type import CartanType
from sympy.liealgebras.root_system import RootSystem
from sympy.liealgebras.weyl_group import WeylGroup
from sympy.liealgebras.cartan_matrix import CartanMatrix

c = CartanType('A4')
c.dimension(); c.rank(); c.simple_root(1); c.cartan_matrix(); c.positive_roots()
c.roots()                                     # n*(n+1) total

# Series differentiation lives in Cartan matrix last row
CartanType('B4').cartan_matrix()              # short last simple root
CartanType('C4').cartan_matrix()              # long last simple root
CartanType('D4').cartan_matrix()              # forked last node
CartanType('G2').cartan_matrix()              # [[2,-1],[-3,2]]  triple bond

rs = RootSystem("A3")
rs.add_simple_roots(1, 2)                     # closure check + sum
rs.add_as_roots([1,0,-1,0], [0,0,1,-1])
print(rs.dynkin_diagram())

W = WeylGroup("D4")
W.group_order()                               # 192.0  (= 2³ · 4!)
W.matrix_form('r2*r3')                        # ImmutableMatrix
W.element_order('r1*r4*r2')
```

`RootSystem.add_as_roots(r1, r2)` is closure-checked; plain vector addition will produce non-roots silently.

`dimension()` returns the ambient embedding dimension (5 for A4), `rank()` the rank (4). `basis()` is not the rank: it returned 15 for A4 in SymPy 1.14, which is dim sl(4) rather than dim sl(5) = 24, so don't trust it. `CartanType.simple_root(i)` and `RootSystem.simple_roots()` (a dict) are 1-indexed (Bourbaki), not 0-indexed; `CartanType` has no `simple_roots()`.

---

## Quantum / HEP

### Quantum operator algebra — `sympy.physics.quantum`

```python
from sympy.physics.quantum import (Operator, HermitianOperator, UnitaryOperator,
                                   Bra, Ket, Dagger, Commutator, AntiCommutator,
                                   InnerProduct, OuterProduct, TensorProduct)
from sympy.physics.quantum.qapply import qapply
from sympy.physics.quantum.represent import represent

A = Operator('A'); B = Operator('B'); C = Operator('C')
((A + B)**3).expand()       # preserves non-commutativity through expand

# Dagger distributes on Mul (reverses), on Add, on Pow (does NOT reverse), on TP (does NOT reverse slots)
Dagger(A*B)                  # Dagger(B)*Dagger(A)
Dagger(A**2)                 # Dagger(A)**2
Dagger(TensorProduct(A, B))  # Dagger(A) ⊗ Dagger(B)  — same slot order

# Distribute tensor product over addition only on demand
TensorProduct(A + B, C).expand(tensorproduct=True)   # A⊗C + B⊗C

# Represent in chosen basis
from sympy.physics.quantum.spin import JzKet, Jz
represent(JzKet(1, 0), basis=Jz)
```

- **`tensor_product_simp` is deprecated since 1.14.** Use `expand(tensorproduct=True)` and `Dagger`.
- `IdentityOperator` deprecated since 1.14 — use scalar `S.One`.
- `A*B == B*A` is `False` even if mathematically commuting — use `Symbol(..., commutative=True)` or carry explicit `Commutator(A, B)`.

### HEP — gamma matrices, Dirac trace, Kahane

```python
from sympy.physics.hep.gamma_matrices import GammaMatrix as G, LorentzIndex, gamma_trace, kahane_simplify
from sympy.tensor.tensor import tensor_indices, TensorHead
i0, i1, i2 = tensor_indices('i0:3', LorentzIndex)
p = TensorHead('p', [LorentzIndex])          # tensor_heads('p', ...) returns a single head, not a list
ps = p(i0)*G(-i0)

gamma_trace(G(i0)*G(i1))                    # 4*metric(i0, i1)
gamma_trace(ps*ps) - 4*p(i0)*p(-i0)         # 0
kahane_simplify(G(i0)*G(i1)*G(-i0))         # -2*GammaMatrix(i1)
```

`gamma_trace` for a single closed γ-line; split disjoint traces with `extract_type_tens` first. `kahane_simplify` cancels contracted γ's via Kahane's algorithm — the prefactor outside is NOT carried; handle separately.

---

## Mechanics — Vector / Mechanics / Beam

### Reference frames and kinematics

```python
from sympy.physics.vector import ReferenceFrame, Point, dynamicsymbols
q1, q2 = dynamicsymbols('q1 q2')
N = ReferenceFrame('N'); A = ReferenceFrame('A')
A.orient_body_fixed(N, (q1, q2, 0), 'XYX')   # exposes Euler structure
A.dcm(N)                                      # 3x3 DCM

P = Point('P'); Q = P.locatenew('Q', q1*N.x + q2*N.y)
P.set_vel(N, 0)
Q.vel(N)                                      # = q1.diff(t)*N.x + q2.diff(t)*N.y

(A.x).dt(N)                                   # time-derivative of A.x in N
(A.x).express(N)                              # frame-projected
```

`Vector.dt(frame)` honors that the same vector has different time-derivatives in different frames — never strip the frame to differentiate components manually.

### Kane / Lagrange equations of motion

```python
from sympy.physics.mechanics import (Particle, RigidBody, KanesMethod,
                                     LagrangesMethod, Lagrangian, inertia,
                                     ReferenceFrame, Point, dynamicsymbols)
N = ReferenceFrame('N')
m, c, k = symbols('m c k')
q, u = dynamicsymbols('q u'); qd = dynamicsymbols('q', 1)

# Kane
P = Point('P'); P.set_vel(N, u*N.x)
pa = Particle('pa', P, m)
KM = KanesMethod(N, q_ind=[q], u_ind=[u], kd_eqs=[qd - u])
fr, frstar = KM.kanes_equations([pa], [(P, (-k*q - c*u)*N.x)])
KM.mass_matrix; KM.forcing
KM.linearize(A_and_B=True)[0]

# Lagrange
P.set_vel(N, qd*N.x); Pa = Particle('Pa', P, m); Pa.potential_energy = k*q**2/2
L = Lagrangian(N, Pa)
LM = LagrangesMethod(L, [q], forcelist=[(P, -c*qd*N.x)], frame=N)
LM.form_lagranges_equations()
LM.rhs()
```

For symbolic singular configurations, switch `kd_eqs_solver='CRAMER'` — default `'LU'` zero-divides.

### Beam — singularity functions

```python
from sympy.physics.continuum_mechanics.beam import Beam
E, I, R1, R2 = symbols('E I R1 R2')
b = Beam(4, E, I)
b.apply_load(R1, 0, -1)                 # point load at x=0
b.apply_load(6, 2, 0)                   # UDL starting at x=2
b.apply_load(R2, 4, -1)
b.bc_deflection = [(0, 0), (4, 0)]
b.solve_for_reaction_loads(R1, R2)
b.shear_force(); b.bending_moment(); b.slope(); b.deflection()
b.deflection().rewrite(Piecewise)       # piecewise per region
```

Order: -2 moment, -1 point, 0 UDL, 1 ramp, 2 parabolic. Composite beams via `join`; rotation/sliding hinges via `apply_rotation_hinge`/`apply_sliding_hinge`. Influence-line diagrams via `solve_for_ild_*`.

---

## Units, Control, etc.

```python
from sympy.physics.units import speed_of_light, meter, kilometer, second, ampere, gram, convert_to
from sympy.physics.units.systems.si import SI
from sympy.physics.units.systems.cgs import cgs_gauss
from sympy.physics.units.util import quantity_simplify

convert_to(speed_of_light, [meter, second])           # 299792458*meter/second
convert_to(ampere, [meter, gram, second], cgs_gauss)  # 149896229*sqrt(gram)*meter**(3/2)/(50*second**2)
quantity_simplify(meter/kilometer)                    # 1/1000
```

Unit system is the gating predicate: SI vs cgs_gauss treats current differently.

```python
from sympy.physics.control.lti import TransferFunction, Series, Parallel
s, a = symbols('s a')
G = TransferFunction(s + a, s**2 + s + 1, s)
H = TransferFunction(1, s + 2, s)
G.poles(); G.zeros(); G.dc_gain(); G.is_stable()
TransferFunction.from_zpk([1,2,3], [4,5,6], 7, s)
(G + H).doit()                          # Parallel evaluated
((G + H) * H).doit()
```

`is_stable()` returns `None` (don't know) when sign assumptions are insufficient — never treat falsy as "unstable" without distinguishing `False` vs `None`.

---

## Polynomial Algebra over Chosen Domains

### Domain choice gates everything

```python
from sympy import Poly, QQ, ZZ, GF, sqrt, I, factor, groebner, resultant, real_roots, count_roots, CRootOf

# Same expression, different structure under different domains
factor(x**4 + 1)                                  # irreducible over QQ
factor(x**4 + 1, extension=sqrt(2))               # 2 quadratic factors
factor(x**4 + 1, gaussian=True)                   # over QQ(i) — 4 linear
factor(x**2 + 1, modulus=2)                       # (x + 1)**2 over GF(2)

# Build over an algebraic number field
K = QQ.algebraic_field(sqrt(2))
p = Poly(x**2 - 2, x, domain=K)
p.factor_list()                                   # (1, [(x - sqrt(2), 1), (x + sqrt(2), 1)])

# Resultant for elimination — eliminate y between two curves
elim = resultant(x**2 + y**2 - 1, x*y - a, y)     # polynomial in x and a only

# Groebner basis with elimination ordering
G = groebner([x*y - 2*y, 2*y**2 - x**2], x, y, order='lex')
# G[-1] is purely in y — elimination ideal I ∩ Q[y]
G.contains(2*x**3 + y**3 + 3*y)                   # ideal-membership

# Real roots with exact algebraic identity
p = (x + 7)*(x**2 - 2)*(x**3 + x + 1)
real_roots(p)                                     # [-7, -sqrt(2), CRootOf(...), sqrt(2)]
real_roots(p, radicals=False)                     # all CRootOf
count_roots(x**4 - 4, -3, 3)                       # 2  (real interval)
count_roots(x**4 - 4, 0, 1 + 3*I)                  # 1  (complex rectangle)

# Square-free norm — pull poly over Q(α) back to square-free poly over Q
from sympy import sqf_norm
sqf_norm(x**2 + 1, extension=[sqrt(3)])           # ([1], shifted, norm_over_QQ)

# Galois group — number-theoretic invariant
Poly(x**4 - 2).galois_group(by_name=True)
# (S4TransitiveSubgroups.D4, ...)
```

- `Poly` carries `domain`. After `factor` you get an `Expr` and the domain info is lost — work in `Poly` and call `as_expr()` last for pipelines that need invariant domain.
- `Poly(x**2 + sqrt(3))` defaults to domain `EX` (expression domain) — most algorithms degrade. Always pass `extension=sqrt(3)` or `domain=QQ.algebraic_field(sqrt(3))`.
- `CRootOf(f, k).evalf(n)` for n-digit numerical evaluation without losing symbolic identity. `CRootOf` instances substitute, compare, persist in `args`.
- `real_roots` over `roots`: `roots()` uses radical formulae and suffers casus irreducibilis; `real_roots()` uses `CRootOf` and guarantees `r.is_real is True`.
- For Groebner: `lex` exposes elimination ideals (last polynomials in fewest vars); `grevlex` is fastest but doesn't eliminate.

### Domain unification chain

`GF(p) < ZZ < QQ < RR < CC < ALG < K[X] < K(X) < EX`. Use `K.unify(K1)` to find minimal common domain.

`K.div(a, b)` returns `(quo, rem)` consistently over fields and rings — Python `//` and `/` are unsafe over `gmpy.mpq`.

### AGCA — modules, ideals, syzygies

```python
from sympy import QQ, Poly
from sympy.polys.agca import homomorphism
from sympy.polys.agca.extensions import FiniteExtension
from sympy.abc import x, y, t

# Coordinate ring + ideal at origin
R = QQ.old_poly_ring(x, y)
F = R.free_module(2)
S = F.submodule([x, x]); T = F.submodule([y, y])
S.intersect(T)                          # <[x*y, x*y]>
S.module_quotient(T)                    # <y>  — ideal {f : f·T ⊂ S}

M = R.free_module(2).submodule([x, 2*x], [y, 2*y])
M.syzygy_module()                       # <[y, -x]>  — relation y·(x,2x) - x·(y,2y) = 0

# Local ring at origin (ilex order) — nodal cubic
lr = QQ.old_poly_ring(x, y, order="ilex") / [y**2 - x**3]

# Z[√2] as monogenic finite extension — exact arithmetic
R = FiniteExtension(Poly(x**2 - 2))
R(1 + x) * R(3 - 2*x)                    # x - 1
F = FiniteExtension(Poly(x**3 + x**2 + 2, modulus=5))   # GF(5^3)
```

`syzygy_module()` is the primitive — kernels, intersections, ideal quotients reduce to syzygies. `ilex` order = local ring at origin (singularity invariants); `lex`/`grevlex` give global ring.

AGCA uses **legacy** `old_poly_ring`, not the modern `Domain` system — `QQ[x]` (modern) is *not* `QQ.old_poly_ring(x)`.

---

## Numerics & Code Generation

### Speed tiers

| Tool | Speed | Use |
|---|---|---|
| `lambdify(..., "numpy")` | ~10 ns/elem | vector numerics |
| `lambdify(..., "math")` | ~1 μs | scalar |
| `lambdify(..., "jax"/"cupy")` | ~10 ns/elem GPU | autodiff/JIT |
| `lambdify(..., "mpmath")` | slower | arbitrary precision |
| `ufuncify(args, expr)` | ~10 ns/elem | compiled (f2py/Cython) |

### `lambdify`

```python
import numpy as np
f = lambdify(x, sin(x)/x, "numpy"); f(np.linspace(1, 10, 10000))
h = lambdify((x,y), sin(x+y) + cos(x+y)**2, "numpy", cse=True)   # CSE before code-gen
```

**SECURITY**: `lambdify` uses `exec`. Never lambdify untrusted strings. `Piecewise` lambdified to numpy becomes `numpy.select`, which (like `np.where`) evaluates every branch on the whole array — `Piecewise((1/x, x > 0), (0, True))` still divides by zero at `x = 0`. Guard the expression itself or use `errstate`.

### Pre-codegen pipeline (canonical)

1. Symbolic simplification
2. `cse(expr)` — common subexpression elimination
3. `optimize(_, optims_c99)` — `expm1_opt`, `log1p_opt`, `exp2_opt`, `log2_opt`
4. `create_expand_pow_optimization(limit)(expr)` — `x**3 → x*x*x` (**critical for C**: `pow(x,2)` much slower than `x*x` on most hardware)
5. Print with `ccode`/`fcode`/`pycode`/`rust_code`/`julia_code`

### `MatrixSolve` over explicit inversion

```python
from sympy import MatrixSymbol, Q, assuming
from sympy.codegen.rewriting import optimize, matinv_opt
A = MatrixSymbol('A', 3, 3); x = MatrixSymbol('x', 3, 1)
with assuming(Q.fullrank(A)):              # without this the rewrite does nothing
    expr = optimize(A.I * x, [matinv_opt])  # MatrixSolve(A, vector=x)
lambdify((A, x), expr, "numpy")            # prints numpy.linalg.solve(A, x)
```

Never `inv(A) @ b` in generated code.

[docs: utilities/lambdify.html, modules/codegen.html]

---

## Cross-cutting Best Practices

- **Define symbols with `symbols()` / `Symbol()`**; never with `sympify`/`S`/strings. String inputs lose assumption info — `solve('x**2 - 1')` parses fresh assumption-less `x`.
- **Add assumptions when known.** `Symbol('x', positive=True)` gates which simplifications fire.
- **Exact rationals over floats.** `Rational(1, 2)`, not `0.5`. `sympy.pi`, not `math.pi`. Float-poisoned expressions silently refuse to factor: `factor(x**2.0 - 1)` returns `x**2.0 - 1`.
- **Avoid `simplify()` in pipeline code** — use targeted ops.
- **Don't hardcode symbols inside functions** — pass them as parameters.
- **Don't store extra attributes on SymPy objects** — store in `args` or in a parallel dict keyed by the (immutable, hashable) object.
- **Don't override `__eq__`** on custom SymPy classes — `==` is structural; use `equals` for mathematical equality.
- **Avoid heavy automatic evaluation.** Keep `eval`/`__new__` light, push simplification into `doit` or specialized `_eval_*` methods.
- **Three-valued logic.** Always handle `None`:
  ```python
  if x.is_positive is True: ...
  elif x.is_positive is False: ...
  else: # unknown
  ```
- **`Piecewise` over Python `if`** when condition involves symbolic inequalities — `if x > 0:` raises `TypeError: cannot determine truth value of Relational`.
- **`evalf(n)` not `math.*`** for arbitrary-precision: `sin(1).evalf(30)`. mpmath underlies it.
- **Symbols with same name but different assumptions are unequal.** Always reuse the same Symbol object across an expression's life.
- **Storing SymPy expressions in numpy `dtype=object` arrays** breaks every ufunc call. Convert via `lambdify` first.
- **`Float` arithmetic in SymPy carries IEEE loss-of-significance.** Extend precision via `Float('...', n_digits)` plus arbitrary-prec `evalf`.
- **CSE is structure-preserving.** `cse(expr)` returns `(replacements, [reduced])` exposing reusable structure as named bindings.

---

## Decision Trees

### "I have an algebraic expression and want it in a different form."

- Want lowest-terms rational: `cancel`.
- Want factored: `factor(extension=, modulus=, gaussian=, domain=)`.
- Want partial fractions: `apart(full=False / True)`.
- Want a single fraction: `together`.
- Want grouped by a symbol: `collect`.
- Want a different *function basis* (trig ↔ exp, gamma ↔ factorial): `rewrite(target)`.
- Want assumption-aware simplification (Abs, sign, parity, branches): `refine(expr, assumption)`.
- Want trig normal form: `trigsimp(method=)` or named TR rule from `sympy.simplify.fu`.
- Want radicals rationalized: `radsimp(symbolic=False)`.
- Want nested radicals denested: `sqrtdenest`.
- Want hyper / Meijer G simplified: `hyperexpand`.
- Triage / unsure: `simplify(measure=, ratio=)` interactively, then commit to a named op.

### "I have a function and want its behavior."

- At a point: `series(f, x, x0, n, dir)`. Strip with `.removeO()`.
- All terms (closed-form coefficients): `fps`.
- Periodic: `fourier_series(f, (x, a, b))`; derive related via `shift`/`scale`.
- Limit: `limit(f, x, x0, dir)`. If stalls: `gruntz` directly. For sequences: `limit_seq`.
- Asymptotic: `gruntz` with `mrv` introspection.
- Residue at a pole: `residue(f, x, x0)`. Uses Laurent series internally.
- Acceleration of slow series: `richardson` / `shanks`.

### "I have a system to solve."

- Linear: `linear_eq_to_matrix` → `linsolve`. Or `Matrix.gauss_jordan_solve` for free parameters.
- Polynomial / mixed: `nonlinsolve` (Groebner). `factor_system` to decompose into irreducible components first if parametric.
- Single transcendental in known class: `solveset(eq, x, domain=S.Reals)`.
- ODE: `classify_ode`, pick named hint, `dsolve(... hint='...')`. Verify with `checkodesol`.
- ODE system: `dsolve_system(eqs, funcs, ics=)`.
- PDE 1st-order linear: `pdsolve`. General PDE: `pde_separate_*` then ODE.
- Linear recurrence: `rsolve(f, y(n), init=)`. For coefficient sequence basis: `rsolve_hyper`.
- Inequality: `solveset(rel, x, S.Reals)` or `reduce_rational_inequalities`.
- Diophantine: `diophantine(eq, syms=, permute=)`. Use `find_DN` / `transformation_to_DN` to expose Pell structure.

### "I have a tensor expression and want to simplify it."

- Step 1: ensure all `TensorHead`s have correct `TensorSymmetry`.
- Step 2: `canon_bp()` — Butler-Portugal canonical form for monoterm symmetries.
- Step 3: For multiterm symmetries (Bianchi, etc.): apply `riemann_cyclic` or hand-coded reductions.
- Step 4: For metric contractions: `contract_metric(g)`, then `canon_bp()` again to converge.
- Step 5: For component output: `replace_with_arrays(repl, indices)`.

### "I have a model and want fast numeric evaluation."

- Single scalar evaluation: `expr.subs(...).evalf(n)`.
- Vector / array, simple: `lambdify(args, expr, "numpy")`.
- Vector, large expression: `lambdify(args, expr, "numpy", cse=True)`.
- Compile once, run hot: `ufuncify` (numpy ufunc) or `autowrap` (callable, f2py/Cython backend).
- Generate source: `ccode` / `fcode` / `pycode` + `codegen` for files. Apply `optims_c99` and `create_expand_pow_optimization` first.
- GPU / autodiff: `lambdify(..., "jax")` or `"cupy"`.
- Linear solve in generated code: never invert — `MatrixSolve(A, b)` via `assuming(Q.fullrank(A))` + `matinv_opt`.

---

## Verification Discipline

Solver outputs are not contracts. Always verify:

| Solver | Verifier |
|---|---|
| `solveset` / `solve` / `linsolve` / `nonlinsolve` | `checksol(eq, sym, sol)` |
| `dsolve` / `dsolve_system` | `checkodesol(ode, sol)` |
| `pdsolve` | `checkpdesol(pde, sol)` |
| `rsolve` | substitute back, verify |
| `gosper_sum` | `expand(g_{n+1} - g_n - f_n) == 0` |
| `factor` | multiply factors, verify against original |
| `gcd` / `lcm` / `cofactors` | verify `gcd(f,g) * cofactors[0] == f`, etc. |
| Matrix decomposition | reconstruct, compare entrywise via `.equals` |
| `series` | `expr - series(expr).removeO()` should be `O(...)`-bounded |
| Tensor `canon_bp` | apply twice, check fixed point |

`(False, residual)` from a checker is the only honest failure signal. Empty `[]` / `set()` from a solver is ambiguous (no roots? unsupported class? all roots filtered by `check=True`?).

---

## Pointers Back to Source

Every section above maps to canonical doc URLs:

- Assumptions: https://docs.sympy.org/latest/guides/assumptions.html · /modules/assumptions/{ask,refine,predicates,assume}.html
- Simplification: /modules/simplify/{simplify,trigsimp,powsimp,radsimp,sqrtdenest,fu,hyperexpand,combsimp}.html · /tutorials/intro-tutorial/simplification.html
- Manipulation: /tutorials/intro-tutorial/manipulation.html · /modules/core.html (`expand`, `rewrite`, `subs`, `xreplace`, `replace`, `Wild`, `doit`, `UnevaluatedExpr`)
- Polynomials: /modules/polys/{reference,domainsref,agca,internals}.html
- Calculus: /modules/calculus/index.html · /modules/integrals/integrals.html · /modules/concrete.html
- Series: /modules/series/{series,limits,formal,fourier,sequences}.html
- Solvers: /modules/solvers/{solvers,solveset,ode,pde,inequalities,diophantine}.html (recurr is consolidated under solvers.html)
- Linear algebra: /modules/matrices/{matrices,immutablematrices,expressions,dense}.html
- Tensors: /modules/tensor/{index,tensor,array,indexed,array_expressions}.html
- Physics: /modules/physics/{index,vector/index,mechanics/index,quantum/index,hep/index,units/index,control/index,continuum_mechanics/index}.html
- Differential geometry: /modules/diffgeom.html
- Lie algebras: /modules/liealgebras/index.html
- Code generation: /modules/{numeric-computation,codegen,printing}.html · /modules/utilities/lambdify.html
- Best practices: /explanation/best-practices.html
