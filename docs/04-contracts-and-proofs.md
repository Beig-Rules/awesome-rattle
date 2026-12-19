# 04 — Rattle contracts & proofs: requires, ensures, invariants

← [03 — Language tour](03-language-tour.md) · Next: [05 — AnTT](05-antt-proof-assistant.md)

*How Rattle contracts work: requires/ensures, proof obligations, loop invariants, models and tactics in AnTT.*

A contract states what a function assumes and what it guarantees. This chapter
is the working core of Rattle: clause syntax, how clauses see values, specs,
invariants, goals, and the loop you actually live in while proving. Sources:
upstream `rattle/docs/GUIDE.md`, `rattle/docs/REFERENCE.md`,
`skills/rattle/SKILL.md`.

## The clause table

```rattle
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
```

| Syntax | Meaning |
|---|---|
| *(no contract)* | No undefined behavior, no IO except through arguments/statics; may panic or never return |
| `requires { P }` | Each verified caller must prove `P`. Nothing checks it at run time |
| `ensures { Q }` | `Q` holds if the function returns |
| `ensures name { Q }` | Named clause — goals and callers can refer to it by name |
| `#[never_panics]` | Doesn't panic |
| `#[total]` | Doesn't panic and terminates (if no thread is starved); total code does no IO |
| `#[unconfined]` | May exit and do any IO (`println!` lives here) |
| `#![total]` / `#![never_panics]` | Crate-wide default; `#[partial]` opts one function out |

A `main` that prints must be `#[unconfined]`, so it can't be total or carry an
`ensures` — put the contract on a function it calls. Contracts can also
describe IO, locks and cancellation (upstream `tests/programs/cat`,
`counter`, `cancel`).

## How clauses see values

Clause text is an AnTT proposition; it never runs. AnTT applies functions
without parentheses — `specs.larger x y` is `specs::larger(x, y)`. In scope:
parameters by name, `result` in `ensures`, `specs` (your `specs/` library),
`types` (compiler-generated definitions for your types/constants), a prelude,
and whatever `ghost { from .. use .. };` imports.

Clauses work with **mathematical values**:

| Code | In a clause / spec |
|---|---|
| `u8`…`u64`, `usize` | `ℕ` (natural; `-` stops at 0) |
| `i32` etc. | `ℤ`, with its own operators: `x <ℤ pos 100` |
| `bool` | `Bool` — not a proposition: write `b ≡ true` |
| `Vec<T>`, `[T; N]`, `&[T]` | `List T`; `xs[i]` surfaces as `get_elem? xs i ≡ Some v` |
| `f64` | `Float` (the default tactic doesn't know it) |
| `&str`, `String`, `char` | List of bytes, and `ℕ` |
| `x: &T` | `x.now` |
| `x: &mut T` | `x.old` (before) and `x.new` (when the borrow ends) |
| `Box<T>` | Just `T` |
| enum variant / constant `K` | `types.Variant`, `types.K` |

Logic notation: `≡` equality, `≢` inequality, `×` and, `⊎` or, `→` implies.
So a push contract reads:

```rattle
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
```

⚠️ **Misleading-contract trap** (upstream threat model): a name in a clause
pattern *binds a variable*. `Some LIMIT` matches any `Some`; write
`result ≡ Some types.LIMIT`. Contracts can say less than they appear to, with
no warning — review them like code, because the proof only proves what you
actually wrote.

## Specs: the vocabulary

Clauses can't call Rattle functions, so `specs/Lib.antt` defines the
mathematical vocabulary. Upstream's `larger`:

```antt
from Prim.Native.Nat use ℕ
from native.Bool use ltb
from std.Bool use cond

abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

Rules that matter (upstream skill): write `abbrev pub` (also for recursive
definitions) so clauses can name it and tactics can see inside; a predicate's
type ends in `Type 0`; an AnTT file imports nothing by itself — not even `ℕ`
or `≡` — and missing imports are the most common error. The skill ships a
paste-this import block; our [examples](../examples/README.md) carry it
verbatim. Design specs to recurse on lists (`below limit (x ∷ rest) = …`) —
`for` loops over slices then prove almost mechanically.

## Invariants and models (contracts on types)

- **Invariant:** a `ghost` field — proof-only — that verified code keeps true
  for every value of the type. Constructors/modifiers must prove it; holders
  may assume it.
- **Model:** `impl Model` declares the mathematical value contracts see
  (`ghost Value = { ℕ }`) and how to compute it, so `ensures { result ≡ 0 }`
  can talk about a struct directly.

```rattle
#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}
```

Traits can have ghost members too; clauses go on the trait, never on an impl.

## Goals: what the compiler leaves you

For most safe code the compiler discharges memory reasoning itself and leaves
a list of **goals** — facts you must prove. The build prints each open goal
with what is known at that point. Mechanically, the compiler generates a
record type `needs.<fn>-needs` with one field per goal; a proof is a value of
that record — proving a function is like filling in a struct (upstream GUIDE,
`max` proof). You may write `?` for unfinished parts and the build prints
what it needs there.

Three ways goals get closed, in order of preference:

1. **Default tactic.** One line in `proofs/Lib.antt`:
   `pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic`, or a
   ruleset with your lemmas: `pub ruleset default_tactic = (auto, append-nil, append_assoc)`.
   Tactics (`grind`, `grind_qf`, `omega`, …) search using equalities and
   arithmetic. They do **no induction** — prove the inductive fact as a lemma
   and add it to the ruleset.
2. **`prove!` in the body.** State a fact many goals need, once:
   `prove! { left + right < 256 };` — later goals use it as `known.prove`.
   Never runs, not part of the contract.
3. **Answer one goal by hand** in `proofs/Lib.antt`, copying names exactly as
   printed (`known.requires`, `known.loop-i.invariant`, …). Never guess a
   name; a wrong field name lists them all.

**Loop invariants** live in `proofs/Invariants.antt`: a fact true every
iteration, plus a **measure** (a decreasing number) for `while`/`loop` in
total code. A loop keeps *only* what its invariant says — include bounds,
unchanged lengths, and struct invariants, or the exit goals will be unprovable
because they are, from the facts available, false. Our
[binary-search example](../examples/02-binary-search/README.md) shows the
shape and honestly marks its invariant sketch `TODO-verify`.

## The proving loop (upstream skill, condensed)

1. Write spec, code, contracts; put the default-tactic line in `proofs/Lib.antt`.
2. `bazel run //PACKAGE:NAME.dev` (add `-- --only PREFIX`); small crates check
   in seconds — run after each edit.
3. Read open goals + known facts; filter long output with
   `grep -E '^error|^    goal'`.
4. Give every loop its invariant first; then see what the tactic leaves.
5. For each remaining goal ask: *is it true from the printed facts?* If not,
   strengthen an invariant or a callee's `ensures` (callers never see bodies).
   If yes, add a lemma to the ruleset or answer that one goal.
6. Done means `bazel build` exits 0. `.dev` gives no verdict.

Expect twenty runs or more; open goals are normal. And the discipline rule,
verbatim in spirit: **never** get a pass by weakening a contract, strengthening
a `requires`, or adding `proved = False` / `unproved` / axioms unless that was
the explicit ask. If a claim can't be proved, say which goal is open and why.

## Axioms

Proofs can't use axioms by default. Classical mathematics is opt-in per crate
in `BUILD.bazel` (`axioms = ["Prim.Axiom.lem", "Prim.Axiom.ac"]` for excluded
middle and choice); dependents must list the same axioms, and verifying a
program prints each axiom's name and type. A crate can't declare its own
axioms. Foreign functions are the sharp edge: each FFI contract becomes an
axiom, one false axiom voids every guarantee including memory safety, and
`NAME.verdict.axioms` is where you audit them. See
[06](06-verification-chain-and-trust-gaps.md).

## Worked micro-example

Our [saturating-add example](../examples/01-saturating-add/README.md) is the
`max` pattern with teeth: `ensures { result ≡ specs.sat_add x y }` where
`sat_add` is `min(x + y, 4294967295)` in the spec, so overflow saturates by
proof, not by hope — and the `x + y` in the body still generates its own
no-overflow goal, discharged by the branch condition. Status: written from
upstream patterns and **compiled + proved 2026-12-19** via the unofficial rattleup toolchain (see [compile log](../research/compile-log.md)).

## خلاصه فارسی

قرارداد یعنی تابع چه فرض می‌کند (`requires`، فراخواننده باید اثباتش کند و هیچ چک
زمان اجرایی نیست) و چه تضمین می‌کند (`ensures`)؛ `#[total]` یعنی نه panic نه حلقه‌ی
بی‌نهایت. متن قرارداد گزاره‌ی AnTT است و با مقدارهای ریاضی کار می‌کند: `u32` می‌شود
`ℕ`، برش می‌شود لیست، `&mut` با `old`/`new`. واژگان قرارداد در `specs/` تعریف
می‌شود. کامپایلر بیشتر استدلال حافظه را خودش انجام می‌دهد و «هدف»ها را برای تو
می‌گذارد: اول تاکتیک پیش‌فرض (`auto`/`grind`)، بعد `prove!`، بعد اثبات دستی
تک‌هدف. حلقه‌ها invariant و measure می‌خواهند. قانون طلایی: برای سبز شدن بیلد
هرگز قرارداد را ضعیف نکن.
