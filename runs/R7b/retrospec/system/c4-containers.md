# C4 Container Diagram — CardDemo

```mermaid
C4Container
    title CardDemo - Containers
    Container(cics, "CICS Online Region", "CICS TS + COBOL", "Pseudo-conversational sign-on and menu navigation")
    Container(batch, "Batch Jobs", "JCL + COBOL", "Interest calculation and transaction posting")
    ContainerDb(usrsec, "User Security", "VSAM KSDS", "AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS, 80-byte records, key=USR-ID")
    ContainerDb(acctdat, "Account Master", "VSAM KSDS", "AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS, 300-byte records, key=ACCT-ID")
    ContainerDb(cardxref, "Card Cross-Ref", "VSAM KSDS", "AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS, 50-byte records, key=CARD-NUM + alt ACCT-ID")
    ContainerDb(tcatbal, "Category Balance", "VSAM KSDS", "AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS, 50-byte records, key=ACCT-ID+TYPE+CAT")
    ContainerDb(discgrp, "Disclosure Group", "VSAM KSDS", "AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS, 50-byte records, key=GROUP+TYPE+CAT")
    ContainerDb(tranmaster, "Transaction Master", "VSAM KSDS", "AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS, 350-byte records, key=TRAN-ID + alt PROC-TS")
    ContainerDb(dalytran, "Daily Transaction Feed", "Sequential PS", "AWS.M2.CARDDEMO.DALYTRAN.PS, 350-byte records")
    ContainerDb(systran, "System Transactions GDG", "GDG", "AWS.M2.CARDDEMO.SYSTRAN(+1), 350-byte records, append-only")
    ContainerDb(dalyrejs, "Daily Rejects GDG", "GDG", "AWS.M2.CARDDEMO.DALYREJS(+1), 430-byte records, LIMIT 5")
    Rel(cics, usrsec, "reads credentials", "CICS READ by USR-ID")
    Rel(batch, dalytran, "reads daily transactions", "sequential read")
    Rel(batch, cardxref, "reads card-to-account mapping", "VSAM random read")
    Rel(batch, acctdat, "reads/writes account records", "VSAM I-O (READ + REWRITE)")
    Rel(batch, tcatbal, "reads/writes category balances", "VSAM I-O (READ + WRITE/REWRITE)")
    Rel(batch, discgrp, "reads interest rates", "VSAM random read")
    Rel(batch, tranmaster, "writes posted transactions", "VSAM WRITE")
    Rel(batch, systran, "writes interest transactions", "sequential WRITE (GDG +1)")
    Rel(batch, dalyrejs, "writes rejected transactions", "sequential WRITE (GDG +1)")
```

## Container descriptions

### CICS Online Region

- **Technology:** CICS Transaction Server, COBOL pseudo-conversational
  programs, BMS mapsets.
- **In-scope program:** `COSGN00C` (transid `CC00`) — sign-on screen,
  credential check, dispatch to menu.
- **Access:** CICS `EXEC CICS READ` for VSAM files, `EXEC CICS XCTL`
  for inter-program transfer, `EXEC CICS RETURN TRANSID` for
  pseudo-conversational state. ● [app/cbl/COSGN00C.cbl:36-39, 98-102,
  211-239].

### Batch Jobs

- **Technology:** JCL-submitted COBOL programs, IDCAMS utilities
  (DEFINE, REPRO, DELETE), SORT.
- **In-scope programs:** `CBACT04C` (JCL `INTCALC`), `CBTRN01C` (no
  JCL, dead program), `CBTRN02C` (JCL `POSTTRAN`).
- **Access:** COBOL `OPEN`/`READ`/`WRITE`/`REWRITE`/`CLOSE` with file
  status checking; ABEND via `CEE3ABD` on error. ●
  [app/jcl/INTCALC.jcl:22-41, app/jcl/POSTTRAN.jcl:23-42].

### VSAM KSDS stores

All VSAM files are defined as KSDS (INDEXED) with fixed-length records.
CICS file definitions are in `CARDDEMO.CSD`; batch access uses JCL DD
allocations with `DISP=SHR`. ● [app/csd/CARDDEMO.CSD:1-99].

### Sequential files and GDGs

- `DALYTRAN.PS` — input flat file (LRECL=350). ●
  [app/jcl/POSTTRAN.jcl:30-31].
- `SYSTRAN(+1)` — generation data group for system-generated
  transactions (interest charges), LRECL=350, written by `CBACT04C`,
  consumed by `COMBTRAN.jcl`. ● [app/jcl/INTCALC.jcl:37-41].
- `DALYREJS(+1)` — generation data group for rejected transactions,
  LRECL=430, LIMIT 5, written by `CBTRN02C`. ●
  [app/jcl/POSTTRAN.jcl:34-38, app/jcl/DALYREJS.jcl:25-27].
