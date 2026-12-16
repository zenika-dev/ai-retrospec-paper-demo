# analysis.md — interest-calculation

Single-packet unit (interest-calculation.p1). All anchors point to the six
packet files listed in the unit's packet plan.

## CBACT04C — monthly interest accrual batch program

**Role:** Batch COBOL program that reads per-category account balances
(TCATBAL), looks up the disclosure-group interest rate for each category, computes
monthly interest, writes a settlement transaction record per category, and
updates the account master with accumulated interest. ●
[app/cbl/CBACT04C.cbl:1-6]

**Program-id:** `CBACT04C` ● [app/cbl/CBACT04C.cbl:23]

### Main algorithm (numbered steps)

1. **Open all files.** Opens TCATBAL-FILE (INPUT), XREF-FILE (INPUT),
   DISCGRP-FILE (INPUT), ACCOUNT-FILE (I-O), TRANSACT-FILE (OUTPUT). Each open
   checks file status `'00'`; any non-zero status calls `9910-DISPLAY-IO-STATUS`
   then `9999-ABEND-PROGRAM`. ● [app/cbl/CBACT04C.cbl:182-186, 234-323]

2. **Sequential read loop over TCATBAL.** Reads `TCATBAL-FILE` sequentially
   (`1000-TCATBALF-GET-NEXT`) into `TRAN-CAT-BAL-RECORD`. EOF sets
   `END-OF-FILE = 'Y'` (file status `'10'`). ● [app/cbl/CBACT04C.cbl:188-222,
   325-348]

3. **Account-group boundary detection.** When `TRANCAT-ACCT-ID` changes (i.e.
   differs from `WS-LAST-ACCT-NUM`), the program: (a) if not the first account,
   performs `1050-UPDATE-ACCOUNT` to flush the accumulated `WS-TOTAL-INT` to the
   previous account; (b) resets `WS-TOTAL-INT` to 0; (c) saves the new account
   id; (d) reads the account master (`1100-GET-ACCT-DATA`); (e) reads the
   cross-reference (`1110-GET-XREF-DATA`) using the alternate key
   `FD-XREF-ACCT-ID` to obtain `XREF-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:194-206]

4. **Disclosure-group rate lookup.** Builds the DISCGRP key from
   `ACCT-GROUP-ID` (from the account record), `TRANCAT-TYPE-CD`, and
   `TRANCAT-CD` (from the TCATBAL record), then reads `DISCGRP-FILE` randomly
   (`1200-GET-INTEREST-RATE`). ● [app/cbl/CBACT04C.cbl:210-213, 415-420]

5. **DEFAULT fallback.** If the DISCGRP lookup returns file status `'23'`
   (key not found), the program sets `FD-DIS-ACCT-GROUP-ID = 'DEFAULT'` and
   retries via `1200-A-GET-DEFAULT-INT-RATE` (a plain READ without KEY clause,
   using the key field already populated). ● [app/cbl/CBACT04C.cbl:436-439,
   443-460]

6. **Interest computation.** If `DIS-INT-RATE NOT = 0`, performs
   `1300-COMPUTE-INTEREST`: ● [app/cbl/CBACT04C.cbl:214-217]

   **Formula (verbatim):**
   ```
   COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200
   ```
   [app/cbl/CBACT04C.cbl:464-465]

   - `TRAN-CAT-BAL` is `PIC S9(09)V99` (cents-implicit signed decimal)
     [app/cpy/CVTRA01Y.cpy:9].
   - `DIS-INT-RATE` is `PIC S9(04)V99` (e.g. `00150{` = 1.50%)
     [app/cpy/CVTRA02Y.cpy:9].
   - `WS-MONTHLY-INT` is `PIC S9(09)V99` [app/cbl/CBACT04C.cbl:168].
   - The divisor `1200` converts an annual percentage rate to a monthly rate
     (rate% / 12 months = rate / 1200). ● [app/cbl/CBACT04C.cbl:465]

   **Worked example:**
   - `TRAN-CAT-BAL` = 10000.00 (a balance of $10 000.00)
   - `DIS-INT-RATE` = 1.50 (stored as `00150{`, meaning 1.50%)
   - `WS-MONTHLY-INT` = (10000.00 * 1.50) / 1200 = 15000.00 / 1200 = **12.50**
   - So a $10 000 balance at 1.50% APR yields $12.50 monthly interest. ●
     [app/cbl/CBACT04C.cbl:464-465, app/cpy/CVTRA01Y.cpy:9,
     app/cpy/CVTRA02Y.cpy:9]

7. **Accumulate and write transaction.** `WS-MONTHLY-INT` is added to
   `WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:467]. Then `1300-B-WRITE-TX` writes a
   settlement transaction record:
   - `TRAN-ID` = `PARM-DATE` concatenated with `WS-TRANID-SUFFIX` (incremented
     per transaction) ● [app/cbl/CBACT04C.cbl:474-480]
   - `TRAN-TYPE-CD` = `'01'` ● [app/cbl/CBACT04C.cbl:482]
   - `TRAN-CAT-CD` = `'05'` ● [app/cbl/CBACT04C.cbl:483]
   - `TRAN-SOURCE` = `'System'` ● [app/cbl/CBACT04C.cbl:484]
   - `TRAN-DESC` = `'Int. for a/c ' || ACCT-ID` ● [app/cbl/CBACT04C.cbl:485-489]
   - `TRAN-AMT` = `WS-MONTHLY-INT` ● [app/cbl/CBACT04C.cbl:490]
   - `TRAN-MERCHANT-ID` = 0, `TRAN-MERCHANT-NAME/CITY/ZIP` = SPACES ●
     [app/cbl/CBACT04C.cbl:491-494]
   - `TRAN-CARD-NUM` = `XREF-CARD-NUM` (from the xref lookup) ●
     [app/cbl/CBACT04C.cbl:495]
   - `TRAN-ORIG-TS` and `TRAN-PROC-TS` = `DB2-FORMAT-TS` (current timestamp)
     ● [app/cbl/CBACT04C.cbl:496-498]
   - Writes `FD-TRANFILE-REC FROM TRAN-RECORD` to TRANSACT-FILE. ●
     [app/cbl/CBACT04C.cbl:500]

8. **Fee computation (stub).** `1400-COMPUTE-FEES` is a no-op stub with a
   `* To be implemented` comment — no code executes. ●
   [app/cbl/CBACT04C.cbl:518-520]

9. **No final account update at EOF.** The `PERFORM UNTIL END-OF-FILE = 'Y'`
   at [app/cbl/CBACT04C.cbl:188] is a test-before loop: the condition is
   checked before each iteration, so when `1000-TCATBALF-GET-NEXT` (line 190)
   sets `END-OF-FILE = 'Y'` at EOF, the loop exits at the top of the next
   iteration without entering the body. The `ELSE` branch at
   [app/cbl/CBACT04C.cbl:219-220] contains `PERFORM 1050-UPDATE-ACCOUNT` but is
   **dead code** — it is only reachable if `END-OF-FILE = 'Y'` *before* the loop
   body begins, which the test-before guard at line 188 prevents. After the
   loop exits (`END-PERFORM` at [app/cbl/CBACT04C.cbl:222]), only CLOSE
   statements ([app/cbl/CBACT04C.cbl:224-228]) and a DISPLAY
   ([app/cbl/CBACT04C.cbl:230]) execute. Consequently, the **last account's
   accumulated `WS-TOTAL-INT` is never posted to the account master** — there
   is no final flush after the loop. The account update
   (`1050-UPDATE-ACCOUNT`) only fires on account-id *change*
   ([app/cbl/CBACT04C.cbl:194-196]), so every account except the last one is
   updated; the final account's interest is silently lost. ●
   [app/cbl/CBACT04C.cbl:188-222, 219-220, 224-228]

10. **Close all files.** Closes TCATBAL, XREF, DISCGRP, ACCOUNT, TRANSACT in
    order. ● [app/cbl/CBACT04C.cbl:224-228, 522-611]

### PARM input

The program receives `EXTERNAL-PARMS` via `PROCEDURE DIVISION USING`:
- `PARM-LENGTH` PIC S9(04) COMP ● [app/cbl/CBACT04C.cbl:177]
- `PARM-DATE` PIC X(10) ● [app/cbl/CBACT04C.cbl:178]

The JCL passes `PARM='2022071800'` — a 10-character date string
(`YYYYMMDD00`) used to build `TRAN-ID` by concatenation with the suffix. ●
[app/jcl/INTCALC.jcl:22, app/cbl/CBACT04C.cbl:476-480]

### Timestamp generation

`Z-GET-DB2-FORMAT-TIMESTAMP` calls `FUNCTION CURRENT-DATE`, decomposes it into
components, and assembles a 26-character DB2-format timestamp
`YYYY-MM-DD-HH.MM.SS.uuuuuu` (with `DB2-REST` set to `'0000'`). Note: the field
names use `DB2-STREEP-1/2/3` for the dash separators (the literal string
`STREEP`, not `STREP` — preserved verbatim per confidence.md rule 2). ●
[app/cbl/CBACT04C.cbl:141-165, 613-626]

### Error and edge handling

- **File open/read/write failures:** Each I/O operation checks file status.
  Status `'00'` = success; `'10'` = EOF (only for sequential TCATBAL read);
  `'23'` = key-not-found (DISCGRP only — triggers DEFAULT fallback). All other
  non-zero statuses abend via `9999-ABEND-PROGRAM` which calls `CEE3ABD` with
  `ABCODE=999`, `TIMING=0`. ● [app/cbl/CBACT04C.cbl:234-249, 325-348,
  350-370, 628-632]
- **INVALID KEY on account read:** `1100-GET-ACCT-DATA` displays
  `'ACCOUNT NOT FOUND: ' FD-ACCT-ID` but then falls through to the status check
  which sets `APPL-RESULT = 12` and abends. ● [app/cbl/CBACT04C.cbl:373-391]
- **INVALID KEY on xref read:** Same pattern — displays the message, then
  abends on non-zero status. ● [app/cbl/CBACT04C.cbl:394-412]
- **Zero interest rate skip:** When `DIS-INT-RATE = 0`, steps 1300 and 1400 are
  skipped entirely — no transaction is written and no interest is accumulated
  for that category. ● [app/cbl/CBACT04C.cbl:214-217]
- **Fee computation not implemented:** `1400-COMPUTE-FEES` is a stub. ●
  [app/cbl/CBACT04C.cbl:518-520]
- **Dead counter `WS-RECORD-COUNT`:** `ADD 1 TO WS-RECORD-COUNT` executes on
  every non-EOF TCATBAL iteration, but the counter is never displayed, tested,
  or used for any decision — it is incremented and then ignored. This is a
  dead variable; its value has no effect on program behavior. ●
  [app/cbl/CBACT04C.cbl:192]
- **I/O status decode (`9910-DISPLAY-IO-STATUS`):** Called from every I/O error
  path before abend. The paragraph branches on whether the 2-byte `IO-STATUS`
  is numeric and whether `IO-STAT1 = '9'`. If non-numeric or status-class 9,
  it treats the status as a binary value: moves `IO-STAT1` to the first byte
  of a 4-char display field, redefines `IO-STAT2` as a 2-byte binary integer
  (`TWO-BYTES-BINARY`/`TWO-BYTES-RIGHT`), then moves that binary to
  `IO-STATUS-0403` to form a 4-character display string. Otherwise (numeric,
  non-class-9), it pads `'0000'` into the display field and overlays the
  2-digit status at position 3:2. Both branches `DISPLAY 'FILE STATUS IS:
  NNNN' IO-STATUS-04` to SYSOUT. This is the standard error-diagnostic
  routine invoked before `9999-ABEND-PROGRAM` on any non-zero file status
  that is not `'10'` (EOF) or `'23'` (key-not-found fallback). ●
  [app/cbl/CBACT04C.cbl:635-648]

### External calls

- `CEE3ABD` — Language Environment abend routine, called from
  `9999-ABEND-PROGRAM` with `ABCODE=999`, `TIMING=0`. ●
  [app/cbl/CBACT04C.cbl:632]
- `FUNCTION CURRENT-DATE` — COBOL intrinsic, used in
  `Z-GET-DB2-FORMAT-TIMESTAMP`. ● [app/cbl/CBACT04C.cbl:614]

### Copybooks included

- `CVTRA01Y` — `TRAN-CAT-BAL-RECORD` (TCATBAL record layout). ●
  [app/cbl/CBACT04C.cbl:97]
- `CVACT03Y` — `CARD-XREF-RECORD` (xref record layout, non-packet copybook).
  ● [app/cbl/CBACT04C.cbl:102]
- `CVTRA02Y` — `DIS-GROUP-RECORD` (DISCGRP record layout). ●
  [app/cbl/CBACT04C.cbl:107]
- `CVACT01Y` — `ACCOUNT-RECORD` (account master layout, non-packet copybook).
  ● [app/cbl/CBACT04C.cbl:112]
- `CVTRA05Y` — `TRAN-RECORD` (settlement transaction layout, non-packet
  copybook). ● [app/cbl/CBACT04C.cbl:117]

### Anomaly candidates

- **▲ anomaly-candidate: Fee computation is a no-op stub.** `1400-COMPUTE-FEES`
  contains only `* To be implemented` and `EXIT` — fees are never computed
  despite the JCL comment saying "compute interest and fees"
  [app/jcl/INTCALC.jcl:20]. The PERFORM is always called after interest
  computation [app/cbl/CBACT04C.cbl:216] but does nothing. ●
  [app/cbl/CBACT04C.cbl:518-520]

- **▲ anomaly-candidate: Cycle credit/debit zeroed without prior accumulation.**
  `1050-UPDATE-ACCOUNT` unconditionally moves 0 to both
  `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT`
  [app/cbl/CBACT04C.cbl:353-354], destroying any existing cycle totals when
  interest is posted. ● [app/cbl/CBACT04C.cbl:350-356]

- **▲ anomaly-candidate: MISLEADING error message in DISCGRP open.**
  `0200-DISCGRP-OPEN` displays `'ERROR OPENING DALY REJECTS FILE'` on failure
  — this is the disclosure-group file, not the daily rejects file. The
  message is a copy-paste error. ● [app/cbl/CBACT04C.cbl:281]

- **▲ anomaly-candidate: INVALID KEY on account read does not skip the
  record.** `1100-GET-ACCT-DATA` displays `'ACCOUNT NOT FOUND'` on INVALID KEY
  [app/cbl/CBACT04C.cbl:374-376] but the program continues to the status check,
  which will abend — there is no graceful skip of the TCATBAL record. ●
  [app/cbl/CBACT04C.cbl:372-391]

- **▲ anomaly-candidate: DEFAULT fallback does not set type/cat code.** When
  the initial DISCGRP lookup fails with status `'23'`, only
  `FD-DIS-ACCT-GROUP-ID` is set to `'DEFAULT'`
  [app/cbl/CBACT04C.cbl:437]; `FD-DIS-TRAN-TYPE-CD` and
  `FD-DIS-TRAN-CAT-CD` retain their values from the failed read (they were set
  at [app/cbl/CBACT04C.cbl:211-212]). This is correct behavior (the type and
  cat codes stay the same, only the group changes), but the retry READ in
  `1200-A-GET-DEFAULT-INT-RATE` does not use a KEY clause
  [app/cbl/CBACT04C.cbl:444] — it relies on the key fields still being
  populated. ● [app/cbl/CBACT04C.cbl:436-444]

- **▲ anomaly-candidate: Balance record dumped to SYSOUT on every iteration.**
  `DISPLAY TRAN-CAT-BAL-RECORD` writes the full TCATBAL input record —
  containing account id and per-category balance — to SYSOUT on every loop
  iteration. This is production-style code, not a debug stub (the surrounding
  `DISPLAY` statements for `ACCT-GROUP-ID` etc. are commented out at
  [app/cbl/CBACT04C.cbl:207-209]), yet the balance dump was left active. In a
   production batch job this would expose account financial data in the job
   log / SYSOUT spool. ● [app/cbl/CBACT04C.cbl:193]

- **▲ anomaly-candidate: Missing final-flush — last account's interest is
  never posted (dead code / data-integrity bug).** The `PERFORM UNTIL
  END-OF-FILE = 'Y'` at [app/cbl/CBACT04C.cbl:188] is test-before, so when EOF
  is hit the loop exits without entering the body. The `ELSE` at
  [app/cbl/CBACT04C.cbl:219-220] containing `PERFORM 1050-UPDATE-ACCOUNT` is
  dead code — it can never execute because the loop guard prevents entry when
  `END-OF-FILE = 'Y'`. After the loop ([app/cbl/CBACT04C.cbl:222-228]) only
  CLOSE statements run. Since `1050-UPDATE-ACCOUNT` fires only on account-id
  change ([app/cbl/CBACT04C.cbl:194-196]), the last account in the TCATBAL
  file never receives its accumulated `WS-TOTAL-INT` — the interest is
  silently lost. This is a data-integrity bug: every run under-posts the final
  account's interest. ● [app/cbl/CBACT04C.cbl:188, 219-220, 222-228, 194-196]

## Disclosure-group reference data (discgrp.txt)

The flat file `app/data/ASCII/discgrp.txt` contains 51 rows of disclosure-group
rate data. Each row is 50 characters, matching `DIS-GROUP-RECORD` RECLN 50.
● [app/cpy/CVTRA02Y.cpy:2, app/data/ASCII/discgrp.txt:1-51]

### Row layout (mapped to DIS-GROUP-RECORD)

| Positions | Field | PIC | Notes |
|---|---|---|---|
| 1-10 | `DIS-ACCT-GROUP-ID` | X(10) | Group id, left-justified, space-padded |
| 11-12 | `DIS-TRAN-TYPE-CD` | X(02) | Transaction type code |
| 13-16 | `DIS-TRAN-CAT-CD` | 9(04) | Transaction category code |
| 17-22 | `DIS-INT-RATE` | S9(04)V99 | Signed, overpunch sign in last byte |
| 23-50 | `FILLER` | X(28) | All zeros in the seed data |

● [app/cpy/CVTRA02Y.cpy:4-10, app/data/ASCII/discgrp.txt:1]

### Rate encoding

Rates use IBM signed decimal overpunch convention. The last byte of the
6-digit `DIS-INT-RATE` field carries the sign:
- `{` = positive 0 (so `00150{` = `00150` with positive sign = **001.50** →
  1.50%) ● [app/data/ASCII/discgrp.txt:1]

All rates in the seed data end with `{` (positive). The integer portion is
4 digits and the implied decimal is 2 places, so `00150` = 1.50, `00250` =
2.50, `00000` = 0.00. ● [app/cpy/CVTRA02Y.cpy:9,
app/data/ASCII/discgrp.txt:1-51]

### Group ids in the data

Three group ids appear in the data:
- `A000000000` — 17 rows (positions 1-10), rates vary by type/cat code. ●
  [app/data/ASCII/discgrp.txt:1-17]
- `DEFAULT   ` — 17 rows, used as the fallback group id in the code. ●
  [app/data/ASCII/discgrp.txt:18-34, app/cbl/CBACT04C.cbl:437]
- `ZEROAPR   ` — 17 rows, all rates `00000{` (0.00%). ●
  [app/data/ASCII/discgrp.txt:35-51]

### Transaction type codes in the data

Type codes `01` through `07` appear across the rows. Each group has the same
set of type codes. ● [app/data/ASCII/discgrp.txt:1-51]

## JCL: INTCALC.jcl — interest calculation batch job

**Job:** `//INTCALC JOB 'INTEREST CALCULATOR'` ● [app/jcl/INTCALC.jcl:1]

**Execution step:** `//STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` — runs
CBACT04C with the date parameter `2022071800`. ● [app/jcl/INTCALC.jcl:22]

**DD allocations:**

| DD Name | DSN | DISP | Notes |
|---|---|---|---|
| `STEPLIB` | `AWS.M2.CARDDEMO.LOADLIB` | SHR | Load library containing `CBACT04C` executable |
| `TCATBALF` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | SHR | Input: per-category balances |
| `XREFFILE` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | SHR | Input: card xref |
| `XREFFIL1` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` | SHR | Input: AIX path for xref alternate key |
| `ACCTFILE` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | SHR | I-O: account master |
| `DISCGRP` | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | SHR | Input: disclosure-group rates |
| `TRANSACT` | `AWS.M2.CARDDEMO.SYSTRAN(+1)` | NEW,CATLG,DELETE | Output: settlement transactions, LRECL=350 |

● [app/jcl/INTCALC.jcl:23-41]

The `TRANSACT` DD is a new generation of the `SYSTRAN` GDG, with
`RECFM=F,LRECL=350,BLKSIZE=0`. ● [app/jcl/INTCALC.jcl:37-41]

The `XREFFIL1` DD provides the alternate index path needed for the
`FD-XREF-ACCT-ID` READ in `1110-GET-XREF-DATA`. ● [app/jcl/INTCALC.jcl:31-32,
app/cbl/CBACT04C.cbl:38, 394-395]

## JCL: DISCGRP.jcl — disclosure-group VSAM load job

**Job:** `//DISCGRP JOB 'DEFINE DISCLOSURE GROUP FILE'` ●
[app/jcl/DISCGRP.jcl:1]

**Steps:**

1. **STEP05** — `IDCAMS DELETE` of `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` cluster
   (if it exists). Sets `MAXCC = 0` to tolerate non-existence. ●
   [app/jcl/DISCGRP.jcl:22-27]

2. **STEP10** — `IDCAMS DEFINE CLUSTER` for
   `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`:
   - `KEYS(16 0)` — 16-byte key starting at offset 0 (matches the composite
     key `DIS-ACCT-GROUP-ID` X(10) + `DIS-TRAN-TYPE-CD` X(02) +
     `DIS-TRAN-CAT-CD` 9(04) = 16 bytes). ●
     [app/jcl/DISCGRP.jcl:40, app/cpy/CVTRA02Y.cpy:6-8]
   - `RECORDSIZE(50 50)` — fixed 50-byte records. ●
     [app/jcl/DISCGRP.jcl:41, app/cpy/CVTRA02Y.cpy:2]
   - `INDEXED` — KSDS organization. ● [app/jcl/DISCGRP.jcl:44]
   - `SHAREOPTIONS(2 3)`. ● [app/jcl/DISCGRP.jcl:42]
   - `ERASE`. ● [app/jcl/DISCGRP.jcl:43]

3. **STEP15** — `IDCAMS REPRO` from `AWS.M2.CARDDEMO.DISCGRP.PS` (flat) into
   `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`. The flat source `DISCGRP` DD is
   `DSN=AWS.M2.CARDDEMO.DISCGRP.PS` with `DISP=SHR`. ●
   [app/jcl/DISCGRP.jcl:54-61]
