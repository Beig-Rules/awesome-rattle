# Examples — مثال‌ها

Four small, contract-first Rattle crates. Each keeps the code tiny so the
contract is the interesting part. Mirrored from the companion repo
[Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
(Rattle by Example — مثال‌های Rattle), where the same crates live with
Persian/English explanations; improvements should land in both places.

> [!WARNING]
> **Honest status.** Rattle is a research preview (not maintained, not
> security audited, x86-64 Linux only, no binaries; bootstrap = 4–6 hours on
> 12 cores with 32 GiB RAM). Our machine (4 cores / 7 GiB) cannot bootstrap
> it, so **these examples were not compiled or proved by us**. Syntax follows
> upstream's guide (`rattle/docs/GUIDE.md`) and agent skill
> (`skills/rattle/SKILL.md`) at the 17 Dec 2026 release, each example's
> README traces its pattern to the upstream source, and open spots are
> marked `TODO-verify`. Building these on a suitable machine and reporting
> the open goals is the most valuable contribution to this repo.

## Index

| # | Example | Contract idea | Pattern source (upstream) |
|---|---|---|---|
| 01 | [Saturating addition](01-saturating-add/README.md) | `ensures { result ≡ specs.sat_add x y }` — overflow saturates at `u32::MAX` | `max` example, `rattle/docs/GUIDE.md` |
| 02 | [Binary search](02-binary-search/README.md) | Sortedness `requires`; hit/miss named `ensures` | `find` example, `skills/rattle/SKILL.md` |
| 03 | [Persian digit conversion](03-fa-digit/README.md) | Codepoint ranges (ASCII ⇄ U+06F0..U+06F9) pinned both sides | Clause shapes, `rattle/docs/GUIDE.md` |
| 04 | [Jalali leap year](04-jalali-leap/README.md) | 33-year cycle as spec function; 1403 leap, 1404 not | Bool-equality clauses, `skills/rattle/SKILL.md` |

## Layout

Each example is a crate in upstream's layout:

```
01-saturating-add/
  BUILD.bazel      # rattle_library rule
  src/lib.rt       # code + contracts
  specs/Lib.antt   # mathematical vocabulary (spec functions)
  proofs/Lib.antt  # default tactic + goal answers
  proofs/Invariants.antt   # loop invariants (example 02)
```

`MODULE.bazel` in this folder follows upstream `rattle/tests/outside`: a
`local_path_override` pointing at the `rattle/` folder of an
[anthropics/rattle](https://github.com/anthropics/rattle) clone placed next
to this repo (`../../rattle/rattle` from here — adjust if your clone lives
elsewhere).

## Building (on a suitable machine)

Bootstrap Rattle first — see [02 — Install & bootstrap](../docs/02-install-and-bootstrap.md)
for hardware, exact upstream commands, and cloud-VM sizing. Then, from this
`examples/` folder:

```sh
bazel build //01-saturating-add:saturating_add        # building also verifies
bazel run //02-binary-search:binary_search.dev        # incremental checking
```

Expect open goals on first build, especially in example 02, whose loop
invariant is a marked sketch: closing the `miss` clause needs the
sortedness facts spelled out in `proofs/Invariants.antt`. That is normal
Rattle workflow ([04 — Contracts & proofs](../docs/04-contracts-and-proofs.md)),
not a sign the examples are broken — but until someone with a big machine
reports back, "not compiled/proved by us" remains the honest label.

## مثال‌ها به فارسی

چهار مثال کوچک و قراردادمحور: جمع اشباعی (سرریز روی سقف می‌ایستد)، جستجوی دودویی
(پیش‌شرط مرتب بودن و پس‌شرط یافت‌شدن/نشدن)، تبدیل رقم فارسی و انگلیسی با بازه‌های
قفل‌شده، و سال کبیسه‌ی جلالی با قاعده‌ی چرخه‌ی ۳۳ ساله (۱۴۰۳ کبیسه، ۱۴۰۴ نیست).
این مثال‌ها از ریپوی همراه [rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa)
آینه شده‌اند. صادقانه: روی ماشین ما کامپایل و اثبات نشده‌اند چون بوت‌استرپ Rattle
۳۲ گیگ رم می‌خواهد؛ اگر ماشین بزرگی داری، بیلدشان کن و هدف‌های باز را گزارش بده.

---

Part of [awesome-rattle](../README.md) · © 2026 [Beig-Rules](https://github.com/Beig-Rules)
