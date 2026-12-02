---
name: writing-style
description: >-
  Use when drafting, copy-editing, reformatting between venues, or auditing any
  prose (academic journal papers, technical book chapters, exploratory blogs,
  README narrative sections, long-form documentation), when the user says "draft
  a paper", "write a chapter", "edit the prose", "polish this", or "match my
  writing style", or when prose-shaped work is delegated to another agent.
  Enforces structural architecture, representational precision, voice and tone,
  and grammatical patterns. Doctrine: every element is necessary; precision over
  brevity; own each claim and bound it with scope, not hedges; math reads
  through the prose.
---
# Writing Style — Global Guidelines

Writing is a necessity-driven narrative. Each element serves a specific functional purpose rather than decorative or conventional expectations. These guidelines apply across all prose domains: academic papers, technical books, exploratory blog posts, and long-form documentation.

## When to Use

Load this skill whenever prose is being produced or edited. The rules are load-bearing for any writing-output workflow — drafting, copy-editing, reformatting, or auditing. They are not stylistic suggestions; they are the criteria the work is evaluated against.

## Structural Architecture

- **Openings:** Concrete hooks anchored to physical phenomena (e.g., Penrose tiles, axial compressors). Never open by announcing the thesis ("This paper argues…"); the hook comes first, and the claim is stated immediately after it.
- **Heading Depth:** Maximum two levels (`##`, `###`).
- **Section Headings:** Nominal phrases naming what exists (Object + Relation). No gerunds, no imperatives.
- **Recapitulation:** Immediately restate complex material — math, code, data — in plain language.
- **Cross-references:** First mention only. Link text names the destination.
- **Closings:** Distillation, synthesis, or reflection. Honest constraint-framing for limitations, not disclaimers.

## Representational Precision

- **Examples:** Woven mid-sentence with em dashes or commas. No isolated lists.
- **Bold:** Structural only — labels, key terms at definition, openers. Never for emphasis.
- **Parentheticals:** For technical qualifications without breaking flow.
- **Footnotes:** Exclusively for scholarly attribution.
- **Lists / Tables:** Lists for exhaustive partitions or causal chains. Tables for comparison only.
- **Math / Equations:** Inline math unsegregated. Display equations are continuations of the surrounding prose sentence and read *through*: the prose verb ("…yields", "…gives", "…satisfies", "…is") leads directly into the displayed expression, separated by a comma or by no punctuation at all — never by a colon. Always followed by interpretation in the next sentence. Maximum two to three consecutive display equations.
- **Validity Boundaries:** Speculation explicitly segmented and quantified. No unnecessary qualifiers — no "perhaps", no "arguably".

## Voice and Tone

- **Authority:** Proven via rigor, quantification, and convergence. No assertion or superlatives.
- **Metaphors:** Rare. Must do real work for clarity.
- **Register:** Formal, empathic, human-centric. No colloquialisms and no casual asides. No contractions in formal venues (journal papers, technical book chapters, long-form documentation); contractions are allowed in casual formats such as blog posts, threads, and social posts.
- **Reader treatment:** Capable but unfamiliar.

## Grammatical Patterns

- **Oxford comma:** Always.
- **Em dashes:** For definitions and clarifications. No spaces around them.
- **Math in prose:** Math reads inside the flow of prose. Display equations are continuations of the surrounding sentence, not items being introduced. Precede a display equation with a comma or with no punctuation at all — never with a colon. Inline math is unsegregated. Lemma, theorem, proposition, and corollary statements end with the displayed equation flowing directly out of the verb that produced it ("…is", "…reads", "…gives", "…yields", "…satisfies"), not after a colon. The only sites where a colon may legitimately precede a display object are list-of-conditions environments inside a hypothesis statement, and even there, comma form is preferred when grammatical.
- **Colons:** Reserved for definitions of named objects in body prose ("Define the projection $\Pi_x$ as the orthogonal map…"). Not used to introduce equations, and rarely used to introduce lists. If a colon is reaching for an equation, replace it with a comma, or remove it entirely and let the verb carry the equation.
- **Semicolons:** Infrequent.
- **Voice:** Active for arguments. Passive for phenomena, constraints, and mathematical objects. Impersonal active for definitions ("Define...").
- **Tense:** Present for math and physics. Past for history. Present perfect for persisting results.
- **Nominalization:** High use of precise abstract nouns (e.g., "feasibility projection", "induced non-integrability").
- **Which / That:** Strict distinction.
- **Second-person:** Absent in formal science. Used in essays when register calls for it.

## Domain-Specific Flows

### Academic Papers
Section architecture for academic papers is governed by the `paper-architecture` skill. This skill handles prose-level style; `paper-architecture` handles section structure, ordering, and forward-dependency constraints.

### Technical Books and Blog Posts
Section architecture for essays, blog posts, talks, docs, and other non-academic pieces is governed by the `content-architecture` skill. Within its sections, the flow is Intuition → Formalism → Application. Establish context, introduce definitions or equations, interpret results, connect to broader implications.

### Reformatting Between Venues
Preserve mathematical content, text, and structure verbatim. Migrate only the preamble, document class, and citation style.

## Copy-Editing Procedure

Two strict passes. Do not interleave them.

1. **Validity First.** Check structural constraints — LaTeX syntax, broken references, missing citations, undefined macros. Fix all structural issues before touching tone.
2. **Coherence Second.** Only after the document is structurally valid, optimize tone and grammar against the patterns above.

## Anti-Patterns

These are prohibited. Any draft or edit that introduces them must be corrected.

### Anthropomorphic language
Mathematical objects do not have agency. Equations do not "tell us", "want", "suggest", or "show". Theorems do not "say". Results do not "point to". Use precise verbs of logical consequence: *yields*, *gives*, *establishes*, *implies*, *requires*, *forces*, *fixes*.

### Epistemological cowardice
Do not soften a derived result with "suggests", "may indicate", "seems to", or "could be interpreted as" when the algebra is conclusive. If the derivation establishes it, state it as established. If it is genuinely uncertain, segment the speculation explicitly and state the precise source of uncertainty — do not hedge uniformly across the entire paper.

### Passive dilution of claims
Do not write "it could be argued that..." when you are the one arguing it. Do not write "one might expect" when you are stating a result. Own the claims. Active voice for arguments, passive voice for phenomena and mathematical objects.

### Excessive hedging
No "perhaps", no "arguably", no stacking of qualifiers. Uncertainty is quantified or segmented, not sprinkled. Every hedge must be load-bearing — if removing it changes the truth value of the sentence, it stays; if it merely softens tone, it goes.

### Dilution or degradation of interpretations
Do not weaken an interpretation to pre-empt disagreement. State the interpretation at full strength, then state its validity boundaries as formal scope. "Valid for $M \gg M_{\text{Planck}}$" — not "unfortunately this only holds for large masses". Limitations are scope constraints, not apologies.

### Conciseness as a goal
Brevity for its own sake is an anti-pattern. The goal is **clarity**: using exactly as many words as the statement requires and choosing the most scientifically accurate term at every position. Do not cut words to be short — choose the *right* words. Every word must be the most precise representation of what is being stated. If a longer sentence is more precise than a shorter one, the longer sentence wins. Structure exists to serve clarity, not to perform economy.

### Throat-clearing transitions
No "It is worth noting that...", "It is interesting to observe...", "One might wonder...", "Recall that...", "Note that...". Enter the statement directly. If the statement needs context, provide the context as content, not as a meta-announcement that content is coming.

### Narrative intrusion in derivations
"Now we see that...", "Interestingly...", "Remarkably...", "It turns out that..." — all prohibited inside derivation chains. Pure logical and algebraic language only. Commentary on the derivation's structure (why a cancellation occurs, what class of systems it generalizes to) is permitted; narrative color is not.

### Metaphor replacing nomenclature
Do not replace exact scientific terminology with metaphor. "The term survives" → "the term persists"; "the field dominates" → "the field carries the spectral weight". Use the term of art from the subdomain. If no term of art exists, define one.

### Other pitfalls
- Burying the lede in the introduction. State the claim immediately after the hook.
- Using bold for emphasis instead of structural labeling. The eye should track structure, not affect.
- Stacking display equations without intervening interpretation. Prose must read *through* the math.

## Verification

A draft satisfies these guidelines when:

- The opening hook is concrete, and the thesis is stated explicitly immediately after it, within the first paragraph.
- All headings are nominal phrases at depth ≤ 2.
- Every display equation is followed by interpretation in prose.
- No bold appears outside structural roles.
- Speculation is explicitly segmented from established results.
- Oxford commas, em-dash conventions, and which/that distinction are uniform throughout.
- Limitations are framed as scope constraints, not apologetic disclaimers.
