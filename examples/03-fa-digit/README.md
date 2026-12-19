# 03 — Persian digit conversion

ASCII digits `0..9` (U+0030..U+0039) and Persian digits `۰..۹`
(U+06F0..U+06F9) differ by a constant offset of 1728. The contracts pin both
ranges, so a caller can never feed a letter in by accident — the classic
wide-regex-range bug, ruled out by proof instead of by care.

**قرارداد:** ورودی و خروجی هر دو در بازه‌ی دقیق رقم‌ها قفل شده‌اند؛ حرف فارسی
هرگز اشتباهی وارد تبدیل نمی‌شود.

Pattern source: contract clauses in upstream `rattle/docs/GUIDE.md`.
Status: **compiled and proved** 2026-12-19 with the unofficial rattleup toolchain (upstream commit 3237c1496); the test program exits 7. See the root README status box.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
