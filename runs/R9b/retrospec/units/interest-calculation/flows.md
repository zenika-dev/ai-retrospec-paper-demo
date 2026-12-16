# interest-calculation — flows

Single-packet unit: full end-to-end flows (trigger → steps → persisted effect).

## Flow A — disclosure-group rate table provisioning (app/jcl/DISCGRP.jcl)

- Trigger: batch job `//DISCGRP JOB 'DEFINE DISCLOSURE GROUP FILE'` ● [app/jcl/DISCGRP.jcl:1].
- Steps:
  1. STEP05 (IDCAMS): `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER`, then `SET MAXCC = 0` so a missing cluster does not fail the job ● [app/jcl/DISCGRP.jcl:22-28].
  2. STEP10 (IDCAMS): `DEFINE CLUSTER ... KEYS(16 0) RECORDSIZE(50 50) ... INDEXED` with separate DATA/INDEX components ● [app/jcl/DISCGRP.jcl:33-49].
  3. STEP15 (IDCAMS): `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` copies flat file `AWS.M2.CARDDEMO.DISCGRP.PS` into the new KSDS ● [app/jcl/DISCGRP.jcl:54-62].
- Persisted effect: `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` exists and holds the disclosure-group rate rows (workspace seed `app/data/ASCII/discgrp.txt` matches the layout and is presumably the PS content ◐ [app/cpy/CVTRA02Y.cpy:5-10, app/data/ASCII/discgrp.txt:1-51]).
- No calls to application programs; IDCAMS utility only ● [app/jcl/DISCGRP.jcl:22,33,54].

## Flow B — monthly interest accrual run (app/jcl/INTCALC.jcl → CBACT04C)

- Trigger: batch job `//INTCALC JOB 'INTEREST CALCULATOR'`, `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:1, 22].
- Steps:
  1. Open `TCATBALF` (input), `XREFFILE` (input), `DISCGRP` (input), `ACCTFILE` (I-O), `TRANSACT` (output, new GDG generation `AWS.M2.CARDDEMO.SYSTRAN(+1)`) ● [app/cbl/CBACT04C.cbl:182-186, 224-323; app/jcl/INTCALC.jcl:27-41].
  2. Sequential scan of the transaction-category balance file ● [app/cbl/CBACT04C.cbl:188-190, 325-348]; every record is echoed to SYSOUT ● [app/cbl/CBACT04C.cbl:193].
  3. On account change: post the PREVIOUS account's accumulated interest — `ACCT-CURR-BAL += WS-TOTAL-INT`, cycle credit/debit = 0, `REWRITE` the account record — then reset the accumulator, read the account record and the xref row (card number) for the new account ● [app/cbl/CBACT04C.cbl:194-205, 350-413].
  4. Per category row: build the disclosure-group key from the account's `ACCT-GROUP-ID` + the row's type/category, look up the annual rate; on miss, retry with group 'DEFAULT' (same type/category) ● [app/cbl/CBACT04C.cbl:210-213, 415-460].
  5. If the rate is nonzero: `WS-MONTHLY-INT = (TRAN-CAT-BAL × DIS-INT-RATE) / 1200`, accumulate into `WS-TOTAL-INT`, and WRITE one system transaction to `SYSTRAN(+1)` (id = PARM-DATE + 6-digit counter, type '01', cat '05', source 'System', description 'Int. for a/c <acct>', amount = monthly interest, card number from xref, both timestamps = current run time) ● [app/cbl/CBACT04C.cbl:214-217, 462-515]. Fees: stub, nothing happens ● [app/cbl/CBACT04C.cbl:518-520].
  6. At EOF the loop exits; the branch meant to post the FINAL account's interest is unreachable under default PERFORM UNTIL (test-before) semantics — the last account's balance is not updated and its cycle counters are not reset ◐ [app/cbl/CBACT04C.cbl:188-222].
  7. Close all five files; any error abends ● [app/cbl/CBACT04C.cbl:224-228, 522-611].
- Persisted effects:
  - New generation of `AWS.M2.CARDDEMO.SYSTRAN` containing one type-'01'/cat-'05' transaction per rate-bearing (account, category) row ● [app/cbl/CBACT04C.cbl:500; app/jcl/INTCALC.jcl:37-41].
  - `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` records rewritten for all accounts except (per the dead-branch analysis) the last one: balance increased by total interest, current-cycle credit/debit zeroed ● [app/cbl/CBACT04C.cbl:350-370] ◐ for the last-account caveat.
  - SYSOUT job log with start/end markers and full record echoes ● [app/cbl/CBACT04C.cbl:181, 193, 230; app/jcl/INTCALC.jcl:26].
- Error exits: any file open/read/write/rewrite/close failure (except the tolerated DISCGRP '23' first miss) ends in `CALL 'CEE3ABD'` abend 999 — the sole external call; no rollback of already-written transactions or rewrites ◐ [app/cbl/CBACT04C.cbl:628-632, 635-648].
- Inputs are opened DISP=SHR (read-only sharing) ● [app/jcl/INTCALC.jcl:27-36].

## Critical path — interest accrual per balance row (algorithm level)

```mermaid
flowchart TD
    START(["Job INTCALC<br/>PARM='2022071800'"]) --> OPEN["Open TCATBALF, XREF,<br/>DISCGRP, ACCTFILE (I-O),<br/>SYSTRAN(+1) (output)"]
    OPEN --> READ{"READ next TCATBALF row<br/>(account, type, category, balance)"}
    READ -- "status 10 → EOF" --> CLOSE["Close all files → GOBACK<br/>(final account NOT posted ◐)"]
    READ -- ok --> ECHO["count++, echo record to SYSOUT"]
    ECHO --> BREAK{"account id ≠<br/>WS-LAST-ACCT-NUM?"}
    BREAK -- yes --> POST["post PREVIOUS account:<br/>ACCT-CURR-BAL += WS-TOTAL-INT,<br/>cycle credit/debit = 0, REWRITE<br/>then: WS-TOTAL-INT = 0,<br/>read ACCOUNT by acct-id,<br/>read XREF by acct-id (card num)"]
    BREAK -- no --> KEY
    POST --> KEY["DISCGRP key =<br/>ACCT-GROUP-ID + type + category"]
    KEY --> RATE{"DISCGRP row found?"}
    RATE -- "status 23 (miss)" --> DEF["group := 'DEFAULT'<br/>(same type + category), re-read"]
    DEF -- "miss again" --> ABEND(["ABEND CEE3ABD 999"])
    DEF -- "found → use DEFAULT rate" --> ZERO
    RATE -- found --> ZERO{"DIS-INT-RATE ≠ 0?"}
    ZERO -- "0 (ZEROAPR etc.)" --> READ
    ZERO -- nonzero --> INT["WS-MONTHLY-INT =<br/>(TRAN-CAT-BAL × DIS-INT-RATE)<br/>/ 1200   (no ROUNDED → truncate)<br/>WS-TOTAL-INT += WS-MONTHLY-INT"]
    INT --> TX["WRITE transaction to SYSTRAN(+1):<br/>id = PARM-DATE + counter,<br/>type 01, cat 05, 'System',<br/>'Int. for a/c ' + acct,<br/>amt = WS-MONTHLY-INT,<br/>card from XREF,<br/>orig/proc ts = run time"]
    TX --> FEES["1400-COMPUTE-FEES:<br/>empty stub"]
    FEES --> READ
```

## Flow observations (in/out)

- Calls out: `CEE3ABD` (Language Environment abend, code 999) only ● [app/cbl/CBACT04C.cbl:632]. No DB2, CICS, MQ or subprogram calls in this program — the "DB2" names are pure formatting ● [app/cbl/CBACT04C.cbl:150, 613-626] ◐.
- Calls in: none from other programs; the only entry is the JCL EXEC ● [app/jcl/INTCALC.jcl:22].
- The SYSTRAN output (generation +1) is this unit's product for downstream transaction processing; its consumers are outside this unit ○.
- TCATBALF is consumed, not produced here; its producer (balance roll-up) is outside this unit ○ [app/cbl/CBACT04C.cbl:28-32].
