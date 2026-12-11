---
name: numpy
description: >-
  Use when doing numerical work in Python with NumPy 2.x: array creation and
  dtypes, views versus copies, strides, broadcasting, ufuncs,
  einsum/tensordot/matmul, BLAS/LAPACK linear algebra, the modern random API
  (Generator, PCG64, SeedSequence), FFT and windows, polynomial bases
  (Chebyshev, Legendre, Hermite, Laguerre), statistics and quantiles, masked,
  structured, datetime, and StringDType arrays, memmap, testing asserts, or
  array-protocol interop with GPU and distributed libraries. Doctrine: vectorize
  over loops; choose the basis deliberately; views and copies differ; integer
  reductions overflow silently; reach for the targeted op.
---
# NumPy 2.x as Numerical Foundation

Checked against NumPy 2.5.5, the current release as of Nov 2026. The snippets were run and checked before inclusion.

## When to Use

- Any numerical pipeline: simulation, model fitting, signal processing, image / volumetric data, statistics with rigor.
- Building tensor-algebra code (research physics / ML / GR): contractions, broadcasting, stacked-mode batched linear algebra.
- Computing structural invariants over a chosen polynomial basis (Chebyshev coefficients of a smooth function on an interval, Legendre projections for $L^2$ fits, Hermite / Laguerre expansions for unbounded domains).
- Random sampling that needs reproducibility, parallelism, or non-trivial distributions — `default_rng` + `SeedSequence.spawn` not the global `np.random.seed`.
- Spectral methods: `fft` / `rfft` for real fields, `np.linalg.eigh` for batched Hermitian eigenproblems.
- Bridging Python with C/Fortran numerics, GPU arrays, Dask, JAX, PyTorch — the dispatch protocols make NumPy the *vocabulary* even when the *substrate* is elsewhere.

---

## Doctrine — the five rules

1. **Vectorize, don't loop.** Element-wise Python loops over an `ndarray` give up 10–100× speed and the BLAS/LAPACK paths in `linalg`. Express transformations as broadcasts, ufunc reductions, or `einsum`.

2. **Choose the basis deliberately.** "Basis" is broader than mathematicians' usage: it includes axis ordering (`axis=-1` last vs `axis=0` first; row-major C vs column-major F memory layout), dtype (`int32` vs `int64` vs `float64` vs `complex128`), polynomial basis (`Polynomial` vs `Chebyshev` vs `Legendre` vs `Hermite`), reductions axis order, RNG strategy (PCG64 vs Philox vs SFC64; spawn vs jumped vs key-keyed). Pick *first*, before computing.

3. **Views and copies are different things.** Basic slicing returns a view; advanced (integer-array, bool) indexing returns a copy; transpose / reshape / ravel are view-when-possible; `.flatten()` always copies. The wrong assumption corrupts data silently. Use `arr.base is None` as a *hint* (not proof) of ownership; use `np.shares_memory(a, b)` for the actual question.

4. **Reach for the targeted operator.** `np.fmax` vs `np.maximum` (NaN-skip vs propagate); `np.vecdot` vs `np.dot` (conjugating vs non); `np.partition` vs `np.sort` (top-k vs full sort); `np.float_power` vs `**` (forces float; avoids integer overflow); `np.divide(out=, where=)` vs `np.where(cond, 1/x, 0)` (which evaluates *both* branches). Each named operator has a defined invariant; the catch-all has none.

5. **Integer reductions overflow silently.** `np.ones(128, np.int8).sum() == -128`. Reductions accumulate in input dtype unless you pass `dtype=`. Pair with float-precision discipline: `np.mean(huge_f32, dtype=np.float64)` to avoid catastrophic cancellation.

---

## Routing

For any code-generation task, consult the **Decision Trees** (next section) first to select the right function family. Then drill into the relevant reference section for signatures, pitfalls, and idioms. Use the **Cross-Cutting Pitfalls** as a post-generation checklist.

---

## Version Awareness

This skill targets NumPy ≥ 2.0. Key 2.x APIs: `trapezoid` (was `trapz`), `StringDType`, `std/var` `mean=`/`correction=` kwargs, `cross` requires 3-D input (2-D now raises), `in1d` removed (use `isin`; deprecated in 2.0, gone in 2.4), and `astype(..., casting='same_value')` (new in **2.4**). When targeting NumPy 1.x, substitute the legacy names and omit 2.0-only kwargs.

---

## Decision Trees

### "I want to express a tensor contraction."

- Single contraction over one or two index pairs → `np.tensordot`.
- Batched matrix product → `@` / `np.matmul`.
- Stacks of vector dots → `np.linalg.vecdot`.
- Anything else (multi-tensor, mixed contractions, index transformations) → `np.einsum` (with `optimize='greedy'` for ≥4 operands; precompute `einsum_path` for hot loops).
- Bilinear form $x^T A y$ → `x @ A @ y` or `np.einsum('i,ij,j->', x, A, y)`.

### "I want to solve $Ax = b$."

- Square full-rank → `np.linalg.solve(A, b)`.
- Rectangular / rank-deficient / minimum-norm → `np.linalg.lstsq(A, b, rcond=None)`.
- Symmetric / Hermitian PD → `np.linalg.cholesky` then two `solve` calls.
- Many systems with same `A` → `lu_factor` + `lu_solve` (in `scipy.linalg`, **not** `numpy.linalg`).
- Generalized $A x = \lambda B x$ → `scipy.linalg.eig(A, B)`.

### "I want random samples."

- Single-process: `rng = np.random.default_rng(secrets.randbits(128))`.
- Parallel: `parent.spawn(N)` for tree-hashing; or `Philox(key=root + sid)` for keyed independent streams.
- Multi-thread fill: per-thread `Generator` writing into preallocated `out=` slice.
- Need cross-NumPy-version reproducibility: pin NumPy or use `RandomState`.

### "I want to read / write data."

- Numeric checkpoint, single array → `.npy` (`np.save`/`np.load`).
- Numeric checkpoint, multiple arrays → `.npz` (`np.savez_compressed` if redundant).
- Memory-mapped slicing of huge array → `np.load(..., mmap_mode='r')`.
- Tabular text with mixed dtypes / missing data → `np.genfromtxt`.
- Simple regular text → `np.loadtxt`.
- Cross-language interop → HDF5 via `h5py`, not numpy native.

### "I want a window for FFT."

- Symmetric (default) → `np.hanning(M)` / `np.hamming(M)` / `np.blackman(M)` / `np.bartlett(M)`.
- Periodic for length-`M` FFT → `np.hanning(M+1)[:-1]`.
- Tunable trade-off → `np.kaiser(M, beta)` with `beta=14` for aggressive sidelobe suppression.
- Need flat-top / Slepian / Tukey → `scipy.signal.windows`.

### "I want top-k or median."

- Top-k (k ≪ n): `np.argpartition(a, -k)[-k:]` then sort just k.
- Median: `np.median` (or `np.partition(a, n//2)[n//2]`).
- NaN-aware: `np.nanmedian`, `np.nanmax`, etc.

### "I want to fit a polynomial."

- Smooth function on finite interval → `Chebyshev.fit(x, y, deg)`.
- $L^2$-orthogonal projection on $[-1,1]$ → `Legendre.fit`.
- Function on $[0,\infty)$ with exp decay → `Laguerre.fit`.
- Function on $\mathbb R$ with Gaussian decay → `Hermite.fit` / `HermiteE.fit`.
- Power basis required → `Polynomial.fit` (avoid legacy `np.polyfit` for high degrees / wide intervals).

---

## Cross-Cutting Pitfalls (Top 20)

1. **Integer reductions overflow silently.** `np.ones(128, np.int8).sum() == -128`. Pass `dtype=` to widen.
2. **`float32` mean over many values is inaccurate** — pass `dtype=np.float64`.
3. **`np.where` evaluates both branches** — use `np.divide(..., where=, out=)` for protected ops.
4. **`x[idx] += 1` with duplicate `idx` increments only once** — use `np.add.at` for unbuffered scatter.
5. **`==` is structural, not mathematical** — `cos(x)**2 + sin(x)**2 == 1` is `False`. Use `np.isclose`.
6. **Default sort is not stable** — pass `kind='stable'` or use `argsort`+`take_along_axis` if ties matter.
7. **`lexsort` last key is primary** — `np.lexsort((b, a))` sorts by `a` first.
8. **`partition`/`argpartition` does not order within partitions.**
9. **`np.fmax` ignores NaN; `np.maximum` propagates NaN** — pick deliberately.
10. **Default `atol=1e-8` in `allclose` is wrong for small-magnitude refs**.
11. **`assert_allclose` defaults `equal_nan=True`** — hides NaN regressions silently.
12. **`Generator` is not bit-stable across NumPy versions** for distribution methods. Pin or use `RandomState`.
13. **`np.random.seed`/global module state is unsafe in libraries.**
14. **`uniform(low, high)` can return `high`** due to FP rounding.
15. **`np.fft` silently upcasts `float32 → float64`** — use `scipy.fftpack` if you need to preserve precision.
16. **`irfft` without `n` corrupts odd-length signals.**
17. **`fftshift` ≠ `ifftshift` for odd-length axes.**
18. **Default integer dtype is platform-dependent** (Windows int32, Linux int64). Use sized aliases.
19. **`np.linalg.inv(A) @ b` is slower and less stable than `np.linalg.solve(A, b)`.**
20. **`hstack` of 1-D arrays concatenates along axis 0, not "horizontally"** — use `column_stack`.

---

## The Strided-Array Memory Model

Three-layer model: `ndarray` (container) + `dtype` (per-element layout) + array scalar (Python object on element access). All elements share one dtype.

### Strided indexing identity

Linear byte offset
$$
n_\text{offset} = \sum_{k=0}^{N-1} s_k\, n_k
$$
with `s = a.strides` (bytes per step on axis $k$). Row-major (C): $s_k = \text{itemsize}\prod_{j>k} d_j$. Column-major (F): $s_k = \text{itemsize}\prod_{j<k} d_j$. Both are *contiguous*; generic strided arrays need not be.

### Critical invariants and traps

- `arr.strides[-1] == arr.itemsize` is **not** guaranteed for C-contiguous arrays. Same for `arr.strides[0] == arr.itemsize` in F. Don't infer one from the other.
- If `shape[k] == 1`, `strides[k]` is arbitrary (the index is forced to 0). A high-D array can therefore be **both** C- and F-contiguous.
- Empty arrays (`size == 0`) are vacuously both C- and F-contiguous.
- Some routines silently copy when fed an irregularly strided array.
- Default new-array layout is C; basic slicing produces views with possibly non-default strides.

### Memory attributes

`flags`, `shape`, `strides`, `ndim`, `data`, `size`, `itemsize`, `nbytes`, `base`. `base is None` ⇒ array owns its data; otherwise `base` is the array/buffer whose memory is shared.

### In-place vs assignment precision

`A {op}= B` casts the result back into `A.dtype` under `casting='same_kind'`, so a cross-kind result (complex into float, float into int) raises rather than truncating, while a same-kind downcast (float64 result into float32) silently loses precision. `A = A {op} B` rebinds `A` to the (possibly upcast) result.

```python
a = np.ones((3,3))
a += 3j           # raises UFuncTypeError: complex128 → float64 is not 'same_kind'
a = a + 3j        # rebinds a as complex128
i = np.arange(3)
i += 1.5          # also raises (float64 → int64); use i = i + 1.5 or np.add(i, 1.5, out=i, casting='unsafe')
```

### Truth-value testing

Bare `if arr:` raises `ValueError` for size != 1. Use `arr.any()` / `arr.all()` / `arr.size > 0`.

[docs: arrays.html, arrays.ndarray.html]

---

## dtype Objects

A `dtype` carries: kind, itemsize, byteorder, fields (structured), shape (subarray), alignment.

### Construction inputs accepted by `np.dtype(...)`

| form | example |
|---|---|
| dtype object | `np.dtype(np.int32)` |
| `None` | → `float64` |
| scalar type | `np.dtype(np.complex128)` |
| Python type | `int → int_`, `float → float64`, `complex → complex128`, `bool → bool_`, `bytes → bytes_`, `str → str_`, others → `object_` |
| 1-char + endian | `'>i4'`, `'<f8'`, `'=d'` |
| array-protocol str | `'i4'`, `'f8'`, `'c16'`, `'S25'`, `'U25'`, `'V10'`, `'M'`, `'m'`, `'O'`, `'T'` |
| comma-separated | `'i4, (2,3)f8, f4'` (auto-named `f0/f1/f2`) |
| `(flexible_dtype, itemsize)` | `(np.void, 10)`, `('U', 10)` |
| `(fixed_dtype, shape)` | `(np.int32, (2,2))` — 2×2 sub-array |
| `[(name, dt, shape?), ...]` | `[('big', '>i4'), ('little', '<i4')]` |
| `{'names':..., 'formats':..., 'offsets':..., 'titles':..., 'itemsize':...}` | full struct spec |
| `(base_dtype, new_dtype)` | unions / overlaid views |

### Kind codes (`dtype.kind`)

`b` bool, `i` signed int, `u` unsigned int, `f` float, `c` complex, `m` timedelta, `M` datetime, `O` object, `S` zero-terminated bytes, `U` UCS4 unicode, `V` raw void, `T` `StringDType`.

### Equality discipline

Use `==`, never `is`. Two `dtype([('a', float)])` instances are not the same singleton; equality holds.
`a.dtype == np.float64 == 'd' == 'float64' == float` are all `True` for the same array.

### Type-tower predicates

`np.issubdtype(dt, np.integer)`, `np.issubdtype(dt, np.floating)`, `np.issubdtype(dt, np.complexfloating)` — use these; not `isinstance` on a dtype object.

### NumPy 2.0 scalar facts (load-bearing)

- `np.bool` is **not** a subclass of `int` (unlike Python's `bool`).
- `np.intp` / `np.uintp` default to the same size as the default integer (was pointer-size pre-2.0). Codes `'n'`/`'N'` (intp/uintp); `'p'`/`'P'` are `intptr_t`/`uintptr_t`.
- Default integer `np.int_` ≡ C `long`. **Linux x86_64 = int64; Windows = int32.** Use sized aliases (`np.int32`, `np.int64`) for portability.

### Inexact-comparison gotcha

`np.float16("0.1")`, `np.float32("0.1")`, `np.float64("0.1")` all *print* as `0.1` but are pairwise unequal — each is the closest representable value at its own precision.

### Promotion / casting

`uint32 - uint32` underflows to large positive (wraps in `uint32`); `uint32 - int32` → `int64` (signed, fits both). `astype(..., casting='same_value')` (NumPy 2.4+) raises `ValueError` on overflow or float rounding instead of silently wrapping.

`np.iinfo(np.int32)` for min/max; `np.finfo(np.float64)` for eps, tiny, max.

### `astype` deprecations (since 1.19)

`arr.astype(np.floating)` is deprecated — pass a concrete dtype.

[docs: arrays.dtypes.html, arrays.scalars.html, basics.types.html]

---

## Array Creation

### From shape / value

| function | default dtype | init |
|---|---|---|
| `np.empty(shape, dtype=None, order='C', *, device=None, like=None)` | `float64` | uninitialized — values are arbitrary garbage |
| `np.zeros(shape, dtype, order, *, device, like)` | `float64` | 0 |
| `np.ones(shape, dtype, order, *, device, like)` | `float64` | 1 |
| `np.full(shape, fill_value, dtype=None, order, *, device, like)` | inferred from `fill_value` | broadcasts (`np.full((2,2), [1,2])` row-broadcasts) |
| `np.eye(N, M=None, k=0, dtype=float, ...)` | `float64` | identity / shifted diagonal |
| `np.identity(n, dtype, ...)` | `float64` | square identity |
| `*_like(prototype, dtype=None, order='K', subok=True, shape=None, device=None)` | match prototype | match — preserves subclass + memory layout |

`empty` returns *uninitialized* memory — never read before writing every cell. (Object-dtype `empty` initializes to `None`.) Pass `like=ref_array` to defer to backend's `__array_function__` (CuPy/Dask/JAX).

### From existing data

| function | copy semantics |
|---|---|
| `np.array(object, dtype=None, *, copy=True, order='K', subok=False, ndmin=0, ndmax=0, like=None)` | always copies (default); `copy=None` ⇒ avoid if possible; `copy=False` ⇒ raise if a copy would be needed |
| `np.asarray(a, dtype=None, order=None, *, device=None, copy=None, like=None)` | no copy if dtype/order match; strips subclasses |
| `np.asanyarray(...)` | as `asarray`, but **passes through** ndarray subclasses |
| `np.ascontiguousarray(a, dtype=None, like=None)` | force C-contig, ndim ≥ 1 |
| `np.asfortranarray(...)` | force F-contig |
| `np.copy(a, order='K', subok=False)` | always copy |
| `np.frombuffer(buffer, dtype=float, count=-1, offset=0, like=None)` | **view** into buffer; encode byte order in dtype |
| `np.fromiter(iter, dtype, count=-1, like=None)` | 1-D from iterable; pass `count` to pre-allocate |
| `np.fromfunction(function, shape, *, dtype=float, like=None, **kwargs)` | calls `function` **once** with N coordinate arrays — function must be vectorized |
| `np.from_dlpack(x, /, *, device=None, copy=None)` | DLPack interop |

`np.array` `ndmax` (new in 2.4) caps recursion depth into nested sequences.

### Numerical ranges

| function | endpoint? | `dtype` rule |
|---|---|---|
| `np.arange([start,] stop[, step,] dtype=None)` | half-open `[start, stop)` | preserves; **integer dtype after float `step` produces nonsense** |
| `np.linspace(start, stop, num=50, endpoint=True, retstep=False, dtype=None, axis=0)` | inclusive (default) or half-open | inferred dtype is **never integer** |
| `np.geomspace(start, stop, num=50, endpoint=True, dtype=None, axis=0)` | takes endpoints directly | log-scale samples (constant ratio) |
| `np.logspace(start, stop, num=50, endpoint=True, base=10.0, dtype=None, axis=0)` | takes **logarithms** of endpoints | `b ** linspace(s, e, n)` |
| `np.meshgrid(*xi, copy=True, sparse=False, indexing='xy')` | `'xy'` (Cartesian) vs `'ij'` (matrix) | shapes differ! |
| `np.mgrid[...]` / `np.ogrid[...]` | slice syntax; complex step `Nj` = inclusive | dense / open |

#### `arange` traps

```python
np.arange(0, 5, 0.5, dtype=int)        # array of TEN ZEROS — float step, int cast
np.arange(8)                           # int dtype (platform); n**40 % 10000 OVERFLOWS
```

Rule: integer endpoints + integer step → use `arange`. Anything fractional → use `linspace`.

#### `linspace` endpoint+axis

`endpoint=True` (default): closed `[start, stop]`, step = `(stop-start)/(num-1)`. `endpoint=False`: half-open `[start, stop)`, step = `(stop-start)/num`. **Step changes** when toggling `endpoint`. `start`/`stop` may be array-like; samples placed along new `axis` (default 0; `-1` puts the sweep on the last axis).

#### `meshgrid` `'xy'` vs `'ij'`

For `len(xi[k]) = N_k`:

| `indexing` | 2-D shape | 3-D shape |
|---|---|---|
| `'xy'` (default, Cartesian) | `(N1, N0)` | `(N1, N0, N2)` |
| `'ij'` (matrix) | `(N0, N1)` | `(N0, N1, N2)` |

`'ij'` makes `XV[i,j] == x[i]`, `YV[i,j] == y[j]` — natural for tensor / matrix code. `'xy'` swaps the first two axes — natural for image plotting. **`sparse=True`** returns shape `(1,...,1,Nk,1,...,1)` per axis; broadcasting reproduces the dense result without materializing it.

```python
xs, ys = np.meshgrid(x, y, sparse=True)   # shapes (1, 101), (101, 1)
zs = np.sqrt(xs**2 + ys**2)               # broadcast into (101, 101)
```

#### `mgrid` / `ogrid`

```python
np.mgrid[0:5, 0:5]            # (2, 5, 5) dense
np.mgrid[-1:1:5j]             # array([-1., -0.5, 0., 0.5, 1.]) — INCLUSIVE
np.ogrid[0:5, 0:5]            # tuple: shapes (5,1) and (1,5)
```

Idiom for $f(x,y,z)$ on a regular grid:
```python
xs, ys, zs = np.ogrid[0:1:50j, 0:1:50j, 0:1:50j]
result = f(xs, ys, zs)                     # broadcast → (50,50,50), no full grid
```

### Building matrices

```python
np.eye(3, 5)                     # 3×5 with diagonal of ones
np.diag([1, 2, 3])               # 3×3 diag from 1-D
np.diag(np.array([[1,2],[3,4]])) # extracts main diag → array([1, 4])
np.vander([1,2,3,4], 4)          # 4×4 Vandermonde
np.tri(N, M=None, k=0)           # lower-triangular ones
np.indices((3,3))                # shape (2, 3, 3) — coord arrays for all axes
np.block([[A, B], [C, D]])       # block matrix from nested lists
```

### Default-dtype gotchas

- Default integer is C `long` (Windows: int32, Linux: int64). Specify `dtype=` for portability.
- `np.array([127,128,129], dtype=np.int8)` → `OverflowError`.
- `uint32 - uint32` underflows silently to large positive. Cast one operand to `int64` first.

[docs: routines.array-creation.html, basics.creation.html]

---

## Broadcasting

Algorithm: align trailing dims. For each axis the two sizes must (1) match or (2) one is 1. Missing leading dims treated as size 1. Result size on each axis is the max.

```
A      (4d):  8 × 1 × 6 × 1
B      (3d):      7 × 1 × 5
Result (4d):  8 × 7 × 6 × 5
```

Stretching is **conceptual** — NumPy does not replicate the smaller operand in memory. But broadcast results materialize at the broadcast shape; peak memory follows the broadcast shape, not the operand shapes.

### Outer-product idiom

```python
a[:, None] + b                # (M,) + (N,) → (M, N)
a[:, np.newaxis] + b          # equivalent
```

### Memory pitfall

Broadcasting a `(10,3)` and `(5,1,3)` materializes `(5,10,3)` — for large data, write the outer loop or use `broadcast_to` (read-only) to defer materialization.

[docs: basics.broadcasting.html]

---

## Indexing — Three Kinds

### Basic indexing (slice / int / Ellipsis / newaxis)

- Single int reduces dimensionality by 1.
- Slice `i:j:k` selects $m = q + (r \neq 0)$ elements with $j-i = qk + r$.
- Negative `k` reverses; defaults match Python's.
- `Ellipsis` (`...`) expands to fill remaining axes; only one allowed.
- `np.newaxis` (≡ `None`) inserts a length-1 axis.
- **All basic-slicing results are views.**

### Advanced indexing (integer-array / bool)

- Triggered by integer / bool ndarray, non-tuple sequence, or tuple containing such.
- **Always returns a copy.**
- All index arrays broadcast jointly: `result[I] = x[ind_1[I], ind_2[I], ...]`.
- Result shape = (broadcast shape of index arrays) ⊕ (shape of un-indexed axes).
- Boolean array `b` with `b.shape == x.shape` → 1-D result of `True` elements in C order.

### Combined basic + advanced

- Single advanced + slices: advanced acts independently, then slice survives.
- Multiple advanced **separated by** slice/Ellipsis/newaxis → advanced subspace prepended to result.
- Multiple advanced **adjacent** → advanced subspace inserted in place.

### Outer-selection idiom — `np.ix_`

```python
x[np.ix_([0,3], [0,2])]       # 2×2 — corner gather (outer-product semantics)
x[[0,3], [0,2]]               # length-2 — diagonal gather (parallel zip)
```

### Critical pitfall — buffered fancy-indexed in-place

```python
x[np.array([1,1,3,1])] += 1   # increments index 1 ONCE, not three times
np.add.at(x, [1,1,3,1], 1)    # unbuffered scatter — three increments at index 1
```

Use `np.add.at` / `np.subtract.at` / `np.multiply.at` whenever indices may collide.

### Other index pitfalls

- `x[()]` on 0-D returns a scalar; `x[...]` always returns a view.
- Slicing a huge array and keeping a small view holds the whole base alive; copy explicitly when discarding the parent.
- Native NumPy index dtype is `intp`; mismatched dtypes can be slower.

[docs: basics.indexing.html, routines.indexing.html]

---

## Take / Put / Choose / Select / Compress

### `np.take(a, indices, axis=None, out=None, mode='raise')`

Same indices used along every 1-D slice of `a` along `axis`. `mode in {'raise','wrap','clip'}`. With `axis=None` operates on flattened `a`.

### `np.take_along_axis(arr, indices, axis=-1)` (default `-1` since 2.3)

`indices` must have same `ndim` as `arr`; non-axis dims must broadcast. Different indices per 1-D slice.

```python
ai = np.argmax(a, axis=1, keepdims=True)
np.take_along_axis(a, ai, axis=1)         # max values, axis kept
```

### `np.put(a, ind, v, mode='raise')` / `np.put_along_axis(arr, indices, values, axis)`

In-place destination forms. `np.put` ≡ `a.flat[ind] = v` (broadcasts `v`).

### `np.choose(a, choices, out=None, mode='raise')`

`a` integer index; `choices` is a sequence (length n); per output position, integer picks the choice array. Prefer `take_along_axis` if `choices` is itself an array.

### `np.select(condlist, choicelist, default=0)`

First-true semantics; reads as a piecewise function. Order matters.

```python
np.select([x<3, x>3], [-x, x**2], default=42)
# array([0, -1, -2, 42, 16, 25])
```

### `np.compress(condition, a, axis=None)`

Boolean-mask along an axis. Truncates if `len(condition) < a.shape[axis]`.

[docs: routines.indexing.html]

---

## Where / Nonzero / Argwhere / Flatnonzero

| function | semantics |
|---|---|
| `np.where(cond, x, y)` | broadcast-elementwise pick — **evaluates both branches!** |
| `np.where(cond)` | shorthand for `cond.nonzero()` — use `nonzero` for clarity |
| `np.nonzero(a)` | tuple of arrays per dim — suitable for indexing |
| `np.argwhere(a)` | `(N, ndim)` — coordinates grouped per element; **not** suitable for indexing |
| `np.flatnonzero(a)` | flat indices |

### `np.where` evaluates both branches — pitfall

```python
np.where(x != 0, 1/x, 0)              # WARNING: divide by zero in 1/x
np.divide(1, x, where=(x != 0),       # only evaluates where x != 0
          out=np.zeros_like(x))
```

### `==` is structural, not mathematical

`cos(x)**2 + sin(x)**2 == 1` is `False` element-wise for floats. Use `np.isclose`.

[docs: numpy.where, numpy.nonzero, numpy.argwhere, numpy.flatnonzero]

---

## Reshape / Ravel / Flatten / Transpose / Moveaxis

| op | view / copy | notes |
|---|---|---|
| basic slicing | always view | |
| advanced indexing | always copy | |
| `arr.T`, `swapaxes`, `transpose`, `moveaxis` | view (non-contiguous) | inverse: `transpose(a, argsort(axes))` |
| `arr.reshape(...)` | view if possible, copy otherwise | one dim may be `-1` |
| `arr.ravel(order='C')` | view when possible | supports `order='K'` (preserve memory order) |
| `arr.flatten(order='C')` | always copies | |
| `arr.astype(new_dtype)` | copy unless dtype matches | |
| `np.expand_dims(a, axis)`, `np.squeeze` | view | |
| `np.broadcast_to(arr, shape)` | read-only view; aliased memory | for memory-light kernel evaluation |
| `np.broadcast_arrays(*args)` | tuple of read-only views | independent copy: `[np.array(a) for a in ...]` |

`x.reshape(-1)` ≥ `x.ravel()` ≥ `x.flatten()` in view-likelihood. Prefer `.reshape(-1)` when you want a view; `.flatten()` when you need an independent buffer.

### View-or-fail idiom

```python
y = x.reshape(-1, copy=False)     # raises ValueError if a copy would be needed
```

### `np.moveaxis` for batched / channel reordering

```python
x = np.moveaxis(x, -1, 0)         # bring channel-last to front
A = np.moveaxis(A, ax_a, -1)      # align contraction axis to last
```

### `np.diagonal` returns a read-only view (since 1.9)

For in-place diagonal mutation use `np.fill_diagonal(a, val)`. For an independent copy: `np.diagonal(a).copy()`.

[docs: numpy.reshape, numpy.transpose, numpy.moveaxis, numpy.broadcast_to, numpy.diagonal]

---

## Stride Tricks

### `sliding_window_view(x, window_shape, axis=None, *, subok=False, writeable=False)`

View of all sliding windows. Result shape = `x_shape_trimmed + window_shape`. **Read-only by default.**

```python
v = sliding_window_view(x, 3)         # window length 3
v.mean(axis=-1)                       # 3-tap moving average

sliding_window_view(x, 3)[::2, :]     # stride between windows = 2
sliding_window_view(x, 5)[:, ::2]     # window of 5, every 2nd inside
```

Performance note: `O(N·W)`; often beaten by FFT (`scipy.signal.fftconvolve`), `scipy.ndimage` filters, or specialized cumulative algorithms (O(N) for moving mean via prefix sums).

### `as_strided(x, shape, strides, *, writeable=True)` — danger

Raw stride manipulation. **Out-of-bounds strides → invalid memory access.** Always derive new strides from `x.strides`. Strongly prefer `sliding_window_view`.

[docs: stride_tricks]

---

## Concatenation & Splitting

| goal | use |
|---|---|
| Add a new leading axis | `np.stack(seq, axis=0)` |
| Add a trailing axis | `np.stack(seq, axis=-1)` |
| Append rows | `np.concatenate(..., axis=0)` or `np.vstack` |
| Append cols | `np.concatenate(..., axis=1)` or `np.hstack` (caveat: 1-D differs) |
| 2-D columns from 1-D vectors | `np.column_stack` |
| Block-assemble from nested lists | `np.block` |
| Equal split | `np.split(arr, indices_or_sections, axis=0)` (raises if not divisible) |
| Uneven split | `np.array_split(arr, n, axis=0)` |
| Block-replicate whole array | `np.tile(A, reps)` |
| Repeat each element | `np.repeat(a, repeats, axis=None)` |

**`hstack` of 1-D arrays concatenates** (axis 0), not "horizontally" — use `column_stack` for stacking 1-D as columns of a 2-D.

**`tile` materializes** the full result; for arithmetic prefer broadcasting.

[docs: numpy.concatenate, numpy.stack, numpy.tile, numpy.repeat]

---

## Universal Functions (ufunc)

### Common kwargs (all kw-only except `out` which can be positional)

| kwarg | semantics |
|---|---|
| `out` | ndarray / `None` / tuple. Tuple of length `nout`. `out=...` (Ellipsis) forces ndarray return for 0-D (new in 2.3). |
| `where` | bool array, broadcast over inputs. False positions left untouched in `out` (uninitialized if `out` was freshly allocated). **Not valid for gufuncs.** |
| `axes` | list of tuples per operand for gufuncs. e.g. matmul `(i,j),(j,k)->(i,k)` → `[(-2,-1),(-2,-1),(-2,-1)]`. |
| `axis` | shorthand for single shared core dim. |
| `keepdims` | only for gufuncs with all-equal core-dim inputs and scalar outputs. |
| `casting` | `'no' \| 'equiv' \| 'safe' \| 'same_kind' \| 'unsafe'`. Default `'same_kind'` since 1.10. |
| `order` | `'C' \| 'F' \| 'A' \| 'K'`. Default `'K'` matches input. |
| `dtype` | force output DType class (not unit/byte-order). |
| `subok` | default `True`; `False` forces strict ndarray. |
| `signature` / `sig` | tuple of DTypes selecting a specific loop. |

### Attributes on a ufunc

`nin, nout, nargs, ntypes, types` (list of `'ii->i'`-style strings), `identity`, `signature` (gufunc core, e.g. `'(m,n),(n,p)->(m,p)'`).

### Methods

`__call__`, `reduce`, `accumulate`, `reduceat`, `outer`, `at`, `resolve_dtypes`.

### `out=` for memory control

```python
G = A * B
np.add(G, C, G)                       # ≡ G += C
np.add(a, b, out=a)                   # detected as no-overlap, no temp
```

### `where=` for masked computation

```python
np.add(a, b, where=mask)              # untouched outside mask in pre-existing out
```

### Critical pitfalls

- Reduction with too-narrow dtype silently wraps: `np.ones(128, np.int8).sum(dtype=np.int8) == -128`. Pass `dtype=` to widen.
- `where=False` on freshly allocated `out=None` leaves those entries **uninitialized** (garbage).
- `casting='unsafe'` can corrupt accumulations.
- Python `and`/`or` on arrays raises (`TypeError: ambiguous truth value`); use `&`/`|` with parens: `(a > 2) & (a < 5)`.
- `min`/`max` Python builtins on ndarray vs `np.minimum`/`np.maximum`: built-ins reduce; named ufuncs are element-wise binary.

[docs: ufuncs.html]

---

## ufunc Methods — reduce / accumulate / reduceat / outer / at

### `ufunc.reduce(array, axis=0, dtype=None, out=None, keepdims=False, initial=<no value>, where=True)`

Collapses one (or several) axes by left-fold of `op`. `axis=tuple` allowed for commutative ops; **undefined for non-commutative/non-associative**.

```python
np.add.reduce(X, axis=(0, 2))                 # collapse axes 0 and 2
np.minimum.reduce([], initial=np.inf)         # OK: inf
np.add.reduce(a, where=~np.isnan(a))          # NaN-safe sum
```

`initial` required for ops with no identity (e.g. `minimum`) on empty inputs. `where=` mask requires `initial=` for `minimum.reduce(..., where=mask)`.

### `ufunc.accumulate(array, axis=0, dtype=None, out=None)`

Cumulative left-fold along a single axis. `add.accumulate ≡ cumsum`. For multi-axis, call repeatedly.

### `ufunc.reduceat(array, indices, axis=0)` — segment reductions

For each `i`: `op.reduce(array[indices[i]:indices[i+1]])`. Last slice runs to `array.shape[axis]`.

```python
# Workhorse for ragged group reductions
np.multiply.reduceat(x, [0, 3], axis=1)        # collapse cols [0:3], [3:end]
```

### `ufunc.outer(A, B, **kwargs)`

`C[i_0..., j_0...] = op(A[i_0...], B[j_0...])`. `C.ndim = A.ndim + B.ndim`. `np.multiply.outer` is the strict generalization of `np.outer` (which ravels first). `np.tensordot(a, b, axes=((),()))` ≡ `np.multiply.outer(a, b)`.

### `ufunc.at(a, indices, b=None)` — unbuffered in-place

```python
counts = np.zeros(n_bins)
np.add.at(counts, bin_idx, 1)            # NOT counts[bin_idx] += 1
```

`ufunc.at` is slower than buffered fancy-index assignment when indices are unique. Use only when collisions matter.

[docs: numpy.ufunc.reduce, .accumulate, .reduceat, .outer, .at]

---

## `vectorize` and `frompyfunc`

### `np.frompyfunc(func, /, nin, nout, *, identity=None)`

Cheapest broadcasting around a scalar Python callable. Output dtype is always `object`.

### `np.vectorize(pyfunc, otypes=None, doc=None, excluded=None, cache=False, signature=None)`

A `for`-loop wrapper, **not a performance tool** — convenience only. `otypes`: dtype string or list — supply to skip the probe call. `excluded`: positional indices / kwarg names passed through unmodified. `signature`: gufunc-style core sig, e.g. `'(n),(n)->(),()'` for paired-output rowwise functions.

```python
# Per-row vectorization with a real signature (NOT scalar-broadcast)
pearsonr = np.vectorize(scipy.stats.pearsonr, signature='(n),(n)->(),()')
```

Pitfalls: `vectorize` runs the function once on `x[0]` to determine dtype (side effects fire twice). `excluded` and kwarg interface degrade performance further.

[docs: numpy.frompyfunc, numpy.vectorize]

---

## einsum — Index-Sum Notation

### `np.einsum(subscripts, *operands, out=None, dtype=None, order='K', casting='safe', optimize=False)`

- Implicit mode `'ij,jk'`: repeated label summed; output indices = those appearing exactly once, sorted alphabetically. **`'ji'` transposes** (alpha order forces output).
- Explicit mode (`'->'`): full control. **Required** to disable sums or fix output order.
- Repeated subscripts within one operand take a diagonal: `'ii'`=trace, `'ii->i'`=diag (writeable view!).
- Ellipsis `...` for broadcasting: `'...ii->...i'` batched diag, `'ij...,jk...->ik...'` matmul on leading axes.
- `optimize`: `False` (default), `True`/`'greedy'` (cubic search), `'optimal'` (exhaustive, exponential).

### Common patterns

| use | einsum |
|---|---|
| trace | `'ii'` |
| diag (view!) | `'ii->i'` |
| transpose | `'ji'` (= `'ij->ji'`) |
| sum axis=1 | `'ij->i'` or `'...j->...'` |
| matmul | `'ij,jk'` (≡ `np.matmul`) |
| inner product | `'i,i'` |
| outer product | `'i,j'` |
| batched matmul | `'bij,bjk->bik'` |
| tensor contraction $T_{ijk} T_{jil}$ | `'ijk,jil->kl'` |
| index transformation $C_{ea} C_{fb} T_{abcd} C_{gc} C_{hd}$ | `'ea,fb,abcd,gc,hd->efgh'` |

```python
# Greedy path drops naive 8-scaling to 5-scaling for index transformation
T = np.einsum('ea,fb,abcd,gc,hd->efgh', C, C, I, C, C, optimize='greedy')

# Pre-compute path once, reuse in hot loop
path, _ = np.einsum_path('ijk,ilm,njm,nlk,abc->', a,a,a,a,a, optimize='optimal')
for _ in range(N):
    np.einsum('ijk,ilm,njm,nlk,abc->', a,a,a,a,a, optimize=path)

# einsum returns a writeable VIEW on the diagonal:
A = np.zeros((3,3)); np.einsum('ii->i', A)[:] = 1
```

### `np.einsum_path(subscripts, *operands, optimize='greedy')` → `(path_list, str_repr)`

### Pitfalls

- Implicit-mode output is alpha-sorted. `'ij,jh'` returns the **transpose** of the matmul (`h<i`). Use explicit `'ij,jh->ih'`.
- No broadcasting by default in einsum; must use ellipsis to opt in.
- `optimize='optimal'` scales exponentially in number of terms — use `'greedy'` for >5 operands.

[docs: numpy.einsum, numpy.einsum_path]

---

## Tensor Contractions — `tensordot` / `matmul` / `dot` / `inner` / `outer` / `cross` / `kron` / `vecdot`

### `np.tensordot(a, b, axes=2)` — sum-product over specified axes

- `axes=int N`: sum over last $N$ of `a` against first $N$ of `b`. $N=0$ outer, $N=1$ plain dot, $N=2$ (default) double contraction $a:b$.
- `axes=(a_axes, b_axes)`: arbitrary contraction. Result = non-contracted axes of `a` followed by non-contracted axes of `b`.

```python
np.tensordot(a, b, axes=([1,0], [0,1]))         # ≡ np.einsum('ijk,jil->kl', a, b)
```

### `np.matmul(x1, x2)` (= `@`) — batched matrix product

Gufunc with signature `(n,k),(k,m)->(n,m)`. N-D (N>2): treated as **stack of matrices** in last two axes; broadcasts over leading axes.

```
a (9,5,7,4) @ c (9,5,4,3)  → matmul.shape = (9,5,7,3)
                             dot.shape    = (9,5,7,9,5,3)
```

- 1-D first arg → prepend size-1 row, strip after. 1-D second arg → append size-1 col, strip after.
- **No scalar multiplication** (raises). Use `*`.
- Vector·vector returns **inner product without** complex conjugation: `np.matmul([2j,3j], [2j,3j]) = -13+0j`. Use `np.vdot` or `np.linalg.vecdot` for conjugating dot.

### `np.dot(a, b, out=None)`

- 1-D, 1-D: inner (no conjugation).
- 2-D, 2-D: matmul (but prefer `@` / `matmul`).
- N-D `a`, M-D `b` (M ≥ 2): sum over **last axis of a** and **second-to-last of b** — outer-stacking. Differs from `matmul`. Don't use `dot` for batched matrix products.

### `np.inner(a, b)`

Sum over **last axis of both**: `inner(a,b)[i_..., j_...] = sum(a[i_...,:] * b[j_...,:])`. ≡ `tensordot(a,b,axes=(-1,-1))`. No conjugation.

### `np.outer(a, b)` — flattens both args first

For non-flattened generalization use `np.multiply.outer` or `np.einsum('i,j->ij', ...)`.

### `np.cross(a, b, axisa=-1, axisb=-1, axisc=-1, axis=None)`

Vector cross product in $\mathbb R^3$. **Dimension-2 input deprecated in 2.0** — use 3-D explicitly. Stacks of cross products via `axis*` kwargs.

### `np.kron(a, b)`

Kronecker product. Smaller input is left-padded with size-1 dims first.

### `np.linalg.vecdot(x1, x2, /, *, axis=-1)`

$\sum_i \overline{a_i} b_i$ — **conjugate-linear in first argument**. Differs from `np.dot` (no conjugation).

### Choose by structure

| problem | use |
|---|---|
| contraction over arbitrary index pairs | `tensordot` or `einsum` |
| batched matrix product | `matmul` / `@` (NEVER `dot` for batched) |
| stacks of vector dot products | `vecdot` |
| bilinear form $x^T A y$ | `np.einsum('i,ij,j->', x, A, y)` or `x @ A @ y` |
| 1-D conjugating inner | `vdot` |

[docs: numpy.tensordot, numpy.matmul, numpy.dot, numpy.inner, numpy.outer, numpy.cross, numpy.kron, numpy.linalg.vecdot]

---

## Reductions — `sum` / `prod` / `cumsum` / `cumprod` / `diff` / `gradient` / `trapezoid`

### Common signature

`f(a, axis=None, dtype=None, out=None, keepdims=<no value>, initial=<no value>, where=<no value>)` for `sum`/`prod`. `cumsum`/`cumprod` lack `keepdims/initial/where`.

- `axis=None` → flatten first.
- `axis=tuple` → reduce over multiple axes (sum/prod only).
- Integer-input dtype is **upcast to the platform default integer** (signed→intp, unsigned→uintp) regardless of input dtype size, **unless** input dtype is already wider.
- `np.sum` uses **pairwise summation** when reducing the fast (contiguous) axis — better roundoff than naive accumulation. `cumsum` does **not**.

### Integer overflow is silent and modular

```python
np.ones(128, dtype=np.int8).sum(dtype=np.int8)  # -128, wrapped
np.prod([2**29] * 4)                             # 16 on 32-bit
```

### Float-precision idiom

```python
np.mean(huge_f32, dtype=np.float64)              # avoid catastrophic cancellation
```

### Discrete calculus

`np.diff(a, n=1, axis=-1, prepend, append)` — `out[i] = a[i+1] - a[i]`. **Dtype preserved**: `uint8([1,0])` diff = `[255]` (modular). Cast unsigned to signed first if you want negative differences.

`np.gradient(f, *varargs, axis=None, edge_order=1)` — 2nd-order central differences interior, 1st or 2nd-order one-sided at boundaries. `varargs` may be scalar (uniform) or per-axis arrays (non-uniform grid).

```python
df_dy, df_dx = np.gradient(z, dy, dx)   # note y comes first (axis=0)
```

`np.trapezoid(y, x=None, dx=1.0, axis=-1)` (renamed from `trapz` in 2.0) — composite trapezoidal integral. With `x` provided, integrates **in sequence**, not sorted; decreasing `x` → negative integral.

[docs: numpy.sum, numpy.prod, numpy.cumsum, numpy.cumprod, numpy.diff, numpy.gradient, numpy.trapezoid]

---

## Statistics — Mean / Std / Var / Median / Quantile / Histogram

### `np.mean(a, axis, dtype, out, keepdims, *, where)`

Integer input → `float64` accumulator. Float input → same precision. **`float32` mean over many values can be inaccurate** — pass `dtype=np.float64`.

### `np.std`, `np.var` — `ddof` and 2.0+ `mean=` / `correction=`

$\text{var} = \sum_i |a_i - \bar a|^2 / (N - \text{ddof})$. **`ddof=0` (default) = population variance**; `ddof=1` = sample (Bessel-corrected). The single most common cross-package mistake.

`mean=` (new in 2.0): pass precomputed mean (with `keepdims=True` shape) to skip the second pass — ~30% speedup. `correction=`: Array-API alias for `ddof`.

```python
mu = np.mean(a, axis=1, keepdims=True)
sigma = np.std(a, axis=1, ddof=1, mean=mu)         # sample std, fast
```

### `np.median(a, axis, out, overwrite_input=False, keepdims)`

`overwrite_input=True` permits trashing `a` (input must already be ndarray). `axis` may be tuple.

### `np.quantile(a, q, axis, out, overwrite_input, method='linear', keepdims, *, weights=None)` and `np.percentile`

Nine Hyndman–Fan estimators (R types 1–9):

| `method` | H&F # | continuous? |
|---|---|---|
| `inverted_cdf` | 1 | discontinuous |
| `averaged_inverted_cdf` | 2 | discontinuous |
| `closest_observation` | 3 | discontinuous |
| `interpolated_inverted_cdf` | 4 | continuous |
| `hazen` | 5 | continuous |
| `weibull` | 6 | continuous |
| `linear` (default) | 7 | continuous |
| `median_unbiased` | 8 | continuous |
| `normal_unbiased` | 9 | continuous |

Plus legacy aliases for the linear family: `lower` (g=0), `higher` (g=1), `midpoint` (g=½), `nearest` (g=round).

**Weighted quantiles (NumPy 2.0)**: only `method='inverted_cdf'` supports `weights`.

```python
q = np.quantile(a, [0.25, 0.5, 0.75], axis=-1)   # leading axis = quantile axis
np.quantile(a, 0.5, weights=w, method='inverted_cdf')
```

R defaults to type-7; SAS to type-3; **cite the method when reporting numbers.**

### Histograms

`np.histogram(a, bins=10, range=None, density=None, weights=None) → (hist, bin_edges)`. All bins half-open `[e_i, e_{i+1})` **except the last is closed** $[e_{N-1}, e_N]$. `density=True` returns PDF: `sum(hist * diff(bin_edges)) == 1`, **not** `hist.sum() == 1`.

`np.bincount(x, weights=None, minlength=0)` — workhorse for ragged group-sum:

```python
group_sum = np.bincount(group_idx, weights=values)         # ragged group sum
group_count = np.bincount(group_idx)
group_mean = group_sum / np.maximum(group_count, 1)
```

`np.unique(ar, return_index, return_inverse, return_counts, axis, *, equal_nan=True, sorted=True)` — sorted unique values; `axis` returns unique sub-arrays (e.g. unique rows with `axis=0`).

[docs: numpy.mean, numpy.std, numpy.var, numpy.median, numpy.quantile, numpy.histogram, numpy.bincount, numpy.unique]

---

## Element-wise Extrema and Clipping

| | NaN handling |
|---|---|
| `np.maximum`/`np.minimum` | propagate (any NaN → NaN) |
| `np.fmax`/`np.fmin` | ignore (NaN loses unless both NaN) |
| `np.amax`/`np.amin` | reduction; propagates NaN |
| `np.nanmax`/`np.nanmin` | reduction; ignores NaN |

```python
np.maximum([np.nan, 0, np.nan], [0, np.nan, np.nan])  # [nan, nan, nan]
np.fmax(    [np.nan, 0, np.nan], [0, np.nan, np.nan]) # [0., 0., nan]
```

`np.clip(a, a_min, a_max, out=None, *, min=, max=, **kwargs)` — equivalent to `np.minimum(a_max, np.maximum(a, a_min))` but faster. **No check** that `a_min < a_max`. `min`/`max` (Array-API names, NumPy 2.1) are alternatives.

[docs: numpy.maximum, numpy.minimum, numpy.fmax, numpy.fmin, numpy.clip]

---

## Floating-Point Error Control

### `np.seterr(all=None, divide=None, over=None, under=None, invalid=None) → dict`

Modes: `'ignore' | 'warn' | 'raise' | 'call' | 'print' | 'log'`. Returns dict of previous settings.

### `np.errstate(**kwargs)` — context manager / decorator

Thread- and asyncio-safe (since 2.0), but **may not be entered more than once**. Do not decorate async functions.

```python
with np.errstate(divide='raise', invalid='raise'):
    y = np.where(x != 0, 1/x, 0)        # STILL TRIGGERS — np.where evaluates both
```

Protected division must use `np.divide(1, x, where=(x != 0), out=np.zeros_like(x))`, not `np.where`.

[docs: numpy.errstate, numpy.seterr]

---

## Linear Algebra — `numpy.linalg` (BLAS/LAPACK)

> **Module gap (vs `scipy.linalg`)**: no `lu`/`lu_factor`/`lu_solve`, no generalized `eig(A,B)`. Use `scipy.linalg`.

### Stacked-mode broadcasting

Signatures `(..., M, M)` — last two axes are the matrix; leading axes broadcast. SciPy linalg generally does NOT broadcast.

```python
# Batch-diagonalize 1000 Hermitian 4×4 in one call
A = rng.normal(size=(1000, 4, 4)) + 1j * rng.normal(size=(1000, 4, 4))
A = 0.5 * (A + np.linalg.matrix_transpose(A).conj())
w, V = np.linalg.eigh(A)            # w: (1000, 4), V: (1000, 4, 4)
```

### Key traps (use `scipy.linalg` for LU and generalized eigen)

- `solve` b-shape changed in 2.0: only exact 1-D b is column vector; everything else is (M,K) stack.
- `lstsq` rcond default changed to `None` (auto `eps*max(M,N)`) in 2.0; `residuals` empty `(0,)` when rank-deficient or M ≤ N.
- `inv(A) @ b` silently returns garbage for ill-conditioned A without `LinAlgError` — use `solve`.
- `pinv` rcond default `1e-15` is NOT noise-aware (tune `rtol`).
- `det` overflows at moderate N — always use `slogdet` for N ≥ 50.
- `eigh` does NOT check Hermitian-ness — silently reads one triangle only. `eig` returns unordered complex eigenvalues.
- `svd` returns `Vh` (conjugate-transposed right factor), NOT `V`. Use `full_matrices=False` for reconstruction.
- `cholesky` does NOT check positive-definiteness.
- `matrix_rank` default tol is calibrated to roundoff, not data noise — tune `tol` or `rtol`.
- `eig`/`eigvals` unordered; `eigh` ascending; `svd` descending — never mix without resorting.
- Array-API additions in 2.0: `matrix_norm`, `vector_norm`, `matmul`/`vecdot`/`trace`/`diagonal`/`matrix_transpose` use last-two-axes convention (stricter than `np.*` versions).
- BLAS threadpool is global — use `threadpoolctl.threadpool_limits(1)` inside Python-level workers.

[docs: routines.linalg.html]

---

## Random — Modern API (`numpy.random`)

### Architecture (NumPy 2.x)

`Generator` (distribution layer) wraps a `BitGenerator` (raw bit stream). `SeedSequence` mediates seed → bit-generator state. Default `Generator` uses `PCG64`.

```python
rng = np.random.default_rng()              # PCG64, OS entropy
rng = np.random.default_rng(secrets.randbits(128))   # 128-bit OS entropy (recommended)
```

`Generator` is **not bit-stable across NumPy versions** for distribution methods. `RandomState` is. Pin NumPy for cross-version reproducibility.

### BitGenerator inventory

| BitGenerator | Period | Default? | Notes |
|---|---|---|---|
| `PCG64` | $2^{128}$ | yes | 2^127 streams |
| `PCG64DXSM` | $2^{128}$ | no | recommended for highly-parallel work |
| `MT19937` | $2^{19937}-1$ | no | legacy / RandomState, fails some tests |
| `Philox` | $2^{256}-1$ | no | counter-based, key-keyed independent streams |
| `SFC64` | $\sim 2^{255}$ | no | typically fastest, no `jumped` |

### `SeedSequence` — entropy hashing

```python
ss = np.random.SeedSequence()              # OS entropy
print(ss.entropy)                           # log for reproducibility
```

Hash avalanche: adjacent integer seeds produce uncorrelated states. `pool_size=4` (128-bit, default).

### Parallel RNG strategies

**(1) `spawn` tree (recommended)** — tree-hash, stateless assignment:
```python
parent = np.random.default_rng(secrets.randbits(128))
workers = parent.spawn(N)
```

**(2) Sequence-of-int** — prepend worker_id to root, don't add:
```python
rng = np.random.default_rng([worker_id, root_seed])   # ID prepended
```
**ANTI-PATTERN**: `default_rng(root_seed + worker_id)` — adjacent root seeds + sequential IDs produce overlapping streams.

**(3) Philox key** — guaranteed independent streams, no coordination:
```python
streams = [Philox(key=root + sid) for sid in range(10)]
```

**(4) `jumped` chain** — advance by 2^64 steps. Don't call `jumped()` on a jumped child on top of root — overlaps.

### Distribution methods

`random`, `integers`, `choice`, `bytes`, `standard_normal`, `normal`, `uniform`, `multivariate_normal`, `dirichlet`, `multinomial`, `poisson`, `binomial`, `exponential` (scale=1/rate), `gamma`, `beta`, `shuffle`, `permutation`, `permuted`. Full signatures: `random/generator.html`.

Distributions with `out=` (`random`, `standard_normal`, `standard_exponential`, `standard_gamma`) support multithreaded fill — each thread owns a distinct Generator, fills its own preallocated array slice.

### Critical RNG pitfalls

- **Global `np.random.<dist>` in libraries** — hidden singleton `RandomState`, mutated by other code, untestable, not thread-safe. Always accept a `Generator` parameter.
- **`np.random.seed(x)`** — mutates global singleton; never use in tests or libraries.
- `Generator` not bit-stable across NumPy versions; `RandomState` is.
- Ziggurat ≠ Box–Muller: `Generator.standard_normal` not bit-equal to `RandomState.randn` even with same seed.
- `rng.uniform(low, high)` can return `high` due to FP rounding.
- `rng.choice(..., p=...)` different algorithm than no-`p` path even for uniform `p`.
- `rng.choice(..., replace=False, shuffle=False)` is not a uniform random permutation.
- `multivariate_normal` SVD instability on equal singular values — use `method='cholesky'` for SPD `cov`.
- `integers` `uint64` with `high=2**64` requires `np.array([2**64], dtype=object)`.
- `Philox` 25–35% perf on Windows vs MT19937; use only when keyed stream independence matters.
- `SFC64` has no `jumped`; parallel splitting must go via `SeedSequence.spawn`.

[docs: random/index.html, random/generator.html, random/parallel.html, random/multithreading.html]

---

## FFT — `numpy.fft`

### Conventions

Forward DFT:
$$
A_k = \sum_{m=0}^{n-1} a_m\, e^{-2\pi i\, mk/n}, \quad k=0,\ldots,n-1.
$$

Inverse: same with $+$ sign and $1/n$ factor under default `norm="backward"`.

### Type promotion (silent)

`float32 → float64` and `complex64 → complex128`. To avoid promotion use `scipy.fftpack`. **Most common silent precision upcast in real workflows.**

### Normalization

| `norm` | forward | inverse | unitary? |
|---|---|---|---|
| `"backward"` (default; `None` aliased) | 1 | $1/n$ | no |
| `"ortho"` | $1/\sqrt n$ | $1/\sqrt n$ | yes (Plancherel-preserving) |
| `"forward"` | $1/n$ | 1 | no |

### Standard-order frequency layout (output of `fft`)

- `A[0]` = DC (always real for real input).
- `A[1:n//2]` = positive frequencies in increasing order.
- `A[n//2+1:]` = negative frequencies in order of decreasingly negative.
- Even `n`: `A[n//2]` aliases ±Nyquist, purely real.

### `fftfreq` / `rfftfreq`

```
fftfreq, even n:  [0, 1, …, n/2-1, -n/2, …, -1] / (d·n)
fftfreq, odd  n:  [0, 1, …, (n-1)/2, -(n-1)/2, …, -1] / (d·n)
rfftfreq, even n: [0, 1, …, n/2-1, n/2] / (d·n)         # Nyquist is POSITIVE here
rfftfreq, odd  n: [0, 1, …, (n-1)/2-1, (n-1)/2] / (d·n)
```

### `fftshift` / `ifftshift`

`fftshift` and `ifftshift` agree for even-length axes but **differ by one sample for odd-length**. For round-trips on odd-length data: `ifftshift(fftshift(x)) == x`, never `fftshift(fftshift(x))`.

```python
freq_native = np.fft.fftfreq(n, d=dt)             # use this in spectral math
freq_centered = np.fft.fftshift(freq_native)      # use this only for plots
A_centered = np.fft.fftshift(A, axes=(-2,-1))
```

### Real-input transforms

`rfft` outputs `n//2+1` complex bins. `irfft` requires you to pass `n` to disambiguate even vs odd original length — without it, defaults to `2*(m-1)` (even). **Forgetting `n` for odd-length signals corrupts silently.**

```python
A = np.fft.rfft(a)
np.allclose(np.fft.irfft(A, len(a)), a)         # the len(a) is mandatory for odd n
```

### Fourier resampling (real signal)

```python
a_resamp = np.fft.irfft(np.fft.rfft(a), m)      # truncation/padding at high freq
```

### N-D real transforms for PDE pseudo-spectral methods

```python
u_hat = np.fft.rfftn(u)
kx = np.fft.fftfreq(Nx, d=dx) * 2*np.pi
ky = np.fft.fftfreq(Ny, d=dy) * 2*np.pi
kz = np.fft.rfftfreq(Nz, d=dz) * 2*np.pi
```

### `fft2` / `fftn` `s` and `axes`

`s[i] = -1` (NumPy 2.0) means "use full input length" (no padding/trimming). `s` and `axes` must have same length. `out=` is incompatible with non-trivial `s` over non-final axes.

[docs: routines.fft.html and per-function pages]

---

## Polynomials — `numpy.polynomial` Package

### Two parallel APIs

| | Legacy (`poly1d`, `polyfit`, `polyval`) | New (`Polynomial`, `Chebyshev`, ...) |
|---|---|---|
| Coeff order | decreasing degree | increasing degree (`coef[i]` = deg-$i$) |
| Conditioning | Vandermonde, ill-conditioned | scaled via `domain`/`window` mapping |
| Status | legacy | recommended |

### `domain` / `window` — the load-bearing pair

The class linearly maps `domain → window` before evaluating the basis. `window` defaults to `[-1, 1]` (canonical well-conditioned interval). `fit(x, y, deg)` auto-picks `domain=[x.min(), x.max()]` and remaps — that's why Chebyshev/Legendre fits are stable and `polyfit` is not. Never manually compute coefficients on un-normalized data — mathematically inequivalent unless `domain == window`.

Convenience classes: `Polynomial`, `Chebyshev`, `Legendre`, `Hermite` (physicists' $H_n$), `HermiteE` (probabilists' $He_n$), `Laguerre`. All share identical `(coef, domain, window, symbol)` constructor. Immutable — no augmented ops. Cross-class arithmetic raises `TypeError` on domain/window/class mismatch. Operators: `+ - * // % divmod ** == != ()`; `//` is polynomial division.

### Choose basis by problem class

| problem | basis |
|---|---|
| Smooth on finite real interval | **Chebyshev** (geometric convergence, near-min-max) |
| $L^2$ projection on $[-1,1]$, Gauss–Legendre integrals | **Legendre** |
| $[0,\infty)$ with exponential decay (bound-state wavefunctions) | **Laguerre** |
| $\mathbb R$ with Gaussian decay (harmonic oscillator) | **Hermite** / **HermiteE** |
| Pure power basis, small controlled interval | **Polynomial** |

| Basis | Weight | Quadrature |
|---|---|---|
| Chebyshev | $1/\sqrt{1-x^2}$ | `chebgauss(deg)` |
| Legendre | $1$ | `leggauss(deg)` |
| Hermite | $e^{-x^2}$ | `hermgauss(deg)` |
| Laguerre | $e^{-x}$ | `laggauss(deg)` |
| HermiteE | $e^{-x^2/2}$ | `hermegauss(deg)` |

Free-function prefix system: `cheb`/`leg`/`herm`/`lag`/`herme`/`poly` — `*add`, `*mul`, `*val`, `*der`, `*int`, `*fit`, etc. See `routines.polynomials.html`.

### Pitfalls

- Power-basis fits (`Polynomial.fit`, `polyfit`) on data far from origin or high degree are ill-conditioned — use Chebyshev/Legendre `fit`.
- Cross-basis conversion of high-degree series is numerically dangerous (Chebyshev degree 50 → Polynomial = "essentially random"). Keep the natural basis.
- `==` checks coefficients AND domain/window — two polys representing the same function on different intervals compare unequal.
- `poly1d` foot-gun: `np.square(p)` squares the coefficient array, not the polynomial. Use `p ** 2`.
- `polyfit` weights `w[i]` apply to the unsquared residual — for inverse-variance use `w[i] = 1/sigma_i`, NOT `1/sigma_i**2`.

[docs: routines.polynomials.html, routines.polynomials.classes.html]

---

## `numpy.interp` — 1-D piecewise-linear interpolation

```python
np.interp(x, xp, fp, left=None, right=None, period=None)
```

- `xp`: 1-D, must be **monotonically increasing** (unenforced — non-monotone gives meaningless output, no error). NaN in `xp` is forbidden.
- `fp`: 1-D, same length as `xp`; can be float or complex.
- `left`/`right`: out-of-range fill (defaults: `fp[0]` / `fp[-1]`); ignored if `period` is set.
- `period`: if given, `x` and `xp` are reduced mod `period`, and `xp` is internally re-sorted; enables interpolation in angular coordinates.

**Pitfalls**: no error on unsorted `xp` — silent garbage. Always check `np.all(np.diff(xp) > 0)`. `left`/`right` are fill values, **not extrapolation** — there is no extrapolation mode in `np.interp`. For extrapolation use `scipy.interpolate.interp1d(..., fill_value="extrapolate")`.

[docs: numpy.interp]

---

## Window Functions

All return a 1-D ndarray of length `M`, normalized so the maximum is 1 (and 1 actually appears only when `M` is odd).

| Window | Formula | Property |
|---|---|---|
| `np.hanning(M)` | $0.5 - 0.5 \cos(2\pi n/(M-1))$ | Cosine bell; endpoints 0 |
| `np.hamming(M)` | $0.54 - 0.46 \cos(2\pi n/(M-1))$ | Endpoints 0.08; lower first sidelobe |
| `np.blackman(M)` | three-cosine | Near-minimal leakage |
| `np.bartlett(M)` | triangular | Linear taper |
| `np.kaiser(M, beta)` | $I_0(\beta\sqrt{1 - 4n^2/(M-1)^2}) / I_0(\beta)$ | Bessel-based; tunable via `beta` |

**Kaiser `beta` rule of thumb:** 0 = Rectangular, 5 = Hamming-like, 6 = Hanning-like, 8.6 = Blackman-like, 14 = aggressive sidelobe suppression.

```python
# Apply window before FFT to control spectral leakage
N = 4096
w = np.hanning(N)
A = np.fft.rfft(signal[:N] * w)
# Coherent power correction:  P /= (w**2).sum()/N
```

**Pitfalls**: "Maximum normalized to one" — the area (DC gain) is **not** 1. Divide by `w.sum()` for amplitude or `(w**2).sum()` for power across windows. The denominator `M-1` means the window is *symmetric* (Hanning reaches zero at both endpoints; Hamming stops at 0.08); for *periodic* length-`M` FFT use `np.hanning(M+1)[:-1]`.

### `np.sinc(x)` — normalized

$\sin(\pi x)/(\pi x)$ with limit 1 at 0. **Normalized** convention (with the $\pi$); for math literature's $\sin(x)/x$ call `np.sinc(x / np.pi)`. The implicit $\pi$ trips users — silent factor-of-$\pi$ in bandwidth.

### `np.i0(x)` — modified Bessel $I_0$

Clenshaw-style Chebyshev expansions. Doc explicitly recommends `scipy.special.i0` instead — that is a true ufunc in C and over an order of magnitude faster.

[docs: routines.window.html, numpy.sinc, numpy.i0]

---

## Masked Arrays — `numpy.ma`

`MaskedArray` = (ndarray data, boolean mask, fill_value). `ma.masked` is the sentinel; `ma.nomask` = `np.False_`. Constructors: `ma.array`, `ma.masked_where`, `ma.masked_invalid`, `ma.masked_values`. Key methods: `.data`, `.mask`, `.filled()`, `.compressed()` (always 1-D). Ufuncs auto-mask domain violations (`ma.log`, `ma.sqrt`). `hard_mask=True` blocks unmasking. Sort masked-last with `ma.sort(a, endwith=True)`.

Pitfalls: masked data may be mutated by ops ("invalid entries not processed" is NOT guaranteed). Setting element when `mask is nomask` raises TypeError — assign `ma.masked` first. `compressed()` always 1-D.

[docs: maskedarray.html, routines.ma.html]

---

## Structured Arrays + recarray

### Structured dtype = sequence of named fields

Each field has `(name, dtype, shape?)`, byte offset, and total `itemsize`. Base type is `np.void`. Field dtype may itself be structured (nesting) or a sub-array dtype.

### Five construction forms

1. List of tuples: `np.dtype([('x','f4'),('y',np.float32),('z','f4',(2,2))])` — most explicit.
2. Comma string: `np.dtype('i8, f4, S3')` or `np.dtype('3int8, float32, (2,3)float64')` — auto-named f0,f1,...
3. Dict with names/formats/offsets/itemsize/aligned/titles.
4. Dict `{name: (dtype, offset[, title])}`.
5. `(base_dtype, new_dtype)` — reinterpret bytes as struct (union-like).

`align=False` (default) packs back-to-back; `align=True` pads like C struct (not guaranteed bit-identical across implementations).

### Indexing semantics

| index | result |
|---|---|
| `arr['name']` | view of that field with the field's dtype/itemsize and original strides |
| `arr[['a','c']]` (multi-field) | view with original itemsize; gaps for unindexed fields |
| `arr[i]` (scalar int) | `np.void` structured scalar — *mutable*, view into row |

### Multi-field gotcha (since 1.16)

`a[['x','z']].view('f4')` raises `ValueError` because the view retains gaps from unindexed fields. Use:
- `np.lib.recfunctions.repack_fields(a[['x','z']])` to get a packed copy then `.view`, or
- `np.lib.recfunctions.structured_to_unstructured(a[['x','z']])` for safe unstructured conversion.

### Assignment rules

- Tuple → row (positional): `x[1] = (7, 8, 9)` (use **tuple, not list/array** — list triggers broadcasting).
- Scalar → all fields: `x[:] = 3`.
- Struct → struct: copy is **by position**, not by name. Use `recfunctions.assign_fields_by_name` for name-based copy.

### `numpy.lib.recfunctions` (selected)

| function | use |
|---|---|
| `repack_fields(a, align, recurse)` | remove overlap/padding, canonical layout |
| `structured_to_unstructured(a)` | safe, dtype-promoting unstructured view/copy |
| `unstructured_to_structured(a, dtype)` | inverse |
| `apply_along_fields(func, arr)` | reduction across fields |
| `assign_fields_by_name(dst, src, zero_unassigned=True)` | name-based copy |
| `merge_arrays(seqarrays, fill_value, flatten, usemask, asrecarray)` | field-wise merge |
| `append_fields(base, names, data, dtypes, ...)` | add columns |
| `drop_fields(base, drop_names, ...)` | remove (incl. nested) |
| `rename_fields(base, namemapper)` | rename (incl. nested) |
| `join_by(key, r1, r2, jointype='inner'\|'outer'\|'leftouter', ...)` | structured join |

### `numpy.recarray` — attribute access

Subclass of ndarray with `dtype = (np.record, fields)`. Adds `recarr.foo` ≡ `recarr['foo']`. Use `arr.view(np.recarray)` for cheap conversion. **If a field name collides with an ndarray attribute** (`shape`, `dtype`, …), the attribute wins — access only via `[name]`. Slower than plain structured arrays.

### Pitfalls

- `dtype` objects are not singletons: `np.dtype([('a', float)]) is np.dtype([('a', float)]) → False`. Always compare with `==`, never `is`.
- C-struct interop is **not guaranteed bit-identical** — padding rules are C-implementation-dependent.
- Object-dtype fields cannot overlap with other fields (would clobber the GC pointer).
- `np.array([list_of_lists], dtype=struct_dtype)` triggers broadcasting — use **tuples** for row literals.

[docs: basics.rec.html, arrays.dtypes.html, routines.dtype.html, numpy.recarray]

---

## Datetime / Timedelta / Business Days

### `datetime64` model

Proleptic Gregorian, naive (no TZ, no leap seconds). 64-bit integer count of units since UNIX epoch `1970-01-01T00:00`. `NaT` = not-a-datetime.

| unit | absolute span | note |
|---|---|---|
| `Y, M` | ±9.2e18 yr | **non-linear** — cannot cast to `D` under `'same_kind'`, use `casting='unsafe'` |
| `W, D` | ±2.5e16 yr | — |
| `h, m, s, ms, us` | wide | — |
| `ns` | **[1678, 2262] AD** | most common trap — out-of-range silently overflows |
| `ps, fs, as` | very narrow | — |

### Key idioms

```python
np.datetime64('2005-02-25')                          # auto-unit 'D'
np.array([0, 1577836800], dtype='datetime64[s]')     # from POSIX epoch
np.datetime64('2009') + np.timedelta64(20, 'D')      # 2009-01-21
d1 - d2     # timedelta64
d / d2      # float (7.0)
```

`datetime64('2005') == datetime64('2005-01-01') → True`.

### Business-day API

Uses `datetime64[D]`. `busday_count(begin, end, weekmask='1111100', holidays=[])` — **end is exclusive**. `busday_offset(dates, offsets, roll='raise')` — roll options: forward/backward/following/preceding/modifiedfollowing/modifiedpreceding/nat. `np.busdaycalendar(weekmask='1111100', holidays=[])` for pre-built reuse.

### Pitfalls

- `ns` precision range is only [1678, 2262] AD — beyond this silently overflows.
- `Y`/`M` are non-linear and require `casting='unsafe'` to convert to days.
- No leap seconds: `'2016-12-31T23:59:60'` raises. Differences across leap-second boundaries are off by integer seconds.
- Timezone-offset strings parse but coerce silently to UTC (deprecated since 1.11).
- Arithmetic propagates `NaT`.

[docs: arrays.datetime.html]

---

## Strings — Fixed-Width vs `StringDType`

Fixed-width (pre-2.0, default for string literals): `'S'`/`'a'` are zero-terminated byte strings (not unicode — embedded `\0` truncates). `np.str_` is UCS4 (4× memory of UTF-8 for ASCII). Detected dtype scales width to longest input in the list — appending longer string silently truncates.

`StringDType` (NumPy 2.0+): UTF-8 variable-width. **Array buffer is NOT string data** — `arr.data`, raw memmap, `tobytes()` are wrong for character data. `astype("V5")` cast capacity is BYTES not characters (non-ASCII may overflow). `astype(np.str_)` raises TypeError (must specify width).

Missing-data: `na_object` kwarg — NaN-like (`np.nan`) self-propagates and sorts to end; string-like (str subclass) treated as literal; None/other raises TypeError on string ops. `coerce=False` rejects non-str inputs.


## `numpy.memmap`

`np.memmap(filename, dtype=np.uint8, mode='r+', offset=0, shape=None, order='C')`. Modes: `'r'` read-only, `'r+'` read/write (default), `'w+'` create/overwrite (shape required), `'c'` copy-on-write (RAM only). **Must call `flush()` to commit writes** — no deterministic close, GC-driven. Companion: `numpy.lib.format.open_memmap()` for .npy-preserving mmap.

```python
fp = np.memmap('data.dat', dtype='float32', mode='w+', shape=(3,4))
fp[:] = data[:]; fp.flush()                 # create + commit
fp = np.memmap('data.dat', dtype='float32', mode='r+', offset=16)  # skip header
fp = np.memmap('rec.dat', dtype=[('t','f8'),('xy','f4',(2,))], mode='r+', shape=(N,))
```

Pitfalls: 32-bit max 2GB; `mode='w+'` truncates; Windows may file-lock until GC; some ops strip memmap type silently.

[docs: numpy.memmap]

---

## IO

| format | speed | size | mmap | lossy? |
|---|---|---|---|---|
| `.npy` | fastest | raw | yes | no |
| `.npz` (savez) | fast | raw + zip | no | no |
| `.npz` (compressed) | slower | small | no | no |
| `.txt` | slow | huge | no | **yes** |

`np.save(file, arr, allow_pickle=True)`, `np.savez(file, **kwds)`, `np.savez_compressed(file, **kwds)`, `np.load(file, mmap_mode=None, allow_pickle=False)`. `.npy` supports mmap (`mmap_mode='r'`) for lazy paging. `.npz` returns `NpzFile` — must close (use `with`).

**`allow_pickle=False` is the default since 1.16.3** — loading object arrays raises without `allow_pickle=True`. Text I/O is lossy: `savetxt` default `'%.18e'` round-trips float64 but not bit-exact. Use `.npy` for checkpoints. For missing values / mixed dtypes / fixed-width → `loadtxt` or `genfromtxt` (`usemask=True` returns MaskedArray).

[docs: routines.io.html]

---

## Dispatch Protocols — Custom Containers / Backend Interop

Three protocols: `__array__` (coercion to ndarray — `copy=False` MUST raise if copy needed), `__array_ufunc__` (overrides ufuncs — method ∈ {call,reduce,accumulate,outer,at,inner}, return NotImplemented to defer), `__array_function__` (overrides general API, NEP 18 — dict of handlers + @implements). Inherit `NDArrayOperatorsMixin` to route Python ops through ufuncs.

Library interop: pandas Series has array/ufunc; PyTorch uses `__torch_function__` not ufunc (DLPack available, CPU-only); CuPy has ufunc/function/DLPack; Dask has array/ufunc. DLPack imports are read-only. Always return NotImplemented (never raise) on unknown types.

Pitfalls: NumPy calls `__array_function__` only on the first arg of each unique type; in-place ops (`arr += obj`) cannot return NotImplemented from ndarray side; DLPack arrays are read-only.

[docs: basics.dispatch.html, basics.interoperability.html]

---

Subclassing ndarray is legacy. Use dispatch protocols instead. `__array_finalize__` fires on all three creation paths (explicit, view casting, new-from-template). `np.asanyarray` preserves subclass; `np.asarray` strips. Many ops silently drop subclass info. [docs: basics.subclassing.html]

---

## Generalized Ufuncs (gufuncs)

### Signature grammar

- `(i),(i)->()` — inner product. Same name = same size enforced.
- `(m,n),(n,p)->(m,p)` — matrix multiply.
- `(n),(n,p)->(p)` — vector-matrix.
- `(m,n),(n)->(m)` — matrix-vector.
- `(m?,n),(n,p?)->(m?,p?)` — `matmul` style; `?` modifier means "core dim only if present on all inputs/outputs sharing it; else size 1".
- `(3),(3)->(3)` — frozen integer dimension; size must equal the literal.
- `(n,d)->(p)` — output-only dim `p` is unconstrained → must be supplied via `out=` or computed by `process_core_dims_func`.

### Loop vs core dims

Core dims matched right-to-left against each operand's shape. Remaining (left) dims are loop dims, broadcast across operands per usual rules. **Same dim-name across operands forces *exact* equality, no broadcasting.**

### Pitfalls

- Pre-1.10 gufuncs allowed missing core dims (filled with size-1) — newer versions reject.
- Same dim-name does *not* broadcast — must match exactly. Use distinct names if you want size flexibility.
- `process_core_dims_func` is the *only* way to support output-only core dims.

[docs: c-api/generalized-ufuncs.html]

---

## Sorting & Partitioning

### `np.sort(a, axis=-1, kind=None, order=None, *, stable=None)`

| `kind` | speed | worst | workspace | stable |
|---|---|---|---|---|
| `'quicksort'` (default; introsort: heapsort fallback) | 1 | O(n log n) | 0 | no |
| `'heapsort'` | 3 | O(n log n) | 0 | no |
| `'mergesort'` | 2 | O(n log n) | ~n/2 | yes |
| `'stable'` | 2 | O(n log n), O(n) for int (radix) | ~n/2 | yes |

`'stable'` and `'mergesort'` map to **timsort** for most dtypes and **radix sort O(n)** for integer dtypes of 16 bits or less (bool, int8/16, uint8/16). `stable=True` (NumPy 2.0) is the recommended kwarg form.

- Default `axis=-1` (last). `axis=None` flattens before sort.
- **NaN sorts to end**. Complex order: `[R+Rj, R+nanj, nan+Rj, nan+nanj]`. NaT sorts to end.
- `order=` for structured dtypes — list of field names.

### `np.argsort(a, axis=-1, kind=None, order=None, *, stable=None)`

Returns int index array; `np.take_along_axis(a, idx, axis=axis)` is the canonical reapply.

### `np.lexsort(keys, axis=-1)` — multi-key sort

**Last key is primary**; ties broken by previous keys. Counterintuitive: `np.lexsort((b, a))` means "sort by `a`, break ties by `b`". Always stable.

```python
ind = np.lexsort((first_names, surnames))   # primary: surnames; tie: first_names
```

### `np.partition(a, kth, axis=-1, kind='introselect')` — top-k / median in O(n)

After call: `a[kth]` is at its sorted position; left partition ≤ pivot, right ≥. **Order *within* partitions is undefined.**

```python
# Top-k by value, k ≪ n
idx = np.argpartition(a, -k)[-k:]            # k unsorted top indices
top = a[idx]
order = np.argsort(-top); idx = idx[order]   # sort just the k

# Median via partition (faster than full sort)
m = np.partition(a, a.size//2)[a.size//2]
```

### `np.searchsorted(a, v, side='left', sorter=None)` — binary search

`side='left'`: returns *i* with `a[i-1] < v ≤ a[i]`. `side='right'`: `a[i-1] ≤ v < a[i]`. Pass `sorter=` to avoid materializing a sorted copy of `a`. O(log n) per query, vectorized in `v`.

```python
edges = np.array([0, 1, 2, 5, 10])
bin_idx = np.searchsorted(edges, x, side='right') - 1
```

### Pitfalls

- Default sort is **not stable**. If parallel arrays must be permuted consistently with ties preserved, use `kind='stable'` or `argsort`+`take_along_axis`.
- `lexsort` "last is primary" is the most common bug source.
- `argpartition` indices are **not sorted within partitions** — sort separately if you need ordered top-k.
- `partition` along axes other than the last copies the array.
- `searchsorted` requires `a` sorted ascending — pass `sorter=` for unsorted reference arrays.

[docs: numpy.sort, numpy.argsort, numpy.lexsort, numpy.partition, numpy.searchsorted]

---

## Set Operations

| routine | semantics |
|---|---|
| `np.unique(ar, return_index, return_inverse, return_counts, axis=None, *, equal_nan=True)` | sorted unique values |
| `np.unique_all(x)` | tuple of (values, indices, inverse, counts) |
| `np.intersect1d(ar1, ar2, assume_unique=False, return_indices=False)` | sorted unique ∩ |
| `np.union1d(ar1, ar2)` | sorted unique ∪ |
| `np.setdiff1d(ar1, ar2, assume_unique=False)` | sorted unique ar1 \\ ar2 |
| `np.setxor1d(ar1, ar2, assume_unique=False)` | symmetric difference |
| `np.isin(element, test_elements, assume_unique=False, invert=False, *, kind=None)` | bool mask, element-shape preserved |

### `np.isin(element, test_elements, kind={None,'sort','table'})`

- `'sort'`: memory ≈ 6·(|elem|+|test|).
- `'table'`: integer/bool only; memory ≈ |elem| + (max−min)(test). Faster when `log10(|test|) > (log10(range(test))−2.27)/0.927`.
- `None`: chooses `'table'` if its memory budget ≤ 6·(|elem|+|test|), else `'sort'`.

**`np.isin(a, set([1,2,3]))` does NOT work** — `np.array(set)` produces a 0-d object array. Pass a list or `list(set)`.

### Multi-array intersection

```python
from functools import reduce
common = reduce(np.intersect1d, ([1,3,4,3], [3,1,2,1], [6,3,4,2]))
```

### Pitfalls

- All set ops *flatten* inputs except `np.unique` with explicit `axis`.
- `assume_unique=True` with non-unique data → silently incorrect indices.
- `np.in1d` was **REMOVED** in NumPy 2.4 (deprecated since 2.0). Use `np.isin`.

[docs: routines.set.html]

---

## Tolerance Semantics — The Asymmetric Formula

Core predicate (`allclose` / `isclose`):
$$
|a - b| \le \texttt{atol} + \texttt{rtol}\cdot|b|
$$

**`b` is the reference**; `allclose(a, b) ≠ allclose(b, a)` in general.

### Function comparison

| function | broadcasting | NaN | default `rtol` | default `atol` | `equal_nan` default | shape/dtype strict |
|---|---|---|---|---|---|---|
| `np.allclose(a,b,rtol=1e-5,atol=1e-8,equal_nan=False)` | yes | unequal unless flagged | 1e-5 | 1e-8 | False | no |
| `np.isclose(a,b,rtol=1e-5,atol=1e-8,equal_nan=False)` | yes | as above | 1e-5 | 1e-8 | False | no |
| `np.testing.assert_allclose(actual, desired, rtol=1e-7, atol=0, equal_nan=True, *, strict=False)` | **no** | NaN equal at same position **by default** | 1e-7 | **0** | **True** | optional |
| `np.testing.assert_array_equal(actual, desired, *, strict=False)` | scalar broadcast only | NaN equal at same position | exact | exact | – | optional |
| `np.array_equal(a1,a2,equal_nan=False)` | no | NaN equal only with `equal_nan=True` | exact | exact | – | – |
| `np.array_equiv(a1,a2)` | yes | exact | exact | exact | – | – |

### Critical asymmetries

- `assert_allclose` is **stricter** than `allclose`: tighter `rtol` (1e-7 vs 1e-5), `atol=0`, no broadcasting (only scalar-vs-array), NaN treated equal by default.
- Default `atol=1e-8` in `allclose` is **inappropriate** when reference values have magnitude ≪ 1: `allclose(1e-9, 2e-9)` is `True`. Set `atol=0` (or scaled per problem) when relative tolerance should govern small values.
- `array_equal` and `array_equiv` are **bit-exact** — meaningless for floating-point assertions on computed values.

### `strict=True` (NumPy 2.0 in `assert_allclose`, 1.24 in `assert_array_equal`)

Disables scalar broadcasting. Enforces matching `shape` and `dtype` — flags `float32`/`float64` mismatch even if numerically identical.

### NaN regimes

1. `array_equal(a, a)` where `a` has NaN → `False` unless `equal_nan=True`.
2. `allclose` / `isclose`: NaN ≠ NaN by default; `equal_nan=True` matches by position.
3. `assert_allclose` / `assert_array_equal`: NaN matched by position by default.

### ULP-based asserts (`numpy.testing`)

```python
np.testing.assert_array_almost_equal_nulp(x, y, nulp=1)    # diff in units of np.spacing
np.testing.assert_array_max_ulp(a, b, maxulp, dtype=None)  # bound on ULP gap
```

Use when problem-natural tolerance is "k ulp away from machine answer".

### Pitfalls

- `assert_array_equal` on floats with computed values almost always lies — even `np.sqrt(np.pi)**2` is 1 ULP off `np.pi`.
- `equal_nan` with complex in `array_equal`: real OR imag NaN suffices — surprising.
- `assert_allclose` with `equal_nan=True` (default) hides "should-not-be-NaN" regressions silently. Set `equal_nan=False` for kernels where NaN is a failure mode.
- Inf comparison: equal only if same sign at same position.

### Test support module

| function | use |
|---|---|
| `assert_allclose(actual, desired, rtol=1e-7, atol=0, equal_nan=True, *, strict=False)` | float comparison with rtol+atol |
| `assert_array_almost_equal_nulp(x, y, nulp=1)` | ULP-based |
| `assert_array_max_ulp(a, b, maxulp, dtype=None)` | max ULP gap |
| `assert_array_equal(actual, desired, *, strict=False)` | exact, NaN-position-aware |
| `assert_array_less(x, y)` | strict < element-wise |
| `assert_equal(actual, desired)` | dispatches on Python type (handles dicts, nested lists) |
| `assert_raises(exc, callable, *args, **kw)` | exception assertions |
| `assert_warns(cls, ...)` / `assert_no_warnings(...)` | warning assertions |
| `assert_no_gc_cycles(...)` | reference cycle regression |
| `clear_and_catch_warnings([record, modules])` | context manager isolating warning registry |
| `suppress_warnings([forwarding_rule, _warn])` | filter-aware context manager |

[docs: numpy.allclose, numpy.isclose, numpy.testing.assert_allclose, numpy.testing.assert_array_equal, routines.testing.html]

---

C-API: see `reference/c-api/array.html`. Key traps: `PyArray_NewFromDescr`/`SetBaseObject`/`FromAny` steal references; `PyArray_GETPTR*` has no bounds check.

---

## Topical Index — `routines.math` Surface

- **Trig**: `sin, cos, tan, arcsin/asin, arccos/acos, arctan/atan, arctan2/atan2, hypot, degrees, radians, deg2rad, rad2deg, unwrap`.
- **Hyperbolic**: `sinh, cosh, tanh, arcsinh/asinh, arccosh/acosh, arctanh/atanh`.
- **Round**: `round, around, rint, fix, floor, ceil, trunc`. `round` uses banker's rounding (half-to-even).
- **Sums/diffs**: `sum, prod, nansum, nanprod, cumsum, cumprod, nancumsum, nancumprod, cumulative_sum, cumulative_prod`, `diff, ediff1d, gradient, cross, trapezoid`.
- **Exp/log**: `exp, expm1, exp2, log, log10, log2, log1p, logaddexp, logaddexp2`. Use `expm1`/`log1p` near 0; `logaddexp` for log-sum-exp accumulation.
- **Special** (in numpy): `i0(x)` (Bessel $I_0$), `sinc(x)` (normalized). Anything else → `scipy.special`.
- **FP structure**: `signbit, copysign, frexp, ldexp, nextafter, spacing`.
- **Integer-rational**: `gcd, lcm` — element-wise.
- **Arithmetic**: `add, subtract, multiply, divide, true_divide, floor_divide, power, pow, float_power, mod, fmod, remainder, divmod, modf, reciprocal, positive, negative`. **`power` returns int if both inputs are int and result fits, else overflows silently** — use `float_power` to force float.
- **Complex**: `angle(z, deg=False), real, imag, conj/conjugate`.
- **Misc**: `convolve, clip, sqrt, cbrt, square, absolute/fabs, sign, heaviside, nan_to_num, real_if_close, interp`.

**Structural pitfalls**:
- `mod` follows Python (sign of divisor); `fmod` follows C (sign of dividend) — disagree on negative numbers.
- `np.angle` returns radians by default; `deg=True` returns degrees.
- `cumsum`/`cumulative_sum`/`trapezoid` preserve dtype by default; integer arrays accumulate in same int dtype and overflow silently.

[docs: routines.math.html]

---

MATLAB translation: `user/numpy-for-matlab-users.html`. Key traps: index base 0 vs 1, `*` is elementwise (use `@`), slicing returns views not copies, `&`/`|` are bitwise with higher precedence, reshape default is C order, and `np.matrix` is deprecated.

---

## Pointers Back to Source

Root: `https://numpy.org/doc/stable/`

- Array model: `reference/arrays.html`, `reference/arrays.ndarray.html`, `reference/arrays.dtypes.html`, `reference/arrays.scalars.html`
- Creation: `reference/routines.array-creation.html`, `user/basics.creation.html`
- Indexing & views: `user/basics.indexing.html`, `reference/routines.indexing.html`, `user/basics.copies.html`
- Broadcasting: `user/basics.broadcasting.html`
- Iteration: `reference/arrays.nditer.html`
- Reshape / axis: `reference/generated/numpy.reshape.html`, `numpy.transpose.html`, `numpy.moveaxis.html`, `numpy.broadcast_to.html`, `numpy.lib.stride_tricks.sliding_window_view.html`
- Ufuncs: `reference/ufuncs.html`, `reference/generated/numpy.ufunc.{reduce,accumulate,reduceat,outer,at}.html`
- einsum: `reference/generated/numpy.einsum.html`, `numpy.einsum_path.html`
- Contractions: `numpy.tensordot.html`, `numpy.matmul.html`, `numpy.dot.html`, `numpy.inner.html`, `numpy.outer.html`, `numpy.cross.html`, `numpy.kron.html`
- Reductions: `numpy.sum.html`, `numpy.cumsum.html`, `numpy.diff.html`, `numpy.gradient.html`, `numpy.trapezoid.html`, `numpy.mean.html`, `numpy.std.html`, `numpy.median.html`, `numpy.quantile.html`, `numpy.histogram.html`, `numpy.bincount.html`, `numpy.unique.html`
- linalg: `reference/routines.linalg.html` and per-function pages
- Random: `reference/random/index.html`, `random/generator.html`, `random/parallel.html`, `random/multithreading.html`, `random/bit_generators/{pcg64,pcg64dxsm,philox,sfc64,mt19937}.html`
- FFT: `reference/routines.fft.html`
- Polynomials: `reference/routines.polynomials.html`, `routines.polynomials.classes.html`
- Masked arrays: `reference/maskedarray.html`, `reference/routines.ma.html`
- Structured: `user/basics.rec.html`
- Datetime: `reference/arrays.datetime.html`
- Strings: `user/basics.strings.html`
- Memmap: `reference/generated/numpy.memmap.html`
- IO: `reference/routines.io.html`
- Dispatch: `user/basics.dispatch.html`, `user/basics.interoperability.html`
- Subclassing: `user/basics.subclassing.html`
- Gufuncs: `reference/c-api/generalized-ufuncs.html`
- Sorting: `numpy.sort.html`, `numpy.argsort.html`, `numpy.lexsort.html`, `numpy.partition.html`, `numpy.searchsorted.html`
- Set ops: `reference/routines.set.html`
- Tolerance: `numpy.allclose.html`, `numpy.testing.assert_allclose.html`, `routines.testing.html`
- Math: `reference/routines.math.html`
- C-API: `reference/c-api/array.html`
- MATLAB transition: `user/numpy-for-matlab-users.html`
