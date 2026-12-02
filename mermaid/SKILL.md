---
name: mermaid
description: >-
  Use when drawing any Mermaid diagram for GitHub Markdown, READMEs, PRs, ADRs,
  wikis, or docs-as-code: architecture and system-flow diagrams, data pipelines,
  process flowcharts, decision trees, and sequence, state, ER, class, Gantt,
  timeline, or mindmap diagrams. Doctrine: dark fills with light strokes and
  white text, fill:none subgraphs and mid-grey links so it reads in light and
  dark mode; quote every label with spaces or punctuation; no Font Awesome icons
  and no trailing %% comments; render with mmdc before you ship it.
---
# Mermaid Diagram Skill

Create clean, professional Mermaid diagrams that render correctly on GitHub (and in other Markdown renderers) and stay readable in both light and dark mode.

## When to Use

- Architecture diagrams for PRs, READMEs, ADRs, and design docs
- System flow and request-lifecycle documentation
- Data pipeline visualisations
- Process flowcharts and decision trees
- Sequence, state, ER, class, Gantt, timeline, or mindmap diagrams in Markdown
- Any diagram that lives in GitHub Markdown, a wiki, or docs-as-code

## Core Principles

1. **Use dark fills with light strokes** — readable on both light and dark backgrounds
2. **Set subgraph fills to `none`** — subgraphs adapt to any background
3. **Use rounded shapes** — `(["text"])` stadium for most nodes, `((text))` circles for actors
4. **No Font Awesome icons** — GitHub doesn't load the FA stylesheet, so `fa:fa-*` shows up as literal text
5. **Quote labels** — `subgraph Name["Label Text"]`, `A["fn(x)"]`; quoting is what stops punctuation from breaking the parse
6. **Define classDef styles at the top** — keep all styling together for maintainability
7. **Mid-grey links** — `linkStyle default stroke:#9ca3af` so arrows don't vanish on dark backgrounds (the default theme draws them near-black)
8. **Comments on their own line** — `%%` must start a line; a trailing `%%` after a statement is a parse error
9. **Render it before you ship it** — run it through `mmdc` (below) or mermaid.live

## The Golden Rule: Dark Fills + Light Strokes

```text
classDef myStyle fill:#DARK_COLOUR,stroke:#LIGHT_COLOUR,stroke-width:2px,color:#fff
```

- **Fill**: a darker shade (the node background)
- **Stroke**: a lighter shade of the same colour family (the border)
- **Color**: always `#fff` (white text on dark background)

This keeps nodes readable regardless of the page background.

## GitHub-Compatible Template

The canonical template for GitHub-rendered Mermaid diagrams:

```mermaid
flowchart TD
    %% --- COLOUR PALETTE & STYLING ---
    %% Dark fills + light strokes = readable in both light and dark mode
    classDef user fill:#374151,stroke:#d1d5db,stroke-width:2px,color:#fff
    classDef primary fill:#5b21b6,stroke:#ddd6fe,stroke-width:2px,color:#fff
    classDef secondary fill:#1e40af,stroke:#bfdbfe,stroke-width:2px,color:#fff
    classDef accent fill:#c2410c,stroke:#fed7aa,stroke-width:2px,color:#fff
    classDef success fill:#047857,stroke:#a7f3d0,stroke-width:2px,color:#fff

    %% --- NODES ---
    User((User)):::user
    User --> Action(["Performs action"]):::user

    Action --> Primary

    subgraph Primary["Primary Component"]
        direction TB
        Step1(["Step 1"]):::primary
        Step2(["Step 2"]):::primary
        Step1 --> Step2
    end

    subgraph Secondary["Secondary Component"]
        direction TB
        Process(["Process"]):::secondary
    end

    Primary --> Secondary
    Secondary --> Output(["Output"]):::success

    %% --- SUBGRAPH STYLES ---
    %% fill:none allows subgraphs to adapt to any background
    style Primary fill:none,stroke:#8b5cf6,stroke-width:2px,stroke-dasharray:5 5,color:#8b5cf6
    style Secondary fill:none,stroke:#3b82f6,stroke-width:2px,color:#3b82f6

    %% --- LINK STYLE ---
    %% mid-grey arrows show on both light and dark backgrounds
    linkStyle default stroke:#9ca3af,stroke-width:2px
```

## Colour Pairing Examples

Choose any colours you like — just follow the dark fill + light stroke pattern:

| Fill (Dark) | Stroke (Light) | Result |
|-------------|----------------|--------|
| `#374151` | `#d1d5db` | Grey |
| `#5b21b6` | `#ddd6fe` | Purple |
| `#1e40af` | `#bfdbfe` | Blue |
| `#c2410c` | `#fed7aa` | Orange |
| `#047857` | `#a7f3d0` | Green |
| `#b91c1c` | `#fecaca` | Red |
| `#0f766e` | `#99f6e4` | Teal |

These are just examples. Use whatever colours suit your diagram — the principle is what matters.

The snippets below are fragments (no diagram header), so they're in `text` fences; inside a real diagram they go under `flowchart TD`.

## Subgraph Syntax

### Fragile — unquoted label
```text
subgraph MyGroup [Label With Spaces]
```
Current Mermaid parses this, but any punctuation in the label (`(`, `:`, `/`, `&`) breaks it, and older renderers are stricter.

### Correct — quote the label
```text
subgraph MyGroup["Label With Spaces"]
```

## Node Shapes

### Avoid — square brackets look harsh
```text
A[Square Node]
```

### Prefer — rounded shapes
```text
%% Stadium (rounded ends) - use for most nodes
A(["Stadium shape"])
%% Circle - use for users/actors
B((Circle))
%% Hexagon - use for decisions
C{{"Decision"}}
%% Cylinder - use for databases/storage
D[("Database")]
```

Mermaid 11.3+ also has a general shape syntax, `N@{ shape: cyl, label: "Orders DB" }`, with dozens of named shapes. GitHub's renderer can lag upstream Mermaid, so stick to the classic bracket shapes for GitHub unless you've checked it renders there.

## Labels

- Line breaks: `A["First line<br>Second line"]` — `<br>` is allowed in labels (other HTML is sanitised).
- Markdown in labels: wrap in backticks inside quotes, ``A["`**bold** and _italic_`"]``; a real newline inside the backticks wraps the text.
- Special characters: quote the label, or use entity codes like `#quot;` and `#35;`.

## Subgraph Styling

### Wrong — coloured fills break in dark mode
```text
style MySubgraph fill:#f0f9ff,stroke:#3182ce
```

### Correct — transparent fills adapt to any background
```text
style MySubgraph fill:none,stroke:#8b5cf6,stroke-width:2px,stroke-dasharray:5 5,color:#8b5cf6
```

**Key points:**
- `fill:none` makes the background transparent
- `stroke-dasharray:5 5` creates a dashed border (optional, looks clean)
- `color:#...` sets the subgraph label colour to match the border

## Link Styling

```text
%% Solid arrow
A --> B
%% Dashed arrow
A -.-> B
%% Dashed arrow with label
A -.->|Label| B
%% Thick arrow
A ==> B
%% Colour link number 0 (links are numbered in definition order)
linkStyle 0 stroke:#8b5cf6,stroke-width:2px
```

## Complete Example

```mermaid
flowchart TD
    classDef user fill:#374151,stroke:#d1d5db,stroke-width:2px,color:#fff
    classDef process fill:#5b21b6,stroke:#ddd6fe,stroke-width:2px,color:#fff
    classDef decision fill:#c2410c,stroke:#fed7aa,stroke-width:2px,color:#fff
    classDef success fill:#047857,stroke:#a7f3d0,stroke-width:2px,color:#fff

    User((User)):::user
    User --> Request(["Makes request"]):::user

    Request --> Process

    subgraph Process["Processing"]
        direction TB
        Validate(["Validate input"]):::process
        Execute(["Execute logic"]):::process
        Validate --> Execute
    end

    Execute --> Check{{"Success?"}}:::decision
    Check -->|Yes| Done(["Complete"]):::success
    Check -->|No| Request

    style Process fill:none,stroke:#8b5cf6,stroke-width:2px,stroke-dasharray:5 5,color:#8b5cf6
```

## Themes and Config

For whole-diagram styling, use frontmatter config instead of styling every node:

```text
---
config:
  theme: base
  themeVariables:
    primaryColor: "#5b21b6"
    primaryTextColor: "#fff"
    primaryBorderColor: "#ddd6fe"
    lineColor: "#8b5cf6"
---
flowchart LR
    A --> B
```

Built-in themes: `default`, `neutral`, `dark`, `forest`, `base` (only `base` honours `themeVariables`). The older `%%{init: {...}}%%` directive still works but is deprecated in favour of frontmatter. On GitHub, prefer explicit `classDef`s: a theme is fixed and doesn't follow the viewer's light/dark mode.

## Other Diagram Types

The first line picks the type. All of these render with Mermaid 12.4 (checked with mermaid-cli 12.2):

`flowchart` (`graph`), `sequenceDiagram`, `classDiagram`, `stateDiagram-v2`, `erDiagram`, `gantt`, `pie`, `journey`, `gitGraph`, `mindmap`, `timeline`, `quadrantChart`, `requirementDiagram`, `C4Context`, `sankey`, `xychart`, `block`, `packet`, `kanban`, `architecture-beta`, `radar-beta`, `treemap-beta`, `usecase-beta`.

`sankey`, `xychart`, `block`, and `packet` also accept their older `-beta` names, which are the safer choice for GitHub. `classDef` / `:::class` styling works in flowcharts, class diagrams, and state diagrams; the other types are styled through theme variables. Check the syntax page for each type at https://mermaid.js.org/intro/syntax-reference.html.

## Common Mistakes

### Font Awesome icons (GitHub doesn't load them)
```text
A[fa:fa-user User]
```
Renders as the literal text "fa:fa-user User".

### Trailing comments
```text
A --> B   %% this comment breaks the parse
```
Put `%%` comments on their own line.

### Light fills with dark text
```text
classDef bad fill:#ffffff,stroke:#000000,color:#000000
```
Glaring white boxes in dark mode.

### Coloured subgraph fills
```text
style Sub fill:#e0f2fe
```
Looks different in light vs dark mode.

### Unquoted labels with punctuation
```text
A[fn(x)] --> B
```
Parse error. Write `A["fn(x)"]`.

### Lowercase `end` as a node id
```text
A --> end
```
`end` closes subgraphs, so this is a parse error. Use `End` or `done`.

## Quick Reference

```mermaid
flowchart TD
    %% 1. Define styles: dark fill + light stroke + white text
    classDef myStyle fill:#1e40af,stroke:#bfdbfe,stroke-width:2px,color:#fff

    %% 2. Use rounded shapes
    Node(["Text"]):::myStyle

    %% 3. Quote subgraph labels
    subgraph Sub["My Label"]
        Inner(["Inner"])
    end

    %% 4. Style subgraphs with fill:none
    style Sub fill:none,stroke:#3b82f6,stroke-width:2px,color:#3b82f6
```

## GitHub-Specific Notes

1. **No Font Awesome**: GitHub's renderer doesn't load FA icons.
2. **Limited HTML**: `<br>` works in labels. Other tags are stripped, so use Markdown strings for bold and italic.
3. **Quote labels**: write `subgraph X["Label"]` and `A["text (with) punctuation"]`.
4. **Version lag**: GitHub pins its own Mermaid version. Very new syntax like `@{ shape: … }`, `architecture-beta` or the newest diagram types may not render there yet.
5. **No click/JS**: `click` callbacks and links are disabled.

## Verification

Render every diagram before committing:

```bash
npm i -D @mermaid-js/mermaid-cli          # or: npx -p @mermaid-js/mermaid-cli mmdc ...
echo '{"args":["--no-sandbox"]}' > puppeteer.json   # needed when running as root / in containers
npx mmdc -p puppeteer.json -i diagram.mmd -o diagram.svg
```

If Chrome is missing, run `npx puppeteer browsers install chrome-headless-shell`. `mmdc` also accepts a Markdown file as input (`-i README.md -o out.md`) and renders each mermaid block to an image.

- [ ] Every ` ```mermaid ` block renders with `mmdc` with no parse error. A fragment without a diagram header fails with "No diagram type detected".
- [ ] No `fa:` icons, no trailing `%%` comments, no lowercase `end` ids.
- [ ] Labels containing punctuation are quoted.
- [ ] Nodes use dark fill, light stroke and `color:#fff`, subgraphs use `fill:none`, and links are mid-grey.
- [ ] Viewed on a light and a dark background, either by opening the SVG or by previewing on GitHub or mermaid.live.
