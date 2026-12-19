# 08 — Rattle project ideas: 12 buildable verified-software projects

← [07 — Ideal use cases](07-ideal-use-cases.md) · Next: [09 — Complementary tools](09-complementary-tools.md)

*Ranked project ideas to build with the Rattle programming language, each with a contract sketch.*

Ranked buildable projects, smallest proof first. Each has a contract sketch.

> [!WARNING]
> **Sketches are Rattle-ish pseudocode, clearly labelled as such.** They follow
> the clause shapes in upstream `rattle/docs/GUIDE.md` and
> `skills/rattle/SKILL.md`, but spec names (`specs.…`) are invented for the
> sketch and nothing here was compiled or proved by us (our machine cannot
> bootstrap Rattle — see [02](02-install-and-bootstrap.md)). Treat each sketch
> as a spec-writing exercise: the real work is defining `specs.…` in AnTT.

Difficulty key: ★ spec is the work, proof mostly tactic · ★★ loop invariants
needed · ★★★ induction lemmas + careful invariants · ★★★★ research-grade.

## 1. Money arithmetic core ★

Saturating/checked add-sub-mul on minor units, explicit rounding modes,
split-by-weights that conserves the total.

```rattle
// pseudocode sketch
#[total]
pub fn split(total: u64, weights: &[u32]) -> Vec<u64>
    requires { 0 < length weights.now }
    ensures { specs.sum result ≡ total }              // conservation
    ensures { length result ≡ length weights.now }
```

Why first: extends [example 01](../examples/01-saturating-add/README.md);
conservation is the invariant every billing bug violates.

## 2. Jalali calendar core ★

Leap rule (done in [example 04](../examples/04-jalali-leap/README.md)) →
days-in-month, day-of-year, Jalali ⇄ day-count conversion with round-trip
proof.

```rattle
// pseudocode sketch
#[total]
pub fn to_day_count(y: u32, m: u32, d: u32) -> u64
    requires { specs.valid_jalali y m d }
    ensures { specs.from_day_count result ≡ (y, m, d) }   // round-trip
```

## 3. Persian text normalization core ★★

Digit conversion ([example 03](../examples/03-fa-digit/README.md)) grown up:
Arabic ي/ك → Persian ی/ک, ZWNJ handling, digit-block unification over byte
lists, idempotence as the headline property.

```rattle
// pseudocode sketch
#[total]
pub fn normalize(input: &[u8]) -> Vec<u8>
    ensures { specs.normalize result ≡ result }        // idempotent
    ensures { length result ≤ length input.now }       // never grows (TODO-verify: depends on rules chosen)
```

The contract forces you to decide the normalization rules *as mathematics*
first — which is where real-world normalizers usually go wrong.

## 4. Rate limiter / token bucket ★★

Pure state machine: refill by elapsed time, admit iff tokens suffice, never
exceed capacity, never go negative.

```rattle
// pseudocode sketch
#[total]
pub fn admit(&mut self, now: u64, cost: u32) -> bool
    ensures { self.new.tokens ≤ self.capacity }
    ensures { result ≡ true → self.new.tokens ≡ specs.refilled self.old now - cost }
```

## 5. Config parser (INI / key=value) ★★

Total parser: every input yields `Ok(config)` or a located `Err`, never a
panic; accepted inputs re-serialize to an equivalent config.

```rattle
// pseudocode sketch
#[total]
pub fn parse(input: &[u8]) -> Result<Config, ParseError>
    ensures { specs.is_ok result → specs.parse (specs.render result) ≡ result }
```

## 6. CSV parser core ★★

RFC-4180-ish field splitting with quoted-field rules; row count and field
count invariants; no-panic totality over arbitrary bytes (the fuzzing
property, proved).

```rattle
// pseudocode sketch
#[total]
pub fn parse_row(input: &[u8]) -> Result<Vec<Vec<u8>>, CsvError>
    ensures { specs.is_ok result → specs.render_row result ≡ specs.canonical input.now }
```

## 7. Verified JSON parser ★★★

The flagship parser project: full JSON grammar as an AnTT spec function,
parser proved equal to it, depth limit as a `requires`/error case rather
than a stack overflow.

```rattle
// pseudocode sketch
#[total]
pub fn parse_json(input: &[u8]) -> Result<Value, JsonError>
    ensures { result ≡ specs.json_parse input.now }
```

Effort warning: the spec alone is a serious AnTT exercise; string escapes and
number grammar are where proofs go to die. Start with a JSON *subset*
(no floats) and grow.

## 8. Compression codec (RLE → LZ77-lite) ★★★

Run-length encoding first (round-trip in an afternoon), then a small
dictionary codec. Upstream's verified zlib proves the ceiling is high; your
version proves *you* can do invariants over sliding windows.

```rattle
// pseudocode sketch
#[total]
pub fn decompress(input: &[u8]) -> Result<Vec<u8>, CodecError>
    ensures { specs.is_ok result → specs.compress result ≡ specs.canonical input.now }
```

## 9. Crypto primitive wrapper (functional core only) ★★★

e.g. a ChaCha quarter-round or SHA-256 compression function proved equal to
its spec, test vectors as `ensures` on constants. ⚠️ Functional correctness
only — constant-time/side-channel resistance is an open question upstream
([07](07-ideal-use-cases.md)); never market this as secure crypto.

```rattle
// pseudocode sketch
#[total]
pub fn quarter_round(state: [u32; 16]) -> [u32; 16]
    ensures { result ≡ specs.quarter_round state }
```

## 10. Ledger core ★★★

Append-only entries, balance = fold of entries, transfers conserve total,
no account goes negative without an explicit overdraft flag in the model.

```rattle
// pseudocode sketch
#[total]
pub fn transfer(&mut self, from: u32, to: u32, amount: u64) -> Result<(), LedgerError>
    ensures { specs.total_balance self.new ≡ specs.total_balance self.old }
    ensures { specs.is_ok result → specs.balance self.new from ≡ specs.balance self.old from - amount }
```

## 11. Sorted-structure kernel: merge / dedup / intersect ★★

Two-pointer merges with `Perm`-style postconditions; the natural sequel to
[example 02](../examples/02-binary-search/README.md) and good invariant
training.

```rattle
// pseudocode sketch
#[total]
pub fn merge(a: &[u32], b: &[u32]) -> Vec<u32>
    requires { specs.sorted a.now × specs.sorted b.now }
    ensures { specs.sorted result × specs.perm result (a.now ++ b.now) }
```

## 12. Expression compiler, your turn ★★★★

Rebuild upstream's `exprc` idea at your scale: interpreter as spec, compiler
to a tiny bytecode, theorem = compiled program prints what the interpreter
returns. The capstone that teaches why the backend theorem matters.

## Choosing and scoping

- Pick by spec crispness, not glamour: if you can't write `specs.…` on one
  screen, shrink the project until you can.
- Sequence: arithmetic/calendar (★) → state machine/parser (★★) →
  codec/ledger (★★★). Each rung teaches the invariant style the next needs.
- Keep IO at the edge: `#[unconfined]` `main` printing results of a
  `#[total]` core, exactly as upstream's `cat` pattern suggests.
- Publish the spec and the open goals, not just green builds — with an
  unmaintained toolchain, the AnTT spec is the durable artifact.

## خلاصه فارسی

ایده‌ها از آسان به سخت رتبه‌بندی شده‌اند و هرکدام اسکچ قرارداد دارد (شبه‌کد
Rattle-مانند، کامپایل‌نشده و با نام‌های spec فرضی): هسته‌ی حساب پول، تقویم جلالی
کامل، نرمال‌سازی متن فارسی با خاصیت idempotent، محدودکننده‌ی نرخ، پارسر کانفیگ و
CSV، پارسر JSON، کدک فشرده‌سازی، هسته‌ی تابعی رمزنگاری (فقط درستی تابعی، نه
امنیت کانال جانبی)، دفتر کل، ادغام لیست‌های مرتب و در پایان کامپایلر عبارت.
قاعده‌ی انتخاب: اگر spec در یک صفحه جا نمی‌شود، پروژه را کوچک‌تر کن؛ IO را در لبه
نگه دار و هسته را `#[total]` بنویس.
