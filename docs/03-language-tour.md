# 03 — Rattle language tour: ownership, linear types & proof goals

← [02 — Install & bootstrap](02-install-and-bootstrap.md) · Next: [04 — Contracts & proofs](04-contracts-and-proofs.md)

*A tour of the Rattle programming language for Rust programmers: ownership, linear types, threads, SIMD and what is missing.*

Rattle should feel familiar if you know Rust: single owner per value, `&` for
many readers, `&mut` for one writer, structs, enums, pattern matching,
generics, traits, closures, `async` (upstream `rattle/docs/GUIDE.md`). This
tour covers where it deliberately differs. Contracts get their own chapter
([04](04-contracts-and-proofs.md)); here we look at the language itself.

## Two dialects

- **Rust dialect** — `#![dialect(Rust)]` or `.rs` files. Overflows and
  out-of-bounds indices panic, floats can be NaN, every declared type can be
  dropped. The compiler proves memory safety, often with zero contracts or
  manual proofs. It does *not* prove the program doesn't panic, terminates,
  or prints the right answer.
- **Plain Rattle** — `.rt` files with contracts. Operators create proof
  obligations instead of runtime checks (below), types are linear by default,
  and `#[total]` functions must terminate and never panic.

The dialects can call each other, which makes the Rust dialect the migration
on-ramp and plain Rattle the place you spend proof effort where it pays.

## Crate layout

| Path | Contents |
|---|---|
| `src/` | Code + contracts (`.rt`); contract-free code may be `.rs` |
| `specs/` | AnTT definitions contracts use |
| `proofs/` | AnTT proofs |
| `lemmas/` | Proofs other crates may import |
| `BUILD.bazel` | A `rattle_library` or `rattle_binary` rule |

```python
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "program",
    deps = ["@rattle//library/std"],
)
```

Root is `src/main.rt` or `src/lib.rt`; building verifies, including
`#[test]` functions; `o3 = True` gives the optimized executable. Add
`#![targets("x86_64-linux")]` at the top of `src/lib.rt` or every goal must
also hold for a 32-bit `usize` (upstream `skills/rattle/SKILL.md`) — our
[examples](../examples/README.md) all carry that line.

## Operators need proofs

The single biggest mindset shift. Rattle does not check overflow or bounds at
run time; each operator creates a proof obligation (upstream GUIDE):

| You write | You prove |
|---|---|
| `a + b`, `a - b`, `a * b`, `-a` | No overflow |
| `a / b`, `a % b` | `b ≠ 0` and quotient doesn't overflow |
| `a << n`, `a >> n` | `n` non-negative and < bit width |
| `a[i]` | `i` in bounds |
| `&a[i..j]` | Range in bounds; char boundaries for strings |
| `n as u8` | The number fits |
| `f32`/`f64` arithmetic | Result isn't NaN |

Want wrapping? Say so: `wrapping_add`. Want NaNs? `std::num::MaybeNan<f64>`.
The payoff is visible in upstream's `Vec` accessor — no bounds check exists,
because every caller proved the index in bounds:

```rattle
#[total]
pub fn at(&self, index: usize) -> &T
    requires { index < length self.now }
    ensures { specs.IsAt self.now index result.now }
{
    unsafe { &*self.buffer.as_ptr().add(index) }
}
```

`unsafe` is verified along with everything else: a verified program without
foreign code has no undefined behavior (upstream `rattle/README.md`). Raw
pointers, though, need handwritten separation-logic proofs — much more work
than safe code (upstream `rattle/docs/BY_HAND.md`). Prefer indices,
`split_at_mut`, `Simd`, `std::slot`, or library collections.

## Types are linear unless they implement `Drop`

Three kinds of types, by what happens at scope exit:

- **Linear (default):** must be consumed exactly once; letting it go out of
  scope is an error. Consume by a pattern naming all fields.
- **`Drop`:** affine, like most Rust types; may go out of scope, compiler
  drops it, optional destructor `fn drop(&mut self)`.
- **`Copy`:** may go out of scope and be duplicated by `memcpy`; no destructor.

Type parameters are linear by default too — generic code that drops a `T`
needs `T: Drop`. For your own types, `#[derive(Drop)]` restores Rust's usual
behavior. Linearity does not rule out leaks (statics, `Rc` cycles).

## Panics abort

No unwinding: a panic kills the process with `SIGILL`, no destructors run.
Stack overflow silently kills with `SIGTRAP`. Most library panics print to
stderr; `panic!`/`assert!` generally only do so in the Rust dialect. And a
contract never rules out stack exhaustion — the backend's theorem allows a
stack overflow at any call, so a verified program must still be *run* to know
it makes progress (upstream `rattle/docs/THREAT_MODEL.md`).

## Generics, sizes, and other rules

- **Monomorphization is optional.** The compiler may compile a generic
  function once and pass sizes/methods at run time (Swift-style), or
  specialize (Rust-style). Either way it is verified once for all types
  satisfying its bounds. Oversized/self-containing/deeply-nested types can
  abort at run time; default depth limit 128.
- **Every type has a size.** `str`, `[T]`, `dyn Trait` aren't types; `&[T]`
  and `Box<dyn Trait>` are two-word library structs.
- **Trait laws are proved.** A handwritten `PartialEq`/`Ord` must prove
  lawfulness (e.g. transitivity); specs in `specs/Impls.antt`, proofs in
  `proofs/Impls.antt`.
- **Named impls.** `impl Ord for Point as ByX` — a type can implement a trait
  several ways, from any crate.
- **Closure contracts.** Calling an `F: Fn(u8)` means proving its `requires`;
  `F: Unconditional` accepts only always-callable closures.
- **Inline assembly.** An `asm fn` contains machine code verified against its
  contract (the verified zlib's AVX-512 is the showcase).
- **Borrow checker** tracks loans per path (Polonius-based): returning a
  borrow in one branch doesn't block the others.

## Threads, pinning, async, SIMD

- Plain `Mutex` needs no proofs but may deadlock. `Mutex<T, Leveled>` gives
  locks numeric levels; you prove locks are taken high-to-low and every guard
  released. Deadlock-freedom is only proved for a `#[total]` `main` — which
  therefore does no IO. `lock()`/`join()` need no `unwrap()`.
- Pinning is in the language: futures are polled through `&pin mut`; `pin`
  fields of a pinned value are pinned. `async` blocks can carry the same
  clauses as `async fn`; async closures are more limited.
- `Simd<T, N>`: N a power of two up to 64. Its operators need **no** proofs —
  integer lanes wrap, float lanes may be NaN, integer division panics on zero.
  Contracts see a vector as the list of its lanes.

## What is missing (upstream's own list)

- No `static mut`, `union`, `repr(packed)`, `repr(C)` on enums, `asm!`,
  `core::arch`, `include_bytes!`; no procedural macros, build scripts, or
  package manager.
- Standard library: most usual types, rarer methods missing, **cannot start a
  process**; `os::linux` has some syscalls, no `mmap` or `io_uring`.
- Most of the library is proven *safe* but lacks *functional* contracts — you
  can't yet prove things depending on what some iterators yield.
- FFI: a foreign function's contract is taken as an axiom; no theorem covers
  the resulting executable. Programs called *by* foreign code need
  `proved = False`.
- Proof generation is incomplete for some safe code; very large functions can
  exceed AnTT's step limit.
- Debug info: function names only, no line/unwind tables.

That list is the difference between "verified systems language" and "your next
production stack". Plan projects inside it — see
[07](07-ideal-use-cases.md) and [08](08-project-ideas.md).

## Rust habits that fail

From upstream `skills/rattle/SKILL.md`, the greatest hits:

- Structs/enums/type params/closures/`dyn` can't go out of scope unless
  `Drop` or `Copy` — write `#[derive(Drop)]`, `T: Drop`,
  `impl Fn(u8) + Drop`, `Box<dyn S + Drop>`.
- Iterator chains, `&mut`-capturing closures, `dyn`, `Cell`, match guards are
  hard to prove about. Use `for` loops, generics, `&mut`, plain arms.
- An impl can't add clauses; put them on the trait over a `ghost` member.
- `println!` needs `#[unconfined]`, and then `main` can promise nothing. Put
  the contract on a function it calls.

## خلاصه فارسی

Rattle برای برنامه‌نویس Rust آشناست: مالکیت، `&` و `&mut`، ساختار، enum، جنریک و
trait. تفاوت‌های کلیدی: عملگرها به‌جای چک زمان اجرا «هدف اثبات» می‌سازند (`a + b`
یعنی باید ثابت کنی سرریز نمی‌شود؛ `a[i]` یعنی شاخص داخل بازه است)؛ تایپ‌ها به‌طور
پیش‌فرض خطی‌اند (دقیقاً یک‌بار مصرف) مگر `Drop` یا `Copy` باشند؛ panic بدون
unwinding پروسه را می‌کشد؛ `unsafe` هم راستی‌آزمایی می‌شود ولی اثبات دستی می‌خواهد.
یک گویش Rust هم دارد برای شروع بدون قرارداد. چیزهای غایب مهم: ماکروی procedural،
پکیج‌منیجر، اجرای پروسه‌ی دیگر، `mmap` و قرارداد تابعی برای بیشتر کتابخانه.
