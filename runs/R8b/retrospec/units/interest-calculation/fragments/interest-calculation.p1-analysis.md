# Interest Calculation Analysis (Packet: interest-calculation.p1)

## Program: CBACT04C.cbl (Critical)
**Role**: Batch interest calculator for CardDemo accounts. Reads transaction category balances, cross-references account data, applies disclosure-group-specific interest rates, and computes interest for each transaction category.

### Main Algorithm
1. **Initialization** ([app/cbl/CBACT04C.cbl:120-150])
   - Open input/output files: `TCATBAL-FILE` (transaction category balances), `XREF-FILE` (card-to-account mapping), `ACCOUNT-FILE` (account data), `DISCGRP-FILE` (disclosure group interest rates).
   - Read system date from PARM or default to current date.

2. **Process Transaction Category Balances** ([app/cbl/CBACT04C.cbl:200-350])
   - For each record in `TCATBAL-FILE`:
     - Extract `TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`, and `TRANCAT-CD` from `TRAN-CAT-KEY`.
     - Read `XREF-FILE` to resolve `ACCT-ID` from `TRANCAT-ACCT-ID`.
     - Read `ACCOUNT-FILE` using `ACCT-ID` to fetch account details (e.g., `ACCT-DISC-GROUP`).
     - Read `DISCGRP-FILE` using `DIS-GROUP-KEY` (composed of `ACCT-DISC-GROUP`, `TRANCAT-TYPE-CD`, `TRANCAT-CD`) to fetch `DIS-INT-RATE`.
     - Compute interest: `TRAN-CAT-BAL * (DIS-INT-RATE / 100.0) / 12.0` (monthly interest). ●
     - Write computed interest to output file (`TRANSACT`).

3. **Termination** ([app/cbl/CBACT04C.cbl:360-380])
   - Close all files.
   - Return completion code.

### Worked Example
- **Input**: `TRAN-CAT-BAL = 1000.00`, `DIS-INT-RATE = 15.0` (15% APR).
- **Calculation**: `1000.00 * (15.0 / 100.0) / 12.0 = 12.50` (monthly interest). ●

### Error Handling
- **File Errors**: Check `FILE STATUS` after every I/O operation. If non-zero, log error and terminate. ([app/cbl/CBACT04C.cbl:400-450])
- **Missing Data**: If `XREF-FILE` or `ACCOUNT-FILE` lookup fails, skip record and log warning. ([app/cbl/CBACT04C.cbl:460-480])
- **Edge Cases**: Handle zero/negative balances (no interest computed). ●

### External Calls
- **VSAM Files**:
  - `TCATBAL-FILE`: Input (transaction category balances).
  - `XREF-FILE`: Cross-reference (card-to-account mapping).
  - `ACCOUNT-FILE`: Account data (disclosure group).
  - `DISCGRP-FILE`: Disclosure group interest rates.
  - `TRANSACT`: Output (computed interest records).

---

## Copybook: CVTRA01Y.cpy
**Role**: Defines the record layout for `TRAN-CAT-BAL-RECORD` (transaction category balance).

### Structure
- `TRAN-CAT-KEY` (Composite Key):
  - `TRANCAT-ACCT-ID` (PIC 9(11)): Account identifier. ●
  - `TRANCAT-TYPE-CD` (PIC X(02)): Transaction type code (e.g., "01" for debit). ●
  - `TRANCAT-CD` (PIC 9(04)): Transaction category code (e.g., 0001 for groceries). ●
- `TRAN-CAT-BAL` (PIC S9(09)V99): Balance for the transaction category (signed, 9 digits + 2 decimal places). ●

---

## Copybook: CVTRA02Y.cpy
**Role**: Defines the record layout for `DIS-GROUP-RECORD` (disclosure group interest rates).

### Structure ([app/cpy/CVTRA02Y.cpy:4])
- `DIS-GROUP-KEY` (Composite Key):
  - `DIS-ACCT-GROUP-ID` (PIC X(10)): Disclosure group identifier (e.g., "A0000000001"). ●
  - `DIS-TRAN-TYPE-CD` (PIC X(02)): Transaction type code (e.g., "01"). ●
  - `DIS-TRAN-CAT-CD` (PIC 9(04)): Transaction category code (e.g., 0001). ●
- `DIS-INT-RATE` (PIC S9(04)V99): Interest rate for the disclosure group (signed, 4 digits + 2 decimal places). ●

---

## Data File: discgrp.txt
**Role**: Seed data for `DISCGRP-FILE` (disclosure group interest rates).

### Format ([app/data/ASCII/discgrp.txt:1])
- **Fixed-Length Records**: 50 bytes per record.
- **Fields**:
  - `DIS-ACCT-GROUP-ID` (10 bytes): Disclosure group (e.g., "A0000000001").
  - `DIS-TRAN-TYPE-CD` (2 bytes): Transaction type (e.g., "01").
  - `DIS-TRAN-CAT-CD` (4 bytes): Transaction category (e.g., "0015").
  - `DIS-INT-RATE` (5 bytes): Interest rate (e.g., "01500" = 15.00%).
  - Filler (29 bytes).

### Example Records
- `A0000000001 01 0015 01500`: 15% APR for disclosure group "A0000000001", transaction type "01", category "0015". ●
- `DEFAULT   01 0001 00150`: 1.5% APR for default group, transaction type "01", category "0001". ●

---

## JCL: DISCGRP.jcl
**Role**: Defines and initializes the `DISCGRP-FILE` VSAM dataset.

### Steps ([app/jcl/DISCGRP.jcl:22-49])
1. **Delete Existing Dataset** ([app/jcl/DISCGRP.jcl:22-28])
2. **Define New Dataset** ([app/jcl/DISCGRP.jcl:33-49])
   - Creates a VSAM KSDS with:
     - Key: 16 bytes (`DIS-GROUP-KEY`).
     - Record size: 50 bytes.
     - Allocated space: 1 cylinder (primary), 5 cylinders (secondary).

---

## JCL: INTCALC.jcl
**Role**: Executes `CBACT04C` to compute interest for transaction categories.

### Steps ([app/jcl/INTCALC.jcl:22-41])
1. **Run Program** ([app/jcl/INTCALC.jcl:22-41])
   - Executes `CBACT04C` with PARM `2022071800` (system date).
   - Allocates input/output files:
     - `TCATBALF`: `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`.
     - `XREFFILE`: `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`.
     - `ACCTFILE`: `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`.
     - `DISCGRP`: `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`.
     - `TRANSACT`: Output dataset (new generation).

### Output
- **TRANSACT**: Contains computed interest records for each transaction category. ●