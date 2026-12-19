# 02 — Install Rattle: bootstrap the compiler & AnTT (hardware, commands)

← [01 — What is Rattle?](01-what-is-rattle.md) · Next: [03 — Language tour](03-language-tour.md)

*How to install and run the Rattle programming language: bootstrap hardware, exact commands, and the lighter AnTT-only path.*

There is no installer and there are no release binaries. You either bootstrap
the compiler from source on a large x86-64 Linux machine, or you take the
lighter AnTT-only path and learn the contract/proof layer first. This chapter
gives exact upstream commands, honest hardware numbers, and ways to not burn
money doing it.

> [!WARNING]
> Our machine (4 cores / 7 GiB) cannot bootstrap Rattle, and we have not run
> these commands end-to-end. They are copied from upstream `rattle/README.md`
> and `antt/README.md` (17 Dec 2026). Anything we could not verify is marked
> `TODO-verify`.

## Hardware requirements (upstream numbers)

| Task | CPU | RAM | Disk | Time (upstream) |
|---|---|---|---|---|
| Bootstrap the compiler (`./bootstrap.sh`) | 12 cores (reference) | **32 GiB** | ~10 GB + x86-model checkout | **4–6 hours** |
| Use the compiler (build/verify crates) | — | 16 GiB | ~10 GB | first build checks logic+stdlib ≈ 5 min on 12 cores |
| Rebuild compiler from existing `build/rattle` | — | 32 GiB class | — | ≈ 45 minutes |
| Build AnTT alone (Cargo) | — | 9 GiB | — | ≈ 15 minutes |
| Full test suite (`bazel test //...`) | 12 cores | 32 GiB | 100 GB | ≈ 90 + 45 minutes |

Platform requirements: **x86-64 Linux with AVX2**, gcc, network access,
[Bazelisk](https://bazel.build/install/bazelisk) installed as `bazel`, and for
bootstrap additionally rustup, Bash 4.4+, GNU coreutils 8.31+, and the
`x86-model/` tree from the same repo (upstream `rattle/README.md`). The
machine model assumes an x86-64-v3 processor and a kernel behaving as Linux
6.18 intends (upstream `rattle/docs/THREAT_MODEL.md`) — an AVX2-only machine
may build the compiler but sits below the model's stated assumption;
`TODO-verify` on real hardware.

## Path A — full bootstrap (exact upstream commands)

```sh
git clone https://github.com/anthropics/rattle
cd rattle/rattle
(cd ../antt && rustup target add x86_64-unknown-linux-musl)
./bootstrap.sh
```

What that does (upstream `rattle/README.md`): Cargo builds AnTT; AnTT runs a
small reference compiler written in AnTT to compile the real compiler's
source; the compiler then rebuilds itself four times, the last two O3 builds
required to match byte for byte. Result: `build/rattle`. Expect long silences
— "a healthy run can be silent for an hour" — and a harmless note that some
functions aren't compiled.

Then, from `rattle/rattle/`:

```sh
echo hello | bazel run //tests/programs/cat   # prove + run a stdin-copying program
bazel test //tests/runner/stack:stack_test    # run a crate's #[test] functions
```

After editing the compiler or logic, `./bootstrap.sh build/rattle` rebuilds
from your existing compiler in ~45 minutes instead of starting over.

## Path B — AnTT only (the lighter on-ramp)

AnTT is where contracts, specs and proofs live, and it builds with ordinary
Cargo (upstream `antt/README.md`): rustup (fetches the pinned Rust 1.99
nightly), a C compiler for mimalloc, ~15 minutes, 9 GiB RAM.

```sh
git clone https://github.com/anthropics/rattle
cd rattle/antt
cargo build --release -p antt -p antt-core
```

Then read `antt/docs/primer.md` and check small `.antt` projects with
`antt check`. You cannot compile `.rt` programs this way, but you *can* learn
the entire spec/proof vocabulary — which, per
[04](04-contracts-and-proofs.md), is most of the skill — on a machine a
quarter the size. Note AnTT is only extensively tested on x86-64 Linux;
upstream can't vouch for other targets.

## Cloud VM sizing

If you rent a machine for the bootstrap, size for RAM first, cores second:

- **Minimum viable:** 12+ vCPU, 32 GiB RAM, 50 GB disk, x86-64 with AVX2
  (x86-64-v3 preferred, per the model assumption above). This matches
  upstream's reference numbers; expect the 4–6 hour window.
- **Comfortable:** 16 vCPU / 64 GiB. AnTT checks Mathlib in ~6 minutes on 16
  cores (preliminary, upstream `antt/README.md`), so extra cores do get used;
  extra RAM mostly buys headroom against OOM kills mid-bootstrap.
- **Avoid:** ARM instances (wrong target entirely), burstable-CPU instances
  (a 4–6 hour full-tilt build will exhaust credits), and anything under
  32 GiB — an OOM kill at hour five is the most expensive outcome.

Cost-saving tips:

1. **Spot/preemptible is risky for a 4–6 hour monolithic build.** If you use
   it, snapshot the disk after `build/rattle` exists; the compiler binary is
   the asset, the VM is disposable. `TODO-verify`: whether `bootstrap.sh`
   resumes cleanly after interruption — upstream doesn't say, so assume not.
2. **Bootstrap once, then shrink.** Day-to-day crate verification needs
   16 GiB, not 32. Bootstrap on the big VM, copy `build/rattle` (and the
   Bazel cache, if you trust it — see the cache warning in
   [06](06-verification-chain-and-trust-gaps.md)) to a smaller machine.
3. **Don't run the full test suite on the meter** unless you mean it:
   ~2¼ hours and 100 GB of disk on 12 cores. Run targeted tests instead
   (`bazel test //tests/runner/stack:stack_test`).
4. **Learn on AnTT first (Path B), rent later.** Arriving at the big VM
   already fluent in specs/proofs means the expensive hours are spent
   verifying, not debugging syntax.
5. **Check AVX2/v3 before paying**: `grep -m1 flags /proc/cpuinfo`. No AVX2,
   no Rattle.

## Using Rattle from your own Bazel module

Upstream `rattle/tests/outside` is the template: a `MODULE.bazel` with a
`local_path_override` pointing at the `rattle/` folder of your clone, and
`rattle_library` / `rattle_binary` rules from `@rattle//bazel:rules.bzl`.
Our [examples](../examples/README.md) follow exactly that layout. There is no
package registry — monorepo-style, path-based dependency is the only route
(upstream open questions).

## Iteration speed once built

- `bazel run //PACKAGE:NAME.dev` — incremental checking, rechecks only what
  changed; `-- --only PREFIX` narrows to specific functions. No verdict;
  a normal `bazel build` is still the real verification.
- `proved = False` in a rule, or `rattle build --unproved` — skips proofs for
  fast iteration. **No guarantees at all** in this mode; upstream warns even
  safe code can corrupt memory. Never ship or trust an unproved build.
- `o3 = True` in a binary's rule for the optimized executable.

## Troubleshooting expectations

- **Silent for an hour during bootstrap** — normal, per upstream.
- **OOM** — you are under 32 GiB or sharing the machine; there is no
  documented low-memory mode.
- **Stale-cache weirdness** — AnTT has accepted false statements from stale
  caches; after moving/editing library files, delete checked files and
  `.cache` folders and rebuild (upstream `rattle/docs/THREAT_MODEL.md`).
  Details in [09](09-complementary-tools.md#proof-debugging-workflow).

## خلاصه فارسی

باینری آماده وجود ندارد؛ یا کامپایلر را از سورس بوت‌استرپ می‌کنی (۴ تا ۶ ساعت،
۱۲ هسته، ۳۲ گیگ رم، لینوکس x86-64 با AVX2، به‌علاوه rustup و Bazelisk) یا مسیر
سبک‌تر را می‌روی: فقط AnTT با Cargo (حدود ۱۵ دقیقه، ۹ گیگ رم) تا زبان قرارداد و
اثبات را یاد بگیری. برای ماشین ابری اول رم را سایز کن (۳۲ گیگ حداقل، ۱۶ هسته و
۶۴ گیگ راحت‌تر)، از ARM و CPUهای burstable دوری کن، یک‌بار بوت‌استرپ کن و بعد
روی ماشین کوچک‌تر (۱۶ گیگ) ادامه بده. ما این دستورها را روی ماشین خودمان اجرا
نکرده‌ایم؛ عیناً از README رسمی پروژه‌اند.
