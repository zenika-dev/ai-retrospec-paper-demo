# transaction-posting — flows

Single-packet unit: full flows (trigger → steps → persisted effect) plus one Mermaid `flowchart` per critical path at algorithm level. Glyphs: `●` confirmed · `◐` inferred · `○` gap.

---

## Flow 1 — Daily posting run (job POSTTRAN → CBTRN02C) — critical path

**Trigger.** ● JCL `POSTTRAN`, `STEP15 EXEC PGM=CBTRN02C` [app/jcl/POSTTRAN.jcl:23]. ● CA7 chain: `CLOSEFIL` triggers `CBPAUP0J`, which triggers `POSTTRAN`; on completion `POSTTRAN` triggers `WAITSTEP`, then `OPENFIL` [app/scheduler/CardDemo.ca7:18,42-43,70,97,124]. ● `CLOSEFIL` / `OPENFIL` issue `CEMT SET FIL(...) CLO` / `OPE` in `CICSAWSA` for `TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC` (targeted spans, JCL outside the packet) [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/OPENFIL.jcl:26-30]. ○ Nature of `CBPAUP0J` unknown; `TCATBALF` not in the CEMT lists (questions.md).

**Inputs.** ● `DALYTRAN` = `AWS.M2.CARDDEMO.DALYTRAN.PS` (sequential driver), `XREFFILE` = `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` [app/jcl/POSTTRAN.jcl:30-33]. ○ Producer of `DALYTRAN.PS` not in the packet.

**Steps.**

1. ● Open DALYTRAN (INPUT), TRANFILE (OUTPUT), XREFFILE (INPUT), DALYREJS (OUTPUT), ACCTFILE (I-O), TCATBALF (I-O); any failure → U0999 abend [app/cbl/CBTRN02C.cbl:195-200,236-343].
2. ● For each `DALYTRAN-RECORD` until status `'10'` [app/cbl/CBTRN02C.cbl:202-219,345-369]:
   1. ● `WS-TRANSACTION-COUNT += 1`; reason ← 0 [app/cbl/CBTRN02C.cbl:206-209].
   2. ● XREF lookup on `DALYTRAN-CARD-NUM`; miss → reason 100 [app/cbl/CBTRN02C.cbl:380-392].
   3. ● If reason 0: ACCOUNT read on `XREF-ACCT-ID`; miss → 101; else `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`, `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` → 102; then `ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS(1:10)` → 103 (overwrites 102) [app/cbl/CBTRN02C.cbl:393-421].
   4. ● Reason ≠ 0 → `WS-REJECT-COUNT += 1`; write 430-byte reject (record + reason + description) to `DALYREJS(+1)` [app/cbl/CBTRN02C.cbl:213-215,446-465].
   5. ● Reason = 0 → post: build `TRAN-RECORD` (id carried over, `TRAN-PROC-TS` = clock) [app/cbl/CBTRN02C.cbl:425-438]; TCATBAL create-or-add `TRAN-CAT-BAL += DALYTRAN-AMT` on key (`XREF-ACCT-ID`, `DALYTRAN-TYPE-CD`, `DALYTRAN-CAT-CD`) [app/cbl/CBTRN02C.cbl:467-542]; account `ACCT-CURR-BAL += DALYTRAN-AMT`, `>= 0` → `ACCT-CURR-CYC-CREDIT += amt` else `ACCT-CURR-CYC-DEBIT += amt`, REWRITE [app/cbl/CBTRN02C.cbl:545-559]; WRITE `TRAN-RECORD` to TRANFILE (dup key/other error → abend) [app/cbl/CBTRN02C.cbl:562-579].
3. ● Close all files; display counts; `RETURN-CODE = 4` if any reject; `GOBACK` [app/cbl/CBTRN02C.cbl:221-234].

**Persisted effects.**

- ● `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`: one `TRAN-RECORD` per posted transaction, written into a KSDS opened `OUTPUT` (load mode) [app/cbl/CBTRN02C.cbl:256,564] [app/jcl/POSTTRAN.jcl:28-29]. ○ Effect on pre-existing content is a question (analysis §1.2).
- ● `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`: `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` rewritten per posted transaction [app/cbl/CBTRN02C.cbl:547-554].
- ● `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`: `TRAN-CAT-BAL` created or incremented per posted transaction [app/cbl/CBTRN02C.cbl:508-510,527-528].
- ● `AWS.M2.CARDDEMO.DALYREJS(+1)`: one 430-byte record per rejected transaction [app/cbl/CBTRN02C.cbl:451] [app/jcl/POSTTRAN.jcl:34-38].
- ● Step RC: 0 no rejects, 4 rejects, U0999 abend on any I/O error [app/cbl/CBTRN02C.cbl:229-231,707-711].

```mermaid
flowchart TD
    A[Start CBTRN02C\nOPEN DALYTRAN INPUT, TRANFILE OUTPUT,\nXREFFILE INPUT, DALYREJS OUTPUT,\nACCTFILE I-O, TCATBALF I-O] --> B{READ DALYTRAN\nstatus?}
    B -- "'10' EOF" --> Z[CLOSE all files\nDISPLAY processed / rejected\nRETURN-CODE = 4 if rejects > 0\nGOBACK]
    B -- "other error" --> AB[DISPLAY status\nCEE3ABD U0999]
    B -- "'00'" --> C[WS-TRANSACTION-COUNT += 1\nreason = 0]
    C --> D{READ XREF-FILE\nkey = DALYTRAN-CARD-NUM}
    D -- INVALID KEY --> R100[reason 100\nINVALID CARD NUMBER FOUND]
    D -- found --> E{READ ACCOUNT-FILE\nkey = XREF-ACCT-ID}
    E -- INVALID KEY --> R101[reason 101\nACCOUNT RECORD NOT FOUND]
    E -- found --> F["WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT\n- ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT"]
    F --> G{ACCT-CREDIT-LIMIT\n>= WS-TEMP-BAL ?}
    G -- no --> R102[reason 102\nOVERLIMIT TRANSACTION]
    G -- yes --> H
    R102 --> H{"ACCT-EXPIRAION-DATE\n>= DALYTRAN-ORIG-TS(1:10) ?"}
    H -- no --> R103[reason 103 overwrites any 102\nTRANSACTION RECEIVED AFTER ACCT EXPIRATION]
    H -- yes --> I{reason = 0 ?}
    R103 --> I
    R100 --> I
    R101 --> I
    I -- no --> J[WS-REJECT-COUNT += 1\nWRITE DALYREJS:\nDALYTRAN-RECORD + reason + desc]
    J --> B
    I -- yes --> K["Build TRAN-RECORD from DALYTRAN-*\nTRAN-ID = DALYTRAN-ID\nTRAN-PROC-TS = CURRENT-DATE as\nYYYY-MM-DD-HH.MM.SS.hh0000"]
    K --> L{READ TCATBAL-FILE\nkey = XREF-ACCT-ID + TYPE-CD + CAT-CD}
    L -- "status '23' not found" --> M[INITIALIZE record, set key\nTRAN-CAT-BAL = 0 + DALYTRAN-AMT\nWRITE]
    L -- "status '00'" --> N[TRAN-CAT-BAL += DALYTRAN-AMT\nREWRITE]
    L -- other --> AB
    M --> O
    N --> O[ACCT-CURR-BAL += DALYTRAN-AMT]
    O --> P{DALYTRAN-AMT >= 0 ?}
    P -- yes --> Q1[ACCT-CURR-CYC-CREDIT += DALYTRAN-AMT]
    P -- no --> Q2[ACCT-CURR-CYC-DEBIT += DALYTRAN-AMT]
    Q1 --> S{REWRITE ACCOUNT-FILE}
    Q2 --> S
    S -- INVALID KEY --> T[reason 109 set\nnever read: no reject, no abend]
    S -- ok --> U
    T --> U{WRITE TRANSACT-FILE\nFROM TRAN-RECORD}
    U -- "status '00'" --> B
    U -- "dup key / error" --> AB
```

## Flow 2 — Transaction master (re)build (job TRANFILE, then TRANIDX)

**Trigger.** ● JCL `TRANFILE` ("DEFINE TRANSACTION MASTER") [app/jcl/TRANFILE.jcl:1]. ◐ Manual / one-off: no scheduler entry named `TRANFILE` or `TRANIDX` exists in either scheduler listing (whole-file search) [app/scheduler/CardDemo.controlm:1-92] [app/scheduler/CardDemo.ca7:1-570].

**Steps.**
1. ● `CLCIFIL` (SDSF): CEMT close of CICS files `TRANSACT`, `CXACAIX` in `CICSAWSA` [app/jcl/TRANFILE.jcl:22-27].
2. ● `STEP05` IDCAMS: delete KSDS cluster and AIX, tolerate "not found" [app/jcl/TRANFILE.jcl:32-41].
3. ● `STEP10` IDCAMS: define KSDS `KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3) ERASE INDEXED` [app/jcl/TRANFILE.jcl:46-62].
4. ● `STEP15` IDCAMS: REPRO `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` → KSDS [app/jcl/TRANFILE.jcl:67-75].
5. ● `STEP20`/`STEP25`/`STEP30` IDCAMS: define AIX `KEYS(26 304) NONUNIQUEKEY UPGRADE`, define PATH, BLDINDEX [app/jcl/TRANFILE.jcl:79-112].
6. ● `OPCIFIL` (SDSF): CEMT open of `TRANSACT`, `CXACAIX` [app/jcl/TRANFILE.jcl:116-121].
7. ● `TRANIDX` repeats steps 5 alone (define AIX, PATH, BLDINDEX) [app/jcl/TRANIDX.jcl:22-55].

**Persisted effects.** ● Fresh `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` seeded from `DALYTRAN.PS.INIT`; `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` + `.AIX.PATH` keyed on `TRAN-PROC-TS` [app/jcl/TRANFILE.jcl:49,70,82-84,100] [app/cpy/CVTRA05Y.cpy:17].

## Flow 3 — Monthly combine (INTCALC → COMBTRAN)

**Trigger.** ● Control-M job `COMBTRAN`, folder `MONTHLY-InterestCalculation`, in-condition `MONTHLY-InterestCalculation-INTCALC`; releases `MONTHLY-InterestCalculation-COMBTRAN` to `WAITSTEP` → `OPENFIL` [app/scheduler/CardDemo.controlm:75-90].

**Steps.**
1. ● SORT: `TRANSACT.BKUP(0)` ⧺ `SYSTRAN(0)` sorted on `TRAN-ID` (bytes 1-16, CH, ascending) → `TRANSACT.COMBINED(+1)` [app/jcl/COMBTRAN.jcl:22-37].
2. ● IDCAMS REPRO `TRANSACT.COMBINED(+1)` → `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/jcl/COMBTRAN.jcl:41-49].

**Inputs' provenance.** ◐ `SYSTRAN(0)` = interest transactions from CBACT04C (unit interest-calculation); ◐ `TRANSACT.BKUP(0)` = REPRO copy of the KSDS taken by daily job `TRANBKP` (targeted span only) [app/jcl/TRANBKP.jcl:1,27,33] [app/scheduler/CardDemo.controlm:8-12].

**Persisted effect.** ● Transaction master reloaded with backed-up + interest transactions in `TRAN-ID` order [app/jcl/COMBTRAN.jcl:30,48]. ○ Interplay with POSTTRAN's `OPEN OUTPUT` and TRANBKP's delete is a question.

## Flow 4 — Rejects GDG definition (job DALYREJS)

- ● One IDCAMS step: `DEFINE GENERATIONDATAGROUP AWS.M2.CARDDEMO.DALYREJS LIMIT(5) SCRATCH` [app/jcl/DALYREJS.jcl:21-28]. ● Consumed by POSTTRAN's `DALYREJS(+1)` allocation [app/jcl/POSTTRAN.jcl:34-38]. ○ No reader of the rejects in the packet.

## Flow 5 — Lookup-only run (CBTRN01C) — critical path, no persisted effect

**Trigger.** ◐ None found: no JCL or scheduler entry names `CBTRN01C` (search over `app/`; only the two `.cbl` files match). ○ Question.

**Steps.**
1. ● Open six files INPUT (DALYTRAN, CUSTFILE, XREFFILE, CARDFILE, ACCTFILE, TRANFILE) [app/cbl/CBTRN01C.cbl:157-162].
2. ● Per record: `DISPLAY DALYTRAN-RECORD`; XREF lookup by `DALYTRAN-CARD-NUM` → display card/account/customer ids or "COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID-"; on hit, ACCOUNT read → display success or "NOT FOUND" [app/cbl/CBTRN01C.cbl:164-186,227-250].
3. ● At EOF the lookup block runs once more on the stale last record (block not guarded by the inner EOF test) [app/cbl/CBTRN01C.cbl:167-184].
4. ● Close six files, `GOBACK`; no RETURN-CODE set [app/cbl/CBTRN01C.cbl:188-197].

**Persisted effects.** ● None: no WRITE/REWRITE/DELETE in the program; CUSTFILE, CARDFILE, TRANFILE are opened and closed without any READ [app/cbl/CBTRN01C.cbl:154-489].

```mermaid
flowchart TD
    A[Start CBTRN01C\nOPEN 6 files INPUT] --> B{READ DALYTRAN\nstatus?}
    B -- "other error" --> AB[DISPLAY status\nCEE3ABD U0999]
    B -- "'00'" --> C[DISPLAY DALYTRAN-RECORD]
    B -- "'10' EOF" --> D
    C --> D{READ XREF-FILE\nkey = DALYTRAN-CARD-NUM\nruns even on EOF iteration}
    D -- INVALID KEY --> E[DISPLAY CARD NUMBER ... COULD NOT BE VERIFIED\nSKIPPING TRANSACTION ID]
    D -- found --> F[DISPLAY card / account / customer ids]
    F --> G{READ ACCOUNT-FILE\nkey = XREF-ACCT-ID}
    G -- INVALID KEY --> H[DISPLAY ACCOUNT ... NOT FOUND]
    G -- found --> I[DISPLAY SUCCESSFUL READ OF ACCOUNT FILE\nno further action]
    E --> J{END-OF-DAILY-TRANS-FILE = 'Y' ?}
    H --> J
    I --> J
    J -- no --> B
    J -- yes --> Z[CLOSE 6 files\nGOBACK, RC unchanged]
```

## Cross-flow observations

- ● The transaction master KSDS is written by three routes: TRANFILE REPRO (seed), POSTTRAN `OPEN OUTPUT` + WRITE (daily), COMBTRAN REPRO (monthly) [app/jcl/TRANFILE.jcl:74] [app/cbl/CBTRN02C.cbl:256,564] [app/jcl/COMBTRAN.jcl:48]. ○ Expected ordering and which route is supposed to find the cluster empty is a question.
- ● `TCATBALF` is incremented here and only read by the interest calculator (unit interest-calculation notes it never resets the balances) [app/cbl/CBTRN02C.cbl:508,527]. ◐ Category balances therefore grow across cycles unless another job resets them; ○ that job is not in either packet.
- ● Reject handling is file-only: rejected transactions do not touch accounts, balances or the master, and their only trace is the `DALYREJS(+1)` generation plus RC=4 [app/cbl/CBTRN02C.cbl:211-216,229-231].
