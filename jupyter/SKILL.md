---
name: jupyter
description: >-
  Use when creating, editing, running, converting, or validating Jupyter
  notebooks (.ipynb) for Jupyter, JupyterLab, VS Code, or Google Colab: writing
  a new notebook, inserting/replacing/reordering/deleting cells, setting kernel
  metadata, executing headlessly with nbclient/nbconvert/papermill, clearing
  outputs, converting with jupytext, or adding Colab #@param form fields.
  Doctrine: build notebooks with nbformat, never hand-escaped JSON; write
  nbformat 4.5 with unique top-level cell ids; validate, then prove it with a
  clean top-to-bottom run.
---
# Jupyter Notebook (.ipynb) Skill

Create, edit, run, and validate Jupyter notebooks programmatically: Jupyter/JupyterLab, VS Code, and Google Colab all read the same nbformat v4 JSON.

## When to Use

- Writing a new `.ipynb` (tutorial, analysis, Colab demo, reproducible figure notebook).
- Editing an existing notebook: inserting, replacing, reordering, or deleting cells; changing kernel metadata.
- Executing a notebook headlessly and capturing outputs or errors.
- Converting between notebooks and `.py`/`.md` (jupytext, nbconvert), clearing outputs, or making a notebook diff-friendly.
- Building Colab notebooks with form fields (`#@param`) and collapsible titled cells.

## Notebook Structure (nbformat 4.5)

```json
{
  "nbformat": 4,
  "nbformat_minor": 5,
  "metadata": {
    "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
    "language_info": {"name": "python"}
  },
  "cells": [
    {
      "cell_type": "markdown",
      "id": "intro",
      "metadata": {},
      "source": ["# Title\n", "\n", "Some text."]
    },
    {
      "cell_type": "code",
      "id": "imports",
      "metadata": {},
      "execution_count": null,
      "outputs": [],
      "source": ["import numpy as np\n", "print('Ready!')"]
    }
  ]
}
```

(Comments aren't allowed in JSON; the file above is literal.)

## Key Rules

### Cell IDs (nbformat ≥ 4.5)

- Each cell has a **top-level `id`** field (sibling of `cell_type`), not `metadata.id`. Required at `nbformat_minor >= 5`; nbformat warns `MissingIDFieldWarning` today and says it will become a hard error.
- IDs must be unique in the notebook, 1–64 chars of `[a-zA-Z0-9-_]`. Use descriptive ones: `install-deps`, `train_model`, `plot_results`.
- Colab historically stored its own `metadata.id`; that's Colab metadata, harmless, but not the nbformat cell id.
- Notebooks at `nbformat_minor < 5` must *not* have a top-level `id`; upgrade with `nbformat.validator.normalize` / `nbformat.v4.upgrade` or just write 4.5.

### Cell source

- `source` may be **a single string or a list of strings**; both are valid. On disk, Jupyter writes a list with one line per element, each ending in `\n` except the last. Lists diff better; strings are simpler in code.
- Code cells need `execution_count` (null when not run) and `outputs` (list). Markdown and raw cells have neither.

### Escaping

Don't hand-escape JSON. Build Python dicts (or `nbformat` nodes) and let `json.dump`/`nbformat.write` escape quotes, backslashes, and newlines. If you must write raw JSON, `"\n"` inside a string is a newline in the cell; `"\\n"` is a literal backslash-n in the code.

## Creating Notebooks (preferred: nbformat)

```python
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

nb = new_notebook(metadata={
    "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
    "language_info": {"name": "python"},
})
nb.cells = [
    new_markdown_cell("# My Notebook\n\nDescription here.", id="intro"),
    new_code_cell("import numpy as np\nprint('Ready!')", id="imports"),
]
nbformat.validate(nb)
nbformat.write(nb, "notebook.ipynb")   # writes source as line lists, indent=1
```

`new_*_cell` creates a random id if you don't pass one.

### Colab form fields

```python
"#@title Cell Title { display-mode: \"form\" }\n",
"param = \"default\"  #@param {type:\"string\"}\n",
"number = 10  #@param {type:\"integer\"}\n",
"flag = True  #@param {type:\"boolean\"}\n",
"choice = \"A\"  #@param [\"A\", \"B\", \"C\"]\n",
```

These are comments everywhere except Colab, so the notebook still runs in Jupyter.

### Collapsible sections (Colab)

Use `#@title` on code cells — they show as a titled, collapsible form. In Jupyter/JupyterLab, use markdown headings (cells collapse under headings).

## Editing Notebooks

### Safe edit pattern

```python
import nbformat

nb = nbformat.read("notebook.ipynb", as_version=4)   # upgrades older v4 minors

idx = {c.id: i for i, c in enumerate(nb.cells)}       # needs 4.5 ids
cell = nb.cells[idx["target_id"]]
cell.source = cell.source.replace("old", "new")       # source is a str in memory

nbformat.validate(nb)
nbformat.write(nb, "notebook.ipynb")
```

Plain `json` works too (`json.load` / `json.dump(nb, f, indent=1, ensure_ascii=False)` plus a trailing newline), but then `source` may be a list or a string, so normalize with `"".join(src) if isinstance(src, list) else src`.

### Insert, delete, move

```python
from nbformat.v4 import new_code_cell
nb.cells.insert(index, new_code_cell("# new code", id="new-cell"))
nb.cells = [c for c in nb.cells if c.id != "cell-to-delete"]
nb.cells.insert(j, nb.cells.pop(i))                   # move
```

### Clear outputs

```python
for c in nb.cells:
    if c.cell_type == "code":
        c.outputs, c.execution_count = [], None
```

Or `jupyter nbconvert --clear-output --inplace notebook.ipynb`. Strip before committing unless outputs are the point; `nbstripout --install` does it as a git filter.

## Running Notebooks

```python
import nbformat
from nbclient import NotebookClient

nb = nbformat.read("notebook.ipynb", as_version=4)
NotebookClient(nb, timeout=600, kernel_name="python3").execute()   # raises CellExecutionError on failure
nbformat.write(nb, "notebook.executed.ipynb")
```

- CLI equivalent: `jupyter nbconvert --to notebook --execute notebook.ipynb --output out.ipynb`.
- Parameterized runs: `papermill in.ipynb out.ipynb -p alpha 0.1` (tag a cell `parameters`).
- The kernel must exist: `python -m ipykernel install --user --name python3` inside the venv you want.
- Pass `allow_errors=True` to keep going and inspect `output_type == "error"` outputs.

## Converting

- `jupytext --to py:percent notebook.ipynb` → `# %%` script; `jupytext --to notebook script.py` back. Good for editing notebooks as text, then converting.
- `jupyter nbconvert --to html|markdown|script notebook.ipynb` for reports.

## Notebook Patterns

### Setup cell

```python
["#@title Setup\n",
 "%pip install -q package1 package2\n",
 "\n",
 "import package1\n",
 "import package2\n",
 "\n",
 "print('✓ Setup complete')"]
```

Prefer `%pip` over `!pip`: `%pip` installs into the running kernel's environment; `!pip` can hit a different Python.

### Config cell (Colab forms)

```python
["#@title Configuration { display-mode: \"form\" }\n",
 "\n",
 "MODEL_NAME = \"gpt2\"  #@param {type:\"string\"}\n",
 "BATCH_SIZE = 32  #@param {type:\"integer\"}\n",
 "USE_GPU = True  #@param {type:\"boolean\"}"]
```

### Progress display

```python
["from tqdm.auto import tqdm\n",
 "\n",
 "for i in tqdm(range(100)):\n",
 "    pass"]
```

`tqdm.auto` picks the notebook widget when available and falls back to text (e.g. under nbclient or in a terminal).

## Pitfalls

- **`metadata.id` instead of top-level `id`** — not an nbformat cell id; validation warns and tools that key on ids won't find it.
- **`nbformat_minor` too low for ids** — a top-level `id` in a 4.0–4.4 notebook fails validation. Write 4.5.
- **Duplicate ids** after copy-pasting cells — regenerate (`new_code_cell` without `id`, or `uuid4().hex[:8]`).
- **Out-of-order state** — a notebook that only works when run in a specific non-linear order. Verify with a clean top-to-bottom run.
- **Stale or huge outputs** committed to git (images as base64) — clear or strip.
- **Wrong kernel** — `kernelspec.name` must match an installed kernel on the machine that runs it.
- **Hardcoded absolute paths / secrets** in cells — use relative paths, env vars, or Colab `userdata`.

## Verification

- [ ] `python -c "import nbformat as n; n.validate(n.read('nb.ipynb', as_version=4))"` passes with no warnings.
- [ ] All cell ids are unique and top-level; `nbformat_minor` is 5.
- [ ] A clean run succeeds: `NotebookClient(...).execute()` or `jupyter nbconvert --execute`.
- [ ] Markdown cells have headings; imports and installs are in a setup cell at the top; config uses Colab form fields where the target is Colab.
- [ ] Clear output messages (✓ for success, ⚠️ for warnings); section dividers between major parts.
- [ ] Outputs cleared (or intentionally kept) before sharing.
