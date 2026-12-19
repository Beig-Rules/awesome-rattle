# r/ProgrammingLanguages draft — awesome-rattle

**Title:** Rattle (Anthropic): dependent contracts + verified backend to x86 bytes — I mapped the verification chain and its trust gaps

**Body:**

Anthropic's Rattle (Dec 17, Apache-2.0, research preview, unmaintained)
is worth this subreddit's attention for the architecture, whatever you
think of the product framing:

- Rust-like surface language; contracts (`requires`/`ensures`) are
  propositions in AnTT, a predicative Cartesian cubical type theory with
  higher inductive types, univalence with computational content, tactics
  as bidirectional checking rules (no mutable goal state), controlled
  unfolding, and a small rechecking kernel. A slow kernel was verified via
  Aeneas in a model-existence sense; the fast kernel is unverified.
- Proofs are about MIR (formal semantics); a verified self-hosted O3
  backend carries them to x86-64 Linux executable bytes against a formal
  x86/Linux model (Lean + AnTT versions; Linux boots on the model).
- The compiler bootstraps from AnTT: Cargo builds AnTT, AnTT runs a
  reference compiler written in AnTT, then self-hosting rebuilds with
  byte-identical final builds. 4–6 hours, 12 cores, 32 GiB.
- Demos: verified zlib (preliminary ~1.5× libdeflate, AVX-512 assembly
  proved), verified ray tracer (physics over reals → SIMD/threads),
  verified expression compiler, ~all of Mathlib translated into AnTT
  (230k+ theorems, ~6 min cold check on 16 cores, preliminary).

The part I found most valuable is upstream's threat model: frontend
lowering is trusted (surface language has no defined semantics yet), AnTT
kernel/elaborator/cache are trusted and unaudited, the machine model is
tested not proved to match hardware, stack overflow is allowed at any
call by the backend theorem, FFI contracts are axioms, and there are
documented soundness holes (stale caches, custom-axiom inference,
misleading contract patterns). "Verified down to the bytes" is true
relative to a precisely enumerated trusted base — which is exactly how it
should be presented.

I wrote awesome-rattle, a 12-chapter guide with the chain/trust-gap map,
language tour, contracts/proofs workflow, AnTT overview, ranked use
cases, and project ideas with contract sketches, plus four small
examples. Honest label: my machine can't bootstrap Rattle, so examples
are traced to upstream's guide/skill and not compiled/proved by me;
uncertain spots are marked TODO-verify.

https://github.com/Beig-Rules/awesome-rattle

Curious what PL folks make of the design centre: explicitly built for
agent-authored code+proofs, with shipped agent skills. Is "specify →
generate → machine-check" where verification finally scales, or does the
trusted-base list eat the win?
