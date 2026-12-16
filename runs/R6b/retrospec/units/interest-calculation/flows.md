# interest-calculation — flows (packet interest-calculation.p1)

## Trigger

Batch job submission of `INTCALC` on MVS; `STEP15 EXEC PGM=CBACT04C,
PARM='2022071800'`, loads `CBACT04C` from `AWS.M2.CARDDEMO.LOADLIB` [app/jcl/INTCALC.jcl:22-24]. All input
DDs are `DISP=SHR` VSAM KSDS; the output `TRANSACT` is a new sequential data
set `AWS.M2.CARDDEMO.SYSTRAN(+1)` (relatives), so each run appends a new
generation [app/jcl/INTCALC.jcl:27-41].

## Flow — trigger → steps → persisted effect

1. Startup: open TCATBALF (INPUT, sequential), XREFFILE (INPUT, random),
   DISCGRP (INPUT, random), ACCTFILE (I-O, random), TRANSACT (OUTPUT,
   sequential); any failure abends via `CEE3ABD` [app/cbl/CBACT04C.cbl:182-186,
   234-323, 628-632].
2. Sequential sweep of TCATBALF [app/cbl/CBACT04C.cbl:326]: for each (account,
   type, category) balance line, detect account change
   [app/cbl/CBACT04C.cbl:194].
3. On each new account (except the first): flush the previous account —
   `WS-TOTAL-INT` posted to `ACCT-CURR-BAL`, cycle counters zeroed, record
   REWRITE — then load that account's master record and card-xref record, and
   reset `WS-TOTAL-INT` [app/cbl/CBACT04C.cbl:195-206, 350-398]. Note: the
   master-record fetch `READ ACCOUNT-FILE INTO ACCOUNT-RECORD` carries **no**
   `KEY IS` phrase (only `INVALID KEY`/`END-READ`) — the key is implicit via
   `MOVE TRANCAT-ACCT-ID TO FD-ACCT-ID` and `ACCESS MODE IS RANDOM` / `RECORD
   KEY IS FD-ACCT-ID` [app/cbl/CBACT04C.cbl:202, 373-376, 41-45]; contrast
   `READ XREF-FILE ... KEY IS FD-XREF-ACCT-ID`, which spells the key
   explicitly [app/cbl/CBACT04C.cbl:394-395] ●.
4. Per line: lookup `DIS-GROUP-RECORD` by (account group from the account
   record, line's type, line's category); on record-missing (`23`) retry once
   with `DEFAULT` group; a rate of 0 skips both computations
   [app/cbl/CBACT04C.cbl:210-217, 415-460]. Note: the missing-record branch is
   reached through the syntactically irregular test `IF DISCGRP-STATUS = '00'
   OR '23'` — a bare quoted literal as an `OR` disjunct is not standard valid
   COBOL [app/cbl/CBACT04C.cbl:422]; dual-status intent is confirmed by the
   following `IF DISCGRP-STATUS = '23'` fallback [app/cbl/CBACT04C.cbl:436-438]
   ●. Also: the `DIS-INT-RATE` seed rows carry `{` at byte 22 (inside the
   rate field), so the numeric gate/computation value is unproven for the real
   loaded data [app/data/ASCII/discgrp.txt:1-51; app/cbl/CBACT04C.cbl:214] ○.
5. `WS-MONTHLY-INT = TRAN-CAT-BAL * DIS-INT-RATE / 1200`; accumulate into
   `WS-TOTAL-INT`; write a transaction record
   [app/cbl/CBACT04C.cbl:462-514]. `1400-COMPUTE-FEES` is a no-op stub
   [app/cbl/CBACT04C.cbl:518-520].
6. At end of input: final account flush [app/cbl/CBACT04C.cbl:219-221].
7. Close all five files in order [app/cbl/CBACT04C.cbl:224-228].

### Persisted effects (verified)

- **ACCOUNT master (`AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`)**: one `REWRITE` per
  account present in the input, `ACCT-CURR-BAL += WS-TOTAL-INT` (0 when every
  line's rate was 0), `ACCT-CURR-CYC-CREDIT = 0`, `ACCT-CURR-CYC-DEBIT = 0`
  [app/cbl/CBACT04C.cbl:350-356; app/jcl/INTCALC.jcl:33-34]. **Sign note:**
  `WS-TOTAL-INT` is `S9(09)V99` and accumulates signed `WS-MONTHLY-INT` values
  [app/cbl/CBACT04C.cbl:169, 467]; `TRAN-CAT-BAL` is likewise signed
  [app/cpy/CVTRA01Y.cpy:9]. When `TRAN-CAT-BAL < 0` (e.g. an overdrawn line)
  and `DIS-INT-RATE > 0`, `WS-MONTHLY-INT < 0`, so `ACCT-CURR-BAL` is
  **decremented**, not incremented, by the posting — accumulation is not
  guaranteed non-negative [app/cbl/CBACT04C.cbl:352, 464-467] ●. The source
  contains no sign guard, absolute-value, or debit/credit flag test on this
  path (verified absence) ●.
- **SYSTRAN generation (+1) (`AWS.M2.CARDDEMO.SYSTRAN(+1)`)**: one record per
  (account, line) with non-zero rate, `TRAN-TYPE-CD '01'`, `TRAN-CAT-CD '05'`,
  `TRAN-SOURCE 'System'`, `TRAN-AMT = WS-MONTHLY-INT` (**signed** — negative
  when the balance is negative, no debit/credit indicator field is set,
  [app/cbl/CBACT04C.cbl:482-483, 490]), `TRAN-CARD-NUM` from the xref record,
  timestamps from `CURRENT-DATE` [app/cbl/CBACT04C.cbl:473-500;
  app/jcl/INTCALC.jcl:37-41].
- **Inputs unchanged** (all opened INPUT/SHR): TCATBALF, CARDXREF, DISCGRP
  [app/cbl/CBACT04C.cbl:236, 254, 272, 309].

### Error/abort effects

Every I-O failure (open, read, write, rewrite, close) outside the two
explicitly tolerated `23` paths DISPLAYs, then `9999-ABEND-PROGRAM` →
`CALL 'CEE3ABD'` [app/cbl/CBACT04C.cbl:628-632]; in the ABEND path the
transaction file has already been opened OUTPUT with new relatives, so an
abort can leave a partial generation on disk (inferred from
[app/jcl/INTCALC.jcl:37]) ◐. No rollback of the account REWRITEs is
performed anywhere in the program (verified absence) ●
[app/cbl/CBACT04C.cbl:350-370, 628-632].

## Critical path — CBACT04C interest accrual (flowchart, algorithm level)

```mermaid
flowchart TD
    A[Open 5 files; abend on failure] --> B{Next TCATBALF record?}
    B -- status 10 --> H[End: flush last account, close files]
    B -- status 00 --> C{TRANCAT-ACCT-ID != WS-LAST-ACCT-NUM?}
    B -- other status --> X[ABEND CEE3ABD 999]
    C -- yes, not first --> D[Flush prev acct: ACCT-CURR-BAL += WS-TOTAL-INT,<br/>CYC-CREDIT=0, CYC-DEBIT=0; REWRITE]
    C -- yes, first --> D2[Load acct master + xref; WS-TOTAL-INT = 0]
    D --> D2
    C -- no --> E
    D2 --> E[Build DISCGRP key: ACCT-GROUP-ID, TRANCAT-CD, TRANCAT-TYPE-CD]
    E --> F{READ DISCGRP}
    F -- status 00 --> I
    F -- status 23 --> G{RETRY with group 'DEFAULT'}
    G -- 00 --> I
    G -- other --> X
    F -- other --> X
    I{DIS-INT-RATE != 0?}
    I -- no --> B
    I -- yes --> J["WS-MONTHLY-INT = TRAN-CAT-BAL * DIS-INT-RATE / 1200<br/>WS-TOTAL-INT += WS-MONTHLY-INT<br/>WRITE SYSTRAN tx ('01'/'05'/'System')"]
    J --> B
    H --> Z[GOBACK]
```

Anchors: loop [app/cbl/CBACT04C.cbl:188-222], flush
[app/cbl/CBACT04C.cbl:350-356], lookup + fallback
[app/cbl/CBACT04C.cbl:210-213, 415-460], gate
[app/cbl/CBACT04C.cbl:214], formula [app/cbl/CBACT04C.cbl:464-467], write
[app/cbl/CBACT04C.cbl:476-500].

## Discgrp file build flow (support)

IDCAMS: `DELETE` the old KSDS cluster (`MAXCC = 0` so the delete may not
exist) → `DEFINE CLUSTER` KSDS `KEYS(16 0) RECORDSIZE(50 50)` on `AWSHJ1` →
`REPRO` from PS `AWS.M2.CARDDEMO.DISCGRP.PS` [app/jcl/DISCGRP.jcl:22-27,
33-49, 54-61].
