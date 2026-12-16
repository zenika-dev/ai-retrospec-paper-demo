# transaction-posting — flows

Single-packet unit: full end-to-end flows below (no fragment merge needed).

## Flow 1 — daily transaction posting (critical path, CBTRN02C via POSTTRAN)

- **Trigger:** ● operator/job scheduler runs JCL `POSTTRAN` (`JOB 'POSTTRAN'`), step `STEP15 EXEC PGM=CBTRN02C` [app/jcl/POSTTRAN.jcl:1-2] [app/jcl/POSTTRAN.jcl:23].
- **Steps:**
  1. ● Program prints `START OF EXECUTION OF PROGRAM CBTRN02C`; opens `DALYTRAN` (INPUT), `TRANFILE` (OUTPUT), `XREFFILE` (INPUT), `DALYREJS` (OUTPUT), `ACCTFILE` (I-O), `TCATBALF` (I-O); any open failure displays the status and abends with `CEE3ABD` code 999 [app/cbl/CBTRN02C.cbl:194-200] [app/cbl/CBTRN02C.cbl:236-343] [app/cbl/CBTRN02C.cbl:707-711].
  2. ● Loop `PERFORM UNTIL END-OF-FILE = 'Y'`: sequential read of the daily file (`READ DALYTRAN-FILE INTO DALYTRAN-RECORD`); status `'10'` ends the loop; any other failure abends [app/cbl/CBTRN02C.cbl:202-205] [app/cbl/CBTRN02C.cbl:345-369].
  3. ● Per record: count++ (`WS-TRANSACTION-COUNT`), reset the validation reason, run `1500-VALIDATE-TRAN`: xref lookup by card number (miss → reason 100), account lookup by `XREF-ACCT-ID` (miss → reason 101), overlimit test `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` (fail → reason 102), expiry test `ACCT-EXPIRAION-DATE >= DALYTRAN-ORIG-TS (1:10)` (fail → reason 103) [app/cbl/CBTRN02C.cbl:206-210] [app/cbl/CBTRN02C.cbl:370-422].
  4. ● Valid (reason 0) → `2000-POST-TRANSACTION`: copy the 350-byte `DALYTRAN-RECORD` to `TRAN-RECORD`, stamp `TRAN-PROC-TS` from the current time (`YYYY-MM-DD-HH.MIN.SS.hh0000`) [app/cbl/CBTRN02C.cbl:425-438]; then, in this order:
     a. ● `2700-UPDATE-TCATBAL`: read the category-balance row by key (account id, type code, category code); hit → `TRAN-CAT-BAL += DALYTRAN-AMT` and `REWRITE`; miss (status 23) → display `.. Creating.` and `WRITE` a new initialized row with the amount; any other TCATBAL status abends [app/cbl/CBTRN02C.cbl:467-542].
     b. ● `2800-UPDATE-ACCOUNT-REC`: `ACCT-CURR-BAL += DALYTRAN-AMT`; `ACCT-CURR-CYC-CREDIT += DALYTRAN-AMT` if the amount is `>= 0`, else `ACCT-CURR-CYC-DEBIT += DALYTRAN-AMT`; `REWRITE FD-ACCTFILE-REC` — an `INVALID KEY` here only sets reason 109, which is never consumed (▲ D7, silent) [app/cbl/CBTRN02C.cbl:545-560].
     c. ● `2900-WRITE-TRANSACTION-FILE`: `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` into the transaction master; non-`'00'` status displays and abends (▲ D2: balances for this and all earlier records are already committed) [app/cbl/CBTRN02C.cbl:562-578] [app/cbl/CBTRN02C.cbl:440-442].
  5. ● Invalid (reason ≠ 0) → `ADD 1 TO WS-REJECT-COUNT`; `2500-WRITE-REJECT-REC`: original 350-byte record + 80-byte trailer (reason `9(04)` + description `X(76)`) written to `DALYREJS(+1)`; write failure abends [app/cbl/CBTRN02C.cbl:211-216] [app/cbl/CBTRN02C.cbl:446-465].
  6. ● EOF: close the six files (close failure abends), display `TRANSACTIONS PROCESSED/REJECTED` counts, `MOVE 4 TO RETURN-CODE` if `WS-REJECT-COUNT > 0`, `GOBACK` [app/cbl/CBTRN02C.cbl:221-234].
- **Persisted effects:**
  - ● Transaction master `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`: one new 350-byte record per valid transaction, key `TRAN-ID`, `TRAN-PROC-TS` stamped [app/cbl/CBTRN02C.cbl:564] [app/jcl/POSTTRAN.jcl:28-29].
  - ● Category balance `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`: rows rewritten (balance += amount) or created on first sighting of an (account, type, category) key [app/cbl/CBTRN02C.cbl:495-528].
  - ● Account master `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`: `ACCT-CURR-BAL` and the cycle credit-or-debit bucket rewritten [app/cbl/CBTRN02C.cbl:547-554].
  - ● New generation `AWS.M2.CARDDEMO.DALYREJS(+1)`: one 430-byte reject record per invalid transaction [app/cbl/CBTRN02C.cbl:447-451] [app/jcl/POSTTRAN.jcl:34-38].
  - ● Job condition: `RETURN-CODE = 4` if any rejects occurred (scheduler-visible) [app/cbl/CBTRN02C.cbl:229-231].
  - ● SYSOUT log: start/end banners, TCATBAL-create notices, error displays [app/cbl/CBTRN02C.cbl:194] [app/cbl/CBTRN02C.cbl:476-477] [app/cbl/CBTRN02C.cbl:227-232].
- **Exit:** ● normal `GOBACK` (return code 0 or 4), or abend `CEE3ABD` code 999 on any file error [app/cbl/CBTRN02C.cbl:234] [app/cbl/CBTRN02C.cbl:707-711].

### Mermaid — daily posting algorithm (CBTRN02C)

```mermaid
flowchart TD
    T["Trigger: job POSTTRAN<br/>PGM=CBTRN02C"] --> OP["Open DALYTRAN (in), TRANFILE (out),<br/>XREFFILE (in), DALYREJS (out),<br/>ACCTFILE (I-O), TCATBALF (I-O)"]
    OP --> RD{"READ next DALYTRAN record<br/>(350 bytes, key = none, sequential)"}
    RD -- "status 10 = EOF" --> CL["Close 6 files; display<br/>processed / rejected counts;<br/>RETURN-CODE = 4 if rejects; GOBACK"]
    RD -- "other error" --> AB["DISPLAY + IO status +<br/>ABEND CEE3ABD 999"]
    RD -- "record ok" --> VX{"Card number in XREFFILE?<br/>(key = DALYTRAN-CARD-NUM)"}
    VX -- "miss → reason 100" --> RJ
    VX -- "hit" --> VA{"Account in ACCTFILE?<br/>(key = XREF-ACCT-ID)"}
    VA -- "miss → reason 101" --> RJ
    VA -- "hit" --> TB["WS-TEMP-BAL =<br/>ACCT-CURR-CYC-CREDIT<br/>- ACCT-CURR-CYC-DEBIT<br/>+ DALYTRAN-AMT"]
    TB --> VL{"ACCT-CREDIT-LIMIT<br/>>= WS-TEMP-BAL?"}
    VL -- "no → reason 102" --> VE
    VL -- "yes" --> VE{"ACCT-EXPIRAION-DATE >=<br/>DALYTRAN-ORIG-TS (1:10)?"}
    VE -- "no → reason 103" --> RJ
    VE -- "yes" --> CP["Copy DALYTRAN-* → TRAN-*;<br/>TRAN-PROC-TS = now<br/>(YYYY-MM-DD-HH.MIN.SS.hh0000)"]
    CP --> TC{"TCATBALF row for<br/>(acct, type, cat)?"}
    TC -- "hit (00)" --> TCU["TRAN-CAT-BAL += amount;<br/>REWRITE"]
    TC -- "miss (23)" --> TCC["INITIALIZE row; set key;<br/>TRAN-CAT-BAL += amount; WRITE"]
    TCU --> AU
    TCC --> AU["ACCT-CURR-BAL += amount;<br/>amount >= 0 → CYC-CREDIT += amount<br/>else CYC-DEBIT += amount;<br/>REWRITE account (miss → reason 109, silent)"]
    AU --> WT["WRITE TRAN record to master<br/>(KSDS, key TRAN-ID)<br/>error → ABEND (balances already updated)"]
    WT --> RD
    RJ["Reject: DALYTRAN-RECORD (350)<br/>+ trailer (reason 9(4) + desc X(76));<br/>WRITE to DALYREJS(+1)"] --> RD
```

## Flow 2 — daily verification pass (CBTRN01C — no invoker found)

- **Trigger:** ○ none in the corpus — no JCL executes `CBTRN01C` (workspace-wide search finds the name only in its own source; `POSTTRAN.jcl` runs `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]) (Q1 in questions.md).
- **Steps:** ● open six files INPUT; per daily record: echo to SYSOUT, xref lookup by card number, on hit an account lookup by `XREF-ACCT-ID` (outcome displayed only); on xref miss display `CARD NUMBER ... COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-...`; close files; `GOBACK` [app/cbl/CBTRN01C.cbl:155-197] [app/cbl/CBTRN01C.cbl:202-250].
- **Persisted effects:** ● none — no `WRITE`/`REWRITE` exists in the program; SYSOUT logging only [app/cbl/CBTRN01C.cbl:154-494].
- ▲ anomaly-candidate (D6): after EOF the xref/account lookup runs once more on stale record contents [app/cbl/CBTRN01C.cbl:164-186]; ▲ anomaly-candidate (D8): a DALYTRAN close failure is reported as `ERROR CLOSING CUSTOMER FILE` with `CUSTFILE-STATUS` [app/cbl/CBTRN01C.cbl:361-377].

## Flow 3 — transaction master provisioning (TRANFILE.jcl)

- **Trigger:** ● operator runs JCL `TRANFILE` (`JOB 'DEFINE TRANSACTION MASTER'`) [app/jcl/TRANFILE.jcl:1-2].
- **Steps:** ● `CLCIFIL` (SDSF console) closes CICS files `TRANSACT` and `CXACAIX` in region `CICSAWSA` (`CEMT SET FIL(...) CLO`) [app/jcl/TRANFILE.jcl:22-28] → `STEP05` deletes the KSDS cluster and AIX (`IF MAXCC LE 08 THEN SET MAXCC = 0`) [app/jcl/TRANFILE.jcl:32-41] → `STEP10` defines the KSDS `KEYS(16 0)`, `RECORDSIZE(350 350)`, `SHAREOPTIONS(2 3)`, `ERASE`, `CYLINDERS(1 5)` [app/jcl/TRANFILE.jcl:46-62] → `STEP15` `REPRO`s flat file `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the new cluster [app/jcl/TRANFILE.jcl:67-75] → `STEP20` defines AIX `KEYS(26 304)` `NONUNIQUEKEY UPGRADE` on the processed timestamp [app/jcl/TRANFILE.jcl:79-92] → `STEP25` defines the path `...AIX.PATH` [app/jcl/TRANFILE.jcl:96-102] → `STEP30` `BLDINDEX` builds the AIX ● [app/jcl/TRANFILE.jcl:106-112] → `OPCIFIL` reopens the CICS files (`CEMT SET FIL(...) OPE`) [app/jcl/TRANFILE.jcl:116-122].
- **Persisted effect:** ● the transaction master cluster is rebuilt and seeded from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT`, with a processed-timestamp AIX; CICS regains access to `TRANSACT`/`CXACAIX`.

## Flow 4 — combined-transaction merge into the master (COMBTRAN.jcl)

- **Trigger:** ● operator/scheduler runs JCL `COMBTRAN` (`JOB 'COMBINE TRANSACTIONS'`) [app/jcl/COMBTRAN.jcl:1-2].
- **Steps:** ● `STEP05R` (SORT) reads concatenated `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` + `AWS.M2.CARDDEMO.SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:22-26], sorts ascending on `TRAN-ID` (SYMNAMES field `TRAN-ID,1,16,CH`) [app/jcl/COMBTRAN.jcl:27-31], writes new generation `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` [app/jcl/COMBTRAN.jcl:33-37]; `STEP10` (IDCAMS) `REPRO`s the combined generation into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/COMBTRAN.jcl:41-48].
- **Persisted effect:** ● the transaction master gains the merged backup + system-generated transactions, ordered by transaction id.
- **Cross-unit inputs:** ◐ `AWS.M2.CARDDEMO.SYSTRAN` is written `(+1)` by the interest unit's `INTCALC` job (per `retrospec/ledger/canonical.md`) — this merge is where interest transactions enter the master ● for the reference [app/jcl/COMBTRAN.jcl:25-26]; ◐ `AWS.M2.CARDDEMO.TRANSACT.BKUP` generations are produced by jobs outside this packet (grep shows `(+1)` writes in `app/jcl/TRANBKP.jcl:33`, `app/jcl/TRANREPT.jcl:33,39` — single lines seen, files not read) ● for the reference [app/jcl/COMBTRAN.jcl:23-24].
- ▲ anomaly-candidate (◐ D2-adjacent): `REPRO` into the existing cluster fails on duplicate keys if the cluster is not empty and the combined file repeats its records; the operational sequence that empties the master before this step is not declared in this packet (Q3) [app/jcl/COMBTRAN.jcl:43-48].

## Flow 5 — rejects GDG provisioning (DALYREJS.jcl) and AIX rebuild (TRANIDX.jcl)

- ● `DALYREJS` job: single IDCAMS step defines GDG `AWS.M2.CARDDEMO.DALYREJS`, `LIMIT(5)`, `SCRATCH` — the target of `POSTTRAN`'s `DALYREJS(+1)` allocations [app/jcl/DALYREJS.jcl:21-28] [app/jcl/POSTTRAN.jcl:34-38]. ▲ anomaly-candidate (D8): the step banner claims `DELETE TRANSACATION MASTER VSAM FILE...` while the step defines the GDG [app/jcl/DALYREJS.jcl:18-28].
- ● `TRANIDX` job: redefines AIX `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` (`KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`), its path, and rebuilds it with `BLDINDEX` — a standalone repair path for the processed-timestamp index [app/jcl/TRANIDX.jcl:22-55].

## Flow 6 — calls and interfaces (summary)

- **In:** ● JCL `POSTTRAN` → `CBTRN02C` with no PARM [app/jcl/POSTTRAN.jcl:23]; ● (unattached) `CBTRN01C` has no caller in the corpus (Q1).
- **Out:** ● `CALL 'CEE3ABD' USING ABCODE, TIMING` (abnormal end, code 999) in both programs [app/cbl/CBTRN01C.cbl:469-473] [app/cbl/CBTRN02C.cbl:707-711]; ● `WRITE`s to `TRANFILE` and `DALYREJS` [app/cbl/CBTRN02C.cbl:564] [app/cbl/CBTRN02C.cbl:451]; ● `REWRITE`s to `ACCTFILE` and `TCATBALF` [app/cbl/CBTRN02C.cbl:554] [app/cbl/CBTRN02C.cbl:528] [app/cbl/CBTRN02C.cbl:510]; ● `DISPLAY`s to SYSOUT; ● `RETURN-CODE = 4` on rejects [app/cbl/CBTRN02C.cbl:229-231].
- **Shared datasets (cross-unit):** ● `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` (account unit reads/updates; `CBTRN02C` rewrites it here) [app/jcl/POSTTRAN.jcl:39-40]; ● `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (xref, also read by the interest unit per canonical) [app/jcl/POSTTRAN.jcl:32-33]; ● `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` (category balances, seeded/owned by the interest unit per canonical; `CBTRN02C` creates/updates rows here) [app/jcl/POSTTRAN.jcl:41-42]; ◐ `AWS.M2.CARDDEMO.SYSTRAN` (interest unit output → `COMBTRAN` input) [app/jcl/COMBTRAN.jcl:25-26].
- **Unknown producers (○ gaps):** ○ who writes `AWS.M2.CARDDEMO.DALYTRAN.PS` (the daily input file) and in what timestamp format (Q4); ◐ who writes `AWS.M2.CARDDEMO.TRANSACT.BKUP` (evidence points to `app/jcl/TRANBKP.jcl`, out of packet) (Q3).
