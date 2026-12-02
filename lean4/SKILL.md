---
name: lean4
description: >-
  Use when writing, checking, or debugging Lean 4 code: formal proofs of
  mathematical theorems (number theory, algebra, analysis, combinatorics),
  Mathlib-backed formalization, tactic proofs with
  simp/omega/grind/decide/bv_decide, verified functional programs, dependent
  types (Fin, Vector, Subtype), type classes, monadic IO, Lake projects, and
  metaprogramming (macros, custom tactics, elaborators). Not for plain scripting
  or numerics where unverified Python would do. Doctrine: propositions are types
  and proofs are terms; the kernel is the only trust boundary; elaborate, then
  check; use tactic mode for proofs and term mode for programs; choose the
  tactic by proof structure, and know which tactics are core and which are
  Mathlib; never leave sorry in final code, and prove it with #print axioms and
  a clean compile.
---
# Lean 4 — Theorem Prover and Functional Programming Language

Checked against Lean 4.36.0 (stable as of Nov 2026); Mathlib `master` tracks the next release candidate. Lean moves fast — names in core and Mathlib get renamed between monthly releases, so trust the compiler over this file when they disagree.

## Setup on the box

```bash
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain stable
export PATH="$HOME/.elan/bin:$PATH"
lean --version
lean MyFile.lean               # check one core-only file (no Mathlib) — fast
lake new myproj math           # new project depending on Mathlib
cd myproj && lake exe cache get && lake build   # fetch prebuilt Mathlib .olean files (several GB) — never build Mathlib from source
```

Core-only files check in about a second; anything importing Mathlib needs a Lake project and the cache.

## When to Use

- Formal proof of mathematical theorems (number theory, algebra, analysis, topology, combinatorics).
- Verified software — programs with machine-checked correctness guarantees.
- Tactic-driven interactive proof development with rich automation (`simp`, `omega`, `grind`, `decide`, `bv_decide`).
- Type class–based polymorphism and algebraic hierarchy (Mathlib structures: `Group`, `Ring`, `Field`, `TopologicalSpace`, …).
- Metaprogramming — custom tactics, syntax extensions, elaborators, macros.
- Dependent type programming — indexed families, `Fin n`, `Vector α n`, refinement via `Subtype`.
- Formalization projects using Mathlib4.

Do **not** load this skill for general-purpose scripting, data science, or tasks where unverified Python/Julia would suffice.

---

## Doctrine — the five rules

1. **Propositions are types; proofs are terms.** Every theorem statement is a type in `Prop`. A proof is a term that inhabits it. The kernel checks this term independently — bugs in tactics produce confusing errors, never unsound proofs.
2. **The kernel is the sole trust boundary.** Elaboration, macro expansion, and tactic execution all produce core terms checked by a minimal kernel (Calculus of Constructions + inductive types + quotient types + proof irrelevance). External checkers (`lean4lean`, `nanoda_lib`) can re-verify `.olean` files.
3. **Elaborate then check.** Lean parses → expands macros → elaborates (unification, type class synthesis, tactic execution) → kernel-checks each declaration. Recursive definitions are compiled to recursors for the kernel but kept as-is for the compiler.
4. **Choose the tactic by proof structure.** Don't reach for `simp` on everything. Use `exact`/`apply` for direct proof terms, `intro`/`intros` for ∀/→, `cases`/`induction` for inductive elimination, `rw` for rewriting, `simp` for equational simplification, `omega` for linear arithmetic over `Nat`/`Int`, `grind` for SMT-style automation, `decide` for decidable propositions, `bv_decide` for bitvector SAT.
5. **Never leave `sorry` in final code.** `sorry` is a debugging placeholder that introduces `sorryAx` — use `#print axioms` to verify no `sorry` leaks into final theorems.

---

## Core Type Theory

Lean's kernel implements a Calculus of Constructions with:

- **Full dependent types** — types can depend on terms.
- **Inductive types** — including mutual and nested recursion.
- **Impredicative `Prop`** — the universe of propositions; `∀ (α : Type), α → α : Prop` is well-typed.
- **Proof irrelevance** — any two proofs of the same `Prop` are definitionally equal.
- **Predicative universe hierarchy** — `Type 0 : Type 1 : Type 2 : …`, non-cumulative.
- **Universe polymorphism** — definitions can be parameterized over universe levels.
- **Quotient types** with a definitional computation rule.
- **Propositional function extensionality** — `funext`.
- **Definitional η-equality** for functions and structures.

### Universe structure

```lean
-- Prop : Type 0, Type 0 : Type 1, Type 1 : Type 2, ...
-- Prop is impredicative: ∀ (α : Type u), P α : Prop
-- Type is predicative: ∀ (α : Type u), F α : Type (max u v)
#check (Prop : Type 0)
#check (Type 0 : Type 1)
```

### Standard axioms

Lean uses three standard axioms (shown via `#print axioms`):

| Axiom | Purpose |
|---|---|
| `propext` | Propositional extensionality: `(p ↔ q) → p = q` |
| `Quot.sound` | Quotient soundness: equivalent elements are equal in the quotient |
| `Classical.choice` | Nonconstructive choice (used by `Classical.em`, `Decidable` instances from `open Classical`) |

---

## Basic Types

| Type | Description |
|---|---|
| `Nat` | Natural numbers (kernel-supported, GMP-backed at runtime) |
| `Int` | Integers |
| `Fin n` | `{i : Nat // i < n}` — finite naturals |
| `UInt8`..`UInt64`, `USize` | Fixed-precision, bitvector-backed |
| `BitVec w` | Bitvectors of width `w` |
| `Float` | IEEE 754 double |
| `Char`, `String` | Unicode character, UTF-8 string |
| `Bool` | `true \| false` |
| `Unit` | Single-element type `()` |
| `Empty` | Zero-element type |
| `Option α` | `none \| some a` |
| `List α` | Linked list |
| `Array α` | Dynamic array (packed, O(1) amortized push, reference-counted) |
| `Prod α β` | Pair `(a, b)` |
| `Sum α β` | `Sum.inl a \| Sum.inr b` |
| `Subtype p` | `{ x : α // p x }` — refinement type |
| `Thunk α` | Lazy computation |

### Arrays vs Lists

Prefer `Array` for performance-critical code — packed memory, O(1) indexed access, in-place mutation when reference count is 1. `List` for pattern matching and inductive reasoning.

```lean
-- Array literal and operations
let a : Array Nat := #[1, 2, 3]
a[0]          -- 1 (bounds checked via Decidable proof or get_elem_tactic)
a.push 4      -- #[1, 2, 3, 4]
a.size        -- 3
a.map (· + 1) -- #[2, 3, 4]
```

---

## Definitions and Functions

```lean
-- Simple definition
def double (n : Nat) : Nat := 2 * n

-- Pattern matching
def fib : Nat → Nat
  | 0 => 0
  | 1 => 1
  | n + 2 => fib (n + 1) + fib n

-- Where clause
def bmi (h w : Float) : String :=
  let b := w / (h * h)
  if b < 18.5 then "underweight"
  else if b < 25.0 then "normal"
  else "overweight"

-- Well-founded recursion: name the hypothesis with `if h :` so the
-- decreasing proof can use it; `a % b < b` needs `b ≠ 0`
def gcd (a b : Nat) : Nat :=
  if h : b = 0 then a else gcd b (a % b)
termination_by b
decreasing_by exact Nat.mod_lt _ (Nat.pos_of_ne_zero h)
```

### Structural vs Well-Founded Recursion

- **Structural recursion**: argument decreases structurally on an inductive type. Compiled to recursors. Definitionally unfolds.
- **Well-founded recursion**: requires `termination_by` specifying a measure. Compiled via `WellFounded.fix`. Equational lemmas hold propositionally, not definitionally — use `simp [functionName]` or `unfold functionName`.
- **`partial`**: no termination proof required; function is opaque to the kernel (can't reason about it in proofs).

---

## Inductive Types and Structures

```lean
-- Enumeration
inductive Color where
  | red | green | blue

-- Parameterized
inductive MyList (α : Type) where
  | nil  : MyList α
  | cons : α → MyList α → MyList α

-- Indexed family
inductive Vec (α : Type) : Nat → Type where
  | nil  : Vec α 0
  | cons : α → Vec α n → Vec α (n + 1)

-- Structure (single-constructor inductive with projections)
structure Point where
  x : Float
  y : Float
  deriving Repr

-- Structure extension
structure ColorPoint extends Point where
  color : Color
```

### Deriving

```lean
-- Automatically derive instances
inductive Shape where
  | circle | square | triangle
  deriving Repr, BEq, Hashable, Inhabited, DecidableEq
```

---

## Type Classes

```lean
-- Declaration (core already has `Add`; use a fresh name in real code)
class MyAdd (α : Type) where
  add : α → α → α

-- Instance
instance : MyAdd Nat where
  add := Nat.add

-- Using type classes
def double' [MyAdd α] (x : α) : α := MyAdd.add x x

-- Extending
class MyMonoid (α : Type) extends MyAdd α where
  zero : α

-- Instance synthesis: Lean searches for instances automatically
-- Instance priority: later-declared instances have higher priority
-- Use @[default_instance] for fallback instances
```

### Core type class hierarchy

```
Functor → Applicative → Monad → MonadLift, MonadExcept, MonadState, ...
                      → Alternative
BEq, Hashable, Ord, Repr, ToString, Inhabited, DecidableEq, ...
HAdd, HMul, HSub, HDiv, HPow, ...  (heterogeneous arithmetic)
OfNat (natural number literal overloading)
Coe (automatic coercion)
```

---

## Monads and `do` Notation

```lean
-- Monad class: pure + bind
-- do notation desugars to bind chains

def greet : IO Unit := do
  IO.println "What is your name?"
  let name ← (← IO.getStdin).getLine
  IO.println s!"Hello, {name.trimAscii}!"   -- `String.trim` no longer exists

-- Option monad
def safeDivide (a b : Nat) : Option Nat := do
  if b == 0 then failure
  return a / b

-- State monad
def count : StateM Nat Unit := do
  let n ← get
  set (n + 1)

-- Except monad
def parseNat (s : String) : Except String Nat := do
  match s.toNat? with
  | some n => pure n
  | none => throw s!"Not a number: {s}"

-- Mutable variables in do blocks
def sum (xs : List Nat) : Nat := Id.run do
  let mut total := 0
  for x in xs do
    total := total + x
  return total
```

### Key monadic types

| Type | Purpose |
|---|---|
| `IO α` | Side-effecting computation |
| `Option α` | Partiality (failure = `none`) |
| `Except ε α` | Errors with payload |
| `StateM σ α` | Mutable state |
| `ReaderM ρ α` | Read-only environment |
| `Id α` | Identity monad (pure computation with `do` syntax) |

---

## Propositions and Proofs

```lean
-- Propositions as types
theorem add_comm (a b : Nat) : a + b = b + a := Nat.add_comm a b

-- Term-mode proof
theorem and_swap (p q : Prop) (h : p ∧ q) : q ∧ p :=
  ⟨h.2, h.1⟩

-- Tactic-mode proof
theorem add_zero (n : Nat) : n + 0 = n := by
  simp

-- Mixed: term mode with tactic holes
theorem foo : 1 + 1 = 2 := by rfl
```

### Logical connectives

| Lean | Logic | Introduction | Elimination |
|---|---|---|---|
| `True` | ⊤ | `trivial` | — |
| `False` | ⊥ | impossible | `False.elim`, `contradiction` |
| `p ∧ q` | conjunction | `⟨hp, hq⟩`, `And.intro` | `h.1`/`h.2`, `obtain ⟨hp,hq⟩ := h` |
| `p ∨ q` | disjunction | `Or.inl`/`Or.inr`, `left`/`right` | `cases h`, `rcases` |
| `p → q` | implication | `fun h => ...`, `intro h` | `apply`, function application |
| `¬p` | negation (`p → False`) | `intro h; ...` | `contradiction`, `absurd` |
| `∀ x, P x` | universal | `intro x`, `fun x => ...` | `apply`, `specialize` |
| `∃ x, P x` | existential | `⟨witness, proof⟩`, `exists w` | `obtain ⟨x, hx⟩ := h` |
| `p ↔ q` | iff | `⟨mp, mpr⟩`, `Iff.intro` | `h.mp`, `h.mpr`, `rw [h]` |
| `a = b` | equality | `rfl`, `Eq.refl` | `rw`, `subst`, `calc` |

---

## Tactic Reference — Choose by Proof Structure

### Foundational

| Tactic | When to use |
|---|---|
| `exact e` | Close goal with term `e` of matching type |
| `apply e` | Match goal against conclusion of `e`, generate subgoals for premises |
| `intro h` / `intros` | Introduce ∀-bound variable or implication hypothesis |
| `assumption` | Close goal using a hypothesis of matching type |
| `constructor` | Apply first matching constructor of inductive type |
| `left` / `right` | Choose disjunct for `∨` goals |
| `exists e` | Provide witness for `∃` goal |
| `refine e` | Like `exact` but named holes `?x` become subgoals |

### Rewriting and simplification

| Tactic | When to use |
|---|---|
| `rfl` | Close `x = x` or any reflexive relation |
| `rw [h]` / `rw [← h]` | Rewrite using equality `h` (left-to-right / right-to-left) |
| `simp [lemmas]` | Simplify using `@[simp]` lemmas + given lemmas |
| `simp only [lemmas]` | Simplify using only the listed lemmas (reproducible) |
| `simp?` | Suggest a minimal `simp only` call |
| `simp_all` | Simplify all hypotheses and goal iteratively |
| `norm_cast` | Normalize coercions/casts |
| `push_cast` | Push casts inward |
| `unfold f` | Unfold definition `f` one level |
| `grobner` | Polynomial equalities over commutative rings (core; uses `grind`'s ring solver) |
| `ring` | Commutative-ring normalization — **Mathlib** (`import Mathlib.Tactic.Ring`), not core |

### Case analysis and induction

| Tactic | When to use |
|---|---|
| `cases h` | Case split on `h` (inductive type) |
| `rcases h with ⟨a, b⟩ \| c` | Recursive case split with pattern |
| `obtain ⟨x, hx⟩ := h` | `have` + `rcases` in one step |
| `induction n with \| zero => ... \| succ n ih => ...` | Structural induction |
| `fun_induction f x` | Induction following the recursion pattern of `f` |
| `split` | Case split on `if`/`match` in goal |
| `by_cases h : p` | Classical case split on proposition `p` |

### Automation

| Tactic | When to use |
|---|---|
| `omega` | Linear arithmetic over `Nat`/`Int` |
| `decide` | Decidable propositions (reduces `Decidable` instance) |
| `native_decide` | Like `decide` but uses compiled code (trusts compiler) |
| `grind` | SMT-style: congruence closure + E-matching + LIA + ring solver |
| `grind?` | Like `grind` but suggests minimal `grind only` |
| `lia` | Linear integer arithmetic (thin wrapper around `grind`) |
| `bv_decide` | Bitvector/Bool goals via the bundled CaDiCaL SAT solver — needs `import Std.Tactic.BVDecide` |
| `bv_omega` | `omega` with bitvector preprocessing |
| `norm_num` | Numeric normalization — **Mathlib** |
| `cbv` | Call-by-value evaluation (works with well-founded recursion) |
| `decide_cbv` | `decide` via call-by-value (handles well-founded recursion) |

### Goal management

| Tactic | When to use |
|---|---|
| `show T` | Restate goal as `T` (must be defeq) |
| `change T` | Change goal to `T` (must be definitionally equal) |
| `suffices h : T from ...` | Backward reasoning |
| `have h : T := ...` | Introduce intermediate lemma |
| `calc` | Step-wise reasoning over transitive relations |
| `conv => ...` | Targeted rewriting within specific subterms |
| `ext` | Apply extensionality lemmas (`@[ext]`) |
| `funext` | Function extensionality |
| `congr` | Congruence (recursive) |

### Search

| Tactic | When to use |
|---|---|
| `exact?` | Search library for a closing term |
| `apply?` | Search for applicable lemma |
| `rw?` | Search for applicable rewrite |

### `grind` details

`grind` is Lean's SMT-inspired tactic combining:
- **Congruence closure** for equality reasoning
- **E-matching** for theorem application (controlled via `@[grind =]`, `@[grind →]`, `@[grind ←]`, `@[grind]`)
- **Linear integer arithmetic** (LIA) for `Nat`/`Int`/`UInt` inequalities and divisibility
- **Ring solver** for polynomial equalities over commutative rings/fields
- **Case splitting** on `if`/`match`/implications

```lean
-- E-matching: tag lemmas for grind
def f (x : Nat) := x + 1
def g (x : Nat) := x - 1
@[grind =] theorem gf (x : Nat) : g (f x) = x := by simp [f, g]
example (x : Nat) : g (f x) = x := by grind

-- Options
grind (splits := 10)      -- limit case-split depth
grind (ematch := 5)        -- limit E-matching rounds
grind (gen := 3)           -- limit generation counter
grind -lia                 -- disable LIA solver
grind +splitImp            -- split on propositional implications
grind [myLemma]            -- add lemma for E-matching
grind only [myLemma]       -- only use listed lemmas
```

---

## `calc` Proofs

```lean
-- Step-wise reasoning with transitive relations
example (a b c : Nat) (h1 : a ≤ b) (h2 : b < c) : a < c :=
  calc a ≤ b := h1
    _ < c := h2

-- Works with any relation that has Trans instances
example (x y z : Int) (h1 : x = y) (h2 : y ≤ z) : x ≤ z :=
  calc x = y := h1
    _ ≤ z := h2
```

---

## Notation and Syntax Extension

```lean
-- Custom notation
notation "⟪" a ", " b "⟫" => (a, b)

-- Infix operator
infixl:65 " +! " => fun a b => a + b + 1

-- Macro (syntax transformation)
macro "trivially" : tactic => `(tactic| first | rfl | simp | omega | decide)

-- Syntax category extension
syntax "myIf" term "myThen" term "myElse" term : term
macro_rules
  | `(myIf $c myThen $t myElse $e) => `(if $c then $t else $e)
```

---

## Metaprogramming

Lean 4 is self-hosted — tactics, elaborators, and macros are written in Lean itself.

### Key monads

| Monad | Purpose |
|---|---|
| `CoreM` | Access to environment, options, name generation |
| `MetaM` | Metavariable creation, unification, type inference |
| `TermElabM` | Term elaboration (extends `MetaM`) |
| `TacticM` | Tactic execution (extends `TermElabM`) |
| `CommandElabM` | Command elaboration |
| `MacroM` | Macro expansion |

### Key operations

```lean
-- Extract main goal
let goal ← Lean.Elab.Tactic.getMainGoal
-- Extract goal type
let goalType ← Lean.Elab.Tactic.getMainTarget
-- Extract local context
let lctx ← Lean.MonadLCtx.getLCtx
-- Infer type of expression
let exprType ← Lean.Meta.inferType expr
-- Check definitional equality
let isEq ← Lean.Meta.isDefEq e1 e2
-- Close goal with expression (first arg names the tactic for error messages)
Lean.Elab.Tactic.closeMainGoal `myTactic expr
```

---

## Project Structure — Lake

```lean
-- lakefile.lean
import Lake
open Lake DSL

package myProject where
  leanOptions := #[⟨`autoImplicit, false⟩]
  -- `lake init` / `lake new` now write lakefile.toml by default;
  -- use `lake new myProject lib.lean` (or `math.lean`) for a lakefile.lean

@[default_target]
lean_lib MyLib where
  srcDir := "src"

lean_exe myExe where
  root := `Main

-- Pin a tag that matches your lean-toolchain (e.g. "v4.36.0"), not "master"
require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.36.0"
```

### Commands

```bash
lake new myProject            # Create project in a new dir (`lake init` = current dir)
lake new myProject math       # ... with Mathlib dependency
lake exe cache get            # Download prebuilt Mathlib .oleans (Mathlib projects)
lake build                    # Build all targets
lake exe myExe                # Build and run executable
lake update                   # Update dependencies (then `lake exe cache get` again)
lake env printenv LEAN_PATH   # Show search paths
lake env lean MyFile.lean     # Check one file with the project's dependencies
```

---

## Interacting with Lean

```lean
-- Evaluate expression
#eval 2 + 3                    -- 5
#eval (List.range 10).filter (· % 2 == 0)

-- Check type
#check Nat.add_comm            -- ∀ (n m : Nat), n + m = m + n
#check @List.map               -- {α β : Type} → (α → β) → List α → List β

-- Print definition
#print Nat.add

-- Print axioms used
#print axioms myTheorem        -- check for sorryAx

-- Search
#check @Nat.lt_of_lt_of_le    -- find by name
example : ... := by exact?     -- search by type
```

---

## Common Patterns

### Proof by contradiction

```lean
theorem not_all_zero (f : Nat → Nat) (h : ∀ n, f n = 0) (hf : f 42 ≠ 0) : False :=
  hf (h 42)

-- Core: Classical.byContradiction
example (p : Prop) (h : ¬¬p) : p := by
  apply Classical.byContradiction
  intro hnp
  exact h hnp

-- Mathlib (or Batteries) adds `by_contra`
-- example (p : Prop) (h : ¬¬p) : p := by
--   by_contra hnp
--   exact h hnp
```

### Working with `Decidable`

```lean
-- if-then-else requires Decidable
#check @ite  -- (c : Prop) → [Decidable c] → α → α → α

-- DecidableEq for equality: usually just derive it
inductive MyType where
  | a | b
  deriving DecidableEq

-- Classical choice for nonconstructive witnesses
noncomputable def choose {α : Type} {P : α → Prop} (h : ∃ x, P x) : { x // P x } :=
  ⟨Classical.choose h, Classical.choose_spec h⟩
```

### `Fin` and bounded indexing

```lean
-- Safe array indexing
def safeGet (a : Array α) (i : Fin a.size) : α := a[i]

-- Fin arithmetic
example : (3 : Fin 5) + 4 = 2 := by decide
```

---

## Pitfalls

- **`==` vs `=`**: `==` is `BEq` (boolean, computational); `=` is `Eq` (propositional, for proofs). Don't confuse them.
- **`Nat` subtraction truncates**: `3 - 5 = 0` for `Nat`. Use `Int` if negative results are needed.
- **Definitional vs propositional equality**: well-founded recursive functions don't reduce definitionally — use `simp [f]`, `unfold f`, or `cbv` instead of `rfl`.
- **Universe issues**: `Type` is shorthand for `Type 0`. Polymorphic definitions need `universe u` or explicit `Type u`.
- **Auto-implicit**: Lean 4 auto-introduces free variables as implicit parameters. Disable with `set_option autoImplicit false` for precision.
- **Tactic hygiene**: `intros` introduces hygienic (inaccessible) names. Use `intro h` with explicit names, or `rename_i` / `next` / `case` to access generated names.
- **`simp` fragility**: `simp` can change behavior across Lean/Mathlib versions. Prefer `simp only [specific_lemmas]` in library code.
- **Instance diamonds**: Multiple paths to the same type class can create diamonds. Use `extends` carefully and rely on `outParam` to guide synthesis.
- **`sorry` leaks**: Always check `#print axioms myTheorem` — `sorryAx` means incomplete proof.
- **`partial` functions are opaque**: You cannot prove properties about `partial` functions. Use `termination_by` + `decreasing_by` instead.
- **Core vs Mathlib tactics**: `ring`, `linarith`, `nlinarith`, `positivity`, `norm_num`, `field_simp`, `by_contra`, `push_neg`, `group`, `aesop` come from Mathlib/Batteries/Aesop, not core. In a core-only file use `omega`, `grind`, `lia`, `grobner`, `decide`, `simp`.
- **Name churn**: core and Mathlib rename lemmas and functions often (e.g. `String.trim` → `String.trimAscii`). If a name is unknown, `#check` neighbours, use `exact?`, or search the API docs for the toolchain you're on.
- **Float is not verified**: `Float` operations are opaque to the kernel. You can compute with them but not prove things about them.

---

## Mathlib Patterns

When using Mathlib (`require mathlib from git ...`):

```lean
import Mathlib.Tactic           -- All tactics
import Mathlib.Data.Nat.Basic   -- Nat lemmas
import Mathlib.Algebra.Group.Basic  -- Group theory

-- Mathlib uses dot notation extensively
example (G : Type) [Group G] (a b : G) : a * b * b⁻¹ = a := by
  group   -- Mathlib's group tactic

-- Mathlib naming convention: Theorem names follow the pattern
-- Namespace.operation_property
-- e.g., Nat.add_comm, List.map_map, Set.mem_union
```

### Finding lemmas in Mathlib

```lean
-- By exact search
example : ... := by exact?

-- By name pattern (in editor: Ctrl+P, type lemma name)
#check Nat.add_comm
#check List.filter_map

-- By rewrite search
example : ... := by rw?
```

---

## Verification Discipline

| What | How to verify |
|---|---|
| Theorem correctness | `#print axioms myThm` — no `sorryAx` |
| No `sorry` in project | `lake build` with no warnings |
| Definition termination | `termination_by` + `decreasing_by` (auto or manual) |
| Tactic proof stability | Use `simp only`, not bare `simp`; pin Mathlib version |
| Numeric computation | `#eval` for runtime; `decide`/`decide_cbv` for proof; `native_decide` only when you accept trusting the compiler |
| Axiom usage | `#print axioms` — expect only `propext`, `Quot.sound`, `Classical.choice`. `native_decide` shows up as an extra auxiliary axiom (named like `thm._native.native_decide.ax_1_1`); `sorryAx` means a hole |
| A single file compiles | `lean File.lean` (core-only) or `lake env lean File.lean` (project) — exit code 0, no `declaration uses 'sorry'` warning |

---

## Reference Sources

- Language Reference: https://lean-lang.org/doc/reference/latest/
- Functional Programming in Lean: https://lean-lang.org/functional_programming_in_lean/
- Theorem Proving in Lean 4: https://lean-lang.org/theorem_proving_in_lean4/
- Mathlib4 docs: https://leanprover-community.github.io/mathlib4_docs/
- Metaprogramming book: https://leanprover-community.github.io/lean4-metaprogramming-book/
- API Reference: https://lean-lang.org/doc/api/
- Lean 4 repo: https://github.com/leanprover/lean4
