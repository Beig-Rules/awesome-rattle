# 02 — Binary search

Binary search with the contract doing the talking:

- **Precondition** `requires { specs.sorted items.now }` — callers must prove
  the slice is sorted; nothing checks it at run time.
- **Postconditions** — `hit`: a returned index really holds `key`;
  `miss`: `None` means `key` occurs nowhere.

**قرارداد:** پیش‌شرط مرتب بودن برش است و فراخواننده باید آن را اثبات کند؛
پس‌شرط می‌گوید شاخص برگشتی واقعاً کلید را دارد و `None` یعنی کلید هیچ‌جا نیست.

Pattern source: `find` example in upstream `skills/rattle/SKILL.md`.
The loop invariant in `proofs/Invariants.antt` is a sketch (marked TODO-verify):
closing the `miss` clause needs the sortedness facts spelled out there.
Status: not compiled by us — see the honesty box in the root README.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
