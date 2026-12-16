# Analysis of Transaction Posting Programs

## CBTRN01C.cbl
**Role**: ● Reads daily transaction file (`DALYTRAN-FILE`), validates card numbers via cross-reference (`XREF-FILE`), and verifies account existence (`ACCOUNT-FILE`). Does **not** post transactions or update balances. [app/cbl/CBTRN01C.cbl:5]

### Main Algorithm
1. ● Open all input files (`DALYTRAN-FILE`, `CUSTOMER-FILE`, `XREF-FILE`, `CARD-FILE`, `ACCOUNT-FILE`, `TRANSACT-FILE`). [app/cbl/CBTRN01C.cbl:155-162]
2. ● Read `DALYTRAN-FILE` sequentially until EOF. [app/cbl/CBTRN01C.cbl:164-186]
3. ● For each transaction:
   - Extract `DALYTRAN-CARD-NUM` and look up in `XREF-FILE` to get `XREF-ACCT-ID`. [app/cbl/CBTRN01C.cbl:171-172]
   - If found, read `ACCOUNT-FILE` using `XREF-ACCT-ID` to verify account existence. [app/cbl/CBTRN01C.cbl:175-176]
   - If account not found, log error and skip transaction. [app/cbl/CBTRN01C.cbl:177-179]
   - If card not found in `XREF-FILE`, log error and skip transaction. [app/cbl/CBTRN01C.cbl:181-183]
4. ● Close all files and terminate. [app/cbl/CBTRN01C.cbl:188-193]

### Error Handling
- ● File I/O errors (e.g., `DALYTRAN-STATUS ≠ '00'`) trigger program abort via `Z-ABEND-PROGRAM`. [app/cbl/CBTRN01C.cbl:219-222]
- ● Invalid card/account lookups log errors but do **not** abort processing. [app/cbl/CBTRN01C.cbl:177-184]

### External Calls
- ● Reads `XREF-FILE` (card-to-account mapping) and `ACCOUNT-FILE` (account validation). [app/cbl/CBTRN01C.cbl:227-250]
- ● No updates to persistent files (read-only). [app/cbl/CBTRN01C.cbl:155-193]

---

## CBTRN02C.cbl
**Role**: ● Validates and posts transactions from `DALYTRAN-FILE` to `TRANSACT-FILE`, updates account balances (`ACCOUNT-FILE`), and maintains transaction category balances (`TCATBAL-FILE`). Rejects invalid transactions to `DALYREJS-FILE`. [app/cbl/CBTRN02C.cbl:5]

### Main Algorithm
1. ● Open all files (`DALYTRAN-FILE`, `TRANSACT-FILE`, `XREF-FILE`, `DALYREJS-FILE`, `ACCOUNT-FILE`, `TCATBAL-FILE`). [app/cbl/CBTRN02C.cbl:195-200]
2. ● Read `DALYTRAN-FILE` sequentially until EOF. [app/cbl/CBTRN02C.cbl:202-219]
3. ● For each transaction:
   - **Validation** (`1500-VALIDATE-TRAN`):
     - ● Look up `DALYTRAN-CARD-NUM` in `XREF-FILE` to get `XREF-ACCT-ID`. [app/cbl/CBTRN02C.cbl:382-391]
     - ● Read `ACCOUNT-FILE` using `XREF-ACCT-ID` to verify account existence. [app/cbl/CBTRN02C.cbl:394-421]
     - ● Check if transaction amount + current balance exceeds credit limit (`ACCT-CREDIT-LIMIT`). [app/cbl/CBTRN02C.cbl:407-413]
     - ● Check if account expiration date (`ACCT-EXPIRAION-DATE`) is after transaction timestamp (`DALYTRAN-ORIG-TS`). [app/cbl/CBTRN02C.cbl:414-420]
   - **Posting** (`2000-POST-TRANSACTION`):
     - ● Map `DALYTRAN-*` fields to `TRAN-*` fields (e.g., `DALYTRAN-AMT → TRAN-AMT`). [app/cbl/CBTRN02C.cbl:425-438]
     - ● Update `TCATBAL-FILE` with transaction amount by category (`TRAN-CAT-CD`). [app/cbl/CBTRN02C.cbl:440,467-542]
     - ● Update `ACCOUNT-FILE` balances (`ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`). [app/cbl/CBTRN02C.cbl:441,545-559]
     - ● Write transaction to `TRANSACT-FILE`. [app/cbl/CBTRN02C.cbl:442,562-579]
   - **Rejection**: If validation fails, write transaction + reason to `DALYREJS-FILE`. [app/cbl/CBTRN02C.cbl:446-465]
4. ● Close all files, log transaction/reject counts, and terminate. [app/cbl/CBTRN02C.cbl:221-232]

### Key Computations
- ● **Balance Update**: `ACCT-CURR-BAL = ACCT-CURR-BAL + DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:547]
- ● **Cycle Credit/Debit**:
  - If `DALYTRAN-AMT ≥ 0`: `ACCT-CURR-CYC-CREDIT = ACCT-CURR-CYC-CREDIT + DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:549]
  - If `DALYTRAN-AMT < 0`: `ACCT-CURR-CYC-DEBIT = ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:551]
- ● **Category Balance**: `TRAN-CAT-BAL = TRAN-CAT-BAL + DALYTRAN-AMT` (per `TRAN-CAT-CD`). [app/cbl/CBTRN02C.cbl:508,527]

### Error Handling
- ● File I/O errors abort program via `9999-ABEND-PROGRAM`. [app/cbl/CBTRN02C.cbl:247-250]
- ● Validation failures (e.g., invalid card/account, overlimit, expired account) reject transactions to `DALYREJS-FILE` with reason codes. [app/cbl/CBTRN02C.cbl:385-420]
- ● Rejects increment `WS-REJECT-COUNT`; non-zero count sets `RETURN-CODE = 4`. [app/cbl/CBTRN02C.cbl:229-231]

### External Calls
- ● Reads `XREF-FILE` (card-to-account mapping) and `ACCOUNT-FILE` (account validation). [app/cbl/CBTRN02C.cbl:382-421]
- ● Writes to `TRANSACT-FILE` (transaction master), `TCATBAL-FILE` (category balances), and `DALYREJS-FILE` (rejected transactions). [app/cbl/CBTRN02C.cbl:440-579]

---

## COMBTRAN.jcl
**Role**: ● Combines and sorts transaction files (`TRANSACT.BKUP` and `SYSTRAN`) into a single GDG dataset (`TRANSACT.COMBINED(+1)`) for downstream processing. [app/jcl/COMBTRAN.jcl:20-22]

### Steps
1. ● **Sort**: Uses DFSORT to merge `TRANSACT.BKUP(0)` and `SYSTRAN(0)` by `TRAN-ID` (ascending). [app/jcl/COMBTRAN.jcl:22-37]
2. ● **Load**: Uses IDCAMS `REPRO` to copy sorted output to `TRANSACT.COMBINED(+1)`. [app/jcl/COMBTRAN.jcl:41-49]

---

## POSTTRAN.jcl
**Role**: ● Executes `CBTRN02C` to post transactions from `DALYTRAN.PS` to `TRANSACT.VSAM.KSDS`, update account balances, and generate rejects. [app/jcl/POSTTRAN.jcl:20-22]

### File Allocations
- ● `TRANFILE`: `TRANSACT.VSAM.KSDS` (output transaction master). [app/jcl/POSTTRAN.jcl:28-30]
- ● `DALYTRAN`: `DALYTRAN.PS` (input daily transactions). [app/jcl/POSTTRAN.jcl:30-32]
- ● `XREFFILE`: `CARDXREF.VSAM.KSDS` (card-to-account mapping). [app/jcl/POSTTRAN.jcl:32-34]
- ● `DALYREJS`: `DALYREJS(+1)` (output rejects, GDG). [app/jcl/POSTTRAN.jcl:34-38]
- ● `ACCTFILE`: `ACCTDATA.VSAM.KSDS` (account master, updated in-place). [app/jcl/POSTTRAN.jcl:39-40]
- ● `TCATBALF`: `TCATBALF.VSAM.KSDS` (transaction category balances, updated in-place). [app/jcl/POSTTRAN.jcl:41-42]

---

## TRANFILE.jcl
**Role**: ● Defines and initializes the transaction master VSAM file (`TRANSACT.VSAM.KSDS`) and its alternate index (`TRANSACT.VSAM.AIX`) on `TRAN-PROC-TS`. [app/jcl/TRANFILE.jcl:44-45]

### Steps
1. ● **Close CICS Files**: Uses SDSF to close `TRANSACT` and `CXACAIX` in CICS region. [app/jcl/TRANFILE.jcl:22-28]
2. ● **Delete Existing**: Uses IDCAMS to delete existing VSAM cluster and alternate index. [app/jcl/TRANFILE.jcl:32-41]
3. ● **Define Cluster**: Creates `TRANSACT.VSAM.KSDS` with:
   - Key: `TRAN-ID` (16 bytes, offset 0). [app/jcl/TRANFILE.jcl:49-54]
   - Record size: 350 bytes. [app/jcl/TRANFILE.jcl:54]
   - Share options: `2 3` (cross-region/read). [app/jcl/TRANFILE.jcl:55]
4. ● **Load Initial Data**: Uses IDCAMS `REPRO` to load `DALYTRAN.PS.INIT` into `TRANSACT.VSAM.KSDS`. [app/jcl/TRANFILE.jcl:67-75]
5. ● **Define Alternate Index**: Creates `TRANSACT.VSAM.AIX` on `TRAN-PROC-TS` (26 bytes, offset 304). [app/jcl/TRANFILE.jcl:79-91]
6. ● **Define Path**: Links alternate index to base cluster. [app/jcl/TRANFILE.jcl:96-101]
7. ● **Build Index**: Uses IDCAMS `BLDINDEX` to populate alternate index. [app/jcl/TRANFILE.jcl:106-112]
8. ● **Open CICS Files**: Uses SDSF to reopen `TRANSACT` and `CXACAIX` in CICS. [app/jcl/TRANFILE.jcl:116-122]

---

## TRANIDX.jcl
**Role**: ● Recreates the alternate index (`TRANSACT.VSAM.AIX`) and path for the transaction master VSAM file. Used for maintenance or recovery. [app/jcl/TRANIDX.jcl:20-21]

### Steps
1. ● **Define Alternate Index**: Same as `TRANFILE.jcl` (key: `TRAN-PROC-TS`, 26 bytes, offset 304). [app/jcl/TRANIDX.jcl:25-34]
2. ● **Define Path**: Links alternate index to base cluster. [app/jcl/TRANIDX.jcl:42-44]
3. ● **Build Index**: Uses IDCAMS `BLDINDEX` to populate alternate index. [app/jcl/TRANIDX.jcl:52-54]

---

## DALYREJS.jcl
**Role**: ● Defines the GDG base for rejected transactions (`DALYREJS`) with limit 5 and scratch option. [app/jcl/DALYREJS.jcl:24-28]

### Steps
1. ● **Define GDG**: Uses IDCAMS to create `AWS.M2.CARDDEMO.DALYREJS` with `LIMIT(5)` and `SCRATCH`. [app/jcl/DALYREJS.jcl:24-28]