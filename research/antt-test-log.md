# AnTT build/test log — honest outcome

Date: 2026-12-19 (Asia/Tehran). Machine: x86_64, 4 cores, AVX2+AVX-512 present,
7.8 GiB RAM total (only ~281–374 MiB "available" at checks; 1 GiB swap, ~half used),
`/tmp` is a 512 MiB tmpfs.

## Outcome: build NOT completed — blocked before compiling

Three independent blockers, in the order encountered:

1. **No Rust toolchain.** `rustc`, `cargo`, `rustup`, `bazel`/`bazelisk` are all absent
   (`which` empty; `~/.cargo/bin` does not exist). `gcc`, `cc`, `clang`, `git`, `python3` exist.
   Upstream pins `nightly-2026-08-15` (Rust 1.99, minimal profile + clippy/rustfmt) in
   `antt/rust-toolchain.toml`, fetched by rustup.
2. **Clone checkout failed in /tmp.** Command run exactly as tasked:
   `cd /tmp && time git clone --depth 1 https://github.com/anthropics/rattle rattle-upstream`
   - Duration: 3m23.8s real (9.1s user, 1.8s sys) — network-bound.
   - Output: `fatal: unable to checkout working tree` /
     `warning: Clone succeeded, but checkout failed.`
   - `/tmp/rattle-upstream` = 154 MiB afterwards; `/tmp` tmpfs 512 MiB total, 293 MiB free after.
   - The repo is huge: GitHub API `size` = 151161 (KiB), recursive tree truncated at
     58,240 entries (antt ≈24k files, rattle ≈25k files in the truncated listing).
     A full checkout does not fit comfortably in a 512 MiB tmpfs alongside anything else.
   - Note: the pipeline's `EXIT:0` was `tail`'s exit code, not git's.
3. **Execution-risk stop.** After the clone, a system security notice flagged the cloned
   content and prohibited building/running/checking-out its content (including git commands
   inside it) without explicit user go-ahead. Per that notice the build was not attempted
   and no git command was run inside the clone. All upstream reading for this report was
   done through the GitHub API (`contents` endpoint) instead.

## Even without the stop, upstream's own numbers exceed this VM

From `antt/README.md` / `antt/docs/overview.md` (read via API):

- Build command: `cargo build --release -p antt -p antt-core`
- "The build takes about 15 minutes and 9 GiB of memory" (README);
  overview: "15 to 18 minutes, much of that on one thread, and 9 GiB".
- This VM has 7.8 GiB total RAM. `CARGO_BUILD_JOBS=2` might reduce peak memory but
  upstream gives no low-memory recipe; a large single crate can still OOM.
- Only x86-64 Linux is extensively tested (we match: x86_64 + AVX2 ✓).

So the honest verdict: **AnTT was not built and no proof experiments were run.**
Nothing in this report claims otherwise.

## Exact plan to run if approved (on a bigger disk, e.g. ~/workspace)

```sh
# 1. toolchain (rustup minimal; antt/rust-toolchain.toml then pins nightly-2026-08-15)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal
export PATH="$HOME/.cargo/bin:$PATH"

# 2. clone somewhere with >2 GiB free (NOT the 512 MiB /tmp tmpfs)
git clone --depth 1 https://github.com/anthropics/rattle ~/workspace/rattle-upstream

# 3. build AnTT only, time-boxed, peak memory via /usr/bin/time -v
cd ~/workspace/rattle-upstream/antt
CARGO_BUILD_JOBS=2 /usr/bin/time -v cargo build --release -p antt -p antt-core
# binaries: target/release/antt , target/release/antt-core
```

## Proof experiments designed (from skills/antt/SKILL.md), not yet run

Project layout per the skill: `antt-project.json` beside `src/Lib.antt`:

```json
{"name": "demo", "mounts": {"std": "ANTT/lib", "native": "ANTT/lib/native"}, "native-extensions": ["nat"]}
```

Exit codes per skill: 0 accepted, 1 refused, 2 wrong call, 3 limit met.
Cache is trusted — use a fresh `ANTT_CACHE_DIR` (or `--no-cache`) for each verdict.

1. **True claim accepted** (expect exit 0):
   ```antt
   from Prim.Native.Nat use ℕ, ◌+◌
   from std.Path use refl, ◌≡◌
   two-plus-two : 2 + 2 ≡ 4
   two-plus-two = refl
   add-comm-ish : (n : ℕ) → n + 0 ≡ n
   add-comm-ish n = omega
   ```
   Run: `antt check src` → expect 0. Also `antt check --allow-holes src/Lib.antt`
   with a `?goal` hole to see goal printing.
2. **False claim rejected** (expect exit 1):
   ```antt
   from Prim.Native.Nat use ℕ, ◌+◌
   from std.Path use refl, ◌≡◌
   false-claim : 2 + 2 ≡ 5
   false-claim = refl
   ```
   And a tactic version (`= omega`) — skill says omega prints counterexample values.
3. **Fake axiom rejected** (expect exit 1): `axiom` is "refused unless the project
   lists it under `\"axioms\"`" (skill, Habits table):
   ```antt
   from Prim.Native.Nat use ℕ
   from std.Path use ◌≡◌
   axiom everything : (n : ℕ) → n ≡ 0
   ```
   with no `"axioms"` entry in `antt-project.json` → expect refusal naming the axiom.
   Control: add it to `"axioms"` and confirm `antt report` lists it as taken on trust.
4. **Slow-kernel recheck** (upstream's verdict-of-record recipe):
   ```sh
   export ANTT_CACHE_DIR=$(mktemp -d)
   antt check src
   antt-core --show demo.two-plus-two $ANTT_CACHE_DIR
   ```

Record for each: exact command, exit code, first error lines, wall time.
