# 🐍 Rattle Programming Language — Awesome Rattle Guide, A to Z

![Rattle programming language by Anthropic — contracts, proofs and AnTT, explained in English and Persian](docs/og.png)

**The Rattle programming language is Anthropic's Rust-like verified language (زبان برنامه‌نویسی Rattle، «رتل»، از Anthropic): functions carry `requires`/`ensures` contracts written in the AnTT proof assistant.**
**The compiler turns contracts into proof obligations and carries the guarantee through a verified backend, down to the executable's x86 bytes.**
**This repo is the missing field guide: what it is, how to build it, how to write and prove programs, where it shines, and what to build with it.**

[![Latest release](https://img.shields.io/github/v/release/Beig-Rules/awesome-rattle)](https://github.com/Beig-Rules/awesome-rattle/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/Beig-Rules/awesome-rattle/blob/main/LICENSE)
[![Stars](https://img.shields.io/github/stars/Beig-Rules/awesome-rattle?style=social)](https://github.com/Beig-Rules/awesome-rattle)
[![Prove examples](https://github.com/Beig-Rules/awesome-rattle/actions/workflows/prove.yml/badge.svg)](https://github.com/Beig-Rules/awesome-rattle/actions/workflows/prove.yml)
[![Proved examples](https://img.shields.io/badge/proved%20examples-7-brightgreen.svg)](examples/README.md)

> [!WARNING]
> **Honest status, up front.** Rattle ([anthropics/rattle](https://github.com/anthropics/rattle),
> released 17 Dec 2026, Apache-2.0) is a **research preview: not maintained, not
> accepting contributions, not security audited, and explicitly not for production
> or for verifying untrusted code** (upstream `README.md`). It targets **x86-64
> Linux only** (no glibc), ships **no release binaries**, and bootstrapping the
> compiler takes **4–6 hours on 12 cores with 32 GiB of RAM**. The frontend that
> lowers source to MIR is **trusted**, and AnTT — the proof assistant everything
> rests on — is **unverified** (upstream `rattle/docs/THREAT_MODEL.md`). Our own
> machine (4 cores / 7 GiB) cannot bootstrap it; instead **all seven
> [examples](examples/README.md) were compiled and proved** with the unofficial
> [rattleup](https://github.com/mikamika06/rattleup) prebuilt toolchain
> (checksums verified; compiler binary itself unverified) and CI re-proves them
> on every push. Every other syntax claim is traced to an upstream file, and
> uncertain spots are marked `TODO-verify`.

## Table of contents

- [Quickstart](#quickstart)
- [Chapters](#chapters)
- [Examples](#examples)
- [Who this is for](#who-this-is-for)
- [Rattle FAQ — quick answers](#rattle-faq--quick-answers)
- [خلاصه فارسی کامل](#خلاصه-فارسی-کامل)

## Quickstart

You need x86-64 Linux with AVX2, 16 GiB of RAM to *use* the compiler, 32 GiB +
rustup + ~10 GB of disk to *bootstrap* it, plus gcc and
[Bazelisk](https://bazel.build/install/bazelisk) installed as `bazel`
(upstream `rattle/README.md`). Exact upstream commands:

```sh
git clone https://github.com/anthropics/rattle
cd rattle/rattle
(cd ../antt && rustup target add x86_64-unknown-linux-musl)
./bootstrap.sh        # 4-6 hours on 12 cores, 32 GiB RAM; result: build/rattle
echo hello | bazel run //tests/programs/cat   # prove + run a program that copies stdin
```

No big machine? The lighter path is **AnTT alone**: ~15 minutes and 9 GiB of RAM
with Cargo (upstream `antt/README.md`) — enough to learn contracts, specs and
proofs, which is most of the skill. Full sizing, cloud-VM recipes and cost-saving
tips: [02 — Install & bootstrap](docs/02-install-and-bootstrap.md).

A first taste — the `max` example from upstream `rattle/docs/GUIDE.md`:

```rattle
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
```

`#[total]` = never panics and terminates. `ensures` is an AnTT proposition about
the mathematical values: "the result equals the larger of `x` and `y`", where
`larger` is defined in the crate's `specs/Lib.antt`. Building the crate *is*
verifying it: the build fails unless every proof checks.

## Chapters

| # | Chapter | What you get | Online |
|---|---|---|---|
| 01 | [What is Rattle?](docs/01-what-is-rattle.md) | The three goals, the demos (verified zlib, ray tracer, compiler), repo map, Rattle vs Rust/Lean/Agda | [read online](https://beig-rules.github.io/awesome-rattle/chapters/01-what-is-rattle.html) |
| 02 | [Install & bootstrap](docs/02-install-and-bootstrap.md) | Hardware table, exact commands, cloud-VM sizing, cost-saving tips, the AnTT-only lighter path | [read online](https://beig-rules.github.io/awesome-rattle/chapters/02-install-and-bootstrap.html) |
| 03 | [Language tour](docs/03-language-tour.md) | Ownership, linear types, operators that need proofs, threads, SIMD, pinning/async, what's missing | [read online](https://beig-rules.github.io/awesome-rattle/chapters/03-language-tour.html) |
| 04 | [Contracts & proofs](docs/04-contracts-and-proofs.md) | `requires`/`ensures`, invariants, models, goals, tactics, loop invariants, axioms | [read online](https://beig-rules.github.io/awesome-rattle/chapters/04-contracts-and-proofs.html) |
| 05 | [AnTT, the proof assistant](docs/05-antt-proof-assistant.md) | Cubical type theory, tactics, Mathlib translation, trusted base, learning path | [read online](https://beig-rules.github.io/awesome-rattle/chapters/05-antt-proof-assistant.html) |
| 06 | [Verification chain & trust gaps](docs/06-verification-chain-and-trust-gaps.md) | Source → MIR → verified backend → x86 model; every trusted link and known hole | [read online](https://beig-rules.github.io/awesome-rattle/chapters/06-verification-chain-and-trust-gaps.html) |
| 07 | [Ideal use cases](docs/07-ideal-use-cases.md) | Ranked fits with reasoning — and honest anti-use-cases | [read online](https://beig-rules.github.io/awesome-rattle/chapters/07-ideal-use-cases.html) |
| 08 | [Project ideas](docs/08-project-ideas.md) | Ranked buildable projects, each with a contract sketch | [read online](https://beig-rules.github.io/awesome-rattle/chapters/08-project-ideas.html) |
| 09 | [Complementary tools](docs/09-complementary-tools.md) | Bazel/Bazelisk, musl target, agent skills (Claude/Cursor), CI design, editor setup, proof debugging | [read online](https://beig-rules.github.io/awesome-rattle/chapters/09-complementary-tools.html) |
| 10 | [FAQ & myths](docs/10-faq-and-myths.md) | "Is it production-ready?" "Does verified mean bug-free?" and other traps | [read online](https://beig-rules.github.io/awesome-rattle/chapters/10-faq-and-myths.html) |
| 11 | [Community & resources](docs/11-community-and-resources.md) | Only links verified to exist: upstream docs, demos, skills, related work | [read online](https://beig-rules.github.io/awesome-rattle/chapters/11-community-and-resources.html) |
| 12 | [Glossary fa/en](docs/12-glossary-fa-en.md) | English ⇄ Persian glossary of every term used in this guide | [read online](https://beig-rules.github.io/awesome-rattle/chapters/12-glossary-fa-en.html) |

Every chapter is English with a Persian summary (خلاصه فارسی) at the end, and
cross-links its neighbours. Claims cite the upstream file they came from.

**Read online:** [آموزش فارسی زبان برنامه‌نویسی Rattle](https://beig-rules.github.io/awesome-rattle/fa.html) · [Rattle vs Rust](https://beig-rules.github.io/awesome-rattle/rattle-vs-rust.html) · [How to install & run Rattle](https://beig-rules.github.io/awesome-rattle/install-rattle.html) · [full guide](https://beig-rules.github.io/awesome-rattle/)

## Examples

Seven small, contract-first crates in [`examples/`](examples/README.md), mirrored
from our companion repo
[Beig-Rules/rattle-examples-fa](https://github.com/Beig-Rules/rattle-examples-fa):

| # | Example | Contract idea |
|---|---|---|
| 01 | [Saturating addition](examples/01-saturating-add/README.md) | Result equals a mathematical model; overflow saturates |
| 02 | [Binary search](examples/02-binary-search/README.md) | Sortedness precondition; hit/miss postconditions |
| 03 | [Persian digit conversion](examples/03-fa-digit/README.md) | Codepoint ranges pinned on both sides |
| 04 | [Jalali leap year](examples/04-jalali-leap/README.md) | Calendar rule as a spec function (1403 leap, 1404 not) |
| 05 | [Ledger core](examples/05-ledger-core/README.md) | Balance never negative; money conserved |
| 06 | [Overflow-safe digit parser](examples/06-safe-parser/README.md) | Inputs/outputs range-pinned; cannot overflow |
| 07 | [Jalali date validity](examples/07-jalali-date/README.md) | Month lengths + Esfand leap rule as a model |

Status: **all seven compiled and proved 2026-12-19** (CI re-proves weekly) with the unofficial
[rattleup](https://github.com/mikamika06/rattleup) prebuilt toolchain
(upstream commit `3237c1496bb7`, checksums verified; compiler binary
unverified, library proofs on trust). Log:
[research/compile-log.md](research/compile-log.md).

## Who this is for

- **Rust programmers** curious what "the compiler proves it" actually looks like
  when the proof reaches the machine code.
- **Formal-methods people** who want the trust-gap map before the hype.
- **AI-agent builders**: Rattle ships agent skills (`skills/rattle`,
  `skills/antt`) and is explicitly designed for agent-authored code and proofs.
- **Persian-speaking developers**: every chapter ends with a Persian summary, and
  the glossary + examples use Persian digits and the Jalali calendar as worked
  material.

Not for: anyone shipping production software on Rattle today. See
[07 — Ideal use cases](docs/07-ideal-use-cases.md) for the honest boundary.

## Rattle FAQ — quick answers

**What is the Rattle programming language?**
Rattle is a Rust-like, dependently-typed programming language from Anthropic
(released 17 Dec 2026, Apache-2.0) where functions carry `requires`/`ensures`
contracts and the compiler checks machine-verified proofs, via the AnTT proof
assistant, down to the executable's x86 bytes. Start with
[01 — What is Rattle?](docs/01-what-is-rattle.md).

**Who made Rattle?**
Anthropic, the company behind Claude, published it at
[anthropics/rattle](https://github.com/anthropics/rattle) as an unmaintained
research preview — not production software.

**Rattle vs Rust — what is the difference?**
Rust proves memory safety; Rattle aims to prove functional correctness too:
contracts state what a function must do, and proof obligations must close
before the program builds. Rattle types are linear by default and operators
generate proof goals instead of runtime checks. See the
[language tour](docs/03-language-tour.md) and
[contracts & proofs](docs/04-contracts-and-proofs.md).

**How do I install or run Rattle?**
There are no release binaries: you bootstrap the compiler on x86-64 Linux
(4–6 hours, 12 cores, 32 GiB RAM), or learn AnTT alone (~15 min, 9 GiB).
Exact commands and cloud sizing: [02 — Install & bootstrap](docs/02-install-and-bootstrap.md).

**What is AnTT?**
AnTT is Rattle's cubical-type-theory proof assistant — where specs and proofs
live. Chapter: [05 — AnTT](docs/05-antt-proof-assistant.md).

**Is Rattle production-ready?**
No. Upstream says research preview, not maintained, not security audited.
Trust gaps are mapped in
[06 — Verification chain & trust gaps](docs/06-verification-chain-and-trust-gaps.md);
more traps in [10 — FAQ & myths](docs/10-faq-and-myths.md).

**آموزش زبان برنامه‌نویسی Rattle به فارسی کجاست؟**
همین‌جا: هر ۱۲ فصل خلاصه‌ی فارسی دارد، واژه‌نامه‌ی فارسی/انگلیسی در
[فصل ۱۲](docs/12-glossary-fa-en.md) است و مثال‌های قراردادمحور (رقم فارسی،
کبیسه‌ی جلالی) در بخش Examples آمده‌اند.

## خلاصه فارسی کامل

Rattle زبان تازه‌ی Anthropic است (۱۷ دسامبر ۲۰۲۶، لایسنس Apache-2.0): شبیه Rust،
ولی برای هر تابع «قرارداد» می‌نویسی — `requires` یعنی پیش‌شرطی که فراخواننده باید
اثبات کند و `ensures` یعنی پس‌شرطی که تابع تضمین می‌کند. قراردادها و اثبات‌ها در
AnTT نوشته می‌شوند؛ یک دستیار اثبات (proof assistant) که مثل Lean و Agda کار
می‌کند. کامپایلر قراردادها را به «هدف‌های اثبات» تبدیل می‌کند و تضمین را از راه یک
بک‌اند راستی‌آزمایی‌شده تا بایت‌های اجرایی x86 پایین می‌برد؛ یعنی اگر بیلد سبز شود،
برنامه دقیقاً همان کاری را می‌کند که قراردادش می‌گوید — دست‌کم نسبت به مدل ریاضی
پردازنده و لینوکس.

اما صادقانه: Rattle یک **پیش‌نمایش پژوهشی** است؛ نگهداری نمی‌شود، ممیزی امنیتی
نشده، برای تولید (production) نیست، فقط روی لینوکس x86-64 کار می‌کند، باینری آماده
ندارد و ساختن کامپایلرش ۴ تا ۶ ساعت روی ۱۲ هسته با ۳۲ گیگ رم طول می‌کشد. فرانت‌اند
کامپایلر «مورد اعتماد» است (اثبات نشده) و خود AnTT هم راستی‌آزمایی نشده است. ماشین
ما (۴ هسته، ۷ گیگ رم) از پس بوت‌استرپ برنمی‌آید، پس هیچ‌کدام از مثال‌های این ریپو
توسط ما کامپایل یا اثبات نشده‌اند؛ سینتکسشان از گاید و اسکیل رسمی پروژه برداشته شده
و هرجا مطمئن نبودیم `TODO-verify` گذاشته‌ایم.

این ریپو نقشه‌ی کامل راه است: ۱۲ فصل از «Rattle چیست؟» تا نصب و بوت‌استرپ، تور زبان،
قرارداد و اثبات، AnTT، زنجیره‌ی راستی‌آزمایی و شکاف‌های اعتماد، کاربردهای ایده‌آل و
ضدکاربردها، ایده‌های پروژه‌ی رتبه‌بندی‌شده با اسکچ قرارداد، ابزارهای مکمل، پرسش‌های
پرتکرار و افسانه‌ها، منابع بررسی‌شده و واژه‌نامه‌ی فارسی/انگلیسی. هفت مثال کوچک هم
دارد: جمع اشباعی، جستجوی دودویی، تبدیل رقم فارسی و سال کبیسه‌ی جلالی. مسیر سبک‌تر
برای شروع، یادگیری AnTT به‌تنهایی است: حدود ۱۵ دقیقه بیلد و ۹ گیگ رم. اگر ماشین
بزرگی داری، بیلد کردن مثال‌ها و گزارش هدف‌های باز، ارزشمندترین کمکی است که می‌توانی
بکنی.

---

© 2026 [Beig-Rules](https://github.com/Beig-Rules) — follow for more verified-software and Persian/RTL tools, and ⭐ star this repo if the guide saved you a weekend.
© ۲۰۲۶ [Beig-Rules](https://github.com/Beig-Rules) — برای ابزارهای فارسی/RTL و نرم‌افزار راستی‌آزمایی‌شده بیشتر فالو کنید و اگر این راهنما به کارتان آمد ⭐ بدهید.
