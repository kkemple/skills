# Agent skills

This repository is Kurt Kemple's public set of generic agent skills.

Each skill is a directory with a `SKILL.md` file. Copy the directory into the skills folder your agent already loads. This repository has no installer.

## Skill layout

Every skill directory has a `SKILL.md` at its root. The file starts with YAML frontmatter that must include:

- `name`: the directory name, lowercase, with hyphens
- `description`: when to load the skill, including trigger phrases

The rest of `SKILL.md` is the instruction the agent follows. A skill may also include:

- `agents/`: role files for multi-role skills
- `references/`: rules and supporting docs loaded on demand
- `scripts/`: deterministic checkers
- `assets/`: examples or, in `create-convergence-skill`, the convergence template
- `evals/`: eval cases, described below

The multi-role skills in this repository are `blockkit-builder`, `complex-workflow`, and `math-verify`. They need an agent that can run isolated subagents. `create-convergence-skill` generates more skills of that shape.

## Skills

The repository contains the following skills.

| Skill | Description |
| --- | --- |
| [blockkit-builder](blockkit-builder/SKILL.md) | Build and validate Slack Block Kit JSON with a multi-role convergence loop. |
| [citation-math-verifier](citation-math-verifier/SKILL.md) | Verify a LaTeX paper's derivations, equation consistency, citations, and cross-references, with latexmk, chktex, BibTeX or biber, and SymPy. |
| [complex-workflow](complex-workflow/SKILL.md) | Plan and execute a costly multi-step task with five isolated roles: Orchestrator, Planner, Auditor, Executor, and Drift Monitor. |
| [content-architecture](content-architecture/SKILL.md) | Draft or audit a non-academic piece as one central claim through a locked chain of forward-dependent sections. |
| [create-convergence-skill](create-convergence-skill/SKILL.md) | Generate a self-correcting validation skill with parallel validity and fitness checks, or scan a project for where one would help. |
| [dedalus](dedalus/SKILL.md) | Solve PDEs, eigenvalue problems, and boundary-value problems with Dedalus v3. |
| [fcpxml](fcpxml/SKILL.md) | Generate, assemble, validate, or patch Apple Final Cut Pro XML (FCPXML 1.8 to 1.15). |
| [galois](galois/SKILL.md) | Do exact arithmetic over finite fields GF(p) or GF(p^m) in Python with galois. |
| [harvest-docs-to-skill](harvest-docs-to-skill/SKILL.md) | Harvest a library, CLI, API, or guidelines repo into a new skill, or refresh an existing skill against newer docs. |
| [jupyter](jupyter/SKILL.md) | Create, edit, run, convert, or validate Jupyter notebooks. |
| [lean4](lean4/SKILL.md) | Write, check, or debug Lean 4 proofs, Mathlib formalizations, and verified programs. |
| [manim](manim/SKILL.md) | Write, debug, or render Manim Community Edition math animations. |
| [manim-examples](manim-examples/SKILL.md) | Start from copy-ready Manim Community example scenes, checked on ManimCE v0.22.1. |
| [math-verify](math-verify/SKILL.md) | Verify the mathematical correctness of a journal paper with a multi-role convergence loop. |
| [matplotlib](matplotlib/SKILL.md) | Make publication-quality figures in Python with Matplotlib 3.x. |
| [mermaid](mermaid/SKILL.md) | Draw Mermaid diagrams for Markdown, READMEs, PRs, ADRs, and docs-as-code. |
| [numpy](numpy/SKILL.md) | Do numerical work in Python with NumPy 2.x. |
| [openaeo](openaeo/SKILL.md) | Audit how a product appears in ChatGPT, Claude, Gemini, Perplexity, Copilot, or Google AI answers. |
| [pandas](pandas/SKILL.md) | Clean, transform, join, reshape, or summarize tabular data in Python with pandas 3.x. |
| [paper-architecture](paper-architecture/SKILL.md) | Draft or audit the section architecture of an academic journal paper as one global theorem through a locked section chain. |
| [second-brain-ontology](second-brain-ontology/SKILL.md) | Create and maintain graph nodes in a second-brain Obsidian research vault. |
| [skill-auditor](skill-auditor/SKILL.md) | Audit a saved skill for prompt quality, instruction architecture, triggers, factual currency, and file integrity. |
| [sympy](sympy/SKILL.md) | Do symbolic math or physics in Python with SymPy. |
| [tutor](tutor/SKILL.md) | Produce a learner-facing study guide on a single concept using Understanding by Design. |
| [ui-research](ui-research/SKILL.md) | Research a UI question before building by measuring real products, open-source components, and docs, then deliver one recommendation (or a handoff prompt). Author: [Emil Kowalski](https://github.com/emilkowalski); [upstream skill](https://github.com/emilkowalski/skills/tree/main/skills/ui-research); [skill page](https://aiforui.dev/skills/ui-research). MIT, Copyright (c) 2026 Emil Kowalski. |
| [unstructured-text-audit](unstructured-text-audit/SKILL.md) | Replace a repo's agent-facing prose with code, lints, types, and tests, then prove with a blinded ablation eval which remaining text earns its context window. |
| [web-interface-guidelines](web-interface-guidelines/SKILL.md) | Build or review web UI against universal interface guidelines. |
| [writing-style](writing-style/SKILL.md) | Draft, copy-edit, reformat, or audit prose for journal papers, chapters, blogs, READMEs, and long-form docs. |

## Use a skill

1. Copy the skill directory into the skills folder your agent already loads.
2. Confirm the agent can see `SKILL.md` at the root of that copy.
3. Ask the agent to do work that the skill's `description` covers. The agent should load the skill and follow it.

If the skill has `agents/`, `references/`, `scripts/`, `assets/`, or `evals/`, copy those directories too. They are part of the skill.

## Eval cases

Some skills include eval cases under `<skill>/evals/cases/<id>/`. A case directory contains:

- `case.json`: the prompt, expected output shape, fixture list, grader command, and mutants
- `fixtures/`: input files the prompt refers to
- `ref.md`: a known-correct response the grader must accept
- `mutants/`: known-wrong responses the grader must reject

The `grader` field in `case.json` is a command, not a model. The grader reads the response, prints `{"pass": <bool>, "errors": [{"code": ..., "msg": ...}]}`, and exits 0 on pass or 1 on fail.

Each mutant lists `expected_errors` so you can check the grader itself. A mutant that the grader accepts, or that it rejects for the wrong reason, means the grader is wrong. A case may also record `known_gaps`: defects the case is meant to catch that the skill's own checker currently misses.

Cases are designed to be run twice, once with the skill and once without it, so you can see what the skill changes. Only the first attempt is graded. When a run fails for a reason the existing cases do not cover, turn that failed run into a new case.

This repository does not include a runner for these cases.

## Add a convergence skill

A convergence skill improves an artifact with four isolated roles: Orchestrator, Validator, Optimizer, and Fixer. The Validator checks structural rules. The Optimizer assesses fitness for an audience. The loop stops when both reports contain no findings, or when the iteration bound is hit.

To create one, load `create-convergence-skill` and describe the artifact, the rules, and the audience. The skill interviews you, drafts constraints, and waits for your approval before it writes files.

You can also instantiate the template by hand:

1. Copy `create-convergence-skill/assets/template/` to your skills directory and rename it.
2. Set `SKILL.md` frontmatter so `name` matches the directory name.
3. Write a deterministic validator in `scripts/` that emits findings JSON and exits 0 when clean, 1 when it finds issues, and 2 on error.
4. Fill in `references/constraints.md`, `references/domain.md`, `references/context.md`, `references/log-format.md`, and `references/gotchas.md`.
5. Remove the instantiation checklist and any `<!-- DOMAIN: -->` placeholders from `SKILL.md`.
6. Add at least one seeded-defect eval case under `evals/cases/`.

Leave the files in `agents/` as they are. Domain-specific behavior belongs in the reference files.

## License

This repository is under the MIT License. See [LICENSE](LICENSE).
