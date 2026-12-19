# r/rust draft — awesome-rattle

**Title:** I wrote an A-to-Z guide to Anthropic's Rattle (Rust-like, contracts proved down to x86 bytes) — including the trust gaps

**Body:**

Rattle (anthropics/rattle, released Dec 17, Apache-2.0) will feel familiar
to Rust programmers — ownership, &/&mut, structs/enums/generics/traits, a
Polonius-based borrow checker — with one big twist: operators create proof
obligations instead of runtime checks. `a + b` means proving no overflow,
`a[i]` proving in-bounds, and functions carry `requires`/`ensures`
contracts in AnTT, a new proof assistant. The backend is verified, so the
guarantee is meant to reach the executable's bytes against a formal
x86/Linux model. There's also a Rust dialect where ordinary Rust-like code
gets memory-safety proofs without contracts.

Before anyone gets excited in the wrong direction: it's a research
preview, not maintained, not audited, x86-64 Linux only, no binaries, and
bootstrapping takes 4–6 hours on 12 cores with 32 GiB RAM. The frontend
lowering to MIR is trusted, AnTT is unverified, and upstream's threat
model lists known holes (stale caches accepting false statements,
misleading contracts, FFI axioms voiding guarantees). Fascinating
engineering, absolutely not a Rust replacement.

I put together awesome-rattle, a 12-chapter field guide: install/bootstrap
with VM sizing and the AnTT-only on-ramp, language tour (linear types by
default, panics abort, optional monomorphization, SIMD), contracts/proofs
workflow, AnTT, the full verification chain and where trust remains,
ranked use/anti-use cases, project ideas with contract sketches, and an
FAQ. Four small examples included (saturating add, binary search, Persian
digits, Jalali leap year).

Disclosure: my machine (4 cores/7 GiB) can't bootstrap it, so examples are
pattern-traced from upstream's guide/skill and labelled not
compiled/proved by me. If you have a big Linux box and feel like building
them, reporting open goals is the most useful contribution possible.

https://github.com/Beig-Rules/awesome-rattle
