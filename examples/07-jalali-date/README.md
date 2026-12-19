# 07 — Jalali date validity

Jalali (Persian calendar) month lengths and day validity: months 1–6 have
31 days, 7–11 have 30, Esfand (12) has 29, or 30 in a leap year.

**Contract:** `month_len` requires `1 ≤ month ≤ 12` and ensures the result
equals the mathematical model in `specs/Lib.antt`, bounded between 29 and 31.
`is_valid_day` composes it: 30 Esfand is valid only in a leap year.

**قرارداد:** طول ماه‌های جلالی (۳۱، ۳۰ و اسفند ۲۹/۳۰) مدل ریاضی دارد و
نتیجه دقیقاً برابر آن است؛ روز ۳۰ اسفند فقط در سال کبیسه معتبر است.

Pattern source: bool/model clauses from upstream `skills/rattle/SKILL.md` (see example 04).
Status: **compiled and proved** 2026-12-19 with the unofficial rattleup toolchain (upstream commit 3237c1496); the test program exits 7. See the root README status box.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
