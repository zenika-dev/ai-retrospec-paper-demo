# C4 Context — CardDemo (AS-IS)

Roles from the authentication-and-session unit: two persisted user types,
`A` (admin) and `U` (user), declared as 88-levels
`CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER` [app/cpy/COCOM01Y.cpy:27-28] and
seeded as 5 admins (`ADMIN001`–`ADMIN005`) + 5 users (`USER0001`–`USER0005`)
in the `USRSEC` KSDS seed [app/jcl/DUSRSECJ.jcl:35-44]. Sign-on (transaction
`CC00`, program `COSGN00C`) discriminates the two and routes to a matching
menu [app/cbl/COSGN00C.cbl:230-240].

Batch work is launched by two schedulers evidenced in the corpus: CA-7
(`JOB=POSTTRAN` [app/scheduler/CardDemo.ca7:70]) and Control-M (jobs
`CLOSEFIL`, `TRANBKP`, `WAITSTEP`, `OPENFIL`, `MNTTRDB2`
[app/scheduler/CardDemo.controlm:4-30]).

`DB2` appears only as an expected timestamp format (`DB2-FORMAT-TS`
[app/cbl/CBACT04C.cbl:151-165]) and a scheduled maintenance job
`MNTTRDB2` [app/scheduler/CardDemo.controlm:27]; no DB2 table, DML or
connectivity is evidenced in the three in-scope units — treat as
○ consumer assumed, not proven. IMS and MQ have **no** evidence in any
in-scope artifact (○ — not included as nodes on that basis).

```mermaid
C4Context
    title CardDemo - System Context
    Person(admin, "Admin (SEC-USR-TYPE A)", "menu COADM01C; role from USRSEC KSDS")
    Person(user, "User (SEC-USR-TYPE U)", "menu COMEN01C; role from USRSEC KSDS")
    System_Ext(ca7, "CA-7 Batch Scheduler", "schedules POSTTRAN")
    System_Ext(ctrlm, "Control-M", "daily/weekly maintenance jobs")
    System_Ext(db2, "DB2 (assumed)", "timestamp format target; MNTTRDB2 job - not proven in scope")
    System(carddemo, "CardDemo", "bank card: sign-on, menus, transaction posting, interest calculation")
    Rel(admin, carddemo, "signs on at CC00, uses admin menu", "3270/CICS BMS")
    Rel(user, carddemo, "signs on at CC00, uses user menu", "3270/CICS BMS")
    Rel(ca7, carddemo, "submits POSTTRAN job", "JCL")
    Rel(ctrlm, carddemo, "runs CLOSEFIL/TRANBKP/WAITSTEP/OPENFIL/MNTTRDB2", "JCL")
    Rel(carddemo, db2, "formats timestamps for (assumed) DB2 consumer", "none proven in scope")
```

- ○ `db2` node: no in-scope evidence of a DB2 region, table or call; kept
  only because the code emits a documented "DB2 format" timestamp
  [app/cbl/CBACT04C.cbl:140] and Control-M owns a `MNTTRDB2` job
  [app/scheduler/CardDemo.controlm:27].
- ○ IMS: no DBD, DL/I call or mention in any in-scope artifact — no node.
- ○ MQ: no queue, channel or mention in any in-scope artifact — no node.
- ◐ Batch input `AWS.M2.CARDDEMO.DALYTRAN.PS` (daily transaction feed) must
  be produced upstream of `POSTTRAN`; the producer is not in the in-scope
  units [app/jcl/POSTTRAN.jcl:30-31].
