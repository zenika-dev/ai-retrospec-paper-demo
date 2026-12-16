# C4 Context Diagram — CardDemo

```mermaid
C4Context
    title CardDemo - System Context
    Person(admin, "Admin Operator", "CICS sign-on with admin role (SEC-USR-TYPE = 'A')")
    Person(user, "User Operator", "CICS sign-on with regular role (SEC-USR-TYPE = 'U')")
    System(sys, "CardDemo", "CICS card management and banking demo application")
    System_Ext(ca7, "CA7 Scheduler", "Batch job scheduling")
    System_Ext(controlm, "Control-M Scheduler", "Batch job scheduling")
    System_Ext(mq, "MQ Queue", "Authorization request/response messages")
    System_Ext(ims, "IMS DB", "Authorization hierarchical database (HIDAM)")
    System_Ext(db2, "DB2", "Fraud analytics and transaction-type reference data")
    Rel(admin, sys, "signs on, manages users", "CICS 3270 terminal")
    Rel(user, sys, "signs on, manages cards/accounts/transactions", "CICS 3270 terminal")
    Rel(ca7, sys, "submits batch jobs", "JCL")
    Rel(controlm, sys, "submits batch jobs", "JCL")
    Rel(sys, mq, "reads/writes authorization messages", "MQ")
    Rel(sys, ims, "reads/writes authorization data", "DLI")
    Rel(sys, db2, "reads/writes fraud and reference data", "SQL")
```

## Evidence

- **Admin Operator** — role from `SEC-USR-TYPE = 'A'`, routed to `COADM01C`.
  ● [app/cbl/COSGN00C.cbl:230-234] [app/cpy/CSUSR01Y.cpy:22]
- **User Operator** — role from `SEC-USR-TYPE = 'U'`, routed to `COMEN01C`.
  ● [app/cbl/COSGN00C.cbl:235-239] [app/cpy/CSUSR01Y.cpy:22]
- **CA7 Scheduler** — `app/scheduler/CardDemo.ca7` defines batch job
  schedules. ● [app/scheduler/CardDemo.ca7:1]
- **Control-M Scheduler** — `app/scheduler/CardDemo.controlm` defines daily
  and weekly job folders. ● [app/scheduler/CardDemo.controlm:1-4]
- **MQ Queue** — authorization extension uses MQ for request/response.
  ● [app/app-authorization-ims-db2-mq/README.md:56]
- **IMS DB** — HIDAM database `DBPAUTP0` for authorization storage.
  ● [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1]
- **DB2** — `AUTHFRDS` table for fraud analytics, `TRTYP`/`TRCAT` for
  transaction-type reference. ●
  [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1]
  [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1]
- **CICS 3270 terminal** — BMS map-based interaction.
  ● [app/bms/COSGN00.bms:19-25]
