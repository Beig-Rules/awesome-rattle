# 11 — Rattle community & resources: docs, demos, awesome lists

← [10 — FAQ & myths](10-faq-and-myths.md) · Next: [12 — Glossary fa/en](12-glossary-fa-en.md)

*Verified Rattle resources: upstream Anthropic docs, demos, agent skills, community lists and related formal-verification work.*

Only links we verified exist (via the GitHub API against
[anthropics/rattle](https://github.com/anthropics/rattle) on 19 Dec 2026, or
cited inside upstream files we read). No invented Discords, no dead forums:
upstream is **not accepting contributions** and runs no community channels
that we could verify. If that changes, this chapter is the place to update —
with a verifiable link.

## Upstream (anthropics/rattle, Apache-2.0)

- Repository: <https://github.com/anthropics/rattle> — created 17 Dec 2026;
  no releases published at verification time.
- `README.md` — goals, demos, security considerations, open questions.
- `rattle/README.md` — building from source, bootstrapping stages, layout.
- `rattle/docs/GUIDE.md` — the language guide (start here for code).
- `rattle/docs/REFERENCE.md` — detailed rules and edge cases.
- `rattle/docs/THREAT_MODEL.md` + `THREAT_MODEL_DETAILS.md` — trusted base
  and known holes ([06](06-verification-chain-and-trust-gaps.md) summarizes).
- `rattle/docs/BY_HAND.md` — handwritten separation-logic proofs.
- `rattle/docs/MACROS.md` — macro reference.
- `rattle/RELATED_WORK.md` — RustBelt/Iris/CompCert lineage and citations.
- `antt/README.md` — AnTT overview, trusted base, slow-kernel recheck.
- `antt/docs/primer.md` (+ `primer-language/goals/tactics/pitfalls/cubes`) —
  learning AnTT.
- `antt/docs/overview.md` — checker holes and comparison with other proof
  assistants.
- `x86-model/README.md` — the formal x86/Linux model and demo applications.
- `skills/rattle/SKILL.md`, `skills/antt/SKILL.md` — agent skills
  ([09](09-complementary-tools.md)).
- `AGENTS.md` — which skill to read for which file type.

## Upstream demos & examples (in-repo)

- `rattle/examples/exprc` — verified expression-language compiler.
- `rattle/examples/zlib` — verified zlib (≈1.5× libdeflate, preliminary).
- `rattle/examples/ray_tracer` — verified ray tracer.
- `rattle/examples/chunks`, `rattle/examples/rounding` — smaller examples.
- `rattle/tests/programs/` — smaller verified programs (`cat`, `counter`,
  `cancel`, `vec`, …); `rattle/tests/outside` — using Rattle from your own
  Bazel module; `rattle/tests/dialect` — the Rust dialect.
- `antt/mathlib/` — Mathlib translation (230,000+ theorems) and the GRH proof
  translation (not peer-reviewed, per upstream).

## This project

- This guide: <https://github.com/Beig-Rules/awesome-rattle>
- Companion examples (Persian/English):
  <https://github.com/Beig-Rules/rattle-examples-fa> — the four crates in
  [`examples/`](../examples/README.md), with per-example pattern tracing.
- Author: [Beig-Rules](https://github.com/Beig-Rules).

## Background reading (cited by upstream)

Named in upstream `README.md` acknowledgments / `RELATED_WORK.md`; read the
originals there rather than trusting summaries:

- **Program logic:** Iris, RustBelt, RustBelt Meets Relaxed Memory,
  RustHornBelt, RefinedRust, Nola.
- **Semantics:** MiniRust, Miri, Interaction Trees, Choice Trees, VIP.
- **Verified compilation:** CompCert, Concurrent CompCert, Sequential
  Reasoning for Optimizing Compilers under Weak Memory Concurrency.
- **Type theory:** Cartesian cubical type theory (Angiuli et al.), higher
  inductive types (Cavallo et al.), cooltt, redtt, Agda, smalltt.
- **Tools Rattle builds on:** Rust (syntax/MIR/stdlib/Polonius), Swift
  (generics approach), LLVM (optimizations), Zig (compiler data-oriented
  design), Mimalloc (allocator).

## How to contribute (realistically)

Upstream accepts no contributions. What *is* useful:

1. **Build the examples on a 32 GiB machine** and report open goals — the
   most valuable contribution to this repo ([CONTRIBUTING](../CONTRIBUTING.md)).
2. Publish your own specs/proofs with honest status labels; link them via an
   issue here and we'll add verified links to this chapter.
3. Translate chapters or improve the Persian summaries.
4. If you find an error in this guide, open an issue citing the upstream
   file that contradicts us — every claim here is supposed to trace to one.

## خلاصه فارسی

فقط لینک‌هایی را آورده‌ایم که وجودشان را با API گیت‌هاب بررسی کرده‌ایم: ریپوی
رسمی و اسنادش (GUIDE، REFERENCE، THREAT_MODEL، پرایمر AnTT، مدل x86، اسکیل‌های
ایجنت)، دموهای داخل ریپو (exprc، zlib، ray_tracer) و پروژه‌های خودمان
(awesome-rattle و rattle-examples-fa). پروژه‌ی رسمی مشارکت نمی‌پذیرد و کانال
اجتماعی تأییدشده‌ای ندارد؛ مفیدترین کمک، بیلد کردن مثال‌ها روی ماشین ۳۲ گیگی و
گزارش هدف‌های باز است.
