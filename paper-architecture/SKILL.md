---
name: paper-architecture
description: >-
  Use when drafting, structuring, or auditing the section architecture of an
  academic journal paper: the paper as one global theorem proved through a
  locked chain of forward-dependent sections (Introduction, Preliminaries,
  Derivation, Discussion, Decomposition), with twelve structural patterns from
  the first Landauer paper as the reference implementation. Doctrine: one global
  theorem; strict forward dependency; the boxed main result up front;
  interpretation and referee arguments deferred to Discussion.
---
# Paper Architecture

The paper is one global theorem. In order to prove it, everything must be stated in a logical locked chain of inevitability. Each section after the introduction is necessary for the section that comes after it and must not require anything from further into the paper. Everything is derived or defined before use.

## When to Use

Load this skill when drafting a new paper from scratch, restructuring an existing manuscript, auditing section ordering, or evaluating whether a paper satisfies forward-dependency constraints. This skill governs *architecture* (what sections exist, what goes in them, how they depend on each other). Pair with `writing-style` for prose-level guidelines and `citation-math-verifier` for validity checks. For non-academic pieces (essays, posts, talks, docs), use `content-architecture`, which carries this architecture into general form.

## The Five-Section Structure

| Order | Section | Role | Register |
|---|---|---|---|
| 1 | **Introduction** | Map. State the question, the tool, and the main result upfront. The reader knows exactly what is coming and why it matters before a single derivation step. | Narrative — motivational but precise |
| 2 | **Preliminaries** | Imported axioms and tools used but not derived from first principles: identities, formulas, established results from the subdomains the paper works through (e.g. Smarr formula, Euler scaling). Each tool is cited, stated, and done. | Definitional — no commentary |
| 3 | **Derivation** | The proof chain. Built from first principles in order of necessity, each step depending only on preliminaries and prior derivation steps, culminating in the main result as a closed-form boxed equation. Stated objectively in the native language of whatever subdomain is active at each link of the chain. Bring in as little physical interpretation as necessary — this keeps referee arguments out of the core proof and defers them to Discussion. | Algebraic/formal — subdomain-native at each link |
| 4 | **Discussion** | Physical interpretation beyond what the derivation establishes on its own. This is where the bearing on foundational questions lives (e.g. information paradox), where the author's interpretive stance is offered (e.g. structure formation/dissolution vs thermal gradients), and where relation to related work goes — outlining the landscape and the exact point where this work falls within it. Open questions live here. | Interpretive — referee arguments belong here |
| 5 | **Decomposition** | Elaborate specific links in the derivation chain that are impactful but were not load-bearing for the main result. This is where scope opens: deeper treatment of a sub-result, connections not necessary for the core argument, seeds for follow-up papers. | Formal but exploratory |

## Binding Constraint

**Strict forward dependency.** Every section after the introduction is necessary for the one that follows it and requires nothing from later in the paper. Everything derived or defined before use. No exceptions.

## Reference Implementation

The first Landauer paper (*A Landauer Bound on Black Hole Information Processing: N_max = 2 N_BH*) follows this structure exactly and is the reference implementation. The following twelve patterns are extracted from it.

## Structural Patterns

1. **Main result boxed and stated in the Introduction.** The reader sees the boxed equation before a single derivation step. The intro is a complete map: question, tool, result, and why the result is non-trivial. It opens on the concrete hook required by `writing-style`, and the result follows immediately after the hook.

2. **Abstract mirrors the paper structure.** Result → mechanism → interpretation → generalization → implication, in the same order as the sections. The abstract is a microcosm of the full architecture.

3. **Proposition/Proof environments in Derivation.** The main result is a formal `\begin{proposition}` + `\begin{proof}` block. The derivation chain is literally a theorem.

4. **Structural commentary after the proof, not physical interpretation.** After the proof closes, comment on *why* the algebra works the way it does (e.g. a temperature entering twice through different doors and cancelling) and *what class of systems* the result generalizes to. This is meta-commentary on the proof's structure — still formal, not interpretive.

5. **No forward references in Derivation.** If something must be deferred, flag it explicitly as deferred with a section reference. The derivation never *depends* on anything ahead of it.

6. **Related work as precise differentiation, not survey.** Every cited work is distinguished from the present result by *exactly* what differs. No name-dropping. Each comparison must state what the cited work does, what the present work does, and the precise boundary between them.

7. **Remarks as explicit scope-limiters.** Use `\begin{remark}` blocks to bound the result's generality and validity. These are formal hedges that tell the referee exactly where the result stops holding and why, pre-empting the objection before it is raised.

8. **Open questions are precise and answerable.** Not "future work is needed" — each open question should be specific enough to be a paper title.

9. **Register switches at subsection boundaries.** Each link in the derivation chain is written in the native language of its subdomain (thermodynamic algebra, CFT, GR, etc.). Do not flatten into a uniform voice — switch registers at the boundary where the subdomain changes.

10. **Justification by independent convergence.** When a non-obvious choice is made, provide multiple independent reasons — a triangulation, not a single argument.

11. **Boxed equation convention.** Main results and only main results get `\boxed{}`. One per major result.

12. **Decomposition inherits the architecture.** The decomposition section runs its own mini-chain internally: state the generalized setup → derive → interpret → open questions. Same architecture, smaller scale.
