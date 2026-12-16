# Flows — transaction-posting

## Flow 1: CBTRN01C — read-only validation pass

**Trigger:** Batch job execution (no JCL in this unit binds CBTRN01C's DD
cards; the program is a standalone batch COBOL invoked outside the
packet's JCL set). ◐

**Steps:**

1. Open all six files INPUT: `DALYTRAN-FILE`, `CUSTOMER-FILE`,
   `XREF-FILE`, `CARD-FILE`, `ACCOUNT-FILE`, `TRANSACT-FILE`. ●
   [app/cbl/CBTRN01C.cbl:157-162]
2. Read `DALYTRAN-FILE` sequentially into `DALYTRAN-RECORD`. ●
   [app/cbl/CBTRN01C.cbl:166, 202-203]
3. For each record: DISPLAY `DALYTRAN-RECORD`. ●
   [app/cbl/CBTRN01C.cbl:168]
4. Lookup `XREF-FILE` by `FD-XREF-CARD-NUM = DALYTRAN-CARD-NUM`. ●
   [app/cbl/CBTRN01C.cbl:171, 228-229]
5. If xref found: lookup `ACCOUNT-FILE` by `FD-ACCT-ID = XREF-ACCT-ID`. ●
   [app/cbl/CBTRN01C.cbl:175-176, 242-243]
6. DISPLAY results (success or failure messages). ●
   [app/cbl/CBTRN01C.cbl:178-184]
7. Close all six files. ● [app/cbl/CBTRN01C.cbl:188-193]

**Persisted effects:** None — CBTRN01C performs no WRITE/REWRITE to any
file. It is purely a read/verification pass. ●

```mermaid
flowchart TD
    A[Open 6 files INPUT] --> B{Read DALYTRAN-FILE}
    B -->|EOF| Z[Close 6 files]
    B -->|record| C[DISPLAY DALYTRAN-RECORD]
    C --> D[Lookup XREF-FILE by DALYTRAN-CARD-NUM]
    D -->|found| E[Lookup ACCOUNT-FILE by XREF-ACCT-ID]
    D -->|not found| F[DISPLAY: CARD COULD NOT BE VERIFIED]
    E -->|found| G[DISPLAY: SUCCESSFUL READ OF ACCOUNT]
    E -->|not found| H[DISPLAY: ACCOUNT NOT FOUND]
    F --> B
    G --> B
    H --> B
    Z --> DONE[GOBACK]
```

## Flow 2: CBTRN02C — validate, post, reject (POSTTRAN job)

**Trigger:** JCL `POSTTRAN` executes `PGM=CBTRN02C` (STEP15). ●
[app/jcl/POSTTRAN.jcl:23]

**Steps:**

1. Open files: `DALYTRAN-FILE` INPUT, `TRANSACT-FILE` OUTPUT,
   `XREF-FILE` INPUT, `DALYREJS-FILE` OUTPUT, `ACCOUNT-FILE` I-O,
   `TCATBAL-FILE` I-O. ● [app/cbl/CBTRN02C.cbl:195-200]
2. Read `DALYTRAN-FILE` sequentially into `DALYTRAN-RECORD`. ●
   [app/cbl/CBTRN02C.cbl:204, 346]
3. For each record: increment `WS-TRANSACTION-COUNT`, reset validation
   reason, call `1500-VALIDATE-TRAN`. ● [app/cbl/CBTRN02C.cbl:206-210]
4. **Validation cascade:**
   - Step A: READ `XREF-FILE` by `FD-XREF-CARD-NUM`. If INVALID KEY →
     reason 100. ● [app/cbl/CBTRN02C.cbl:380-392]
   - Step B (only if A passed): READ `ACCOUNT-FILE` by `FD-ACCT-ID`. If
     INVALID KEY → reason 101. ● [app/cbl/CBTRN02C.cbl:393-399]
   - Overlimit check: `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT -
     ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`; if
     `ACCT-CREDIT-LIMIT < WS-TEMP-BAL` → reason 102. ●
     [app/cbl/CBTRN02C.cbl:403-413]
   - Expiration check: if `ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS(1:10)`
     → reason 103. ● [app/cbl/CBTRN02C.cbl:414-420]
5. **If valid (reason = 0):** call `2000-POST-TRANSACTION`:
   - Map DALYTRAN fields → TRAN-RECORD. ●
     [app/cbl/CBTRN02C.cbl:425-436]
   - Compute `TRAN-PROC-TS` from `FUNCTION CURRENT-DATE` →
     `DB2-FORMAT-TS`. ● [app/cbl/CBTRN02C.cbl:437-438, 692-705]
   - Update TCATBAL: READ by composite key; if not found → INITIALIZE +
     `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` + WRITE; if found →
     `ADD DALYTRAN-AMT TO TRAN-CAT-BAL` + REWRITE. ●
     [app/cbl/CBTRN02C.cbl:440, 467-501]
   - Update account: `ADD DALYTRAN-AMT TO ACCT-CURR-BAL`; if
     `DALYTRAN-AMT >= 0` → `ADD ... TO ACCT-CURR-CYC-CREDIT`, else →
     `ADD ... TO ACCT-CURR-CYC-DEBIT`; REWRITE. ●
     [app/cbl/CBTRN02C.cbl:441, 547-554]
   - Write TRAN-RECORD to TRANSACT-FILE (transaction master). ●
     [app/cbl/CBTRN02C.cbl:442, 564]
6. **If invalid (reason != 0):** increment `WS-REJECT-COUNT`, call
   `2500-WRITE-REJECT-REC`:
   - `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`. ●
     [app/cbl/CBTRN02C.cbl:447]
   - `MOVE WS-VALIDATION-TRAILER TO VALIDATION-TRAILER`. ●
     [app/cbl/CBTRN02C.cbl:448]
   - `WRITE FD-REJS-RECORD FROM REJECT-RECORD` (430 bytes). ●
     [app/cbl/CBTRN02C.cbl:451]
7. After EOF: close all files, DISPLAY counts, set `RETURN-CODE = 4` if
   any rejects. ● [app/cbl/CBTRN02C.cbl:221-231]

**Persisted effects:**
- `TRANSACT-FILE` (KSDS, OUTPUT): new `TRAN-RECORD` per valid transaction.
  ● [app/cbl/CBTRN02C.cbl:256, 564]
- `DALYREJS-FILE` (sequential, OUTPUT): `REJECT-RECORD` per invalid
  transaction (350 + 80 bytes). ● [app/cbl/CBTRN02C.cbl:293, 451]
- `ACCOUNT-FILE` (KSDS, I-O): `ACCOUNT-RECORD` REWRITTEN with updated
  `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`/`ACCT-CURR-CYC-DEBIT`. ●
  [app/cbl/CBTRN02C.cbl:311, 554]
- `TCATBAL-FILE` (KSDS, I-O): `TRAN-CAT-BAL-RECORD` created or REWRITTEN
  with updated `TRAN-CAT-BAL`. ● [app/cbl/CBTRN02C.cbl:329, 510, 528]

```mermaid
flowchart TD
    A[POSTTRAN JCL → CBTRN02C] --> B[Open 6 files]
    B --> C{Read DALYTRAN-FILE}
    C -->|EOF| X[Close files + DISPLAY counts]
    C -->|record| D[Increment WS-TRANSACTION-COUNT]
    D --> E[1500-VALIDATE-TRAN]
    E --> F[Lookup XREF by DALYTRAN-CARD-NUM]
    F -->|INVALID KEY → reason 100| R[REJECT path]
    F -->|found| G[Lookup ACCOUNT by XREF-ACCT-ID]
    G -->|INVALID KEY → reason 101| R
    G -->|found| H[Overlimit check]
    H -->|fail → reason 102| R
    H -->|pass| I[Expiration check]
    I -->|fail → reason 103| R
    I -->|pass| J{reason = 0?}
    J -->|yes| P[2000-POST-TRANSACTION]
    J -->|no| R
    R --> R1[Increment WS-REJECT-COUNT]
    R1 --> R2[WRITE reject to DALYREJS-FILE]
    P --> P1[Map DALYTRAN → TRAN-RECORD]
    P1 --> P2[Compute TRAN-PROC-TS from CURRENT-DATE]
    P2 --> P3[2700: Update TCATBAL — create or update TRAN-CAT-BAL]
    P3 --> P4[2800: Update ACCOUNT — ADD to ACCT-CURR-BAL + credit/debit + REWRITE]
    P4 --> P5[2900: WRITE TRAN-RECORD to TRANSACT-FILE]
    P5 --> C
    R2 --> C
    X --> Y{WS-REJECT-COUNT > 0?}
    Y -->|yes| Z1[RETURN-CODE = 4]
    Y -->|no| Z2[RETURN-CODE = 0]
    Z1 --> DONE[GOBACK]
    Z2 --> DONE
```

## Flow 3: COMBTRAN — merge and load transaction feeds

**Trigger:** JCL `COMBTRAN` job. ● [app/jcl/COMBTRAN.jcl:1]

**Steps:**

1. **STEP05R (SORT):** Merge two input files sorted by `TRAN-ID`: ●
   [app/jcl/COMBTRAN.jcl:22-37]
   - `SORTIN`: `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` (backup feed) + ●
     [app/jcl/COMBTRAN.jcl:23-24]
   - `AWS.M2.CARDDEMO.SYSTRAN(0)` (system-generated feed) ●
     [app/jcl/COMBTRAN.jcl:25-26]
   - Sort key: `TRAN-ID,1,16,CH` (ascending). ●
     [app/jcl/COMBTRAN.jcl:28, 30]
   - `SORTOUT`: `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` (new GDG
     generation). ● [app/jcl/COMBTRAN.jcl:33-37]

2. **STEP10 (IDCAMS REPRO):** Load combined sorted file into the
   transaction master KSDS. ● [app/jcl/COMBTRAN.jcl:41-49]
   - `TRANSACT` DD: combined file. ● [app/jcl/COMBTRAN.jcl:43-44]
   - `TRANVSAM` DD: `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`. ●
     [app/jcl/COMBTRAN.jcl:45-46]
   - `REPRO INFILE(TRANSACT) OUTFILE(TRANVSAM)`. ●
     [app/jcl/COMBTRAN.jcl:48]

**Persisted effects:**
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` — new GDG generation (sort
  output). ● [app/jcl/COMBTRAN.jcl:37]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — loaded with combined
  transactions (REPRO). ● [app/jcl/COMBTRAN.jcl:48]

## Flow 4: TRANFILE — define and seed the transaction master

**Trigger:** JCL `TRANFILE` job. ● [app/jcl/TRANFILE.jcl:1]

**Steps:**

1. **CLCIFIL (SDSF):** Close CICS files `TRANSACT` and `CXACAIX`. ●
   [app/jcl/TRANFILE.jcl:22-27]
2. **STEP05 (IDCAMS):** DELETE base cluster + AIX if they exist. ●
   [app/jcl/TRANFILE.jcl:32-40]
3. **STEP10 (IDCAMS):** DEFINE CLUSTER `TRANSACT.VSAM.KSDS`,
   `KEYS(16 0)`, `RECORDSIZE(350 350)`, `INDEXED`. ●
   [app/jcl/TRANFILE.jcl:46-62]
4. **STEP15 (IDCAMS):** REPRO from `DALYTRAN.PS.INIT` (seed flat file)
   into the new KSDS. ● [app/jcl/TRANFILE.jcl:67-74]
5. **STEP20 (IDCAMS):** DEFINE ALTERNATEINDEX on `KEYS(26 304)`,
   `NONUNIQUEKEY`, `UPGRADE`. ● [app/jcl/TRANFILE.jcl:79-91]
6. **STEP25 (IDCAMS):** DEFINE PATH for the AIX. ●
   [app/jcl/TRANFILE.jcl:96-101]
7. **STEP30 (IDCAMS):** BLDINDEX (build the AIX from the base). ●
   [app/jcl/TRANFILE.jcl:106-111]
8. **OPCIFIL (SDSF):** Open CICS files `TRANSACT` and `CXACAIX`. ●
   [app/jcl/TRANFILE.jcl:116-121]

**Persisted effects:**
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` — new KSDS cluster with seed
  data. ● [app/jcl/TRANFILE.jcl:49-74]
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — alternate index on
  `TRAN-PROC-TS`. ● [app/jcl/TRANFILE.jcl:82-91]

## Flow 5: DALYREJS — define GDG base for rejects

**Trigger:** JCL `DALYREJS` job. ● [app/jcl/DALYREJS.jcl:1]

**Steps:**

1. **STEP05 (IDCAMS):** DEFINE GENERATIONDATAGROUP
   `AWS.M2.CARDDEMO.DALYREJS` with `LIMIT(5)` and `SCRATCH`. ●
   [app/jcl/DALYREJS.jcl:21-28]

**Persisted effects:**
- `AWS.M2.CARDDEMO.DALYREJS` — GDG base (5 generations, scratch). ●
  [app/jcl/DALYREJS.jcl:24-28]

## Flow 6: TRANIDX — rebuild alternate index

**Trigger:** JCL `TRANIDX` job. ● [app/jcl/TRANIDX.jcl:1]

**Steps:**

1. **STEP20 (IDCAMS):** DEFINE ALTERNATEINDEX
   `TRANSACT.VSAM.AIX`, `KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE`. ●
   [app/jcl/TRANIDX.jcl:22-34]
2. **STEP25 (IDCAMS):** DEFINE PATH for the AIX. ●
   [app/jcl/TRANIDX.jcl:39-44]
3. **STEP30 (IDCAMS):** BLDINDEX. ● [app/jcl/TRANIDX.jcl:49-54]

**Persisted effects:**
- `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` — rebuilt alternate index. ●
  [app/jcl/TRANIDX.jcl:25-34, 53-54]

## Cross-flow observations

- The `DALYREJS` GDG (Flow 5) must be defined before `POSTTRAN` (Flow 2)
  can write `AWS.M2.CARDDEMO.DALYREJS(+1)`. ◐
- The `TRANFILE` job (Flow 4) must run before `POSTTRAN` (Flow 2) and
  `COMBTRAN` (Flow 3) can access the transaction master KSDS. ◐
- `TRANIDX` (Flow 6) is a maintenance subset of `TRANFILE` (Flow 4)
  steps 5-7, for AIX rebuild without recreating the base cluster. ◐
- `CBTRN01C` has no JCL in this unit that invokes it — its execution
  trigger is unknown from this unit's files. ○
