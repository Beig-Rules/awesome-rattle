# 05 — AnTT proof assistant: Rattle's cubical type theory

← [04 — Contracts & proofs](04-contracts-and-proofs.md) · Next: [06 — Verification chain & trust gaps](06-verification-chain-and-trust-gaps.md)

*AnTT explained: the proof assistant behind the Rattle programming language, its tactics, trusted base and learning path.*

AnTT (pronounced "ant") is the dependent type theory and proof assistant in
which Rattle contracts and proofs are written. You can learn it without the
Rattle compiler — it builds with Cargo in ~15 minutes / 9 GiB
([02](02-install-and-bootstrap.md)) — and for most people it is the right
place to start. Source: upstream `antt/README.md` and `antt/docs/`.

> [!WARNING]
> AnTT is also a research preview: not maintained, not accepting
> contributions, with known holes in its checker (upstream `antt/docs/overview.md`).
> The fast kernel `antt check` trusts is unverified.

## What AnTT is

- **Theory:** predicative Cartesian cubical type theory, most directly
  inspired by (Cubical) Agda and cooltt. Indexed and higher inductive types,
  univalence with computational content; classical axioms (excluded middle,
  choice) are opt-in per project.
- **Designed for agent-authored code:** implicit/instance solvers favour
  predictable algorithms over cleverness, at the cost of occasional extra
  annotations. Interactive editing via holes works, Agda-style.
- **Tactics without mutable goal state:** `rw`, `simp`, `grind`, `omega`
  (linear arithmetic) are checking/synthesis rules in a bidirectional type
  checker; they can depend on expected type and context, but unlike Lean
  there is no mutable goal state to mutate.
- **Controlled unfolding:** definitions are opaque by default (good for
  caching); `abbrev` / `unfolding` opts into transparency where tactics need
  to see inside — the mechanism behind `abbrev pub` specs in
  [04](04-contracts-and-proofs.md).
- **Scale:** parallel, declaration-level cached type checking. Cold-checking a
  translation of nearly all of Lean's Mathlib (230,000+ theorems) takes ~6
  minutes on 16 cores (preliminary). The translated Generalized Riemann
  Hypothesis proof is 1.4 GB of proof terms, checked by the same checker that
  verifies Rattle programs (and, upstream notes, not peer-reviewed).
- **Small kernel:** unlike (Cubical) Agda, AnTT has a minimal kernel that
  rechecks every term the elaborator produces.
- **Embeddable:** packaged as a Rust library; hosts can add modules, syntax or
  tactics as plugins. Hosts must build with `overflow-checks = true`, or
  wrapping arithmetic could yield proofs of `⊥`.

A taste — unordered finite collections of naturals as a higher inductive type
(upstream `antt/README.md`):

```antt
from std.Nat use add_left_comm, zero, ℕ, ◌+◌
from std.Path use refl, ◌≡◌

infixr 5 ◌∷◌
data Bag : Type 0 where
  [] : Bag
  ◌∷◌ : ℕ → Bag → Bag
  swap : (x y : ℕ) (xs : Bag) → x ∷ y ∷ xs ≡ y ∷ x ∷ xs

sum : Bag → ℕ
sum [] = zero
sum (x ∷ xs) = x + sum xs
sum (swap x y xs i) = add_left_comm x y (sum xs) i
```

Note the surface conventions you'll meet everywhere: `from M use a, b`
imports (nothing is imported by default), operators are names like `◌+◌`,
equality is `≡`, and definitions by pattern matching look like Agda.

## Tactics you'll actually use in Rattle proofs

From upstream `skills/rattle/SKILL.md` and the GUIDE:

| Tactic / tool | Job |
|---|---|
| `auto` | The default-tactic ruleset core (`Rattle.core.specs.Lemmas.Auto`) |
| `grind` / `grind_qf` | Search from equalities + arithmetic; `grind_qf` is the quantifier-free flavour used in GUIDE proofs |
| `omega` | Linear arithmetic; also proves case splits like `(i < k) ⊎ (k ≤ i)` |
| `elim … [ inl way ↦ … \| inr way ↦ … ]` | Split on a branch fact (`known.if-x-y.branch`) |
| `refl`, `ap`, `subst`, `sym`, `∙` | Path/equality plumbing from `std.Path` |
| Lemma rulesets (`with_elements`, `with_lists`, `with_powers`, `with_maps`, `lanes`, …) | Domain lemma bundles you add to `default_tactic` per goal family |

Hard limits to internalize: tactics do **no induction** (prove the lemma by
recursion, then add it to the ruleset); if `grind` hits its limit that says
nothing about the goal — cut it into typed `let step : a ≡ b = grind_qf only (…)` steps;
if `grind_qf`/`omega` prints counterexample values, read them — real values
mean a bug or weak invariant, impossible ones mean a missing fact.

## Trusted base (read this before trusting a green check)

`antt check` trusts: the fast kernel, the serializer and code passing terms to
it, any cache from previous runs, enabled native extensions, the third-party
crates `libc`, `num-bigint`, `mimalloc`, and the Rust toolchain — plus the
elaborator turning your source into the statement you *intended* (upstream
`antt/README.md`).

There is also a **slow kernel**, verified via Aeneas in the sense that the
axiom-free definitions its rules accept, as translated to Lean, have a model
(so no proof of false) — the proof doesn't cover code around the rules and
has not been published. For an important theorem, upstream's recipe is a
fresh-cache recheck with the slow kernel:

```sh
export ANTT_CACHE_DIR=$(mktemp -d)
antt check src
antt-core --show NAME $ANTT_CACHE_DIR   # e.g. std.Nat.add_comm
```

`antt-core` rechecks the core terms and prints the elaborated type's transitive
closure so you can confirm it matches the intended statement. Native
extensions/axioms must be passed explicitly (`--allow-native-ext`,
`--allow-axioms`). This fresh-cache discipline also defends against the
stale-cache hole catalogued in [06](06-verification-chain-and-trust-gaps.md).

## Learning path

1. Build AnTT alone ([02, Path B](02-install-and-bootstrap.md)).
2. Read `antt/docs/primer.md` (with `primer-language`, `primer-goals`,
   `primer-tactics`, `primer-pitfalls`, `primer-cubes` alongside).
3. Write specs before proofs: model one small function mathematically
   (`abbrev pub`, recursion on lists) and prove two or three lemmas about it
   by induction + `grind`. Our [examples' `specs/`](../examples/README.md)
   are minimal templates.
4. Then read `skills/antt/SKILL.md` — it is written for agents, but it is also
   the densest accurate summary of idiomatic AnTT.
5. Only then bootstrap Rattle and connect contracts to code
   ([04](04-contracts-and-proofs.md)).

Editor support: `antt lsp` provides a language server; `antt/editors/` has
grammars. See [09](09-complementary-tools.md#editor-setup).

## خلاصه فارسی

AnTT (خوانده می‌شود «اَنت») دستیار اثباتی است که قراردادها و اثبات‌های Rattle در آن
نوشته می‌شوند: نظریه‌ی تایپ مکعبی دکارتی، شبیه Agda، با تایپ‌های استقرایی مرتبه‌ی
بالا و تاکتیک‌هایی مثل `grind` و `omega` بدون وضعیت هدفِ قابل‌تغییر. مقیاسش جدی
است (تقریباً کل Mathlib در حدود ۶ دقیقه روی ۱۶ هسته بررسی می‌شود) و کرنل کوچکی
دارد که هر ترم را دوباره چک می‌کند؛ یک کرنل کندِ راستی‌آزمایی‌شده هم هست برای
بازبینی نهایی با کش تازه. اما خودش راستی‌آزمایی نشده و حفره‌های شناخته‌شده دارد.
مسیر یادگیری: اول AnTT تنها (۱۵ دقیقه بیلد)، پرایمر رسمی، نوشتن spec و لم‌های
کوچک، بعد بوت‌استرپ Rattle.
