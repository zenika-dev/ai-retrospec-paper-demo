# CardDemo - C4 Level 1: System Context

Glyphs: `●` confirmed · `◐` inferred · `○` gap. Actors are taken only from evidence: the persisted user type (`SEC-USR-TYPE` `'A'` / `'U'`), the batch schedulers, the operators who submit unscheduled JCL, and external feeds whose files provably arrive from outside the repository. No persona is invented; where an external party is only a dataset with an unknown producer it is graded `○`.

```mermaid
C4Context
    title CardDemo - System Context
    Person(admin, "Administrator", "SEC-USR-TYPE A: signs on, routed to admin menu COADM01C")
    Person(user, "Standard user", "SEC-USR-TYPE U: signs on, routed to user menu COMEN01C")
    Person(operator, "Operator", "submits unscheduled JCL: TRANFILE, DUSRSECJ, DISCGRP loads")
    System_Ext(scheduler, "Batch scheduler", "CA7 and Control-M definitions drive CLOSEFIL, POSTTRAN, INTCALC, COMBTRAN, OPENFIL")
    System_Ext(feed, "Daily transaction feed", "AWS.M2.CARDDEMO.DALYTRAN.PS - producer not in repository")
    System_Ext(branch, "Branch migration counterpart", "consumer of CBEXPORT output and producer of CBIMPORT input")
    System_Ext(ext_authz, "Authorization extension", "IMS DB2 MQ module app-authorization-ims-db2-mq, optional")
    System(carddemo, "CardDemo", "Credit card account servicing: CICS 3270 online plus VSAM batch chains")
    Rel(admin, carddemo, "signs on and maintains users", "3270 BMS transaction CC00")
    Rel(user, carddemo, "signs on, views and updates accounts cards transactions, pays bills", "3270 BMS transaction CC00")
    Rel(operator, carddemo, "submits definition and reload jobs", "JCL")
    Rel(scheduler, carddemo, "triggers batch chains and CEMT close open", "JCL via CA7 or Control-M")
    Rel(feed, carddemo, "supplies daily transactions", "sequential dataset LRECL 350")
    Rel(carddemo, branch, "exports and imports customer corpus", "EXPORT.DATA KSDS")
    Rel(carddemo, ext_authz, "menu option 11 XCTL when program present", "CICS XCTL")
```

## Evidence table

| Element | Evidence | Grade |
|---|---|---|
| `admin` (Administrator) | User type `'A'` from `SEC-USR-TYPE` -> `CDEMO-USRTYP-ADMIN VALUE 'A'`; routed to `COADM01C` [app/cpy/CSUSR01Y.cpy:22] [app/cpy/COCOM01Y.cpy:26-28] [app/cbl/COSGN00C.cbl:230-234]; seed admins `ADMIN001`..`ADMIN005` [app/jcl/DUSRSECJ.jcl:35-39] | ● |
| `user` (Standard user) | `CDEMO-USRTYP-USER VALUE 'U'`; every non-`'A'` type routed to `COMEN01C` [app/cpy/COCOM01Y.cpy:28] [app/cbl/COSGN00C.cbl:236-239]; seed users `USER0001`..`USER0005` [app/jcl/DUSRSECJ.jcl:40-44]; admin-only menu options refused to `'U'` [app/cbl/COMEN01C.cbl:136-141] | ● |
| `operator` | Jobs with no scheduler entry in either listing: `TRANFILE`, `TRANIDX`, `DUSRSECJ` (grep of both scheduler files) [app/jcl/TRANFILE.jcl:1] [app/jcl/DUSRSECJ.jcl:1] [app/scheduler/CardDemo.ca7:18-124] [app/scheduler/CardDemo.controlm:3-92]; `NOTIFY=&SYSUID` on job cards [app/jcl/POSTTRAN.jcl:1-2] | ● existence of manual jobs; ◐ that a distinct "operator" role submits them (RACF not in repo) |
| `scheduler` | CA7 job listing with trigger chains; Control-M folder export with IN/OUT conditions [app/scheduler/CardDemo.ca7:18-19] [app/scheduler/CardDemo.ca7:42-43] [app/scheduler/CardDemo.controlm:3-5] [app/scheduler/CardDemo.controlm:64-92] | ● |
| `feed` (Daily transaction feed) | `DALYTRAN` DD `DISP=SHR` on `AWS.M2.CARDDEMO.DALYTRAN.PS`; no job under `app/` produces it [app/jcl/POSTTRAN.jcl:30-31]; layout `DALYTRAN-RECORD` [app/cpy/CVTRA06Y.cpy:4-18] | ○ producer unknown (Q-013); ● the dataset is consumed |
| `branch` (Branch migration counterpart) | `CBEXPORT` "Export Customer Data for Branch Migration", `CBIMPORT` "Import Customer Data from Branch Migration Export"; export record carries `EXPORT-BRANCH-ID`, `EXPORT-REGION-CODE` [app/cbl/CBEXPORT.cbl:8] [app/cbl/CBIMPORT.cbl:8] [app/cpy/CVEXPORT.cpy:17-18] | ◐ counterpart system not in repository |
| `ext_authz` | Menu option 11 `COPAUS0C` guarded by `EXEC CICS INQUIRE PROGRAM ... NOHANDLE` [app/cbl/COMEN01C.cbl:147-159] [app/cpy/COMEN02Y.cpy:86-90]; module README names MQ, IMS DB, DB2 [app/app-authorization-ims-db2-mq/README.md:1-7]; its purge job `CBPAUP0J` sits in the core daily CA7 chain [app/scheduler/CardDemo.ca7:42-43] | ◐ out-of-scope unit; treated as external because it is optional and technology-disjoint |
| `carddemo` | Sign-on banner and titles [app/bms/COSGN00.bms:94-99] [app/cpy/COTTL01Y.cpy:17-24]; CSD group `CARDDEMO` [app/csd/CARDDEMO.CSD:1] | ● |
| Rel admin/user -> carddemo | Transaction `CC00` / program `COSGN00C`, BMS map `COSGN0A` [app/csd/CARDDEMO.CSD:378-379] [app/cbl/COSGN00C.cbl:110-115] | ● |
| Rel scheduler -> carddemo | `CLOSEFIL -> CBPAUP0J -> POSTTRAN -> WAITSTEP -> OPENFIL` [app/scheduler/CardDemo.ca7:43] [app/scheduler/CardDemo.ca7:70] [app/scheduler/CardDemo.ca7:97] [app/scheduler/CardDemo.ca7:124] | ● |
| Rel carddemo -> branch | `CBEXPORT.jcl` writes `AWS.M2.CARDDEMO.EXPORT.DATA`; `CBIMPORT.jcl` reads it [app/jcl/CBEXPORT.jcl:63] [app/jcl/CBIMPORT.jcl:29] | ◐ direction to an external party inferred from the program headers |

Not shown, on purpose: an "MQ POS client" (only described in the authorization extension README, no core code path [app/app-authorization-ims-db2-mq/README.md:63]), a "customer" persona (customers are data in `CUSTDATA`, never actors: no self-service transaction exists in the CSD [app/csd/CARDDEMO.CSD:306-480]), and RACF/ESM (no `SIGNON`, `VERIFY` or `QUERY SECURITY` anywhere in the sign-on program [app/cbl/COSGN00C.cbl:72-257]).
