# interest-calculation — flows

Single-packet unit: full end-to-end flows below (no fragment merge needed).

## Flow 1 — batch interest accrual (critical path)

- **Trigger:** ● operator/job scheduler runs JCL `INTCALC` (`JOB 'INTEREST CALCULATOR'`), step `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:1-2] [app/jcl/INTCALC.jcl:22].
- **Steps:**
  1. ● Program prints `START OF EXECUTION OF PROGRAM CBACT04C` and opens `TCATBALF`, `XREFFILE`, `DISCGRP` (INPUT), `ACCTFILE` (I-O), `TRANSACT` (OUTPUT); any open failure abends the step with code 999 [app/cbl/CBACT04C.cbl:181-186] [app/cbl/CBACT04C.cbl:234-323] [app/cbl/CBACT04C.cbl:628-632].
  2. ● Loop `PERFORM UNTIL END-OF-FILE = 'Y'`: sequential read of `TCATBALF` (`READ TCATBAL-FILE INTO TRAN-CAT-BAL-RECORD`); `10`/EOF ends the loop; other failures abend [app/cbl/CBACT04C.cbl:188-222] [app/cbl/CBACT04C.cbl:325-348].
  3. ● On each row: count++ and the balance record is echoed to SYSOUT [app/cbl/CBACT04C.cbl:192-193].
  4. ● Control break on `TRANCAT-ACCT-ID` change: post the *previous* account (`1050-UPDATE-ACCOUNT`), reset `WS-TOTAL-INT` to 0, then read that account's master record (`1100-GET-ACCT-DATA`, random by account id) and its card xref (`1110-GET-XREF-DATA`, random by the alternate key `FD-XREF-ACCT-ID`); an account or xref miss abends the run [app/cbl/CBACT04C.cbl:194-205] [app/cbl/CBACT04C.cbl:350-391] [app/cbl/CBACT04C.cbl:393-413].
  5. ● Build the disclosure-group key (`ACCT-GROUP-ID` ++ `TRANCAT-TYPE-CD` ++ `TRANCAT-CD`) and `1200-GET-INTEREST-RATE`: random read of `DISCGRP`; on key-miss (status 23) retry once with group id `'DEFAULT'` and the same type/category; a `DEFAULT` miss abends [app/cbl/CBACT04C.cbl:210-213] [app/cbl/CBACT04C.cbl:415-440] [app/cbl/CBACT04C.cbl:443-460].
  6. ● If `DIS-INT-RATE` ≠ 0: compute `WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200`, add it to `WS-TOTAL-INT`, and `1300-B-WRITE-TX` writes one interest transaction (id = `PARM-DATE` ++ 6-digit counter, type `'01'`, category `'05'`, source `'System'`, description `'Int. for a/c <id>'`, amount = monthly interest, card number from xref, both timestamps = current time) to `TRANSACT`; then `1400-COMPUTE-FEES` (stub) [app/cbl/CBACT04C.cbl:214-217] [app/cbl/CBACT04C.cbl:462-515] [app/cbl/CBACT04C.cbl:518-520].
  7. ● Posting (`1050-UPDATE-ACCOUNT`, run at each account switch): `ACCT-CURR-BAL += WS-TOTAL-INT`, `ACCT-CURR-CYC-CREDIT = 0`, `ACCT-CURR-CYC-DEBIT = 0`, `REWRITE FD-ACCTFILE-REC FROM ACCOUNT-RECORD`; failure abends [app/cbl/CBACT04C.cbl:350-370].
  8. ● EOF: the loop exits; all five files are closed (close failure abends); `END OF EXECUTION` displayed; `GOBACK` [app/cbl/CBACT04C.cbl:224-232] [app/cbl/CBACT04C.cbl:522-611].
  - ▲ anomaly-candidate (D6 loop-tail + D1 dead path): the final account never reaches step 7 — the intended EOF flush `PERFORM 1050-UPDATE-ACCOUNT` sits in an `ELSE` branch that is unreachable under pre-test `PERFORM UNTIL` [app/cbl/CBACT04C.cbl:219-221] (see analysis.md step 11).
- **Persisted effects:**
  - ● Account master `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`: records rewritten — balance increased by the account's total accrued interest, cycle debit/credit zeroed [app/cbl/CBACT04C.cbl:352-356].
  - ● New generation `AWS.M2.CARDDEMO.SYSTRAN(+1)`: one 350-byte interest transaction per rate-bearing balance row [app/jcl/INTCALC.jcl:37-41], [app/cbl/CBACT04C.cbl:500].
  - ● No writes to `TCATBALF`, `XREFFILE`, `DISCGRP` (input only) [app/cbl/CBACT04C.cbl:236] [app/cbl/CBACT04C.cbl:254] [app/cbl/CBACT04C.cbl:272].
  - ● SYSOUT log: start/end banners, every balance record echoed, error/status displays [app/cbl/CBACT04C.cbl:181] [app/cbl/CBACT04C.cbl:193] [app/cbl/CBACT04C.cbl:230], [app/jcl/INTCALC.jcl:26].
- **Exit:** ● normal `GOBACK`, or abend via `CEE3ABD` code 999 on any file error, unknown account/xref, or a `DEFAULT`-group rate miss [app/cbl/CBACT04C.cbl:232] [app/cbl/CBACT04C.cbl:628-632].

### Mermaid — interest accrual algorithm (CBACT04C)

```mermaid
flowchart TD
    T["Trigger: job INTCALC<br/>PGM=CBACT04C, PARM='2022071800'"] --> OP["Open TCATBALF, XREFFILE, DISCGRP (in),<br/>ACCTFILE (I-O), TRANSACT (out)"]
    OP --> RD{"READ next TCATBALF row<br/>(acct, type, cat, balance)"}
    RD -- "status 10 = EOF" --> CL["Close 5 files; GOBACK<br/>(note: last account's flush never runs<br/>— dead ELSE at CBACT04C.cbl:219-221)"]
    RD -- "other error" --> AB["DISPLAY + IO status + ABEND CEE3ABD 999"]
    RD -- "row ok" --> BR{"New TRANCAT-ACCT-ID<br/>≠ WS-LAST-ACCT-NUM?"}
    BR -- "yes, not first account" --> UP["1050: REWRITE previous account:<br/>ACCT-CURR-BAL += WS-TOTAL-INT;<br/>cycle credit = 0, cycle debit = 0"]
    UP --> AC
    BR -- "yes, first account" --> AC["Reset WS-TOTAL-INT = 0<br/>READ ACCTFILE by acct id (fatal on miss)<br/>READ XREFFILE by alt key acct id (fatal on miss)"]
    BR -- "no" --> KY
    AC --> KY["Build DISCGRP key:<br/>ACCT-GROUP-ID ++ type ++ category"]
    KY --> RR{"1200: READ DISCGRP<br/>random by 16-byte key"}
    RR -- "status 23 (miss)" --> DF{"1200-A: READ again with<br/>group = 'DEFAULT', same type/cat"}
    DF -- "miss" --> AB
    DF -- "hit" --> ZR
    RR -- "hit" --> ZR{"DIS-INT-RATE = 0?"}
    ZR -- "yes (e.g. ZEROAPR)" --> RD
    ZR -- "no" --> CI["1300: WS-MONTHLY-INT =<br/>(TRAN-CAT-BAL × DIS-INT-RATE) / 1200<br/>(no ROUNDED → truncate to cents)<br/>WS-TOTAL-INT += WS-MONTHLY-INT"]
    CI --> WT["1300-B: WRITE transaction to SYSTRAN(+1):<br/>TRAN-ID = PARM-DATE ++ 6-digit counter,<br/>type '01', cat '05', source 'System',<br/>desc 'Int. for a/c <id>', amt = interest,<br/>card num from xref, TS both = now"]
    WT --> FE["1400: COMPUTE-FEES<br/>(stub: 'To be implemented')"]
    FE --> RD
```

## Flow 2 — disclosure-group file provisioning

- **Trigger:** ● operator runs JCL `DISCGRP` (`JOB 'DEFINE DISCLOSURE GROUP FILE'`) [app/jcl/DISCGRP.jcl:1].
- **Steps:** ● `STEP05` (IDCAMS) `DELETE AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS CLUSTER` with `SET MAXCC = 0` (idempotent re-create) [app/jcl/DISCGRP.jcl:22-27]; `STEP10` (IDCAMS) `DEFINE CLUSTER` `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` — `CYLINDERS(1 5)`, `VOLUMES(AWSHJ1)`, `KEYS(16 0)`, `RECORDSIZE(50 50)`, `SHAREOPTIONS(2 3)`, `ERASE`, `INDEXED`, with `DATA`/`INDEX` components [app/jcl/DISCGRP.jcl:33-49]; `STEP15` (IDCAMS) `REPRO INFILE(DISCGRP) OUTFILE(DISCVSAM)` copies flat-file `AWS.M2.CARDDEMO.DISCGRP.PS` into the cluster [app/jcl/DISCGRP.jcl:54-61].
- **Persisted effect:** ● the KSDS is rebuilt and populated with the 51 seed rows (see data-dictionary.md §6); consumed afterwards by `CBACT04C`'s `DISCGRP` DD [app/jcl/INTCALC.jcl:35-36].

## Flow 3 — calls and interfaces (summary)

- **In:** ● only the z/OS job `INTCALC` → `CBACT04C` with `PARM` (10 chars) [app/jcl/INTCALC.jcl:22], [app/cbl/CBACT04C.cbl:175-180]. No other caller in this packet.
- **Out:** ● `CALL 'CEE3ABD' USING ABCODE, TIMING` (abnormal end, code 999) [app/cbl/CBACT04C.cbl:628-632]; `WRITE` to `TRANSACT` [app/cbl/CBACT04C.cbl:500]; `REWRITE` to `ACCOUNT-FILE` [app/cbl/CBACT04C.cbl:356]; `DISPLAY` to SYSOUT [app/cbl/CBACT04C.cbl:181-193] [app/cbl/CBACT04C.cbl:230].
- **Cross-unit consumers implied (not read here):** ◐ the `SYSTRAN(+1)` generation is presumably consumed by the transaction-posting side of the system (outside this packet — no reader is in the packet's files); ◐ `TCATBALF` is produced by an upstream balance-maintenance process (outside this packet).
- **XREF alternate path:** ● the program reads `XREF-FILE` by alternate key `FD-XREF-ACCT-ID` (`READ ... KEY IS FD-XREF-ACCT-ID`) [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:393-398]; the JCL supplies the AIX path DD `XREFFIL1` ◐ [app/jcl/INTCALC.jcl:31-32].
