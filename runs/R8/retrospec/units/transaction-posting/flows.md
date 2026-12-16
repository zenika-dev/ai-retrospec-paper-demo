# Flow Observations for Transaction Posting

## End-to-End Transaction Posting Flow

### Trigger
- ● **Daily Batch Job**: `POSTTRAN.jcl` executes `CBTRN02C` to process `DALYTRAN-FILE`. [app/jcl/POSTTRAN.jcl:23]

### Steps
1. **File Initialization**
   - ● `CBTRN02C` opens:
     - `DALYTRAN-FILE` (input daily transactions). [app/cbl/CBTRN02C.cbl:195]
     - `TRANSACT-FILE` (output transaction master, VSAM). [app/cbl/CBTRN02C.cbl:196]
     - `XREF-FILE` (card-to-account mapping, VSAM). [app/cbl/CBTRN02C.cbl:197]
     - `DALYREJS-FILE` (output rejects, GDG). [app/cbl/CBTRN02C.cbl:198]
     - `ACCOUNT-FILE` (account master, VSAM, I/O). [app/cbl/CBTRN02C.cbl:199]
     - `TCATBAL-FILE` (transaction category balances, VSAM, I/O). [app/cbl/CBTRN02C.cbl:200]

2. **Transaction Processing Loop**
   - ● Read `DALYTRAN-FILE` sequentially until EOF. [app/cbl/CBTRN02C.cbl:202-219]
   - For each transaction:
     a. **Validation** (`1500-VALIDATE-TRAN`):
        - ● Look up `DALYTRAN-CARD-NUM` in `XREF-FILE` to get `XREF-ACCT-ID`. [app/cbl/CBTRN02C.cbl:382-391]
        - ● Read `ACCOUNT-FILE` using `XREF-ACCT-ID` to verify account existence. [app/cbl/CBTRN02C.cbl:394-421]
        - ● Check if `DALYTRAN-AMT + ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT ≤ ACCT-CREDIT-LIMIT`. [app/cbl/CBTRN02C.cbl:403-413]
        - ● Check if `ACCT-EXPIRAION-DATE ≥ DALYTRAN-ORIG-TS(1:10)`. [app/cbl/CBTRN02C.cbl:414-420]
     b. **Posting** (`2000-POST-TRANSACTION`):
        - ● Map `DALYTRAN-*` fields to `TRAN-*` fields. [app/cbl/CBTRN02C.cbl:425-438]
        - ● Update `TCATBAL-FILE`:
          - If record exists: `TRAN-CAT-BAL = TRAN-CAT-BAL + DALYTRAN-AMT`. [app/cbl/CBTRN02C.cbl:527]
          - If record does not exist: Create new record with `TRAN-CAT-BAL = DALYTRAN-AMT`. [app/cbl/CBTRN02C.cbl:508]
        - ● Update `ACCOUNT-FILE`:
          - `ACCT-CURR-BAL = ACCT-CURR-BAL + DALYTRAN-AMT`. [app/cbl/CBTRN02C.cbl:547]
          - If `DALYTRAN-AMT ≥ 0`: `ACCT-CURR-CYC-CREDIT = ACCT-CURR-CYC-CREDIT + DALYTRAN-AMT`. [app/cbl/CBTRN02C.cbl:549]
          - If `DALYTRAN-AMT < 0`: `ACCT-CURR-CYC-DEBIT = ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT`. [app/cbl/CBTRN02C.cbl:551]
        - ● Write transaction to `TRANSACT-FILE`. [app/cbl/CBTRN02C.cbl:564]
     c. **Rejection**: If validation fails, write transaction + reason to `DALYREJS-FILE`. [app/cbl/CBTRN02C.cbl:446-465]

3. **Termination**
   - ● Close all files. [app/cbl/CBTRN02C.cbl:221-226]
   - ● Log transaction/reject counts. [app/cbl/CBTRN02C.cbl:227-228]
   - ● Set `RETURN-CODE = 4` if rejects exist. [app/cbl/CBTRN02C.cbl:229-231]

---

## Mermaid Flowchart (Critical Path)
```mermaid
flowchart TD
    A([POSTTRAN.jcl triggers CBTRN02C]) --> B[Open Files]
    B --> C[Read DALYTRAN-FILE]
    C -->|EOF| D([Close Files & Terminate])
    C -->|Transaction| E[Validate Transaction]
    E -->|Success| F[Post Transaction]
    F --> G[Update TCATBAL-FILE]
    G --> H[Update ACCOUNT-FILE]
    H --> I[Write to TRANSACT-FILE]
    I --> C
    E -->|Failure| J[Write to DALYREJS-FILE]
    J --> C
```

---

## File Flows

### Inputs
| File               | Source                          | Format       | Access      | Program          |
|--------------------|---------------------------------|--------------|-------------|------------------|
| `DALYTRAN-FILE`    | `AWS.M2.CARDDEMO.DALYTRAN.PS`   | Sequential   | Read        | `CBTRN01C`, `CBTRN02C` |
| `XREF-FILE`        | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | VSAM KSDS | Read        | `CBTRN01C`, `CBTRN02C` |
| `ACCOUNT-FILE`     | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | VSAM KSDS | Read/Write  | `CBTRN01C`, `CBTRN02C` |

### Outputs
| File               | Destination                     | Format       | Access      | Program          |
|--------------------|---------------------------------|--------------|-------------|------------------|
| `TRANSACT-FILE`    | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | VSAM KSDS | Write       | `CBTRN02C`        |
| `DALYREJS-FILE`    | `AWS.M2.CARDDEMO.DALYREJS(+1)`  | Sequential   | Write       | `CBTRN02C`        |
| `TCATBAL-FILE`     | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | VSAM KSDS | Read/Write  | `CBTRN02C`        |

---

## Cross-Program Flows

### CBTRN01C → CBTRN02C
- ● `CBTRN01C` validates card/account existence but does **not** post transactions. [app/cbl/CBTRN01C.cbl:5]
- ● `CBTRN02C` performs full validation and posts transactions. [app/cbl/CBTRN02C.cbl:5]
- **Handoff**: `DALYTRAN-FILE` is passed from `CBTRN01C` (if run) to `CBTRN02C`. [app/jcl/POSTTRAN.jcl:30-32]

### COMBTRAN.jcl → POSTTRAN.jcl
- ● `COMBTRAN.jcl` merges `TRANSACT.BKUP` and `SYSTRAN` into `TRANSACT.COMBINED(+1)`. [app/jcl/COMBTRAN.jcl:22-37]
- ● `POSTTRAN.jcl` processes `DALYTRAN.PS` (not `TRANSACT.COMBINED`). ◐ No direct flow observed; may feed into downstream processes. [app/jcl/POSTTRAN.jcl:30-32]

### TRANFILE.jcl → POSTTRAN.jcl
- ● `TRANFILE.jcl` defines/initializes `TRANSACT.VSAM.KSDS` and its alternate index. [app/jcl/TRANFILE.jcl:44-122]
- ● `POSTTRAN.jcl` writes to `TRANSACT.VSAM.KSDS`. [app/jcl/POSTTRAN.jcl:28-30]
- **Handoff**: `TRANFILE.jcl` creates the VSAM file; `POSTTRAN.jcl` populates it. [app/jcl/TRANFILE.jcl:67-75] → [app/jcl/POSTTRAN.jcl:28-30]

---

## Error Handling Flows

### Reject Flow
1. ● Validation fails in `CBTRN02C` (`1500-VALIDATE-TRAN`). [app/cbl/CBTRN02C.cbl:370-422]
2. ● Transaction + reason written to `DALYREJS-FILE`. [app/cbl/CBTRN02C.cbl:446-465]
3. ● `WS-REJECT-COUNT` incremented. [app/cbl/CBTRN02C.cbl:214]
4. ● If rejects exist, `RETURN-CODE = 4`. [app/cbl/CBTRN02C.cbl:229-231]

### Abort Flow
- ● File I/O errors (e.g., `DALYTRAN-STATUS ≠ '00'`) trigger `9999-ABEND-PROGRAM`. [app/cbl/CBTRN02C.cbl:247-250]
- ● Calls `CEE3ABD` to terminate with abend code `999`. [app/cbl/CBTRN02C.cbl:654-656]