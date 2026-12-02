---
name: galois
description: >-
  Use when doing exact arithmetic over finite fields GF(p) or GF(p^m) in Python
  with galois (Hostetter, checked on 0.4.11): building fields and FieldArrays,
  element representations and JIT compile modes, linear algebra and polynomials
  over GF, irreducible/primitive/Conway polynomials, minimal polynomials,
  Frobenius orbits, field trace and norm, number-theory helpers, NTT/INTT,
  Berlekamp-Massey and LFSRs, Lagrange interpolation, and BCH/Reed-Solomon
  codes. Doctrine: choose the defining polynomial deliberately (Conway by
  default); field classes are global singletons, so switch repr in a with-block;
  stay in the field; a Python int multiplier is scalar multiplication while
  GF(k) is an element; lock the NTT modulus with a GF(p) array.
---
# Finite Fields in `galois` 0.4

Checked against galois 0.4.11 (Matt Hostetter, MIT license) with NumPy 2.5 and Numba 0.68 on Python 3.12. Install with `uv pip install galois`; the first arithmetic call on a new field JIT-compiles its ufuncs, so expect a few seconds of startup per field.

## When to Use

- Exact arithmetic in $\mathrm{GF}(p)$ or $\mathrm{GF}(p^m)$ - solving a linear system, factoring a polynomial, running an NTT, computing a discrete log, all with no floating-point error.
- Galois-theoretic computations: minimal polynomial of an element, Frobenius orbits, field trace and field norm, primitive elements, normal elements, distinct-degree factorization (Galois group structure of $f$).
- Number-theoretic primitives over multi-precision integers: prime tests, Euler $\varphi$, Carmichael $\lambda$, totatives, integer factorization (Cunningham → primality → trial → Pollard rho).
- NTT-based convolution / polynomial multiplication over $\mathrm{GF}(p)$ (radix-2 Cooley-Tukey when $N \mid p - 1$).
- Sequence / LFSR analysis with Berlekamp-Massey - recover minimal characteristic polynomial of a linear recurrence.
- Forward error correction: BCH and Reed-Solomon codes over $\mathrm{GF}(q)$.
- Reed-Solomon-style polynomial interpolation via `lagrange_poly`.
- Building research artifacts that need *exact* results in a chosen extension field (the Conway-polynomial default keeps subfield embeddings consistent).

Do **not** load this skill for tasks that don't actually need a finite field - generic `numpy` / `scipy` / `sympy` work belongs to those skills.

> **Disclaimer (from upstream):** arithmetic is **not constant-time**. Do not use `galois` for production cryptography.

---

## Doctrine - the four rules

1. **Choose the defining polynomial deliberately.** `GF(p**m)` defaults to the Conway polynomial $C_{p,m}$ - *the* canonical primitive polynomial that is also compatible with every subfield: for each $n \mid m$, $C_{p,m}(x) \mid C_{p,n}\big(x^{r}\big)$ with $r = (p^m-1)/(p^n-1)$, so $x^r$ in $\mathrm{GF}(p^m)$ is the Conway generator of $\mathrm{GF}(p^n)$. Pick a different `irreducible_poly` only when you need a specific representation (e.g. AES uses $x^8 + x^4 + x^3 + x + 1$, which is irreducible but **not primitive**). The choice gates which element is `x`, which is the primitive root, and how subfield embeddings work.

2. **Singletons are global.** `galois.GF(3**5)` returns *the same class* every call, keyed by `(order, irreducible_poly, primitive_element)`. Mutating `compile` or `repr` on the class affects every existing array of that subclass everywhere in the process. Use `with GF.repr("power"):` for local switches.

3. **Stay in the field.** `np.linalg.solve`, `np.linalg.inv`, `np.linalg.det`, `np.fft.fft`, `np.convolve`, `np.add.reduce`, `np.multiply.outer` - every numpy primitive dispatches to JIT-compiled $\mathrm{GF}$ ufuncs. Do not drop to Python integers, raw NumPy ints, or `sympy.Rational` mid-pipeline; you'll lose the JIT and force `np.object_`.

4. **A Python `int` multiplier is scalar multiplication; `GF(k)` is a field element.** `x * 3` means `x + x + x`, i.e. $(3 \bmod p)\cdot x$, which is `0` in characteristic 3. `GF(k)` is the element whose *integer representation* is $k$: in a prime field it equals $k\cdot 1$, so `x * k == GF(k) * x`; in an extension field it is a polynomial element, and the two differ (in `GF(3**5)`, `GF(7) * 3 == 0` but `GF(3) * GF(7) == 21`). Decide which one the math means. Integer exponents are ordinary field powers: `x ** 3 == x * x * x`.

---

## Field Construction

```python
GF = galois.GF(3**5)              # factor 3**5; default Conway poly, repr "int", compile "auto"
GF = galois.GF(3, 5)              # explicit (p,m) - avoids factoring p**m for large fields (e.g. GF(2,100))
```

Full kwargs: `irreducible_poly=` (default Conway), `primitive_element=`, `verify=True`, `compile=` ("auto"|"jit-lookup"|"jit-calculate"|"python-calculate"), `repr=` ("int"|"poly"|"power").

**Singleton model**: `galois.GF(3**5) is galois.GF(3**5)` - true. But `galois.GF(3**5, irreducible_poly=...) is galois.GF(3**5)` - **false**. Two isomorphic-but-differently-defined fields are distinct classes; arrays don't interoperate. Class hierarchy: `Array → FieldArray → GF` (also `numpy.ndarray`).

**AES**: $\mathrm{GF}(2^8)$ with $x^8+x^4+x^3+x+1$ is irreducible but NOT primitive: `x` is not a generator (galois picks `x + 1`, integer `3`). Use `GF(2**8, irreducible_poly=...)`.

[docs: `galois.GF`, basic-usage/array-classes]

---

## `FieldArray` Construction

`GF(...)` is the everyday call; the alternates below are PascalCase classmethods modeled on numpy's `Identity` / `arange` / `random`.

```python
GF([1, 2, 3])                       # 1-D from values in {0..p^m-1} or poly-strings
GF.Identity(n)                      # (n,n) identity over GF
GF.Zeros(shape); GF.Ones(shape)
GF.Random(shape, *, seed=None)
GF.Range(start, stop, step=1)       # 1-D arange in field-element order
GF.Vandermonde(a, rows, cols)       # V_{ij} = a^{i*j}
GF.Vector(x)                        # collapses last axis (length m) over GF(p) → GF(p^m)
```

### Element-set introspection (class-level)

```python
GF.elements              # all p^m elements
GF.units                 # non-zero elements (cyclic group of order p^m-1)
GF.squares; GF.non_squares
GF.primitive_element; GF.primitive_elements      # generators of GF^×
GF.normal_element; GF.normal_elements            # x with {x, x^p, ..., x^{p^{m-1}}} a basis
GF.primitive_root_of_unity(n)                    # ω with ord(ω) = n  (requires n | p^m - 1)
GF.primitive_roots_of_unity(n)
```

### Field-structural properties

```python
GF.characteristic        # p
GF.degree                # m
GF.order                 # p^m
GF.irreducible_poly      # Poly over GF(p)
GF.is_primitive_poly     # bool - does x generate GF^×?
GF.prime_subfield        # the GF(p) class
GF.is_prime_field; GF.is_extension_field
GF.name
```

[docs: `galois.FieldArray`]

---

## Instance Methods & Arithmetic (the few that matter)

- `x.multiplicative_order()` - divides $p^m-1$
- `x.log(base=GF.primitive_element)` - discrete log
- `x.is_square()` - **check before `np.sqrt(x)`**: arrays with non-squares raise `ArithmeticError` (in odd characteristic half the nonzero elements are non-squares; in 0.4.11 a non-square 0-d scalar crashes with `IndexError` while building that message)
- `x.field_norm()`, `x.field_trace()` - norm/trace to prime subfield
- `x.minimal_poly()` - **scalar vs matrix distinction**: scalar $a\in\mathrm{GF}(p^m)$ gives $m_a\in\mathrm{GF}(p)[x]$ from its Frobenius orbit, deg $\mid m$; square matrix $A$ gives $m_A\in\mathrm{GF}(p^m)[x]$, dividing the characteristic polynomial
- `x.characteristic_poly()` - scalar: $m_a^{m/\deg m_a}$; matrix: $\det(xI-A)$
- `x.vector()` - poly repr as length-$m$ GF($p$) array, **highest-degree coeff first** (MSC)

Full catalog: `FieldArray` docs.

**Arithmetic:** numpy ufuncs dispatch through JIT GF ufuncs - `np.add/sub/mul/div/power/sqrt/log/convolve/fft.fft/fft.ifft`, plus `reduce/accumulate/outer/at`. Four critical traps:

1. **`x * k` (int) is repeated addition** - `x * GF.characteristic == 0`. `GF(k) * x` is a different product in extension fields (doctrine rule 4).
2. **`np.sqrt(x)` requires `x.is_square()`** first, or it raises `ArithmeticError`.
3. **`x % y` is always 0** in a field - numpy parity only.
4. **Adding a Python `int` raises `TypeError`.** `x + 1` fails; write `x + GF(1)`. Only `*` (scalar multiplication) and `**` accept plain ints.

[docs: basic-usage/array-arithmetic, basic-usage/element-arithmetic]

---

## Linear Algebra over $\mathrm{GF}$

NumPy linear algebra works directly: `np.linalg.solve/det/matrix_rank/inv/matrix_power`, plus `A.row_reduce()`, `A.row_space/column_space/null_space/left_null_space()`, `A.lu_decompose/plu_decompose()`. Over a field there is **no condition number**: `det == 0` ⇔ rank-deficient ⇔ `solve`/`inv` raise `LinAlgError`. Gaussian elimination is exact.

[docs: basic-usage/linear-algebra]

---

## Element Representation - `int` / `poly` / `power`

Set via `GF(..., repr=)` or `GF.repr(...)`. Three modes:

| repr | form | note |
|---|---|---|
| `"int"` (default) | radix-$p$ integer, MSC first | compact |
| `"poly"` | $a_{m-1}\alpha^{m-1} + \cdots + a_0$ | structurally explicit |
| `"power"` | $\alpha^k$ | discrete-log view |

**Use as context manager**: `with GF.repr("power"): ...`. **Singleton trap**: `GF.repr("int")` without `with` mutates the global singleton permanently.

Bijection: integer $n = \sum a_i p^i$ ↔ polynomial $\sum a_i x^i$. `GF.repr_table()`, `GF.arithmetic_table("+"/"*")` for Cayley tables.

Pitfall: `"power"` repr requires a discrete log per element - fast with `"jit-lookup"` (orders up to about $2^{20}$), slow with `"jit-calculate"`.

[docs: basic-usage/element-representation]

---

## Compilation Modes

`GF.compile(mode)` switches (lazy - recompiles on first call).

| mode | mechanism | best for |
|---|---|---|
| `"jit-lookup"` | Numba + log/antilog/Zech tables | orders up to about $2^{20}$ (`GF(2**20)` still picks it, `GF(2**21)` does not); fastest per-op, slow startup |
| `"jit-calculate"` | Numba + explicit calc | larger fields whose arithmetic still fits the int64 kernels (`GF(2**62)` yes, `GF(2**64)` no) |
| `"python-calculate"` | `np.frompyfunc`, `np.object_` | **mandatory beyond int64** - orders-of-magnitude slower |
| `"auto"` (default) | picks above; read the choice from `GF.ufunc_mode` | - |

Lookup identity: for $x=\alpha^m$, $y=\alpha^n$, $x\cdot y = \alpha^{m+n}$. Zech log $Z(i) = \log_\alpha(1+\alpha^i)$ for addition: $\alpha^m+\alpha^n = \alpha^{m+Z(n-m)}$.

Pitfalls: `np.object_` performance cliff beyond int64; singleton mutation - `GF.compile()` affects all existing arrays.

[docs: basic-usage/compilation-modes]

---

## `Poly` - Univariate Polynomials over $\mathrm{GF}$

Constructors: `Poly(coeffs, field=GF)` degree-descending, `Poly.Degrees(degrees, coeffs, field)`, `Poly.Int(n, field)` radix-q, `Poly.Str`, `Poly.Roots`, `Poly.Random`, `Poly.Like`. Docs: `galois.Poly`.

Key traps:
- **True division `f / g` is not supported** - use `f // g` (quotient), `f % g` (remainder).
- Predicates `is_irreducible()` / `is_primitive()` / `is_square_free()` are **methods** (expensive), not properties.
- `int(f)` uses radix $q = p^m$ (the field order), NOT $p$.

Structural pivot: `distinct_degree_factors()` groups degree-$d$ irreducible factors together - length-$d$ Frobenius orbits in the splitting field. `square_free_factors()`, `equal_degree_factors(d)`, `factors()` (`galois.factors(f)`).

Arithmetic: `+ - * // % **`, `divmod(f,g)`, `pow(f, e, g)` modular exponentiation. `f(x)` element-wise evaluation; `f(X, elementwise=False)` for matrix functional calculus $\sum a_k X^k$. `f(g)` composition. `galois.gcd(f,g)`, `galois.egcd(f,g) → (gcd, s, t)`.

[docs: `galois.Poly`, basic-usage/poly, basic-usage/poly-arithmetic]

---

## Special Polynomials — Irreducible / Primitive / Conway / Matlab

Choosing the defining polynomial is *the* structural decision in this library. Conway is default for good reason (see below).

`galois.irreducible_poly(order, degree, method="min")`, `irreducible_polys()`, `primitive_poly()`, `primitive_polys()`, `conway_poly(p,m)` (raises `LookupError` outside Lübeck’s table). `galois.primitive_element(irreducible_poly)` returns a **Poly representative** — cast: `GF(int(g_poly))`.

### Why Conway matters

The Conway polynomial $C_{p,m}$ is the first monic primitive polynomial, in Conway's lexicographic order, that is compatible with every subfield: for every $n \mid m$, $C_{p,m}(x) \mid C_{p,n}(x^r)$ with $r=(p^m-1)/(p^n-1)$ (checked: $C_{2,4} \mid C_{2,2}(x^5)$). This makes “the field $\mathrm{GF}(3^{10})$” well-defined with a canonical embedding of $\mathrm{GF}(3^5)$. Without Conway, every irreducible_poly gives a different (isomorphic but distinct) field class.

Matlab: `matlab_primitive_poly(p,m)` differs from the lexicographically first `primitive_poly(p,m)` at GF($2^7$), GF($2^{14}$), GF($2^{16}$) (checked for $m \le 16$).

### Integer factorization

`galois.factors(n)` → `(primes, multiplicities)`. Pipeline: Cunningham table → primality → perfect-power → trial-div ≤10^6 → Pollard rho. Large prime factors = indefinite runtime.

[docs: irreducible_poly, primitive_polys, conway_poly, matlab_primitive_poly, factors]

---

## Number Theory Primitives

`galois.is_prime(n)`, `is_prime_power(n)`, `next_prime(n)`, `prev_prime(n)`, `totatives(n)`, `euler_phi(n)`, `carmichael_lambda(n)`, `is_cyclic(n)`.

**Carmichael**: $\lambda(n) = \mathrm{lcm}_i\,\lambda(p_i^{e_i})$, with $\lambda(p^e) = \varphi(p^e)$ for odd $p$ or $e\leq 2$, and $\lambda(2^e) = 2^{e-2}$ for $e\geq 3$.

**is_cyclic(n)**: True iff $n\in\{1,2,4\}$ or $n=p^k$ or $n=2p^k$ for odd prime $p$. When True, `galois.primitive_root(n)` exists — primitive root mod prime = primitive element of $\mathrm{GF}(p)$.

[docs: is_prime, carmichael_lambda, is_cyclic]

---

## NTT / Inverse NTT

```python
galois.ntt(x, size=None, modulus=None) → FieldArray
galois.intt(X, size=None, modulus=None, scaled=True) → FieldArray
```

| kwarg | semantics |
|---|---|
| `size=N` | transform length; zero-pads `x` |
| `modulus=p` | prime $p$ with $p > \max(x)$ AND $N \mid p - 1$. If `x` is already `GF(p)`, taken from the field. Default = smallest such prime. The result is a `GF(p)` array, so `type(X).order` tells you which modulus was used. |
| `scaled=True` | INTT divides by $N$; `True` makes $x = \mathrm{INTT}(\mathrm{NTT}(x))$ exactly. |

### Mathematics

$$
X_k = \sum_{j=0}^{N-1} x_j \omega_N^{jk}, \qquad \omega_N = \omega_{p-1}^{(p-1)/N},
$$
the chosen $\omega_N$ being a primitive $N$-th root of unity in $\mathrm{GF}(p)$. Existence requires $N \mid p - 1$. Algorithm: radix-2 Cooley-Tukey in $O(N \log N)$.

### Modulus discipline (the load-bearing pitfall)

`galois.ntt([1,2,3,4])` with default modulus picks the smallest prime $p > 4$ with $4 \mid p - 1$, namely $p = 5$. Same input under `modulus=13` gives a *different* output. **Forward and inverse must use the same modulus.** Always pass a `GF(p)` array or `modulus=` explicitly:

```python
GF = galois.GF(13)
x = GF([1, 2, 3, 4])
X = galois.ntt(x)                    # locked to p=13 via the field tag
galois.intt(X)                       # round-trips x exactly
np.fft.fft(x); np.fft.ifft(X)        # equivalent over GF(p)

# Zero-pad to next power of 2
galois.ntt([1,2,3,4,5,6], size=8)    # picks p = 17, the smallest prime > 6 with 8 | p - 1
```

[docs: galois.ntt, galois.intt]

---

## Berlekamp-Massey - Linear Recurrence Reverse-Engineering

```python
galois.berlekamp_massey(sequence,
                        output="characteristic"|"connection"|"fibonacci"|"galois")
```

Given a linear recurrent sequence $y \in \mathrm{GF}(p^m)$ of length $\ge 2n$ for an order-$n$ recurrence
$$
y[t] + a_1 y[t-1] + \cdots + a_n y[t-n] = 0,
$$
returns one of:

| `output` | object | math |
|---|---|---|
| `"characteristic"` (default) | `Poly` | $c(x) = x^n + a_1 x^{n-1} + \cdots + a_n$ - monic, ≡ minimal polynomial of the recurrence |
| `"connection"` | `Poly` | $C(x) = 1 + a_1 x + \cdots + a_n x^n = x^n c(x^{-1})$ - feedback poly $f(x)$ |
| `"fibonacci"` | `FLFSR` | Fibonacci LFSR whose next $\|y\|$ outputs reproduce $y$ |
| `"galois"` | `GLFSR` | Galois LFSR equivalent |

```python
GF = galois.GF(7)
y = GF([5, 5, 1, 3, 1, 4, 6, 6, 5, 5])
galois.berlekamp_massey(y)                            # x^4 + x^2 + 3x + 5
galois.berlekamp_massey(y, output="connection")       # 5x^4 + 3x^3 + x^2 + 1
lfsr = galois.berlekamp_massey(y, output="fibonacci")
assert np.array_equal(lfsr.step(y.size), y)
```

[docs: berlekamp_massey]

---

## Lagrange Interpolation

```python
galois.lagrange_poly(x, y) → Poly
```

Standard Lagrange polynomial $L(x) = \sum_j y_j \ell_j(x)$ with $\ell_j(x) = \prod_{m \ne j} (x - x_m)/(x_j - x_m)$, computed exactly over the field of `x` and `y`. Both 1-D, same length, no duplicate `x` entries.

```python
GF = galois.GF(3**2)
x = GF.elements
y = GF.Random(x.size)
L = galois.lagrange_poly(x, y)
assert np.array_equal(L(x), y)
```

[docs: lagrange_poly]

---

## FEC, LFSR

- `galois.BCH(n, k, ...)` - BCH$(n, k)$ codes; `field` is the symbol field, `extension_field` the field of the roots. `bch.t` = correctable errors.
- `galois.ReedSolomon(n, k, ...)` - RS$(n, k)$ over $\mathrm{GF}(q)$, $d = n - k + 1$, `rs.t = (n - k) // 2`.
- `galois.FLFSR(feedback_poly)`, `galois.GLFSR(feedback_poly)` - Fibonacci / Galois LFSRs; `lfsr.step(n)` returns the next `n` outputs. `berlekamp_massey(y, output="fibonacci"|"galois")` builds one from a sequence.

```python
rs = galois.ReedSolomon(15, 9); GF = rs.field          # GF(2^4), t = 3
m = GF.Random(rs.k, seed=1); c = rs.encode(m)
r = c.copy(); r[[0, 5, 9]] += GF([1, 2, 3])            # three symbol errors
decoded, n_errors = rs.decode(r, errors=True)
assert np.array_equal(decoded, m) and n_errors == 3

bch = galois.BCH(15, 7)                                # [15, 7, 5] over GF(2), t = 2
mb = galois.GF(2).Random(bch.k, seed=2); cb = bch.encode(mb)
cb[[1, 4]] += galois.GF(2)(1)                          # two bit flips (ints can't be added to FieldArrays)
assert np.array_equal(bch.decode(cb), mb)
```

[docs: galois.BCH, galois.ReedSolomon, galois.FLFSR, galois.GLFSR]

---

## Identities for Extension Fields

$\mathrm{GF}(p^m) \cong \mathrm{GF}(p)[x]/(f(x))$. Key structural facts:

- **Primitive elements**: $g$ has $\mathrm{ord}(g) = p^m-1$; non-zero elements are $\{g^0,\ldots,g^{p^m-2}\}$. Count = $\varphi(p^m-1)$.
- **AES field**: $x^8+x^4+x^3+x+1$ is irreducible but **not primitive** — $x$ is not a generator. `GF.primitive_element` transparently picks one that is (`x + 1`).
- **Frobenius orbit** ↔ minimal polynomial: $m_a(x) = \prod(x-a^{p^i})$. Orbit length divides $m$; equals $m$ iff $a \notin$ any proper subfield.

[docs: tutorials/intro-to-extension-fields]

---

## Cross-Cutting Pitfalls

1. **`x * k` integer trap.** Repeated addition, not field multiplication. `x * GF.characteristic == 0`. Use `GF(k) * x` for the in-field operation.
2. **NTT modulus drift.** Same input, different default modulus → different output. Always pass a `GF(p)` array or `modulus=` explicitly.
3. **`np.sqrt` on non-squares raises.** Guard with `is_square()`.
4. **`is_irreducible` / `is_primitive` are methods, not properties.** They're expensive (Rabin / order-of-x). Conway-poly construction is the cheap structural alternative.
5. **`Poly` true division `/` is unsupported.** Use `//` and `%`.
6. **Singleton mutation hazard.** Changing `repr` or `compile` on `GF` affects every existing array of that subclass. Use `with GF.repr("power"):` for local effects.
7. **`np.object_` performance cliff.** Fields beyond `int64` fall to `python-calculate`; per-op cost rises by orders of magnitude.
8. **`vector()` axis convention.** Highest-degree coefficient is *first* on the new size-$m$ axis. `Vector()` expects the same ordering.
9. **Singleton key.** `GF(3**5, irreducible_poly=A)` and `GF(3**5, irreducible_poly=B)` are *distinct classes*. Arrays from one cannot mix with arrays from the other without explicit conversion through the prime subfield.
10. **`galois.factors(n)` runtime.** Short-circuits via Cunningham → primality → perfect-power → trial-div → Pollard rho. For RSA-grade composites: indefinite.
11. **`primitive_element()` returns a `Poly`**, not a field element. Cast: `g = GF(int(g_poly))`.
12. **`int(Poly)` encoding uses radix $q = p^m$, not $p$.** In $\mathrm{GF}(2^8)$, `int(Poly([0xf7, 0, 0xa2, 0x75], field=GF))` packs four byte coefficients of a degree-3 poly as `0xf700a275` - base-$256$, not base-$2$.

---

## Decision Trees

### "I want to construct a finite field."

- Default Conway, just give me $\mathrm{GF}(p^m)$: `galois.GF(p**m)`.
- Large $m$ where factoring $p^m - 1$ would dominate: `galois.GF(p, m)` (two-arg form).
- Specific irreducible polynomial (AES, etc.): `galois.GF(p**m, irreducible_poly="...")`.
- Specific primitive element: `galois.GF(p**m, primitive_element="...")`.
- Already vetted, skip checks: `galois.GF(..., verify=False)`.
- Display in poly form: `galois.GF(..., repr="poly")`.

### "I want to factor a polynomial over $\mathrm{GF}(p^m)$."

- Full factorization: `f.factors() → (irreducibles, mults)`. `f` must be monic (`ValueError` otherwise); factor `f // f.coeffs[0]` and keep the leading coefficient aside.
- Squarefree only: `f.square_free_factors()`.
- Group by degree (exposes Galois orbit structure): `f.distinct_degree_factors()`.
- Within a single degree-$d$ class: `f.equal_degree_factors(d)`.
- Just check irreducibility: `f.is_irreducible()` (Rabin).

### "I have a sequence and want its linear recurrence."

- Minimal characteristic poly: `galois.berlekamp_massey(y)`.
- Connection poly (for FFT-style filtering): `output="connection"`.
- A working LFSR: `output="fibonacci"` or `"galois"`.

### "I want NTT / fast convolution over $\mathrm{GF}$."

- Convolution: `np.convolve(x, y)` over a `FieldArray`.
- Forward NTT: `galois.ntt(x)` or `np.fft.fft(x)` on `GF(p)` array.
- Inverse: `galois.intt(X)` (or `np.fft.ifft`).
- Match modulus across forward/inverse: pass `GF(p)` arrays, never raw lists.

### "I want a Galois-theoretic invariant of an element."

- Minimal polynomial: `a.minimal_poly()` - degree divides $m$, equals $m$ iff $a$ generates a maximal subfield.
- Field trace / norm: `a.field_trace()` / `a.field_norm()` - both land in `prime_subfield`.
- Frobenius orbit: `[a ** (p**i) for i in range(m)]`.
- Multiplicative order: `a.multiplicative_order()` - divides $p^m - 1$.

### "I want exact linear algebra over $\mathrm{GF}$."

- Solve: `np.linalg.solve(A, b)`.
- Rank: `np.linalg.matrix_rank(A)` (full rank ⇔ `np.linalg.det(A) != 0` for square `A`).
- Inverse: `np.linalg.inv(A)`.
- RREF: `A.row_reduce()`.
- Subspaces: `A.row_space()`, `A.column_space()`, `A.null_space()`, `A.left_null_space()`.
- LU/PLU: `A.lu_decompose()`, `A.plu_decompose()`.

---

## Verification Discipline

Every structural operation has a one-line check:

| Operation | Verifier |
|---|---|
| `np.linalg.solve(A, b)` | `np.array_equal(A @ x, b)` |
| `np.linalg.inv(A)` | `np.array_equal(A @ A_inv, GF.Identity(n))` |
| `f.factors()` | $\prod g_i^{e_i} = f$ via `galois.Poly`-multiply |
| `f.roots()` (constructed via `Poly.Roots`) | `np.array_equal(f.roots(), original_roots)` |
| `galois.lagrange_poly(x, y)` | `np.array_equal(L(x), y)` |
| `galois.berlekamp_massey(y, output="fibonacci")` | `np.array_equal(lfsr.step(y.size), y)` |
| NTT round-trip | `np.array_equal(galois.intt(galois.ntt(x)), x)` |
| `a.minimal_poly()` | `m_a(a) == 0` (lift with `galois.Poly(m_a.coeffs, field=GF)` before evaluating), and `a.characteristic_poly() % m_a == 0` |
| `f.is_irreducible()` | structural; cross-check via `f.factors()` returning `[(f, 1)]` |
| `primitive_element(f)` | `g.multiplicative_order() == GF.order - 1` |

---

## Pointers Back to Source

Every section above maps to canonical doc URLs (root `https://mhostetter.github.io/galois/latest/`):

- Field construction: `/api/galois.GF/`, `/basic-usage/array-classes/`
- `FieldArray`: `/api/galois.FieldArray/` and its method pages
- Arithmetic: `/basic-usage/array-arithmetic/`
- Element repr: `/basic-usage/element-representation/`
- Compilation: `/basic-usage/compilation-modes/`
- Polynomials: `/api/galois.Poly/`, `/basic-usage/poly/`, `/basic-usage/poly-arithmetic/`
- Special polys: `/api/galois.{irreducible_poly,irreducible_polys,primitive_poly,primitive_polys,primitive_element,conway_poly,matlab_primitive_poly}/`
- Number theory: `/api/galois.{is_prime,is_prime_power,next_prime,prev_prime,totatives,euler_phi,carmichael_lambda,is_cyclic,factors}/`
- NTT: `/api/galois.{ntt,intt}/`
- Berlekamp-Massey: `/api/galois.berlekamp_massey/`
- Lagrange: `/api/galois.lagrange_poly/`
- Tutorials: `/tutorials/{intro-to-prime-fields,intro-to-extension-fields}/`
