---
name: citation-math-verifier
description: >-
  Use when verifying a LaTeX journal paper's mathematical derivations, equation
  consistency, citations, bibliography keys, or cross-references, including
  "math verify", "citation sweep", and pre-submission checks; covers the
  latexmk, chktex, BibTeX/biber, and SymPy tooling and a source-graph inventory
  script. Doctrine: compilation proves parseability, not correctness; a present
  key proves availability, not support; every correction carries evidence and
  touches the smallest span that restores correctness.
---
# Citation Math Verifier

Verify journal-paper LaTeX at two coupled layers: mathematical validity and reference integrity. The workflow treats compilation as structural evidence, symbolic or conceptual derivation as mathematical evidence, and source support as citation evidence.

## When to Use

Use this skill when the user asks for any of the following work on a LaTeX paper:

- mathematical derivation verification, equation checking, sign/index/symmetry review, or notation consistency;
- citation sweeps, bibliography-key validation, reference validation, or cross-reference validation;
- requests phrased as a "math verify" or a "citation sweep";
- pre-submission journal checks where equations, citations, and labels must agree with the manuscript.

## Tooling

The checks below were run against a toy manuscript with an `\input` subfile, a duplicate label, a dangling `\eqref`, a missing citation key, a duplicate `.bib` entry, and an uncited entry, under both BibTeX/natbib and biblatex/biber. Each defect surfaced as described.

### Installation

```bash
# Debian/Ubuntu (TeX Live). latexmk, chktex, bibtex, and biber are separate packages.
sudo apt-get install -y latexmk chktex biber texlive-latex-base texlive-latex-recommended \
  texlive-latex-extra texlive-science texlive-bibtex-extra texlive-fonts-recommended lmodern
# macOS: MacTeX (brew install --cask mactex-no-gui) includes all four tools.
pip install sympy            # or: uv pip install sympy
which latexmk chktex bibtex biber && python -c "import sympy; print(sympy.__version__)"
```

### Build and Log Evidence

```bash
latexmk -pdf -interaction=nonstopmode -f main.tex        # -f continues past BibTeX/LaTeX errors so every warning is reported
latexmk -C main.tex && latexmk -pdf -interaction=nonstopmode -f main.tex   # clean rebuild (removes stale .aux/.bbl/.bcf)
max_print_line=1000 latexmk -g -pdf -interaction=nonstopmode -f main.tex   # unwrapped log lines, for complete keys and line numbers

grep -E "Warning: (Citation|Reference) .* undefined|multiply defined|There were (undefined|multiply)" main.log | sort -u
grep -E "^!|Emergency stop|File .* not found" main.log                     # fatal errors and missing files
grep -F "Overfull \hbox" main.log                                          # check the ones inside display math
grep -E "Warning--|Repeated entry|didn't find" main.blg                    # BibTeX
grep -E "WARN|ERROR" main.blg                                               # biber (duplicate keys, missing entries)
chktex -q main.tex sec/*.tex                                                # lint: spacing, ~ before \ref, math delimiters
```

With `-halt-on-error` (or without `-f`), a BibTeX error such as a repeated entry stops latexmk before the second LaTeX pass, and the log then reports every reference as undefined. Use `-f` for diagnosis, and treat the latexmk exit code as a separate signal.

### Inventory Script

`texinventory.py` follows `\input`, `\include`, and `\subfile`, ignores `%` comments, and reports duplicate labels, unresolved references, unreferenced labels, duplicate bibliography keys, missing citation keys, and uncited entries. Save it to a scratch path and run `python3 texinventory.py main.tex` (pass extra `.bib` files as further arguments if the bibliography is assembled by a build script).

```python
#!/usr/bin/env python3
"""Inventory labels, references, citations, and bibliography keys across a LaTeX source graph.
Usage: python texinventory.py main.tex [more.bib ...]"""
import re, sys
from collections import Counter
from pathlib import Path

def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)

def source_graph(main):
    seen, order, stack = set(), [], [Path(main)]
    while stack:
        p = stack.pop()
        if p.suffix != ".tex":
            p = p.with_suffix(".tex")
        if p in seen or not p.exists():
            if not p.exists():
                print(f"MISSING INCLUDE  {p}")
            continue
        seen.add(p); order.append(p)
        text = strip_comments(p.read_text(errors="replace"))
        for inc in re.findall(r"\\(?:input|include|subfile)\{([^}]+)\}", text):
            stack.append((Path(main).parent / inc.strip()))
    return order

def keys(arg):
    return [k.strip() for k in arg.split(",") if k.strip()]

main = sys.argv[1]
files = source_graph(main)
labels, refs, cites, bibfiles = Counter(), Counter(), Counter(), list(sys.argv[2:])
for f in files:
    t = strip_comments(f.read_text(errors="replace"))
    labels.update(re.findall(r"\\label\{([^}]+)\}", t))
    for arg in re.findall(r"\\(?:ref|eqref|pageref|autoref|nameref|cref|Cref|crefrange|Crefrange)\*?\{([^}]+)\}", t):
        refs.update(keys(arg))
    for arg in re.findall(r"\\(?:[a-zA-Z]*cite[a-zA-Z]*|nocite)\*?(?:\[[^\]]*\]){0,2}\{([^}]+)\}", t):
        cites.update(k for k in keys(arg) if k != "*")
    for b in re.findall(r"\\(?:bibliography|addbibresource)(?:\[[^\]]*\])?\{([^}]+)\}", t):
        bibfiles += [x if x.endswith(".bib") else x + ".bib" for x in keys(b)]

bibkeys = Counter()
for b in dict.fromkeys(bibfiles):
    p = Path(main).parent / b
    if not p.exists():
        print(f"MISSING BIB      {b}"); continue
    bibkeys.update(k.strip() for k in re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", p.read_text(errors="replace"))
                   if not k.lower().startswith(("comment", "string", "preamble")))

print(f"files: {[str(f) for f in files]}")
for k, n in sorted(labels.items()):
    if n > 1: print(f"DUPLICATE LABEL  {k} x{n}")
for k in sorted(refs):
    if k not in labels: print(f"UNRESOLVED REF   {k}")
for k in sorted(labels):
    if k not in refs: print(f"UNREFERENCED     {k}")
for k, n in sorted(bibkeys.items()):
    if n > 1: print(f"DUPLICATE BIBKEY {k} x{n}")
for k in sorted(cites):
    if k not in bibkeys: print(f"MISSING CITEKEY  {k}")
for k in sorted(bibkeys):
    if k not in cites: print(f"UNCITED ENTRY    {k}")
```

The script is a regex inventory, not a TeX parser. Labels generated by macros, keys built with `\csname`, and `\cref` ranges written as `\crefrange{a}{b}` (the second key) are outside its reach, so confirm its findings against the log. `UNREFERENCED` labels are informational, not errors.

### Symbolic Checks

Write one small script per mechanizable claim, transcribing the manuscript's equations as written, and keep it with the final report.

```python
import sympy as sp

x, k, T, W = sp.symbols("x k_B T W", positive=True)

# Identity claimed in the text: d/dx sin^2 x = sin 2x
assert sp.simplify(sp.diff(sp.sin(x) ** 2, x) - sp.sin(2 * x)) == 0

# Limiting case: (1 - cos x)/x^2 -> 1/2 as x -> 0
assert sp.limit((1 - sp.cos(x)) / x**2, x, 0) == sp.Rational(1, 2)

# Series claim: e^x = 1 + x + x^2/2 + O(x^3)
assert sp.series(sp.exp(x), x, 0, 3).removeO() == 1 + x + x**2 / 2

# Numerical counterexample search for a claimed inequality ln(1+x) >= x/(1+x) on x > 0
f = sp.lambdify(x, sp.log(1 + x) - x / (1 + x))
assert min(f(v) for v in [1e-6, 1e-3, 0.1, 1, 10, 1e3]) >= 0

# Entropy of W equiprobable states, S = k_B ln W, scales additively under W -> W^2
S = k * sp.log(W)
assert sp.simplify(S.subs(W, W**2) - 2 * S) == 0
print("all checks passed")
```

An `assert` that fails is the evidence; record the equation label, the script line, and the counterexample value in the report.

## Procedure

### Scope Inventory

1. Identify the main `.tex` file, included `.tex` files, bibliography files, and build system. Inventory with read-only tools first (`ls`, `rg --files -g '*.tex' -g '*.bib'`, `rg`, and file reads) before editing anything.
2. Build a manuscript map:
   - source tree: `\input{...}`, `\include{...}`, subfiles, appendices, and supplementary files;
   - bibliography sources: `\bibliography{...}`, `\addbibresource{...}`, `.bib` files, and generated `.bbl` files when present;
   - reference surface: `\label{...}`, `\ref{...}`, `\eqref{...}`, `\autoref{...}`, `\cref{...}`, `\Cref{...}`, and citation commands such as `\cite{...}`, `\citep{...}`, `\citet{...}`, `\parencite{...}`, and `\textcite{...}`.
3. Run a baseline build when the project provides a build path. Prefer the existing command (`latexmk`, `make`, project script) and record errors and warnings before changing files. Run the inventory script from *Tooling* to get the label, reference, citation, and bibliography-key surface in one pass.

### LaTeX Structural Validity

1. Check equation environments for balanced braces, complete delimiters, valid alignment markers, matching `\begin`/`\end` pairs, and valid nesting.
2. Check labels for uniqueness, stable naming, and correct placement near the equation, figure, table, theorem, or section they identify.
3. Check display equations against the active writing style: the surrounding sentence should read through the displayed expression, and the next prose sentence should interpret the equation.
4. Make structural repairs as small, targeted in-place edits (exact string replacements). Write whole files only for new helper scripts, generated reports, or complete rewrites explicitly requested by the user.

### Mathematical Coherence

1. Create a definitions ledger from the manuscript: assumptions, domains, conventions, symbols, indices, normalizations, sign conventions, operators, and labeled equations used later.
2. Verify derivations locally first, then across sections:
   - algebraic transformations preserve signs, factors, powers, dimensions, and domains;
   - tensor, matrix, and indexed expressions preserve free and dummy indices;
   - symmetry, Hermiticity, gauge, boundary, regularity, and normalization constraints remain invariant across steps;
   - limiting cases and special cases reduce to the stated forms;
   - definitions used in later equations match their first introduction.
3. When a claim is mechanizable, write and run a small verification script before editing the manuscript. Use SymPy, Python, or another available tool to test symbolic identities, series expansions, dimensional reductions, eigenvalue claims, recurrence relations, or numerical counterexamples.
4. When proof is conceptual rather than computational, write the derivation in scratch notes or the final report with the exact assumptions used.
5. Change mathematical text and equations only where the evidence identifies an inconsistency. Preserve notation and manuscript structure unless correctness requires a rename, sign change, label change, or explanatory sentence.

### Citation and Reference Sweep

1. Extract every citation key and compare it against the bibliography sources. Mark each key as present, duplicate, missing, or ambiguous.
2. Extract every reference target and compare it against the label inventory. Mark each target as resolved, missing, duplicated, or type-mismatched.
3. Check equation numbering and reference consistency after structural edits. Rebuild from a clean auxiliary state when stale `.aux`, `.bbl`, or `.bcf` files could mask warnings.
4. Verify citation support at the claim level:
   - read the sentence or paragraph containing the citation;
   - inspect the cited bibliography entry, local source, PDF, notes, or accessible abstract/full text;
   - classify support as confirmed, weak, mismatched, or source unavailable;
   - replace or qualify citation contexts only when the available source evidence requires it.
5. Keep citation edits precise: fix keys, add missing bibliography entries from verified metadata, remove duplicates when one canonical entry exists, and update surrounding prose only when the claim-citation relationship changes.

### Prose Integration

1. Use the `writing-style` skill for any prose span touched by a math or citation fix, and `paper-architecture` when a fix moves material between sections (the forward-dependency rule decides where it may go).
2. Keep rewritten prose scoped to the verification repair: equation lead-in sentence, interpretation sentence, citation clause, or reference sentence.
3. Maintain formal register, nominal headings, Oxford commas, active argument prose, and display-equation integration required by the writing-style skill.

### Final Verification

1. Re-run the build or the closest available validation command.
2. Search logs for unresolved citations, undefined references, duplicate labels, overfull critical equation lines, missing bibliography files, and fatal LaTeX errors (log patterns in *Tooling*).
3. Re-run any verification script whose target equation changed.
4. Produce a final report with:
   - files changed;
   - commands run;
   - mathematical issues found and fixes applied;
   - citation/reference issues found and fixes applied;
   - unresolved items with exact evidence boundaries.

## Pitfalls

- Compilation success proves parseability, not mathematical correctness; use derivation checks for mathematical claims.
- A present bibliography key proves availability, not support; inspect the cited source or mark the support boundary.
- Included files and appendices often contain labels and citations that the main file hides; inventory the full source graph.
- Stale auxiliary files can suppress or preserve obsolete warnings; clean rebuilds are evidence when references or bibliography changed.
- Label renames propagate through every reference site; prefer stable labels when correctness permits.
- Broad prose rewrites increase semantic drift; verification edits should touch the smallest span that restores correctness.

## Verification Checklist

A completed pass satisfies these conditions:

- the manuscript source graph, bibliography files, labels, references, and citations have been inventoried;
- LaTeX structural issues in equations and reference commands have been repaired or reported;
- mathematical changes are backed by symbolic computation, conceptual derivation, or explicit counterexample evidence;
- citation keys and reference targets resolve or have exact unresolved diagnostics;
- claim-level citation support is classified with evidence boundaries;
- the project has been rebuilt or the unavailable build path has been reported;
- the final response lists changed files, validation commands, remaining risks, and evidence for every substantive correction.
