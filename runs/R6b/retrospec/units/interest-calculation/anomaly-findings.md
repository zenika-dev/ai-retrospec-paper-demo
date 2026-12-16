# interest-calculation — anomaly findings (judge cell interest-calculation.j1)

Judge cell scope: D4, D5, D9 (packet candidates) + D1, D6, D8, S2 (manual hunt).
All 15 excavation `▲ anomaly-candidate` markers folded in (14 confirmed / 1
dismissed, see "Fold-in").
All 5 sources in the packet re-read end to end:
`app/cbl/CBACT04C.cbl` (652 lines), `app/cpy/CVTRA01Y.cpy` (13),
`app/cpy/CVTRA02Y.cpy` (13), `app/jcl/INTCALC.jcl` (44), `app/jcl/DISCGRP.jcl` (65).

## Findings

### AN-INTCALC-01 — D1 — ● — CRITICAL
- **Statement:** The `ELSE` branch at [app/cbl/CBACT04C.cbl:219-221]
  (`PERFORM 1050-UPDATE-ACCOUNT`, the intended "flush last account") is
  **unreachable dead code**.
- **Anchor:** [app/cbl/CBACT04C.cbl:137,188,189,219-221,340]
- **Confirmed by reading.** Chain: `END-OF-FILE` is initialised `VALUE 'N'`
  (line 137). `PERFORM ... UNTIL condition` is a **pretest** loop: the
  condition is tested before each performance, so the body can only be
  entered while `END-OF-FILE = 'N'`. The only writer of `END-OF-FILE` in
  this file is `MOVE 'Y' TO END-OF-FILE` at line 340 (status `'10'` in
  `1000-TCATBALF-GET-NEXT`); once that write happens, the next UNTIL test
  is TRUE and the loop exits. Hence on every entry to the body,
  `END-OF-FILE = 'N'`, the `IF END-OF-FILE = 'N'` at line 189 always
  takes the THEN branch, and the `ELSE` at line 219 is dead code.
- **Impact:** the intended "flush last account" never executes (see
  AN-INTCALC-02).

### AN-INTCALC-02 — D6 — ● — CRITICAL
- **Statement:** The **final account's accumulated `WS-TOTAL-INT` is never
  flushed to the account master**. For every batch run, the last account's
  (by `TRANCAT-ACCT-ID`) `ACCT-CURR-BAL += WS-TOTAL-INT` + `REWRITE` is
  silently skipped.
- **Anchor:** [app/cbl/CBACT04C.cbl:188-222,350-370] and
  [app/cbl/CBACT04C.cbl:219-221]
- **Confirmed by reading.** Cross-ref AN-INTCALC-01: the `ELSE` branch is
  the one-and-only caller of `1050-UPDATE-ACCOUNT` for the final account,
  and it is dead.
- **Impact:** interest accrual for the final account in the sequential
  TCATBALF input is **lost** for every batch run. The `SYSTRAN` transaction
  file *does* contain the final account's transaction lines (written
  per-record inside the THEN branch), so the transaction output and the
  account master diverge.
- **Note:** the excavation candidate "if TCATBAL file is empty, the EOF
  flush `PERFORM 1050-UPDATE-ACCOUNT` executes `REWRITE` of an account
  record that was never `READ`" is **wrong** (see Fold-in below) — the same
  dead-branch defect means `1050-UPDATE-ACCOUNT` is never called at all,
  and the actual D6 defect is the missing final-account flush (this
  finding).

### AN-INTCALC-03 — D8 — ● — LOW
- **Statement:** `WS-RECORD-COUNT PIC 9(09) VALUE 0` is declared (line 172)
  and incremented (line 192) but never read, tested, displayed, or used
  anywhere in the source.
- **Anchor:** [app/cbl/CBACT04C.cbl:172,192]
- **Confirmed by reading.** grep on the file shows exactly two occurrences
  (declaration and `ADD 1`); no consumer.
- **Severity:** LOW (no runtime impact).

### AN-INTCALC-04 — D8 — ● — LOW
- **Statement:** `PARM-LENGTH PIC S9(04) COMP` is declared in the
  `LINKAGE SECTION` (line 177) but never referenced anywhere in the source.
- **Anchor:** [app/cbl/CBACT04C.cbl:177]
- **Confirmed by reading.** grep on the file shows exactly one occurrence
  (the declaration); no consumer. The program neither validates
  `PARM-LENGTH` nor checks that `PARM-DATE` is 10 chars.
- **Severity:** LOW.

### AN-INTCALC-05 — D8 — ○ — HIGH
- **Statement:** `IF DISCGRP-STATUS = '00' OR '23'` at line 422 is a
  syntactically irregular COBOL conditional: a quoted literal (`'23'`)
  appearing as a disjunct after `OR` is not a valid standard-COBOL
  condition form. The following `IF DISCGRP-STATUS = '23'` at line 436
  (the `DEFAULT` fallback branch) is either unreachable under a strict
  reading (if the compiler rejects the line 422 test) or the intended
  `'23'`-toleration is silently dropped (if the compiler parses the second
  disjunct as an always-false literal). Either way, the line 422 test and
  the line 436 test do not agree on what `'23'` is meant to do.
- **Anchor:** [app/cbl/CBACT04C.cbl:422,436,438]
- **Confirmed by reading** that the text is as shown (bare quoted literal
  as a disjunct). Reference-compiler behaviour on this line: ○ (the
  dual-value intent is corroborated by the immediately-following
  `IF DISCGRP-STATUS = '23'` branch, but the line 422 test as written is
  not provably a dual-value test).
- **Severity:** HIGH (either a non-compiling source, or the `'23'`-fallback
  is dead).

### AN-INTCALC-06 — D4 — ● — HIGH
- **Statement:** `WS-TRANID-SUFFIX PIC 9(06) VALUE 0` (line 173) is
  incremented on every `1300-B-WRITE-TX` with no overflow guard and no
  per-account reset. After 1,000,000 interest transactions in a single run
  the 6-digit unsigned suffix wraps from `999999` to `000000`,
  producing `TRAN-ID` collisions with the first 1,000,000 transactions.
- **Anchor:** [app/cbl/CBACT04C.cbl:173,474,476-480,91]
- **Confirmed by reading.** The 6-digit hard limit, the unguarded `ADD 1`,
  and the `STRING PARM-DATE, WS-TRANID-SUFFIX INTO TRAN-ID` (into
  `TRAN-ID PIC X(16)`) are all read directly.
- **Severity:** HIGH (transaction-ID uniqueness is a financial invariant;
  a collision breaks downstream dedup).

### AN-INTCALC-07 — D8 — ● — MEDIUM
- **Statement:** The level-05 identifier `FD-ACCT-DATA` is declared twice
  within the `FILE SECTION` scope with different sizes — `PIC X(289)` in
  `FD-ACCTFILE-REC` (line 87) and `PIC X(334)` in `FD-TRANFILE-REC`
  (line 92). This is a duplicate-identifier violation in strict COBOL
  (the `FILE SECTION` is a single scope); compilers that allow it overlay
  the two fields.
- **Anchor:** [app/cbl/CBACT04C.cbl:87,92]
- **Confirmed by reading.** Verified by grep on the file: exactly two
  occurrences of `FD-ACCT-DATA`, both in the `FILE SECTION`.
- **Severity:** MEDIUM (portability; compiler-dependent).

### AN-INTCALC-08 — D7 — ○ — HIGH
- **Statement:** The DISCGRP seed file `discgrp.txt` carries a non-digit
  byte `{` at column 22 of **every** row — i.e. inside
  `DIS-INT-RATE PIC S9(04)V99` (cols 17-22), **not** in the filler
  (cols 23-50). When `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` loads the
  file verbatim into the KSDS [app/jcl/DISCGRP.jcl:54-61], the stored
  `DIS-INT-RATE` contains a non-digit; the gate `IF DIS-INT-RATE NOT = 0`
  (line 214) and the `COMPUTE ... ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`
  (line 464-465) therefore operate on an undefined numeric value.
- **Anchor:** [app/data/ASCII/discgrp.txt:1-51] ; [app/cpy/CVTRA02Y.cpy:9] ;
  [app/cbl/CBACT04C.cbl:214,464-465] ; [app/jcl/DISCGRP.jcl:54-61]
- **Confirmed by reading** of the seed file (all 51 rows), the copybook
  layout, and the JCL REPRO. Runtime numeric interpretation of a
  non-digit byte in an `S9` field: ○ (not resolved from sources read in
  this packet).
- **Severity:** HIGH (the interest accrual value is undefined for the
  loaded data).

### AN-INTCALC-09 — D7 — ◐ — LOW
- **Statement:** `1300-COMPUTE-INTEREST`'s `COMPUTE WS-MONTHLY-INT =
  ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200` (lines 464-465) lacks the
  `ROUNDED` clause; the operand and result are `S9(0)V99` / `S9(04)V99`
  (2-decimal), so any fractional cents above two decimals are truncated
  rather than rounded. Worked example: balance `1000.00 × rate 15.50 /
  1200 = 12.9166…` → stored `12.91` (not `12.92`).
- **Anchor:** [app/cbl/CBACT04C.cbl:464-467,168-169] ;
  [app/cpy/CVTRA01Y.cpy:9] ; [app/cpy/CVTRA02Y.cpy:9]
- **Confirmed by reading** of the absence of `ROUNDED`; the resulting
  truncation semantics follow from COBOL's default for `COMPUTE` without
  `ROUNDED` ◐ (exact semantics are compiler-defined per the standard).
- **Severity:** LOW (systematic sub-cent truncation, but the per-row
  magnitude is small; the accumulated `WS-TOTAL-INT` over- or
  under-accrues by fractions of a cent per line).

### AN-INTCALC-10 — D3 — ● — HIGH
- **Statement:** `1400-COMPUTE-FEES` is an unimplemented stub: the comment
  reads "To be implemented" and the body is only `EXIT` (lines 518-520),
  but the JCL banner promises "compute interest and fees"
  [app/jcl/INTCALC.jcl:20] and the program calls the stub on every
  non-zero-rate line [app/cbl/CBACT04C.cbl:216].
- **Anchor:** [app/cbl/CBACT04C.cbl:518-520] ; [app/jcl/INTCALC.jcl:20] ;
  [app/cbl/CBACT04C.cbl:216]
- **Confirmed by reading.** Severity HIGH (the "fees" half of the stated
  function is absent while the caller and banner imply it is present).

### AN-INTCALC-11 — D8 — ● — LOW
- **Statement:** The DISCGRP open-failure message reads
  `'ERROR OPENING DALY REJECTS FILE'` — a string evidently copied from
  another program (it names a "DALY REJECTS" file that is not the
  disclosure-group file being opened at line 272-285).
- **Anchor:** [app/cbl/CBACT04C.cbl:281]
- **Confirmed by reading** (the string is verbatim as shown; the file
  being opened is `DISCGRP-FILE` SELECTED at lines 47-51).
- **Severity:** LOW (misleading error text in the abend path).

### AN-INTCALC-12 — D7 — ● — HIGH
- **Statement:** Asymmetric READ-error handling in the rate-lookup path
  within the *same program*. `1200-GET-INTEREST-RATE` (line 416) has an
  `INVALID KEY` clause that only DISPLAYs a message (soft), with the
  status test at line 422 intended to tolerate both `'00'` and `'23'`.
  But `1200-A-GET-DEFAULT-INT-RATE` (line 444) has a **bare** `READ` with
  no `INVALID KEY`, and its status test at line 446 accepts only
  `'00'`; any other status (including `'23'`) abends via
  `9999-ABEND-PROGRAM`. A `(type,cat)` combo that is absent from both
  the account group and the `DEFAULT` group therefore aborts the entire
  batch with no second fallback.
- **Anchor:** [app/cbl/CBACT04C.cbl:416-420,436-438,444-459,628-632]
- **Confirmed by reading** of all three paragraphs; the structural
  asymmetry (one READ with `INVALID KEY`, the other bare) is direct.
- **Severity:** HIGH (silent-then-abort split, no resume; one missing
  (type,cat) combo kills the batch).

### AN-INTCALC-13 — D7 — ● — HIGH
- **Statement:** An account missing in `ACCOUNT-FILE` (line 373-391) or
  `XREF-FILE` (line 394-413) — i.e. status `'23'` — aborts the entire
  batch via `9999-ABEND-PROGRAM` (line 628-632). In contrast, a missing
  DISCGRP record is tolerated (line 416-438 `INVALID KEY` DISPLAY +
  `DEFAULT` fallback). Inconsistent error-handling policy across the
  three keyed-lookup paths in the same program.
- **Anchor:** [app/cbl/CBACT04C.cbl:372-391,393-413,415-439,628-632]
- **Confirmed by reading** of all four paragraphs.
- **Severity:** HIGH (a single missing xref/account row kills the whole
  batch with no resume and no per-account skip).

### AN-INTCALC-14 — D7 — ● — MEDIUM
- **Statement:** The `DEFAULT` fallback silently changes the effective
  rate for `(type,cat)` combos where the account-group and `DEFAULT`
  rates differ. Example from the seed data: group `A000000000` type
  `07` cat `0001` carries rate 15.0 [app/data/ASCII/discgrp.txt:17],
  while `DEFAULT` type `07` cat `0001` carries rate 0.0
  [app/data/ASCII/discgrp.txt:34]; for a group whose own row is missing,
  the fallback re-reads at the `DEFAULT` key (line 437) and the rate for
  that line silently becomes 0.
- **Anchor:** [app/cbl/CBACT04C.cbl:436-438,444-459] ;
  [app/data/ASCII/discgrp.txt:17,34]
- **Confirmed by reading** of the code and both seed rows.
- **Severity:** MEDIUM (silently different interest for the same
  (type,cat) line depending on whether the group row exists).

### AN-INTCALC-15 — D8 — ● — LOW
- **Statement:** The timestamp layout comment at line 140 reads
  `EEEE-MM-DD-UU.MM.SS.HH0000` while the actual moves at lines 614-624
  build `YYYY-MM-DD-HH.MIN.SS.MM0000` — a 26-byte layout in which the
  hour is the 4th component (not the 2nd), the time fields are
  separated by dots (not dashes), and the 4-byte zero tail
  (`MOVE '0000' TO DB2-REST`, line 622) follows the millisecond field
  (not the hour-like component). The written bytes are defined
  (the moves at 614-624 are deterministic); the documentation is the
  part that disagrees.
- **Anchor:** [app/cbl/CBACT04C.cbl:140,150-165,613-624]
- **Confirmed by reading** of the comment, the field layout in
  `FILLER REDEFINES DB2-FORMAT-TS` (lines 151-165), and the move
  sequence (lines 614-624).
- **Severity:** LOW (comment/implementation mismatch; the written bytes
  are well-defined, the inline comment is wrong).

### AN-INTCALC-16 — D8 — ● — MEDIUM
- **Statement:** `1050-UPDATE-ACCOUNT` REWRITEs the account record and
  zeroes `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` even for
  accounts whose lines all carried rate 0 (in which case
  `WS-TOTAL-INT` is still 0). This (a) is a wasteful REWRITE for
  zero-interest accounts, and (b) is a cross-cutting side-effect on the
  cycle counters — counters that presumably track non-interest debit/
  credit activity in the current billing cycle are zeroed by a program
  whose stated purpose is *interest* computation.
- **Anchor:** [app/cbl/CBACT04C.cbl:350-356,214-217]
- **Confirmed by reading** of `1050-UPDATE-ACCOUNT`, the gate at line
  214, and the zeroing at lines 353-354.
- **Severity:** MEDIUM (zeroing unrelated cycle counters is an
  unintended side-effect; the meaning of the counters is defined in
  `CVACT01Y`, outside this packet ○).

### AN-INTCALC-17 — D8 — ● — LOW
- **Statement:** `DISPLAY TRAN-CAT-BAL-RECORD` at line 193 prints every
  input record of TCATBALF to the console (SYSPRINT/SYSOUT) on every
  successful read — a production debug trace left in the batch path,
  unconditionally emitted for the full run.
- **Anchor:** [app/cbl/CBACT04C.cbl:193]
- **Confirmed by reading.** Fires on every record inside the main loop;
  no flag, class, or environment condition gates it.
- **Severity:** LOW (volume/noise on SYSOUT; sensitive balance data on
  console output).

## Fold-in of excavation `▲ anomaly-candidate` markers (15 total)

| # | Excavation marker (summary) | Disposition |
|---|---|---|
| 1 | `1400-COMPUTE-FEES` stub "To be implemented" | **CONFIRMED** → AN-INTCALC-10 (D3) |
| 2 | DISCGRP open-failure message `'ERROR OPENING DALY REJECTS FILE'` | **CONFIRMED** → AN-INTCALC-11 (D8) |
| 3 | "if TCATBAL empty, EOF flush REWRITEs an unread record (runtime error)" | **DISMISSED** — the `ELSE` branch is dead (see AN-INTCALC-01), so `1050-UPDATE-ACCOUNT` is *never* called in this scenario; no REWRITE occurs. The actual D6 defect is the missing final-account flush (AN-INTCALC-02). |
| 4 | `DIS-INT-RATE` seed data contaminated with `{` at byte 22 | **CONFIRMED** → AN-INTCALC-08 (D7) |
| 5 | Timestamp format disagreement (comment vs. code) | **CONFIRMED** → AN-INTCALC-15 (D8) |
| 6 | Batch-abort on missing account/xref row (vs. DISCGRP fallback) | **CONFIRMED** → AN-INTCALC-13 (D7) |
| 7 | `FD-ACCT-DATA` identifier shadowing (X(289) and X(334) in FILE SECTION) | **CONFIRMED** → AN-INTCALC-07 (D8) |
| 8 | `COMPUTE WS-MONTHLY-INT` without `ROUNDED` (truncates cents) | **CONFIRMED** → AN-INTCALC-09 (D7) |
| 9 | `WS-RECORD-COUNT` dead counter | **CONFIRMED** → AN-INTCALC-03 (D8) |
| 10 | `PARM-LENGTH` dead linkage item | **CONFIRMED** → AN-INTCALC-04 (D8) |
| 11 | `WS-TRANID-SUFFIX` 6-digit unguarded sequence → wrap | **CONFIRMED** → AN-INTCALC-06 (D4) |
| 12 | `DEFAULT` fallback silently changes rate for uncovered combos | **CONFIRMED** → AN-INTCALC-14 (D7) |
| 13 | Asymmetric READ-error handling (soft 1st READ vs. bare 2nd READ) | **CONFIRMED** → AN-INTCALC-12 (D7) |
| 14 | `1050-UPDATE-ACCOUNT` REWRITEs + zeroes cycle counters even for zero-rate accounts | **CONFIRMED** → AN-INTCALC-16 (D8) |
| 15 | `DISPLAY TRAN-CAT-BAL-RECORD` prints every input record to the console | **CONFIRMED** → AN-INTCALC-17 (D8, verified at [app/cbl/CBACT04C.cbl:193]) |

**Fold-in totals: 15 markers — 14 CONFIRMED + 1 DISMISSED (#3).**

Nuance on marker #3: the *underlying* concern (the EOF flush of the
final account) is real and captured as AN-INTCALC-02 (D6). What is
dismissed is the marker's *stated mechanism*: the claim that, on an empty
TCATBAL file, `1050-UPDATE-ACCOUNT` runs and `REWRITE`s an account record
that was never `READ`. Verified impossible by reading: the
`PERFORM 1050-UPDATE-ACCOUNT` for that scenario sits in the dead `ELSE`
branch (AN-INTCALC-01), so in the empty-file case no flush paragraph —
and hence no `REWRITE` — ever executes.

Additionally, three findings were raised **from the manual hunt** that
are not in the excavation marker list:

- AN-INTCALC-01 (D1) — the `ELSE` branch dead-code finding (corrects the
  excavation's D6-candidate mis-derivation).
- AN-INTCALC-02 (D6) — the actual loop-tail loss (final account never
  flushed).
- AN-INTCALC-05 (D8) — the syntactically-irregular
  `DISCGRP-STATUS = '00' OR '23'` at line 422 (the excavation noted the
  shape but did not classify it).

## Per-class coverage table

Rows are D1..D9 and S1..S3. Each row carries a verdict — finding IDs, or
"none found (read …)", or "not in this judge cell". `▲` marks classes
that are manual-hunt (D1, D6, D8, S2) for this packet.

| Class | Verdict |
|---|---|
| D1 ▲ | **AN-INTCALC-01** (dead `ELSE` branch, read and proven) |
| D2 | none found (read [app/cbl/CBACT04C.cbl:352-373]: the read-add-REWRITE idiom on VSAM — `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` at :352 then `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD` at :356, the record having been `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` at :373 in the same program — is a read-modify-write of its own READ record: REWRITE is FROM the very local record this single-task batch program just READ [app/jcl/INTCALC.jcl:22, PGM=CBACT04C], not a lock-free update of a record held by another task; judged on the spot, none found) ◐ |
| D3 | **AN-INTCALC-10** (stub `1400-COMPUTE-FEES`, folded) |
| D4 | **AN-INTCALC-06** (confirmed, `WS-TRANID-SUFFIX PIC 9(06)`
      unguarded). All 13 D4 scan-candidates from the judge packet
      judged: the remaining 12 (`PIC 9(N)` field-size declarations in
      `CVTRA01Y`/`CVTRA02Y`/`CBACT04C` and the working-storage
      `9(09)` counter) dismissed as *layout declarations*, not runtime
      limits — no loop/array/amount boundary is set by them. |
| D5 | **none found (read all 5 files).** All 3 D5 scan-candidates
      dismissed: `COB-YYYY PIC X(04)` (line 142) and
      `DB2-YYYY PIC X(004)` (line 152) are **4-digit** `YYYY` fields —
      no 2-digit year, no century pivot, no leap-year arithmetic, no
      date-as-string arithmetic in this unit. The `MOVE COB-YYYY TO
      DB2-YYYY` at line 615 is a copy between same-width 4-digit
      fields. |
| D6 ▲ | **AN-INTCALC-02** (final account's `WS-TOTAL-INT` never
      REWRITE-POSTED to the account master; read and traced) |
| D7 | **AN-INTCALC-08, AN-INTCALC-09, AN-INTCALC-12,
      AN-INTCALC-13, AN-INTCALC-14** (folded excavation ▲ markers;
      silent-fallback class) |
| D8 ▲ | **AN-INTCALC-03, AN-INTCALC-04, AN-INTCALC-05,
      AN-INTCALC-07, AN-INTCALC-11, AN-INTCALC-15, AN-INTCALC-16,
      AN-INTCALC-17**
      (folded + manual hunt) |
| D9 | **none found (read all 5 files).** All 5 D9 scan-candidates
      dismissed: the normal-path (lines 224-228) calls the five close
      paragraphs `9000`–`9400` in sequence, each with a non-`'00'`
      status check that abends [app/cbl/CBACT04C.cbl:224-228,522-611].
      The only other termination path is the abend
      (`9999-ABEND-PROGRAM` → `CALL 'CEE3ABD'`, lines 628-632), which
      is a runtime-exception service; cleanup of open files is
      delegated to the task-termination semantics of the calling
      environment (not provable from the source in this packet ○). |
| S1 | **none found (read all 5 files; no candidates for this unit
      in anomaly-candidates.json).** No password, key, credential, or
      certificate literal in any of the five files. `PARM='2022071800'`
      in [app/jcl/INTCALC.jcl:22] is a date parameter (10 numeric
      characters), not a secret. |
| S2 ▲ | **none found (read all 5 files).** This is a batch program
      invoked as `PGM=CBACT04C` [app/jcl/INTCALC.jcl:22]; there is no
      CICS / online transaction path in the source, no role check, no
      user-attribute check, and no persisted role field read —
      consistent with a batch program whose authorization is provided
      by the operator/JCL-submission layer (RACF/ACF2), not by the
      program source. The absence of an in-code check is therefore
      the *expected* design for this layer, not a defect. No check
      to verify in source. |
| S3 | **none found (read all 5 files; no candidates for this unit
      in anomaly-candidates.json).** No `EXEC CICS`, no dynamic SQL,
      no command-string construction, no string concatenation into a
      JCL or DB2 command, no `EVALUATE`-driven dispatch. The only
      `CALL` is the fixed literal `CALL 'CEE3ABD' USING ABCODE, TIMING`
      at line 632 (the abend service), called with numeric literals
      (lines 630-631). |

## Summary line

```
interest-calculation: 17 confirmed / 21 dismissed / 4 manual verdicts, file written
```

Counting:
- **N (confirmed) = 17** — AN-INTCALC-01 .. AN-INTCALC-17 (each with a
  finding, a class, an anchor, a glyph). Breakdown: 14 excavation `▲`
  markers folded into findings + 3 raised by the manual hunt
  (AN-INTCALC-01 D1, AN-INTCALC-02 D6, AN-INTCALC-05 D8).
- **M (dismissed) = 21** — D4: 12 candidates (remaining `PIC 9(N)` scan
  candidates, judged as layout declarations, not runtime limits) + D5: 3
  (year-related scan candidates, judged as 4-digit-year copies) + D9: 5
  (all `OPEN` scan candidates, judged as properly closed on the normal
  path, abend-delegated on the abnormal path) + 1 excavation marker
  (#3, "REWRITE of an unread record" — infeasible because the branch
  that would run it is the dead `ELSE` of AN-INTCALC-01)
  = **12 + 3 + 5 + 1 = 21**. Every one of the 21 judge-packet
  candidates (D4: 13, D5: 3, D9: 5) and all 15 excavation markers has
  an explicit disposition; nothing was dropped silently.
- **K (manual verdicts) = 4** — one per manual-hunt class (D1, D6, D8,
  S2); D1/D6/D8 are "finding present" verdicts, S2 is a "none found by
  reading" verdict.
