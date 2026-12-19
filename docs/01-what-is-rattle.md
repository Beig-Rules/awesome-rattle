# 01 — What is the Rattle programming language? (Anthropic, contracts & proofs)

← [README](../README.md) · Next: [02 — Install & bootstrap](02-install-and-bootstrap.md)

*What is Rattle, who made it, and how does Anthropic's verified language differ from Rust, Lean and Agda?*

Rattle is a Rust-like, dependently-typed programming language released by
Anthropic on 17 December 2026 as a research preview
([anthropics/rattle](https://github.com/anthropics/rattle), Apache-2.0). Its
one-sentence pitch, from the upstream `README.md`: end-to-end verification of
general-purpose programs, "all the way down to their executable's bytes running
on the target processor" — with fast compilation and fast binaries as co-equal
goals, not afterthoughts.

> [!WARNING]
> Research preview. Not maintained, not accepting contributions, not security
> audited, not for production or for verifying untrusted code (upstream
> `README.md`). Everything in this chapter describes the design and the shipped
> artifact — not a product you can depend on.

## The three goals

Upstream states three goals, and the interesting part is that they are usually
treated as trade-offs:

1. **Correctness.** Memory safety by default, scaling up to functional
   correctness proofs of large systems, with assumptions about the environment
   stated explicitly. Functions carry `requires`/`ensures` contracts in AnTT;
   the compiler lifts them into proof obligations over MIR (its intermediate
   representation), and verified backends carry the guarantee to x86 Linux
   executables.
2. **Fast compilation.** A stated aim of 10× faster debug builds than Rust and
   under 100 ms from edit to binary in incremental mode. Note the verb: *aims*.
   Treat these as design targets, not benchmarked promises.
3. **Fast binaries.** "As expressive as Rust", suitable for kernels, drivers,
   runtimes and distributed systems, with a fully verified, self-hosted O3
   backend described as competitive with LLVM O3.

The stated motivation is worth quoting in spirit: formal verification as "a
critical technology for enabling the correct and secure development of software
when LLMs write most code", designed to scale with model intelligence — smarter
models mechanize proofs for more complex implementations. That is why the repo
ships [agent skills](../README.md) (`skills/rattle`, `skills/antt`) alongside
the compiler.

## What is actually in the repo

| Folder | Contents |
|---|---|
| `rattle/` | The language: compiler (written in Rattle), program logic, standard library, examples |
| `antt/` | AnTT, the dependent type theory / proof assistant in which contracts and proofs are written |
| `x86-model/` | A formal model of x86 processors and Linux processes, in both Lean and AnTT |
| `skills/` | Agent skills for writing Rattle and AnTT (Agent Skills format) |

The compiler is self-hosting and bootstraps from AnTT: Cargo builds AnTT, AnTT
runs a small reference compiler written in AnTT, that compiles the real
compiler, which then rebuilds itself four times, the last two builds required
to match byte for byte (upstream `rattle/README.md`). The final `rattle`
executable is **not** itself verified — it statically links AnTT and musl and
is built without checking proofs. That gap is catalogued in
[06 — Verification chain & trust gaps](06-verification-chain-and-trust-gaps.md).

## The demos (why people paid attention)

Upstream's demos are the strongest evidence for the design, so know them
precisely — including their qualifiers:

- **A verified compiler** (`rattle/examples/exprc`): a small expression language
  compiled to x86 executables; the specification is just an interpreter and the
  theorem is one line — when Linux loads and runs the emitted bytes, they print
  what the interpreter returns.
- **A verified zlib** (`rattle/examples/zlib`): decompresses whole files about
  1.5× as fast as libdeflate in their *preliminary* benchmark; three
  implementations meet the same 500-line specification, and even the inline
  AVX-512 assembly is proved.
- **A verified ray tracer** (`rattle/examples/ray_tracer`): proved from the
  physics over real numbers down to floating point, SIMD and threads; the
  specification is proven to converge to the rendering equation.
- **AnTT at scale**: nearly all of Lean's Mathlib translated and checked
  (230,000+ theorems), plus a translated proof of the Generalized Riemann
  Hypothesis — 1.4 GB of AnTT proof terms; upstream notes that proof has not
  been peer-reviewed.
- **The x86 model**: Linux boots on the model from reset to a shell on four
  processors, and full user-space applications (GCC, Python, nginx, Doom, even
  Lean checking a proof about the model while running on the model) run on it.

Read these as existence proofs for the approach, not as product claims. The
benchmarks are labelled preliminary by upstream itself.

## Rattle vs its neighbours

| | Rust | Lean / Agda | Rattle |
|---|---|---|---|
| Surface language | Systems language | Proof assistant / dependently-typed language | Rust-like systems language |
| What the type system proves | Memory + thread safety (safe code) | Whatever you state as a theorem | Memory safety by default, up to full functional correctness |
| Contracts | Documentation, `debug_assert!`, external tools (Kani, Creusot, Verus…) | Theorems about definitions | `requires`/`ensures` in AnTT, checked at build time |
| Guarantee reaches | Source-level reasoning; backend (LLVM) trusted | The proof term / kernel | Executable bytes, via verified backend + x86/Linux model |
| `unsafe` | Programmer's responsibility | n/a | Verified along with everything else (no foreign code) |
| Maturity | Production, huge ecosystem | Production for mathematics | Research preview, unmaintained, x86-64 Linux only |

Two design choices separate Rattle from "Rust + a verifier":

- **Proof obligations instead of runtime checks.** `a + b`, `a[i]`, `n as u8`
  don't panic or wrap — each creates something you must prove (no overflow, in
  bounds, fits). See [03 — Language tour](03-language-tour.md).
- **The backend is part of the theorem.** Most verifiers stop at source or IR
  semantics and trust the compiler below that. Rattle's backend must prove it
  preserves MIR semantics down to bytes, against a formal x86/Linux model.
  The trusted remainder (frontend, AnTT, the model itself) is enumerated in
  [06](06-verification-chain-and-trust-gaps.md).

Rattle also has a **Rust dialect** (`#![dialect(Rust)]` or `.rs` files):
ordinary Rust-like code where overflows panic and floats may be NaN, and the
compiler proves memory safety, often with no contracts or manual proofs
(upstream `rattle/docs/GUIDE.md`). The two dialects can call each other. That
dialect is the intended on-ramp; plain Rattle is where contracts live.

## The honest boundary

- x86-64 Linux only, no glibc; no other targets, no package registry, Bazel
  monorepo assumptions (upstream `README.md`, open questions).
- The surface language has no defined semantics yet, so lowering source → MIR
  is trusted; proofs are about MIR.
- AnTT is unverified and both AnTT and Rattle have known holes (upstream lists
  them; [06](06-verification-chain-and-trust-gaps.md) walks through them).
- A verified program can still abort by running out of stack/heap; nothing is
  claimed about time, memory usage, or side channels.
- No release binaries: you bootstrap from source (4–6 hours, 32 GiB) or you
  don't run it. [02](02-install-and-bootstrap.md) is about surviving that.

## Where to go next

- Build it (or take the AnTT-only path): [02](02-install-and-bootstrap.md)
- Read code: [03 — Language tour](03-language-tour.md), then the
  [examples](../examples/README.md)
- Understand the guarantee: [04](04-contracts-and-proofs.md) →
  [06](06-verification-chain-and-trust-gaps.md)

## خلاصه فارسی

Rattle زبان راستی‌آزمایی‌شده‌ی Anthropic است: شبیه Rust، ولی هر تابع قرارداد
(`requires`/`ensures`) دارد که در دستیار اثبات AnTT نوشته می‌شود و کامپایلر آن را
تا بایت‌های اجرایی x86 اثبات می‌کند. سه هدف دارد: درستی (correctness)، کامپایل
سریع و باینری سریع. دموهاش جدی‌اند: zlib راستی‌آزمایی‌شده سریع‌تر از libdeflate
(بنچمارک مقدماتی)، ری‌تریسر اثبات‌شده از فیزیک تا SIMD، و ترجمه‌ی تقریباً کل
Mathlib به AnTT. اما پیش‌نمایش پژوهشی است: نگهداری نمی‌شود، ممیزی امنیتی نشده،
فقط لینوکس x86-64، باینری آماده ندارد و فرانت‌اند و AnTT مورد اعتمادند نه
اثبات‌شده. فصل بعد: نصب و بوت‌استرپ.
