# flows.md — interest-calculation

Single-packet unit: full end-to-end flows with Mermaid flowchart.

## Flow 1: INTCALC batch job — monthly interest accrual

### Trigger

JCL job `INTCALC` submitted with `PARM='2022071800'` (10-char date parameter).
● [app/jcl/INTCALC.jcl:1, 22]

### Steps

1. **Open all files** — TCATBAL (INPUT, sequential), XREF (INPUT, random),
   DISCGRP (INPUT, random), ACCOUNT (I-O, random), TRANSACT (OUTPUT,
   sequential). Any open failure abends. ● [app/cbl/CBACT04C.cbl:182-186]

   *Load library:* `STEPLIB DD DSN=AWS.M2.CARDDEMO.LOADLIB,DISP=SHR` provides
   the executable `CBACT04C` to the step. ● [app/jcl/INTCALC.jcl:23-24]

2. **Sequential read of TCATBAL** — reads each per-category balance record
   in key order. ● [app/cbl/CBACT04C.cbl:188-190, 325-326]

3. **Account-break detection** — when `TRANCAT-ACCT-ID` changes:
   - Flush accumulated `WS-TOTAL-INT` to the previous account via
     `1050-UPDATE-ACCOUNT` (REWRITE). ● [app/cbl/CBACT04C.cbl:194-196,
     350-356]
   - Reset `WS-TOTAL-INT` to 0. ● [app/cbl/CBACT04C.cbl:200]
   - Read account master by `FD-ACCT-ID` (`1100-GET-ACCT-DATA`). ●
     [app/cbl/CBACT04C.cbl:202-203, 372-373]
   - Read xref by alternate key `FD-XREF-ACCT-ID` to get `XREF-CARD-NUM`
     (`1110-GET-XREF-DATA`). ● [app/cbl/CBACT04C.cbl:204-205, 394-395]

4. **Disclosure-group rate lookup** — builds DISCGRP key from
   `ACCT-GROUP-ID` + `TRANCAT-TYPE-CD` + `TRANCAT-CD`, reads DISCGRP randomly.
   If key not found (`'23'`), retries with group id `'DEFAULT'`. ●
   [app/cbl/CBACT04C.cbl:210-213, 415-439]

5. **Interest computation** — if `DIS-INT-RATE NOT = 0`:
   - `WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200`. ●
     [app/cbl/CBACT04C.cbl:464-465]
   - `WS-TOTAL-INT += WS-MONTHLY-INT`. ● [app/cbl/CBACT04C.cbl:467]
   - Write settlement transaction to TRANSACT-FILE. ●
     [app/cbl/CBACT04C.cbl:468, 500]
   - (Fee computation stub called but does nothing.) ●
     [app/cbl/CBACT04C.cbl:518-520]

6. **No final flush at EOF.** The `PERFORM UNTIL END-OF-FILE = 'Y'` loop
   [app/cbl/CBACT04C.cbl:188] is test-before: when `1000-TCATBALF-GET-NEXT`
   sets EOF, the loop exits at the next iteration's guard check without
   entering the body. The `PERFORM 1050-UPDATE-ACCOUNT` in the `ELSE` branch
   at [app/cbl/CBACT04C.cbl:219-220] is **dead code** — it is inside the loop
   and unreachable as a final flush. After `END-PERFORM`
   [app/cbl/CBACT04C.cbl:222], only CLOSE statements execute
   [app/cbl/CBACT04C.cbl:224-228]. The last account's accumulated
   `WS-TOTAL-INT` is never posted. ● [app/cbl/CBACT04C.cbl:188, 219-220,
   222-228]

7. **Close all files.** ● [app/cbl/CBACT04C.cbl:224-228]

8. **I/O error display (`9910-DISPLAY-IO-STATUS`)** — on any non-zero file
   status (other than `'10'` EOF and `'23'` fallback), `9910-DISPLAY-IO-STATUS`
   decodes the 2-byte `IO-STATUS` into a 4-character display string: if
   non-numeric or class-9, it binary-converts `IO-STAT2` via
   `TWO-BYTES-BINARY`; otherwise it zero-pads and overlays the 2-digit status.
   Both branches `DISPLAY 'FILE STATUS IS: NNNN' IO-STATUS-04` to SYSOUT, then
   `9999-ABEND-PROGRAM` calls `CEE3ABD`. ●
   [app/cbl/CBACT04C.cbl:635-648, 628-632]

### Persisted effects

- **ACCOUNT-FILE** (`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`) — REWRITTEN per
  account: `ACCT-CURR-BAL` increased by total interest; `ACCT-CURR-CYC-CREDIT`
  and `ACCT-CURR-CYC-DEBIT` zeroed. ● [app/cbl/CBACT04C.cbl:352-356]
- **TRANSACT-FILE** (`AWS.M2.CARDDEMO.SYSTRAN(+1)`) — one settlement
  transaction record written per category with non-zero interest rate. ●
  [app/cbl/CBACT04C.cbl:500, app/jcl/INTCALC.jcl:41]

## Flow 2: DISCGRP — disclosure-group VSAM load

### Trigger

JCL job `DISCGRP` submitted to define and load the disclosure-group VSAM. ●
[app/jcl/DISCGRP.jcl:1]

### Steps

1. **STEP05** — IDCAMS DELETE existing cluster
   `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` (tolerated if not found). ●
   [app/jcl/DISCGRP.jcl:22-27]

2. **STEP10** — IDCAMS DEFINE CLUSTER with `KEYS(16 0)`,
   `RECORDSIZE(50 50)`, `INDEXED`. ● [app/jcl/DISCGRP.jcl:33-49]

3. **STEP15** — IDCAMS REPRO from flat file
   `AWS.M2.CARDDEMO.DISCGRP.PS` into the VSAM cluster. ●
   [app/jcl/DISCGRP.jcl:54-61]

### Persisted effects

- `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` — VSAM KSDS loaded with 51 rate-table
  rows from the flat seed file. ● [app/jcl/DISCGRP.jcl:61,
  app/data/ASCII/discgrp.txt:1-51]

## Mermaid flowchart — CBACT04C interest calculation (algorithm level)

```mermaid
flowchart TD
    START([JCL INTCALC: PARM=2022071800]) --> OPEN[Open TCATBAL INPUT, XREF INPUT,\nDISCGRP INPUT, ACCOUNT I-O, TRANSACT OUTPUT]
    OPEN --> READ[Read next TCATBAL record\nsequential, key order]

    READ --> EOF{EOF?\nstatus 10}
    EOF -- yes --> CLOSE[Close all files]
    EOF -- no --> BREAK{TRANCAT-ACCT-ID\nchanged?}

    BREAK -- yes, not first --> UPDATE[1050-UPDATE-ACCOUNT:\nADD WS-TOTAL-INT to ACCT-CURR-BAL,\nzero ACCT-CURR-CYC-CREDIT/DEBIT,\nREWRITE account record]
    BREAK -- yes, first --> FLAGONLY[MOVE 'N' TO WS-FIRST-TIME\n— skips 1050-UPDATE-ACCOUNT]
    UPDATE --> RESET
    FLAGONLY --> RESET

    RESET[Reset WS-TOTAL-INT = 0,\nsave account id]
    RESET --> ACCTREAD[1100-GET-ACCT-DATA:\nRead ACCOUNT by FD-ACCT-ID]
    ACCTREAD --> XREFREAD[1110-GET-XREF-DATA:\nRead XREF by alt key FD-XREF-ACCT-ID\n→ get XREF-CARD-NUM]
    XREFREAD --> BUILDKEY

    BREAK -- no --> BUILDKEY[Build DISCGRP key:\nACCT-GROUP-ID + TRANCAT-TYPE-CD + TRANCAT-CD]

    BUILDKEY --> DISCREAD[1200-GET-INTEREST-RATE:\nRead DISCGRP randomly]
    DISCREAD --> FOUND{Status 00?}
    FOUND -- no, status 23 --> DEFAULT[Set FD-DIS-ACCT-GROUP-ID = 'DEFAULT'\n1200-A-GET-DEFAULT-INT-RATE:\nRead DISCGRP again]
    FOUND -- no, other --> ABEND[9999-ABEND-PROGRAM:\nCALL CEE3ABD ABCODE=999]
    DEFAULT --> RATECHECK
    FOUND -- yes --> RATECHECK

    RATECHECK{DIS-INT-RATE\nNOT = 0?}
    RATECHECK -- no --> READ
    RATECHECK -- yes --> COMPUTE["1300-COMPUTE-INTEREST:\nWS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200\nWS-TOTAL-INT += WS-MONTHLY-INT"]

    COMPUTE --> WRITETX[1300-B-WRITE-TX:\nTRAN-ID = PARM-DATE || suffix,\nTRAN-TYPE-CD=01, TRAN-CAT-CD=05,\nTRAN-SOURCE=System, TRAN-AMT=WS-MONTHLY-INT,\nTRAN-CARD-NUM=XREF-CARD-NUM,\nTRAN-ORIG/PROC-TS = CURRENT-DATE,\nWRITE to TRANSACT-FILE]
    WRITETX --> FEES[1400-COMPUTE-FEES:\nstub — no-op]
    FEES --> READ

    CLOSE --> END([GOBACK])
```

## Calls in and out

### Calls OUT (from CBACT04C)

| Target | Via | Context | Anchor |
|---|---|---|---|
| `CEE3ABD` | `CALL 'CEE3ABD' USING ABCODE, TIMING` | Abend on any I/O failure | [app/cbl/CBACT04C.cbl:632] |
| `FUNCTION CURRENT-DATE` | COBOL intrinsic | Build DB2-format timestamp | [app/cbl/CBACT04C.cbl:614] |

### Calls IN (to CBACT04C)

| Caller | Via | Context | Anchor |
|---|---|---|---|
| JCL `INTCALC` | `EXEC PGM=CBACT04C,PARM='2022071800'` | Batch job submission | [app/jcl/INTCALC.jcl:22] |

### File I/O summary

| File | DD | Open mode | Access | Operations | DSN |
|---|---|---|---|---|---|
| TCATBAL-FILE | TCATBALF | INPUT | Sequential | READ (key order) | AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS |
| XREF-FILE | XREFFILE | INPUT | Random (alt key) | READ KEY IS FD-XREF-ACCT-ID | AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS |
| DISCGRP-FILE | DISCGRP | INPUT | Random | READ (key) + READ (DEFAULT fallback) | AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS |
| ACCOUNT-FILE | ACCTFILE | I-O | Random | READ INTO, REWRITE FROM | AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS |
| TRANSACT-FILE | TRANSACT | OUTPUT | Sequential | WRITE FROM | AWS.M2.CARDDEMO.SYSTRAN(+1) |

● [app/cbl/CBACT04C.cbl:28-56, app/jcl/INTCALC.jcl:27-41]
