---
name: second-brain-ontology
description: >-
  Use when creating, ingesting, retrieving, linking, refactoring, migrating,
  validating, or maintaining graph nodes in the second-brain Obsidian research
  vault: the three ontological node types (domains as background context,
  structures as nouns, mechanics as verbs) stored as flat, atomic,
  one-node-per-file Markdown with YAML frontmatter (type, tier, confidence,
  tags, cite URIs, aliases, cssclasses), one H1 title, optional H2-H6 sections,
  inline wikilinks as the only graph edges, canonical lowercase-hyphenated file
  names, and the split of the ontology directories from support areas (notes/,
  .obsidian/; no report folders), plus a validator script. Doctrine: one file,
  one node; metadata in frontmatter, content in prose; the wikilinks are the
  graph; directory and type agree.
---
# Second Brain Ontology

This skill defines the ontology and file format for the `second-brain` vault. Use it whenever creating, ingesting, retrieving, or maintaining graph nodes in this vault.

## Where the vault lives

The vault is a folder of Markdown files on the owner's own computer. Find it before touching anything:

- Use the file tools available for the owner's computer to locate the vault (look for the folder holding `domains/`, `structures/`, `mechanics/`, and `.obsidian/`) and to read nodes.
- For bulk retrieval or validation, copy the vault to a working directory (specified by the user or inferred from the environment) and work on the copy.
- Write to the vault on the owner's computer only when the owner asked for that ingestion, edit, or migration. Re-read each written file afterward. Obsidian picks up file changes on its own.
- If no registered computer holds the vault, ask the owner to attach the files or name where the vault lives.

The graph node is the **atomic chunk-file**: one file contains one durable unit of knowledge, with all metadata in YAML frontmatter and all relationships expressed through inline wikilinks in the body.

The ontology has three first-class node types:

- **domains** — background domain context: textbook layer, disciplinary frame, accepted vocabulary, established results, and field-level assumptions that sit above the research graph.
- **structures** — nouns: objects, invariants, spectra, groups, horizons, semigroups, configurations, constants, datasets, named constructions, and other things that mechanics act on or relate.
- **mechanics** — verbs: processes, transformations, reductions, obstructions, constraints, correspondences, derivations, selection rules, and explanatory operations.

The three directories `domains/`, `structures/`, and `mechanics/` form the ontological second brain. Tags cut across all three types. The remaining top-level directories and config folders are support infrastructure.

## Layout

```text
second-brain/
  domains/      ← domain-context nodes        ┐
  structures/   ← structure nodes             ├ ontology (graph nodes)
  mechanics/    ← mechanic nodes              ┘
  notes/        ← standard Obsidian daily notes   ┐ support infrastructure
  .obsidian/    ← vault settings and configuration┘
```

The three graph-node directories — `domains/`, `structures/`, and `mechanics/` — are the ontological core of the second brain. They are peers. Keep them flat: no nesting, no subdirectories. A file's directory and `type` field should agree.

`notes/` and `.obsidian/` are the only support areas, and neither is an ontology directory. The vault has no report folders. Ingestion and maintenance reports go in the commit message and the chat reply, never in a file in the vault.

## Graph-node unit

One file equals one graph node. A graph node is the thing that used to be an H2 chunk inside a larger page.

Each node file has:

1. YAML frontmatter at the top.
2. One H1 title naming the node.
3. Body prose containing the chunk content.
4. Optional H2-H6 sections inside the body when the chunk needs internal structure.

```markdown
---
type: mechanic
tier: synthesized
tags:
  - dimensional-reduction
  - horizon-formation
  - coxeter-threshold
  - frobenius-gap
cite:
  - file:///absolute/path/to/research_program/papers/Recovering%20the%20Bekenstein--Hawking%20Area%20Law%20from%20the%20E_8%20Orbifold/main.tex
aliases:
  - horizon formation as forced dimensional reduction
cssclasses: []
---

# Dimensional reduction

Body prose here. Optional sections begin at H2.

## Coxeter threshold

Section content here.
```

Do not store per-node metadata in the body. Metadata belongs in frontmatter.

## Frontmatter schema

Every graph node uses this schema:

```yaml
---
type: domain | structure | mechanic
tier: published | synthesized | eureka | exploring | seed | proposed
confidence: 0.0-1.0        # required only when tier: proposed
tags:
  - keyword-one
  - keyword-two
cite:
  - uri
aliases:
  - optional alias
cssclasses: []
---
```

### `type`

The ontology class of the node:

- `domain` for background domain context.
- `structure` for objects, invariants, named things, and target substrates.
- `mechanic` for processes, transformations, constraints, reductions, obstructions, and explanatory moves.

The `type` value should match the containing directory.

### `tier`

The epistemic status of the node:

- `published` — established by an external published source.
- `synthesized` — synthesized from cited sources or from the active research program.
- `eureka` — high-value original insight not yet stabilized into a manuscript-level synthesis.
- `exploring` — active exploratory idea with meaningful content but unsettled structure.
- `seed` — early note or promptable fragment worth preserving.
- `proposed` — candidate node awaiting validation; requires `confidence`.

### `confidence`

Use only for `tier: proposed`. Value is a number from `0.0` to `1.0`.

### `tags`

Tags are content metadata, not ontology labels. Do not use `structure`, `mechanic`, or `domain` as tags; use `type` for that.

Tags should be:

- lowercase
- hyphenated (no spaces; Obsidian ends a tag at a space)
- not purely numeric (Obsidian ignores tags like `2024`)
- content-bearing
- reusable across domains, structures, and mechanics

Examples:

```yaml
tags:
  - horizon-formation
  - coxeter-threshold
  - information-processing
  - frobenius-gap
```

Tags cut across the ontology. A domain, structure, and mechanic can all share `horizon-formation` when the body content actually develops that theme.

### `cite`

`cite` is a YAML list of source URIs. Use formal URI syntax.

Accepted forms:

```yaml
cite:
  - https://doi.org/10.xxxx/yyyy
  - https://example.com/article
  - file:///absolute/path/to/research_program/manuscripts/example.pdf
```

Rules:

- Use DOI URLs as `https://doi.org/...`.
- Use canonical HTTPS URLs for public web sources.
- Use `file:///absolute/path` for local files, with the absolute path on the computer that holds the vault (three slashes: empty host, then the path).
- Percent-encode spaces as `%20`, and any `%` or `#` in a file name as `%25` and `%23`; everything else in the examples (`:`, `=`, `--`) is legal in a URI path.
- Use a list even when there is only one citation.

### `aliases`

Optional Obsidian aliases for alternate names, mathematical notation, or common verbal forms.

```yaml
aliases:
  - inner horizon $r_-$
  - $r_-$
```

### `cssclasses`

Optional presentation classes (Obsidian's `cssclasses` property, used here with the Minimal theme). Keep empty unless the note needs a specific layout.

```yaml
cssclasses: []
```

Presentation classes belong here, never in `tags`.

## Body format

The body starts with one H1 whose text names the node:

```markdown
# Cauchy horizon
```

Use H2-H6 headings only for internal sections of that node:

```markdown
## Processing surplus

## Classical determinism

### Kerr--Newman specialization
```

The H1 is the node title. H2-H6 headings are addressable anchors inside the node.

## Wikilinks are the graph

The graph is the union of inline Obsidian wikilinks in prose. There is no separate edge folder, edge file, triple store, or relationship database.

Use wikilinks only where the prose substantively develops the relationship:

```markdown
The [[dimensional-reduction]] mechanic acts on the [[s3-mod-2i]] internal spectrum by forcing the cutoff into [[gap-set-h]], where the missing mode obstructs continuous loading.
```

When referring to a specific internal section of another node, deep-link to its H2-H6 heading:

```markdown
The obstruction is the spectral failure described in [[dimensional-reduction#Coxeter threshold]].
```

Whole-file links are correct when the prose refers to the target node as a whole. Heading links are correct when the prose refers to a specific subsection of that node.

Rules:

- No wikilinks to files that do not exist.
- No forced links just to register a relationship.
- Prefer deep links when the target section matters.
- Link display text is fine when grammar requires it: `[[s3-mod-2i|$S^3/2I$]]`, or with a heading, `[[dimensional-reduction#Coxeter threshold|the Coxeter threshold]]`.
- Inside a Markdown table, escape the pipe: `[[s3-mod-2i\|$S^3/2I$]]`.
- Heading links must match the target heading text exactly (case and punctuation included); renaming a heading breaks every deep link to it.

## Structures and mechanics

Structures are the things. Mechanics are the operations that explain, transform, constrain, or relate things.

A mechanic does not create a new top-level category for the affected thing. The affected thing is still a structure. In prose, call it a **target structure** or **substrate** when needed.

Example:

```markdown
The target structure of [[dimensional-reduction]] is the [[s3-mod-2i]] Kaluza--Klein spectrum. The obstruction is carried by [[gap-set-h]], and the resulting boundary organization is described by [[twisted-sector-decomposition]].
```

## Examples

### Domain node

Path:

```text
domains/black-hole-thermodynamics.md
```

```markdown
---
type: domain
tier: published
tags:
  - black-hole-thermodynamics
  - bekenstein-hawking-entropy
  - event-horizons
cite:
  - https://doi.org/10.1103/PhysRevD.7.2333
  - https://doi.org/10.1007/BF02345020
aliases:
  - black hole thermodynamics
cssclasses: []
---

# Black hole thermodynamics

Black hole thermodynamics supplies the domain context in which horizon area, entropy, temperature, and information bounds become physically linked. It sits above structure nodes such as [[cauchy-horizon]] and mechanics such as [[dimensional-reduction]].
```

### Structure node

Path:

```text
structures/cauchy-horizon.md
```

```markdown
---
type: structure
tier: synthesized
tags:
  - inner-horizon
  - classical-determinism
  - processing-surplus
  - schwarzschild-floor
  - kerr-newman-geometry
cite:
  - file:///absolute/path/to/research_program/manuscripts/A%20Landauer%20Bound%20on%20Kerr--Newman%20Black%20Hole%20Information%20Processing:%20N_max%20=%202N_BH.pdf
aliases:
  - inner horizon $r_-$
  - $r_-$
cssclasses: []
---

# Cauchy horizon

The inner horizon $r_-$ of a Kerr--Newman black hole is the Cauchy horizon: the spacelike surface beyond which exterior Cauchy data no longer determines future evolution. In the Kerr--Newman processing bound, this structure sets the surplus above the Schwarzschild floor.

## Processing surplus

The radius marking the breakdown of classical determinism also sets the magnitude of the processing budget above storage. Any nonzero spin or charge places $r_- > 0$ and lifts the bound strictly above the Schwarzschild member.
```

### Mechanic node

Path:

```text
mechanics/dimensional-reduction.md
```

```markdown
---
type: mechanic
tier: synthesized
tags:
  - dimensional-reduction
  - horizon-formation
  - coxeter-threshold
  - frobenius-gap
  - spectral-dimension
cite:
  - file:///absolute/path/to/research_program/papers/Recovering%20the%20Bekenstein--Hawking%20Area%20Law%20from%20the%20E_8%20Orbifold/main.tex
aliases:
  - dimensional reduction $3 \to 2$
  - horizon formation as forced dimensional reduction
cssclasses: []
---

# Dimensional reduction

Dimensional reduction is the mechanic by which increasing compactness forces the internal spectrum from a three-dimensional bulk description to a two-dimensional horizon description. It acts on [[s3-mod-2i]] through the obstruction supplied by [[gap-set-h]].

## Coxeter threshold

At the Coxeter threshold, the induced spin cutoff drops into the Frobenius gap. The missing invariant mode prevents continuous bulk loading and forces the surviving content onto the horizon.
```

## File naming

File names are lowercase, hyphenated, terse, and canonical. Name the file after what the node is.

| Good | Bad |
|---|---|
| `dimensional-reduction.md` | `dimensional-reduction-at-the-coxeter-threshold-theorem.md` |
| `cauchy-horizon.md` | `inner-horizon-r-minus-as-source-of-processing-surplus.md` |
| `gap-set-h.md` | `frobenius-gaps-of-numerical-semigroup-six-ten-fifteen.md` |

Prefer the name used in the active research program over long encyclopedic labels.

## Migration rule

Old multi-chunk pages should be split so that each former H2 chunk becomes its own graph-node file. The old H2 text usually becomes the new file's H1 or a concise version of it. The old per-chunk `tier`, `tags`, and `cite` block moves into frontmatter.

After migration, body prose should contain content only: no inline metadata blocks.

## Validation

Run this checker on a working copy of the vault (specified or inferred), or directly on the owner's computer, after every ingestion, curation pass, or migration. It needs only Python 3 and PyYAML (`uv pip install pyyaml`), and reports every node that breaks the rules above.

```python
import re, sys, pathlib, yaml
from urllib.parse import urlparse

ROOT = pathlib.Path(sys.argv[1])
TYPES = {"domains": "domain", "structures": "structure", "mechanics": "mechanic"}
TIERS = {"published", "synthesized", "eureka", "exploring", "seed", "proposed"}
KEYS = {"type", "tier", "confidence", "tags", "cite", "aliases", "cssclasses"}
TAG = re.compile(r"^(?!\d+$)[a-z0-9]+(-[a-z0-9]+)*$")
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.md$")
LINK = re.compile(r"\[\[([^\]|#\\]+)(?:#([^\]|\\]+))?(?:\\?\|[^\]]*)?\]\]")
problems, nodes, headings = [], {}, {}

def strip_code(text):
    return re.sub(r"`{3}.*?`{3}", "", text, flags=re.S)

for d, t in TYPES.items():
    folder = ROOT / d
    if not folder.is_dir():
        problems.append(f"{d}/: missing ontology directory"); continue
    for sub in [p for p in folder.iterdir() if p.is_dir()]:
        problems.append(f"{sub.relative_to(ROOT)}: nested directory (keep ontology dirs flat)")
    for f in folder.glob("*.md"):
        rel, text = f.relative_to(ROOT), f.read_text(encoding="utf-8")
        if not NAME.match(f.name): problems.append(f"{rel}: file name not lowercase-hyphenated")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m: problems.append(f"{rel}: no YAML frontmatter at top"); continue
        try: fm = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as e: problems.append(f"{rel}: bad YAML ({e.__class__.__name__})"); continue
        body = m.group(2)
        nodes[f.stem] = rel
        if fm.get("type") != t: problems.append(f"{rel}: type {fm.get('type')!r} != directory type {t!r}")
        if fm.get("tier") not in TIERS: problems.append(f"{rel}: tier {fm.get('tier')!r} not in {sorted(TIERS)}")
        if fm.get("tier") == "proposed":
            c = fm.get("confidence")
            if not isinstance(c, (int, float)) or not 0 <= c <= 1: problems.append(f"{rel}: proposed node needs confidence in [0, 1]")
        elif "confidence" in fm: problems.append(f"{rel}: confidence only allowed with tier: proposed")
        for k in set(fm) - KEYS: problems.append(f"{rel}: unknown frontmatter key {k!r}")
        for k in ("tags", "cite", "aliases", "cssclasses"):
            if k in fm and not isinstance(fm[k], list): problems.append(f"{rel}: {k} must be a YAML list")
        as_list = lambda k: fm[k] if isinstance(fm.get(k), list) else []
        for tag in as_list("tags"):
            if not TAG.match(str(tag)): problems.append(f"{rel}: tag {tag!r} not a lowercase-hyphenated, non-numeric tag")
            if tag in TYPES.values(): problems.append(f"{rel}: ontology label {tag!r} used as a tag (use type)")
        for uri in as_list("cite"):
            u = urlparse(str(uri))
            ok = (u.scheme == "https" and u.netloc) or (u.scheme == "file" and u.netloc == "" and u.path.startswith("/") and " " not in uri)
            if not ok: problems.append(f"{rel}: cite {uri!r} is not an https:// or file:/// URI")
            if "doi.org" in u.netloc and u.netloc != "doi.org": problems.append(f"{rel}: use https://doi.org/ for DOIs")
        prose = strip_code(body)
        h1 = re.findall(r"^# .+$", prose, re.M)
        first = next((l for l in prose.splitlines() if l.strip()), "")
        if len(h1) != 1 or not first.startswith("# "): problems.append(f"{rel}: body must open with exactly one H1")
        headings[f.stem] = {h.strip() for h in re.findall(r"^#{2,6} (.+)$", prose, re.M)}
        if re.search(r"^(tier|tags|cite):", prose, re.M): problems.append(f"{rel}: inline metadata block in body")

for stem, rel in nodes.items():
    prose = strip_code((ROOT / rel).read_text(encoding="utf-8").split("\n---\n", 1)[-1])
    for target, head in LINK.findall(prose):
        target = target.strip()
        if target not in nodes and not (ROOT / f"{target}.md").exists() and not list(ROOT.rglob(f"{target}.md")):
            problems.append(f"{rel}: wikilink to missing node [[{target}]]")
        elif head and target in headings and head.strip() not in headings[target]:
            problems.append(f"{rel}: [[{target}#{head}]] has no matching heading")

print("\n".join(sorted(problems)) or f"OK: {len(nodes)} nodes, no problems")
```

Usage: `python check_vault.py /path/to/second-brain`. The checker does not judge whether a link is substantive or a name is canonical; read those by hand.
