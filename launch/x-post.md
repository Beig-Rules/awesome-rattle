# X post drafts — awesome-rattle

## Single post (≤280 chars)

Anthropic's Rattle: Rust-like, contracts in a proof assistant, verified down to x86 bytes. Research preview, not production — so I wrote the honest A-to-Z guide: bootstrap, contracts, trust gaps, examples. 🐍
https://github.com/Beig-Rules/awesome-rattle

## Thread version

1/ Anthropic released Rattle (Dec 17): a Rust-like verified language.
Functions carry requires/ensures contracts in AnTT, a new proof assistant,
and a verified backend carries the guarantee to the executable's x86 bytes.
Demos: verified zlib, verified ray tracer, ~all of Mathlib in AnTT.

2/ The honest part: research preview. Not maintained, not audited, x86-64
Linux only, no binaries, bootstrap = 4–6h on 12 cores / 32 GiB. Frontend
trusted, AnTT unverified, known holes published in upstream's threat model.

3/ I wrote awesome-rattle: 12 chapters — install/bootstrap + VM sizing,
language tour, contracts & proofs, AnTT, verification chain & trust gaps,
ranked use cases, project ideas with contract sketches, FAQ/myths,
EN/FA glossary. Plus 4 contract-first examples.

4/ Disclosure: my machine can't bootstrap it, so examples are pattern-traced
from upstream's guide/skill, labelled not compiled/proved by me. Have a
32 GiB Linux box? Building them + reporting open goals = best contribution.
⭐ https://github.com/Beig-Rules/awesome-rattle
