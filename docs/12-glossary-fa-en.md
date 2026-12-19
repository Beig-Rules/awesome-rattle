# 12 — Rattle glossary fa/en — واژه‌نامه زبان برنامه‌نویسی رتل

← [11 — Community & resources](11-community-and-resources.md) · [README](../README.md)

*English ⇄ Persian glossary for the Rattle programming language: contracts, proofs, AnTT and verification terms.*

Every term this guide uses, English ⇄ Persian, with a one-line definition.
Persian renderings favour clarity over literalism; where the English term is
what you'll see in code, it stays in code font.

| English | فارسی | Meaning |
|---|---|---|
| verified language | زبان راستی‌آزمایی‌شده | Language whose compiler checks machine proofs about programs |
| research preview | پیش‌نمایش پژوهشی | Released for study, not maintained, not for production |
| contract | قرارداد | `requires` + `ensures` statement of what a function assumes/guarantees |
| precondition (`requires`) | پیش‌شرط | What each caller must prove before calling |
| postcondition (`ensures`) | پس‌شرط | What the function guarantees if it returns |
| proof obligation / goal | هدف اثبات | A fact the compiler leaves for you/tactics to prove |
| proof assistant | دستیار اثبات | Software (AnTT, Lean, Agda) that checks formal proofs |
| specification (spec) | مشخصه / spec | Mathematical definition contracts refer to, in `specs/` |
| invariant | ناوردا | Fact kept true: per loop iteration, or per value of a type |
| model (of a type) | مدل (تایپ) | Mathematical value a type stands for in contracts |
| ghost field / ghost code | فیلد/کد شبح | Proof-only code that never runs |
| tactic | تاکتیک | Automated proof-search procedure (`grind`, `omega`, `auto`) |
| lemma | لم | Auxiliary proved fact, reusable in rulesets |
| axiom | آکسیوم / اصل موضوعه | Fact assumed without proof; opt-in, printed at verify time |
| total (`#[total]`) | تام / خاتمه‌پذیر | Never panics and terminates |
| partial | جزئی | May panic or diverge (opt-out of totality) |
| unconfined | آزاد / بدون قید | May do any IO and exit |
| undefined behavior (UB) | رفتار تعریف‌نشده | Execution the semantics doesn't define; verified code has none |
| memory safety | ایمنی حافظه | No use-after-free, double-free, out-of-bounds access |
| borrow checker | بررسی‌کننده‌ی قرض | Static check of `&`/`&mut` lending rules |
| linear type | تایپ خطی | Value must be consumed exactly once |
| affine (`Drop`) | افین | Value may be dropped at scope exit |
| MIR | نمایش میانی MIR | Compiler IR with formal semantics; proofs are about MIR |
| frontend | فرانت‌اند | Source → MIR lowering (trusted in Rattle) |
| backend | بک‌اند | MIR → machine code (verified in Rattle) |
| bootstrap | بوت‌استرپ | Building the compiler from source without a prebuilt binary |
| self-hosting | خودمیزبان | Compiler written in its own language |
| trusted base | پایه‌ی اعتماد | Components assumed correct for the guarantee to hold |
| threat model | مدل تهدید | Documented assumptions, guarantees and known holes |
| soundness hole | حفره‌ی درستی | Way to get a false statement accepted |
| separation logic | منطق جدایی | Logic for heap/raw-pointer proofs (handwritten in Rattle) |
| dependent type theory | نظریه‌ی تایپ وابسته | Types may depend on values; AnTT's foundation |
| cubical type theory | نظریه‌ی تایپ مکعبی | Type theory with computational equality paths |
| higher inductive type | تایپ استقرایی مرتبه‌ی بالا | Inductive type with path constructors (e.g. `Bag`) |
| univalence | یک‌ارزی / univalence | Equivalent types are equal, with computational content |
| kernel (proof checker) | کرنل بررسی اثبات | Small core that rechecks every proof term |
| elaborator | بسط‌دهنده | Turns surface syntax into kernel terms |
| monomorphization | تک‌ریخت‌سازی | Compiling a generic function per concrete type |
| dialect (Rust dialect) | گویش (گویش Rust) | Rust-like mode: panics on overflow, safety proved, no contracts |
| FFI / foreign code | رابط خارجی / کد بیگانه | Calling non-Rattle code; contract becomes an axiom |
| saturating addition | جمع اشباعی | Addition capped at the type's maximum instead of overflowing |
| binary search | جستجوی دودویی | Halving search over a sorted slice |
| Jalali calendar | تقویم جلالی | Persian solar calendar; leap rule in example 04 |
| leap year | سال کبیسه | Year with an extra day (1403 leap, 1404 not) |
| normalization (text) | نرمال‌سازی متن | Canonicalizing characters/digits/ZWNJ |
| idempotent | خودتوان / idempotent | Applying twice = applying once |
| rate limiter | محدودکننده‌ی نرخ | Admits requests up to a budget over time |
| ledger | دفتر کل | Append-only record of balances/transfers |
| codec | کدک | Encoder/decoder pair (compression, formats) |
| round-trip property | خاصیت رفت‌وبرگشت | `decode (encode x) ≡ x` |
| agent skill | اسکیل ایجنت | Markdown playbook teaching an AI agent a workflow |
| incremental checking | بررسی افزایشی | Rechecking only what changed (`.dev` target) |
| cache (proof/Bazel) | کش | Stored checked results; part of the trusted base |

## Notation cheat-sheet

| Symbol | Read as | فارسی |
|---|---|---|
| `≡` / `≢` | equals / not equals | برابر است / برابر نیست |
| `ℕ` / `ℤ` | naturals / integers | اعداد طبیعی / اعداد صحیح |
| `×` | and (pair) | «و» |
| `⊎` | or | «یا» |
| `→` | implies / function type | نتیجه می‌دهد / تایپ تابع |
| `≤` `<` `≥` | comparisons | مقایسه‌ها |
| `∷` | cons (list head) | سر لیست |
| `++` | list append | الحاق لیست |
| `λ` | lambda | تابع ناشناس |
| `⊤` / `⊥` | true / false (propositions) | درست / نادرست |
| `result` | return value in `ensures` | مقدار برگشتی |
| `x.now` / `x.old` / `x.new` | borrowed value now / before / after | مقدار فعلی / قبل / بعد |

## خلاصه فارسی

این فصل واژه‌نامه‌ی کامل راهنماست: هر اصطلاح انگلیسی با معادل فارسی و تعریف یک‌خطی،
به‌همراه جدول نمادهای قراردادها (`≡`، `ℕ`، `×`، `⊎`، `result`، `old/new/now`).
اگر هنگام خواندن فصل‌ها به اصطلاحی برخوردی که روشن نبود، اول اینجا را نگاه کن؛ و
اگر معادل فارسی بهتری سراغ داری، در CONTRIBUTING گفته‌ایم چطور پیشنهادش بدهی.
