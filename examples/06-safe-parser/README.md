# 06 — Overflow-safe digit parser

Parsing that cannot overflow: inputs are pinned to ASCII digits by
`requires`, outputs are pinned to small ranges by `ensures`.

**Contract:** `parse_digit` needs `48 ≤ c ≤ 57` (separate clauses) and
guarantees `result ≡ c - 48` with `result ≤ 9`; `parse_two` composes it and
guarantees `result ≤ 99`. No input can make the arithmetic wrap.

**قرارداد:** ورودی با `requires` به رقم‌های ASCII قفل شده و خروجی با
`ensures` به بازه‌ی کوچک (حداکثر ۹ و ۹۹)؛ پس هیچ ورودی‌ای سرریز نمی‌سازد.

Pattern source: range-clause shapes from upstream `rattle/docs/GUIDE.md` (see example 03).
Status: **compiled and proved** 2026-12-19 with the unofficial rattleup toolchain (upstream commit 3237c1496); the test program exits 7. See the root README status box.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
