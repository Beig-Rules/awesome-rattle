# Rattle / AnTT / x86-model — deep-study notes

Studied 2026-12-19 via GitHub API (`contents`, search) + local example files.
Upstream: `anthropics/rattle`, created 2026-12-17T15:10:54Z, last push
2026-12-17T18:59:46Z (at study time), 14,448 stars, 851 forks, 122 open
issues+PRs (81 issues + 44 PRs by search; counts move), Apache-2.0, language Rust,
repo size ≈151 MB, >58k files (recursive tree truncated). Root contains only
`README.md, AGENTS.md, CLAUDE.md, LICENSE, NOTICE, antt/, rattle/, skills/, x86-model/`.
No binaries/releases; research preview, "Not maintained and not accepting
contributions", not security audited, "should not be used for deployment or
verification of untrusted or malicious code" (root README).

`AGENTS.md` (10 lines): read `skills/rattle/SKILL.md` before writing Rattle,
`skills/antt/SKILL.md` before writing AnTT; compiler must be built from source
(hours); check `rattle/build/rattle` first. `CLAUDE.md` is just `@AGENTS.md`.

## 1. What it is — three artifacts

| Folder | Contents |
|---|---|
| `rattle/` | Language: compiler (written in Rattle), program logic, stdlib, examples |
| `antt/` | AnTT proof assistant (Cartesian cubical type theory) for contracts/proofs |
| `x86-model/` | Formal x86 + Linux-process model in Lean and AnTT; boots Linux |

Goals (root README): (1) end-to-end verification down to executable bytes on the
target processor, memory safety by default up to functional correctness;
(2) fast compilation — aim 10x faster debug builds than Rust, <100 ms
edit-to-binary incremental; (3) fast binaries — fully verified self-hosted O3
backend "competitive with LLVM O3". Motivation: formal verification as the
correctness story when LLMs write most code; design "intended to scale …
with increasing model intelligence".

## 2. Language tour

### Ownership / borrowing
Rust-like: single owner, `&` many readers / `&mut` one writer, structs, enums,
pattern matching, generics, traits, closures, `async` (GUIDE). Differences:
- **Types are linear by default** (must be consumed exactly once; going out of
  scope is an error). `#[derive(Drop)]` makes a type affine (Rust-like);
  `Copy` = freely duplicable, no destructor. Type parameters linear by default
  (`T: Drop` bound needed to drop a `T`). Linearity does not prevent leaks
  (static, `Rc` cycle, `Slot`).
- **Operators need proofs, no runtime checks**: `+ - *`, unary `-` (no overflow),
  `/ %` (nonzero divisor, quotient fits), shifts (amount in range), `a[i]`
  (in bounds), `&a[i..j]` (range + char boundaries), `n as u8` (fits),
  float arithmetic (result not NaN; only operators + `f64::sqrt` — `mul_add`,
  `hypot`, iterator `sum` can still yield NaN; `MaybeNan<f64>` opts out).
  `wrapping_add` etc. for wrapping.
- **Panic aborts**: no unwinding, no destructors, `SIGILL`; stack overflow
  `SIGTRAP` silently. `panic!`/`assert!` print only in Rust-dialect/unconfined crates.
- **Monomorphization optional**: generics may compile once (Swift-style, sizes/
  methods passed at runtime, 256 MiB table space reserved) and are verified
  once for all types meeting bounds. Too-large/self-containing/deeply nested
  types (default depth 128) can abort at runtime even in verified programs.
- **Every type has a size**: `str`, `[T]`, `dyn Trait` are not types;
  `&[T]`, `Box<dyn Trait>` are two-word library structs.
- **Borrow checker** follows Polonius; tracks loans per path (returning a
  borrow in one branch doesn't block others). Not trusted — AnTT checks output.
- **Threads**: plain `Mutex` may deadlock; `Mutex<T, Leveled>` with numeric
  lock levels proves deadlock-freedom (only if `main` is `#[total]`, which
  forbids IO). `lock()`/`join()` need no `unwrap()`. Dropping `JoinHandle`
  detaches. `Relaxed` atomics behave as acquire/release.
- **Pinning is in the language**: futures polled via `&pin mut`; `pin` fields;
  `Pin<&mut T>`/`Pin<Box<T>>` are aliases. Linear value can't live across `await`.
- **SIMD**: `Simd<T,N>`, N power of two ≤64; operators need no proofs (wrap,
  NaN allowed); contracts see lane list.
- **Trait laws**: handwritten `PartialEq`/`Ord` must prove lawfulness
  (`specs/Impls.antt` + `proofs/Impls.antt`). **Named impls**: any crate can add
  `impl Ord for Point as ByX`. **Closure contracts**: calling `F: Fn(u8)`
  requires proving its `requires` unless `F: Unconditional`.
- **Inline assembly**: `asm fn` with machine code verified against contract.
- Macros exist (declarative; `docs/MACROS.md`); no proc macros/build scripts.

### Contracts
```rattle
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{ if x < y { y } else { x } }
```
Clause braces hold an AnTT proposition (never runs). Names in scope: parameters
by name, `result` (ensures), `specs` (crate's `specs/`), `types` (generated
AnTT defs for own types/constants), a prelude (numbers/lists/logic), plus
`ghost { from .. use .. };` imports. Mathematical models: `u8`→ℕ, signed→ℤ
(`x <ℤ pos 100`), `Vec`→`List`, `bool`→`Bool` (write `b ≡ true`), `&str`→byte
list, `Box<T>`→`T`. `≡` equality, `×` and, `⊎` or, `→` implies.
References: `&` → `x.now`; `&mut` → `x.old`/`x.new`
(`push`: `ensures { self.new ≡ self.old ++ [ value ] }`).
Named clauses: `ensures hit { ... }`, `ensures miss { ... }`; also `always io`,
`requires io`/`ensures io` for syscall contracts, `total_if`, `panics_only_if`.

| Syntax | Meaning |
|---|---|
| (none) | No UB, no IO except via args/static; may panic/diverge |
| `requires { P }` | Verified callers must prove P; no runtime check |
| `ensures { Q }` | Q if it returns |
| `#[never_panics]` | Doesn't panic |
| `#[total]` | No panic + terminates if no thread starved; no IO (syscall may block) |
| `#[unconfined]` | May exit / do any IO (`println!`); then no ensures on main |
| `#[partial]` | Opts out of crate `#![total]`; `#![never_panics]` crate default too |

No contract rules out stack exhaustion; heap only via a special limit.
Generic contracts assume trait methods behave.

### Ghost code, invariants, models
`ghost` fields exist only in proofs (type invariants):
```rattle
#[derive(Drop)]
pub struct Even { n: u8, ghost even: { n % 2 ≡ 0 } }
impl Model for Even { ghost Value = { ℕ }; ghost Even = { λ n. n }; }
```
Model = mathematical value contracts see. Traits can have ghost members.
`prove! { P };` in a body states an intermediate fact (goal `prove`, later
`known.prove`); never runs, not part of contract. `ghost { from .. use .. };`
imports AnTT names into clauses.

### Crate layout / BUILD.bazel
```
src/      .rt code+contracts (root src/lib.rt or src/main.rt; .rs = Rust dialect)
specs/    AnTT definitions contracts use (specs/Lib.antt)
proofs/   AnTT proofs (proofs/Lib.antt, proofs/Invariants.antt, …)
lemmas/   proofs other crates may import (via specs/Lemmas.antt)
BUILD.bazel  rattle_library / rattle_binary rule; rule name = crate name
```
```python
load("@rattle//bazel:rules.bzl", "rattle_binary")
rattle_binary(name = "program", deps = ["@rattle//library/std"])
```
Building verifies (incl. `#[test]` fns); failure unless every proof checks
(except modules listed `unproved`). `o3 = True` optimized; `proved = False`
skips proofs (no guarantees, verified crate can't depend on it);
`axioms = ["Prim.Axiom.lem", "Prim.Axiom.ac"]` opts into classical axioms
(every dependent must list the same; printed at verify time); `const_eval = True`
for `thread_local!`/library-calling constants; other attrs: `whole_program`,
`profile`, `fuel`, `stack_size`, `processor`, `crate_edition/features/env`,
`logic`, `sliced`, `large`, `threads` (REFERENCE). External use:
`rattle/tests/outside` (own Bazel module, `local_path_override` to `rattle/`,
copy `.bazelversion` = 9.3.1, labels `@rattle//library/std`).
`#![targets("x86_64-linux")]` — only target; without it goals must also hold
for 32-bit `usize`. Iteration: `bazel run //PKG:NAME.dev` incremental recheck
(`-- --only PREFIX`), `NAME.tests.dev`; `rattle build --unproved
[--incremental|--watch]` skips proofs (even safe code can corrupt memory).
Reading a crate's promise = contracts + `specs/` + imported `lemmas/` +
BUILD.bazel only; proofs are machine-checked.

### Proofs & tactics
Compiler discharges routine memory reasoning (borrow checker), leaves goals.
Generated record `needs.<fn>-needs`, one field per goal; a proof is a value of
that type (record literal). `known.*` holds usable facts
(`known.requires`, `known.loop-i.invariant`, `known.if-x-y.branch`, …).
`?` holes print what's needed. Loop invariants + termination measures live in
`proofs/Invariants.antt` (`loop-<var>`, `loop-<var>-measure`; loop named after
`for` var / first condition var / label). Default tactic:
```antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
-- or a ruleset with extra lemmas:
pub ruleset default_tactic = (auto, append-nil, append_assoc)
```
Tactics are terms, no tactic scripts, no induction (prove lemma by recursion,
add to ruleset): `auto` (default bundle), `grind` (arithmetic+equations+cases),
`grind_qf` (branching code/Bool/enums), `omega` (linear arithmetic, prints
counterexamples), `rw`, `simp`, `grw`, `cc`, `search`, `hlevel`, `first_of`,
`assumption`; `only (...)` restricts facts. Rule-set extras: `with_elements`,
`with_lists`, `with_powers`, `with_iterators`, `with_maps`, `lanes`,
`digit_laws`/`bit_laws`, `signed`. Raw pointers / some safe code need
handwritten separation-logic proofs (`docs/BY_HAND.md`) — "much more work".
Axioms: none by default, crate can't declare its own; may use library axioms
if listed in BUILD.bazel; printed on verify.

### Rust dialect
`#![dialect(Rust)]` or `.rs` file: overflow/bad index/div-zero panic (abort),
casts truncate/saturate, NaN allowed, implicit `Drop`/`Unconditional`/alias
bounds, loose (lawless) `Ord`/`Hash`/collections (`std::lang::rust`),
unconfined by default. Sugar desugared in the (trusted) frontend; ordinary
verdicts; proved safe but no spec — may panic/diverge/print wrong answer.
`.rs` files: no contracts/ghost/`#[total]` (rename to `.rt` + attribute to add
one), editions 2015–2024 selectable (default 2024), `cfg`/`cfg_attr` allowed
(`.rt` only `cfg(test)`), `ghost`/`requires`/`ensures`/`gen` are ordinary names.
Dialects call each other; incremental adoption path: move one type/fn to `.rt`.
~100 dialect test crates under `rattle/tests/dialect/`. Silent differences exist
(method lookup picks first fit by Rattle's library; edition temporary-drop
order; fixed-seed `HashMap::new()` → quadratic under adversarial keys).

### Async
`async fn`/`async` blocks take the same clauses; `#[total]` async = each poll
ends. Async closures: no clauses, can't lend captures, no `AsyncFn`.
Cancellation contracts exist (`tests/programs/cancel`). Polling after ready
panics. No generators.

### Stdlib scope
`rattle/library/`: `core` (no heap/OS; intrinsics+operations are bodyless MIR
ops; everything else ordinary Rattle), `alloc` (`Box`, `Vec`), `std` (`Arc`,
`String`, formatting, `fs`, `io`, `thread`, `sync` locks; re-exports core/alloc),
plus `os`, `access`, `heap`, `global`, `arena`, `bump`, `third_party`.
Most usual types present; rarer methods missing; **can't start a process**;
`os::linux` has some syscalls, no `mmap`/`mprotect`/`io_uring`.
Almost all proved safe, but **most modules lack functional contracts** (e.g.
what some iterators yield is unspecified) — safety ≠ correctness for library
clients. IO contracts model the syscall log (`io.log`, `Own`/`Kept` claims).

## 3. AnTT proof assistant

Predicative **Cartesian cubical type theory** (Angiuli et al.; cooltt
cofibrations/extension types, V types, Cavallo–Harper indexed HITs),
Agda-like syntax, Rust-style modules, tactics as terms. Designed for
agent-authored large-scale verification (predictable implicit/instance
solvers, more annotations). Features: indexed + higher inductive types,
computational univalence, opt-in classical axioms (LEM, choice) per project,
controlled unfolding (definitions opaque/shut by default; `unfolding f`,
`abbrev` = transparent, `unfoldable pub`), parallel declaration-level cached
checking, small kernel rechecking elaborator output, embeddable as Rust
library with plugins. No `Prop`/irrelevance, no K/UIP, no cumulativity, no
coercions, no tactic scripts/macros/reflection, structural recursion only.
Two ℕ: native (`Prim.Native.Nat`, big numerals, omega/grind) vs unary
(`std.Nat`). Step limit 50,000,000 per declaration (exit 3).
CLI: `antt check [--allow-holes] src`, `info`, `type`, `nf`, `fmt`, `lsp`,
`print`, `report` (JSON trust report); exit 0/1/2/3 = accepted/refused/
wrong call/limit. Project file `antt-project.json` (name, mounts,
native-extensions, axioms). Library `antt/lib` ≈146,871 lines (std after
Lean core, Dedekind reals/analysis, ports of Agda cubical, Iris-style
separation logic); `antt/mathlib` = nearly all of Mathlib translated
(>230,000 theorems; cold check ~6 min on 16 cores, preliminary) incl. a
translated GRH proof (1.4 GB proof terms, not peer-reviewed).
Crates: `antt`, `antt-core`, `antt-cli`, `antt-elab`, `antt-terms`,
`antt-tactics`, `antt-lsp`, etc. (20 crates).

**How proofs are checked / trusted base**: elaborator+tactics produce terms;
a minimal kernel rechecks each term. Two kernels, **both only days old**
(Dec 2026): fast `kernels/judge` (~17,238 lines) decides `antt check`;
slow `kernels/proved` (~16,574 lines) rechecks via `antt-core`, with an
**unpublished** Lean theorem (via Aeneas translation) that axiom-free
definitions it accepts have a model (no proof of ⊥) — theorem covers its
rules, not surrounding code, not classical axioms, not the fast kernel.
`antt check` trusts: fast kernel, serializer/term plumbing, cache, native
extensions, crates `libc`/`num-bigint`/`mimalloc`, Rust toolchain, and that
the elaborator turned source into the intended statement. Verdict-of-record
recipe: fresh `ANTT_CACHE_DIR`, `antt check src`, then
`antt-core --show NAME $ANTT_CACHE_DIR`. Hosts must build with
`overflow-checks = true` or wrapping arithmetic can prove ⊥.
Soundness record (overview, unusually candid): 591 known wrong-yeses on
trunk since Aug 31 (lower bound); 31 false statements checked (4 main
kernel incl. closed ⊥ proofs, since mended; 21 via cache; 5 elaborator);
8 open (mostly stale-cache / axiom-statement classes); ~750 open faults +
~1,200 from new elaborator, mostly refusals. "No person has read the kernel
line by line." Elaborator core + tactics also rewritten days before release.
Comparison table vs Lean/Agda/Verus included; AnTT whole ≈501,743 code lines.

## 4. Verification chain & trusted gaps

Chain: Rattle source → (**trusted frontend**, no surface semantics) → MIR
(formal semantics; contracts lifted to proof obligations; borrow checker +
proof generator untrusted, output checked) → AnTT checks proofs →
verified backend (dev + O3; each proves semantic preservation) → x86-64
Linux executable bytes → theorem stated against formal x86+Linux model.
Bootstrap: Cargo builds AnTT (Rust) → AnTT runs a small Rattle compiler
written in AnTT (reference frontend + simple verified backend) → that
compiles real compiler → self-hosts ×4, last two O3 builds byte-identical.
Final `rattle` binary is **not verified** (statically links unverified AnTT +
musl, built without proof checking); backend proofs can be rechecked with
AnTT alone (`bootstrap/recheck`, programs without async/asm/FFI).

Trusted (THREAT_MODEL.md): AnTT kernel+elaborator+cache+interface; frontend
lowering + contract reading (known silent miscompilations, e.g. wrong method
chosen — proof then describes the MIR produced, not source as read);
definitions (MIR semantics, program logic, theorem statements, stdlib
contracts); x86/Linux models (Lean version tested incl. emulated CPU,
**tested not proved**; AnTT version assumed equivalent); driver; `rattle`
executable + bootstrap + linked AnTT/musl; Bazel + rules + caches + SHA-256.
Guarantee (given trusted base): no UB any input/schedule, `main` contract
met, termination if total + fair threads + Linux answers. Still can abort
on stack/heap/thread exhaustion (backend theorem allows stack overflow at
any call — overflow "immediately satisfies any contract"). No time/memory/
side-channel claims. Machine assumptions: x86-64-v3, Linux 6.18 behavior,
no debugger, no `/proc` memory writes, fds 0/1/2 open, no blocking seccomp,
limited signals; model known to miss some rare executions.
Known holes: stale AnTT caches accepted false statements (delete caches
after library changes); custom axioms whose inferred parts can change
meaning by build order (contrived false contract verified incl. under
Bazel); editing during build; misleading contracts (pattern name binding);
unlinked libraries with unproved modules. FFI: foreign contract = axiom,
one false axiom voids everything incl. memory safety; only verified to MIR.
Testing: frontend vs independent compiler, backend fuzzed vs MIR
interpreter, AI-agent attack/audit of nearly all of `rattle/` (not AnTT or
machine model) — dozens of frontend/FFI/contract bugs, some open/unlisted,
"expect more".

## 5. Build / bootstrap exact commands + hardware

Use compiler: x86-64 Linux + AVX2, 16 GiB RAM, ~10 GB disk, network, gcc,
Bazelisk as `bazel`. First build checks logic+stdlib ≈5 min on 12 cores.
```sh
echo hello | bazel run //tests/programs/cat
bazel test //tests/runner/stack:stack_test
```
Bootstrap: 4–6 h on 12 cores, 32 GiB RAM, rustup, Bash ≥4.4, GNU coreutils
≥8.31, `../x86-model` present:
```sh
(cd ../antt && rustup target add x86_64-unknown-linux-musl)
./bootstrap.sh            # result build/rattle; may be silent ~1 h
./bootstrap.sh build/rattle   # rebuild from existing compiler ≈45 min
```
Stages 0–5: Cargo→AnTT; AnTT→stage1 slow compiler; →stage2 full;
→stage3 dev; →stage4/5 O3 (profile-guided, must match byte-for-byte).
Tests: `bazel test --define checked=off //...` ≈90 min and
`bazel test //compiler:proved //compiler:verdicts` ≈45 min on 12 cores;
allow 32 GiB + 100 GB disk. AnTT alone: `cargo build --release -p antt
-p antt-core`, ~15–18 min, 9 GiB, C compiler for mimalloc, pinned
nightly-2026-08-15 (Rust 1.99). x86-model: Lean via elan, `lake build` /
`./env.sh ./build_all.sh`; runner needs Linux ≥6.7.
Our VM (4 cores, 7.8 GiB, AVX2 ✓): bootstrap impossible (needs 32 GiB),
using compiler impossible (16 GiB, no binaries), AnTT build marginal-to-OOM
(9 GiB) — see antt-test-log.md.

## 6. Performance claims vs goals

- Compile speed: **goal** 10x debug vs Rust, <100 ms incremental — stated
  as aims in root README; no benchmark numbers published in docs read.
  Incremental `.dev` checking exists; full build re-verifies whole crate.
- Binaries: verified O3 backend "competitive with LLVM O3" (claim, no
  comparative table in docs read).
- **zlib**: three implementations (lean-zip translation; faster; faster +
  inline AVX-512 asm, proved) meet one ~500-line spec; decompresses whole
  files ~1.5x libdeflate in preliminary benchmark (held-out 42 files,
  AMD EPYC 9R45 Zen 5, tuned on that CPU; no streaming/preset dictionaries;
  scripts in `benchmark/` reproduce). Top-level theorem: compress output
  decodes (reference twin) to input; decompress exact/TooSmall/Invalid;
  `#![total]` termination+no-panic modulo heap/stack.
- **Ray tracer**: spec = rendering equation over ℝ → idealized sampler
  (proved convergence) → plain + fast (AVX2 8-wide, BVH, threads, AoSoA,
  verified AVX2/AVX-512 asm kernels) implementations, tolerance ε.
  Preliminary: 0.9–1.0x Embree-based baseline time on million-shape scenes,
  1.2–1.6x on small; BVH build 4–5x slower; median of ≥3 runs, 1280×720,
  12 vCPUs shared Ice Lake, ~10% variance, earlier compiler, benchmark not
  in repo.
- **exprc**: verified expression compiler to x86 executables; spec =
  interpreter; theorem: Linux running emitted bytes prints interpreter
  result. **chunks**: parallel slice chunks with per-chunk postconditions.
  **rounding**: 17 f32 functions proved correctly rounded for all inputs
  (sin/cos/tan |x|≤6.5), proof by AnTT search, 2–3 min CPU searches.
- **x86 model**: Linux boots reset→shell on 4 processors, nested VM Linux;
  GCC/Python/Java-JIT/nginx/Doom run; Lean runs on model checking a proof
  about the model. Example runtimes 3–50 min. Tested, not proved, vs real HW.
- AnTT scale: Mathlib translation cold-check ~6 min/16 cores (preliminary);
  synthetic benches at/ahead of Lean/Agda, 5–6x smalltt evaluation,
  ~4.5x behind elaboration (preliminary).

## 7. Limitations list (consolidated)

Research preview, unmaintained, no contributions, not audited, known holes;
x86-64 Linux only (no glibc), no other targets/OS, no freestanding/kernel
target yet; no binaries (bootstrap 4–6 h/32 GiB); frontend trusted +
known silent miscompilations; AnTT unverified (fast kernel days old,
proved-kernel theorem unpublished, cache weakest part); x86/Linux model
tested-not-proved, rare executions missed; stack/heap overflow not ruled
out; no liveness/constant-time/side-channel proofs; FFI = axiom, no
executable theorem; contracts can mislead; stdlib incomplete (no process
spawn, partial syscalls, most functional contracts missing); missing
language features (`static mut`, `union`, `repr(packed)`, `repr(C)` enums,
`asm!`, `core::arch`, `include_bytes!`, proc macros, build scripts, package
manager/registry — Bazel monorepo assumed); proof generation incomplete for
some safe code, sometimes generates non-checking proofs; very large
crates hit AnTT step limit (3,000-fn crate >half limit, no flag to raise
in rattle); generic type size/depth aborts at runtime; debug info minimal
(function names only); hostile build files/forged caches not defended;
`--unproved` builds guarantee nothing. Open questions listed upstream:
effects unification, contract legibility, resource bounds, distributed
systems scaling, incremental adoption from Rust/other ecosystems.

## 8. Repo structure quick map

`rattle/compiler/` ~24 crates (syntax, resolve, typeck, borrowck, mir,
lower, backend, proving, driver, cli, interpreter…); `rattle/logic/`
~20 AnTT libraries (semantics, ownership, sep, contracts, futures,
assembly, linux…); `rattle/tests/` (programs ~55 crates, first_programs 26,
dialect ~100, language, prover, errors, ffi, panic…); `rattle/examples/`
{zlib, ray_tracer, exprc, chunks, rounding}; `antt/{crates,lib,mathlib,
port,docs,fixtures,bench,tools,editors,kernels}`; `x86-model/{x86,
x86-user,x86-run,x86-examples,x86-demo}` (Lean+AnTT); `skills/{rattle,
antt}/SKILL.md` (+ rattle references/{errors,large,lemmas}.md).
Docs: GUIDE (285 lines), REFERENCE (528), BY_HAND (483), THREAT_MODEL (67)
+ DETAILS (392 lines/79 KB), MACROS, RELATED_WORK; AnTT primer series +
overview + soundness record/ledger + kernel/elaborator docs.

## 9. Pattern traceability: Beig-Rules/rattle-examples-fa vs upstream

Local repo (0 stars, created 2026-12-19) vs upstream at study time.
Verdict up front: **structurally faithful, syntax traced, but uncompiled —
and 02's proof is knowingly insufficient; several small risks below.**
The honesty box in its README is accurate and matches upstream numbers
(4–6 h, 12 cores, 32 GiB bootstrap; 16 GiB to use; AVX2; Bazelisk).

| Our construct | Upstream source | Verdict |
|---|---|---|
| Crate layout `src/lib.rt`+`specs/Lib.antt`+`proofs/`+`BUILD.bazel` | GUIDE "Setting up a crate"; REFERENCE "A crate" | ✅ match (no `lemmas/`, optional) |
| `load("@rattle//bazel:rules.bzl", "rattle_library")`, `deps=["@rattle//library/std"]` | GUIDE + skill "A whole crate" (sift) | ✅ exact |
| `MODULE.bazel`: `bazel_dep(name="rattle")` + `local_path_override(path="../rattle/rattle")` | `rattle/tests/outside/MODULE.bazel` (path `../..` there) | ✅ pattern match; path assumption documented |
| `.bazelrc`: `common --enable_bzlmod` | outside `.bazelrc` is `try-import %workspace%/../../user.bazelrc`; REFERENCE: copy `.bazelversion` (9.3.1) | ⚠️ mismatch: we lack `.bazelversion`; our `.bazelrc` is not upstream's. TODO: add `.bazelversion`=`9.3.1` |
| `#![targets("x86_64-linux")]` first line | skill sift example; REFERENCE | ✅ exact (avoids 32-bit usize goals) |
| `#[total] pub fn … ensures { result ≡ specs.X … }` | GUIDE `max`; root README `at` | ✅ exact |
| Named clauses `ensures bounded/hit/miss/in_fa_range {…}` | skill `find` hit/miss; zlib decodes/short/window | ✅ match |
| `requires { specs.sorted items.now }`, `items.now`, `item_at` via `ghost { from native.List use get_elem? as item_at };` | skill `find` (verbatim shape) | ✅ exact |
| Import block pasted into specs/proofs (Prelude+List+Path…) | skill: "paste this whole block into each file… unused ones harmless" | ✅ per skill (upstream's own separate/a specs use minimal imports instead — both valid) |
| `abbrev pub sat_add/is_leap : ℕ → …`, `cond (ltb …) …`, `eqb` | GUIDE `larger` in separate/a specs; skill specs example | ✅ match |
| Predicate spec `abbrev pub sorted : List ℕ → Type 0`, recursive clauses | skill: "A predicate's type ends in Type 0"; `abbrev pub` also recursive | ✅ shape; ⚠️ pattern `sorted [ _ ] = ⊤` — list-literal pattern with `_` unverified upstream; safer `sorted (_ ∷ [])` |
| proofs header `from RattleGenerated.Prelude use ThisTarget` + `mod proofs ⦃this_target : ThisTarget⦄ where` | GUIDE proofs; separate/a proofs/Lib.antt | ✅ exact |
| `pub ruleset default_tactic = (auto)` | skill: `pub ruleset default_tactic = (auto, append-nil, append_assoc)`; GUIDE: `pub from … use auto as default_tactic` | ⚠️ risk: single-element `(auto)` may parse as parenthesized term, not 1-tuple/ruleset. TODO: use GUIDE form |
| Invariants header `mod invariants …`, `from Rattle.binary_search.crate.given use binary_search-given`, `abbrev pub binary_search {𝓁} : binary_search-given {𝓁, _}`, record with `loop-low`/`loop-low-measure` | skill Invariants example (`find-given`, `loop-i`, `loop-i-measure`); loop named after first condition var (`low`) | ✅ shape/naming; ❌ content insufficient (below) |
| 01 body `if x > u32::MAX - y { u32::MAX } else { x + y }` | operator-goal table (GUIDE): `-`/`+` overflow goals | ⚠️ plausible: `MAX-y` safe, else-branch `x+y` needs branch fact; whether `auto` closes all goals unverified |
| 02 body while-loop binary search, `items[mid]`, `mid+1`, `high-low` | GUIDE operator goals; skill find loop | ⚠️ index/overflow goals need invariant facts; see below |
| 03 `requires { 48 ≤ c × c ≤ 57 }` | AnTT `×` conjunction; specs file parenthesizes `(48 ≤ c) × (c ≤ 57)` | ⚠️ precedence of `≤` vs `×` in clause unverified; parenthesize. Also specs `ascii_digit`/`fa_digit` defined but **unused** by contracts — dead spec, contracts inline ranges |
| 04 `match year % 33 { 1 \| 5 \| … => true, _ => false }`, `result ≡ specs.is_leap year` (Bool) | skill clause table `result ≡ ltb a 3`; GUIDE `%` goal (divisor ≠ 0) | ✅ plausible; or-patterns Rust-like, unverified in Rattle specifically |
| Persian comments in `.rt`, bilingual READMEs | — (own addition) | ✅ no upstream conflict known; invisible-char rules apply to `.rs` dialect, ours are `.rt` |
| Example READMEs cite pattern source + "not compiled" | — | ✅ honest; 02 README admits invariant sketch |

Per-example proof outlook (uncompiled, judgment only):
- **01 saturating-add**: most likely to close with `auto` alone (arithmetic +
  branch split, like GUIDE `max` needing `grind_qf` per branch — `auto`
  presumably includes it). Bounded clause is implied by main ensures.
- **02 binary-search**: **will not close as-is** (already admitted in-repo):
  invariant lacks "key not in items[..low] / items[high..]" facts derived
  from sortedness; `miss` clause needs sortedness lemmas (no induction in
  tactics — needs a proved lemma added to ruleset, per skill). Also
  `items[mid]` bounds goal needs `mid < high ≤ length` chain.
- **03 fa-digit**: pure linear arithmetic; `auto`/`omega`-class goals,
  likely closes once precedence parenthesized. Round-trip property not stated.
- **04 jalali-leap**: `% 33` case split (33 cases) vs nested `cond/eqb` spec;
  `grind_qf`-class; may need explicit lemma. Anchors 1403/1404 are comments,
  not proved `#[test]`s — TODO: add tests (build proves `#[test]` fns).

Fix list before claiming more: `.bazelversion`, GUIDE-form default_tactic,
parenthesize 03 clauses (or use the specs predicates), `sorted (_ ∷ [])`,
02 invariant+sortedness lemma, 04 tests. None verifiable without toolchain.

## 10. Community scan (GitHub API, 2026-12-19)

Upstream: 14,448 ★, 851 forks, discussions **disabled** (0), 81 issues +
44 PRs (search totals; repo `open_issues_count` 122). Despite "not accepting
contributions", PRs are being opened (44). Most-commented issues are mostly
meta/skeptical: #2 "Do you even understand what is CuTT?" (11), #13 binaries/
reproducible builds (8), #24 spec-review problems (7), #36 "I did the same
in 300,000 loc, not 13 millions" (5), #43 bootstrap-time joke (4),
#69 index panic message bug (3), #72 speed/efficiency (3). Recent real bug
reports: #118 thread can't prove file creation, #107/#106 AnTT LSP 32-bit
position/URI bugs, #101/#100/#99 macro-expansion bugs. Notable PRs: #116 Nix
builds + bounded bootstrap parallelism, #105 judge 243× faster claim.

New repos mentioning rattle since 2026-12-17: search total 212 (includes
false positives; top by stars): aeyakovenko/percolator-antt ★9,
BastianMIllan/rattlesnake ★6 (Solana sBPF in Rattle), boracomet/rattly ★6
(web framework), fatihuzuntas/rattle-anything ★5, RattleSolana/Rattle-Svm ★4,
punnerud/rattle ★2 (arm64 macOS port), pete-builds/rattle-workshop ★2
(container build recipe), Decryptu/rattle-prebuilt ★2 (unofficial binaries),
lovezm/rattle-wiki ★1, fkodom/rattlings ★1 (exercises),
Mukkandi-Sridhar/rattle-specgap ★1 (kernel differential audit).
Three competing **awesome-rattle** lists already exist (all 2026-12-19,
none lists rattle-examples-fa yet):
- lahavi/awesome-rattle ★2 — 46 links, sections incl. Getting Started,
  Projects; contributing.md referenced.
- linyiru/awesome-rattle ★1 — 149 links, Learning/Tooling/Programs sections.
- rattlelang/awesome-rattle ★0 — 25 links, "Worked examples" section,
  asks submitters: which file first + why worth studying.
Also drpaneas/rattlebyexample ★0, mikamika06/rattle-by-example ★0 —
direct competitors for "by example" niche. Beig-Rules/rattle-examples-fa ★0.

Awesome-list targets for a Rattle guide/examples entry:
- **hohieuai/awesome-formal-verification** ★36, pushed 2026-12-16,
  CONTRIBUTING criteria: relevance, quality (maintained/widely used/
  academically significant), one link, one-line description, verified
  facts; scope incl. tools/verified systems/learning resources; no
  self-promotion. Rattle itself fits (tool+verified systems); our examples
  repo alone is weaker (uncompiled, self-promo risk) — propose upstream
  entry, or guide as learning resource with honest status.
- **ElNiak/awesome-formal-verification** ★223, pushed 2026-11-11, no
  CONTRIBUTING found; Rattle not listed (code search 0).
- **rust-unofficial/awesome-rust** ★61,643: accepted iff stars >50 or
  downloads >2000 — Rattle is not a Rust crate and our repo ★0; not a fit now.
- No `awesome-proof-assistants` repo found (0 results); `awesome-verified`
  results are unrelated (Amazon Verified Permissions etc.).
- Fastest realistic listings: the three awesome-rattle lists (new, hungry,
  criteria light) — rattlelang's "Worked examples" is the exact slot;
  lahavi "Getting Started". Differentiate: only Persian/bilingual entry,
  contract-first tiny examples, honest uncompiled status.
