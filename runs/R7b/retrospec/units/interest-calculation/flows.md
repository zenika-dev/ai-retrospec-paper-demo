# Flows: interest-calculation

## Trigger

The interest calculation batch job is triggered by submitting JCL `INTCALC.jcl`, which executes program `CBACT04C` with `PARM='2022071800'`. ● [app/jcl/INTCALC.jcl:22]

## JCL steps

### INTCALC.jcl — single step

| Step | Program | DD name | Dataset | Mode | Anchor |
|---|---|---|---|---|---|
| STEP15 | CBACT04C | STEPLIB | AWS.M2.CARDDEMO.LOADLIB | SHR | [app/jcl/INTCALC.jcl:22-24] |
| | | TCATBALF | AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS | SHR | [app/jcl/INTCALC.jcl:27-28] |
| | | XREFFILE | AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS | SHR | [app/jcl/INTCALC.jcl:29-30] |
| | | XREFFIL1 | AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH | SHR | [app/jcl/INTCALC.jcl:31-32] |
| | | ACCTFILE | AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS | SHR | [app/jcl/INTCALC.jcl:33-34] |
| | | DISCGRP | AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS | SHR | [app/jcl/INTCALC.jcl:35-36] |
| | | TRANSACT | AWS.M2.CARDDEMO.SYSTRAN(+1) | NEW,CATLG,DELETE | [app/jcl/INTCALC.jcl:37-41] |

### DISCGRP.jcl — dataset setup (3 steps)

| Step | Program | Action | Anchor |
|---|---|---|---|
| STEP05 | IDCAMS | DELETE existing cluster | [app/jcl/DISCGRP.jcl:22-28] |
| STEP10 | IDCAMS | DEFINE cluster (KSDS, KEYS(16,0), RECSIZE(50,50)) | [app/jcl/DISCGRP.jcl:33-49] |
| STEP15 | IDCAMS | REPRO from flat file (AWS.M2.CARDDEMO.DISCGRP.PS) to VSAM | [app/jcl/DISCGRP.jcl:54-61] |

## Program flow: CBACT04C

### Open phase

```
0000-TCATBALF-OPEN   → OPEN INPUT  TCATBALF
0100-XREFFILE-OPEN   → OPEN INPUT  XREFFILE
0200-DISCGRP-OPEN    → OPEN INPUT  DISCGRP
0300-ACCTFILE-OPEN   → OPEN I-O     ACCTFILE
0400-TRANFILE-OPEN   → OPEN OUTPUT  TRANSACT
```

● [app/cbl/CBACT04C.cbl:182-186]

Each open checks file status; ABEND on failure via `9999-ABEND-PROGRAM` (CEE3ABD code 999). ● [app/cbl/CBACT04C.cbl:234-323]

### Main processing loop

```
PERFORM UNTIL END-OF-FILE = 'Y'
  ├─ IF END-OF-FILE = 'N'
  │   ├─ 1000-TCATBALF-GET-NEXT (READ next TCATBALF)
  │   ├─ IF not EOF:
  │   │   ├─ ADD 1 TO WS-RECORD-COUNT
  │   │   ├─ IF account changed (TRANCAT-ACCT-ID ≠ WS-LAST-ACCT-NUM):
  │   │   │   ├─ IF not first time: 1050-UPDATE-ACCOUNT (post prev account)
  │   │   │   ├─ ELSE: set WS-FIRST-TIME = 'N'
  │   │   │   ├─ Reset WS-TOTAL-INT = 0
  │   │   │   ├─ Save WS-LAST-ACCT-NUM = TRANCAT-ACCT-ID
  │   │   │   ├─ 1100-GET-ACCT-DATA (READ account by FD-ACCT-ID)
  │   │   │   ├─ 1110-GET-XREF-DATA (READ xref by FD-XREF-ACCT-ID)
  │   │   │   └─ (continue to rate lookup below)
  │   │   ├─ Build DISCGRP key: ACCT-GROUP-ID + TRANCAT-TYPE-CD + TRANCAT-CD
  │   │   ├─ 1200-GET-INTEREST-RATE
  │   │   │   ├─ READ DISCGRP-FILE (random, by composite key)
  │   │   │   ├─ IF status = 23 (not found):
  │   │   │   │   └─ 1200-A-GET-DEFAULT-INT-RATE (re-read with 'DEFAULT')
  │   │   │   └─ IF status ≠ 00/23: ABEND
  │   │   ├─ IF DIS-INT-RATE ≠ 0:
  │   │   │   ├─ 1300-COMPUTE-INTEREST
  │   │   │   │   ├─ COMPUTE WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200
  │   │   │   │   ├─ ADD WS-MONTHLY-INT TO WS-TOTAL-INT
  │   │   │   │   └─ 1300-B-WRITE-TX
  │   │   │   │       ├─ Increment WS-TRANID-SUFFIX
  │   │   │   │       ├─ Build TRAN-ID = PARM-DATE || WS-TRANID-SUFFIX
  │   │   │   │       ├─ Set tran fields (type=01, cat=05, source=System)
  │   │   │   │       ├─ Build TRAN-DESC = 'Int. for a/c ' || ACCT-ID
  │   │   │   │       ├─ Set TRAN-AMT = WS-MONTHLY-INT
  │   │   │   │       ├─ Set TRAN-CARD-NUM = XREF-CARD-NUM
  │   │   │   │       ├─ Z-GET-DB2-FORMAT-TIMESTAMP → TRAN-ORIG-TS, TRAN-PROC-TS
  │   │   │   │       └─ WRITE FD-TRANFILE-REC FROM TRAN-RECORD
  │   │   │   └─ 1400-COMPUTE-FEES (STUB — no-op)
  │   │   └─ (loop back)
  │   └─ ELSE (END-OF-FILE = 'Y'):
  │       └─ 1050-UPDATE-ACCOUNT (post final account)
  └─ (loop back / exit)
```

● [app/cbl/CBACT04C.cbl:188-222]

### Close phase

```
9000-TCATBALF-CLOSE   → CLOSE TCATBALF
9100-XREFFILE-CLOSE   → CLOSE XREFFILE
9200-DISCGRP-CLOSE    → CLOSE DISCGRP
9300-ACCTFILE-CLOSE   → CLOSE ACCTFILE
9400-TRANFILE-CLOSE   → CLOSE TRANSACT
```

● [app/cbl/CBACT04C.cbl:224-228]

GOBACK. ● [app/cbl/CBACT04C.cbl:232]

## File I/O sequence

### Open sequence

| Order | Paragraph | File | Operation | Mode | Anchor |
|---|---|---|---|---|---|
| 1 | `0000-TCATBALF-OPEN` | TCATBAL-FILE | OPEN | INPUT | [app/cbl/CBACT04C.cbl:236] |
| 2 | `0100-XREFFILE-OPEN` | XREF-FILE | OPEN | INPUT | [app/cbl/CBACT04C.cbl:254] |
| 3 | `0200-DISCGRP-OPEN` | DISCGRP-FILE | OPEN | INPUT | [app/cbl/CBACT04C.cbl:272] |
| 4 | `0300-ACCTFILE-OPEN` | ACCOUNT-FILE | OPEN | I-O | [app/cbl/CBACT04C.cbl:291] |
| 5 | `0400-TRANFILE-OPEN` | TRANSACT-FILE | OPEN | OUTPUT | [app/cbl/CBACT04C.cbl:309] |

### Read sequence (per TCATBALF record)

| Order | Paragraph | File | Operation | Access | Key | Anchor |
|---|---|---|---|---|---|---|
| 1 | `1000-TCATBALF-GET-NEXT` | TCATBAL-FILE | READ INTO | Sequential | (none) | [app/cbl/CBACT04C.cbl:326] |
| 2 | `1100-GET-ACCT-DATA` | ACCOUNT-FILE | READ INTO | Random | FD-ACCT-ID | [app/cbl/CBACT04C.cbl:373] |
| 3 | `1110-GET-XREF-DATA` | XREF-FILE | READ INTO | Random | FD-XREF-ACCT-ID (alt key) | [app/cbl/CBACT04C.cbl:394-395] |
| 4 | `1200-GET-INTEREST-RATE` | DISCGRP-FILE | READ INTO | Random | FD-DISCGRP-KEY | [app/cbl/CBACT04C.cbl:416] |
| 4a | `1200-A-GET-DEFAULT-INT-RATE` | DISCGRP-FILE | READ INTO | Random | (DEFAULT group key) | [app/cbl/CBACT04C.cbl:444] |

### Write sequence (per interest record)

| Order | Paragraph | File | Operation | Anchor |
|---|---|---|---|---|
| 1 | `1300-B-WRITE-TX` | TRANSACT-FILE | WRITE FROM | [app/cbl/CBACT04C.cbl:500] |

### Rewrite sequence (per account break)

| Order | Paragraph | File | Operation | Anchor |
|---|---|---|---|---|
| 1 | `1050-UPDATE-ACCOUNT` | ACCOUNT-FILE | REWRITE FROM | [app/cbl/CBACT04C.cbl:356] |

### Close sequence

| Order | Paragraph | File | Operation | Anchor |
|---|---|---|---|---|
| 1 | `9000-TCATBALF-CLOSE` | TCATBAL-FILE | CLOSE | [app/cbl/CBACT04C.cbl:524] |
| 2 | `9100-XREFFILE-CLOSE` | XREF-FILE | CLOSE | [app/cbl/CBACT04C.cbl:543] |
| 3 | `9200-DISCGRP-CLOSE` | DISCGRP-FILE | CLOSE | [app/cbl/CBACT04C.cbl:561] |
| 4 | `9300-ACCTFILE-CLOSE` | ACCOUNT-FILE | CLOSE | [app/cbl/CBACT04C.cbl:579] |
| 5 | `9400-TRANFILE-CLOSE` | TRANSACT-FILE | CLOSE | [app/cbl/CBACT04C.cbl:597] |

## Interest calculation algorithm

### Step-by-step

1. **Read TCATBALF record** — sequential read of transaction-category balance. ● [app/cbl/CBACT04C.cbl:326]
2. **Detect account break** — compare `TRANCAT-ACCT-ID` to `WS-LAST-ACCT-NUM`. If different, process the previous account (if not first). ● [app/cbl/CBACT04C.cbl:194]
3. **Fetch account master** — random READ of ACCOUNT-FILE by `FD-ACCT-ID` to get `ACCT-GROUP-ID` and account balance fields. ● [app/cbl/CBACT04C.cbl:203, 372-391]
4. **Fetch card cross-reference** — random READ of XREF-FILE by `FD-XREF-ACCT-ID` (alternate index) to get `XREF-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:205, 393-413]
5. **Build DISCGRP lookup key** — `FD-DIS-ACCT-GROUP-ID = ACCT-GROUP-ID`, `FD-DIS-TRAN-TYPE-CD = TRANCAT-TYPE-CD`, `FD-DIS-TRAN-CAT-CD = TRANCAT-CD`. ● [app/cbl/CBACT04C.cbl:210-212]
6. **Look up interest rate** — random READ of DISCGRP-FILE. If not found (status 23), retry with `FD-DIS-ACCT-GROUP-ID = 'DEFAULT'`. ● [app/cbl/CBACT04C.cbl:213, 416-439]
7. **Check rate is non-zero** — `IF DIS-INT-RATE NOT = 0`. Skip computation if rate is zero. ● [app/cbl/CBACT04C.cbl:214]
8. **Compute monthly interest**:
   ```
   WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200
   ```
   ● [app/cbl/CBACT04C.cbl:464-465]
9. **Accumulate** — `WS-TOTAL-INT = WS-TOTAL-INT + WS-MONTHLY-INT`. ● [app/cbl/CBACT04C.cbl:467]
10. **Generate transaction ID** — `TRAN-ID = PARM-DATE || WS-TRANID-SUFFIX` (suffix incremented per record). ● [app/cbl/CBACT04C.cbl:474-480]
11. **Populate transaction record** — type=01, cat=05, source=System, desc='Int. for a/c ' + ACCT-ID, amt=WS-MONTHLY-INT, card=XREF-CARD-NUM, timestamps=current. ● [app/cbl/CBACT04C.cbl:482-498]
12. **Write transaction record** — WRITE to TRANSACT-FILE. ● [app/cbl/CBACT04C.cbl:500]
13. **At account break: post to account** — `ACCT-CURR-BAL += WS-TOTAL-INT`, zero cycle credit/debit, REWRITE account record. ● [app/cbl/CBACT04C.cbl:352-356]

### Worked example

Given:
- `TRAN-CAT-BAL = 5000.00` (a $5000 balance in a transaction category)
- `DIS-INT-RATE = 18.00` (18.00% APR)

Computation:
```
WS-MONTHLY-INT = (5000.00 * 18.00) / 1200
               = 90000.00 / 1200
               = 75.00
```

The monthly interest of $75.00 is:
- Added to `WS-TOTAL-INT` (running total for this account). ● [app/cbl/CBACT04C.cbl:467]
- Written as a transaction record with `TRAN-AMT = 75.00`. ● [app/cbl/CBACT04C.cbl:490, 500]
- At the account break, `WS-TOTAL-INT` is added to `ACCT-CURR-BAL`. ● [app/cbl/CBACT04C.cbl:352]

◐ [app/cbl/CBACT04C.cbl:464-467] (formula confirmed; numeric example derived from it)

### Rate conversion explanation

`DIS-INT-RATE` is stored as `PIC S9(04)V99`, meaning 4 digits before the decimal point and 2 after (implied decimal). A stored value of `0150` represents 01.50 (1.50%). ● [app/cpy/CVTRA02Y.cpy:9]

The formula divides by `1200` (not `12`) because the rate is stored as a percentage (e.g. 18.00 for 18%), so `18.00 / 1200 = 0.015` is the monthly decimal rate, and `balance * 0.015` gives the monthly interest. ◐ [app/cbl/CBACT04C.cbl:465] (inferred from the divisor 1200 and the PIC clause)

## Persisted effects

| Effect | Target | Operation | Anchor |
|---|---|---|---|
| Interest transaction record written | TRANSACT-FILE (AWS.M2.CARDDEMO.SYSTRAN(+1)) | WRITE | [app/cbl/CBACT04C.cbl:500] |
| Account balance updated with accumulated interest | ACCOUNT-FILE (AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS) | REWRITE | [app/cbl/CBACT04C.cbl:356] |
| Account cycle credit zeroed | ACCOUNT-FILE | REWRITE (field ACCT-CURR-CYC-CREDIT) | [app/cbl/CBACT04C.cbl:353, 356] |
| Account cycle debit zeroed | ACCOUNT-FILE | REWRITE (field ACCT-CURR-CYC-DEBIT) | [app/cbl/CBACT04C.cbl:354, 356] |

## Mermaid flowchart: CBACT04C interest calculation

```mermaid
flowchart TD
    START([JCL INTCALC submits CBACT04C\nPARM=2022071800]) --> OPEN[Open 5 files:\nTCATBALF INPUT, XREF INPUT,\nDISCGRP INPUT, ACCT I-O,\nTRANSACT OUTPUT]
    OPEN --> READ_TCAT[Read next TCATBALF record\nsequential]
    READ_TCAT --> EOF{EOF?\nstatus = 10}
    EOF -- Yes --> FINAL_UPD[1050-UPDATE-ACCOUNT\npost WS-TOTAL-INT to\nfinal account]
    EOF -- No --> ACCT_BRK{Account changed?\nTRANCAT-ACCT-ID ≠ WS-LAST-ACCT-NUM}
    ACCT_BRK -- Yes --> FIRST{First time?\nWS-FIRST-TIME = Y}
    FIRST -- No --> UPD_ACCT[1050-UPDATE-ACCOUNT\nADD WS-TOTAL-INT to ACCT-CURR-BAL\nzero cycle credit/debit\nREWRITE account record]
    FIRST -- Yes --> SET_FIRST[Set WS-FIRST-TIME = N]
    UPD_ACCT --> RESET[Reset WS-TOTAL-INT = 0\nSave WS-LAST-ACCT-NUM]
    SET_FIRST --> RESET
    ACCT_BRK -- No --> RATE_LOOKUP
    RESET --> READ_ACCT[1100-GET-ACCT-DATA\nRead ACCOUNT-FILE by FD-ACCT-ID\n→ ACCT-GROUP-ID, ACCT-CURR-BAL]
    READ_ACCT --> READ_XREF[1110-GET-XREF-DATA\nRead XREF-FILE by FD-XREF-ACCT-ID\n→ XREF-CARD-NUM]
    READ_XREF --> RATE_LOOKUP[Build DISCGRP key:\nACCT-GROUP-ID + TRANCAT-TYPE-CD + TRANCAT-CD\n1200-GET-INTEREST-RATE]
    RATE_LOOKUP --> DISC_FOUND{DISCGRP read\nstatus = 00?}
    DISC_FOUND -- Yes --> RATE_CHK
    DISC_FOUND -- No → status=23 --> DEFAULT[Set FD-DIS-ACCT-GROUP-ID = DEFAULT\n1200-A-GET-DEFAULT-INT-RATE\nre-read DISCGRP]
    DEFAULT --> RATE_CHK{DIS-INT-RATE ≠ 0?}
    DISC_FOUND -- No → other --> ABEND[9999-ABEND-PROGRAM\nCEE3ABD code 999]
    RATE_CHK -- No --> READ_TCAT
    RATE_CHK -- Yes --> COMPUTE["1300-COMPUTE-INTEREST\nWS-MONTHLY-INT = TRAN-CAT-BAL × DIS-INT-RATE ÷ 1200\nADD to WS-TOTAL-INT"]
    COMPUTE --> WRITE_TX[1300-B-WRITE-TX\nBuild TRAN-ID = PARM-DATE + suffix\nSet type=01, cat=05, source=System\nTRAN-AMT = WS-MONTHLY-INT\nTRAN-CARD-NUM = XREF-CARD-NUM\nTimestamps = CURRENT-DATE\nWRITE to TRANSACT-FILE]
    WRITE_TX --> FEES[1400-COMPUTE-FEES\nSTUB — no operation]
    FEES --> READ_TCAT
    FINAL_UPD --> CLOSE[Close 5 files]
    CLOSE --> END([GOBACK])
    ABEND --> ABEND_END([Program abnormally terminated])
```

● [app/cbl/CBACT04C.cbl:180-232, 462-515, 350-370]

## Calls in and out

### Incoming calls (triggers)

| Caller | Mechanism | Anchor |
|---|---|---|
| JCL INTCALC STEP15 | `EXEC PGM=CBACT04C,PARM='2022071800'` | [app/jcl/INTCALC.jcl:22] |

### Outgoing calls (external)

| Callee | Mechanism | Purpose | Anchor |
|---|---|---|---|
| `CEE3ABD` | `CALL 'CEE3ABD' USING ABCODE, TIMING` | Abnormal termination (code 999) | [app/cbl/CBACT04C.cbl:632] |
| `FUNCTION CURRENT-DATE` | COBOL intrinsic | Get current date/time for timestamps | [app/cbl/CBACT04C.cbl:614] |
