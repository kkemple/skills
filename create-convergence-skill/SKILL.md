---
name: create-convergence-skill
description: "Create a self-correcting validation skill that iteratively improves an artifact through parallel validity and fitness checks. Use this skill when the user has a recurring artifact type — code, schemas, configs, documents, designs — that needs both structural rule compliance AND quality assessment for an audience. Trigger when someone wants to set up automated review for API schemas, database migrations, codebase audits, design system checks, documentation review, infrastructure configs, data pipeline validation, or any domain where both 'is it correct' and 'is it good' matter. Also trigger on phrases like 'set up a review process', 'create a validation workflow', 'I need automated checking for', or 'build a quality gate for'. Also use it in scan mode when the user asks where convergence skills would help in a project: 'what should I validate', 'where are my quality gaps', 'what needs automated review'."
---

# Create Convergence Skill

This skill creates a new orchestrated multi-role adherence-coherence convergence skill — a self-correcting system where four independent agents (validator, orchestrator, fixer, optimizer) iteratively validate and improve an artifact until it achieves both adherence to structural constraints and coherence for its audience.

The output is a complete, ready-to-run skill directory.

## When to use this

The user has a recurring artifact type that benefits from both lenses:

- **Structural rules** the artifact must follow (spec compliance, security policies, style guides, formatting requirements) — things that are right or wrong
- **Quality for an audience** (readability, usability, performance, fitness for purpose) — things that require judgment

If both apply and the user will do this repeatedly, this skill fits. If only one lens applies (just formatting, just correctness), a simpler skill is better.

## The process

Follow the same rhythm as any skill creation: understand intent, interview for details, draft, present for review, generate. The difference is the output — instead of a generic skill, you produce a convergence skill with the four-agent architecture.

### Step 1: Understand the domain

Have a conversation with the user to understand their domain. Extract answers to these questions — not as a checklist, but from what they describe:

- **What's the artifact?** The thing they work on repeatedly (code files, config manifests, API schemas, design components, documents, data pipelines).
- **What are the structural rules?** Things that are definitively right or wrong — spec compliance, required fields, security policies, naming conventions, formatting requirements. These become the validator's constraints.
- **What makes it good for the audience?** Readability, coherence, usability, performance, clarity — things a reviewer would flag as "technically correct but not good." These become the optimizer's domain and context.
- **Who's the audience?** The people who receive or review the artifact — teammates, users, referees, compliance reviewers. Determines what "fit" means.
- **What goes wrong?** Common mistakes, recurring review feedback, known pitfalls. These seed the gotchas file.
- **What is the authoritative validator?** The compiler, schema validator, linter, or test runner that decides acceptance in production. It becomes the deterministic script. If none exists, say so and plan to write one for every constraint a script can decide.

People don't think in terms of "constraints" and "fitness." They think "what would my reviewer flag" or "what keeps breaking in code review." Extract the structure from their natural description.

### Step 2: Draft constraints — CHECKPOINT

Before generating anything, present the draft constraints to the user for review. This is the highest-leverage review point — if the constraints are wrong, the skill will converge on the wrong thing.

Separate what the user described into:

**Hard-reject constraints (C01, C02, ...):** Binary violations. The artifact is definitively wrong if these are present. No confidence scoring — it's wrong or it isn't.

**Scored constraints (C10, C11, ...):** Things that might be issues depending on context. Each needs:
- What constitutes a violation
- How to detect it
- **Confidence signals** — what makes issue confidence higher or lower for this specific constraint

Also draft:
- A **hard exclusion note** — what this skill does NOT check (to prevent the validator from overreaching into other skills' scope)
- The **pre-flight checks** — what must be true before the loop starts
- The **confidence rubric** — how mechanical vs judgment-based checks are weighted

Present all of this to the user. Wait for approval before generating.

### Step 3: Generate the skill

Read `references/architecture-overview.md` for context on the convergence architecture if you haven't already.

1. Copy the bundled template from `assets/template/` to `<skill-name>/` in your agent's skills directory
2. Update `SKILL.md` frontmatter: `name` (must match directory name, lowercase, hyphens only) and `description` (include trigger phrases specific to this domain)
3. Remove the instantiation checklist from `SKILL.md` (lines 10-21 of the template — it's scaffolding that doesn't belong in a real skill)
4. Replace the `<!-- DOMAIN: -->` pre-flight placeholder with domain-specific checks
5. Replace the `<!-- DOMAIN: -->` confidence rubric placeholder with domain-specific weighting
6. Write the authoritative deterministic validator into `scripts/` (findings JSON with constraint ID, location, evidence; exit 0 clean, 1 findings, 2 error), then fill in `references/constraints.md` — hard-reject and scored constraints with IDs, confidence signals, and the hard exclusion note
7. Fill in `references/domain.md` — field knowledge, quality signals, common patterns
8. Fill in `references/context.md` — audience, venue/target, thresholds, pipeline position
9. Fill in `references/log-format.md` — replace the `<!-- DOMAIN: -->` placeholder with the project's log directory, filename convention, and any domain-specific log fields. Logs are how the convergence loop improves across runs; the orchestrator writes them before the gotcha review.
10. Seed `references/gotchas.md` with known pitfalls from the interview (or leave the template header if none yet)
11. Agent files (`agents/*.md`) are template-level and stay as-is. Domain-specific behavior is expressed entirely through the reference files — constraints.md, domain.md, context.md, log-format.md, gotchas.md.

### Step 4: Validate

After generating, verify:
- [ ] All 11+ files exist in the output directory
- [ ] `SKILL.md` name field matches directory name exactly
- [ ] No `<!-- DOMAIN: -->` placeholders remain in `SKILL.md`
- [ ] No instantiation checklist remains in `SKILL.md`
- [ ] `constraints.md` has at least one hard-reject and one scored constraint
- [ ] `constraints.md` has a hard exclusion note at the bottom
- [ ] `domain.md` and `context.md` are filled in (not just template comments)
- [ ] Constraint IDs are sequential (C01, C02... for hard-reject; C10, C11... for scored)
- [ ] `scripts/` has a validator that runs, emits structured JSON, and exits 1 on the seeded-defect fixture
- [ ] `evals/cases/<id>/case.json` has at least one seeded-defect case per hard-reject class; each case follows the case format in the repository README (`case.json`, `fixtures/`, `ref.md`, `mutants/`, and a local deterministic grader); any runner that follows that format can check it
- [ ] The loop bound and the fallback (residual to the human) are stated in `SKILL.md`

Report what was generated: file list, constraint count, and a summary of the skill's scope.

### Step 5: Test (optional)

If the user has a sample artifact, offer to run the new skill against it as validation. This is the best way to find missing constraints, miscalibrated confidence, or gotchas.

## Gotchas

- The `name` field in SKILL.md frontmatter must match the directory name exactly — lowercase, hyphens only, no consecutive hyphens, no leading/trailing hyphens
- The instantiation checklist in the template SKILL.md must be removed after filling in — it's template scaffolding that confuses the agent when the skill runs
- The two `<!-- DOMAIN: -->` placeholders in SKILL.md (pre-flight and confidence rubric) are easy to miss — check for them explicitly during validation
- Constraint IDs must be consistent between constraints.md and any references in the confidence rubric — C06 in one must mean C06 in the other
- The hard exclusion note at the bottom of constraints.md is critical — without it, the validator will overreach into domains that belong to other skills (e.g., flagging grammar in a math-verify skill)
- Agent files should NOT be modified during instantiation — they define roles and responsibilities that are universal across all convergence skills. Domain-specific competencies come from the reference files.
- For any file that might be converted to PDF by pandoc, write math as LaTeX inline (e.g., `$x^2$`)

## Scan mode

When the user wants to know where convergence skills would help, survey the project instead of generating anything.

An artifact is a candidate only when all four hold: (1) it has constraints that can be checked mechanically, (2) it has a quality dimension that needs judgment for a specific audience, (3) it recurs, (4) existing tooling does not already cover both. If only one dimension applies, a simpler tool fits better.

1. **Survey.** Read the project from root for config and schema files (rules), docs and review artifacts (quality expectations and audience), code conventions, and CI (what is already automated).
2. **Match.** Compare each artifact type against `references/known-patterns.md`; adapt the catalog's validity and fitness dimensions to what the project actually shows. For types not in the catalog, apply the four-condition test in `references/structural-signature.md`.
3. **Assess coverage.** Linters and type checkers cover some validity, CI covers some constraints, manual review covers fitness inconsistently. Report an artifact as already covered when tooling handles both dimensions.
4. **Report.** For each opportunity give: artifact type, what it is here, validity dimension, fitness dimension, audience, existing coverage, gap, priority (high, medium, low), and a recommended skill name. Be conservative; only report where the architecture adds value.
5. **Teach and grow.** Explain the shape briefly so the user can spot candidates later. For a new pattern, offer to append it to `references/known-patterns.md`.
6. **Hand off.** For any opportunity the user picks, continue with Step 1 above with the scan's findings pre-populated.

## Progressive disclosure

- `references/architecture-overview.md` — read this to understand the convergence architecture before explaining it to the user or generating a skill
- `references/known-patterns.md` and `references/structural-signature.md` — scan mode only: the catalog of known patterns and the four-condition test
- `assets/template/` — the complete template directory; copy this to create a new skill
