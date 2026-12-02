---
name: pandas
description: >-
  Use when cleaning, transforming, joining, reshaping, aggregating, or
  summarizing tabular data in Python with pandas 3.x: reading
  CSV/Parquet/Excel/SQL with explicit dtypes, loc/iloc selection, GroupBy
  split-apply-combine, merge/join/concat, pivot/melt/stack, missing data and
  nullable dtypes, string columns, and time-series resample/rolling/shift. Also
  when migrating pandas 2.x code to 3.x (Copy-on-Write, the default str dtype,
  microsecond datetimes, removed aliases and kwargs). Doctrine: align by label,
  not position; never chain-index for assignment, since under always-on CoW it
  never updates the original; specify dtypes at read time; prefer vectorized and
  built-in ops over apply; use nullable types for integer or boolean columns
  with missing data; assign results instead of inplace=True.
---
# pandas as Structured Data Engine

Written against pandas 3.1 (current as of Nov 2026). pandas 3.0 made Copy-on-Write the only mode, made `str` the default string dtype, and changed datetime inference to microseconds, so 2.x habits break in places flagged below.

## When to Use

- Tabular data I/O from CSV, Parquet, Excel, SQL — cleaning, type coercion, missing-value handling.
- Grouped aggregations (split-apply-combine): per-category sums, means, quantiles; group-level broadcasting via transform.
- Time series: rolling windows, resampling, shifting, differencing with datetime-indexed DataFrames.
- Reshaping: long ↔ wide via pivot/melt/stack/unstack for analysis and plotting.
- Merging and joining multiple tables by keys.
- Statistical summaries, value counts, discretization, categorical encoding.
- ETL pipelines that chain `.assign()`, `.pipe()`, `.query()`, `.groupby().agg()`.

Do **not** load this skill for numerical linear algebra (NumPy), scientific computing (SciPy), or plotting (matplotlib). Pandas is a data-manipulation layer, not a numerics engine.

---

## Doctrine — the six rules

1. **Align by label, not position.** Every arithmetic, merge, and assignment operation aligns on the Index. `df['A'] + df['B']` pairs rows by label, not row number. This is pandas' defining structural primitive — write computations without explicit data alignment.

2. **Never chain-index for assignment.** `df[mask]['col'] = val` is chained assignment. In pandas ≥3.0 Copy-on-Write is always on (it can't be disabled), so this writes to a temporary copy and the original is unchanged; pandas emits a `ChainedAssignmentError` warning, which is easy to miss in logs. Always use single `.loc` or `.iloc`: `df.loc[mask, 'col'] = val`.

3. **Specify dtypes at read time.** `pd.read_csv('data.csv', dtype={'id': 'Int64', 'group': 'category'})` avoids mixed-type inference, silent int→float coercion on NA, and object-dtype fallback. Parse dates explicitly with `parse_dates=` and `date_format=`.

4. **Prefer vectorized ops over `.apply()`.** Built-in GroupBy methods (sum, mean, std, transform) are 10–100× faster than UDF `apply`. Chain built-in operations before reaching for `apply`. For element-wise, `.map()` is faster than `.apply()`.

5. **Use nullable dtypes for integer/boolean columns with missing data.** `pd.Series([1, 2, None])` silently becomes `float64`. `pd.Series([1, 2, None], dtype='Int64')` preserves integer with `pd.NA`. Same for `boolean` vs `bool`. Convert post-read with `df.convert_dtypes()`.

6. **`inplace=True` is mostly dead.** pandas 3.1 deprecates it (PDEP-8) on methods that build a new object anyway: `rename`, `drop`, `dropna`, `drop_duplicates`, `set_index`, `reset_index`, `sort_values`, `sort_index`, `query`, `eval`, and others. Assign the result: `df = df.dropna()`. It stays, without a warning, on methods that can truly modify the data in place: `fillna`, `ffill`/`bfill`, `replace`, `where`, `mask`, `clip`, `interpolate`, and `update`.

---

## The Index and Data Structures

### Series, DataFrame, Index

```python
s = pd.Series([1, 2, 3], index=['a', 'b', 'c'], name='x', dtype='Int64')
df = pd.DataFrame({'A': [1, 2], 'B': [3, 4]}, index=['x', 'y'], columns=['A', 'B'])
```

The **Index** is the axis-label container — immutable, array-like, set-like. It can be non-unique (allowed but operations may raise). Label alignment: `s['a':'c'] + s['b':'d']` aligns on the union `['a','b','c','d']`, with NaN for non-overlapping labels.

**Key properties**: `df.shape`, `df.columns`, `df.index`, `df.dtypes`, `df.empty`, `df.T`.

**Data access**: `.array` (always `ExtensionArray`, no copy) > `.to_numpy()` (always `ndarray`, may copy). Avoid `.values` — ambiguous return type.

**Column access**: `df['A']` (Series), `df[['A', 'B']]` (DataFrame subframe). Attribute access `df.A` only if column name is a valid Python identifier.

**Chaining**: `df.assign(C=lambda x: x.A + x.B)` returns a copy with new column. pandas 3 also has column expressions: `df.assign(C=pd.col('A') + pd.col('B'))` and `df.loc[pd.col('A') > 0]`, which avoid the lambda. `.pipe(func, *args)` passes the DataFrame through a function.

**Inspection**: `.info()`, `.describe()`, `.head(n)`, `.tail(n)`.

### Dtypes

| Dtype | Sentinel | Notes |
|---|---|---|
| `float64` | `NaN` | Default for missing numerics |
| `int64` | None — **coerces to float64 on NA** | Use `Int64` (capital I) for nullable |
| `bool` | None — **coerces to object on NA** | Use `boolean` for nullable |
| `object` | `NaN`/`None` | Mixed types, slow — last resort |
| `category` | `NaN` | Memory-efficient for low-cardinality strings |
| `str` (default in 3.0) | `NaN` | `StringDtype(na_value=np.nan)`, Arrow-backed when pyarrow is installed. Text columns are no longer `object` |
| `string` / `StringDtype()` | `pd.NA` | Opt-in nullable string with `pd.NA` semantics |
| `datetime64[us]` (default) | `NaT` | pandas 3 infers `us` when parsing strings and `date_range`, not `ns`. Other units (`s`/`ms`/`ns`) are available |
| `Int64`/`Float64`/`boolean` | `pd.NA` | Nullable extension types |

`df.convert_dtypes()` converts to best nullable types. `df.astype({'col': 'Int64'})` for explicit casting.

**pandas 3 string default**: `pd.Series(['a', None]).dtype` is `str`, not `object`. Code that checks `dtype == object` to find text columns silently misses them, so use `pd.api.types.is_string_dtype`. Missing values are `NaN` and comparisons with them return `False`.

**Critical pitfall**: `pd.Series([1, 2, None])` → `float64`. `pd.Series([True, False, None])` → `object`. Always use nullable dtypes for columns that may contain missing values while needing to preserve integer/boolean type.

---

## IO

### read_csv — key kwargs

```python
pd.read_csv('file.csv',
    dtype={'id': 'Int64', 'group': 'category'},  # specify to avoid inference
    parse_dates=['date'],                          # column names or indices
    date_format='%Y-%m-%d',                       # explicit format (faster)
    index_col='date',                              # set index from column
    usecols=['col1', 'col2'],                      # subset (much faster)
    nrows=10000,                                   # sample large files
    dtype_backend='numpy_nullable',                # nullable types throughout
    engine='c',                                    # default, fastest
    low_memory=False,                              # avoid mixed-type inference
    na_values=['NA', 'NULL'],                      # custom NA strings
    chunksize=100000,                              # iterate in chunks
)
```

**Performance**: `engine='pyarrow'` is usually fastest on large files (multithreaded), but it doesn't support `chunksize`, `nrows`, `low_memory`, or some other options. `'c'` (the default) is full-featured, and `'python'` is the slow fallback. `usecols` dramatically reduces memory. `parse_dates` with explicit `date_format` is ~20× faster than inference. `low_memory=True` (default) infers dtypes per chunk — can produce mixed types silently; set `False` or specify `dtype`.

**Other formats**: `pd.read_parquet()` (preferred binary), `pd.read_excel()`, `pd.read_feather()`. Binary formats preserve dtypes — CSV does not.

**Chunked reading**: `for chunk in pd.read_csv('large.csv', chunksize=100000): process(chunk)`.

---

## Indexing

### loc vs iloc

| | `.loc` | `.iloc` |
|---|---|---|
| Basis | **Label** | **Position** (0-based) |
| Slice | `'a':'c'` **inclusive** endpoint | `0:3` **exclusive** endpoint |
| Assignment | Aligns by label before writing | Positional, no alignment |
| Missing key | `KeyError` | `IndexError` (single); graceful (slice) |

```python
df.loc['a':'c', ['A', 'B']]       # rows 'a' through 'c' (inclusive), columns A,B
df.iloc[0:3, [0, 1]]              # rows 0,1,2, columns 0,1
df.loc[df['A'] > 0, 'B'] = 0      # single-step assignment — always correct
```

### Boolean indexing and query

```python
df[(df['A'] > 0) & (df['B'] < 5)]           # must parenthesize each condition — & binds before >
df.query('A > 0 & B < 5')                    # cleaner for complex filters
df.where(df > 0, other=-1)                   # keep where True, replace where False
df.mask(df < 0, other=0)                     # inverse of where
```

`.query()` uses `numexpr` for performance on large frames. Variable names inside the string are column names.

### Scalar access: `.at` / `.iat`

```python
df.at['row_label', 'col_name']     # fastest label-based scalar
df.iat[row_pos, col_pos]           # fastest positional scalar
```

### Copy-on-Write (pandas ≥3.0)

**Chained assignment NEVER works with CoW.** It writes to a temporary copy, and you only get a `ChainedAssignmentError` warning:

```python
# WRONG — does nothing to df (warns ChainedAssignmentError):
df[df['A'] > 0]['B'] = 0

# CORRECT:
df.loc[df['A'] > 0, 'B'] = 0
```

**Every derived object behaves as a copy.** `sub = df[df.A > 0]; sub['B'] = 0` never touches `df`, and `SettingWithCopyWarning` is gone. Defensive `.copy()` calls are no longer needed for correctness. CoW copies lazily, on first write.

**`.loc` assignment aligns by label.** Column swap requires `.to_numpy()` to bypass alignment:
```python
df.loc[:, ['B', 'A']] = df[['A', 'B']]           # NO-OP — names aligned
df.loc[:, ['B', 'A']] = df[['A', 'B']].to_numpy()  # correct swap
```

---

## GroupBy — Split-Apply-Combine

```python
grouped = df.groupby('category')           # str, list, dict, Grouper, level=
grouped['value'].sum()                     # single aggregation
grouped[['A', 'B']].agg(['sum', 'mean'])   # multiple aggregations
grouped.agg(min_height=('height', 'min'),  # named aggregation
            max_height=('height', 'max'))
```

### Three operations

| Method | Returns | Use case |
|---|---|---|
| `.agg(func)` / `.aggregate()` | Scalar per group per column | Summary statistics |
| `.transform(func)` | Same index as original | Group-normalize, group-fill, broadcast group stats |
| `.filter(func)` | Subset of original rows | Drop groups that don't meet a criterion |

`as_index=False` puts group keys as columns instead of the index. `sort=False` preserves group order. In pandas 3, `observed=True` is the default for categorical keys, so unobserved categories no longer appear. Pass `observed=False` to get them. `groupby(...).apply(f)` no longer passes the grouping columns to `f`, and `include_groups=True` raises. Select them explicitly if you need them.

**Built-in > UDF**. Chain built-in methods before reaching for `apply` with a UDF — 10–100× faster. Named aggregation with `.agg(name=(col, func))` is both fast and readable.

**Key aggregation methods**: `sum`, `mean`, `median`, `std`, `var`, `min`, `max`, `first`, `last`, `count` (non-NA), `size` (includes NA), `nunique`, `quantile(q)`.

---

## Combining Data

### merge

```python
pd.merge(left, right, how='inner', on='key',
         suffixes=('_x', '_y'), indicator=True, validate='one_to_one')
```

`how`: `'inner'`, `'left'`, `'right'`, `'outer'`, `'cross'`.

`validate='one_to_one'` raises if either side has duplicate keys. `'one_to_many'` / `'many_to_one'` / `'many_to_many'`. Many-to-many produces Cartesian product of matching rows — validate before merging.

`indicator=True` adds `_merge` column (`'left_only'`, `'right_only'`, `'both'`).

### concat

```python
pd.concat([df1, df2], axis=0, join='outer', keys=['a', 'b'], ignore_index=False)
```

`axis=0` stacks rows, `axis=1` stacks columns. `join='inner'` keeps only shared axis labels.

**Never concat in a loop** — each call copies all data (quadratic). Collect in a list: `pd.concat([process(f) for f in files])`.

### join

```python
df1.join(df2, how='left', suffixes=('_l', '_r'))   # lsuffix=/rsuffix= deprecated in 3.1
```

Index-on-index by default. With `on=`, joins left column to right index. Convenience wrapper around `merge`.

---

## Reshaping

### pivot / pivot_table

```python
# pivot: long→wide, no aggregation — fails on duplicates
df.pivot(index='date', columns='variable', values='value')

# pivot_table: long→wide WITH aggregation — handles duplicates
df.pivot_table(values='D', index=['A', 'B'], columns='C',
               aggfunc='mean', fill_value=0, margins=True)
```

`pivot_table` defaults to `aggfunc='mean'`. Use `aggfunc='count'` for frequencies or `crosstab()` for factor cross-tabulations.

### melt

```python
# wide→long (unpivot)
df.melt(id_vars=['name', 'date'], value_vars=['temp', 'pressure'],
        var_name='variable', value_name='value')
```

### stack / unstack

```python
df.stack()        # column level → row index (compress)
df.unstack()      # row index level → columns (expand, default last level)
df.unstack(fill_value=0)  # fill NaN from incomplete subgroups
```

Round-trip sorts: `df.unstack().stack() == df.sort_index()`.

### crosstab

```python
pd.crosstab(df['A'], df['B'], values=df['C'], aggfunc='sum',
            normalize='columns', margins=True)
```

Frequency table with optional aggregation and normalization.

---

## Missing Data

### Detection and handling

```python
df.isna() / df.notna()                         # works on all sentinel types
df.dropna(axis=0, how='any', subset=['col'])   # drop rows/cols with NA
df.fillna(0)                                    # scalar fill
df.ffill(limit=1)                               # preferred: forward fill
df.bfill()                                       # backward fill
df.interpolate(method='linear', limit=1, limit_area='inside')
```

### Sentinel types

- `np.nan` — for `float64`, `object`. **`np.nan == np.nan` is `False`** — never use `==` to test.
- `pd.NA` — for nullable types (`Int64`, `boolean`, `string`). Follows Kleene 3-valued logic.
- `pd.NaT` — for datetime/timedelta/Period. Also `NaT == NaT` → `False`.

### The int→float coercion trap

Inserting NaN into `int64` silently upcasts to `float64`. Reindexing, merging, or assignment all trigger this. Use `Int64` (nullable integer) to preserve integer type with missing values.

---

## Time Series

```python
# Creation
dates = pd.date_range('2020-01-01', periods=100, freq='D')
ts = pd.Series(data, index=pd.to_datetime(df['date'], format='%Y-%m-%d'))

# Resampling
ts.resample('ME').mean()                         # month-end ('M' raises in 3.x)
ts.resample('2h', label='right', closed='right').sum()  # label/closed control bins

# Rolling windows
ts.rolling(window=7).mean()                      # simple moving average
ts.rolling(window=30, min_periods=10).std()      # with minimum observations

# Shifting
ts.shift(1)           # shift data, index stays
ts.shift(1, freq='D')  # shift index, data stays — realign

# Differences
ts.diff()             # first discrete difference
ts.pct_change()        # fractional change
```

Partial string indexing via `.loc`: `df.loc['2020']` (entire year), `df.loc['2020-01':'2020-03']` (inclusive endpoint). Slicing matches any partial; exact match requires full precision.

**Offset aliases (3.x)**: `'ME'`/`'MS'` month end/start, `'QE'`, `'YE'`, `'h'`, `'min'`, `'s'`, `'ms'`. The old `'M'`, `'Q'`, `'Y'`, `'H'`, `'T'`, `'S'` spellings raise `ValueError`.

**Pitfalls**: `Timestamp` range at ns resolution is 1677–2262 CE. pandas 3 defaults to `us`, so dates outside that range now work. Float epoch conversion loses precision — use int64. `dayfirst=True` is not strict — falls back silently.

---

## String Operations

```python
s.str.lower() / .upper() / .strip()
s.str.contains(r'pattern', na=False)    # regex search
s.str.match(r'pattern')                 # re.match (anchored at start)
s.str.fullmatch(r'pattern')             # re.fullmatch
s.str.replace(r'pat', 'repl', regex=True)
s.str.extract(r'(group1)(group2)')      # → DataFrame, one column per group
s.str.split('_', expand=True)           # → DataFrame
s.str.len() / .str[0] / .str.cat(sep=',')
```

**`'str'` vs `'string'` dtype**: `'str'` is the pandas 3 default and uses `np.nan` for NA (len→float64, comparisons→False). `'string'` uses `pd.NA` (len→Int64, comparisons→NA). Prefer `'string'` for clean nullable semantics, and use `dtype_backend='numpy_nullable'` at read time to get it everywhere.

Performance: if few unique values, convert to `category` first — string ops run on categories, not the full column.

---

## Gotchas / Pitfalls

| Pitfall | Fix |
|---|---|
| `if df:` or `if series:` → ValueError | Use `.empty`, `.any()`, `.all()`, or `.item()` for a single element (`.bool()` was removed in 3.0) |
| `'x' in series` tests index, not values | Use `series.isin(['x']).any()` |
| `pd.Series([1,2,None])` → float64 | Use `dtype='Int64'` |
| `pd.Series([True,False,None])` → object | Use `dtype='boolean'` |
| Chained assignment `df[mask]['col'] = val` | `df.loc[mask, 'col'] = val` |
| `np.nan == np.nan` → False | `pd.isna()` only |
| `.loc` column swap is a no-op (label alignment) | Use `.to_numpy()` to bypass alignment |
| `pd.concat()` in a loop → quadratic copies | Collect in list, concat once |
| `.describe()` on mixed-type returns only numeric | Pass `include='all'` |
| `pd.read_csv()` with `low_memory=True` → mixed types | `low_memory=False` or specify `dtype` |
| `apply` with UDF → 10–100× slower than built-in | Chain built-in GroupBy methods |
| Mutating inside GroupBy UDF | Copy the chunk inside the UDF |
| `var()` normalization: pandas = N−1, NumPy = N | Know which you need |
| `inplace=True` deprecated on most methods (3.1) | Assign result: `df = df.dropna()` |
| `fillna(method='ffill')` → TypeError in 3.x | `df.ffill()` / `df.bfill()` |
| Text-column detection via `dtype == object` misses pandas 3 `str` columns | `pd.api.types.is_string_dtype(s)` |
| Freq alias `'M'`, `'H'`, `'T'` → ValueError | `'ME'`, `'h'`, `'min'` |
| `rename()` returns new object by default | `df = df.rename(columns={...})` |

---

## Decision Trees

### "I want to load data from a file."

- CSV with known schema: `pd.read_csv(..., dtype=, parse_dates=, usecols=)`
- CSV with unknown schema but nullable types wanted: `pd.read_csv(..., dtype_backend='numpy_nullable')`
- Binary format preserving types: `pd.read_parquet()` / `pd.read_feather()`
- Excel: `pd.read_excel()`
- Large CSV: `pd.read_csv(..., chunksize=100000)`

### "I want to filter rows."

- Simple condition: `df[df['A'] > 0]`
- Multiple conditions: `df[(df['A'] > 0) & (df['B'] < 5)]`
- Complex filter: `df.query('A > 0 & B < 5')`
- Replace where condition fails: `df.where(df > 0, other=-1)`

### "I want to compute per-group statistics."

- Single aggregation: `df.groupby('cat')['val'].sum()`
- Multiple aggregations: `df.groupby('cat')[['A','B']].agg(['sum','mean'])`
- Named output columns: `.agg(min_height=('height','min'), max_height=('height','max'))`
- Broadcast group mean: `df.groupby('cat')['val'].transform('mean')`
- Drop small groups: `df.groupby('cat').filter(lambda x: len(x) > 10)`

### "I want to combine two tables."

- SQL-style join on keys: `pd.merge(left, right, on='key', how='left', validate='one_to_one')`
- Stack rows: `pd.concat([df1, df2], ignore_index=True)`
- Index-on-index: `df1.join(df2, how='left')`
- Fill NaN from another table: `df1.combine_first(df2)`

### "I want to reshape."

- Long → wide (no duplicates): `df.pivot(index=, columns=, values=)`
- Long → wide (with aggregation): `df.pivot_table(index=, columns=, values=, aggfunc=)`
- Wide → long: `df.melt(id_vars=, value_vars=)`
- Compress columns into index: `df.stack()`
- Expand index into columns: `df.unstack(level=)`

### "I want to handle time series."

- Create datetime index: `pd.to_datetime(df['date'], format='%Y-%m-%d')`
- Resample to lower frequency: `df.resample('ME').mean()`
- Rolling window: `df.rolling(window=7).mean()`
- Lags: `df.shift(1)`

---

## Verification Discipline

| Operation | Check |
|---|---|
| `read_csv` dtype inference | `df.dtypes` — no unexpected `object` columns |
| Merge cardinality | `df1['key'].value_counts().max()` — ≤1 for one_to_one |
| Concat index | `result.index.is_unique` after concat |
| GroupBy agg | Compare `.agg('sum').sum()` with `df['col'].sum()` for non-overlapping groups |
| FillNA | `result.isna().sum()` — verify only intended NaN remain |
| pivot_table margins | `result.loc['All']` sums to column and row totals |
| Chained assignment risk | Grep for `][` on assignment lines; replace with `.loc` |
| Deprecations and silent no-ops | At the top of a test run: `for w in (pd.errors.Pandas4Warning, pd.errors.ChainedAssignmentError, FutureWarning): warnings.simplefilter('error', w)`, then fix whatever raises |
| Text-column detection | `df.select_dtypes(include=['str', 'string'])` or `is_string_dtype`, not `dtype == object` |
| String NA semantics | `.str.len()` dtype — `float64` signals `'str'` dtype (np.nan NA); `Int64` signals `'string'` dtype (pd.NA) |

---

## Pointers Back to Source

Every section above maps to canonical doc URLs (root `https://pandas.pydata.org/docs/`):

- Data structures intro: `/user_guide/dsintro.html`
- Basics (dtypes, attributes, ops): `/user_guide/basics.html`
- IO: `/user_guide/io.html`
- Indexing: `/user_guide/indexing.html`
- GroupBy: `/user_guide/groupby.html`
- Merge/join/concat: `/user_guide/merging.html`
- Reshaping: `/user_guide/reshaping.html`
- Missing data: `/user_guide/missing_data.html`
- Time series: `/user_guide/timeseries.html`
- Text/string: `/user_guide/text.html`
- Gotchas: `/user_guide/gotchas.html`
- Categorical data: `/user_guide/categorical.html`
- Copy-on-Write: `/user_guide/copy_on_write.html`
