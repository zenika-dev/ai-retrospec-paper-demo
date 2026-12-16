# Entities: interest-calculation

## TRAN-CAT-BAL-RECORD

- **Role:** Transaction category balance record — the per-account, per-transaction-type, per-transaction-category balance that drives interest computation.
- **Defining anchor:** [app/cpy/CVTRA01Y.cpy:4]
- **Fields:**
  - `TRAN-CAT-KEY` (group) — composite key: `TRANCAT-ACCT-ID` (9(11)), `TRANCAT-TYPE-CD` (X(02)), `TRANCAT-CD` (9(04)). ● [app/cpy/CVTRA01Y.cpy:5-8]
  - `TRAN-CAT-BAL` (S9(09)V99) — signed balance for this category. ● [app/cpy/CVTRA01Y.cpy:9]
  - `FILLER` (X(22)) — padding to 50 bytes. ● [app/cpy/CVTRA01Y.cpy:10]
- **File:** TCATBAL-FILE (DD: TCATBALF), VSAM KSDS, sequential access. ● [app/cbl/CBACT04C.cbl:28-32]
- **DSN:** `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`. ● [app/jcl/INTCALC.jcl:27-28]

## DIS-GROUP-RECORD

- **Role:** Disclosure group record — provides the interest rate for a given account-group / transaction-type / transaction-category combination.
- **Defining anchor:** [app/cpy/CVTRA02Y.cpy:4]
- **Fields:**
  - `DIS-GROUP-KEY` (group) — composite key: `DIS-ACCT-GROUP-ID` (X(10)), `DIS-TRAN-TYPE-CD` (X(02)), `DIS-TRAN-CAT-CD` (9(04)). ● [app/cpy/CVTRA02Y.cpy:5-8]
  - `DIS-INT-RATE` (S9(04)V99) — annual interest rate as a percentage (e.g. 0150 = 1.50%). ● [app/cpy/CVTRA02Y.cpy:9]
  - `FILLER` (X(28)) — padding to 50 bytes. ● [app/cpy/CVTRA02Y.cpy:10]
- **File:** DISCGRP-FILE (DD: DISCGRP), VSAM KSDS, random access, key length 16 at offset 0. ● [app/cbl/CBACT04C.cbl:47-51]
- **DSN:** `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`. ● [app/jcl/INTCALC.jcl:35-36]
- **Defined by JCL:** `DISCGRP.jcl` — DELETE, DEFINE (KSDS, KEYS(16,0), RECSIZE(50,50)), REPRO from flat file. ● [app/jcl/DISCGRP.jcl:22-61]

## Disclosure Group (business entity)

- **Role:** A lookup table mapping account-group + transaction-type + transaction-category to an annual interest rate. Supports a `DEFAULT` fallback group when a specific account group's rate is not found. ● [app/cbl/CBACT04C.cbl:436-438]
- **Known group IDs in sample data:** `A0000000001` through `A0000000007`, `DEFAULT`, `ZEROAPR`. ● [app/data/ASCII/discgrp.txt:1-51]
- **Rate semantics:** `DIS-INT-RATE` is an annual percentage rate (APR); the program converts it to a monthly rate by dividing by 1200. ● [app/cbl/CBACT04C.cbl:465]

## FD-ACCTFILE-REC (Account Master — partial view)

- **Role:** Account master record — read to get `ACCT-GROUP-ID` (for rate lookup) and updated with accumulated interest at account break.
- **Defining anchor (FD):** [app/cbl/CBACT04C.cbl:85-87]
- **Fields visible in this unit:**
  - `FD-ACCT-ID` (9(11)) — account ID, primary key. ● [app/cbl/CBACT04C.cbl:86]
  - `FD-ACCT-DATA` (X(289)) — account data (full layout in copybook `CVACT01Y`, another unit). ● [app/cbl/CBACT04C.cbl:87]
- **Fields from CVACT01Y used in this unit:**
  - `ACCT-GROUP-ID` — used to build DISCGRP lookup key. ● [app/cbl/CBACT04C.cbl:210]
  - `ACCT-CURR-BAL` — updated with accumulated interest. ● [app/cbl/CBACT04C.cbl:352]
  - `ACCT-CURR-CYC-CREDIT` — zeroed at account break. ● [app/cbl/CBACT04C.cbl:353]
  - `ACCT-CURR-CYC-DEBIT` — zeroed at account break. ● [app/cbl/CBACT04C.cbl:354]
- **File:** ACCOUNT-FILE (DD: ACCTFILE), VSAM KSDS, random access, I-O mode. ● [app/cbl/CBACT04C.cbl:41-45, 291]
- **DSN:** `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`. ● [app/jcl/INTCALC.jcl:33-34]

## FD-XREFFILE-REC (Card Cross-Reference — partial view)

- **Role:** Card cross-reference record — read to obtain the card number (`XREF-CARD-NUM`) associated with the account, which is written to the interest transaction record.
- **Defining anchor (FD):** [app/cbl/CBACT04C.cbl:70-74]
- **Fields:**
  - `FD-XREF-CARD-NUM` (X(16)) — card number, primary key. ● [app/cbl/CBACT04C.cbl:71]
  - `FD-XREF-CUST-NUM` (9(09)) — customer number. ● [app/cbl/CBACT04C.cbl:72]
  - `FD-XREF-ACCT-ID` (9(11)) — account ID, alternate key used for random access in this unit. ● [app/cbl/CBACT04C.cbl:73]
  - `FD-XREF-FILLER` (X(14)) — padding. ● [app/cbl/CBACT04C.cbl:74]
- **Field from CVACT03Y used in this unit:**
  - `XREF-CARD-NUM` — moved to `TRAN-CARD-NUM` in the transaction record. ● [app/cbl/CBACT04C.cbl:495]
- **File:** XREF-FILE (DD: XREFFILE), VSAM KSDS, random access by alternate key `FD-XREF-ACCT-ID`. ● [app/cbl/CBACT04C.cbl:34-39, 394-395]
- **DSN:** `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` (primary), `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` (alternate index path). ● [app/jcl/INTCALC.jcl:29-32]

## FD-TRANFILE-REC (Interest Transaction — output)

- **Role:** Transaction record written for each interest charge. The output of the interest calculation batch.
- **Defining anchor (FD):** [app/cbl/CBACT04C.cbl:90-92]
- **Fields:**
  - `FD-TRANS-ID` (X(16)) — transaction ID (PARM-DATE + 6-digit suffix). ● [app/cbl/CBACT04C.cbl:91]
  - `FD-ACCT-DATA` (X(334)) — transaction data (full layout in copybook `CVTRA05Y`, another unit). ● [app/cbl/CBACT04C.cbl:92]
- **Fields from CVTRA05Y populated in this unit:**
  - `TRAN-ID` — PARM-DATE || WS-TRANID-SUFFIX. ● [app/cbl/CBACT04C.cbl:476-480]
  - `TRAN-TYPE-CD` = `'01'`. ● [app/cbl/CBACT04C.cbl:482]
  - `TRAN-CAT-CD` = `'05'`. ● [app/cbl/CBACT04C.cbl:483]
  - `TRAN-SOURCE` = `'System'`. ● [app/cbl/CBACT04C.cbl:484]
  - `TRAN-DESC` = `'Int. for a/c ' || ACCT-ID`. ● [app/cbl/CBACT04C.cbl:485-489]
  - `TRAN-AMT` = `WS-MONTHLY-INT`. ● [app/cbl/CBACT04C.cbl:490]
  - `TRAN-MERCHANT-ID` = 0. ● [app/cbl/CBACT04C.cbl:491]
  - `TRAN-MERCHANT-NAME` = SPACES. ● [app/cbl/CBACT04C.cbl:492]
  - `TRAN-MERCHANT-CITY` = SPACES. ● [app/cbl/CBACT04C.cbl:493]
  - `TRAN-MERCHANT-ZIP` = SPACES. ● [app/cbl/CBACT04C.cbl:494]
  - `TRAN-CARD-NUM` = `XREF-CARD-NUM`. ● [app/cbl/CBACT04C.cbl:495]
  - `TRAN-ORIG-TS` = `DB2-FORMAT-TS` (current timestamp). ● [app/cbl/CBACT04C.cbl:497]
  - `TRAN-PROC-TS` = `DB2-FORMAT-TS` (current timestamp). ● [app/cbl/CBACT04C.cbl:498]
- **File:** TRANSACT-FILE (DD: TRANSACT), sequential, OUTPUT. ● [app/cbl/CBACT04C.cbl:53-56, 309]
- **DSN:** `AWS.M2.CARDDEMO.SYSTRAN(+1)` — generation data group, LRECL=350. ● [app/jcl/INTCALC.jcl:37-41]

## EXTERNAL-PARMS (JCL Parameter)

- **Role:** Linkage section parameter passed from JCL — provides the date used as a prefix for generated transaction IDs.
- **Defining anchor:** [app/cbl/CBACT04C.cbl:176-178]
- **Fields:**
  - `PARM-LENGTH` (S9(04) COMP) — parameter length. ● [app/cbl/CBACT04C.cbl:177]
  - `PARM-DATE` (X(10)) — date string (e.g. `2022071800` from `PARM='2022071800'`). ● [app/cbl/CBACT04C.cbl:178]
- **JCL source:** `//STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`. ● [app/jcl/INTCALC.jcl:22]

## Entity relationships

```
TRAN-CAT-BAL-RECORD (1) ──── account ID ──── (1) FD-ACCTFILE-REC
    │                                              │
    │ tran-type-CD, tran-cat-CD                    │ ACCT-GROUP-ID
    │                                              │
    └──────► DIS-GROUP-RECORD ◄────────────────────┘
              (lookup by group-ID + type-CD + cat-CD)
              (fallback: 'DEFAULT' group)

FD-ACCTFILE-REC (1) ──── account ID ──── (1) FD-XREFFILE-REC
              │                                  │
              │ ACCT-ID (in desc)                 │ XREF-CARD-NUM
              │                                  │
              └──► FD-TRANFILE-REC ◄──────────────┘
                    (interest transaction output)
                    (TRAN-CARD-NUM from XREF)
```

● [app/cbl/CBACT04C.cbl:194-217, 350-370, 393-413, 416-440, 462-515]

### Relationship summary

- A `TRAN-CAT-BAL-RECORD` belongs to exactly one account (`FD-ACCTFILE-REC` via `TRANCAT-ACCT-ID` = `FD-ACCT-ID`). ● [app/cbl/CBACT04C.cbl:194, 202]
- An `FD-ACCTFILE-REC` has one `ACCT-GROUP-ID` that determines which `DIS-GROUP-RECORD` provides the interest rate. ● [app/cbl/CBACT04C.cbl:210, 213]
- A `DIS-GROUP-RECORD` is looked up by (group-ID, tran-type-CD, tran-cat-CD) with DEFAULT fallback. ● [app/cbl/CBACT04C.cbl:210-213, 436-438]
- An `FD-ACCTFILE-REC` has one `FD-XREFFILE-REC` (via alternate key `FD-XREF-ACCT-ID`). ● [app/cbl/CBACT04C.cbl:204-205]
- For each interest charge, one `FD-TRANFILE-REC` is written, containing the card number from `FD-XREFFILE-REC` and the account ID in the description. ● [app/cbl/CBACT04C.cbl:485-495, 500]
- At each account break, the accumulated `WS-TOTAL-INT` is posted to `ACCT-CURR-BAL` via REWRITE of `FD-ACCTFILE-REC`. ● [app/cbl/CBACT04C.cbl:352, 356]
