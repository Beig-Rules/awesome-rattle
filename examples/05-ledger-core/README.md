# 05 — Ledger core (balance never negative)

A money balance that cannot go negative: `withdraw` is only callable when
`amount ≤ balance`, and `deposit` saturates at `u32::MAX`.

**Contract:** `requires { amount ≤ balance }` +
`ensures { result + amount ≡ balance }` — the new balance plus the withdrawn
amount reconstructs the old balance, so money is never created or lost.
`deposit` reuses the saturating-add model from example 01.

**قرارداد:** برداشت فقط وقتی مجاز است که مبلغ از موجودی بیشتر نباشد و
«موجودی جدید + مبلغ برداشت = موجودی قبلی» همیشه برقرار است؛ یعنی پول نه
ساخته می‌شود نه گم. واریز هم مثل مثال ۰۱ روی سقف u32 اشباع می‌شود.

Pattern source: clause shapes from upstream `rattle/docs/GUIDE.md`.
Status: **compiled and proved** 2026-12-19 with the unofficial rattleup toolchain (upstream commit 3237c1496); the test program exits 7. See the root README status box.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
