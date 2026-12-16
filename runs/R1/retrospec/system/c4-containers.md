# CardDemo — C4 level 2: containers

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Containers whose only evidence is a declaration file (CSD, DDL, DBD,
> scheduler export) carry `◐` and say so in their description. **Regenerate
> when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

---

## 1. Diagram

```mermaid
C4Container
    title CardDemo - Containers (3 of 15 units excavated)
    Person(admin, "Administrator", "SEC-USR-TYPE = 'A'")
    Person(user, "Regular user", "SEC-USR-TYPE not 'A'")
    Person(operator, "Batch operator / scheduler", "CA-7 and Control-M")
    Container(cics, "CICS online region CICSAWSA", "COBOL + BMS 3270, pseudo-conversational", "Sign-on CC00 is excavated; 17 further transactions are declared in the CSD but unexcavated")
    Container(batchpost, "Daily posting batch", "COBOL, JCL, VSAM", "CBTRN02C validates and posts the daily feed; CBTRN01C is a never-scheduled verification pass")
    Container(batchint, "Interest accrual batch", "COBOL, JCL, VSAM", "CBACT04C accrues monthly interest and resets the cycle buckets")
    Container(batchutil, "File definition and reload utilities", "IDCAMS, IEBGENER, SORT, SDSF", "DELETE + DEFINE + REPRO jobs that rebuild whole clusters")
    Container(batchother, "Unexcavated batch: statements, reporting, export/import, orchestration", "COBOL, JCL, assembler", "INFERRED from units.json; contents unread")
    Container(authapp, "Authorization application", "COBOL, CICS, IMS DL/I, DB2, MQ", "INFERRED: separate CSD group, own DBDs and DDL; unexcavated")
    ContainerDb(vsam, "VSAM KSDS estate", "VSAM, DISP=SHR, RECOVERY(NONE)", "ACCTDATA, TCATBALF, CARDXREF, TRANSACT, DISCGRP, USRSEC, plus CARDDAT/CUSTDAT/CCXREF")
    ContainerDb(seq, "Sequential and GDG datasets", "PS and GDG, LRECL 350 / 430", "DALYTRAN.PS in, DALYREJS and SYSTRAN out, TRANSACT.BKUP and COMBINED")
    ContainerDb(db2, "DB2 tables", "DB2 for z/OS", "INFERRED: TRANSACTION_TYPE, TRANSACTION_TYPE_CATEGORY, AUTHFRDS; unexcavated")
    ContainerDb(ims, "IMS DL/I databases", "IMS", "INFERRED: DBPAUTP0 and DBPAUTX0 pending-authorization databases; unexcavated")
    Rel(admin, cics, "Signs on, then admin menu", "3270")
    Rel(user, cics, "Signs on, then main menu", "3270")
    Rel(operator, batchpost, "Submits POSTTRAN", "JES2")
    Rel(operator, batchint, "Submits INTCALC", "JES2")
    Rel(operator, batchutil, "Submits DISCGRP, DUSRSECJ, TRANFILE, TRANIDX, DALYREJS", "JES2")
    Rel(operator, batchother, "Submits CREASTMT, TRANREPT, PRTCATBL, CBEXPORT", "JES2")
    Rel(cics, vsam, "Reads USRSEC by key; other files declared in the CSD", "EXEC CICS READ, no UPDATE on the sign-on path")
    Rel(batchpost, vsam, "REWRITEs balances, WRITEs the master under a load open", "COBOL VSAM, no syncpoint")
    Rel(batchpost, seq, "Reads DALYTRAN.PS, writes DALYREJS(+1)", "Sequential")
    Rel(batchint, vsam, "Reads TCATBALF and DISCGRP, REWRITEs accounts", "COBOL VSAM, no syncpoint")
    Rel(batchint, seq, "Writes SYSTRAN(+1)", "Sequential GDG")
    Rel(batchutil, vsam, "DELETE, DEFINE, REPRO, BLDINDEX", "IDCAMS")
    Rel(batchutil, cics, "Closes then reopens the CICS files around a reload", "CEMT driven by SDSF")
    Rel(batchutil, seq, "Builds the flat seed files", "IEBGENER, SORT")
    Rel(authapp, db2, "Stores authorization and fraud rows", "EXEC SQL")
    Rel(authapp, ims, "Stores pending authorizations", "DL/I")
    Rel(batchother, vsam, "Reads the masters for statements and reports", "COBOL VSAM")
```

---

## 2. Container inventory, with the evidence for each

| Container | Technology | Evidence | Conf. |
|---|---|---|---|
| CICS online region `CICSAWSA` | CICS TS, COBOL, BMS | Region named in the reload job's `CEMT` steps [app/jcl/TRANFILE.jcl:26-27]; programs, mapsets, files and transactions defined in one CSD group [app/csd/CARDDEMO.CSD:1-505]; the sign-on program is CICS COBOL [app/cbl/COSGN00C.cbl:110-115] | `●` region name and sign-on; `◐` the rest of the group |
| Daily posting batch | COBOL 85, JCL, VSAM | `EXEC PGM=CBTRN02C` [app/jcl/POSTTRAN.jcl:23]; six files, no CICS, no SQL [app/cbl/CBTRN02C.cbl:29-61] | `●` |
| Interest accrual batch | COBOL 85, JCL, VSAM | `EXEC PGM=CBACT04C,PARM='2022071800'` [app/jcl/INTCALC.jcl:22]; five files [app/cbl/CBACT04C.cbl:182-186] | `●` |
| File definition / reload utilities | IDCAMS, IEBGENER, SORT, SDSF | [app/jcl/DISCGRP.jcl:22-61], [app/jcl/DUSRSECJ.jcl:23-88], [app/jcl/TRANFILE.jcl:22-122], [app/jcl/TRANIDX.jcl:22-54], [app/jcl/COMBTRAN.jcl:22-48] | `●` |
| Unexcavated batch | COBOL, JCL, assembler | Unit file lists in `retrospec/ledger/units.json`; an assembler wait module and its macro [app/asm/MVSWAIT.asm:1-30], [app/maclib/ASMWAIT.mac:1-20] | `◐` |
| Authorization application | CICS, IMS, DB2, MQ | Own CSD group [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-59]; DBDs [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41]; DDL [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28]; MQ calls [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262] | `◐` |
| VSAM KSDS estate | VSAM | Cluster definitions [app/jcl/TRANFILE.jcl:49-62], [app/jcl/DISCGRP.jcl:36-49], [app/jcl/DUSRSECJ.jcl:62-73]; CICS file definitions [app/csd/CARDDEMO.CSD:1-99] | `●` excavated clusters; `◐` the CSD side |
| Sequential and GDG datasets | PS / GDG | [app/jcl/POSTTRAN.jcl:30-38], [app/jcl/INTCALC.jcl:37-41], [app/jcl/COMBTRAN.jcl:23-37], [app/jcl/DALYREJS.jcl:24-28] | `●` |
| DB2 tables | DB2 for z/OS | [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3], [app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:1-7], [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28] | `◐` |
| IMS DL/I databases | IMS | [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41] | `◐` |

---

## 3. The coupling that the diagram makes visible

1. `●` **There is no application-level integration between containers.** The
   online region and every batch container communicate only by sharing VSAM
   clusters. The single exception is the reload job reaching into the region
   with `CEMT` to close and reopen files [app/jcl/TRANFILE.jcl:22-28],
   [app/jcl/TRANFILE.jcl:116-122] — and that reopen is unconditional, so an
   abend leaves the region without its files [app/jcl/TRANFILE.jcl:116-122].
2. `●` **Two batch containers write the same account record with opposite
   intent**: posting grows the cycle buckets [app/cbl/CBTRN02C.cbl:548-552],
   interest zeroes them [app/cbl/CBACT04C.cbl:353-354]. Nothing in the JCL
   sequences them [app/jcl/POSTTRAN.jcl:1-42].
3. `●` **Two batch containers write the same transaction master by two
   different routes**: the poster writes records directly
   [app/cbl/CBTRN02C.cbl:564]; the interest run writes a sequential GDG that
   `COMBTRAN` later REPROs in [app/jcl/INTCALC.jcl:37-41],
   [app/jcl/COMBTRAN.jcl:41-48].
4. `◐` **The persistence layer is not one container but four technologies**
   with four recovery models; the CICS files declare `RECOVERY(NONE)`
   [app/csd/CARDDEMO.CSD:9], [app/csd/CARDDEMO.CSD:96] while the DB2 and IMS
   stores have their own [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28],
   [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41].
