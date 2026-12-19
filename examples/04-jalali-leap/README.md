# 04 — Jalali leap year

The Persian calendar's 33-year cycle: a year is leap iff `year % 33` is one of
1, 5, 9, 13, 17, 22, 26, 30. Sanity anchors: **1403 is leap** (1403 % 33 = 17),
**1404 is not** (1404 % 33 = 18).

**قرارداد:** نتیجه دقیقاً برابر مدل ریاضی قاعده‌ی ۳۳ ساله در `specs/Lib.antt`
است؛ ۱۴۰۳ کبیسه و ۱۴۰۴ غیرکبیسه.

Pattern source: Bool-equality clauses in upstream `skills/rattle/SKILL.md`.
Status: not compiled by us — see the honesty box in the root README.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
