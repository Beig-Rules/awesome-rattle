# Examples — مثال‌ها

Seven small, contract-first Rattle crates. Each keeps the code tiny so the
contract is the interesting part. Mirrored from the companion repo
[Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
(Rattle by Example — مثال‌های Rattle), where the same crates live with
Persian/English explanations; improvements should land in both places.

> [!WARNING]
> **Honest status.** Rattle is a research preview (not maintained, not
> security audited, x86-64 Linux only; upstream bootstrap = 4–6 hours on
> 12 cores with 32 GiB RAM). On 2026-12-19 **all seven examples were compiled
> and proved** on our 4-core/7 GiB VM with the unofficial
> [rattleup](https://github.com/mikamika06/rattleup) prebuilt toolchain
> (upstream commit `3237c1496bb7`; archive + compiler checksums verified
> against the rattleup README; the compiler binary itself is unverified and
> its recorded library proofs are taken on trust). Full log:
> [../research/compile-log.md](../research/compile-log.md).

## Index

| # | Example | Contract idea | Pattern source (upstream) |
|---|---|---|---|
| 01 | [Saturating addition](01-saturating-add/README.md) | `ensures { result ≡ specs.sat_add x y }` — overflow saturates at `u32::MAX` | `max` example, `rattle/docs/GUIDE.md` |
| 02 | [Binary search](02-binary-search/README.md) | Sortedness `requires`; hit/miss named `ensures` | `find` example, `skills/rattle/SKILL.md` |
| 03 | [Persian digit conversion](03-fa-digit/README.md) | Codepoint ranges (ASCII ⇄ U+06F0..U+06F9) pinned both sides | Clause shapes, `rattle/docs/GUIDE.md` |
| 04 | [Jalali leap year](04-jalali-leap/README.md) | 33-year cycle as spec function; 1403 leap, 1404 not | Bool-equality clauses, `skills/rattle/SKILL.md` |
| 05 | [Ledger core](05-ledger-core/README.md) | `requires { amount ≤ balance }`; money conserved | Clause shapes, `rattle/docs/GUIDE.md` |
| 06 | [Overflow-safe digit parser](06-safe-parser/README.md) | Digit ranges pinned; result ≤ 99 | Range clauses (example 03) |
| 07 | [Jalali date validity](07-jalali-date/README.md) | Month-length model; Esfand 29/30 | Bool/model clauses (example 04) |

## Layout

Each example is a crate in upstream's layout:

```
01-saturating-add/
  BUILD.bazel      # rattle_library rule
  src/main.rt      # contract functions + test main (exits 7)
  specs/Lib.antt   # mathematical vocabulary (spec functions)
  proofs/Lib.antt  # default tactic + goal answers
  proofs/Invariants.antt   # loop invariants (example 02)
```

`MODULE.bazel` in this folder follows upstream `rattle/tests/outside`: a
`local_path_override` pointing at the `rattle/` folder of an
[anthropics/rattle](https://github.com/anthropics/rattle) clone placed next
to this repo (`../../rattle/rattle` from here — adjust if your clone lives
elsewhere).

## Building & proving

With the unofficial [rattleup](https://github.com/mikamika06/rattleup)
toolchain installed (`~/.rattle/bin` on PATH), from the repo root:

```sh
rattle-run --proved examples/01-saturating-add
rattle-run --proved --name binary_search examples/02-binary-search
rattle-run --proved examples/03-fa-digit
rattle-run --proved examples/04-jalali-leap
rattle-run --proved examples/05-ledger-core
rattle-run --proved examples/06-safe-parser
rattle-run --proved examples/07-jalali-date
# each exits 7: proved, test in main passed
```

`--name binary_search` matters for 02: its proof files import
`Rattle.binary_search.…`. From-scratch alternative: bootstrap upstream
([02 — Install & bootstrap](../docs/02-install-and-bootstrap.md)) and use the
Bazel layout (`MODULE.bazel` here follows upstream `rattle/tests/outside`).

## مثال‌ها به فارسی

هفت مثال کوچک و قراردادمحور: جمع اشباعی، جستجوی دودویی، تبدیل رقم فارسی،
سال کبیسه‌ی جلالی، هسته‌ی دفترکل، پارسِر امن ارقام و اعتبار تاریخ جلالی.
این مثال‌ها از ریپوی همراه [rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
آینه شده‌اند. هر هفت مثال در ۱۹ دسامبر ۲۰۲۶ با تولچین آماده‌ی غیررسمی rattleup
روی ماشین ۴ هسته‌ای/۷ گیگی ما کامپایل و اثبات شدند (لاگ کامل در
research/compile-log.md).

---

Part of [awesome-rattle](../README.md) · © 2026 [Beig-Rules](https://github.com/Beig-Rules)
