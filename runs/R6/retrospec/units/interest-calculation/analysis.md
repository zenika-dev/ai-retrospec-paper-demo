# Unit analysis — interest-calculation

Single-packet unit (packet `interest-calculation.p1`). Both map and reduce were
performed by this worker. All six packet files were read fully (`▲` none: no
partial/windowed reads; `app/cbl/CBACT04C.cbl` read to its last line, 652).

Source files (this unit only):
`app/cbl/CBACT04C.cbl`, `app/cpy/CVTRA01Y.cpy`, `app/cpy/CVTRA02Y.cpy`,
`app/data/ASCII/discgrp.txt`, `app/jcl/DISCGRP.jcl`, `app/jcl/INTCALC.jcl`.

> Note: three record/field definitions this program **uses** — `ACCOUNT-RECORD`
> (and `ACCT-CURR-*`), `CARD-XREF-RECORD` (and `XREF-*`), `TRAN-RECORD`
> (and `TRAN-*`) — are pulled in by `COPY` statements that point at copybooks
> that are **not in this packet** (`CVACT01Y`, `CVACT03Y`, `CVTRA05Y`). Their
> field layouts are documented here only as far as the in-packet lines prove
> them; anything beyond that is marked ◐ or ○.

## Program — `CBACT04C` (batch COBOL interest calculator)

Role: for a sorted run of transaction-category balances (one row per
account + transaction category), look up the annual interest rate for that
account's disclosure group, compute the one-month accrual, write one settlement
transaction per category to an output transaction file, and post the summed
accrual for each account back into the account master `ACCT-CURR-BAL`.

File controls / opens:
- Opens five files, all required before the main loop — `OPEN INPUT`
  `TCATBAL-FILE` [app/cbl/CBACT04C.cbl:236], `OPEN INPUT` `XREF-FILE`
  [app/cbl/CBACT04C.cbl:254], `OPEN INPUT` `DISCGRP-FILE`
  [app/cbl/CBACT04C.cbl:272], `OPEN I-O` `ACCOUNT-FILE`
  [app/cbl/CBACT04C.cbl:291], `OPEN OUTPUT` `TRANSACT-FILE`
  [app/cbl/CBACT04C.cbl:309]; all driven from `PERFORM` 0000/0100/0200/0300/0400
  [app/cbl/CBACT04C.cbl:182-186]. Any open failure routes to `9999-ABEND-PROGRAM`
  (e.g. the DISCGRP-open error path) [app/cbl/CBACT04C.cbl:280-284].
  ▲ anomaly-candidate: the DISCGRP open-failure text reads `ERROR OPENING DALY REJECTS FILE`
  (copy/paste from the daily-rejects job), not a disclosure-group message
  [app/cbl/CBACT04C.cbl:281] ●
- `TCATBAL-FILE` is the interest base, sequential, keyed by
  `FD-TRAN-CAT-KEY` [app/cbl/CBACT04C.cbl:28-32]; the account file is opened
  `I-O` and random, because it is REWRITTEN
  [app/cbl/CBACT04C.cbl:41-45, 291]; the transaction file is opened `OUTPUT`
  (new) [app/cbl/CBACT04C.cbl:53-56, 309].

### Main loop (per category row) — `PROCEDURE` [app/cbl/CBACT04C.cbl:180-232]

Numbered steps:

1. `PERFORM UNTIL END-OF-FILE = 'Y'` [app/cbl/CBACT04C.cbl:188]; each iteration
   calls `1000-TCATBALF-GET-NEXT`, which issues
   `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD` [app/cbl/CBACT04C.cbl:325-326].
   File status `00` = AOK, `10`/EOF = `APPL-EOF`, anything else = error abend
   [app/cbl/CBACT04C.cbl:327-346].
2. Per-row bookkeeping (runs on **every** accepted row, before any boundary
   logic): `ADD 1 TO WS-RECORD-COUNT` [app/cbl/CBACT04C.cbl:192] increments a
   per-run input-record counter; `DISPLAY TRAN-CAT-BAL-RECORD`
   [app/cbl/CBACT04C.cbl:193] dumps the **entire** input record — including
   `TRAN-CAT-BAL` (the balance, `PIC S9(09)V99`
   [app/cpy/CVTRA01Y.cpy:9]) — to `SYSOUT` on every row. The latter is a real
   operational side-effect (a full-record, balance-bearing log line per input
   row), not just a debug aid. ●
   Account-boundary detection: `IF TRANCAT-ACCT-ID NOT= WS-LAST-ACCT-NUM`
   [app/cbl/CBACT04C.cbl:194]. On a change, the **previous** account's
   accumulated interest is flushed via `1050-UPDATE-ACCOUNT`
   [app/cbl/CBACT04C.cbl:195-196] (suppressed on the very first account, gated by
   `WS-FIRST-TIME` [app/cbl/CBACT04C.cbl:195-198, 170]), then
   `MOVE 0 TO WS-TOTAL-INT` resets the per-account accumulator
   [app/cbl/CBACT04C.cbl:200]. This relies on the TCATBAL file being **sorted by
   `TRANCAT-ACCT-ID`** in input order. ◐
3. Fetch the account master: `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID`
   [app/cbl/CBACT04C.cbl:202] then `1100-GET-ACCT-DATA` →
   `READ ACCOUNT-FILE INTO ACCOUNT-RECORD`, with an `INVALID KEY`
   `DISPLAY 'ACCOUNT NOT FOUND'` [app/cbl/CBACT04C.cbl:372-376]; a non-`00`
   status (incl. invalid key `23`) is an abend [app/cbl/CBACT04C.cbl:378-390].
4. Fetch the card number by reverse index: `MOVE TRANCAT-ACCT-ID TO FD-XREF-ACCT-ID`
   then `1110-GET-XREF-DATA` →
   `READ XREF-FILE INTO CARD-XREF-RECORD KEY IS FD-XREF-ACCT-ID`
   [app/cbl/CBACT04C.cbl:394-395] (using the *alternate* key on XREF
   [app/cbl/CBACT04C.cbl:34-38]); invalid key → `'ACCOUNT NOT FOUND'` + abend
   [app/cbl/CBACT04C.cbl:396-412].
5. Build the disclosure-group key from the account + category and look up the
    rate: `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID`
    [app/cbl/CBACT04C.cbl:210], `MOVE TRANCAT-CD TO FD-DIS-TRAN-CAT-CD`
    [app/cbl/CBACT04C.cbl:211], `MOVE TRANCAT-TYPE-CD TO FD-DIS-TRAN-TYPE-CD`
    [app/cbl/CBACT04C.cbl:212], then `PERFORM 1200-GET-INTEREST-RATE`
    [app/cbl/CBACT04C.cbl:213].
6. Compute only if a non-zero rate was found: `IF DIS-INT-RATE NOT = 0`
   [app/cbl/CBACT04C.cbl:214] → `1300-COMPUTE-INTEREST` then (empty)
   `1400-COMPUTE-FEES` [app/cbl/CBACT04C.cbl:215-216].
7. At true EOF (the `ELSE` of the outer IF) the **last** account is flushed
   once more by `1050-UPDATE-ACCOUNT` [app/cbl/CBACT04C.cbl:219-220, 221].
   **Empty-input guard (absent):** there is **no** check that any row was
   actually read before this branch runs. `END-OF-FILE` starts `'N'`
   [app/cbl/CBACT04C.cbl:137]; if the **first** `READ` in `1000-TCATBALF-GET-NEXT`
   returns EOF (`APPL-EOF → END-OF-FILE='Y'`) [app/cbl/CBACT04C.cbl:330-340], the
   loop body's `IF END-OF-FILE='N'` is false and control falls straight to the
   `ELSE`, which calls `1050-UPDATE-ACCOUNT` unconditionally
   [app/cbl/CBACT04C.cbl:219-220]. That routine issues
   `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
   [app/cbl/CBACT04C.cbl:356] against an `ACCOUNT-RECORD` that was **never
   READ** (`1100-GET-ACCT-DATA` runs only inside the per-row branch
   [app/cbl/CBACT04C.cbl:203]) — so an empty TCATBAL input REWRITES a stale /
   uninitialized account record rather than no-opping. ● That an empty input
   is even a plausible/allowed case is uncertain. ○

### Rate lookup — `1200-GET-INTEREST-RATE` [app/cbl/CBACT04C.cbl:415-460]

The rate is looked up by **disclosure group**, i.e. by the composite key
`(account group id, transaction type, transaction category)` that matches the
DISCGRP record key `DIS-GROUP-KEY` [app/cpy/CVTRA02Y.cpy:5-8]
(`DIS-ACCT-GROUP-ID PIC X(10)` + `DIS-TRAN-TYPE-CD PIC X(02)` +
`DIS-TRAN-CAT-CD PIC 9(04)` [app/cpy/CVTRA02Y.cpy:6-8]).

Steps:
1. `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` against the just-built key
   [app/cbl/CBACT04C.cbl:416].
2. `INVALID KEY` → messages `DISCLOSURE GROUP RECORD MISSING` /
   `TRY WITH DEFAULT GROUP CODE` [app/cbl/CBACT04C.cbl:417-419].
3. The gate reads **literally** `IF DISCGRP-STATUS = '00' OR '23'`
   [app/cbl/CBACT04C.cbl:422] — a malformed / ambiguous predicate. It
   syntactically tests `DISCGRP-STATUS = '00'`; the `OR '23'` is a bare string
   operand, **not** a proper `DISCGRP-STATUS = '23'` test ●. Under COBOL
   condition rules the bare non-zero literal `'23'` makes the whole
   condition read as *always true*, so `APPL-RESULT` is set to AOK and the
   `ELSE`/abend branch [app/cbl/CBACT04C.cbl:428-435] is effectively
   unreachable — this does NOT clearly express the intended "`00` or `23` is
   OK". ◐ The `23` (record-not-found) → `'DEFAULT'` fallback is actually
   handled a statement later, by a **correct** comparison
   `IF DISCGRP-STATUS = '23'` [app/cbl/CBACT04C.cbl:436-438]. ▲
   anomaly-candidate: malformed `OR '23'` predicate
   [app/cbl/CBACT04C.cbl:422] ●
4. If the read came back `23` (missing), the key's group id is rewritten to the
   literal `'DEFAULT'` and the file is re-read:
   `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` → `1200-A-GET-DEFAULT-INT-RATE`
   [app/cbl/CBACT04C.cbl:436-438]; `1200-A` reads the same file and accepts only
   status `00`, else abends [app/cbl/CBACT04C.cbl:443-459]. So the only
   hard-coded fallback key is `'DEFAULT'` [app/cbl/CBACT04C.cbl:437] ●
   The rate value carried out is `DIS-INT-RATE` [app/cpy/CVTRA02Y.cpy:9].

The `'ZEROAPR'` group id present in the data appears **only** in
`discgrp.txt` [app/data/ASCII/discgrp.txt:35-51]; the program never references
it (no code path builds a `'ZEROAPR'` key). ○

### Interest computation — `1300-COMPUTE-INTEREST` [app/cbl/CBACT04C.cbl:462-470]

Actual formula (verbatim):
`COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`
[app/cbl/CBACT04C.cbl:464-465] ●

- **Interest basis / balance field:** the multiplier is `TRAN-CAT-BAL`, the
  per-category balance read from the TCATBAL file (not the account balance).
  `TRAN-CAT-BAL PIC S9(09)V99` [app/cpy/CVTRA01Y.cpy:9].
- **Rate:** `DIS-INT-RATE PIC S9(04)V99` [app/cpy/CVTRA02Y.cpy:9]. Dividing a
  *percent* rate by `1200 = 100 × 12` shows the rate is an **annual percentage**
  and the accrual is **1/12 of it** (a flat monthly of the APR, no day-count /
  actual-360 logic is present). ◐
- **Rounding:** the destination `WS-MONTHLY-INT PIC S9(09)V99`
  [app/cbl/CBACT04C.cbl:168] has two decimals; the `COMPUTE` carries no
  `ROUNDED` clause, so COBOL default (truncate to 2 decimals) applies. ◐
- **Sign:** both operands are signed (`S9` in both copybooks
  [app/cpy/CVTRA01Y.cpy:9][app/cpy/CVTRA02Y.cpy:9]); a negative balance or
  negative rate yields a negative accrual — no sign forcing.
  [app/cbl/CBACT04C.cbl:464-465]
- **Accumulation:** `ADD WS-MONTHLY-INT TO WS-TOTAL-INT`
  [app/cbl/CBACT04C.cbl:467] (per-account running total, reset per account at
  [app/cbl/CBACT04C.cbl:200]).
- **Worked example:** `TRAN-CAT-BAL = 10000.00`, `DIS-INT-RATE = 00150`
   (5 numeric digit glyphs) with `V99` (two implied decimals) → `1.50`, i.e.
   1.50% APR → `(10000.00 × 1.50) / 1200 = 12.50` monthly.
   `DIS-INT-RATE PIC S9(04)V99` is a **6-position** field (sign + digits), not
   5; the data row supplies `00150{` — five digit glyphs `00150` plus a **sign
   character in position 6** (the `{` glyph, a trailing-sign nibble)
   [app/data/ASCII/discgrp.txt:1; positions 17-22]. The five digit glyphs read
   as `1.50`; the sign position is carried as a separate character and its
   encoding (`{` negative vs. positive nibble) cannot be determined from these
   files alone ○. Worked-example arithmetic is on the confirmed formula;
   inputs illustrative, sign resolution flagged. ◐

### Settlement transaction write — `1300-B-WRITE-TX` [app/cbl/CBACT04C.cbl:473-515]

One transaction record is written per non-zero-rate category (step:
`PERFORM 1300-B-WRITE-TX` [app/cbl/CBACT04C.cbl:468]). Fields set:
1. `ADD 1 TO WS-TRANID-SUFFIX` [app/cbl/CBACT04C.cbl:474].
2. `TRAN-ID` = `PARM-DATE` (the JCL run date) string-concat with the suffix:
   `STRING PARM-DATE, WS-TRANID-SUFFIX DELIMITED BY SIZE INTO TRAN-ID`
   [app/cbl/CBACT04C.cbl:476-480]; `PARM-DATE PIC X(10)` comes from
   `EXTERNAL-PARMS` [app/cbl/CBACT04C.cbl:176-178] and is supplied by the JCL
   (see flows — `PARM='2022071800'` [app/jcl/INTCALC.jcl:22]).
3. `MOVE '01' TO TRAN-TYPE-CD` [app/cbl/CBACT04C.cbl:482] (hard-coded type).
4. `MOVE '05' TO TRAN-CAT-CD` [app/cbl/CBACT04C.cbl:483] (hard-coded interest
   category).
5. `MOVE 'System' TO TRAN-SOURCE` [app/cbl/CBACT04C.cbl:484].
6. `TRAN-DESC` = `'Int. for a/c ' ∥ ACCT-ID` [app/cbl/CBACT04C.cbl:485-489].
7. **Amount posted to the transaction:** `MOVE WS-MONTHLY-INT TO TRAN-AMT`
   [app/cbl/CBACT04C.cbl:490] — i.e. the *per-category* accrual, not the sum.
   ▲ anomaly-candidate: the transaction records carry per-category amounts while
   the account master receives the per-account sum (below) — consistent, but
   two different figures for the same money movement [app/cbl/CBACT04C.cbl:352, 490]
8. `MOVE 0 TO TRAN-MERCHANT-ID`; merchant name/city/zip = spaces
   [app/cbl/CBACT04C.cbl:491-494].
9. `MOVE XREF-CARD-NUM TO TRAN-CARD-NUM` [app/cbl/CBACT04C.cbl:495] (card number
   recovered from step 4 / the XREF file [app/cbl/CBACT04C.cbl:394-395]).
10. Timestamp: `PERFORM Z-GET-DB2-FORMAT-TIMESTAMP` builds `DB2-FORMAT-TS`
    [app/cbl/CBACT04C.cbl:496, 613-626]; `MOVE DB2-FORMAT-TS TO TRAN-ORIG-TS`
    and `TO TRAN-PROC-TS` [app/cbl/CBACT04C.cbl:497-498].
11. `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` [app/cbl/CBACT04C.cbl:500],
    status checked, abend on error [app/cbl/CBACT04C.cbl:501-514].
    (`TRAN-RECORD` field layout is defined in the non-packet copybook `CVTRA05Y`,
    pulled in by `COPY CVTRA05Y` [app/cbl/CBACT04C.cbl:117]; only `FD-TRANFILE-REC`
    `FD-TRANS-ID PIC X(16)` + `FD-ACCT-DATA PIC X(334)` is provable in-packet
    [app/cbl/CBACT04C.cbl:89-92].) ◐

### Fees — `1400-COMPUTE-FEES` [app/cbl/CBACT04C.cbl:518-520]

Body is only `* To be implemented` then `EXIT`
[app/cbl/CBACT04C.cbl:519-520]. No fee is ever computed or written by this
program, even though it is reached for every non-zero-rate category
[app/cbl/CBACT04C.cbl:216] and the JCL header says "compute interest **and
fees**" [app/jcl/INTCALC.jcl:20]. ▲ anomaly-candidate: fee path is a no-op stub
[app/cbl/CBACT04C.cbl:518-520] ●

### Account write-back — `1050-UPDATE-ACCOUNT` [app/cbl/CBACT04C.cbl:350-370]

- `ADD WS-TOTAL-INT TO ACCT-CURR-BAL` [app/cbl/CBACT04C.cbl:352] — the summed
  per-category accrual is added into the account's current balance. The
  destination field `ACCT-CURR-BAL` is defined in the non-packet copybook
  (`COPY CVACT01Y` [app/cbl/CBACT04C.cbl:112]); its exact offset/layout is
  ○ (not provable in this packet).
- `MOVE 0 TO ACCT-CURR-CYC-CREDIT` and `MOVE 0 TO ACCT-CURR-CYC-DEBIT`
  [app/cbl/CBACT04C.cbl:353-354] — two "current cycle" fields reset to zero on
  every posting (semantics of these two fields are in `CVACT01Y`, outside this
  packet) ○
- Persisted: `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
  [app/cbl/CBACT04C.cbl:356]; status checked → abend on failure
  [app/cbl/CBACT04C.cbl:357-369]. The account file must therefore have been
  opened `I-O` (confirmed [app/cbl/CBACT04C.cbl:291]).

### Error / rejection paths (all funnel to a single abend)

- `9999-ABEND-PROGRAM`: `DISPLAY 'ABENDING PROGRAM'`, sets `ABCODE`=999,
  `CALL 'CEE3ABD' USING ABCODE, TIMING` [app/cbl/CBACT04C.cbl:628-632];
  `DISPLAY` of the numeric file status via `9910-DISPLAY-IO-STATUS`
  [app/cbl/CBACT04C.cbl:635-648].
- Rejection summary: file-open failure (any of the five) [app/cbl/CBACT04C.cbl:234-323];
  non-EOF read error on TCATBAL [app/cbl/CBACT04C.cbl:339-346]; account not
  found (invalid key → status≠00) [app/cbl/CBACT04C.cbl:374-390]; xref not found
  [app/cbl/CBACT04C.cbl:394-412]; disclosure-group status neither `00` nor `23`
  [app/cbl/CBACT04C.cbl:422-435]; default-group read failing [app/cbl/CBACT04C.cbl:444-459];
  write/REWRITE failure [app/cbl/CBACT04C.cbl:356-369, 500-514]; any close failure
  [app/cbl/CBACT04C.cbl:522-611].
- Graceful (non-abend) path: disclosure-group key `23` → `'DEFAULT'` fallback
  [app/cbl/CBACT04C.cbl:436-438]; `DIS-INT-RATE = 0` → skip compute+fees entirely
  (no transaction written for that category) [app/cbl/CBACT04C.cbl:214].

### Timestamp helper — `Z-GET-DB2-FORMAT-TIMESTAMP` [app/cbl/CBACT04C.cbl:613-626]

`FUNCTION CURRENT-DATE` → `COBOL-TS`, reassembled per the `FILLER REDEFINES
DB2-FORMAT-TS` layout `DB2-YYYY/-STREEP-1/MM/-STREEP-2/DD/-STREEP-3/HH/-DOT-1/
MIN/-DOT-2/SS/-DOT-3/MIL/REST` (STREEPs `'-'`, DOTS `'.'`, `DB2-REST` `'0000'`)
[app/cbl/CBACT04C.cbl:151-165, 615-624], yielding `YYYY-MM-DD-HH.MM.SS.MMM` —
a dash before the hour and a 6-digit millisecond tail (2-digit `DB2-MIL`
[app/cbl/CBACT04C.cbl:621, 164] followed by the 4-digit `DB2-REST`
[app/cbl/CBACT04C.cbl:622, 165]) — into `DB2-FORMAT-TS PIC X(26)`
[app/cbl/CBACT04C.cbl:150], then copied into `TRAN-ORIG-TS` /
`TRAN-PROC-TS` [app/cbl/CBACT04C.cbl:497-498].

## Supporting packet files

- `app/cpy/CVTRA01Y.cpy` — defines `TRAN-CAT-BAL-RECORD` (RECLN 50) incl.
  `TRAN-CAT-BAL` interest base [app/cpy/CVTRA01Y.cpy:4-10].
- `app/cpy/CVTRA02Y.cpy` — defines `DIS-GROUP-RECORD` (RECLN 50) incl. the
  `DIS-INT-RATE` rate field [app/cpy/CVTRA02Y.cpy:4-10].
- `app/data/ASCII/discgrp.txt` — the flat rate table loaded into the DISCGRP
  VSAM [app/jcl/DISCGRP.jcl:54-62]; 51 records: real groups
  [app/data/ASCII/discgrp.txt:1-17], a `DEFAULT   ` block
  [app/data/ASCII/discgrp.txt:18-34], and a `ZEROAPR   ` block (all rates
  `00000`) [app/data/ASCII/discgrp.txt:35-51].
- `app/jcl/DISCGRP.jcl` — IDCAMS job that (re)builds the `DISCGRP.VSAM.KSDS`
  cluster: `KEYS(16 0)` and `RECORDSIZE(50 50)`
  [app/jcl/DISCGRP.jcl:36-49], then `REPRO` from `DISCGRP.PS`
  [app/jcl/DISCGRP.jcl:54-62]. Key length 16 = the 16-byte
  `DIS-GROUP-KEY` composite [app/cpy/CVTRA02Y.cpy:5-8].
- `app/jcl/INTCALC.jcl` — the batch trigger for `CBACT04C` (see flows).

## Anomaly candidates (collected by interpret phase)

- `1400-COMPUTE-FEES` is an unimplemented stub despite the JCL describing
  "interest and fees" [app/cbl/CBACT04C.cbl:518-520][app/jcl/INTCALC.jcl:20].
- DISCGRP open-error message mislabelled `DALY REJECTS` [app/cbl/CBACT04C.cbl:281].
- Per-account grouping depends on implicit sort order of the TCATBAL input
  [app/cbl/CBACT04C.cbl:194].
- `TRAN-ID` suffix resets to 0 every run (`WS-TRANID-SUFFIX VALUE 0`
  [app/cbl/CBACT04C.cbl:173]) and `TRAN-ID = PARM-DATE ∥ suffix`
  [app/cbl/CBACT04C.cbl:476-480] → re-running with the same `PARM` collides.
- Account posted twice-safe? `ACCT-CURR-BAL` is ADDed, not SET, at
  [app/cbl/CBACT04C.cbl:352] — a re-run on the same input re-accrues interest
  (no idempotency / reversal in this unit). ◐
