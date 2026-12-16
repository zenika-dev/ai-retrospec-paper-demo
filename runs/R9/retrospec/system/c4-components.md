# CARDDEMO — Components (C4 level 3)

Same system as retrospec/system/c4-context.md and
retrospec/system/c4-containers.md, final zoom. The components are drawn inside
the two containers the sources actually separate: the CICS region `CICSAWSA`
and z/OS batch (JES). Depth is uneven by design: the three units excavated in
this run — `authentication-and-session`, `transaction-posting`,
`interest-calculation` (see `retrospec/ledger/units.json`) — are described from
full end-to-end reads; other components are described at the
definition/schedule level only and marked ◐.

## Components, grounded

| Component | Container | Evidence | Confidence |
|---|---|---|---|
| `COSGN00C` sign-on | CICS | `PROGRAM-ID. COSGN00C`, "Signon Screen for the CardDemo Application" ● [app/cbl/COSGN00C.cbl:5] ● [app/cbl/COSGN00C.cbl:22-23]; sole file access is one `EXEC CICS READ` of `USRSEC` ● [app/cbl/COSGN00C.cbl:209-257]; on success builds `CARDDEMO-COMMAREA` and `XCTL`s to `COADM01C` (admin) or `COMEN01C` (user) ● [app/cbl/COSGN00C.cbl:230-239]. | ● |
| `COMEN01C` / `COADM01C` menus | CICS | Both programs defined in `GROUP(CARDDEMO)` ● [app/csd/CARDDEMO.CSD:189] ● [app/csd/CARDDEMO.CSD:235]; `COMEN01C` dispatches with `XCTL PROGRAM(CDEMO-MENU-OPT-PGMNAME(WS-OPTION))` ● [app/cbl/COMEN01C.cbl:185-186] and restores the session from the commarea ● [app/cbl/COMEN01C.cbl:86]. | ● |
| Online screens (cards, accounts, transactions, users, bill pay) | CICS | Transactions `CAUP`→`COACTUPC`, `CAVW`→`COACTVWC`, `CB00`→`COBIL00C`, `CCDL`→`COCRDSLC`, `CCLI`→`COCRDLIC`, `CCUP`→`COCRDUPC`, `CT00`–`CT02`, `CU00`–`CU03` ● [app/csd/CARDDEMO.CSD:306-479]. ◐ Internals not excavated in this run (out-of-scope units per `retrospec/ledger/units.json`). | ◐ |
| `COPAUA0C` authorization processor | CICS | Transaction `CP00` → `COPAUA0C`, "Authorization request processor (MQ trigger)" ● [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:59-60] ● [app/app-authorization-ims-db2-mq/README.md:206]; consumes the MQ trigger message ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:238]; DL/I against PSB `PSBPAUTB` ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:82]; fraud-rules table `CARDDEMO.AUTHFRDS` ● [app/app-authorization-ims-db2-mq/dcl/AUTHFRDS.dcl:24]. ◐ Flow details not excavated in this run. | ◐ |
| `CBTRN01C` verification pass | batch | Reads `DALYTRAN` and echoes card/account resolution; contains no `WRITE`/`REWRITE` anywhere ● [app/cbl/CBTRN01C.cbl:154-494]; header comment claims posting but the actual poster is `CBTRN02C` ● [app/cbl/CBTRN01C.cbl:5]; no invoker exists in the corpus (`POSTTRAN` runs `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]). | ● |
| `CBTRN02C` posting engine | batch | `PROGRAM-ID. CBTRN02C` ● [app/cbl/CBTRN02C.cbl:22-23]; validates card (`1500-A`), account/overlimit (`1500-B`), expiry ● [app/cbl/CBTRN02C.cbl:370-420]; posts TCATBAL → account master → transaction master in that order ● [app/cbl/CBTRN02C.cbl:440-442]; rejects to `DALYREJS` with an 80-byte reason trailer ● [app/cbl/CBTRN02C.cbl:446-465]; run by `POSTTRAN STEP15 EXEC PGM=CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]. | ● |
| `CBACT04C` interest calculator | batch | "interest calculator program" ● [app/cbl/CBACT04C.cbl:2-5]; monthly interest = category balance × annual rate% / 1200 ● [app/cbl/CBACT04C.cbl:464-465]; rate lookup in the `DISCGRP` cluster with `DEFAULT` group retry ● [app/cbl/CBACT04C.cbl:415-460]; writes one interest transaction per rate-bearing row to `SYSTRAN(+1)` ● [app/cbl/CBACT04C.cbl:473-515]; folds interest into the account master on control break ● [app/cbl/CBACT04C.cbl:350-356]; run by `INTCALC STEP15 EXEC PGM=CBACT04C,PARM='2022071800'` ● [app/jcl/INTCALC.jcl:22]. | ● |
| `CBPAUP0C` authorization capture | batch | IMS batch program (`PARM='BMP,CBPAUP0C,PSBPAUTB'` under `PGM=DFSRRC00`) ● [app/app-authorization-ims-db2-mq/jcl/CBPAUP0J.jcl:24-25]; header "Type: BATCH COBOL IMS Program" ● [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:4]; scheduled by CA 7 (`CBPAUP0J`) ● [app/scheduler/CardDemo.ca7:51]. ◐ Internals not excavated in this run. | ◐ |

## Diagram

```mermaid
C4Component
    title CARDDEMO - Components
    Container_Boundary(cics, "CICS region CICSAWSA") {
        Component(signon, "COSGN00C sign-on", "CICS COBOL", "Validates User ID and Password against USRSEC; builds CARDDEMO-COMMAREA; XCTL to admin or user menu")
        Component(menus, "COMEN01C and COADM01C menus", "CICS COBOL", "Dispatch to the transaction programs by user type and menu option")
        Component(screens, "Online screens", "CICS COBOL with BMS maps", "Card, account, transaction, user-admin and bill-pay transactions")
        Component(authproc, "COPAUA0C authorization processor", "CICS COBOL with MQ, IMS and DB2", "MQ-triggered CP00; approves or declines authorization requests")
    }
    Container_Boundary(batch, "z/OS batch (JES)") {
        Component(verify, "CBTRN01C verification pass", "Batch COBOL", "Reads DALYTRAN and echoes card and account resolution; performs no writes; no invoker found")
        Component(posting, "CBTRN02C posting engine", "Batch COBOL, job POSTTRAN", "Validates card, account, limit, expiry; posts to TRANSACT, ACCTDATA, TCATBALF; rejects to DALYREJS")
        Component(interest, "CBACT04C interest calculator", "Batch COBOL, job INTCALC", "Monthly accrual of TCATBALF balances at DISCGRP rates; writes SYSTRAN; rewrites ACCTDATA")
        Component(paucap, "CBPAUP0C authorization capture", "IMS BMP COBOL, job CBPAUP0J", "Scheduled IMS batch step over PSB PSBPAUTB")
    }
    Rel(signon, menus, "XCTL with CARDDEMO-COMMAREA", "CICS commarea")
    Rel(menus, screens, "XCTL to option program", "CICS")
    Rel(posting, interest, "TCATBALF and ACCTDATA updates consumed at month end", "VSAM")
    Rel(authproc, paucap, "online and batch sides share PSB PSBPAUTB over DBPAUTP0", "IMS DL/I")
```

## Relations, grounded

- **signon → menus.** `COSGN00C` hands the authenticated session to
  `COADM01C` (admin) or `COMEN01C` (user) with
  `EXEC CICS XCTL PROGRAM (...) COMMAREA (CARDDEMO-COMMAREA)` ● [app/cbl/COSGN00C.cbl:230-239];
  the menu receives it as `MOVE DFHCOMMAREA(1:EIBCALEN) TO CARDDEMO-COMMAREA`
  ● [app/cbl/COMEN01C.cbl:86]. The commarea is the only session token — no
  downstream re-validation was found in the excavated sources (○ Q2 in the
  unit's questions.md).
- **menus → screens.** `COMEN01C` dispatches the chosen option with
  `XCTL PROGRAM(CDEMO-MENU-OPT-PGMNAME(WS-OPTION))` ● [app/cbl/COMEN01C.cbl:185-186];
  the target transactions are the `GROUP(CARDDEMO)` definitions
  ● [app/csd/CARDDEMO.CSD:306-479].
- **posting → interest (data-mediated).** `CBTRN02C` maintains the category
  balances (`REWRITE` of `TCATBALF`) ● [app/cbl/CBTRN02C.cbl:526-542] and the
  account master (`REWRITE` of `ACCTFILE`) ● [app/cbl/CBTRN02C.cbl:545-554];
  `CBACT04C` reads those same `TCATBALF` rows as its input ● [app/cbl/CBACT04C.cbl:28-32],
  rewrites the account master on control break ● [app/cbl/CBACT04C.cbl:350-356],
  and emits `SYSTRAN(+1)` ● [app/jcl/INTCALC.jcl:37-41] which the `COMBTRAN`
  merge later folds back into the transaction master ● [app/jcl/COMBTRAN.jcl:22-48].
  ◐ The two components never call each other; the relation is the shared data.
- **authproc ↔ paucap (data-mediated).** Both sides address the same IMS
  database through PSB `PSBPAUTB`: the online processor holds
  `PSB-NAME PIC X(8) VALUE 'PSBPAUTB'` ● [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:82]
  and the batch capture is scheduled as `BMP,CBPAUP0C,PSBPAUTB`
  ● [app/app-authorization-ims-db2-mq/jcl/CBPAUP0J.jcl:24-25] against DBD
  `DBPAUTP0` ● [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:18]. ◐ The
  exact hand-off semantics are not excavated (out-of-scope unit).
- **verify is unconnected on purpose.** `CBTRN01C` has no invoker in the
  corpus (`POSTTRAN` runs `CBTRN02C` ● [app/jcl/POSTTRAN.jcl:23]) and writes
  nothing ● [app/cbl/CBTRN01C.cbl:154-494] — it is drawn inside the batch
  container but left without a `Rel`, because no evidence of one exists.

## Confidence note

The three ● components (`signon`, `posting`, `interest`) come from units
excavated end to end in this run (`retrospec/units/*/analysis.md`); every
other node carries ◐ and its definition-level anchors above. No persona or
component in this diagram is invented: each is either a `DEFINE PROGRAM` /
`DEFINE TRANSACTION` in a CSD ● or a `PROGRAM-ID` / `EXEC PGM` / `PARM` in an
owned source file.
