# Compile & proof log — 2026-12-19

All four examples were **compiled and proved** (`rattle-run --proved`, verdict
produced, test program exited 7) on a 4-core / 7 GiB x86-64 Linux VM, using the
unofficial [rattleup](https://github.com/mikamika06/rattleup) prebuilt toolchain
instead of bootstrapping Rattle ourselves.

## Toolchain provenance (checked before running anything)

- rattleup is **unofficial**, by one GitHub user (`mikamika06`, repo created
  2026-12-18), not affiliated with Anthropic. Its README documents the build:
  one bootstrap of unmodified upstream `anthropics/rattle` commit
  `3237c1496bb7566637d2bacf51c67d8c984d4e56` on a rented AMD EPYC server,
  bootstrap stages 4 and 5 equal byte for byte.
- We downloaded the pinned release asset ourselves (no `curl | sh`):
  `rattle-3237c1496/rattle-x86_64-linux.tar.zst` (924,747,905 bytes).
  SHA-256 `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`
  matched both the `.sha256` file beside it and the hash printed in the
  rattleup README. (Same-origin checksum: detects a damaged download, not a
  replaced one — rattleup says this itself.)
- Inside, `bin/rattle` SHA-256
  `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` matched
  `BUILD-INFO` and the README. `bin/rattle-run` is a readable shell script;
  it runs the compiler's `bodies`, `theorem` and `verdict` steps against the
  archive's recorded library proofs (taken on trust from that build).
- Caveats that remain: the compiler binary itself is not verified (upstream
  says so), the front end is trusted, and you are trusting rattleup's build
  machine. Rattle is a research preview, not for production.

## Smoke tests (upstream examples bundled in the archive)

```sh
rattle-run examples/hello.rt            # prints hello, exit 0 (unproved)
rattle-run --proved --threads 2 examples/width   # proved, exit 6 as upstream expects
```

## Our examples

Each example is a crate with `src/main.rt` (contract functions + a small
`main` test that exits 7 on success), `specs/Lib.antt`, `proofs/`.

```sh
rattle-run --proved --threads 2 examples/01-saturating-add
rattle-run --proved --threads 2 --name binary_search examples/02-binary-search
rattle-run --proved --threads 2 examples/03-fa-digit
rattle-run --proved --threads 2 examples/04-jalali-leap
# each: verdict produced, program runs, exit 7
```

Each proved build took roughly 10–35 s on this VM. `--name binary_search`
is needed for example 02 because its proof files import
`Rattle.binary_search.…` (the crate name).

## What the compiler taught us (fixes made along the way)

1. **Persian comments are rejected** — a source file can't hold ZWNJ etc.
   Persian explanations live in the READMEs; source comments are English.
2. **Range contracts**: `requires { 48 ≤ c × c ≤ 57 }` did not give the
   prover usable hypotheses; two separate `requires` clauses did. Example 03
   now pins each bound in its own clause.
3. **Binary search (02)** initially left exactly one open goal:
   `returns-clause-miss`. The invariant now also carries "key absent below
   `low` and at-or-above `high`". Its init goal needed the
   `get_elem?-eq-none` lemma as a `grind` hint; preservation closed once
   sortedness was restated **pairwise** in `specs/Lib.antt`
   (earlier elements never exceed later ones) instead of the adjacent-pair
   recursive form.

## Honest scope

"Proved" here means: the rattleup-packaged compiler checked our contracts
and produced a verdict + executable, reusing its recorded standard-library
proofs. It does not mean the compiler, the library proofs, or rattleup's
build were independently verified by us.

## Update 2026-12-19 (later same day): three more proved examples

Examples 05–07 were added and proved the same way (`rattle-run --proved
--threads 2`, verdict produced, test program exits 7):

```sh
rattle-run --proved --threads 2 examples/05-ledger-core   # withdraw/deposit
rattle-run --proved --threads 2 examples/06-safe-parser   # digit parsing
rattle-run --proved --threads 2 examples/07-jalali-date   # month lengths
```

Lesson: `≤`/`≥` are contract syntax only — code bodies need `<=`/`>=`
(the compiler rejects the Unicode operators in expressions). Seven
examples total, all proved. CI now re-proves all seven on every push
and weekly (`.github/workflows/prove.yml`).
