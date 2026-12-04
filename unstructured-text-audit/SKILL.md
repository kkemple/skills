---
name: unstructured-text-audit
description: >-
  Use when asked to audit, prune, or cut token cost of a repo's agent-facing
  text (AGENTS.md, skills, cursor rules, spec/architecture docs): convert
  enforceable prose into code, lints, types, and tests, then prove with a
  blinded ablation eval which remaining text earns its context window.
---
# Unstructured text audit

Goal: replace as much unstructured agent-facing text in a repo as possible with executable code, types, lints, and tests, then prove empirically which remaining text actually earns its context window. Run it as repository work (cloud agent or coding bot), on a dedicated branch, never directly on main.

Inputs to confirm before starting: the repo, the base commit, and the token or replicate budget. Defaults are 1 task and 3 replicates per condition, scaled down if the budget is tight.

## 1. Inventory
- List every agent-facing text file with its path and byte size: AGENTS.md, CLAUDE.md, .cursor/rules, skills, and architecture or spec markdown. Include text injected by tooling config.
- Split each file into individual claims, and classify each claim:
  - **Restates code or types**: delete.
  - **Mechanically enforceable**: convert to a linter rule, compiler or type check, typed API, or test, then delete the prose.
  - **Irreducible judgment call**: a candidate to keep, only if it's concise.
- Save the inventory as a table (file, bytes, claim, class, action) in `audit/inventory.md`.

## 2. Prune and enforce
- Land enforceable rules in CI, lints, or tests first. Each check must fail on a seeded violation before the prose it replaces is deleted.
- Delete dead and restating prose.
- Shrink the root instructions to only what automated checks cannot catch.
- Commit in small, verifiable steps, and keep CI green after each step.

## 3. Blinded ablation eval (before keeping any remaining text)
- **Tasks:** pick 1 or 2 representative real tasks from the repo's history. Each needs an objective rubric (numeric, 0-10 or similar) plus automated stress or probe tests.
- **Pre-register** a prune rule in `audit/preregistration.md` and commit it before any run. Default rule: drop the larger text set unless its median score beats the smaller set's by at least 2 points.
- **Conditions:** use clean commits that differ ONLY in the text under test.
  - A: full current instructions and skills.
  - B: domain-only instructions.
  - C: minimal root instructions only, with no skills or extra docs.
- **Replicates:** run 3 fresh, isolated agents per condition with the same model and settings. No shared caches, memory, or prior transcripts.
- **Leak audit:** for each run, record which instruction files were actually opened, and separate that from what merely sat in the system prompt. Flag any run that saw text from another condition, and rerun it.
- **Blinded grading:**
  - Strip branch names, SHAs, commit messages, and notes.
  - Shuffle the labels.
  - Grade only the diffs and built artifacts, with a separate judge model plus the automated probe tests.
  - Unblind only after all scores are recorded.
- Record token usage per run alongside the scores.

## 4. Report and act
- Report a scorecard per condition: the median and range of rubric scores, the probe pass rate, and median tokens.
- List the docs and skills that were never opened in any run.
- Note specific places where extra text hurt or helped, with transcript evidence.
- Apply the pre-registered rule mechanically and delete everything that fails it. Don't relax the rule after seeing the results.
- Turn each recurring failure mode into a test or lint, not new prose.
- Deliver a PR with the deletions and the new checks, plus `audit/report.md`. The human merges it.

## Guardrails
- Never delete text whose claim isn't covered by a passing check, unless it was classified as restating code or failed the prune rule.
- Keep safety, security, and irreversible-action rules unless a check enforces them. Treat them as judgment calls, not as candidates for the ablation.
