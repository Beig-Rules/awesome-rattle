# 10 — Rattle FAQ & myths: production-ready? bug-free?

← [09 — Complementary tools](09-complementary-tools.md) · Next: [11 — Community & resources](11-community-and-resources.md)

*Rattle programming language FAQ: is it production-ready, does verified mean bug-free, and other common traps.*

Short answers first, then the nuance. Sources: upstream `README.md`,
`rattle/README.md`, `rattle/docs/GUIDE.md`, `rattle/docs/THREAT_MODEL.md`.

## "Is Rattle production-ready?"

No. Research preview, not maintained, not accepting contributions, not
security audited, known holes, x86-64 Linux only, no binaries. Upstream says
do not use it for production or for verifying untrusted code. Anyone telling
you otherwise is selling something.

## "Verified means bug-free, right?"

Verified means: the executable provably meets `main`'s contract, with no
undefined behavior, *assuming* the trusted base (AnTT, frontend lowering,
MIR semantics, x86/Linux model, driver, Bazel/caches) is correct. It does
not mean your contract captured your intent, that the program won't run out
of stack/heap, that it's fast, or that it doesn't leak through timing.
A weak contract, perfectly proved, is a perfectly proved weak guarantee.
See [06](06-verification-chain-and-trust-gaps.md).

## Myth: "Anthropic shipped a Rust replacement."

Rattle is Rust-*like* — syntax, type system, MIR and stdlib follow Rust, the
borrow checker follows Polonius — but it is a research artifact about
verification at scale, explicitly unmaintained. There is no migration path,
package registry, or ecosystem story. The interesting claim is narrower and
stronger: contracts + verified backend + agent-authored proofs can coexist
with O3-class performance (zlib/ray-tracer demos, preliminary benchmarks).

## "Why does building take 4–6 hours and 32 GiB?"

Because there is no prebuilt compiler to trust: AnTT (built by Cargo) runs a
reference compiler written in AnTT, which compiles the real compiler, which
rebuilds itself four times with byte-identical final builds. You are paying
for a from-source bootstrap of a self-hosted verified toolchain. The
AnTT-only path (~15 min, 9 GiB) is the cheap on-ramp
([02](02-install-and-bootstrap.md)).

## "Can I just download a binary / use it on my Mac / ARM?"

No binaries are published; x86-64 Linux with AVX2 only; the machine model
assumes x86-64-v3. macOS/Windows/ARM are not targets. (AnTT alone is only
extensively tested on x86-64 Linux too.)

## "Does `unsafe` break the guarantee?"

Not by itself: `unsafe` blocks are verified with everything else, and a
verified program without foreign code has no undefined behavior. The catch
is effort — raw pointers need handwritten separation-logic proofs. Foreign
code (FFI) is the real break: its contract becomes an axiom, one false axiom
voids everything, and the theorem stops at MIR.

## "What about panics, overflow, out-of-bounds?"

In plain Rattle those aren't runtime events; they're proof obligations.
`a + b` requires proving no overflow, `a[i]` proving `i` in bounds, float
ops proving non-NaN. `#[total]` adds termination + never-panics. Panics that
do exist abort the process (`SIGILL`, no unwinding). In the Rust dialect,
overflow/bounds panic as in Rust, and only memory safety is proved.

## Myth: "The AI writes the proof, so I don't need to understand it."

The design goal is that you trust a program *without reading its proofs* —
but you must still review its **contracts and specs**, including imported
`lemmas/`. Misleading contracts (`Some LIMIT` binding a variable) prove
less than they appear to. Agent skills make generation fluent; they don't
transfer the specification responsibility. See
[09](09-complementary-tools.md#agent-skills-claude-cursor-any-agent-skills-tool).

## "Is AnTT just Lean/Agda with a new name?"

No: Cartesian cubical type theory (Agda/cooltt lineage), higher inductive
types, univalence with computational content, tactics as bidirectional
checking rules with no mutable goal state, controlled unfolding, a small
rechecking kernel, and declaration-level parallel caching that checks a
Mathlib translation in minutes. It also has known checker holes and an
unverified fast kernel — the slow-kernel recheck is the mitigation
([05](05-antt-proof-assistant.md)).

## "Can I prove my existing Rust crate?"

Partially, via the Rust dialect: `.rs`/dialect code gets memory-safety proofs
often without contracts. Functional correctness requires rewriting the core
as plain Rattle with specs, inside Bazel, without proc macros/build
scripts/registry dependencies, targeting x86-64 Linux. Incremental adoption
into real crate graphs is listed by upstream as an open question.

## "What can't be proved (yet)?"

Liveness, constant-time/side-channel properties, stack/heap-overflow freedom
(no mechanism to rule them out; resource bounds in contracts are an open
question), FFI composition, distributed-system theorems (single userspace
process today), and functional properties depending on library parts that
lack contracts (e.g. some iterators).

## "Should I learn it?"

If you work on parsers/codecs/money/calendar cores, formal methods, or
agent-generated code with checkable intent — yes, starting with AnTT and the
[examples](../examples/README.md). If you need to ship a product this
quarter — no; use Rust and tests, and revisit if upstream ever maintains it.
Our ranked take: [07](07-ideal-use-cases.md).

## خلاصه فارسی

پاسخ کوتاه‌ها: نه، آماده‌ی تولید نیست و نگهداری نمی‌شود؛ «راستی‌آزمایی‌شده» یعنی
اثبات نسبت به قرارداد و پایه‌ی اعتماد، نه بی‌نقص بودن؛ جایگزین Rust نیست، یک
آرتیفکت پژوهشی است؛ بوت‌استرپ ۴ تا ۶ ساعته بهای ساختن از سورس بدون باینری آماده
است؛ فقط لینوکس x86-64؛ `unsafe` تضمین را نمی‌شکند ولی FFI می‌شکند؛ سرریز و
خارج‌ازبازه هدف اثبات‌اند نه رویداد زمان اجرا؛ ایجنت اثبات را می‌نویسد ولی
مسئولیت قرارداد با توست؛ و ثابت‌زمانی/کانال جانبی هنوز قابل اثبات نیست.
