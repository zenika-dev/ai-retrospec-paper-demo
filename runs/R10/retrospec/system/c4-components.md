# CardDemo - C4 Level 3: Components

Glyphs: `●` confirmed · `◐` inferred · `○` gap. Two component views: the CICS region (online) and the batch chains. Components of the three excavated units are described from deep evidence; the others from CSD/JCL/program headers and the targeted spans named in `architecture.md`.

## 3.1 CICS region components

```mermaid
C4Component
    title CardDemo - CICS region components
    Container_Boundary(cics, "CICS region CICSAWSA") {
        Component(sgn, "COSGN00C", "COBOL CICS, tran CC00", "Sign-on: RECEIVE MAP, READ USRSEC, plaintext compare, fill commarea, XCTL by user type")
        Component(menu, "COMEN01C", "COBOL CICS, tran CM00", "User menu: option table COMEN02Y, admin-only check on CDEMO-USER-TYPE, XCTL to program")
        Component(admmenu, "COADM01C", "COBOL CICS, tran CA00", "Admin menu: option table COADM02Y, XCTL to user maintenance")
        Component(usr, "COUSR00C to COUSR03C", "COBOL CICS, trans CU00 to CU03", "List add update delete users on USRSEC")
        Component(acct, "COACTVWC COACTUPC", "COBOL CICS, trans CAVW CAUP", "Account view and update; READ UPDATE with changed-before-update check")
        Component(card, "COCRDLIC COCRDSLC COCRDUPC", "COBOL CICS, trans CCLI CCDL CCUP", "Card list detail update over CARDDAT CARDAIX CCXREF")
        Component(trn, "COTRN00C COTRN01C COTRN02C", "COBOL CICS, trans CT00 CT01 CT02", "Transaction list view add; add generates TRAN-ID by READPREV plus 1")
        Component(bill, "COBIL00C", "COBOL CICS, tran CB00", "Bill payment: REWRITE ACCTDAT balance, WRITE TRANSACT type 02")
        Component(rpt, "CORPT00C", "COBOL CICS, tran CR00", "Builds JCL and WRITEQ TD JOBS")
        Component(commarea, "CARDDEMO-COMMAREA", "copybook COCOM01Y", "Session record: from to tranid program, user id, user type, pgm context, customer account card info")
        Component(kernel, "Shared copybooks", "COTTL01Y CSDAT01Y CSMSG01Y CSUSR01Y DFHAID DFHBMSCA", "Titles, date time, messages, user record, AID and attribute constants")
        Component(dateutil, "CSUTLDTC", "COBOL subprogram", "Date validation called by online programs")
    }
    ContainerDb(vsam, "Core VSAM KSDS", "ACCTDAT CARDDAT CARDAIX CCXREF CXACAIX CUSTDAT TRANSACT USRSEC", "")
    Container(intrdr, "TD queue JOBS", "INREADER", "")
    Rel(sgn, vsam, "READ DATASET USRSEC RIDFLD user id", "CICS file control")
    Rel(sgn, menu, "XCTL when type not A", "COMMAREA CARDDEMO-COMMAREA")
    Rel(sgn, admmenu, "XCTL when type A", "COMMAREA CARDDEMO-COMMAREA")
    Rel(menu, acct, "XCTL option 1 2", "COMMAREA")
    Rel(menu, card, "XCTL option 3 4 5", "COMMAREA")
    Rel(menu, trn, "XCTL option 6 7 8", "COMMAREA")
    Rel(menu, rpt, "XCTL option 9", "COMMAREA")
    Rel(menu, bill, "XCTL option 10", "COMMAREA")
    Rel(admmenu, usr, "XCTL options 1 to 4", "COMMAREA")
    Rel(usr, vsam, "READ UPDATE REWRITE WRITE DELETE USRSEC", "CICS file control")
    Rel(acct, vsam, "READ UPDATE REWRITE ACCTDAT CUSTDAT", "CICS file control")
    Rel(bill, vsam, "READ UPDATE REWRITE ACCTDAT, STARTBR READPREV WRITE TRANSACT", "CICS file control")
    Rel(trn, vsam, "READ STARTBR READPREV WRITE TRANSACT", "CICS file control")
    Rel(rpt, intrdr, "WRITEQ TD", "CICS TD")
    Rel(trn, dateutil, "CALL", "COBOL static call")
    Rel(menu, sgn, "XCTL without COMMAREA on PF3 sign-off", "CICS XCTL")
```

### Evidence

| Component / relation | Evidence | Grade |
|---|---|---|
| `sgn` COSGN00C | `PROGRAM-ID. COSGN00C`, `WS-TRANID 'CC00'` [app/cbl/COSGN00C.cbl:23] [app/cbl/COSGN00C.cbl:36-37]; `RECEIVE MAP` [app/cbl/COSGN00C.cbl:110-115]; `READ DATASET(WS-USRSEC-FILE) ... RIDFLD(WS-USER-ID)` [app/cbl/COSGN00C.cbl:211-219]; `IF SEC-USR-PWD = WS-USER-PWD` [app/cbl/COSGN00C.cbl:223]; commarea fill and XCTL [app/cbl/COSGN00C.cbl:224-240] | ● |
| `menu` COMEN01C | `PROGRAM-ID. COMEN01C` [app/cbl/COMEN01C.cbl:23]; guard `IF EIBCALEN = 0` [app/cbl/COMEN01C.cbl:82-90]; admin-only check [app/cbl/COMEN01C.cbl:136-141]; `XCTL PROGRAM(CDEMO-MENU-OPT-PGMNAME(WS-OPTION))` [app/cbl/COMEN01C.cbl:156-159]; option table [app/cpy/COMEN02Y.cpy:25-98] | ● |
| `admmenu` COADM01C | `PROGRAM-ID. COADM01C` [app/cbl/COADM01C.cbl:23]; guard [app/cbl/COADM01C.cbl:86-94]; `XCTL PROGRAM(CDEMO-ADMIN-OPT-PGMNAME(WS-OPTION))` [app/cbl/COADM01C.cbl:146]; table [app/cpy/COADM02Y.cpy:22-50] | ● (targeted spans) |
| `usr` COUSR00C..03C | Headers [app/cbl/COUSR00C.cbl:5] [app/cbl/COUSR01C.cbl:5] [app/cbl/COUSR02C.cbl:5] [app/cbl/COUSR03C.cbl:5]; `WRITE` [app/cbl/COUSR01C.cbl:240]; `READ UPDATE`/`REWRITE` [app/cbl/COUSR02C.cbl:322-328] [app/cbl/COUSR02C.cbl:360]; `READ UPDATE`/`DELETE` [app/cbl/COUSR03C.cbl:269-275] [app/cbl/COUSR03C.cbl:307] | ◐ out-of-scope unit, verbs grepped |
| `acct` COACTVWC/COACTUPC | Headers [app/cbl/COACTVWC.cbl:4] [app/cbl/COACTUPC.cbl:4]; `READ UPDATE` account and customer, `DATA-WAS-CHANGED-BEFORE-UPDATE` [app/cbl/COACTUPC.cbl:3894-3896] [app/cbl/COACTUPC.cbl:3921-3923] [app/cbl/COACTUPC.cbl:3950]; CSD `CAUP`, `CAVW` [app/csd/CARDDEMO.CSD:306-318] | ◐ |
| `card` COCRDLIC/COCRDSLC/COCRDUPC | Headers [app/cbl/COCRDLIC.cbl:4] [app/cbl/COCRDSLC.cbl:4] [app/cbl/COCRDUPC.cbl:4]; CSD `CCLI`, `CCDL`, `CCUP` [app/csd/CARDDEMO.CSD:347-369] | ◐ |
| `trn` COTRN00C..02C | Headers [app/cbl/COTRN00C.cbl:5] [app/cbl/COTRN01C.cbl:5] [app/cbl/COTRN02C.cbl:5]; id generation `ADD 1 TO WS-TRAN-ID-N` after `READPREV` [app/cbl/COTRN02C.cbl:448-451] [app/cbl/COTRN02C.cbl:675-679]; `WRITE` [app/cbl/COTRN02C.cbl:713-718] | ◐ |
| `bill` COBIL00C | Header [app/cbl/COBIL00C.cbl:5]; `READ UPDATE` + `REWRITE` [app/cbl/COBIL00C.cbl:345-351] [app/cbl/COBIL00C.cbl:379]; transaction fields type `'02'` etc. [app/cbl/COBIL00C.cbl:216-224]; `WRITE` [app/cbl/COBIL00C.cbl:512-517] | ◐ |
| `rpt` CORPT00C | Header [app/cbl/CORPT00C.cbl:5]; `WRITEQ TD QUEUE ('JOBS')` [app/cbl/CORPT00C.cbl:517-522] | ◐ |
| `commarea` | `CARDDEMO-COMMAREA` layout [app/cpy/COCOM01Y.cpy:19-44]; receivers copy `DFHCOMMAREA(1:EIBCALEN)` [app/cbl/COMEN01C.cbl:86] | ● |
| `kernel` | Copied by COSGN00C [app/cbl/COSGN00C.cbl:48-58]; fan-in 20 for `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `DFHAID`, `DFHBMSCA` in `parse.sh lens god-nodes` | ● |
| `dateutil` CSUTLDTC | `PROGRAM-ID. CSUTLDTC` [app/cbl/CSUTLDTC.cbl:20]; parameter block and call site in COTRN02C [app/cbl/COTRN02C.cbl:62-69] [app/cbl/COTRN02C.cbl:389-391] | ◐ (unassigned file) |
| Rel `menu -> sgn` sign-off | `RETURN-TO-SIGNON-SCREEN`: `XCTL PROGRAM(CDEMO-TO-PROGRAM)` with no COMMAREA [app/cbl/COMEN01C.cbl:196-203] | ● |

## 3.2 Batch chain components

```mermaid
C4Component
    title CardDemo - Batch components
    Container_Boundary(batch, "Batch job chains") {
        Component(closefil, "CLOSEFIL", "JCL SDSF", "CEMT SET FIL CLO for TRANSACT CCXREF ACCTDAT CXACAIX USRSEC")
        Component(posttran, "POSTTRAN - CBTRN02C", "JCL plus COBOL batch", "Validate DALYTRAN, reasons 100 101 102 103, post TCATBAL then ACCTFILE then TRANSACT, write DALYREJS, RC 4 on rejects")
        Component(intcalc, "INTCALC - CBACT04C", "JCL PARM plus COBOL batch", "Control break by account over TCATBALF, DISCGRP rate with DEFAULT fallback, interest to SYSTRAN, REWRITE ACCTFILE")
        Component(combtran, "COMBTRAN", "DFSORT plus IDCAMS", "Sort TRANSACT.BKUP 0 and SYSTRAN 0 on TRAN-ID, REPRO into TRANSACT")
        Component(tranbkp, "TRANBKP", "PROC REPROC plus IDCAMS", "REPRO TRANSACT to BKUP plus 1, DELETE and DEFINE the KSDS")
        Component(tranfile, "TRANFILE TRANIDX", "IDCAMS", "Define KSDS, REPRO seed, define AIX on TRAN-PROC-TS, PATH, BLDINDEX")
        Component(discgrp, "DISCGRP", "IDCAMS", "Delete define REPRO the disclosure group rate KSDS")
        Component(dusrsec, "DUSRSECJ", "IEBGENER plus IDCAMS", "Seed users in-stream, delete define REPRO USRSEC KSDS")
        Component(readers, "READACCT READCARD READCUST READXREF", "COBOL batch CBACT01C CBACT02C CBACT03C CBCUS01C", "Sequential print and extract of masters")
        Component(reports, "TRANREPT PRTCATBL CREASTMT", "DFSORT plus COBOL CBTRN03C CBSTM03A", "Transaction report, category balance print, statements text and HTML")
        Component(exportimp, "CBEXPORT CBIMPORT", "COBOL batch", "Branch migration export and import of the customer corpus")
        Component(waitstep, "WAITSTEP - COBSWAIT", "COBOL batch", "Pause in centiseconds before OPENFIL")
        Component(openfil, "OPENFIL", "JCL SDSF", "CEMT SET FIL OPE for the same five files")
        Component(abend, "Abend and status kernel", "APPL-RESULT, 9910-DISPLAY-IO-STATUS, CEE3ABD U0999", "Uniform file-status handling in every CB program")
    }
    ContainerDb(vsam, "Core VSAM KSDS", "", "")
    ContainerDb(vsam_batch, "Batch-only VSAM KSDS", "TCATBALF DISCGRP TRANTYPE TRANCATG", "")
    ContainerDb(gdg, "GDG hand-offs", "DALYTRAN.PS DALYREJS SYSTRAN TRANSACT.BKUP COMBINED DALY", "")
    Rel(closefil, posttran, "CA7 trigger via CBPAUP0J", "scheduler")
    Rel(posttran, waitstep, "CA7 trigger", "scheduler")
    Rel(waitstep, openfil, "CA7 and Control-M trigger", "scheduler")
    Rel(closefil, intcalc, "Control-M MONTHLY condition", "scheduler")
    Rel(intcalc, combtran, "Control-M condition INTCALC", "scheduler")
    Rel(combtran, waitstep, "Control-M condition COMBTRAN", "scheduler")
    Rel(closefil, tranbkp, "Control-M DAILY condition", "scheduler")
    Rel(gdg, posttran, "DALYTRAN.PS", "QSAM")
    Rel(posttran, vsam, "REWRITE ACCTFILE, OPEN OUTPUT WRITE TRANFILE, READ XREFFILE", "VSAM")
    Rel(posttran, vsam_batch, "READ WRITE REWRITE TCATBALF", "VSAM")
    Rel(posttran, gdg, "DALYREJS plus 1", "QSAM GDG")
    Rel(vsam_batch, intcalc, "TCATBALF driver, DISCGRP rates", "VSAM")
    Rel(intcalc, vsam, "READ ACCTFILE, READ XREFFILE by alternate key, REWRITE ACCTFILE", "VSAM")
    Rel(intcalc, gdg, "SYSTRAN plus 1", "QSAM GDG")
    Rel(tranbkp, gdg, "TRANSACT.BKUP plus 1", "REPRO")
    Rel(gdg, combtran, "TRANSACT.BKUP 0 and SYSTRAN 0", "SORT")
    Rel(combtran, vsam, "REPRO into TRANSACT", "IDCAMS")
    Rel(dusrsec, vsam, "DELETE DEFINE REPRO USRSEC", "IDCAMS")
    Rel(discgrp, vsam_batch, "DELETE DEFINE REPRO DISCGRP", "IDCAMS")
    Rel(posttran, abend, "PERFORM 9999-ABEND-PROGRAM", "COBOL")
    Rel(intcalc, abend, "PERFORM 9999-ABEND-PROGRAM", "COBOL")
```

### Evidence

| Component / relation | Evidence | Grade |
|---|---|---|
| `closefil` / `openfil` | [app/jcl/CLOSEFIL.jcl:22-30] [app/jcl/OPENFIL.jcl:22-30] | ● |
| `posttran` | Files and open modes [app/cbl/CBTRN02C.cbl:28-61] [app/cbl/CBTRN02C.cbl:256] [app/cbl/CBTRN02C.cbl:311] [app/cbl/CBTRN02C.cbl:329]; validation [app/cbl/CBTRN02C.cbl:370-420]; posting order [app/cbl/CBTRN02C.cbl:440-442]; reject write [app/cbl/CBTRN02C.cbl:446-465]; `RETURN-CODE = 4` [app/cbl/CBTRN02C.cbl:229-231]; JCL [app/jcl/POSTTRAN.jcl:23-42] | ● |
| `intcalc` | Files [app/cbl/CBACT04C.cbl:28-56]; break loop [app/cbl/CBACT04C.cbl:188-222]; rate lookup [app/cbl/CBACT04C.cbl:416-460]; formula and write [app/cbl/CBACT04C.cbl:464-500]; flush [app/cbl/CBACT04C.cbl:350-356]; JCL [app/jcl/INTCALC.jcl:22-41] | ● |
| `combtran` | [app/jcl/COMBTRAN.jcl:22-37] [app/jcl/COMBTRAN.jcl:41-49] | ● |
| `tranbkp` | [app/jcl/TRANBKP.jcl:23-33] [app/jcl/TRANBKP.jcl:37-45] [app/jcl/TRANBKP.jcl:51-67] | ● (targeted span, unassigned file) |
| `tranfile` | [app/jcl/TRANFILE.jcl:22-27] [app/jcl/TRANFILE.jcl:46-62] [app/jcl/TRANFILE.jcl:67-75] [app/jcl/TRANFILE.jcl:79-112] [app/jcl/TRANFILE.jcl:116-121] [app/jcl/TRANIDX.jcl:22-55] | ● |
| `discgrp` | [app/jcl/DISCGRP.jcl:22-61] | ● |
| `dusrsec` | [app/jcl/DUSRSECJ.jcl:32-52] [app/jcl/DUSRSECJ.jcl:58-87] | ● |
| `readers` | `CBACT01C` [app/cbl/CBACT01C.cbl:5] [app/jcl/READACCT.jcl:32]; `CBACT02C` [app/cbl/CBACT02C.cbl:5]; `CBACT03C` [app/cbl/CBACT03C.cbl:5]; `CBCUS01C` [app/cbl/CBCUS01C.cbl:5]; chain [app/scheduler/CardDemo.ca7:340] [app/scheduler/CardDemo.ca7:367] [app/scheduler/CardDemo.ca7:394] [app/scheduler/CardDemo.ca7:421] | ◐ headers and JCL only |
| `reports` | [app/jcl/TRANREPT.jcl:37] [app/jcl/TRANREPT.jcl:59] [app/cbl/CBTRN03C.cbl:29-55] [app/jcl/PRTCATBL.jcl:29-45] [app/jcl/CREASTMT.JCL:79-86] [app/cbl/CBSTM03A.CBL:39-40] | ◐ |
| `exportimp` | [app/cbl/CBEXPORT.cbl:35-65] [app/cbl/CBIMPORT.cbl:37-68] [app/jcl/CBEXPORT.jcl:43] [app/jcl/CBIMPORT.jcl:22] | ◐ |
| `waitstep` | [app/jcl/WAITSTEP.jcl:22-26] [app/cbl/COBSWAIT.cbl:23] | ● |
| `abend` kernel | [app/cbl/CBACT04C.cbl:133-135] [app/cbl/CBACT04C.cbl:628-648] [app/cbl/CBTRN02C.cbl:142-144] [app/cbl/CBTRN02C.cbl:707-727] | ● |
| Scheduler relations | CA7: [app/scheduler/CardDemo.ca7:43] [app/scheduler/CardDemo.ca7:70] [app/scheduler/CardDemo.ca7:97] [app/scheduler/CardDemo.ca7:124]; Control-M daily [app/scheduler/CardDemo.controlm:3-25], monthly [app/scheduler/CardDemo.controlm:64-92] | ● |
| Data relations | `DALYTRAN` [app/jcl/POSTTRAN.jcl:30-31]; `DALYREJS(+1)` [app/jcl/POSTTRAN.jcl:34-38]; `SYSTRAN(+1)` [app/jcl/INTCALC.jcl:37-41]; `XREFFIL1` AIX path [app/jcl/INTCALC.jcl:31-32] [app/cbl/CBACT04C.cbl:36-39]; SORTIN [app/jcl/COMBTRAN.jcl:23-26] | ● |

○ Not derivable: which scheduler is live, RACF profiles on the job classes (`OWNER= *NONE*` in the CA7 listing [app/scheduler/CardDemo.ca7:359]), and the nature of `CBPAUP0J` (Q-012).
