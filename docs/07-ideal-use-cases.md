# 07 — Ideal use cases for the Rattle programming language

← [06 — Verification chain & trust gaps](06-verification-chain-and-trust-gaps.md) · Next: [08 — Project ideas](08-project-ideas.md)

*Where Rattle shines and where it does not: ranked use cases and honest anti-use-cases for Anthropic's verified language.*

Rattle is a research preview, so "ideal use case" means: where does spending
proof effort buy the most, *given* x86-64-Linux-only, no package registry, an
incomplete stdlib, and an unmaintained toolchain? Ranked by
(correctness value × fit with what exists today) ÷ proof effort. Concrete
projects per slot are in [08](08-project-ideas.md).

## The ranking

### 1. Small, pure, high-stakes cores — parsers, codecs, arithmetic kernels

The sweet spot. Pure functions over bytes/numbers with a crisp mathematical
spec: `ensures { result ≡ specs.decode input }`, round-trip properties
(`decode (encode x) ≡ x`), range invariants. Proof effort is bounded, the
spec is the documentation, and the verified backend means the fast path
(SIMD included) is inside the theorem — upstream's verified zlib is the
existence proof, AVX-512 assembly and all. If a bug here corrupts data or
opens a security hole, proof beats tests because the input space is the
attack surface.

### 2. Money / ledger / accounting arithmetic

Saturating/checked arithmetic, rounding rules, balance invariants
(`sum debits ≡ sum credits`), no-negative-balance models. The spec is short,
the cost of an overflow or rounding bug is real money, and totality
(never panics, always terminates) is exactly the property you want. Our
[saturating-add example](../examples/01-saturating-add/README.md) is the
atom of this category.

### 3. Calendar, locale and text-normalization cores

Date rules, digit systems, normalization tables: finite, specifiable,
notoriously edge-case-ridden, and usually "obviously correct" until they
aren't. A Jalali leap-year rule or a Persian-digit range pinned by contract
([examples 03](../examples/03-fa-digit/README.md),
[04](../examples/04-jalali-leap/README.md)) shows the pattern: the contract
*is* the regression test that can never be deleted. Especially valuable for
RTL/locale logic where the bug class is silent data mangling.

### 4. Verified data-structure / algorithm kernels

Binary search, sorting with permutation postconditions (`Perm` is in the
prelude imports), ring buffers, priority queues, rate limiters. Sortedness
preconditions and hit/miss postconditions ([example 02](../examples/02-binary-search/README.md))
are the canonical shape. Effort is moderate — loop invariants are the work —
and the result is a component other code can trust by contract alone.

### 5. Agent-written code with machine-checked contracts

Rattle's stated design centre: LLMs write code, contracts state intent,
AnTT checks the proof, nobody has to trust the model's prose. The shipped
agent skills (`skills/rattle`, `skills/antt`) plus the goal-printing build
loop make this concrete today. Ideal for experimenting with "specify →
generate → prove" pipelines on small components, and for studying where
models fail at invariants vs. implementation.

### 6. Learning formal methods with a systems flavour

If Lean/Agda feel like mathematics and you want proofs attached to
Rust-shaped code, Rattle + AnTT is a uniquely direct route: contracts on
functions you would actually write, tactics that close routine goals, and a
primer-driven AnTT on-ramp that needs no 32 GiB bootstrap
([02](02-install-and-bootstrap.md), [05](05-antt-proof-assistant.md)).

### 7. Research: verified compilation, OS kernels, runtimes

Upstream names kernels/drivers/runtimes/distributed systems as the ambition,
and the x86 model boots Linux. As *research* this is ideal territory —
freestanding targets, hardware models, effect systems, liveness/constant-time
are all listed open questions. As engineering delivery it is not (below).

## Anti-use-cases (honest list)

- **Production deployment.** Unmaintained, unaudited, known holes, upstream
  explicitly says don't. Full stop.
- **Verifying untrusted or malicious code.** Also explicitly excluded;
  hostile source/build files/caches are outside the threat model.
- **Anything needing other platforms.** No ARM, no macOS/Windows, no glibc,
  no freestanding/kernel target yet. If it must run elsewhere, Rattle can't
  be the implementation language today.
- **Apps needing a rich ecosystem.** No package registry, no proc macros, no
  build scripts, stdlib missing rarer methods, can't spawn processes, no
  `mmap`/`io_uring`. Web services, GUIs, CLIs with heavy dependencies: no.
- **FFI-heavy integration.** Foreign contracts are axioms; one false axiom
  voids everything and the theorem stops at MIR. Wrapping a big C library
  gives you the *appearance* of verification with the substance removed.
- **Timing/side-channel-sensitive crypto as a guarantee.** Constant-time is
  an open question; a verified program may leak through timing. (A verified
  *functional* core of a primitive is a fine experiment — see
  [08](08-project-ideas.md) — but don't claim side-channel resistance.)
- **Large-team, long-lived codebases.** No maintenance, no contributions
  accepted, syntax/semantics may be a dead end. Bus-factor and bit-rot risk
  are maximal.
- **"Prove the whole product."** Contracts only pay where the spec is crisp.
  UI behaviour, business-rule soup, and IO-shaped logic have weak specs;
  proof effort there buys little. Verify the core, test the shell.

## The decision rule

Ask three questions. (1) Can I write the spec in AnTT shorter than the
implementation, and would I trust the spec on sight? (2) Is a bug here
expensive, silent, or security-relevant? (3) Does it fit x86-64 Linux,
Bazel, and the current stdlib without FFI? Three yeses: Rattle-shaped.
Any no: write it in Rust (or your stack), test it well, and keep the verified
core small enough to actually finish proving.

## خلاصه فارسی

رتبه‌بندی کاربردها: ۱) هسته‌های کوچک و خالصِ پرریسک مثل پارسر و کدک (zlib رسمی
نمونه‌اش است)؛ ۲) حساب پول و دفتر کل؛ ۳) تقویم و نرمال‌سازی متن و ارقام فارسی؛
۴) الگوریتم و ساختمان‌داده با قرارداد؛ ۵) کد نوشته‌شده توسط ایجنت با قرارداد
ماشین‌بررسی‌شده؛ ۶) یادگیری روش‌های صوری با طعم سیستم؛ ۷) پژوهش کامپایلر و کرنل.
ضدکاربردها: تولید و استقرار واقعی، راستی‌آزمایی کد نامطمئن، پلتفرم‌های غیر از
لینوکس x86-64، اکوسیستم غنی، FFI سنگین، و ادعای مقاومت کانال جانبی. قاعده: اگر
spec کوتاه‌تر از پیاده‌سازی است، باگ گران و خاموش است و بدون FFI جا می‌شود،
Rattle مناسب است؛ وگرنه هسته را کوچک نگه دار و بقیه را تست کن.
