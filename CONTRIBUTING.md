# Contributing to awesome-rattle

Thanks for helping. This repo is a field guide to
[anthropics/rattle](https://github.com/anthropics/rattle) — a research
preview that is not maintained upstream and accepts no contributions there.
Contributions *here* (guide, examples, translations) are welcome.

## The one rule: honesty about verification

- Never claim code was compiled or proved unless you ran it. State the
  machine, the Rattle commit, and the exact command.
- Every syntax/API claim must trace to an upstream file (cite it:
  `rattle/docs/GUIDE.md`, `skills/rattle/SKILL.md`, …). If you can't trace
  it, mark it `TODO-verify` instead of guessing.
- Contract sketches that aren't real, checked code must be labelled
  "pseudocode sketch" (see [docs/08](docs/08-project-ideas.md)).
- Never weaken a contract, strengthen a `requires`, or add
  `proved = False` / axioms to make an example build. Report the open goal
  instead — that report is itself a valuable contribution.

## Most valuable contributions, ranked

1. **Build the examples** on a machine that can bootstrap Rattle
   (x86-64 Linux, AVX2, 32 GiB RAM, 12+ cores — see
   [docs/02](docs/02-install-and-bootstrap.md)) and open an issue/PR with the
   open goals, or the fixes that close them. Example 02's loop invariant is
   a known sketch.
2. **Correct the guide** where upstream files contradict us — cite the file.
3. **New examples** in the same shape: tiny code, interesting contract,
   `src/` + `specs/` + `proofs/` + `BUILD.bazel`, pattern traced to upstream,
   Persian + English README. Mirror-worthy examples may also land in
   [rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa).
4. **Persian summaries / glossary improvements**
   ([docs/12](docs/12-glossary-fa-en.md)) and other translations.
5. **Verified resource links** for [docs/11](docs/11-community-and-resources.md)
   — only links you have personally confirmed exist.

## Style

- English body, Persian summary (خلاصه فارسی) at the end of each chapter.
- Cross-link chapters with relative links; keep the chapter index in the
  root README in sync.
- Concrete over comprehensive: numbers, commands, and file paths beat
  adjectives. No hype — Rattle's status warning stays wherever it belongs.
- Markdown only; wrap prose at ~80 columns to match existing files.

## Licensing

By contributing you agree your contribution is licensed under the repo's
[MIT License](LICENSE). Upstream Rattle/AnTT material remains Apache-2.0
© 2026 Anthropic PBC; quote sparingly and attribute.

© 2026 [Beig-Rules](https://github.com/Beig-Rules)
