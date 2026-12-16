# transaction-posting — flows

Trigger → steps → persisted effect, plus one Mermaid `flowchart` per critical
path at algorithm level.

## Flow 1 — POSTTRAN: daily validation & posting (critical path CBTRN02C)

Trigger: batch JOB `POSTTRAN` step `STEP15 EXEC PGM=CBTRN02C`
[app/jcl/POSTTRAN.jcl:23].

Input: `AWS.M2.CARDDEMO.DALYTRAN.PS` (sequential flat file of
`DALYTRAN-RECORD`, 350 bytes) [app/jcl/POSTTRAN.jcl:30-31], [app/cpy/CVTRA06Y.cpy:4].

Calls out (COBOL FILE-CONTROL, [app/cbl/CBTRN02C.cbl:29-61]):
- `DALYTRAN` → `DALYTRAN.PS` (INPUT)
- `TRANFILE` → `TRANSACT.VSAM.KSDS` (OUTPUT) [app/cbl/CBTRN02C.cbl:256]
- `XREFFILE` → `CARDXREF.VSAM.KSDS` (INPUT)
- `DALYREJS` → `DALYREJS(+1)` (OUTPUT) [app/cbl/CBTRN02C.cbl:293]
- `ACCTFILE` → `ACCTDATA.VSAM.KSDS` (I-O) [app/cbl/CBTRN02C.cbl:311]
- `TCATBALF` → `TCATBALF.VSAM.KSDS` (I-O) [app/cbl/CBTRN02C.cbl:329]

Steps: see analysis.md §CBTRN02C main algorithm
[app/cbl/CBTRN02C.cbl:202-219].

Persisted effects per accepted record (in write order):
1. `TCATBALF.VSAM.KSDS` — `TRAN-CAT-BAL` incremented/recreated for
   key `(acct, type-cd, cat-cd)` [app/cbl/CBTRN02C.cbl:467-542].
2. `ACCTDATA.VSAM.KSDS` — `ACCT-CURR-BAL` += amt; credit/debit accumulator
   per sign of amt [app/cbl/CBTRN02C.cbl:545-560].
3. `TRANSACT.VSAM.KSDS` — posted `TRAN-RECORD` written (key
   `TRAN-ID`) [app/cbl/CBTRN02C.cbl:424-444], [app/cbl/CBTRN02C.cbl:562-579].
Per rejected record:
4. `DALYREJS(+1)` — 430-byte reject record + validation trailer
   [app/cbl/CBTRN02C.cbl:446-465].
Exit: `RETURN-CODE = 4` iff `WS-REJECT-COUNT > 0`
[app/cbl/CBTRN02C.cbl:227-231]; any open/read/write failure →
`CEE3ABD` abend code 999 [app/cbl/CBTRN02C.cbl:707-711].

```mermaid
flowchart TD
    A[READ next DALYTRAN-RECORD] --> B{record read?}
    B -- no / EOF --> Z[END: CLOSE all files,<br/>DISPLAY processed &amp; rejected counts,<br/>RETURN-CODE=4 if rejects&gt;0]
    B -- yes --> C[WS-TRANSACTION-COUNT += 1,<br/>reset fail-reason=0]
    C --> D[XREF READ by DALYTRAN-CARD-NUM]
    D -- INVALID KEY --> R[reason=100 'INVALID CARD NUMBER FOUND']
    D -- hit --> E[ACCT READ by XREF-ACCT-ID]
    E -- INVALID KEY --> R2[reason=101 'ACCOUNT RECORD NOT FOUND']
    E -- hit --> F{"COMPUTE WS-TEMP-BAL =<br/>ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT<br/>ACCT-CREDIT-LIMIT &gt;= WS-TEMP-BAL ?"}
    F -- no --> R3[reason=102 'OVERLIMIT TRANSACTION']
    F -- yes --> G{"ACCT-EXPIRAION-DATE &gt;= DALYTRAN-ORIG-TS(1:10) ?"}
    G -- no --> R4[reason=103 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION']
    G -- yes --> H[POST: TRAN-PROC-TS = now]
    H --> I[(TCATBAL key acct+type+cat:<br/>TRAN-CAT-BAL += DALYTRAN-AMT,<br/>CREATE (INITIALIZE) if new else REWRITE)]
    I --> J[(ACCOUNT: ACCT-CURR-BAL += amt;<br/>amt&gt;=0 → CYC-CREDIT += amt<br/>amt&lt;0 → CYC-DEBIT += amt;<br/>REWRITE)]
    J --> K[(TRAN master: WRITE TRAN-RECORD keyed TRAN-ID)]
    K --> A
    R --> W[WS-REJECT-COUNT += 1,<br/>WRITE reject rec + reason to DALYREJS]
    R2 --> W
    R3 --> W
    R4 --> W
    W --> A
```

## Flow 2 — CBTRN01C: read-only card→account verification (no posting)

Trigger: **none found in this unit's JCL** (no `EXEC PGM=CBTRN01C` in
COMBTRAN/DALYREJS/POSTTRAN/TRANFILE/TRANIDX) ○ see questions.md.

Steps: open 6 files INPUT → loop daily-trans: xref lookup by
`DALYTRAN-CARD-NUM` → on hit, account read by `XREF-ACCT-ID`, display only;
on miss, display "COULD NOT BE VERIFIED. SKIPPING…" and continue
[app/cbl/CBTRN01C.cbl:164-186].

Persisted effects: **none** (all files opened INPUT:
[app/cbl/CBTRN01C.cbl:254], [app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:291],
[app/cbl/CBTRN01C.cbl:309], [app/cbl/CBTRN01C.cbl:327], [app/cbl/CBTRN01C.cbl:345]).

```mermaid
flowchart TD
    A[READ next DALYTRAN-RECORD] --> B{record read?}
    B -- EOF --> Z[CLOSE 6 files]
    B -- yes --> C[DISPLAY whole record]
    C --> D[XREF READ by DALYTRAN-CARD-NUM]
    D -- not found --> S[DISPLAY 'CARD NUMBER ... COULD NOT BE VERIFIED. SKIPPING TRANSACTION ID- ...']
    D -- hit --> E[ACCT READ by XREF-ACCT-ID]
    E -- not found --> F[DISPLAY 'ACCOUNT ... NOT FOUND']
    E -- hit --> G[DISPLAY 'SUCCESSFUL READ OF ACCOUNT FILE']
    S --> A
    F --> A
    G --> A
```

## Flow 3 — TRANFILE: (re)build transaction master + AIX

Trigger: JOB `TRANFILE` [app/jcl/TRANFILE.jcl:1].

Steps:
1. CICS close files `TRANSACT`, `CXACAIX` via CEMT
   [app/jcl/TRANFILE.jcl:22-28].
2. IDCAMS DELETE `TRANSACT.VSAM.KSDS` CLUSTER and `TRANSACT.VSAM.AIX`
   ALTERNATEINDEX (tolerating non-existence) [app/jcl/TRANFILE.jcl:32-41].
3. IDCAMS DEFINE CLUSTER KSDS `KEYS(16 0)` `RECORDSIZE(350 350)`
   `SHAREOPTIONS(2 3)` on VOL `AWSHJ1` [app/jcl/TRANFILE.jcl:46-62].
4. IDCAMS REPRO seed master from `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT`
   [app/jcl/TRANFILE.jcl:67-75].
5. DEFINE ALTERNATEINDEX `KEYS(26 304) NONUNIQUEKEY` on PROC-TS + DEFINE
   PATH + BLDINDEX [app/jcl/TRANFILE.jcl:79-112].
6. CICS re-open files [app/jcl/TRANFILE.jcl:116-122].

Persisted effect: new `TRANSACT.VSAM.KSDS` (seeded) + new
`TRANSACT.VSAM.AIX/.PATH`.

## Flow 4 — TRANIDX: AIX-only rebuild

Steps: DEFINE ALTERNATEINDEX (KEYS(26 304) NONUNIQUEKEY), DEFINE PATH,
BLDINDEX — same three definitions as TRANFILE steps 5, no cluster
definition/repro [app/jcl/TRANIDX.jcl:22-55].

## Flow 5 — COMBTRAN: fold BKUP + SYSTRAN into the master

Steps:
1. SORT: inputs `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` and
   `AWS.M2.CARDDEMO.SYSTRAN(0)` (two separate SORTIN DDs — see
   anomaly note in analysis.md), sort `FIELDS=(TRAN-ID,A)` on symbol
   `TRAN-ID` pos 1 len 16 CH [app/jcl/COMBTRAN.jcl:22-31] →
   `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` [app/jcl/COMBTRAN.jcl:33-37].
2. IDCAMS REPRO `COMBINED(+1)` → `TRANSACT.VSAM.KSDS`
   [app/jcl/COMBTRAN.jcl:41-49].

Persisted effect: transaction master gains the combined (previous backup +
system-generated) transactions. ○ What produces `AWS.M2.CARDDEMO.SYSTRAN(0)`
is not in this unit's files [app/jcl/COMBTRAN.jcl:26].

## Flow 6 — DALYREJS: reserves the rejects GDG

Defines `DEFINE GENERATIONDATAGROUP (NAME(AWS.M2.CARDDEMO.DALYREJS)
LIMIT(5) SCRATCH)` [app/jcl/DALYREJS.jcl:21-29]. Consumed by POSTTRAN's
`DALYREJS(+1)` DD [app/jcl/POSTTRAN.jcl:38].

## Batch vs online

All six flows above are batch (JCL) flows. `TRANSACT` and `CXACAIX` are CICS
file names that are explicitly closed/reopened around master maintenance
[app/jcl/TRANFILE.jcl:26-27], [app/jcl/TRANFILE.jcl:120-121], showing the
transaction master is also consumed by an online (CICS) region — but no
online COBOL source for the transaction-posting unit is in scope
[app/jcl/TRANFILE.jcl:19-21] ○ the online side of posting is out of this
unit's sources.
