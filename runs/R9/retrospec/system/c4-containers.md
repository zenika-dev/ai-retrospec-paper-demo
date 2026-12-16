# CARDDEMO — Containers (C4 level 2)

Same system as retrospec/system/c4-context.md, one zoom in. The container split
follows the only runtime boundary the sources actually draw: the **online CICS
region `CICSAWSA`** versus **z/OS batch (JES)**, plus the data stores both
sides share.

## Containers, grounded

| Container | Tech (evidence) | Evidence | Confidence |
|---|---|---|---|
| CICS region CICSAWSA | IBM CICS TS + COBOL | Programs `COSGN00C`, `COMEN01C`, `COADM01C`, card/account/transaction/user programs defined in `GROUP(CARDDEMO)` ● [app/csd/CARDDEMO.CSD:173-299]; transactions `CA00`, `CC00`, `CM00`, `CR00`, `CT00`–`CT02`, `CU00`–`CU03`, `CB00`, `CAUP`, `CAVW` ● [app/csd/CARDDEMO.CSD:306-479]; region name from `/F CICSAWSA` console commands ● [app/jcl/TRANFILE.jcl:22-28]; files `ACCTDAT`, `CARDDAT`, `CCXREF`, `CUSTDAT`, `CXACAIX`, `TRANSACT`, `USRSEC` mapped in the CSD ● [app/csd/CARDDEMO.CSD:1-89]; MQ-triggered authorization transaction `CP00` → `COPAUA0C` ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:59-60]. | ● |
| z/OS batch jobs | COBOL + JCL on JES | Daily posting `POSTTRAN` `STEP15 EXEC PGM=CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]; monthly interest `INTCALC` `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22]; merge `COMBTRAN` (SORT + IDCAMS REPRO into the master) ● [app/jcl/COMBTRAN.jcl:22-48]; both jobs scheduled (CA 7 `POSTTRAN` ● [app/scheduler/CardDemo.ca7:78]; Control-M monthly `INTCALC` ● [app/scheduler/CardDemo.controlm:69]). | ● |
| VSAM KSDS masters | z/OS VSAM | FCT `DSNAME` entries: `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:1-2], `...CARDDATA.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:25-26], `...CARDXREF.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:37-39], `...CUSTDATA.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:50-52], `...TRANSACT.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:76-77], `...USRSEC.VSAM.KSDS` ● [app/csd/CARDDEMO.CSD:88-89]; batch-only clusters `...TCATBALF.VSAM.KSDS` ● [app/jcl/POSTTRAN.jcl:41-42] and `...DISCGRP.VSAM.KSDS` ● [app/jcl/INTCALC.jcl:35-36]. | ● |
| Sequential files and GDGs | z/OS PS / GDG | Input stream `AWS.M2.CARDDEMO.DALYTRAN.PS` ● [app/jcl/POSTTRAN.jcl:30-31]; reject file `AWS.M2.CARDDEMO.DALYREJS(+1)`, `LRECL=430` ● [app/jcl/POSTTRAN.jcl:34-38]; interest output `AWS.M2.CARDDEMO.SYSTRAN(+1)` ● [app/jcl/INTCALC.jcl:37-41]; merge inputs `TRANSACT.BKUP(0)` + `SYSTRAN(0)` → `TRANSACT.COMBINED(+1)` ● [app/jcl/COMBTRAN.jcl:22-37]. | ● |
| DB2 tables | IBM Db2 for z/OS | `CREATE TABLE CARDDEMO.TRANSACTION_TYPE` ● [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1]; `CREATE TABLE CARDDEMO.TRANSACTION_TYPE_CATEGORY` ● [app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:1]; `EXEC SQL DECLARE CARDDEMO.AUTHFRDS TABLE` ● [app/app-authorization-ims-db2-mq/dcl/AUTHFRDS.dcl:24]; CICS attach via `DEFINE DB2ENTRY(AWS01PLN) ... PLAN(AWS01PLN)` ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:69-73] and `DEFINE DB2TRAN(CPVDTRAN) ... TRANSID(CPVD)` ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:75-77]. | ● |
| IMS databases | IBM IMS DB (HIDAM over VSAM) | `DBD NAME=DBPAUTP0,ACCESS=(HIDAM,VSAM)` ● [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:18] with index DBD `DBPAUTX0` ● [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:31]; online side `EXEC DLI SCHD` ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:293] using `PSB-NAME ... VALUE 'PSBPAUTB'` ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:82]; batch side `PARM='BMP,CBPAUP0C,PSBPAUTB'` ● [app/app-authorization-ims-db2-mq/jcl/CBPAUP0J.jcl:24-25]. | ● |
| MQ queues | IBM MQ | Authorization queues `AWS.M2.CARDDEMO.PAUTH.REQUEST` / `AWS.M2.CARDDEMO.PAUTH.REPLY` ● [app/app-authorization-ims-db2-mq/README.md:278-279]; the reply queue literal `CARD.DEMO.REPLY.ACCT` in the VSAM-MQ sample ● [app/app-vsam-mq/cbl/COACCT01.cbl:198]; triggered transactions `CDRA` / `CDRD` ● [app/app-vsam-mq/csd/CRDDEMOM.csd:17] ● [app/app-vsam-mq/csd/CRDDEMOM.csd:27]. The queue manager itself is external to CARDDEMO (context zoom); this container is the queues' content and definitions. ◐ | ◐ |

## Diagram

```mermaid
C4Container
    title CARDDEMO - Containers
    Container(cics, "CICS region CICSAWSA", "IBM CICS TS + COBOL", "Online 3270 transactions: sign-on CC00, menus, card, account, transaction, user and bill screens, MQ-triggered authorizations")
    Container(batch, "z/OS batch jobs", "COBOL + JCL on JES", "Daily posting POSTTRAN, monthly interest INTCALC, merge COMBTRAN, backup TRANBKP, IMS capture CBPAUP0J")
    ContainerDb(vsam, "VSAM KSDS masters", "z/OS VSAM", "USRSEC, ACCTDATA, CARDDATA, CARDXREF, CUSTDATA, TRANSACT, TCATBALF, DISCGRP")
    ContainerDb(seq, "Sequential files and GDGs", "z/OS PS and GDG", "DALYTRAN.PS, DALYREJS(+1), SYSTRAN(+1), TRANSACT.BKUP(0), TRANSACT.COMBINED(+1)")
    ContainerDb(db2, "DB2 tables", "IBM Db2 for z/OS", "CARDDEMO.TRANSACTION_TYPE, CARDDEMO.TRANSACTION_TYPE_CATEGORY, CARDDEMO.AUTHFRDS via DB2ENTRY AWS01PLN")
    ContainerDb(ims, "IMS databases", "IBM IMS DB", "DBPAUTP0 HIDAM with index DBPAUTX0, via PSB PSBPAUTB")
    Container(mq, "MQ queues", "IBM MQ", "AWS.M2.CARDDEMO.PAUTH.REQUEST and PAUTH.REPLY, CARD.DEMO.REPLY.ACCT")
    Rel(cics, vsam, "reads and rewrites via FCT", "EXEC CICS READ / WRITE / REWRITE")
    Rel(batch, vsam, "reads and rewrites shared masters", "COBOL VSAM, DISP=SHR")
    Rel(batch, seq, "reads daily transactions, writes rejects and interest", "QSAM / GDG")
    Rel(cics, db2, "SQL access", "EXEC SQL via DB2ENTRY AWS01PLN")
    Rel(cics, ims, "DLI calls", "EXEC DLI SCHD / GU / REPL / ISRT")
    Rel(mq, cics, "trigger starts CP00, CDRA, CDRD", "CICS-MQ trigger monitor")
    Rel(cics, mq, "opens, gets and puts messages", "MQOPEN / MQGET / MQPUT1")
```

## Relations, grounded

- **CICS ↔ VSAM.** The sign-on program reads `USRSEC` through the FCT with
  `EXEC CICS READ DATASET (WS-USRSEC-FILE)` ● [app/cbl/COSGN00C.cbl:211-219];
  the FCT maps the CICS file names to the `AWS.M2.CARDDEMO.*.VSAM.KSDS`
  clusters ● [app/csd/CARDDEMO.CSD:1-89].
- **Batch ↔ VSAM.** `POSTTRAN` allocates the shared clusters
  `ACCTDATA.VSAM.KSDS` and `TCATBALF.VSAM.KSDS` with `DISP=SHR` ● [app/jcl/POSTTRAN.jcl:39-42]
  while `CBTRN02C` opens them I-O and `REWRITE`s both ● [app/cbl/CBTRN02C.cbl:526-542]
  ● [app/cbl/CBTRN02C.cbl:545-554]; the same files are opened in the online
  region by `CEMT SET FIL(...) OPE` ● [app/jcl/TRANFILE.jcl:116-122] — the
  online/batch overlap this diagram makes visible.
- **Batch ↔ sequential files.** `CBTRN02C` reads `DALYTRAN` ● [app/cbl/CBTRN02C.cbl:69],
  writes rejects to `DALYREJS` ● [app/cbl/CBTRN02C.cbl:446-465]; `CBACT04C`
  writes each interest transaction to `TRANSACT` (`SYSTRAN(+1)`) ● [app/cbl/CBACT04C.cbl:473-515].
- **CICS → DB2.** CICS attaches under `DB2ENTRY(AWS01PLN)` with
  `DB2TRAN(CPVDTRAN) ... TRANSID(CPVD)` ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:69-77];
  the authorization table is `CARDDEMO.AUTHFRDS` ● [app/app-authorization-ims-db2-mq/dcl/AUTHFRDS.dcl:24].
- **CICS → IMS.** `COPAUA0C` schedules the PSB and issues `EXEC DLI GU / REPL /
  ISRT` against the authorization database ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:293-944].
- **MQ → CICS (trigger).** An MQ trigger message names the queue
  (`MOVE MQTM-QNAME TO ...`) that starts transaction `CP00` ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:238]
  ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:59-60].
- **CICS → MQ.** The triggered program then `MQOPEN`s ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262],
  `MQGET`s ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400] and
  `MQPUT1`s its reply ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758].

## Not drawn, on purpose

- The TD queue `JOBS` defined in the CSD ● [app/csd/CARDDEMO.CSD:499] — ◐ no
  excavated unit was observed writing to it; left out rather than guessed.
- The internal-reader chain (`SYSOUT=(A,INTRDR)` submitting JCL from
  `AWS.M2.CARDDEMO.JCL(INTRDRJ2)` ● [app/jcl/INTRDRJ1.JCL:4-18]) — ◐ a
  residue mechanism with no in-scope consumer; not given a container.
