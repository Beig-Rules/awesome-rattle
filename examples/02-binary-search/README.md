# 02 — Binary search

Binary search with the contract doing the talking:

- **Precondition** `requires { specs.sorted items.now }` — callers must prove
  the slice is sorted; nothing checks it at run time.
- **Postconditions** — `hit`: a returned index really holds `key`;
  `miss`: `None` means `key` occurs nowhere.

**قرارداد:** پیش‌شرط مرتب بودن برش است و فراخواننده باید آن را اثبات کند؛
پس‌شرط می‌گوید شاخص برگشتی واقعاً کلید را دارد و `None` یعنی کلید هیچ‌جا نیست.

Pattern source: `find` example in upstream `skills/rattle/SKILL.md`.
The loop invariant carries bounds plus key-absence below `low` and at-or-above `high`; sortedness is stated pairwise in `specs/Lib.antt`.
Status: **compiled and proved** 2026-12-19 with the unofficial rattleup toolchain (upstream commit 3237c1496); the test program exits 7. See the root README status box.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
