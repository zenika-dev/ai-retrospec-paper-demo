# CardDemo - C4 Level 2: Containers

Glyphs: `●` confirmed · `◐` inferred · `○` gap. A "container" here is a deployable/runnable unit as the source shows it: the CICS region, the batch job chains, the VSAM clusters, the sequential/GDG hand-off datasets, and the optional extension stores.

```mermaid
C4Container
    title CardDemo - Containers
    Person(admin, "Administrator", "SEC-USR-TYPE A")
    Person(user, "Standard user", "SEC-USR-TYPE U")
    System_Ext(scheduler, "Batch scheduler", "CA7 or Control-M")
    System_Ext(feed, "Daily transaction feed", "producer unknown")
    Container(cics, "CICS region CICSAWSA", "CICS TS, COBOL, BMS 3270", "Pseudo-conversational online programs CO*C, commarea COCOM01Y, CSD group CARDDEMO")
    Container(batch, "Batch job chains", "JCL, COBOL CB*, DFSORT, IDCAMS, SDSF", "POSTTRAN, INTCALC, COMBTRAN, TRANBKP, TRANFILE, DISCGRP, reports and statements")
    Container(cemt, "CLOSEFIL and OPENFIL", "JCL SDSF MODIFY", "CEMT SET FIL CLO and OPE for TRANSACT CCXREF ACCTDAT CXACAIX USRSEC")
    Container(intrdr, "TD queue JOBS to internal reader", "CICS TDQUEUE EXTRA, DDNAME INREADER", "JCL submitted from CORPT00C")
    ContainerDb(vsam, "Core VSAM KSDS", "VSAM KSDS with AIX, SHAREOPTIONS 2 3", "ACCTDATA, CARDDATA, CARDXREF, CUSTDATA, TRANSACT, USRSEC")
    ContainerDb(vsam_batch, "Batch-only VSAM KSDS", "VSAM KSDS, no CICS FILE", "TCATBALF category balances, DISCGRP rates, TRANTYPE, TRANCATG")
    ContainerDb(gdg, "GDG and sequential hand-offs", "QSAM, LIMIT 5", "DALYTRAN.PS, DALYREJS, SYSTRAN, TRANSACT.BKUP, TRANSACT.COMBINED, TRANSACT.DALY")
    ContainerDb(ext_db, "Extension stores", "DB2, IMS DB, MQ", "TRANSACTION_TYPE tables, pending authorizations, MQ queues - optional modules")
    Rel(admin, cics, "3270 sign-on CC00 then admin menu CA00", "BMS")
    Rel(user, cics, "3270 sign-on CC00 then user menu CM00", "BMS")
    Rel(cics, vsam, "READ READ UPDATE REWRITE WRITE DELETE STARTBR", "CICS file control")
    Rel(cics, intrdr, "WRITEQ TD JOBS", "CICS TD")
    Rel(intrdr, batch, "submits report JCL", "internal reader")
    Rel(scheduler, cemt, "first and last job of every chain", "JCL")
    Rel(scheduler, batch, "triggers POSTTRAN INTCALC COMBTRAN TRANBKP", "JCL")
    Rel(cemt, cics, "MODIFY CICSAWSA CEMT SET FIL", "SDSF console")
    Rel(feed, gdg, "delivers DALYTRAN.PS", "dataset")
    Rel(batch, vsam, "OPEN I-O OUTPUT INPUT, IDCAMS REPRO DELETE DEFINE", "COBOL VSAM and IDCAMS")
    Rel(batch, vsam_batch, "OPEN I-O INPUT, IDCAMS REPRO", "COBOL VSAM and IDCAMS")
    Rel(batch, gdg, "reads generation 0, writes generation plus 1", "QSAM GDG")
    Rel(cics, ext_db, "XCTL to COPAUS0C when present; COTRTUPC static SQL", "CICS XCTL, DB2, DLI, MQ")
```

## Evidence table

| Container / relation | Evidence | Grade |
|---|---|---|
| `cics` (region `CICSAWSA`) | Region name in the MODIFY commands [app/jcl/CLOSEFIL.jcl:26-30]; CSD group `CARDDEMO` with FILE/MAPSET/PROGRAM/TRANSACTION definitions [app/csd/CARDDEMO.CSD:1-2] [app/csd/CARDDEMO.CSD:100] [app/csd/CARDDEMO.CSD:173] [app/csd/CARDDEMO.CSD:306]; pseudo-conversation `RETURN TRANSID ... COMMAREA` [app/cbl/COSGN00C.cbl:98-102] | ● |
| `batch` | `EXEC PGM=CBTRN02C` [app/jcl/POSTTRAN.jcl:23]; `EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22]; SORT + REPRO [app/jcl/COMBTRAN.jcl:22-49]; `PROC=REPROC` [app/jcl/TRANBKP.jcl:23-24]; `CBSTM03A` [app/jcl/CREASTMT.JCL:79]; `CBTRN03C` [app/jcl/TRANREPT.jcl:59] | ● |
| `cemt` | `EXEC PGM=SDSF` with `/F CICSAWSA,'CEMT SET FIL(...) CLO'` / `OPE` [app/jcl/CLOSEFIL.jcl:22-30] [app/jcl/OPENFIL.jcl:22-30] | ● |
| `intrdr` | `DEFINE TDQUEUE(JOBS) ... TYPE(EXTRA) DDNAME(INREADER) TYPEFILE(OUTPUT)` [app/csd/CARDDEMO.CSD:499-503]; `EXEC CICS WRITEQ TD QUEUE ('JOBS')` [app/cbl/CORPT00C.cbl:517-522] | ● definition and write; ◐ that `INREADER` is allocated to `SYSOUT=(,INTRDR)` in the region JCL (region startup JCL not in repo) |
| `vsam` (core) | `DEFINE FILE` for `ACCTDAT`, `CARDAIX`, `CARDDAT`, `CCXREF`, `CUSTDAT`, `CXACAIX`, `TRANSACT`, `USRSEC` [app/csd/CARDDEMO.CSD:1-2] [app/csd/CARDDEMO.CSD:13-14] [app/csd/CARDDEMO.CSD:25-26] [app/csd/CARDDEMO.CSD:37-39] [app/csd/CARDDEMO.CSD:50-52] [app/csd/CARDDEMO.CSD:63-65] [app/csd/CARDDEMO.CSD:76-77] [app/csd/CARDDEMO.CSD:88-89]; `SHAREOPTIONS(2 3)` [app/jcl/ACCTFILE.jcl:42] [app/jcl/TRANFILE.jcl:55] | ● |
| `vsam_batch` | `TCATBALF.VSAM.KSDS` `KEYS(17 0)`, `DISCGRP.VSAM.KSDS` `KEYS(16 0)`, `TRANTYPE` `KEYS(2 0)`, `TRANCATG` `KEYS(6 0)`; none has a CSD `DEFINE FILE` (grep) [app/jcl/TCATBALF.jcl:36-42] [app/jcl/DISCGRP.jcl:33-49] [app/jcl/TRANTYPE.jcl:36-42] [app/jcl/TRANCATG.jcl:36-42] | ● |
| `gdg` | GDG bases `LIMIT(5)` [app/jcl/DEFGDGB.jcl:24-56] [app/jcl/DALYREJS.jcl:24-28]; `DALYTRAN.PS` input [app/jcl/POSTTRAN.jcl:30-31]; `SYSTRAN(+1)` [app/jcl/INTCALC.jcl:37-41]; `TRANSACT.BKUP(0)` + `SYSTRAN(0)` -> `COMBINED(+1)` [app/jcl/COMBTRAN.jcl:23-37] | ● |
| `ext_db` | DB2 static SQL `UPDATE CARDDEMO.TRANSACTION_TYPE` [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545]; `EXEC DLI` and `MQGET`/`MQPUT1` [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400] [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758] [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:913]; MQ over VSAM module [app/app-vsam-mq/README.md:8] | ◐ out-of-scope units, API-level grep only |
| Rel `cics -> vsam` | `EXEC CICS READ DATASET('USRSEC')` [app/cbl/COSGN00C.cbl:211-219]; `READ ... UPDATE` + `REWRITE` [app/cbl/COBIL00C.cbl:345-351] [app/cbl/COBIL00C.cbl:379]; `WRITE` [app/cbl/COTRN02C.cbl:713]; `DELETE` [app/cbl/COUSR03C.cbl:307]; `STARTBR`/`READPREV` [app/cbl/COBIL00C.cbl:443] [app/cbl/COBIL00C.cbl:474] | ● |
| Rel `scheduler -> cemt / batch` | Every chain begins with `CLOSEFIL` and ends with `WAITSTEP` then `OPENFIL` [app/scheduler/CardDemo.ca7:18] [app/scheduler/CardDemo.ca7:97] [app/scheduler/CardDemo.ca7:124] [app/scheduler/CardDemo.controlm:3-25] [app/scheduler/CardDemo.controlm:64-92] | ● |
| Rel `batch -> vsam` | `OPEN OUTPUT TRANSACT-FILE`, `OPEN I-O ACCOUNT-FILE` [app/cbl/CBTRN02C.cbl:256] [app/cbl/CBTRN02C.cbl:311]; IDCAMS DELETE/DEFINE/REPRO [app/jcl/TRANFILE.jcl:32-75] [app/jcl/TRANBKP.jcl:37-67] | ● |
| Rel `batch -> vsam_batch` | `OPEN I-O TCATBAL-FILE` [app/cbl/CBTRN02C.cbl:329]; `OPEN INPUT TCATBAL-FILE`, `OPEN INPUT DISCGRP-FILE` [app/cbl/CBACT04C.cbl:236] [app/cbl/CBACT04C.cbl:272] | ● |
| Rel `cics -> ext_db` | `INQUIRE PROGRAM` then `XCTL` to `COPAUS0C` [app/cbl/COMEN01C.cbl:147-159]; admin option `COTRTLIC` [app/cpy/COADM02Y.cpy:45-49] | ● for the XCTL guard; ◐ for the stores behind it |

Sizing, region count, RLS, and RACF profiles are ○ (not in the repository). `RLSACCESS(NO)` and `JOURNAL(NO)` on every core FILE are ● [app/csd/CARDDEMO.CSD:2] [app/csd/CARDDEMO.CSD:7-8].
