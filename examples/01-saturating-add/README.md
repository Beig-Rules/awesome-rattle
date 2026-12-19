# 01 — Saturating addition

`x + y` capped at `u32::MAX`: overflow becomes saturation, never a wrap or a panic.

**Contract:** `ensures { result ≡ specs.sat_add x y }` — the result equals the
mathematical model in `specs/Lib.antt` (the smaller of `x + y` and 4294967295),
plus a named `bounded` clause restating the ceiling.

**قرارداد:** نتیجه دقیقاً برابر مدل ریاضی در `specs/Lib.antt` است؛ یعنی کوچک‌ترِ
«x + y» و سقف u32. سرریز نه دور می‌زند نه panic می‌کند.

Pattern source: `max` example in upstream `rattle/docs/GUIDE.md`.
Status: **compiled and proved** 2026-12-19 with the unofficial rattleup toolchain (upstream commit 3237c1496); the test program exits 7. See the root README status box.

---
Part of [awesome-rattle](../../README.md) · [Examples index](../README.md) · Companion repo: [Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
