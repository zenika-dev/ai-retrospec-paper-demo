# C4 Component Diagram — CardDemo

```mermaid
C4Component
    title CardDemo - Components
    Container_Boundary(cics, "CICS Online Region") {
        Component(cosgn00c, "COSGN00C", "CICS COBOL", "Sign-on screen, credential check, menu dispatch (transid CC00)")
    }
    Container_Boundary(batch, "Batch Jobs") {
        Component(cbact04c, "CBACT04C", "Batch COBOL", "Monthly interest calculation by account group")
        Component(cbtrn01c, "CBTRN01C", "Batch COBOL", "Daily transaction read and display (dead program, no JCL)")
        Component(cbtrn02c, "CBTRN02C", "Batch COBOL", "Daily transaction validation and posting")
        Component(combtran, "COMBTRAN.jcl", "JCL + SORT + IDCAMS", "Combine backup and system transactions, load to transaction master")
    }
    Rel(cosgn00c, cosgn00c, "pseudo-conversational return", "CICS RETURN TRANSID(CC00)")
    Rel(cosgn00c, cbtrn01c, "no direct call", "separate batch program")
    Rel(cbact04c, cbtrn02c, "produces SYSTRAN consumed by COMBTRAN", "GDG hand-off")
    Rel(cbtrn02c, cbact04c, "writes TCATBALF read by CBACT04C", "VSAM KSDS shared file")
    Rel(cbact04c, combtran, "writes SYSTRAN(+1) sorted and REPROd", "GDG → SORT → IDCAMS REPRO")
    Rel(combtran, cbtrn02c, "loads to TRANSACT.VSAM.KSDS written by CBTRN02C", "shared VSAM KSDS")
```

## Component descriptions

### COSGN00C — Sign-on screen handler (CICS)

- **Container:** CICS Online Region
- **Technology:** CICS COBOL, pseudo-conversational
- **Role:** Displays the sign-on screen (BMS map `COSGN0A`,
  mapset `COSGN00`), receives User ID and Password, reads the
  `USRSEC` VSAM file to validate credentials, populates
  `CARDDEMO-COMMAREA` with the authenticated user's identity and
  type, and transfers control (`XCTL`) to `COADM01C` (admin) or
  `COMEN01C` (user menu).
- **Transid:** `CC00`. ● [app/cbl/COSGN00C.cbl:36-39, 211-239],
  [app/csd/CARDDEMO.CSD:378-387].

### CBACT04C — Interest calculation (batch)

- **Container:** Batch Jobs
- **Technology:** Batch COBOL, JCL-submitted (`INTCALC.jcl`)
- **Role:** Reads transaction-category balances sequentially from
  `TCATBALF`, looks up interest rates from `DISCGRP` (with `DEFAULT`
  fallback), computes monthly interest (`WS-MONTHLY-INT =
  (TRAN-CAT-BAL * DIS-INT-RATE) / 1200`), writes interest transaction
  records to `SYSTRAN(+1)`, and updates account balances (`REWRITE`)
  at account breaks.
- **JCL PARM:** Date string (e.g. `2022071800`) used as transaction
  ID prefix. ● [app/cbl/CBACT04C.cbl:5, 464-465, 476-480],
  [app/jcl/INTCALC.jcl:22].

### CBTRN01C — Daily transaction read and display (batch, dead)

- **Container:** Batch Jobs
- **Technology:** Batch COBOL (no JCL in-scope executes it)
- **Role:** Reads daily transactions from `DALYTRAN`, looks up the
  card cross-reference and account, and displays the results. Performs
  no posting, no writing. Opens 6 files but only uses 3. No JCL in
  the in-scope unit executes this program.
- **Status:** Dead code. ● [app/cbl/CBTRN01C.cbl:5, 155-197].

### CBTRN02C — Daily transaction validation and posting (batch)

- **Container:** Batch Jobs
- **Technology:** Batch COBOL, JCL-submitted (`POSTTRAN.jcl`)
- **Role:** Reads daily transactions from `DALYTRAN`, validates each
  (card exists in XREF, account exists, credit limit not exceeded,
  account not expired), posts valid transactions (updates `TCATBALF`
  balance, updates `ACCTFILE` balance and cycle totals, writes
  `TRANFILE` transaction master record), and writes rejected
  transactions to `DALYREJS(+1)` with a validation trailer.
- **Validation reason codes:** 100 (invalid card), 101 (account not
  found), 102 (overlimit), 103 (expired), 109 (account REWRITE
  failed). ● [app/cbl/CBTRN02C.cbl:5, 370-378, 424-579],
  [app/jcl/POSTTRAN.jcl:23].

### COMBTRAN.jcl — Combine transactions (JCL utility)

- **Container:** Batch Jobs
- **Technology:** JCL with `PGM=SORT` and `PGM=IDCAMS`
- **Role:** Sorts backup transactions (`TRANSACT.BKUP(0)`) and
  system-generated transactions (`SYSTRAN(0)`) by `TRAN-ID`
  ascending, then REPROs the combined file into the transaction
  master VSAM KSDS (`TRANSACT.VSAM.KSDS`).
- **Relationship to CBACT04C:** Consumes the `SYSTRAN` GDG that
  `CBACT04C` writes. ● [app/jcl/COMBTRAN.jcl:22-49].

## Inter-component data flow

```
CBTRN02C ─── writes TCATBALF ───► CBACT04C (reads sequentially)
CBTRN02C ─── writes ACCTFILE ───► CBACT04C (reads + rewrites)
CBACT04C ─── writes SYSTRAN(+1) ───► COMBTRAN.jcl (SORT + REPRO to TRANSACT.VSAM.KSDS)
CBTRN02C ─── writes TRANFILE (TRANSACT.VSAM.KSDS) ───► (transaction-inquiry unit reads)
```

● [app/cbl/CBTRN02C.cbl:440-442, 547-551, 562-579], ●
[app/cbl/CBACT04C.cbl:182-222, 462-515], ●
[app/jcl/COMBTRAN.jcl:22-49].
