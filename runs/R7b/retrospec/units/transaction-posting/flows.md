# Flows — transaction-posting

## JCL Job: POSTTRAN.jcl — Daily Transaction Posting

**Job name:** `POSTTRAN` ● [app/jcl/POSTTRAN.jcl:1]

**Steps:**

| Step | PGM | Description | Anchor |
|---|---|---|---|
| STEP15 | CBTRN02C | Post daily transactions | [app/jcl/POSTTRAN.jcl:23] |

**DD allocations for STEP15:**

| DD | DSN | DISP | DCB/Notes | Anchor |
|---|---|---|---|---|
| STEPLIB | `AWS.M2.CARDDEMO.LOADLIB` | SHR | Load library | [app/jcl/POSTTRAN.jcl:24-25] |
| TRANFILE | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | SHR | Transaction master (OUTPUT) | [app/jcl/POSTTRAN.jcl:28-29] |
| DALYTRAN | `AWS.M2.CARDDEMO.DALYTRAN.PS` | SHR | Daily transaction file (INPUT) | [app/jcl/POSTTRAN.jcl:30-31] |
| XREFFILE | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | SHR | Card cross-reference (INPUT) | [app/jcl/POSTTRAN.jcl:32-33] |
| DALYREJS | `AWS.M2.CARDDEMO.DALYREJS(+1)` | NEW,CATLG,DELETE | RECFM=F, LRECL=430, BLKSIZE=0 | [app/jcl/POSTTRAN.jcl:34-38] |
| ACCTFILE | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | SHR | Account master (I-O) | [app/jcl/POSTTRAN.jcl:39-40] |
| TCATBALF | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | SHR | Transaction category balance (I-O) | [app/jcl/POSTTRAN.jcl:41-42] |

## JCL Job: COMBTRAN.jcl — Combine Transactions into Transaction Master

**Job name:** `COMBTRAN` ● [app/jcl/COMBTRAN.jcl:1]

**Steps:**

| Step | PGM | Description | Anchor |
|---|---|---|---|
| STEP05R | SORT | Sort backup transactions + system transactions by TRAN-ID ascending | [app/jcl/COMBTRAN.jcl:22-37] |
| STEP10 | IDCAMS | REPRO combined file into transaction master VSAM KSDS | [app/jcl/COMBTRAN.jcl:41-49] |

**SORT step inputs (SORTIN):**
- `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)` — transaction backup ● [app/jcl/COMBTRAN.jcl:23-24]
- `AWS.M2.CARDDEMO.SYSTRAN(0)` — system-generated transactions ● [app/jcl/COMBTRAN.jcl:25-26]

**SORT output (SORTOUT):**
- `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` — new generation ● [app/jcl/COMBTRAN.jcl:33-37]

**REPRO step:**
- INPUT: `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` (DD: TRANSACT) ● [app/jcl/COMBTRAN.jcl:43-44]
- OUTPUT: `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` (DD: TRANVSAM) ● [app/jcl/COMBTRAN.jcl:45-46]

## JCL Job: DALYREJS.jcl — Define GDG for Daily Rejects

**Job name:** `DALYREJS` ● [app/jcl/DALYREJS.jcl:1]

**Steps:**

| Step | PGM | Description | Anchor |
|---|---|---|---|
| STEP05 | IDCAMS | DEFINE GENERATIONDATAGROUP | [app/jcl/DALYREJS.jcl:21-28] |

**GDG defined:**
- Name: `AWS.M2.CARDDEMO.DALYREJS` ● [app/jcl/DALYREJS.jcl:25]
- LIMIT(5), SCRATCH ● [app/jcl/DALYREJS.jcl:26-27]

## JCL Job: TRANFILE.jcl — Define Transaction Master VSAM

**Job name:** `TRANFILE` ● [app/jcl/TRANFILE.jcl:1]

**Steps:**

| Step | PGM | Description | Anchor |
|---|---|---|---|
| CLCIFIL | SDSF | Close files in CICS region (TRANSACT, CXACAIX) | [app/jcl/TRANFILE.jcl:22-28] |
| STEP05 | IDCAMS | DELETE existing transaction master VSAM KSDS + alternate index | [app/jcl/TRANFILE.jcl:32-41] |
| STEP10 | IDCAMS | DEFINE CLUSTER (KSDS, KEYS(16,0), RECORDSIZE(350,350)) | [app/jcl/TRANFILE.jcl:46-63] |
| STEP15 | IDCAMS | REPRO from `DALYTRAN.PS.INIT` into VSAM KSDS | [app/jcl/TRANFILE.jcl:67-75] |
| STEP20 | IDCAMS | DEFINE ALTERNATEINDEX (KEYS(26,304), NONUNIQUEKEY, UPGRADE) | [app/jcl/TRANFILE.jcl:79-92] |
| STEP25 | IDCAMS | DEFINE PATH for alternate index | [app/jcl/TRANFILE.jcl:96-102] |
| STEP30 | IDCAMS | BLDINDEX — build alternate index | [app/jcl/TRANFILE.jcl:106-112] |
| OPCIFIL | SDSF | Open files in CICS region (TRANSACT, CXACAIX) | [app/jcl/TRANFILE.jcl:116-122] |

**Transaction master KSDS:**
- DSN: `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` ● [app/jcl/TRANFILE.jcl:49]
- KEYS(16 0) — 16-byte key at offset 0 (matches `FD-TRANS-ID` X(16)) ● [app/jcl/TRANFILE.jcl:53]
- RECORDSIZE(350 350) — fixed 350 bytes ● [app/jcl/TRANFILE.jcl:54]

**Alternate index (on processed timestamp):**
- DSN: `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` ● [app/jcl/TRANFILE.jcl:82]
- KEYS(26 304) — 26-byte key at offset 304 (matches `TRAN-PROC-TS` X(26)) ● [app/jcl/TRANFILE.jcl:84]
- NONUNIQUEKEY, UPGRADE ● [app/jcl/TRANFILE.jcl:85-86]

## JCL Job: TRANIDX.jcl — Define Alternate Index on Transaction Master

**Job name:** `TRANIDX` ● [app/jcl/TRANIDX.jcl:1]

Same as STEP20-STEP30 of TRANFILE.jcl: defines alternate index, path, and builds index on `TRAN-PROC-TS` (KEYS(26,304)). ● [app/jcl/TRANIDX.jcl:22-55]

## Program call sequence — POSTTRAN batch flow

```
POSTTRAN.jcl
  └─ STEP15: PGM=CBTRN02C
       ├─ READ  DALYTRAN  (AWS.M2.CARDDEMO.DALYTRAN.PS)       [INPUT,  sequential]
       ├─ READ  XREFFILE  (AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS) [INPUT,  indexed/random]
       ├─ R/W   ACCTFILE  (AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS) [I-O,    indexed/random]
       ├─ R/W   TCATBALF  (AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS) [I-O,    indexed/random]
       ├─ WRITE TRANFILE  (AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS) [OUTPUT, indexed/random]
       └─ WRITE DALYREJS  (AWS.M2.CARDDEMO.DALYREJS(+1))       [OUTPUT, sequential]
```

## Data flow between steps

1. **DALYTRAN.PS** (daily transaction flat file) → read sequentially by CBTRN02C ● [app/jcl/POSTTRAN.jcl:30-31]
2. Each record validated against **CARDXREF.VSAM.KSDS** (card → account mapping) and **ACCTDATA.VSAM.KSDS** (account master for credit limit, expiration) ● [app/cbl/CBTRN02C.cbl:370-422]
3. Valid transactions:
   - **TCATBALF.VSAM.KSDS** — transaction category balance updated (create or update) ● [app/cbl/CBTRN02C.cbl:440]
   - **ACCTDATA.VSAM.KSDS** — account record updated (balance, cycle credit/debit) ● [app/cbl/CBTRN02C.cbl:441]
   - **TRANSACT.VSAM.KSDS** — transaction master record written ● [app/cbl/CBTRN02C.cbl:442]
4. Invalid transactions:
   - **DALYREJS(+1)** — reject record written (350 bytes transaction data + 80 bytes validation trailer) ● [app/cbl/CBTRN02C.cbl:214-216]

## End-to-end batch flow

```
DALYTRAN.PS ──► CBTRN02C ──┬──► TRANSACT.VSAM.KSDS (valid transactions)
                           ├──► ACCTDATA.VSAM.KSDS (updated balances)
                           ├──► TCATBALF.VSAM.KSDS (updated category balances)
                           └──► DALYREJS(+1)       (rejected transactions)
```

Later, COMBTRAN.jcl combines the transaction backup and system-generated transactions, sorts by TRAN-ID, and loads them into TRANSACT.VSAM.KSDS via IDCAMS REPRO. ● [app/jcl/COMBTRAN.jcl:22-49]

## Mermaid flowchart — CBTRN02C posting algorithm

```mermaid
flowchart TD
    A[Open all files] --> B[Read next DALYTRAN record]
    B -->|EOF| Z[Close files & display counts]
    B -->|Record read| C[Increment WS-TRANSACTION-COUNT]
    C --> D[Validate: XREF lookup by card number]
    D -->|INVALID KEY| R1[Fail reason 100: INVALID CARD NUMBER]
    D -->|Found| E[Validate: Account lookup by XREF-ACCT-ID]
    E -->|INVALID KEY| R2[Fail reason 101: ACCOUNT NOT FOUND]
    E -->|Found| F{Credit limit check}
    F -->|ACCT-CREDIT-LIMIT < WS-TEMP-BAL| R3[Fail reason 102: OVERLIMIT]
    F -->|Pass| G{Expiration check}
    G -->|ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS 1:10| R4[Fail reason 103: EXPIRED]
    G -->|Pass| H[WS-VALIDATION-FAIL-REASON = 0]
    R1 --> J{Fail reason = 0?}
    R2 --> J
    R3 --> J
    R4 --> J
    H --> J
    J -->|Yes: valid| K[Post Transaction]
    J -->|No: invalid| L[Increment WS-REJECT-COUNT]
    K --> K1[Build TRAN-RECORD from DALYTRAN fields]
    K1 --> K2[Generate DB2-format timestamp → TRAN-PROC-TS]
    K2 --> K3[Update TCATBAL: create or update category balance]
    K3 --> K4[Update ACCOUNT: ACCT-CURR-BAL += AMT, cycle credit/debit]
    K4 --> K5[Write TRAN-RECORD to TRANSACT.VSAM.KSDS]
    K5 --> B
    L --> L1[Write reject record to DALYREJS]
    L1 --> B
    Z --> ZA{WS-REJECT-COUNT > 0?}
    ZA -->|Yes| ZB[Set RETURN-CODE = 4]
    ZA -->|No| ZC[GOBACK]
    ZB --> ZC
```

## Mermaid flowchart — CBTRN01C (read & display only)

```mermaid
flowchart TD
    A[Open all 6 files] --> B[Read next DALYTRAN record]
    B -->|EOF| Z[Close all 6 files & GOBACK]
    B -->|Record read| C[DISPLAY DALYTRAN-RECORD]
    C --> D[XREF lookup by DALYTRAN-CARD-NUM]
    D -->|INVALID KEY| E[WS-XREF-READ-STATUS = 4]
    D -->|Found| F[Move XREF-ACCT-ID to ACCT-ID]
    F --> G[Account lookup by ACCT-ID]
    G -->|INVALID KEY| H[WS-ACCT-READ-STATUS = 4]
    G -->|Found| B
    E --> I[Display: CARD NUMBER COULD NOT BE VERIFIED]
    H --> J[Display: ACCOUNT NOT FOUND]
    I --> B
    J --> B
```

## Relationship between CBTRN01C and CBTRN02C

Both programs read `DALYTRAN.PS` and look up `XREF-FILE` and `ACCOUNT-FILE`. ● [app/cbl/CBTRN01C.cbl:29-56, app/cbl/CBTRN02C.cbl:29-55]

CBTRN01C is a **read-only / display-only** program: it opens 6 files but only reads DALYTRAN, XREF, and ACCOUNT; CUSTFILE, CARDFILE, and TRANFILE are opened and closed without use. It does not post any data. ● [app/cbl/CBTRN01C.cbl:155-197]

CBTRN02C is the **actual posting program**: it validates, posts to TCATBAL, ACCOUNT, and TRANSACT, and writes rejects to DALYREJS. ● [app/cbl/CBTRN02C.cbl:194-234]

The JCL `POSTTRAN.jcl` executes only `CBTRN02C`. ● [app/jcl/POSTTRAN.jcl:23] There is no JCL in this unit that executes `CBTRN01C`. ◐
