---
name: skill-auditor
description: >-
  Use when the user asks to audit, review, score, stress-test, or critique a
  saved skill (a SKILL.md in the skill library) for prompt quality, instruction
  architecture, counter-context negations, constraint quality, trigger
  precision, factual currency, or file integrity (size, truncation, dead
  references), and to produce a scored report card with a rewrite for every
  finding. Doctrine: assume a fresh context; every finding gets a
  positive-attractor rewrite; reactive corrections stay, preemptive fences go;
  severity is mechanical, and the score is honest.
---
# Skill Prompt Quality Assessment

This skill performs a cold, adversarial audit of one saved skill. It reads the skill's instructions as a prompt architecture document and assesses them against proven prompt quality principles: counter-context theory, constraint analysis, instruction hierarchy, context pollution risk, and the mechanical integrity of the saved file. It produces a scored report card with finding-by-finding verdicts and a concrete rewrite for every flagged issue.

The audit is adversarial by design. The assessor assumes the skill will run in a fresh context with no shared state, loaded only through its description, and stress-tests every instruction against that condition.

## How Skills Are Stored Here

The audit target is a single file. Know its shape before judging it:

- Each skill is one `SKILL.md` at `<id>/SKILL.md` in the skills directory (specified by the user or inferred from the environment): YAML frontmatter (`name`, `description`) followed by a Markdown body. Read it with the Read tool.
- A skill is saved with the UpdateSkill tool as a single body. There are no helper files, scripts, or assets beside it; any script the skill needs must be inlined in a code block.
- A saved body is cut off at about 100 KB. Bodies over about 95 KB are at risk, and a truncated body usually ends mid-sentence or inside an unclosed code fence.
- The description is the only part an agent sees before deciding to load the skill. It must lead with the trigger ("Use when …") and should end with a one-line doctrine.
- Skills refer to each other by id in backticks (`writing-style`, `manim-examples`). Every such reference must resolve to a directory in the skills directory (specified by the user or inferred from the environment) or to a built-in skill.

## Execution Flow

### Phase 1 — Ingest the Skill

* Resolve the target from context: a skill id or name the user gave ("audit the manim skill"), a path, or text pasted into the conversation. Read `<id>/SKILL.md` in that skills directory (specified or inferred) directly when an id or name is given. Ask the user which skill to audit only when no reference is present.
* Read the full file, frontmatter included. Hold the full text as the working document; summarize nothing yet.
* Identify the skill's trigger, stated purpose, phase or procedure structure, output format, doctrine or key principles, and verification checklist.
* Record each missing element as a structural gap before proceeding.

### Phase 2 — Mechanical Integrity Check

Run these checks on the raw file and report each failure as a HIGH finding (it produces wrong behavior on first load):

* **Size**: body under about 95 KB (`wc -c`). Over that, recommend splitting into linked skills (the pattern `manim` / `manim-examples` uses).
* **Truncation**: the file ends on a complete sentence or block, and the count of lines starting with a code fence is even.
* **Frontmatter**: `name` matches the directory id; `description` exists, leads with the trigger, and ends with a doctrine line.
* **References**: every backticked skill id resolves; every tool the skill tells the agent to use exists in this environment; no paths, agents, subagents, or configuration from another agent environment (for example a tool-specific config directory, a named helper agent that does not exist here, or a person's local home directory).
* **Self-containment**: no instruction depends on a helper file that is not inlined.

### Phase 3 — Counter-Context Audit

Scan every instruction for negation-based language ("don't," "never," "avoid," "do not," "exclude," "ignore," and similar). Classify each negation as one of two types:

* **Reactive correction**: blocks a specific, named, high-prior model default that positive framing cannot displace. The negation is concrete, the failure mode is observed, and the boundary is crisp. This is valid. Named anti-pattern lists that quote the exact phrases to remove ("No 'It is worth noting that…'") and verbatim upstream rules (MUST/NEVER lists copied from a standard) are reactive by construction.
* **Preemptive fencing**: attempts to exclude a fuzzy hypothetical category. The model must invent its own definition of the forbidden set and will get it wrong in exactly the cases that matter. This is noise, and worse: naming the forbidden concept activates it in context. Counter-context can summon what it forbids.

For every preemptive fence found, score only findings that identify a specific, reproducible failure mode with a concrete rewrite:

* Flag it with severity (Low / Medium / High based on activation risk and instruction surface area).
* Explain why the negation is preemptive rather than reactive.
* Provide a concrete rewrite using positive attractor framing: one thing to move toward instead of N things to stay away from.

### Phase 4 — Constraint Quality Analysis

Evaluate every constraint and guardrail against this principle: constraints should reduce the solution space, not expand the evaluation space.

For each constraint:

* Does it give the model a single attractor (valid) or a field of repellers (problematic)?
* Is the constraint self-executing (attaches to a generative action) or classifier-dependent (requires generate → classify → suppress)?
* Is the constraint redundant? If the positive instruction is well-specified, the model already avoids the excluded behavior; flag any negation that an existing positive instruction already covers.

### Phase 5 — Instruction Architecture Review

Assess the overall prompt architecture:

* **Trigger precision**: Would an agent reading only the description load this skill for the right requests and skip it for neighboring ones? Does it overlap another saved skill without a cross-reference saying which one wins?
* **Instruction hierarchy clarity**: Are higher-priority instructions clearly distinguished from lower-priority ones? Can the model resolve conflicts between instructions without guessing?
* **Context pollution risk**: Do any phases inject context that could contaminate later phases? Does the prompt re-inject the same context repeatedly (N+1 pattern)?
* **Semantic drift surface area**: How many decision boundaries does the model maintain simultaneously? More boundaries mean more drift risk across a long session.
* **Phase coherence**: Does each phase have a clear entry condition, a clear exit condition, and a clear handoff to the next phase?
* **Output format prescription**: Is the output format specified precisely enough that two independent runs produce structurally identical outputs?
* **Fallback coverage**: Does the skill say what to do when data is unavailable, a tool fails, or the input is ambiguous? Missing fallbacks produce silent failures.
* **Factual currency** (reference skills for a library, CLI, or service): Are versions pinned and named? Spot-check the two or three highest-traffic API claims against current docs, or run them in your environment when that is cheap. Stale API claims are HIGH: they produce wrong code on first run.

### Phase 6 — Produce the Report Card

Produce the assessment in this exact format:

**SKILL PROMPT QUALITY ASSESSMENT: `<skill-id>`**

**Overall Score**: [X/10] [One-sentence verdict on the skill's prompt quality.]

**Strengths**
[Bulleted list of what the skill does well: specific, not generic.]

**Findings**
For each finding, in descending severity:

* [SEVERITY: LOW | MEDIUM | HIGH]
* **Category**: [Mechanical Integrity | Counter-Context | Constraint Quality | Instruction Architecture]
* **Finding**: [Precise description of the issue]
* **Location**: [Section heading, plus a short quote of the line]
* **Why it matters**: [Mechanical explanation of how this degrades model behavior]
* **Rewrite**: [Concrete replacement text using positive attractor framing]

**Architectural Notes**
[Two to three sentences on the overall prompt architecture: which structural pattern the skill uses, whether it suits the skill's purpose, and the one high-leverage change that would raise the score most.]

**Quick Wins**
[The three highest-impact rewrites to apply immediately, ranked by impact.]

After the report, offer to apply the quick wins. Apply them only on the user's yes: edit the body, save it with UpdateSkill under the same id, then re-read the saved file and confirm it ends where the edited text ends.

## Output Format

The report card above is the complete output. Begin directly with the report card's title line and deliver the full report.

## Fallbacks

* **Skill not found**: list the directory ids in the skills directory (specified by the user or inferred from the environment) that are closest to the requested name and ask which one.
* **File looks truncated**: report the mechanical-integrity finding first and audit the text that exists; mark every finding near the cut as provisional.
* **Docs unreachable during the currency check**: state which claims went unchecked rather than scoring them.
* **Batch request ("audit all my skills")**: produce one report card per skill, then a one-table summary of scores and HIGH findings.

## Key Principles

* **The assessor is adversarial, not collaborative**: the goal is to find every weakness, not to validate the skill. Strengths are noted; findings are the primary output.
* **Every finding gets a rewrite**: each flagged issue carries its concrete positive-attractor replacement.
* **Negation classification is binary**: reactive correction (valid) or preemptive fencing (noise).
* **Constraints should reduce solution space, not expand evaluation space**: every constraint that forces generate → classify → suppress is a candidate for rewriting as a generative attractor.
* **Fresh context is the test condition**: treat the skill file as the only available signal and assess every instruction against that condition.
* **Severity is mechanical, not editorial**: High = wrong output on first run (including truncation, dead references, and stale API claims). Medium = inconsistent output across runs. Low = correct output with reduced elegance or extra overhead.
* **The score is honest**: a skill with three high-severity findings scores no higher than 6/10, regardless of intent.
