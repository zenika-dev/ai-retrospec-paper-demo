# C4 Containers — CardDemo (AS-IS)

Container set from the three in-scope units: a CICS online region (sign-on +
menus, BMS/3270), a batch TSO region running the COBOL processors, the JCL +
scheduler plane, and the VSAM/flat-file storage.

```mermaid
C4Container
    title CardDemo - Containers
    Container(cics, "CICS Online Region", "CICS/COBOL BMS 3270", "sign-on CC00 (COSGN00C), menus COADM01C/COMEN01C; CICS files USRSEC, TRANSACT, CXACAIX")
    Container(batch, "Batch Processors", "COBOL + JCL on TSO/E", "CBTRN02C posting, CBTRN01C verification, CBACT04C interest accrual; SORT/IDCAMS steps")
    Container(sched, "Scheduler Plane", "CA-7 + Control-M", "posts the jobs: POSTTRAN (CA-7), CLOSEFIL/TRANBKP/WAITSTEP/OPENFIL/MNTTRDB2 (Control-M)")
    ContainerDb(vsam, "VSAM KSDS Stores", "VSAM KSDS/ESDS on vol AWSHJ1", "USRSEC, CARDXREF, ACCTDATA, TCATBALF, DISCGRP, TRANSACT KSDS + AIX")
    ContainerDb(datsets, "Flat PS / GDG Files", "sequential VSAM-free datasets", "DALYTRAN.PS input, SYSTRAN(+1) interest output, DALYREJS(+1) rejects, TRANSACT.BKUP/COMBINED")
    Rel(sched, batch, "submits jobs", "JCL")
    Rel(cics, vsam, "reads USRSEC credential row", "CICS READ")
    Rel(batch, vsam, "reads/rewrites XREF, ACCT, TCATBAL, DISCGRP; writes TRANSACT", "COBOL FILE-CONTROL")
    Rel(batch, datsets, "reads DALYTRAN.PS; writes SYSTRAN, DALYREJS", "RECFM=FB / GDG")
```

Evidence:

- CICS online region: transaction `CC00` + BMS map `COSGN0A`
  [app/bms/COSGN00.bms:26], `CICS READ DATASET('USRSEC')`
  [app/cbl/COSGN00C.cbl:211-219], menu `XCTL` to `COADM01C`/`COMEN01C`
  [app/cbl/COSGN00C.cbl:231-239]; CICS files `TRANSACT`/`CXACAIX` closed via
  `CEMT SET FIL` during maintenance [app/jcl/TRANFILE.jcl:26-27].
- Batch processors: `EXEC PGM=CBTRN02C` in `POSTTRAN` [app/jcl/POSTTRAN.jcl:23];
  `CBTRN01C` verification pass [app/cbl/CBTRN01C.cbl:164-186]; interest
  program `CBACT04C` fed by `INTCALC` JCL [app/jcl/INTCALC.jcl:27-41].
- Scheduler plane: CA-7 definition `JOB=POSTTRAN SCHID=030`
  [app/scheduler/CardDemo.ca7:70]; Control-M job definitions
  [app/scheduler/CardDemo.controlm:4-30].
- VSAM stores: cluster definitions `KEYS(8 0)` USRSEC
  [app/jcl/DUSRSECJ.jcl:58-73]; `KEYS(16 0)` TRANSACT
  [app/jcl/TRANFILE.jcl:46-62]; AIX `KEYS(26 304) NONUNIQUEKEY`
  [app/jcl/TRANFILE.jcl:79-112]; TCATBALF/DISCGRP/CARDXREF/ACCTDATA DDs in
  [app/jcl/INTCALC.jcl:27-36] and [app/jcl/POSTTRAN.jcl:33-42].
- Flat/GDG: `DALYTRAN.PS` [app/jcl/POSTTRAN.jcl:30-31], `SYSTRAN(+1)`
  [app/jcl/INTCALC.jcl:37-41], `DALYREJS` GDG `LIMIT(5)`
  [app/jcl/DALYREJS.jcl:24-28], `TRANSACT.BKUP(0)`/`SYSTRAN(0)`/`COMBINED(+1)`
  [app/jcl/COMBTRAN.jcl:24-44].

Notes:

- ○ DB2/IMS/MQ containers: not evidenced as containers in the three in-scope
  units (DB2 appears only as a timestamp-format assumption and the
  `MNTTRDB2` scheduler job) — not drawn.
- ◐ The CICS region beyond sign-on (menu and inquiry screens) is outside the
  in-scope units; only `COSGN00C` is read in evidence.
