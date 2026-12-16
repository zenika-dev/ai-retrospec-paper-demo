# transaction-posting — flows

Single-packet unit: full end-to-end flows (trigger → steps → persisted effect).

## Flow A — transaction master provisioning (app/jcl/TRANFILE.jcl)

- Trigger: batch job `//TRANFILE JOB 'DEFINE TRANSACTION MASTER'` ● [app/jcl/TRANFILE.jcl:1].
- Steps:
  1. CLCIFIL (SDSF): close the master files in CICS region CICSAWSA — `CEMT SET FIL(TRANSACT ) CLO`, `FIL(CXACAIX ) CLO` ● [app/jcl/TRANFILE.jcl:22-28].
  2. STEP05 (IDCAMS): `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS CLUSTER` and `DELETE AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX ALTERNATEINDEX`, each `IF MAXCC LE 08 THEN SET MAXCC = 0` — a missing cluster is not fatal ● [app/jcl/TRANFILE.jcl:32-41].
  3. STEP10 (IDCAMS): `DEFINE CLUSTER … KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3) ERASE INDEXED` with DATA/INDEX components ● [app/jcl/TRANFILE.jcl:46-62].
  4. STEP15 (IDCAMS): `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)` from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` into the new KSDS ● [app/jcl/TRANFILE.jcl:67-75].
  5. STEP20/25/30 (IDCAMS): define the processed-timestamp AIX (`KEYS(26 304) NONUNIQUEKEY UPGRADE`), its PATH, and `BLDINDEX` ● [app/jcl/TRANFILE.jcl:79-111].
  6. OPCIFIL (SDSF): reopen the CICS files (`CEMT SET FIL(TRANSACT ) OPE`, `FIL(CXACAIX ) OPE`) ● [app/jcl/TRANFILE.jcl:116-122].
- Persisted effect: a fresh 350-byte master KSDS keyed on `TRAN-ID` with a processed-timestamp alternate index, seeded from `DALYTRAN.PS.INIT` ● [app/jcl/TRANFILE.jcl:49-75] [app/jcl/TRANFILE.jcl:82-91].
- No application programs executed; IDCAMS/SDSF only ● [app/jcl/TRANFILE.jcl:22] [app/jcl/TRANFILE.jcl:32] [app/jcl/TRANFILE.jcl:46] [app/jcl/TRANFILE.jcl:67] [app/jcl/TRANFILE.jcl:79] [app/jcl/TRANFILE.jcl:96] [app/jcl/TRANFILE.jcl:106] [app/jcl/TRANFILE.jcl:116].
- `TRANIDX.jcl` is the standalone AIX-rebuild subset (define AIX + path + BLDINDEX on an existing cluster) ● [app/jcl/TRANIDX.jcl:22-54].

## Flow B — daily transaction posting run (app/jcl/POSTTRAN.jcl → CBTRN02C)

- Trigger: batch job `//POSTTRAN JOB 'POSTTRAN'`, `STEP15 EXEC PGM=CBTRN02C` (no PARM) ● [app/jcl/POSTTRAN.jcl:1] [app/jcl/POSTTRAN.jcl:23] [app/jcl/POSTTRAN.jcl:23].
- Steps:
  1. Open six files: `DALYTRAN` input (`AWS.M2.CARDDEMO.DALYTRAN.PS`), `TRANFILE` **OUTPUT** (master KSDS — existing records deleted under VSAM OUTPUT semantics ◐), `XREFFILE` input, `DALYREJS` **OUTPUT** (`AWS.M2.CARDDEMO.DALYREJS(+1)`, LRECL 430), `ACCTFILE` **I-O**, `TCATBALF` **I-O**; any open error abends ● [app/cbl/CBTRN02C.cbl:194-200] [app/cbl/CBTRN02C.cbl:236-343].
  2. Sequential scan of the daily file, one record at a time; EOF cleanly terminates (guard wraps all processing) ● [app/cbl/CBTRN02C.cbl:202-219] [app/cbl/CBTRN02C.cbl:345-369].
  3. Validate (`1500-VALIDATE-TRAN`): card exists in xref (else reason 100); account exists (else 101); overlimit check `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` (else 102); account not expired vs `DALYTRAN-ORIG-TS (1:10)` (else 103) ● [app/cbl/CBTRN02C.cbl:370-422].
  4. Valid → post (`2000-POST-TRANSACTION`): copy all fields into `TRAN-RECORD` (id verbatim from input), stamp `TRAN-PROC-TS` with run time; update the (account, type, category) balance row — create at the transaction amount if absent, else `ADD` + REWRITE; update the account record — `ACCT-CURR-BAL += amount`, cycle credit (amount ≥ 0) or cycle debit (amount < 0), REWRITE; write the transaction to the master KSDS ● [app/cbl/CBTRN02C.cbl:424-442] [app/cbl/CBTRN02C.cbl:467-542] [app/cbl/CBTRN02C.cbl:545-560] [app/cbl/CBTRN02C.cbl:562-579].
  5. Invalid → append the 350-byte record + 80-byte reason trailer to the rejects generation ● [app/cbl/CBTRN02C.cbl:213-216] [app/cbl/CBTRN02C.cbl:446-465].
  6. Close all six files; DISPLAY processed/rejected counts; `RETURN-CODE = 4` if any rejects ● [app/cbl/CBTRN02C.cbl:221-234].
- Persisted effects:
  - `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`: logically emptied then loaded with this run's valid daily transactions (destructive reload ◐) ● [app/cbl/CBTRN02C.cbl:256] [app/cbl/CBTRN02C.cbl:564].
  - `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`: one balance row created or incremented per posted transaction — this is the file the interest-calculation unit reads to accrue interest ◐ cross-unit ● [app/cbl/CBTRN02C.cbl:474-542].
  - `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`: per posted transaction, account balance and one cycle counter rewritten ● [app/cbl/CBTRN02C.cbl:547-554].
  - `AWS.M2.CARDDEMO.DALYREJS(+1)`: rejected records with reason codes 100/101/102/103 ● [app/cbl/CBTRN02C.cbl:446-465].
- Error exits: any non-tolerated file status (and duplicate `TRAN-ID` on the master WRITE) → `CALL 'CEE3ABD'` abend 999 mid-run with no rollback of already-posted records ◐ [app/cbl/CBTRN02C.cbl:707-711] [app/cbl/CBTRN02C.cbl:562-578]. A failed account REWRITE is swallowed: reason 109 set, posting continues ● [app/cbl/CBTRN02C.cbl:554-559].

## Flow C — history merge into the master (app/jcl/COMBTRAN.jcl)

- Trigger: batch job `//COMBTRAN JOB 'COMBINE TRANSACTIONS'` ● [app/jcl/COMBTRAN.jcl:1].
- Steps:
  1. STEP05R (`PGM=SORT`): sort the concatenation of `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and `AWS.M2.CARDDEMO.SYSTRAN(0)` on `TRAN-ID,1,16,CH` ascending into `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` ● [app/jcl/COMBTRAN.jcl:22-37].
  2. STEP10 (`PGM=IDCAMS`): `REPRO` COMBINED(+1) into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` ● [app/jcl/COMBTRAN.jcl:41-48].
- Persisted effect: the master KSDS holds the merged history (backup generation + interest unit's SYSTRAN system transactions) after the posting run's destructive reload ◐ ● [app/jcl/COMBTRAN.jcl:22-48].
- The producer of `TRANSACT.BKUP(0)` is outside this packet ○ [app/jcl/COMBTRAN.jcl:23-24].

## Flow D — rejects GDG base (app/jcl/DALYREJS.jcl)

- Trigger: batch job `//DALYREJS JOB 'DEF GDG FOR REJS'` ● [app/jcl/DALYREJS.jcl:1].
- Step: IDCAMS `DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS) LIMIT(5) SCRATCH)` ● [app/jcl/DALYREJS.jcl:21-28].
- Persisted effect: the GDG base that POSTTRAN's `DALYREJS(+1)` generations roll into ● [app/jcl/POSTTRAN.jcl:34-38].
- NOTE: the job's comment ("DELETE TRANSACATION MASTER VSAM FILE IF ONE ALREADY EXISTS") describes a different job — misleading ● [app/jcl/DALYREJS.jcl:19-21].

## Flow E — CBTRN01C verification dry-run (no JCL in this packet)

- `CBTRN01C` reads the daily file, looks up xref + account per record and DISPLAYs results; opens six files INPUT, writes nothing ● [app/cbl/CBTRN01C.cbl:156-197] [app/cbl/CBTRN01C.cbl:227-250]. No packet JCL executes it (POSTTRAN's `PGM=CBTRN02C` is the only application EXEC in the packet's JCLs); its scheduler, if any, is outside the packet ○ ● [app/jcl/POSTTRAN.jcl:23].
- Persisted effect: none — SYSOUT displays only ● [app/cbl/CBTRN01C.cbl:168] [app/cbl/CBTRN01C.cbl:232-238] [app/cbl/CBTRN01C.cbl:249].

## Critical path 1 — posting (CBTRN02C, algorithm level)

```mermaid
flowchart TD
    START(["Job POSTTRAN<br/>STEP15 EXEC PGM=CBTRN02C"]) --> OPEN["Open DALYTRAN (in), TRANFILE (OUTPUT → master emptied ◐),<br/>XREF (in), DALYREJS(+1) (out),<br/>ACCTFILE (I-O), TCATBALF (I-O)"]
    OPEN --> READ{"READ next daily record"}
    READ -- "status 10 → EOF" --> CLOSE["Close all; display counts;<br/>RC 4 if any rejects"]
    READ -- ok --> VALID["validate: xref by card num (100 if miss),<br/>account by xref-acct (101 if miss)"]
    VALID --> OVER["WS-TEMP-BAL =<br/>ACCT-CURR-CYC-CREDIT<br/>- ACCT-CURR-CYC-DEBIT<br/>+ DALYTRAN-AMT"]
    OVER --> LIM{"ACCT-CREDIT-LIMIT<br/>>= WS-TEMP-BAL?"}
    LIM -- no --> REJ["reason 102 (overlimit)"]
    LIM -- yes --> EXP{"ACCT-EXPIRAION-DATE >=<br/>DALYTRAN-ORIG-TS(1:10)?"}
    EXP -- no --> REJ2["reason 103 (expired)<br/>(overwrites 102 if both)"]
    EXP -- yes --> POST
    REJ --> REJW["append 350-byte record +<br/>80-byte reason trailer<br/>to DALYREJS(+1); reject count++"]
    REJ2 --> REJW
    REJW --> READ
    POST["build TRAN-RECORD (id verbatim from input),<br/>TRAN-PROC-TS := run time"]
    POST --> TCAT{"TCATBAL row for<br/>(acct, type, cat)?"}
    TCAT -- "absent (23)" --> TCREATE["INITIALIZE; key := acct/type/cat;<br/>TRAN-CAT-BAL := DALYTRAN-AMT; WRITE"]
    TCAT -- "present (00)" --> TUPD["TRAN-CAT-BAL += DALYTRAN-AMT;<br/>REWRITE"]
    TCREATE --> ACCT
    TUPD --> ACCT["ACCT-CURR-BAL += amount;<br/>amount >= 0 → CYC-CREDIT += amount<br/>else CYC-CDEBIT += amount; REWRITE<br/>(INVALID KEY → reason 109, swallowed)"]
    ACCT --> MWRITE["WRITE master record<br/>(prime key TRAN-ID; dup → abend)"]
    MWRITE --> READ
    CLOSE --> DONE(["GOBACK; RC 0 or 4"])
```

## Critical path 2 — CBTRN01C verification pass (algorithm level)

```mermaid
flowchart TD
    START(["CBTRN01C — no packet JCL<br/>executes it"]) --> OPEN["Open 6 files INPUT<br/>(3 of them never used)"]
    OPEN --> READ{"READ next daily record"}
    READ -- "status 10 → EOF flag = Y" --> FALL["EOF iteration STILL runs:<br/>lookup last record again<br/>(D6 double-processing)"]
    READ -- ok --> DISP["DISPLAY record to SYSOUT<br/>(PAN included)"]
    DISP --> XREF["READ xref by card number"]
    XREF --> XF{"found?"}
    XF -- no --> SKIP["DISPLAY 'CARD NUMBER … COULD NOT<br/>BE VERIFIED. SKIPPING TRANSACTION ID-…'<br/>(display only, nothing persisted)"]
    XF -- yes --> ACCT["READ account by XREF-ACCT-ID"]
    ACCT --> AF{"found?"}
    AF -- no --> NOTF["DISPLAY 'ACCOUNT … NOT FOUND'"]
    AF -- yes --> OKD["DISPLAY 'SUCCESSFUL READ OF ACCOUNT FILE'"]
    FALL --> XREF2["same lookups on stale/undefined record"]
    XREF2 --> READX(["loop re-test → exit"])
    SKIP --> READ
    NOTF --> READ
    OKD --> READ
```

## Flow observations (in/out)

- Calls out: `CEE3ABD` (Language Environment abend, code 999) is the only external call in each program ● [app/cbl/CBTRN01C.cbl:473] [app/cbl/CBTRN02C.cbl:711]. No DB2/CICS/MQ calls in either program — the "DB2" timestamp names are formatting only ◐ ● [app/cbl/CBTRN02C.cbl:159] [app/cbl/CBTRN02C.cbl:692-705].
- Calls in: `CBTRN02C` is entered only via the POSTTRAN EXEC ● [app/jcl/POSTTRAN.jcl:23]; `CBTRN01C` has no invoker inside this unit ○.
- Upstream producers (outside this unit): `AWS.M2.CARDDEMO.DALYTRAN.PS` (daily transactions) ○ [app/jcl/POSTTRAN.jcl:30-31]; `AWS.M2.CARDDEMO.TRANSACT.BKUP` generations ○ [app/jcl/COMBTRAN.jcl:23-24]; `AWS.M2.CARDDEMO.SYSTRAN(0)` is produced by the interest-calculation unit's INTCALC job ◐ cross-unit [app/jcl/COMBTRAN.jcl:25-26].
- Downstream consumers: `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` rows written here are read sequentially by the interest-calculation unit (CBACT04C) ◐ cross-unit ● writes [app/cbl/CBTRN02C.cbl:510] [app/cbl/CBTRN02C.cbl:528]; the transaction master (and its processed-timestamp AIX) is the query surface of the transaction-inquiry unit ○ (consumers outside packet).
- The transaction master is shared with a CICS region (CEMT close/open in TRANFILE.jcl, `SHAREOPTIONS(2 3)`) ● [app/jcl/TRANFILE.jcl:26-27] [app/jcl/TRANFILE.jcl:55] [app/jcl/TRANFILE.jcl:120-121].
