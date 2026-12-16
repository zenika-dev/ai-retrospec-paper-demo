# CARDDEMO — System Context (C4 level 1)

The system is **CARDDEMO**, the CICS credit-card demo application group
(`GROUP(CARDDEMO)` ● [app/csd/CARDDEMO.CSD:378]) running in the CICS region
**CICSAWSA** on z/OS — the region name is taken verbatim from the console
commands `/F CICSAWSA,'CEMT SET FIL(TRANSACT ) CLO'` issued by the
transaction-master provisioning job ● [app/jcl/TRANFILE.jcl:22-28]. Its
datasets all sit under the `AWS.M2.CARDDEMO.*` prefix ● [app/csd/CARDDEMO.CSD:1-89].

`retrospec/system/permissions.md` did not exist when this file was written, so
the actors below are derived directly from the excavated sources, not from a
sibling lens artifact.

## Actors (evidence only, no invented personas)

| Actor | Evidence | Anchor |
|---|---|---|
| Admin User | Sign-on validates against `USRSEC` and routes on the record byte `SEC-USR-TYPE`; the admin role is the 88 level `CDEMO-USRTYP-ADMIN VALUE 'A'` ● [app/cpy/COCOM01Y.cpy:27], which sends the session to the admin menu program `COADM01C` via `EXEC CICS XCTL` ● [app/cbl/COSGN00C.cbl:230-234]. Seeded accounts `ADMIN001`–`ADMIN005` ● [app/jcl/DUSRSECJ.jcl:35-39]. | ● |
| Bank User | The user role is the 88 level `CDEMO-USRTYP-USER VALUE 'U'` ● [app/cpy/COCOM01Y.cpy:28], routed to the user menu program `COMEN01C` ● [app/cbl/COSGN00C.cbl:235-239]. Seeded accounts `USER0001`–`USER0005` ● [app/jcl/DUSRSECJ.jcl:40-44]. | ● |
| Job scheduler (CA 7 / Control-M) | The corpus carries two scheduler definitions: a CA 7 panel listing jobs `CLOSEFIL`, `CBPAUP0J`, `POSTTRAN`, `WAITSTEP`, `OPENFIL`, `TRANTYPE` under system `CARDDEMO` ● [app/scheduler/CardDemo.ca7:24] ● [app/scheduler/CardDemo.ca7:51] ● [app/scheduler/CardDemo.ca7:78], and a Control-M application `CARD-DEMO` with daily jobs (`CLOSEFIL`, `TRANBKP`, `WAITSTEP`, `OPENFIL`) ● [app/scheduler/CardDemo.controlm:4] and a monthly `INTCALC` ● [app/scheduler/CardDemo.controlm:69]. | ● |
| POS emulator (external MQ client) | "Cloud-based POS emulator sends authorization requests via MQ" — and the client itself is **not part of the corpus**: "The Cloud client component shown in the diagram is not included with the example code. Any MQ-compatible client can be used" ● [app/app-authorization-ims-db2-mq/README.md:70] ● [app/app-authorization-ims-db2-mq/README.md:63]. | ● |
| IBM MQ (site queue manager) | The authorization queues `AWS.M2.CARDDEMO.PAUTH.REQUEST` and `AWS.M2.CARDDEMO.PAUTH.REPLY` are declared in the extension's MQ configuration ● [app/app-authorization-ims-db2-mq/README.md:278-279]; the CICS side is started by an MQ trigger and reads the trigger message's queue name (`MOVE MQTM-QNAME TO INPUT-QUEUE-NAME`) ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:238]. | ● |
| FTP server | Named in the residue job `FTPJCL`: "MY.FTP.SERVER.COM IS THE FTP SERVER NAME(SUBJECT TO CHANGE FOR SITE)" ● [app/jcl/FTPJCL.JCL:23], driven by `EXEC PGM=FTP` ● [app/jcl/FTPJCL.JCL:30] with a `PUT` of a test dataset ● [app/jcl/FTPJCL.JCL:40]. ◐ Operational significance is unverified — the job is unclassified residue in `retrospec/ledger/units.json`. | ◐ |

## Diagram

```mermaid
C4Context
    title CARDDEMO - System Context
    Person(admin, "Admin User", "Signs on at CC00 with SEC-USR-TYPE 'A'; routed to admin menu")
    Person(user, "Bank User", "Signs on at CC00 with SEC-USR-TYPE 'U'; routed to user menu")
    Person(oper, "Terminal operator", "Any 3270 user before authentication at the sign-on screen")
    System_Ext(sched, "CA 7 / Control-M", "Job scheduler submitting CardDemo JCL to JES")
    System_Ext(pos, "POS emulator (MQ client)", "External client; any MQ-compatible sender")
    System_Ext(mq, "IBM MQ", "Site queue manager hosting CARDDEMO queues")
    System_Ext(ftp, "FTP server", "MY.FTP.SERVER.COM")
    System(sys, "CARDDEMO", "CICS credit-card demo application on z/OS, region CICSAWSA")
    Rel(admin, sys, "signs on and administers users", "3270 / CICS transaction CC00")
    Rel(user, sys, "uses card, account, transaction, bill screens", "3270 / CICS transactions")
    Rel(oper, sys, "types User ID and Password", "3270 / CICS transaction CC00")
    Rel(sched, sys, "runs daily, weekly and monthly jobs", "JCL via JES")
    Rel(pos, mq, "PUTs authorization requests", "MQ message")
    Rel(sys, mq, "GETs requests and PUTs replies", "MQ API, CICS-MQ trigger")
    Rel(sys, ftp, "PUTs export files", "FTP")
```

## Relations, grounded

- **Admin / Bank User → CARDDEMO.** Both roles enter at the sign-on
  transaction `CC00` (`WS-TRANID PIC X(04) VALUE 'CC00'` ● [app/cbl/COSGN00C.cbl:37],
  `DEFINE TRANSACTION(CC00)` ● [app/csd/CARDDEMO.CSD:378]) through a full
  24×80 3270 BMS map ● [app/bms/COSGN00.bms:26-28], and are separated only by
  the `SEC-USR-TYPE` byte into admin (`XCTL COADM01C`) and user
  (`XCTL COMEN01C`) routes ● [app/cbl/COSGN00C.cbl:230-239]. The "Terminal
  operator" node is the pre-authentication state of the same human — the
  sign-on screen itself distinguishes no role ● [app/cbl/COSGN00C.cbl:209-257].
- **Scheduler → CARDDEMO.** The scheduler submits the corpus's own JCL: the CA 7
  panel lists `POSTTRAN` (the daily posting job, ● [app/scheduler/CardDemo.ca7:78])
  and `CBPAUP0J` (● [app/scheduler/CardDemo.ca7:51]); Control-M lists the daily
  backup folder (`TRANBKP`, ● [app/scheduler/CardDemo.controlm:8]) and the
  monthly `INTCALC` interest job (● [app/scheduler/CardDemo.controlm:69]).
- **POS emulator → IBM MQ.** Requests arrive on
  `AWS.M2.CARDDEMO.PAUTH.REQUEST` ● [app/app-authorization-ims-db2-mq/README.md:278]
  and CARDDEMO answers on `AWS.M2.CARDDEMO.PAUTH.REPLY` ● [app/app-authorization-ims-db2-mq/README.md:279].
- **CARDDEMO → IBM MQ.** The trigger monitor starts transaction `CP00`
  (`DEFINE TRANSACTION(CP00) ... PROGRAM(COPAUA0C)` ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:59-60]);
  the program then `MQOPEN`s the request queue ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262],
  `MQGET`s the message ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400]
  and `MQPUT1`s the reply ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758].
- **CARDDEMO → FTP server.** `PUT 'AWS.M2.CARDEMO.FTP.TEST' welcome.txt`
  ● [app/jcl/FTPJCL.JCL:40] — ◐ a test/residue path, retained because the
  external system is named in code.

## Out of scope at this zoom

DB2 (tables `CARDDEMO.TRANSACTION_TYPE`, `CARDDEMO.TRANSACTION_TYPE_CATEGORY`,
`CARDDEMO.AUTHFRDS`), IMS (DBD `DBPAUTP0`) and the VSAM masters are *internal*
data stores of CARDDEMO and appear at container zoom
(retrospec/system/c4-containers.md), not as external systems here.
