# Show HN draft — awesome-rattle

**Title:** Show HN: awesome-rattle – an A-to-Z field guide to Anthropic's Rattle verified language

**URL:** https://github.com/Beig-Rules/awesome-rattle

**Text:**

Anthropic released Rattle on Dec 17: a Rust-like language where functions
carry requires/ensures contracts written in AnTT (a new proof assistant),
and a verified backend carries the guarantee down to the executable's x86
bytes. The demos are remarkable — a verified zlib beating libdeflate in
their preliminary benchmark, a verified ray tracer, nearly all of Mathlib
translated into AnTT.

It's also a research preview in the fullest sense: not maintained, not
security audited, x86-64 Linux only, no binaries, and bootstrapping the
compiler takes 4–6 hours on 12 cores with 32 GiB of RAM. The frontend is
trusted and AnTT itself is unverified; upstream publishes its known holes
in a threat-model doc, which I wish more projects did.

I wrote the guide I wanted while reading it: 12 chapters covering what it
is, install/bootstrap (including cloud-VM sizing and the lighter AnTT-only
path, ~15 min/9 GiB), a language tour, contracts and proofs, AnTT itself, a
trust-gap map of the whole verification chain, ranked use cases and
anti-use-cases, project ideas with contract sketches, complementary tools
(Bazel, agent skills, CI), FAQ/myths, verified resources, and an
English/Persian glossary. Plus four small contract-first examples
(saturating addition, binary search, Persian digit conversion, Jalali leap
year).

Honest disclosure: my machine can't bootstrap Rattle (4 cores/7 GiB), so
the examples are written from upstream's guide and agent skill, pattern-
traced per example, and explicitly not compiled/proved by me. If you have
a 32 GiB x86-64 Linux box, building the examples and reporting the open
goals would be genuinely valuable — the repo says exactly how.

Every chapter also ends with a Persian summary; the examples use Persian
digits and the Jalali calendar as worked material.
