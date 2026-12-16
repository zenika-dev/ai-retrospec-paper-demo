# Unit `interest-calculation` — Flows

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

---

## 1. Triggers

| Trigger | Mechanism | Anchor |
|---|---|---|
| Interest accrual run | JCL job `INTCALC`, one step `//STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` | `●` [app/jcl/INTCALC.jcl:22] |
| Rate table (re)load | JCL job `DISCGRP`, three IDCAMS steps `STEP05` / `STEP10` / `STEP15` | `●` [app/jcl/DISCGRP.jcl:22], [app/jcl/DISCGRP.jcl:33], [app/jcl/DISCGRP.jcl:54] |

- `○` Neither job carries a scheduler definition, calendar or predecessor
  dependency in these files, so *when* the interest run fires (month-end? which
  day?) and *how* `PARM-DATE` is derived is not determinable
  [app/jcl/INTCALC.jcl:22].
- `◐` `DISCGRP` must run before `INTCALC` can find any rate, since `INTCALC`
  only reads the KSDS that `DISCGRP` creates and loads
  [app/jcl/DISCGRP.jcl:36-61], [app/jcl/INTCALC.jcl:35-36].

## 2. Flow A — rate table load (`DISCGRP` job)

`●` End to end [app/jcl/DISCGRP.jcl:22-61]:

1. `STEP05`: `IDCAMS DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER`, then
   `SET MAXCC = 0` so a failed delete does not stop the job
   [app/jcl/DISCGRP.jcl:22-28].
2. `STEP10`: `IDCAMS DEFINE CLUSTER` with `KEYS(16 0)`, `RECORDSIZE(50 50)`,
   `INDEXED`, `SHAREOPTIONS(2 3)`, `ERASE`, `CYLINDERS(1 5)` on volume `AWSHJ1`
   [app/jcl/DISCGRP.jcl:33-49].
3. `STEP15`: `IDCAMS REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` copies the flat
   sequential file `AWS.M2.CARDDEMO.DISCGRP.PS` into the new KSDS
   [app/jcl/DISCGRP.jcl:54-61].

**Persisted effect**: `●` the disclosure-group KSDS is *replaced*, not merged —
every previous rate row disappears [app/jcl/DISCGRP.jcl:25-26],
[app/jcl/DISCGRP.jcl:61]. The seeded content is visible at
[app/data/ASCII/discgrp.txt:1-51].

## 3. Flow B — interest accrual (`INTCALC` job / `CBACT04C`)

### 3.1 Program-level sequence

`●` [app/cbl/CBACT04C.cbl:180-232]:

1. `DISPLAY 'START OF EXECUTION OF PROGRAM CBACT04C'`
   [app/cbl/CBACT04C.cbl:181].
2. Open, in order: `TCATBAL-FILE` INPUT, `XREF-FILE` INPUT, `DISCGRP-FILE`
   INPUT, `ACCOUNT-FILE` **I-O**, `TRANSACT-FILE` **OUTPUT**
   [app/cbl/CBACT04C.cbl:182-186]. Any non-`'00'` status aborts the run
   [app/cbl/CBACT04C.cbl:234-323].
3. The control-break loop (section 3.2) [app/cbl/CBACT04C.cbl:188-222].
4. Close all five files [app/cbl/CBACT04C.cbl:224-228], `DISPLAY 'END OF
   EXECUTION…'` [app/cbl/CBACT04C.cbl:230], `GOBACK`
   [app/cbl/CBACT04C.cbl:232].

### 3.2 The main processing loop

`●` [app/cbl/CBACT04C.cbl:188-222]:

1. Read the next `TRAN-CAT-BAL-RECORD` sequentially; status `'10'` sets
   `END-OF-FILE = 'Y'` [app/cbl/CBACT04C.cbl:190],
   [app/cbl/CBACT04C.cbl:326-340].
2. Count and DISPLAY the record [app/cbl/CBACT04C.cbl:192-193].
3. If `TRANCAT-ACCT-ID` changed: flush the previous account
   (`1050-UPDATE-ACCOUNT`, skipped on the very first record), zero
   `WS-TOTAL-INT`, then load the new account
   (`1100-GET-ACCT-DATA`) and its card (`1110-GET-XREF-DATA`)
   [app/cbl/CBACT04C.cbl:194-206].
4. Build the rate key from `ACCT-GROUP-ID` + `TRANCAT-CD` + `TRANCAT-TYPE-CD`
   and look it up (`1200-GET-INTEREST-RATE`) [app/cbl/CBACT04C.cbl:210-213].
5. If the rate is non-zero: `1300-COMPUTE-INTEREST` (which itself writes the
   transaction via `1300-B-WRITE-TX`) then the no-op `1400-COMPUTE-FEES`
   [app/cbl/CBACT04C.cbl:214-217], [app/cbl/CBACT04C.cbl:468],
   [app/cbl/CBACT04C.cbl:518-520].
6. `●` The final account is **never flushed**, because the
   `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch is unreachable
   [app/cbl/CBACT04C.cbl:188-221] (see `analysis.md` section 7.1).

### 3.3 Calls out

| Target | Kind | Anchor |
|---|---|---|
| `CEE3ABD` | LE service, abnormal end with `ABCODE = 999` | `●` [app/cbl/CBACT04C.cbl:632] |
| `FUNCTION CURRENT-DATE` | intrinsic function | `●` [app/cbl/CBACT04C.cbl:614] |

- `●` There are **no** `CALL`s to other application programs, no CICS commands,
  no SQL and no MQ verbs in this program — the only external call is the abend
  service [app/cbl/CBACT04C.cbl:628-632].

### 3.4 Persisted effects

| Effect | Where | Anchor |
|---|---|---|
| `ACCT-CURR-BAL` increased by the account's total interest | `ACCTFILE` KSDS, `REWRITE` | `●` [app/cbl/CBACT04C.cbl:352], [app/cbl/CBACT04C.cbl:356] |
| `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` reset to 0 | same `REWRITE` | `●` [app/cbl/CBACT04C.cbl:353-356] |
| One interest transaction per (account, type, category) with a non-zero rate | `TRANSACT` sequential GDG `SYSTRAN(+1)` | `●` [app/cbl/CBACT04C.cbl:500], [app/jcl/INTCALC.jcl:37-41] |
| One SYSOUT line per input balance record | `SYSOUT` | `●` [app/cbl/CBACT04C.cbl:193], [app/jcl/INTCALC.jcl:26] |

- `●` Nothing is written to `TCATBALF`, `XREFFILE` or `DISCGRP` — all three are
  opened INPUT [app/cbl/CBACT04C.cbl:236], [app/cbl/CBACT04C.cbl:254],
  [app/cbl/CBACT04C.cbl:272].

## 4. End-to-end path of ONE account through interest accrual

`●` Worked trace for an account whose `ACCT-GROUP-ID` is `A000000000`
[app/data/ASCII/discgrp.txt:1-4] and which has two category-balance rows,
`(01, 0001)` with balance `1000.00` and `(01, 0002)` with balance `100.00`:

1. `TCATBALF` yields row `(acct, '01', 0001)`. `TRANCAT-ACCT-ID` differs from
   `WS-LAST-ACCT-NUM`, so the previous account is flushed, `WS-TOTAL-INT` is
   zeroed [app/cbl/CBACT04C.cbl:194-200].
2. `1100-GET-ACCT-DATA` reads `ACCOUNT-RECORD` by `FD-ACCT-ID`; this supplies
   `ACCT-GROUP-ID = 'A000000000'` and the current `ACCT-CURR-BAL`
   [app/cbl/CBACT04C.cbl:202-203], [app/cpy/CVACT01Y.cpy:7],
   [app/cpy/CVACT01Y.cpy:16].
3. `1110-GET-XREF-DATA` reads `CARD-XREF-RECORD` by the alternate key to obtain
   `XREF-CARD-NUM` [app/cbl/CBACT04C.cbl:204-205],
   [app/cbl/CBACT04C.cbl:394-395].
4. Rate key `'A000000000' + '01' + 0001` hits
   [app/data/ASCII/discgrp.txt:1] and yields `DIS-INT-RATE = 0015.00`
   [app/cbl/CBACT04C.cbl:210-213].
5. Rate is non-zero, so
   `WS-MONTHLY-INT = (1000.00 * 15.00) / 1200 = 12.50`;
   `WS-TOTAL-INT = 12.50` [app/cbl/CBACT04C.cbl:464-467].
6. `1300-B-WRITE-TX` writes transaction #1: `TRAN-AMT = 12.50`,
   `TRAN-TYPE-CD='01'`, `TRAN-CAT-CD='05'`, `TRAN-SOURCE='System'`,
   `TRAN-DESC='Int. for a/c ' + ACCT-ID`, card number from the xref, both
   timestamps set to now [app/cbl/CBACT04C.cbl:473-500].
7. Next row `(acct, '01', 0002)`: same account, so no break; rate key resolves
   to `0025.00` [app/data/ASCII/discgrp.txt:2];
   `WS-MONTHLY-INT = (100.00 * 25.00) / 1200 = 2.08333…` **truncated to 2.08**;
   `WS-TOTAL-INT = 14.58` [app/cbl/CBACT04C.cbl:464-467]. Transaction #2 is
   written with `TRAN-AMT = 2.08` [app/cbl/CBACT04C.cbl:490].
8. The next row belongs to a **different account**, so `1050-UPDATE-ACCOUNT`
   fires: `ACCT-CURR-BAL := ACCT-CURR-BAL + 14.58`, both cycle totals are
   zeroed, and the 300-byte account record is `REWRITE`n
   [app/cbl/CBACT04C.cbl:196], [app/cbl/CBACT04C.cbl:352-356].
9. `●` If instead this had been the **last** account in the file, step 8 would
   never happen: the two transactions would exist in `SYSTRAN` but
   `ACCT-CURR-BAL` would be unchanged [app/cbl/CBACT04C.cbl:188-221].

## 5. Rate-lookup sub-flow (with fallback)

`●` [app/cbl/CBACT04C.cbl:415-460]:

1. Random `READ DISCGRP-FILE` on `ACCT-GROUP-ID + TRANCAT-TYPE-CD + TRANCAT-CD`
   [app/cbl/CBACT04C.cbl:416].
2. Status `'00'` -> `DIS-INT-RATE` is in hand; done
   [app/cbl/CBACT04C.cbl:422-423].
3. Status `'23'` -> DISPLAY two messages, replace the group id with `'DEFAULT'`
   (padded to `'DEFAULT   '`), re-READ [app/cbl/CBACT04C.cbl:417-419],
   [app/cbl/CBACT04C.cbl:436-438].
4. Second read status `'00'` -> use that rate
   [app/cbl/CBACT04C.cbl:446-447]; `◐` anything else (including `'23'`) is
   *expected* to fall through to `APPL-RESULT = 12`, then
   `DISPLAY 'ERROR READING DEFAULT DISCLOSURE GROUP'` + abend
   [app/cbl/CBACT04C.cbl:448-458].
   `●` **Caveat — the retry's `READ` is unguarded.** Unlike the primary read
   [app/cbl/CBACT04C.cbl:416-420], the retry carries **no `INVALID KEY` phrase
   and no `END-READ`** [app/cbl/CBACT04C.cbl:444], and the program declares no
   `USE` declarative [app/cbl/CBACT04C.cbl:1-652]. Whether control actually
   reaches the status test at [app/cbl/CBACT04C.cbl:446] after an unhandled
   invalid-key condition is implementation-defined, so step 4's abend route is
   inferred rather than proven (`analysis.md` section 4.1 item 7).
5. Any other status on the first read -> abend [app/cbl/CBACT04C.cbl:424-434].

## 6. Mermaid — algorithm-level flowchart of the critical path

`●` Derived from [app/cbl/CBACT04C.cbl:188-222],
[app/cbl/CBACT04C.cbl:415-460], [app/cbl/CBACT04C.cbl:462-470],
[app/cbl/CBACT04C.cbl:350-370].

```mermaid
flowchart TD
    START([INTCALC STEP15 : CBACT04C PARM=date]) --> OPEN[Open TCATBALF/XREFFILE/DISCGRP input,<br/>ACCTFILE I-O, TRANSACT output]
    OPEN --> READ[/READ TCATBAL-FILE sequentially/]
    READ --> EOF{status = '10' ?}
    EOF -- yes --> CLOSE[Close all files<br/>NOTE: last account NOT flushed]
    EOF -- no --> BRK{TRANCAT-ACCT-ID<br/>NOT= WS-LAST-ACCT-NUM ?}
    BRK -- no --> KEY
    BRK -- yes --> FIRST{WS-FIRST-TIME = 'Y' ?}
    FIRST -- yes --> RESET[WS-FIRST-TIME := 'N']
    FIRST -- no --> FLUSH[["1050-UPDATE-ACCOUNT<br/>ACCT-CURR-BAL += WS-TOTAL-INT<br/>CYC-CREDIT := 0 ; CYC-DEBIT := 0<br/>REWRITE account record"]]
    RESET --> ZERO
    FLUSH --> ZERO[WS-TOTAL-INT := 0]
    ZERO --> GETACC[/READ ACCOUNT-FILE by acct id<br/>=> ACCT-GROUP-ID, ACCT-CURR-BAL/]
    GETACC --> GETX[/READ XREF-FILE by alt key acct id<br/>=> XREF-CARD-NUM/]
    GETX --> KEY[key := ACCT-GROUP-ID + TRANCAT-TYPE-CD + TRANCAT-CD]
    KEY --> RATE[/READ DISCGRP-FILE random/]
    RATE --> ST{DISCGRP-STATUS}
    ST -- "'00'" --> CHK
    ST -- "'23'" --> DEF[group id := 'DEFAULT'<br/>re-READ DISCGRP-FILE]
    ST -- other --> ABEND[[9999-ABEND-PROGRAM<br/>CALL CEE3ABD ABCODE=999]]
    DEF --> DST{status = '00' ?}
    DST -- no --> ABEND
    DST -- yes --> CHK{DIS-INT-RATE NOT= 0 ?}
    CHK -- no --> READ
    CHK -- yes --> CALC["WS-MONTHLY-INT =<br/>(TRAN-CAT-BAL * DIS-INT-RATE) / 1200<br/>no ROUNDED : truncated to V99"]
    CALC --> ACC[WS-TOTAL-INT += WS-MONTHLY-INT]
    ACC --> TX[["1300-B-WRITE-TX<br/>TRAN-ID = PARM-DATE + suffix<br/>type '01' cat '05' source 'System'<br/>TRAN-AMT = WS-MONTHLY-INT<br/>WRITE to SYSTRAN(+1)"]]
    TX --> FEES[1400-COMPUTE-FEES : empty stub]
    FEES --> READ
    CLOSE --> DONE([GOBACK])
```

## 7. Flow-level observations

- `●` The unit has **no inbound calls**: `CBACT04C` is only ever entered from
  JCL, `PROCEDURE DIVISION USING EXTERNAL-PARMS`
  [app/cbl/CBACT04C.cbl:180], [app/jcl/INTCALC.jcl:22].
- `●` The unit has **no outbound application calls** — it communicates entirely
  through files [app/cbl/CBACT04C.cbl:28-56].
- `●` `units.json` records no `depends_on` for this unit, and the source
  confirms it: no `CALL` to another program appears anywhere in
  [app/cbl/CBACT04C.cbl:180-648] except `CEE3ABD`
  [app/cbl/CBACT04C.cbl:632].
- `○` The consumer of the `SYSTRAN(+1)` generation is not visible from this
  packet; whether it re-posts the amounts to `ACCT-CURR-BAL` (double counting)
  or merely archives them is unknown [app/cbl/CBACT04C.cbl:500],
  [app/jcl/INTCALC.jcl:37-41].
- `○` The producer of `TCATBALF` is not visible from this packet, so the
  accounting period represented by `TRAN-CAT-BAL` is unknown
  [app/jcl/INTCALC.jcl:27-28], [app/cpy/CVTRA01Y.cpy:9].
