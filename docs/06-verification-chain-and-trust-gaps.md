# 06 — Rattle verification chain & trust gaps: verified down to x86?

← [05 — AnTT](05-antt-proof-assistant.md) · Next: [07 — Ideal use cases](07-ideal-use-cases.md)

*What Rattle actually proves: the verification chain from source to x86 bytes, and every trusted link and known hole.*

"Verified down to the bytes" is the headline. This chapter is the fine print:
exactly which links in the chain are proved, which are trusted, and which are
known to have holes. Everything here is from upstream's own
`rattle/docs/THREAT_MODEL.md` (summary) and `THREAT_MODEL_DETAILS.md`, plus
`README.md` security considerations. Upstream deserves credit: few projects
publish their holes this clearly. Read it before you repeat the headline.

## The chain

```
Rattle source (.rt) + contracts (AnTT)
        │  frontend lowering          ← TRUSTED (surface language has no
        ▼                                defined semantics yet)
MIR (formal semantics defined)  ──► proof obligations ──► AnTT checks proofs
        │  verified backend (O3)      ← PROVED to preserve MIR semantics
        ▼                                (programs without foreign code)
x86-64 Linux executable bytes
        │  runs on                    ← MODELLED: formal x86 + Linux model,
        ▼                                tested, not proved to match reality
real processor + real kernel          ← ASSUMED: no bugs, no debugger, …
```

The borrow checker and proof generator are **not** trusted — AnTT checks their
output. That is the right shape: untrusted producers, small trusted checker.
The question is always how small and how correct the trusted remainder is.

## What a verified build guarantees

Assuming the trusted base is correct, every run of a verified executable:

- has **no undefined behavior**, for any input and any thread schedule;
- meets `main`'s contract, including never panicking if the contract says so;
- **terminates** if `main` is total, no thread is starved, and Linux answers
  the runtime's calls (a syscall may block, so total programs do no IO).

And what it does **not** guarantee:

- Freedom from resource aborts: stack/heap/thread exhaustion can still kill
  it, and the backend theorem allows stack overflow at *any* call — a program
  that overflows immediately "satisfies" any contract. Run it to know it
  makes progress.
- Anything about time, memory usage, or side channels. Liveness and
  constant-time are open questions upstream.
- Anything at all for `--unproved` / `proved = False` builds — even safe code
  can corrupt memory there.
- That your contract says what you think it says (see misleading contracts).

## The trusted base, item by item

| Trusted component | Why it's trusted | Risk note |
|---|---|---|
| **AnTT** kernel + elaborator + cache, and Rattle's interface to them | New code; "no person has read the kernel line by line" | The single biggest trust item; slow-kernel recheck exists ([05](05-antt-proof-assistant.md)) |
| **Frontend** (source → MIR, contract reading) | Surface language has no defined semantics | A bug verifies the wrong program/statement; known silent miscompilations exist |
| **Definitions**: MIR semantics, program logic, theorem statements, stdlib contracts | They define what "correct" means | Stdlib contracts are what rule out heap overflow/UAF/double-free — if they're wrong, so is the guarantee |
| **Machine model** (x86 + Linux) | Lean version tested (often emulated), not proved to match real systems | Model is known to miss some rare executions; AnTT version assumed equivalent to Lean version |
| **Driver** invoking AnTT and writing the executable | Glue code | Acts on AnTT's answer; trusted to do so faithfully |
| **`rattle` executable** itself | Backend source verified, but the binary links unverified AnTT + musl, built without proof checking | Theorems about the compiler don't strictly carry over to the executable; bootstrap + recheck mitigate |
| **Build**: Bazel, build rules, caches, SHA-256 | Toolchain | Prechecked proofs = trusting whoever produced them; don't share caches with untrusted jobs |

Machine assumptions (nothing checks them at run time): x86-64-v3 processor the
model covers; kernel behaving as Linux 6.18 intends; no debugger attached; no
other process modifying memory/registers/executable; program never opens
special files like its own `/proc` memory; fds 0/1/2 open at startup; resource
limits leave room to start; no seccomp blocking needed calls; only certain
signals delivered.

## Known holes (upstream's list, condensed)

1. **Stale AnTT caches** have accepted false statements (e.g. after an allowed
   axiom changed). Upstream has verified a false contract by running prover
   steps by hand through an earlier fault of this kind; known ways are now
   refused or surface in printed axioms, "but there may be others", none
   known under Bazel. Defence: delete checked files + `.cache` after library
   changes; fresh-cache recheck for important theorems.
2. **Custom axioms** whose inferred parts (tactic/instance/implicit/unfold)
   make their meaning depend on library build order, invisibly in the printed
   type. Upstream verified a false contract this way, including under Bazel.
   Defence: write those parts explicitly; same library order everywhere.
3. **Editing during a build** — the result may describe earlier text. Delete
   outputs/caches, rebuild.
4. **Misleading contracts** — `Some LIMIT` binds a variable and matches any
   `Some`. No warning. Review contracts as the actual specification.
5. **Unlinked libraries** — a library may contain unproved modules; some
   checks only run on whole programs. Only rely on contracts from a verified
   program.
6. **Frontend miscompilations** — best-effort correctness; e.g. picking a
   different method than expected. The proof then describes the MIR produced,
   not the source you read.
7. **Foreign code** — each FFI contract is an axiom; one false axiom voids
   everything, including memory safety; verification only reaches MIR, so
   backend FFI handling, linker and libc join the trusted base. Audit
   `NAME.verdict.axioms` after an up-to-date rebuild.
8. **Opt-in axioms** (excluded middle, choice) — AnTT is *expected* consistent
   with them; not proven. Upstream's logic/stdlib/compiler opt into none.

Testing note: upstream compared the frontend against an independent compiler,
fuzzed the backend against the MIR interpreter, and had AI agents attack/audit
nearly all of `rattle/` (not AnTT or the machine model): no miscompilations
found in the verified backend for non-FFI programs, dozens of bugs in
frontend/FFI/contracts, some still open and unlisted — "since every search has
found something, you should expect more."

## How to reason about it honestly

- **Stronger than:** testing, fuzzing, Rust's type system alone, and
  source-level verifiers that trust LLVM — *for the properties your contract
  actually states*, on the modelled machine, assuming the trusted base.
- **Weaker than:** the headline. "Verified" = "proved relative to MIR
  semantics, AnTT, the frontend's lowering, and an x86/Linux model, with
  known holes and an unaudited, unmaintained codebase."
- **Never** use it to verify untrusted/malicious code, and don't deploy on
  the strength of its proofs. Upstream says both, explicitly.
- Practical posture for experiments: fresh caches, read printed axioms, review
  contracts like specs (they are), run the program, and treat a green build
  as strong evidence — not as a certificate.

## خلاصه فارسی

زنجیره این است: سورس و قرارداد → (فرانت‌اند، مورد اعتماد) → MIR با معناشناسی رسمی
→ بک‌اند اثبات‌شده → بایت‌های x86 → مدل رسمی پردازنده و لینوکس (تست‌شده، نه
اثبات‌شده که با واقعیت یکی است). بیلد راستی‌آزمایی‌شده یعنی: بدون رفتار تعریف‌نشده،
پایبند قرارداد `main`، و در صورت total بودن خاتمه‌پذیر — ولی سرریز پشته/هیپ هنوز
می‌تواند بکشدش و درباره‌ی زمان و کانال جانبی هیچ تضمینی نیست. پایه‌ی اعتماد شامل
AnTT راستی‌آزمایی‌نشده، فرانت‌اند با باگ‌های شناخته‌شده، مدل ماشین و خود باینری
`rattle` است؛ حفره‌های شناخته‌شده هم شامل کش کهنه، آکسیوم سفارشی، قرارداد گمراه‌کننده
و FFI می‌شود. نتیجه‌ی صادقانه: شواهد بسیار قوی، نه گواهی مطلق؛ برای کد نامطمئن و
استقرار تولیدی استفاده نکن.
