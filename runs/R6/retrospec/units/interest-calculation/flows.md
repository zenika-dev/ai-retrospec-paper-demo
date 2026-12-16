# Flows — interest-calculation

Single-packet unit: full flows (trigger → steps → persisted effect) plus
algorithm-level Mermaid.

## Trigger

Batch JCL `INTCALC` submits `PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22].
The step defines **nine** DD statements [app/jcl/INTCALC.jcl:22-41]: the **five
ASSIGNed data sets** that back the program's `SELECT` names
— `TCATBALF` [app/jcl/INTCALC.jcl:27-28], `XREFFILE` [app/jcl/INTCALC.jcl:29-30],
`ACCTFILE` [app/jcl/INTCALC.jcl:33-34], `DISCGRP` [app/jcl/INTCALC.jcl:35-36],
`TRANSACT` [app/jcl/INTCALC.jcl:37-41] — **plus** the VSAM alternate-index path
data set `XREFFIL1` (`…CARDXREF.VSAM.AIX.PATH`) that pairs with the `XREFFILE`
KSDS [app/jcl/INTCALC.jcl:31-32], and the three **environment** DDs `STEPLIB`
[app/jcl/INTCALC.jcl:23-24], `SYSPRINT` [app/jcl/INTCALC.jcl:25], `SYSOUT`
[app/jcl/INTCALC.jcl:26] — the latter three are run-environment, not program
files. Only the first five appear in the data-dictionary table. ●
The run date in `PARM` is used verbatim to build the settlement
`TRAN-ID` in the program [app/cbl/CBACT04C.cbl:476-480][app/jcl/INTCALC.jcl:22].
Discipline note: the program has **no** scheduling, MQ, or monitor trigger —
it is a plain batch step (`EXEC PGM=`) [app/jcl/INTCALC.jcl:22] ●

## Flow — monthly interest accrual per (account, transaction-category)

1. **Open all five files**; any open ≠ `00` abends (`CEE3ABD`)
   [app/cbl/CBACT04C.cbl:182-186, 234-323].
2. **Sequential scan of TCATBAL** (sorted by `TRANCAT-ACCT-ID`) via
   `READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`
   [app/cbl/CBACT04C.cbl:325-326, 188-222]. On **every** accepted row, before
   the account-boundary logic: `ADD 1 TO WS-RECORD-COUNT`
   [app/cbl/CBACT04C.cbl:192] and `DISPLAY TRAN-CAT-BAL-RECORD`
   [app/cbl/CBACT04C.cbl:193] — a full-record (balance-bearing) dump to `SYSOUT`
   per input row, an operational side-effect worth recording. ●
3. On first category of an account (or after flushing a change
   [app/cbl/CBACT04C.cbl:194-220]):
   - `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` on key `FD-ACCT-ID`
     [app/cbl/CBACT04C.cbl:372-376] (fetches also `ACCT-GROUP-ID` for the
      rate lookup [app/cbl/CBACT04C.cbl:210]).
   - `READ XREF-FILE INTO CARD-XREF-RECORD KEY IS FD-XREF-ACCT-ID`
     [app/cbl/CBACT04C.cbl:393-398] (fetch `XREF-CARD-NUM`, used in the
     transaction record [app/cbl/CBACT04C.cbl:495]).
   - `WS-TOTAL-INT = 0` for the new account [app/cbl/CBACT04C.cbl:200].
4. **Per-category rate lookup** [app/cbl/CBACT04C.cbl:210-213, 415-439]:
   - `READ DISCGRP-FILE INTO DIS-GROUP-RECORD` on the composite
     `(ACCT-GROUP-ID, TRANCAT-TYPE-CD, TRANCAT-CD)`.
   - `INVALID KEY` → `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` → re-read
     [app/cbl/CBACT04C.cbl:417-420, 436-439].
   - Rate = `DIS-INT-RATE`; zero means skip (no transaction for that category)
     [app/cbl/CBACT04C.cbl:214].
5. **Per-category compute + write** (only when rate ≠ 0):
   `WS-MONTHLY-INT = (TRAN-CAT-BAL × DIS-INT-RATE) / 1200`;
   `WS-TOTAL-INT += WS-MONTHLY-INT`;
   `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` with the fixed metadata
   [app/cbl/CBACT04C.cbl:464-490] (see data-dictionary for the transaction
   fields).
6. **Per-account write-back** (on the next account boundary and at EOF):
   `ACCT-CURR-BAL += WS-TOTAL-INT`; `ACCT-CURR-CYC-CREDIT = 0`;
   `ACCT-CURR-CYC-DEBIT = 0`;
   `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`
   [app/cbl/CBACT04C.cbl:195-196, 219-220, 350-370].
7. Close all five files [app/cbl/CBACT04C.cbl:224-228].

## Persisted effects

| Target | Effect | Where |
|---|---|---|
| `AWS.M2.CARDDEMO.SYSTRAN(+1)` | **New** sequential output dataset, one 350-byte record per non-zero-rate category of every input account | written [app/cbl/CBACT04C.cbl:500]; DD [app/jcl/INTCALC.jcl:37-41] |
| `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | Account master **rewritten** per account with `ACCT-CURR-BAL += WS-TOTAL-INT`, `ACCT-CURR-CYC-CREDIT=0`, `ACCT-CURR-CYC-DEBIT=0` | rewritten [app/cbl/CBACT04C.cbl:356]; DD [app/jcl/INTCALC.jcl:33-34] |
| `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | Unchanged (INPUT) | [app/jcl/INTCALC.jcl:27-28] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | Unchanged (INPUT) | [app/jcl/INTCALC.jcl:29-30] |
| `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | Unchanged (INPUT) | [app/jcl/INTCALC.jcl:35-36] |
| `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (rebuilt by separate job) | (Re)defined: IDCAMS `DELETE` + `DEFINE CLUSTER ... KEYS(16 0), RECORDSIZE(50 50), ERASE` + `REPRO` from `AWS.M2.CARDDEMO.DISCGRP.PS` | [app/jcl/DISCGRP.jcl:22-62] |

## Failure / rejection flows

- **Open-time** (any file): `APPL-RESULT` ← 12, `DISPLAY` of the file status
  via `9910-DISPLAY-IO-STATUS`, `9999-ABEND-PROGRAM` (ABCODE 999, `CEE3ABD`)
  [app/cbl/CBACT04C.cbl:234-323, 628-632, 635-648].
- **Read-time** non-EOF on TCATBAL: abend
  [app/cbl/CBACT04C.cbl:339-346].
- **Account not found**: status `≠ 00` (status `23` maps to 12 via the
  `ELSE` branch [app/cbl/CBACT04C.cbl:378-390]) → abend.
- **XREF not found** for the account: same shape → abend
  [app/cbl/CBACT04C.cbl:400-412].
- **Disclosure-group status gate** reads `IF DISCGRP-STATUS = '00' OR '23'`
  [app/cbl/CBACT04C.cbl:422] — a malformed predicate; it does not test the
  status against `'23'`, only `'00'`. The `'23'` (not-found) case is instead
  handled by a later, correct `IF DISCGRP-STATUS = '23'` fallback
  [app/cbl/CBACT04C.cbl:436-438]. Whether the abend branch at
  [app/cbl/CBACT04C.cbl:428-435] is reachable is uncertain (the bare `'23'`
  operand may make the condition always true) ◐.
- **Default-group missing** (`'DEFAULT'` key not present either): abend
  [app/cbl/CBACT04C.cbl:444-459].
- **WRITE/REWRITE fail**: abend [app/cbl/CBACT04C.cbl:357-369, 501-514].
- **Close fail**: abend on any of the five files
  [app/cbl/CBACT04C.cbl:522-611].
- **Empty-input case (unhandled):** if the first `READ` on TCATBAL returns
  EOF (`APPL-EOF`) [app/cbl/CBACT04C.cbl:330-340], the loop's `ELSE` runs
  `1050-UPDATE-ACCOUNT` unconditionally [app/cbl/CBACT04C.cbl:219-220], which
  `REWRITE`s `ACCOUNT-RECORD` [app/cbl/CBACT04C.cbl:356] that was never READ
  [app/cbl/CBACT04C.cbl:203, 232]. There is no guard that a row was read. ●
  Whether an empty TCATBAL input was intended to be possible is unverified. ○

## Mermaid — algorithm (single critical path)

```mermaid
flowchart TD
    START([INTCALC job: PARM DATE]) --> OPEN[Open TCATBAL, XREF, DISCGRP, ACCTFILE, TRANSACT]
    OPEN --> LOOP{END-OF-FILE='Y'?}
    LOOP -- N --> READ[READ TCATBAL --> TRAN-CAT-BAL-RECORD]
    READ --> NEWACT{TRANCAT-ACCT-ID != WS-LAST-ACCT-NUM?}
    NEWACT -- Y AND NOT FIRST --> FLUSH[1050: ACCT-CURR-BAL += WS-TOTAL-INT<br/>ACCT-CURR-CYC-CREDIT=0, ACCT-CURR-CYC-DEBIT=0<br/>REWRITE FD-ACCTFILE-REC]
    NEWACT -- Y AND FIRST --> RESET[WS-FIRST-TIME='N']
    FLUSH --> ZERO[WS-TOTAL-INT = 0]
    RESET --> ZERO
    ZERO --> ACCT[1100: READ ACCOUNT-FILE --> get ACCT-GROUP-ID]
    ACCT --> XREF[1110: READ XREF-FILE by FD-XREF-ACCT-ID --> XREF-CARD-NUM]
    NEWACT -- N --> KEY
    XREF --> KEY[build DISCGRP key = ACCT-GROUP-ID . TRANCAT-TYPE-CD . TRANCAT-CD]
    KEY --> RATE[1200: READ DISCGRP-FILE INTO DIS-GROUP-RECORD]
    RATE --> HIT{STATUS = '00'?}
    HIT -- No and STATUS='23' --> DEF[MOVE 'DEFAULT' to key, re-READ]
    DEF --> DHIT{STATUS='00'?}
    DHIT -- No --> ABEND
    DHIT -- Yes --> SKIP{DIS-INT-RATE = 0?}
    HIT -- Yes --> SKIP
    SKIP -- Yes --> NEXT
    SKIP -- No --> CALC["WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200<br/>WS-TOTAL-INT += WS-MONTHLY-INT"]
    CALC --> TXN[1300-B: WRITE TRAN-RECORD to TRANSACT-FILE<br/>'01'/'05'/'System', card no, DB2 ts, AMT=WS-MONTHLY-INT]
    TXN --> FEES[1400-COMPUTE-FEES: stub, EXIT]
    FEES --> NEXT[loop]
    NEXT --> LOOP
    LOOP -- Y --> LAST[1050: final account REWRITE]
    LAST --> CLOSE[Close all 5 files]
    CLOSE --> END([GOBACK])
    ABEND([9999: CEE3ABD ABCODE=999])
```
