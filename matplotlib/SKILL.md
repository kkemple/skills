---
name: matplotlib
description: >-
  Use when making figures or plots in Python with Matplotlib 3.x:
  publication-quality line, scatter, image, contour, histogram, and error-bar
  plots; multi-panel layouts with shared axes, colorbars, insets, or subfigures;
  colormap and norm choices; mathtext annotations; style sheets; animations; and
  saving PDF/SVG/PNG at a set DPI for papers, slides, or the web. Doctrine: use
  the OO interface for any reusable code; keep normalization separate from
  colormap choice; imshow for rectilinear rasters and pcolormesh for curvilinear
  meshes; use constrained layout, set before draw; set savefig dpi explicitly
  for publication; look at the saved file before calling it done.
---
# Matplotlib as Scientific Figure Engine

Written against Matplotlib 3.11 (current as of Nov 2026). Code here avoids APIs removed in 3.9–3.11 (see Pitfalls).

## When to Use

- Publication-quality plots: line, scatter, image, contour, histogram, error bars.
- Multi-panel figures with shared axes, colorbars, insets, subfigures.
- Image display with colormap/norm control — pseudocolor, RGB/RGBA, log-normalized, diverging.
- Annotations: math expressions (mathtext / usetex), arrows, anchored labels.
- Saving to vector (PDF/SVG) or raster (PNG) for journals, slides, websites.
- Style-sheet-driven batch figure generation with consistent rcParams.
- Animations via `FuncAnimation` (inline in Jupyter or saved as video).

Do **not** load this skill for interactive data exploration where `pandas.plot()` or Altair/plotly are more natural, or for 3D rendering / volume visualization (use Mayavi / VTK).

---

## Doctrine — the six rules

1. **Always OO for reusable code.** `plt.plot()` / `plt.xlabel()` operate on a global "current Axes" — fine for REPL exploration, catastrophic in functions, libraries, or multi-axes layouts. Capture `fig, ax = plt.subplots(...)` and use `ax.method()`. Once you hold `ax`, never call `plt.xlabel` etc. — you don't know which Axes it targets.

2. **Separate normalization from colormap.** Data → `[0,1]` via a `Norm` (linear, log, symlog, power, centered, boundary) → colormap lookup. Default is `Normalize(vmin, vmax)`. Every colormap artist accepts `norm=`. Change the norm without changing the colormap, and vice versa. The common `vmin`/`vmax` shorthand is just a `Normalize` constructor.

3. **imshow for rectilinear rasters, pcolormesh for curvilinear meshes.** `imshow` is one raster image — fast, interpolatable, small in vector output. `pcolormesh` draws one quadrilateral per cell — slower, larger vector output, but any `(X, Y)` corner coordinates work. Regular grid with no edge rendering? `imshow`. Non-uniform or curvilinear grid, or cell edges needed? `pcolormesh`.

4. **Constrain layout before draw.** Pass `plt.subplots(layout='constrained')` at creation (or call `fig.set_layout_engine('constrained')` any time before the figure is drawn or saved). It handles colorbars, subfigures, spanning axes, and sup titles. `tight_layout()` is legacy — still works but doesn't converge reliably and doesn't handle colorbars properly. If `savefig(bbox_inches='tight')` is needed with an outside legend: freeze layout via `fig.set_layout_engine('none')` after the initial draw.

5. **Set savefig DPI explicitly.** Default `dpi='figure'` uses the figure's own DPI (default 100). For journals: `fig.savefig('out.pdf')` or `fig.savefig('out.png', dpi=300)`. PNG pixels = `figsize * dpi`. `bbox_inches='tight'` trims whitespace — critical before journal submission.

6. **RcParams over one-off tweaks.** Use `plt.style.use('seaborn-v0_8')`, `plt.style.use('petroff10')` (the accessible 10-colour cycle added in 3.10), or a custom `.mplstyle` file for consistent styling across figures. Use `mpl.rcParams['key'] = val` or `with mpl.rc_context({...}):` for localized overrides. Tweaking every `fontsize=12` individually is unmaintainable.

---

## The Object Model

```
Figure
├── SubFigure (nestable logical figures)
├── Axes (coordinate region — cardinality ≥ 1)
│   ├── Axis (.xaxis / .yaxis — the number line with scale, ticks, ticklabels)
│   ├── Spines (4 boundary lines)
│   ├── Data artists (Line2D, PathCollection, AxesImage, QuadMesh, ContourSet, ...)
│   ├── Text (.title, .set_xlabel, .set_ylabel, .text, .annotate)
│   └── Legend
├── Colorbar (figure-level, attached to a ScalarMappable)
└── Figure.text / suptitle
```

Everything visible is an `Artist`. An Artist is parent-locked — cannot be shared across Axes.

**Axes ≠ Axis.** `ax` is the coordinate region. `ax.xaxis` / `ax.yaxis` are the `Axis` objects. This is the single most common nomenclature error.

**Figure creation patterns** (OO entry points):

```python
fig, ax = plt.subplots(figsize=(6, 4), layout='constrained')
fig, axs = plt.subplots(2, 3, sharex=True, sharey=True, layout='constrained')

# ASCII-art grid (repeated label = spanning)
fig, axd = plt.subplot_mosaic([['left', 'right_top'],
                               ['left', 'right_bottom']], layout='constrained')

# GridSpec for fine control
gs = fig.add_gridspec(3, 3, width_ratios=[2, 1, 1], hspace=0.3)
ax = fig.add_subplot(gs[0, :])   # top row, all cols

# Subfigures for grouped subplots
subfigs = fig.subfigures(2, 1, height_ratios=[1, 2])
```

**`add_subplot` indexing is 1-based** — `fig.add_subplot(2, 2, 1)` is top-left, `(2, 2, 4)` is bottom-right. `subplots()` returns 0-based ndarray.

**Transform stack**: `ax.transData` (data → Axes), `ax.transAxes` (Axes fraction → Axes), `fig.transFigure` (Figure fraction → Figure). Used for annotations in mixed coordinates.

---

## Plotting Data

### plot / scatter

`ax.plot(x, y, 'o-', color='steelblue', markersize=5, linewidth=2)`. Format string: `'[marker][line][color]'`. Keyword args override format string. `scatter(x, y, s=size, c=color_or_values, cmap=..., norm=...)` — use when marker size or color varies per point. `s` is in points². `c` can be scalar (mapped via cmap/norm), RGB[A] 2D array, or color strings.

### imshow vs pcolormesh

| | imshow | pcolormesh |
|---|---|---|
| Nature | Raster (one image object) | Vector (one quad per cell) |
| Speed/file size | Fast, compact | Slow for large grids, large vector output |
| Coordinates | Only rectilinear via `extent` | Arbitrary `(X,Y)` quad corners |
| Interpolation | Rich (bilinear, bicubic, lanczos, etc.) | Gouraud only |
| Edges | None | `edgecolors` for cell boundaries |

Decision: regular rectilinear grid → `imshow`. Non-uniform, curvilinear, or need cell edges → `pcolormesh`.

**`imshow` extent**: `extent=[left, right, bottom, top]` maps image edges to data coordinates. Without it, pixel centers sit at integer coords — overlay with `plot` silently misaligns. `origin='lower'` puts [0,0] at bottom-left (correct for array/physical data); default `'upper'` puts it top-left.

**`pcolormesh` shading**: `'flat'` — X/Y one larger than C (corner coords). `'nearest'` / `'gouraud'` — X/Y same shape as C (center coords).

### contour / contourf

`ax.contour(X, Y, Z, levels=, colors=, cmap=)`. `X`, `Y` both 2D from `meshgrid` or 1D with matching lengths. `levels` int → auto-choose "nice" levels; array → exact values. `contourf` fill intervals are closed at top: region for `z1 < Z <= z2`. `extend='both'` colors out-of-range. Modifying colormap under/over after `contourf` requires `CS.changed()` unless a colorbar is assigned.

### hist

`ax.hist(x, bins='fd', density=True, alpha=0.7)`. For >1000 bins, avoid bar patches (one patch per bar → slow). Use `ax.stairs(*np.histogram(data))` or `histtype='step'`.

### errorbar

`ax.errorbar(x, y, yerr=err, fmt='o', capsize=4)`. `xerr`/`yerr`: scalar (symmetric), shape (N,) (symmetric per point), shape (2,N) (lower/upper). Naming trap: `lolims=True` means "value is lower limit" — draws upward caret. `fmt='none'` draws error bars without data markers.

### Data limits

`ax.relim()` recomputes data limits after modifying artist data. `ax.autoscale_view()` updates view limits. `ax.margins(0.05)` adds 5% padding. Some artists (imshow, pcolor, contour) set `use_sticky_edges=True` which block margins — set `ax.use_sticky_edges = False` first to override.

---

## Styling

### Colors and Colormaps

**Color specification**: RGB[A] tuple `[0,1]`, hex `'#0f0f0f'`, named `'steelblue'`, `'C0'`–`'C9'` (cycle index), `'tab:blue'`, `'xkcd:sky blue'`, `'none'`. Single-char codes (`'b'`, `'g'`, `'r'`, `'c'`, `'m'`, `'y'`, `'k'`, `'w'`).

**Colormap types**: perceptually uniform sequential (`viridis`, `plasma`, `inferno`, `magma`, `cividis`), sequential (Blues, Greens, ...), diverging (RdBu, PuOr, coolwarm, plus the dark-centred `berlin`, `managua`, and `vanimo` added in 3.10), cyclic (twilight), qualitative (tab10, Set1, Paired). **Avoid `jet` and `turbo` for scientific data** — non-monotonic lightness, red-green colorblind trap.

**Reversal**: `cmap.reversed()` or `'viridis_r'`. Access: `mpl.colormaps['viridis']` (or `plt.get_cmap('viridis')`). `matplotlib.cm.get_cmap` was removed in 3.9. Resample with `mpl.colormaps['viridis'].resampled(8)`.

**Normalization classes**: `Normalize` (linear), `LogNorm`, `SymLogNorm(linthresh=, linscale=)`, `PowerNorm(gamma=)`, `CenteredNorm(vcenter=0)`, `TwoSlopeNorm(vcenter=)`, `BoundaryNorm(boundaries, ncolors)` (returns int indices, not [0,1]), `FuncNorm((forward, inverse))`.

**Colorbars**: `fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, orientation='vertical', label='...')`. OO form (`fig.colorbar`) preferred over `plt.colorbar()` — the pyplot version targets "current Axes" which may be wrong.

### Text and Mathtext

`ax.set_xlabel()`, `ax.set_ylabel()`, `ax.set_title(loc='left')`, `ax.text(x, y, s)`, `ax.annotate(s, xy=, xytext=, arrowprops=dict(arrowstyle='->'))`. `fig.suptitle()`, `fig.supxlabel()`, `fig.supylabel()`.

**Mathtext**: Enclose in `r'$...$'`. Built-in engine (no LaTeX needed). Font sets: `'dejavusans'` (default), `'dejavuserif'`, `'cm'` (Computer Modern), `'stix'`. Set via `rcParams['mathtext.fontset']`. Commands: `\frac`, `\sqrt`, `\sum`, `\int`, `\alpha`–`\omega`, `\leq`, `\geq`, `\approx`, `\propto`, `\rightarrow`, `\partial`, `\nabla`, `\infty`, full Greek and symbol support.

**Coordinate systems** for text/annotations: `'data'` (default), `'axes fraction'`, `'figure fraction'`, `'offset points'`. Blended: `xycoords=('data', 'axes fraction')`.

### Legends

`ax.legend(loc='best', ncols=2, fontsize='small')`. `loc` strings: `'upper left'`, `'upper right'`, `'lower left'`, `'lower right'`, `'center left'`, `'center right'`, `'upper center'`, `'lower center'`, `'center'`, `'best'`. Outside placement: `loc='center left', bbox_to_anchor=(1.02, 0.5)` (in axes coords). With constrained layout, `fig.legend(loc='outside upper right')` (also `'outside lower center'` and similar) reserves space automatically, so no `bbox_inches='tight'` is needed. Artists with labels starting `_` are excluded from auto-detection.

### rcParams and Style Sheets

```python
plt.style.use('seaborn-v0_8')          # apply built-in style
plt.style.use(['dark_background', './custom.mplstyle'])  # compose; right overrides left
with plt.style.context('ggplot'):       # temporary
    fig, ax = plt.subplots()
with mpl.rc_context({'lines.linewidth': 2}):
    ax.plot(x, y)
mpl.rcParams['lines.linewidth'] = 2     # direct assignment
mpl.rc('lines', linewidth=2, color='r') # grouped
```

Custom `.mplstyle`: format `key: value`. Place in `~/.config/matplotlib/stylelib/`. Key rcParams groups: `lines.*`, `axes.*`, `xtick.*`/`ytick.*`, `font.*`, `figure.*`, `savefig.*`, `legend.*`, `image.*`.

---

## Layout and Axis Control

### Axis scales

`ax.set_xscale('linear'|'log'|'symlog'|'logit'|'asinh')`. Symlog kwargs: `ax.set_yscale('symlog', linthresh=100)`. Convenience: `ax.semilogy()`, `ax.loglog()`.

### Tick locators and formatters

```python
import matplotlib.ticker as ticker
ax.xaxis.set_major_locator(ticker.MultipleLocator(0.5))
ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(4))
ax.yaxis.set_major_formatter(ticker.ScalarFormatter(useMathText=True))
ax.yaxis.set_major_formatter('{x:.2f}')  # str → StrMethodFormatter
ax.yaxis.set_major_formatter(lambda x, pos: f'{x:.1e}')  # callable → FuncFormatter
```

Key locators: `AutoLocator`, `MaxNLocator(nbins=, integer=)`, `MultipleLocator(base=)`, `FixedLocator(locs)`, `LogLocator(base=, subs=)`. Key formatters: `ScalarFormatter`, `FuncFormatter`, `StrMethodFormatter`, `PercentFormatter(xmax=)`.

**Locators must not be shared** across multiple Axis — each needs its own instance.

### Spines

```python
ax.spines['top'].set_visible(False)
ax.spines[['top', 'right']].set_visible(False)
ax.spines['left'].set_position(('data', 0))  # at x=0
ax.spines['left'].set_position(('axes', 0.5))  # centered
ax.spines['bottom'].set_bounds(0, 10)  # restrict to x in [0, 10]
```

### Constrained layout (recommended)

```python
fig, ax = plt.subplots(layout='constrained')
fig.set_layout_engine('constrained')  # post-creation
```

Handles colorbars, subfigures, mosaic, spanning, suptitle. Padding: `fig.get_layout_engine().set(w_pad=4/72, h_pad=4/72, hspace=0.2, wspace=0.2)`. `layout='compressed'` for fixed-aspect image grids — removes excess whitespace. Freeze layout: `fig.canvas.draw(); fig.set_layout_engine('none')`.

---

## Output

### savefig

```python
fig.savefig('out.pdf', bbox_inches='tight', pad_inches=0.1)
fig.savefig('out.png', dpi=300, transparent=True)
```

Format from extension or `rcParams['savefig.format']` (default `'png'`). `dpi='figure'` uses figure DPI (default 100). `bbox_inches='tight'` trims whitespace. `figsize` is in inches, not pixels — output pixels = `figsize * dpi`.

### Backends

Interactive: `QtAgg`, `TkAgg`, `macosx`, `WebAgg`. Non-interactive: `Agg` (PNG), `PDF`, `SVG`, `PS`, `PGF`. Set via `MPLBACKEND` env var or `matplotlib.use('Agg')` before any figure creation. On a headless Linux machine, use `MPLBACKEND=Agg` and save files; `plt.show()` does nothing useful there. `plt.ion()` / `plt.ioff()` control interactive mode (auto-display vs. accumulate).

---

## Pitfalls

| Pitfall | Fix |
|---|---|
| Mixing pyplot and OO: `plt.xlabel()` targets "current Axes" — rarely the one you think | Once `ax` captured, use only `ax.set_xlabel()` |
| `imshow` without `extent` — pixel (0,0) at data coord (0,0), misaligns with overlay | Always set `extent=[x0, x1, y0, y1]` |
| `imshow` `origin='upper'` (default) puts [0,0] top-left — wrong for array/physical data | Set `origin='lower'` |
| `scatter` `c` as single RGB tuple — indistinguishable from colormap value | Use `color=` kwarg or 2D array |
| `contourf` colormap under/over modification silently stale without colorbar | Call `CS.changed()` or assign colorbar |
| `hist` with >1000 bins + bar style → one Patch per bar, extremely slow | Use `ax.stairs()` or `histtype='step'` |
| `errorbar` `lolims=True` draws upward caret ("value is lower limit, arrow shows true value is higher") | Naming trap — read carefully |
| `add_subplot` index is 1-based | `add_subplot(2, 2, 1)` is top-left; `subplots()` returns 0-based |
| `savefig` after `plt.show()` may produce blank output | Save before show, or don't call show |
| `np.matrix`, and occasionally exotic array-likes, misbehave as input. pandas Series and DatetimeIndex usually work, since pandas registers converters | Convert odd inputs with `np.asarray(...)` |
| Removed or renamed APIs: `matplotlib.cm.get_cmap` (removed in 3.9), `boxplot(labels=...)` (now `tick_labels=`, and `labels` raises in 3.11), `boxplot`/`violinplot(vert=False)` (deprecated in 3.11) | `mpl.colormaps[name]`, `tick_labels=`, `orientation='horizontal'` |
| `tight_layout()` turns off constrained layout | Don't mix; pick one |

---

## Decision Trees

### "I want to create a figure."

- Simple grid: `plt.subplots(nrows, ncols, layout='constrained')`
- Non-uniform grid: `plt.subplot_mosaic([[...], [...]], layout='constrained')`
- Fine control: `fig.add_gridspec()` + `fig.add_subplot(gs[...])`
- Grouped panels: `fig.subfigures()` with independent sub-grids

### "I want to display a 2D scalar field."

- Regular rectilinear grid, fast: `ax.imshow(Z, extent=[x0,x1,y0,y1], origin='lower', cmap=...)`
- Non-uniform or curvilinear grid: `ax.pcolormesh(X, Y, Z, shading='auto', cmap=...)`
- Line contours: `ax.contour(X, Y, Z, levels=)`
- Filled contours: `ax.contourf(X, Y, Z, levels=, extend='both')`

### "I want to pick a colormap."

- General scientific data: `viridis` (default), `plasma`, `inferno`, `magma`
- Diverging (meaningful midpoint): `RdBu_r`, `coolwarm`, `PuOr`
- Categorical: `tab10`, `Set1`, `Paired`
- Cyclic/phase: `twilight`, `twilight_shifted`
- Avoid: `jet`, `turbo`, `hsv`, `rainbow`

### "I want to control tick labels."

- Evenly spaced: `ax.xaxis.set_major_locator(ticker.MultipleLocator(base))`
- Integer only: `ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))`
- Exact: `ax.set_xticks([0, 0.5, 1], labels=['a', 'b', 'c'])`
- Format: `ax.xaxis.set_major_formatter('{x:.2f}')`

### "I want to save for publication."

- Vector: `fig.savefig('out.pdf', bbox_inches='tight')`
- Raster at 300 dpi: `fig.savefig('out.png', dpi=300, bbox_inches='tight')`
- Transparent background: `fig.savefig('out.png', transparent=True)`
- Exact size: set `figsize` in inches, save at desired `dpi`

---

## Verification Discipline

| Operation | Check |
|---|---|
| `imshow` with `extent` | Overlay known data points and verify alignment |
| `contour` levels | `np.all(np.diff(levels) > 0)` |
| Colormap + norm combo | Add colorbar and verify endpoints match `vmin`/`vmax` |
| Legend placement outside | `fig.savefig(bbox_inches='tight')` and inspect |
| `savefig` DPI | Check file dimensions: pixels = `figsize * dpi` |
| tick formatter output | Check worst-case labels: 0, negative, large, small, NaN |
| `constrained_layout` | Set a distinct `facecolor` on each Axes to see boundaries |
| Deprecated API use | Run once with `warnings.simplefilter('error', mpl.MatplotlibDeprecationWarning)` and fix whatever raises |
| Final output | Open the saved PNG/PDF and look at it (labels clipped? legend covering data? colorbar range right?). If your environment can open images, `Read` the PNG |

---

## Pointers Back to Source

Every section above maps to canonical doc URLs (root `https://matplotlib.org/stable/`):

- Quick start / OO vs pyplot: `/users/explain/quick_start.html`
- Figure API: `/api/figure_api.html`
- Axes API: `/api/axes_api.html`
- Artist hierarchy: `/users/explain/artists/index.html`
- Figure creation: `/users/explain/figure/index.html`
- Colors guide: `/users/explain/colors/index.html`
- Colormap reference: `/users/explain/colors/colormaps.html`
- Colormap norms: `/users/explain/colors/colormapnorms.html`
- Text guide: `/users/explain/text/index.html`
- Mathtext: `/users/explain/text/mathtext.html`
- Annotations: `/users/explain/text/annotations.html`
- Legend API: `/api/_as_gen/matplotlib.axes.Axes.legend.html`
- RcParams / customizing: `/users/explain/customizing.html`
- Axis scales: `/users/explain/axes/axes_scales.html`
- Ticker API: `/api/ticker_api.html`
- Tick guide: `/users/explain/axes/axes_ticks.html`
- Constrained layout: `/users/explain/axes/constrainedlayout_guide.html`
- Tight layout: `/users/explain/axes/tight_layout_guide.html`
- Backends: `/users/explain/figure/backends.html`
- savefig: `/api/_as_gen/matplotlib.pyplot.savefig.html`
- plot types: `/plot_types/index.html`
- Per-function: `/api/_as_gen/matplotlib.axes.Axes.{plot,scatter,imshow,pcolormesh,contour,contourf,hist,errorbar}.html`
