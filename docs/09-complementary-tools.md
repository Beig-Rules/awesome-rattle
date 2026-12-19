# 09 — Rattle tools: Bazel, musl, agent skills, CI & editor setup

← [08 — Project ideas](08-project-ideas.md) · Next: [10 — FAQ & myths](10-faq-and-myths.md)

*Complementary tools for Rattle development: Bazel/Bazelisk, the musl target, Claude/Cursor agent skills, CI and proof debugging.*

Rattle doesn't live alone: Bazel builds it, musl is its libc story, agent
skills teach models to write it, and your editor/CI choices decide whether
proving feels like a loop or a slog. Only tools upstream actually documents
are described as fact; workflow advice is labelled as ours.

## Bazel + Bazelisk

- Install [Bazelisk](https://bazel.build/install/bazelisk) as `bazel`
  (upstream requirement). Bazelisk reads `.bazelversion` and fetches the
  pinned Bazel — important because Rattle's rules are version-sensitive
  (`TODO-verify`: exact pinned version lives in `rattle/.bazelversion`).
- Crates are `rattle_library` / `rattle_binary` rules from
  `@rattle//bazel:rules.bzl`; your module reaches them via
  `local_path_override` pointing at the `rattle/` folder of your clone
  (template: upstream `rattle/tests/outside`). No package registry exists.
- Rule knobs that matter: `deps = ["@rattle//library/std"]`,
  `o3 = True` (optimized binary), `proved = False` (skip proofs — no
  guarantees, never ship), `axioms = [...]` (opt-in classical axioms),
  `const_eval = True` (needed for `thread_local!` / library-calling
  statics).
- Iteration: `bazel run //PACKAGE:NAME.dev [-- --only PREFIX]` for
  incremental checking; `bazel build` for the real verdict;
  `bazel test //tests/runner/stack:stack_test`-style targets for `#[test]`
  functions. Tests run unverified programs — upstream recommends a sandbox.

## The musl target

Bootstrap needs `rustup target add x86_64-unknown-linux-musl` inside `antt/`
(upstream `rattle/README.md`): the `rattle` executable statically links AnTT
and musl, and Rattle targets x86-64 Linux **with no glibc**. Consequences:
binaries are self-contained Linux executables, and anything assuming glibc
behaviour (NSS, locale archives, some resolver paths) is out of scope —
consistent with the stdlib limits in [03](03-language-tour.md).

## Agent skills (Claude, Cursor, any Agent-Skills tool)

Upstream ships two skills in the Agent Skills format (`skills/rattle`,
`skills/antt`); the root README's instruction is: "copy them into your tool's
folder of skills." `AGENTS.md` in the repo root routes agents: Rattle code →
read `skills/rattle/SKILL.md` then `skills/antt/SKILL.md`; AnTT → the AnTT
skill. Check for `rattle/build/rattle` before starting a bootstrap.

Practical usage (our workflow advice, grounded in the skill contents):

- **Claude Code / Claude:** copy `skills/rattle` and `skills/antt` into your
  skills directory; the rattle skill's loop (spec → `.dev` check → read open
  goals → invariant/lemma → `bazel build` exit 0) is written to be followed
  literally, including "never weaken a contract to get a pass".
- **Cursor / other editors with agent rules:** point the agent at the same two
  `SKILL.md` files as context/rules; they are plain Markdown with YAML
  frontmatter. `TODO-verify` per-tool skill discovery — the format is
  standard, the folder conventions differ.
- **Any model:** paste the skill's import block and clause-shape table into
  context before asking for `.rt`/`.antt` code. Models hallucinate Rust
  habits (runtime checks, `Drop` everywhere, iterator chains) that Rattle
  rejects; the skill's "Rust habits that fail" list is the antidote.
- **Review discipline:** an agent's green build is evidence, not proof of
  intent. Read the contracts and printed axioms yourself
  ([06](06-verification-chain-and-trust-gaps.md)).

## CI design (our recommendations)

No upstream CI template exists, so design for the constraints:

1. **Two lanes.** Fast lane: `rattle build --unproved` / `proved = False`
   compile-check on every push (catches syntax/type errors in minutes).
   Proof lane: full `bazel build` on a self-hosted x86-64 runner with
   ≥16 GiB RAM, nightly or on-demand — verification is the expensive part.
2. **Cache with paranoia.** Bazel/AnTT caches are part of the trusted base;
   never share them across trust boundaries, and never restore a cache
   produced by untrusted jobs (upstream threat model). Pin cache keys to the
   exact Rattle commit.
3. **Axiom gate.** Fail CI if printed axioms / `NAME.verdict.axioms` change
   unexpectedly — that diff is a security-relevant event.
4. **Bootstrap once, publish the binary to your own artifact store** (with
   hashes), so CI doesn't re-run a 4–6 hour bootstrap. You are trusting that
   binary; record how it was built.
5. **Fresh-cache recheck** of headline theorems with `antt-core` on release
   builds ([05](05-antt-proof-assistant.md)).

## Editor setup

- **AnTT:** `antt lsp` is a language server; `antt/editors/` contains
  grammars. Wire the LSP into your editor for `.antt` files first — specs and
  proofs are where you spend your time.
- **Rattle `.rt`:** upstream documents a formatter (`rattle/tools/format`)
  and a tracer (`rattle/tools/tracer`); no `.rt` language server is
  documented in the files we read (`TODO-verify`). Practical fallback:
  Rust syntax highlighting for `.rt` (close enough), AnTT grammar for
  `.antt`, and the `.dev` incremental checker in a terminal as your
  diagnostics loop.
- **Unicode input:** contracts use `≡ ≤ ℕ ℤ × ⊎ → ∷ λ`. Set up snippets/
  compose keys for these before your first proof session; copy-pasting from
  the skill file works but slows the loop.

## Proof debugging workflow

Condensed from upstream `skills/rattle/SKILL.md` + threat model:

1. **Invariant first.** Give every loop its invariant before chasing goals;
   most "impossible" goals are missing invariant facts.
2. **Read the printed facts.** A goal may use exactly the facts printed above
   it. Ask: is the goal *true* from those facts? No → strengthen invariant or
   callee `ensures`. Yes → lemma into the ruleset, or answer the one goal.
3. **Filter output:** `grep -E '^error|^    goal'` on long builds.
4. **Counterexample values are information.** `grind_qf`/`omega` printing
   values that break the goal: real values = bug or weak invariant;
   impossible values = missing fact.
5. **`grind` timeout ≠ false goal.** Split into typed steps with
   `grind_qf only (…)`; give lemmas/quantified facts their arguments.
6. **Search for existing lemmas before proving your own** — the skill's
   `references/lemmas.md` and its grep recipe over `antt/lib` +
   `rattle/library/*/specs`.
7. **Cache hygiene.** After moving/editing library files, delete checked
   files and `.cache` folders and rebuild; never edit files mid-build.
   Stale caches have accepted false statements ([06](06-verification-chain-and-trust-gaps.md)).
8. **Never cheat the contract.** Weakening `ensures`, strengthening
   `requires`, `proved = False`, or surprise axioms to get green is the one
   unforgivable move — report the open goal instead.

## خلاصه فارسی

ابزارهای مکمل: Bazelisk به‌جای Bazel (نسخه‌ی پین‌شده را می‌گیرد)، قانون‌های
`rattle_library`/`rattle_binary` با `local_path_override`، تارگت musl برای
باینری استاتیک بدون glibc، و دو اسکیل ایجنت رسمی (`skills/rattle` و
`skills/antt`) که در Claude و Cursor و هر ابزار Agent-Skills کپی می‌شوند.
برای CI دو مسیر پیشنهاد می‌کنیم: سریعِ بدون اثبات برای هر push و مسیر اثبات کامل
روی رانر x86-64 با کشِ غیرمشترک و گیت روی آکسیوم‌ها. ویرایشگر: `antt lsp` برای
فایل‌های `.antt` و هایلایت Rust برای `.rt`. دیباگ اثبات: اول invariant، بعد
خواندن فکت‌های چاپ‌شده، و هرگز ضعیف‌کردن قرارداد برای سبز شدن بیلد.
