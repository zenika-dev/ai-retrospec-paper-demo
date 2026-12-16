# C4 Container Diagram — CardDemo

```mermaid
C4Container
    title CardDemo - Containers
    Container(cics_app, "CICS Online Application", "COBOL/CICS/BMS", "Pseudo-conversational card management programs")
    Container(batch_app, "Batch Programs", "COBOL/JCL", "Interest accrual, transaction posting, statements, reports")
    ContainerDb(vsam_store, "VSAM KSDS Store", "VSAM", "Accounts, cards, customers, transactions, user security, cross-references, rates")
    ContainerDb(ims_db, "IMS DB", "IMS HIDAM", "Authorization hierarchical database (DBPAUTP0)")
    ContainerDb(db2_db, "DB2", "DB2", "Fraud analytics (AUTHFRDS) and transaction-type reference (TRTYP/TRCAT)")
    Container(mq_q, "MQ Queue", "IBM MQ", "Authorization request/response message queue")
    Container(csd, "CICS Resource Definitions", "CSD", "File, program, transaction, mapset, library, TDQ definitions")
    Container(scheduler, "Job Scheduler", "Control-M / CA7", "Daily and weekly batch job scheduling")
    Rel(cics_app, vsam_store, "reads/writes", "CICS FILE (VSAM KSDS)")
    Rel(cics_app, ims_db, "reads/writes", "DLI")
    Rel(cics_app, db2_db, "reads/writes", "SQL")
    Rel(cics_app, mq_q, "reads/writes", "MQ")
    Rel(cics_app, csd, "uses definitions", "CSD")
    Rel(batch_app, vsam_store, "reads/writes", "JCL DD (VSAM KSDS)")
    Rel(batch_app, scheduler, "executed by", "JCL submission")
    Rel(scheduler, batch_app, "submits jobs", "JCL")
```

## Evidence

- **CICS Online Application** — pseudo-conversational COBOL/CICS programs
  (e.g. `COSGN00C`, `COMEN01C`, `COACTUPC`). ●
  [app/cbl/COSGN00C.cbl:36-37, 98-102] [app/csd/CARDDEMO.CSD:378-387]
- **Batch Programs** — JCL-driven COBOL programs (e.g. `CBACT04C`,
  `CBTRN02C`). ● [app/jcl/INTCALC.jcl:1, 22] [app/jcl/POSTTRAN.jcl:23]
- **VSAM KSDS Store** — files defined in CSD: `ACCTDAT`, `CARDDAT`,
  `CCXREF`, `CUSTDAT`, `TRANSACT`, `USRSEC`, `DISCGRP`, `TCATBALF`. ●
  [app/csd/CARDDEMO.CSD:1-5, 25-36, 37-49, 50-62, 76-87, 88-99]
- **IMS DB** — `DBPAUTP0` HIDAM database. ●
  [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1]
- **DB2** — `AUTHFRDS` table and `TRTYP`/`TRCAT` reference. ●
  [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1]
  [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1]
- **MQ Queue** — authorization request/response. ●
  [app/app-authorization-ims-db2-mq/README.md:56]
- **CICS Resource Definitions** — `CARDDEMO.CSD` with 505 lines of file,
  program, transaction, mapset, library, and TDQ definitions. ●
  [app/csd/CARDDEMO.CSD:1-505]
- **Job Scheduler** — Control-M and CA7 definitions. ●
  [app/scheduler/CardDemo.controlm:1-4] [app/scheduler/CardDemo.ca7:1]
