# CardDemo - Architecture (as observed)

Lens 3 output of the `interpret` phase. Glyphs: `●` confirmed in source (anchor proves it) · `◐` inferred · `○` gap. Every anchor is `[app/path:lines]`. Anomaly findings are referenced by their unit-local aliases (`A-INT-nn`, `A-TRP-nn`, `A-AUT-nn`, from `retrospec/ledger/anomaly-judgments/`), business rules by `BR-INT-nn` / `BR-TRP-nn` / `BR-AUT-nn` (from `retrospec/ledger/rules-fragments/`), open questions by `Q-001..Q-016` (`retrospec/questions.md`), ADRs by `ADR-NNNN` (`retrospec/adrs/`).

Scope statement. Of the 15 units in `retrospec/ledger/units.json`, three were excavated (`interest-calculation`, `transaction-posting`, `authentication-and-session`); the other twelve are **out of scope by declaration** (`analysis.scope_units`) and are described here only at inventory / JCL / CSD level, graded `◐` or `○`. Counts come from `retrospec/ledger/inventory.json` (240 files, 57 116 lines; 44 `.cbl`, 62 `.cpy`, 46 `.jcl`, 21 `.bms`, 4 `.csd`) and are never re-counted here.

---

## 1. Overview

**What the system is.** CardDemo is a credit-card account servicing application: customers hold accounts, accounts carry cards (through a card cross-reference), daily card transactions are validated and posted to account balances and to a transaction master, monthly interest is accrued from per-category balances at disclosure-group rates, and users (administrators and standard users) sign on to a 3270 menu to view and maintain accounts, cards, transactions and users. ● The self-description on the sign-on screen is "This is a Credit Card Demo Application for Mainframe Modernization" and the title constant reads "AWS Mainframe Modernization" / "CardDemo" [app/bms/COSGN00.bms:94-99] [app/cpy/COTTL01Y.cpy:17-24].

**Two runtime styles, one data store.**

1. **CICS pseudo-conversational online.** ● Every online program ends its leg with `EXEC CICS RETURN TRANSID(...) COMMAREA(CARDDEMO-COMMAREA)` and re-enters on the next attention key; program-to-program transfer is `EXEC CICS XCTL ... COMMAREA(CARDDEMO-COMMAREA)` [app/cbl/COSGN00C.cbl:98-102] [app/cbl/COSGN00C.cbl:230-240] [app/cbl/COMEN01C.cbl:156-159]. ● Screens are BMS maps (`MODE=INOUT`, 24x80) with generated symbolic copybooks [app/bms/COSGN00.bms:19-28] [app/cpy-bms/COSGN00.CPY:17-18]. ● Resources are defined in one CSD group `CARDDEMO`, as `DEFINE FILE`, `DEFINE MAPSET`, `DEFINE PROGRAM`, `DEFINE TRANSACTION`, `DEFINE LIBRARY` and one `DEFINE TDQUEUE(JOBS)` statement (the CSD is 503 lines of definitions; per-type totals are not re-counted here) [app/csd/CARDDEMO.CSD:1-2] [app/csd/CARDDEMO.CSD:100] [app/csd/CARDDEMO.CSD:173] [app/csd/CARDDEMO.CSD:306] [app/csd/CARDDEMO.CSD:489] [app/csd/CARDDEMO.CSD:499-503].
2. **Batch job chains.** ● Batch COBOL programs (`CB*`) run under JCL single steps, read/write the same VSAM clusters as CICS, and are sequenced by a scheduler: a CA7 listing and a Control-M XML export both exist under `app/scheduler/` [app/scheduler/CardDemo.ca7:18-19] [app/scheduler/CardDemo.controlm:3-4]. ● Batch and online are reconciled around the shared files by CICS `CEMT SET FIL(...) CLO` / `OPE` commands issued from JCL through SDSF [app/jcl/CLOSEFIL.jcl:22-30] [app/jcl/OPENFIL.jcl:22-30].

**One data store: VSAM KSDS.** ● All eight CICS files are `DSNAME(AWS.M2.CARDDEMO.*.VSAM.KSDS)` or their AIX paths [app/csd/CARDDEMO.CSD:1-2] [app/csd/CARDDEMO.CSD:13-14] [app/csd/CARDDEMO.CSD:25-26] [app/csd/CARDDEMO.CSD:37-39] [app/csd/CARDDEMO.CSD:50-52] [app/csd/CARDDEMO.CSD:63-65] [app/csd/CARDDEMO.CSD:76-77] [app/csd/CARDDEMO.CSD:88-89]. ● The excavated batch programs use no SQL, no CICS, no MQ: only VSAM/QSAM I/O plus `CEE3ABD` [app/cbl/CBACT04C.cbl:27-56] [app/cbl/CBTRN02C.cbl:28-61]. ● Timestamps are nevertheless formatted in DB2 style (`YYYY-MM-DD-HH.MM.SS.hh0000`) by a hand-written `Z-GET-DB2-FORMAT-TIMESTAMP` paragraph in each batch program [app/cbl/CBACT04C.cbl:613-626] [app/cbl/CBTRN02C.cbl:692-705]. ◐ DB2, IMS and MQ appear only in the optional extension trees `app/app-transaction-type-db2/`, `app/app-authorization-ims-db2-mq/`, `app/app-vsam-mq/` (see §2, units 11-12 and the unassigned files), which are out of scope. See ADR-0001.

---

## 2. Module map (every unit of `units.json`)

Excavation status: **EXCAVATED** (deep evidence, anchored detail below) or **OUT OF SCOPE** (declared; inventory/JCL/CSD level, `◐`/`○`).

### 2.1 `authentication-and-session` - EXCAVATED

| Artefact | Role | Anchor |
|---|---|---|
| `COSGN00C` (transaction `CC00`) | Sign-on screen; credential check by VSAM record compare; routes by user type | ● [app/cbl/COSGN00C.cbl:23] [app/cbl/COSGN00C.cbl:36-37] [app/csd/CARDDEMO.CSD:378-385] |
| `COSGN00.bms` / `COSGN00.CPY` | Sign-on map (`USERID`, `PASSWD` 8 chars, `PASSWD` is `DRK,FSET` with `INITIAL='________'`) | ● [app/bms/COSGN00.bms:156-160] [app/bms/COSGN00.bms:175-180] |
| `COCOM01Y` (`CARDDEMO-COMMAREA`) | The shared session record of every online program | ● [app/cpy/COCOM01Y.cpy:19-44] |
| `CSUSR01Y` (`SEC-USER-DATA`) | Credential record, `SEC-USR-PWD PIC X(08)` clear text, `SEC-USR-TYPE PIC X(01)` | ● [app/cpy/CSUSR01Y.cpy:17-23] |
| `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y` | Titles, date/time work area, common messages (god nodes: fan-in 20 each per `parse.sh lens god-nodes`) | ● [app/cpy/COTTL01Y.cpy:17-24] [app/cpy/CSDAT01Y.cpy:17-55] [app/cpy/CSMSG01Y.cpy:17-21] |
| `DUSRSECJ.jcl` | IEBGENER in-stream seed users -> `USRSEC.PS`; IDCAMS DELETE/DEFINE/REPRO of `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` `KEYS(8,0) RECORDSIZE(80,80) REUSE` | ● [app/jcl/DUSRSECJ.jcl:32-52] [app/jcl/DUSRSECJ.jcl:58-87] |

Key facts. ● Authentication is `IF SEC-USR-PWD = WS-USER-PWD` after `FUNCTION UPPER-CASE` on both id and password; no `EXEC CICS SIGNON`, `RESSEC(NO) CMDSEC(NO)` on `CC00` [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:221-223] [app/csd/CARDDEMO.CSD:385] (A-AUT-01, A-AUT-03, BR-AUT-10, BR-AUT-24). ● On success five commarea fields are set (`CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT`) and control goes by XCTL to `COADM01C` if `CDEMO-USRTYP-ADMIN` else to `COMEN01C` [app/cbl/COSGN00C.cbl:224-240] [app/cpy/COCOM01Y.cpy:26-31] (BR-AUT-11, BR-AUT-12). ● The menus accept any non-empty commarea as proof of sign-on (`IF EIBCALEN = 0` is the only guard) [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] (BR-AUT-19, A-AUT-03).

### 2.2 `user-administration` - OUT OF SCOPE

◐ Programs `COADM01C` (admin menu, "Admin Menu for Admin users"), `COUSR00C`..`COUSR03C` (list/add/update/delete users on `USRSEC`) with their maps [app/cbl/COADM01C.cbl:5] [app/cbl/COUSR00C.cbl:5] [app/cbl/COUSR01C.cbl:5] [app/cbl/COUSR02C.cbl:5] [app/cbl/COUSR03C.cbl:5]. ● CSD transactions `CA00`, `CU00`..`CU03` [app/csd/CARDDEMO.CSD:327-328] [app/csd/CARDDEMO.CSD:449-480]. ● Admin menu table `COADM02Y` carries 6 options including two "Db2 release" additions (`COTRTLIC`) [app/cpy/COADM02Y.cpy:22-50]. ● Targeted spans only: `COUSR01C` `EXEC CICS WRITE` [app/cbl/COUSR01C.cbl:240], `COUSR02C` `READ ... UPDATE` + `REWRITE` [app/cbl/COUSR02C.cbl:322-328] [app/cbl/COUSR02C.cbl:360], `COUSR03C` `READ ... UPDATE` + `DELETE` [app/cbl/COUSR03C.cbl:269-275] [app/cbl/COUSR03C.cbl:307]. ○ Validation rules of user maintenance not read.

### 2.3 `menu-navigation` - OUT OF SCOPE (targeted spans read for the session contract)

● `COMEN01C` ("Main Menu for the Regular users", transaction `CM00`) dispatches by `EXEC CICS XCTL PROGRAM(CDEMO-MENU-OPT-PGMNAME(WS-OPTION)) COMMAREA(CARDDEMO-COMMAREA)` from a static option table `COMEN02Y` (`CDEMO-MENU-OPT-COUNT VALUE 11`, entries `OCCURS 12 TIMES`, each with a program name and a user-type letter) [app/cbl/COMEN01C.cbl:5] [app/cbl/COMEN01C.cbl:156-159] [app/cpy/COMEN02Y.cpy:21] [app/cpy/COMEN02Y.cpy:93-98] [app/csd/CARDDEMO.CSD:399-400]. ● Admin-only options are enforced in the menu from the commarea type: `IF CDEMO-USRTYP-USER AND CDEMO-MENU-OPT-USRTYPE(WS-OPTION) = 'A'` -> "No access - Admin Only option..." [app/cbl/COMEN01C.cbl:136-141]. ● Option 11 (`COPAUS0C`, "Pending Authorization View") is guarded by `EXEC CICS INQUIRE PROGRAM ... NOHANDLE`, i.e. the menu tolerates the optional authorization extension being absent [app/cbl/COMEN01C.cbl:147-159] [app/cpy/COMEN02Y.cpy:86-90]. ● Sign-off is `XCTL PROGRAM(CDEMO-TO-PROGRAM)` without commarea, `CDEMO-TO-PROGRAM` defaulted to `'COSGN00C'` [app/cbl/COMEN01C.cbl:196-203] (BR-AUT-18).

### 2.4 `card-management` - OUT OF SCOPE

◐ `COCRDLIC` (list), `COCRDSLC` (detail), `COCRDUPC` (update) over `CARDDAT`/`CARDAIX`/`CCXREF` [app/cbl/COCRDLIC.cbl:4] [app/cbl/COCRDSLC.cbl:4] [app/cbl/COCRDUPC.cbl:4]. ● Card master `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS` `KEYS(16 0) RECORDSIZE(150 150) SHAREOPTIONS(2 3)` with AIX `KEYS(11 16) NONUNIQUEKEY UPGRADE` on the account id, defined by `CARDFILE.jcl` which also closes/opens `CARDDAT`/`CARDAIX` in CICS [app/jcl/CARDFILE.jcl:50-56] [app/jcl/CARDFILE.jcl:83-88] [app/jcl/CARDFILE.jcl:22-27] [app/jcl/CARDFILE.jcl:118-123]. ● Cross-reference `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` `KEYS(16 0) RECORDSIZE(50 50)` with AIX `KEYS(11,25) NONUNIQUEKEY UPGRADE` [app/jcl/XREFFILE.jcl:39-45] [app/jcl/XREFFILE.jcl:72-77]. ● Record layouts `CVACT02Y` (`CARD-RECORD`, RECLN 150) and `CVACT03Y` (`CARD-XREF-RECORD`, RECLN 50) [app/cpy/CVACT02Y.cpy:4-11] [app/cpy/CVACT03Y.cpy:4-8]. ● `CVCRD01Y` is a CICS work area (`CCARD-AID` 88-levels, `CC-ACCT-ID`, `CC-CARD-NUM`, `CC-CUST-ID`), not a record [app/cpy/CVCRD01Y.cpy:1-42].

### 2.5 `account-management` - OUT OF SCOPE (targeted spans)

◐ Online `COACTVWC` (view, `CAVW`) and `COACTUPC` (update, `CAUP`) [app/cbl/COACTVWC.cbl:4] [app/cbl/COACTUPC.cbl:4] [app/csd/CARDDEMO.CSD:306-318]. ● `COACTUPC` is the only online program seen to implement an optimistic-lock pattern: `EXEC CICS READ ... UPDATE` on account and customer and a `DATA-WAS-CHANGED-BEFORE-UPDATE` test before rewriting [app/cbl/COACTUPC.cbl:3894-3896] [app/cbl/COACTUPC.cbl:3921-3923] [app/cbl/COACTUPC.cbl:3950]. ● Batch readers `CBACT01C` ("READ THE ACCOUNT FILE AND WRITE INTO FILES": sequential read of `ACCTFILE`, three output flavours), `CBACT02C` (card file print), `CBACT03C` (xref print) [app/cbl/CBACT01C.cbl:5] [app/cbl/CBACT01C.cbl:29-47] [app/cbl/CBACT02C.cbl:5] [app/cbl/CBACT03C.cbl:5]. ● Account master `KEYS(11 0) RECORDSIZE(300 300) SHAREOPTIONS(2 3)` [app/jcl/ACCTFILE.jcl:36-42]; layout `CVACT01Y` (`ACCOUNT-RECORD`, RECLN 300, typo `ACCT-EXPIRAION-DATE` verbatim) [app/cpy/CVACT01Y.cpy:4-17]. ● `READACCT` runs `CBACT01C` and sits in a CA7 chain `CLOSEFIL -> READACCT -> READCARD -> READCUST -> READXREF -> WAITSTEP -> OPENFIL` [app/jcl/READACCT.jcl:32] [app/scheduler/CardDemo.ca7:340] [app/scheduler/CardDemo.ca7:367] [app/scheduler/CardDemo.ca7:394] [app/scheduler/CardDemo.ca7:421] [app/scheduler/CardDemo.ca7:448] [app/scheduler/CardDemo.ca7:453].

### 2.6 `interest-calculation` - EXCAVATED

| Artefact | Role | Anchor |
|---|---|---|
| `CBACT04C` | Batch interest calculator; `PROCEDURE DIVISION USING EXTERNAL-PARMS` (`PARM-DATE PIC X(10)`) | ● [app/cbl/CBACT04C.cbl:23] [app/cbl/CBACT04C.cbl:175-180] |
| Files | `TCATBALF` (driver, INPUT sequential), `XREFFILE` + AIX path (`ALTERNATE RECORD KEY IS FD-XREF-ACCT-ID`), `ACCTFILE` (I-O), `DISCGRP` (INPUT), `TRANSACT` (OUTPUT sequential) | ● [app/cbl/CBACT04C.cbl:28-56] [app/cbl/CBACT04C.cbl:36-39] |
| `CVTRA01Y` (`TRAN-CAT-BAL-RECORD`) | Balance per (account, type, category), RECLN 50, `TRAN-CAT-BAL PIC S9(09)V99` | ● [app/cpy/CVTRA01Y.cpy:4-10] |
| `CVTRA02Y` (`DIS-GROUP-RECORD`) | Rate per (disclosure group, type, category), `DIS-INT-RATE PIC S9(04)V99` | ● [app/cpy/CVTRA02Y.cpy:4-10] |
| `INTCALC.jcl` | `STEP15 EXEC PGM=CBACT04C,PARM='2022071800'`; output `AWS.M2.CARDDEMO.SYSTRAN(+1)` LRECL 350 | ● [app/jcl/INTCALC.jcl:22] [app/jcl/INTCALC.jcl:27-41] |
| `DISCGRP.jcl` | Delete/define/REPRO of the rate KSDS from `AWS.M2.CARDDEMO.DISCGRP.PS` | ● [app/jcl/DISCGRP.jcl:22-61] |
| `discgrp.txt` | ASCII image of the rate table (groups `A000000000`, `DEFAULT`, `ZEROAPR`) | ◐ [app/data/ASCII/discgrp.txt:1-51] |

Key facts. ● Control break on `TRANCAT-ACCT-ID`; the flush `1050-UPDATE-ACCOUNT` (`ADD WS-TOTAL-INT TO ACCT-CURR-BAL`, reset of cycle credit/debit, `REWRITE`) runs only for the *previous* account; the EOF flush sits in an unreachable `ELSE`, so the last account is never updated [app/cbl/CBACT04C.cbl:188-222] [app/cbl/CBACT04C.cbl:350-356] (A-INT-01, A-INT-02, BR-INT-21, BR-INT-22). ● Formula `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`, no `ROUNDED` [app/cbl/CBACT04C.cbl:464-465] (BR-INT-01, BR-INT-02). ● Rate lookup with `'DEFAULT'` group fallback on status `'23'`; second miss abends [app/cbl/CBACT04C.cbl:416-460] (BR-INT-07, BR-INT-08, A-INT-09). ● `TRAN-ID = PARM-DATE || WS-TRANID-SUFFIX` (6 digits restarting at 000001 each run), type `'01'`, category `'05'`, source `'System'` [app/cbl/CBACT04C.cbl:474-484] (BR-INT-11, BR-INT-13, A-INT-05). ● `1400-COMPUTE-FEES` is an empty stub on the money path [app/cbl/CBACT04C.cbl:518-520] (A-INT-03, BR-INT-31). ● Scheduling: Control-M folder `MONTHLY-InterestCalculation`: `CLOSEFIL -> INTCALC -> COMBTRAN -> WAITSTEP -> OPENFIL`; weekly folder `WEEKLY-DisclosureGroupsRefresh`: `CLOSEFIL -> DISCGRP -> WAITSTEP -> OPENFIL` [app/scheduler/CardDemo.controlm:64-92] [app/scheduler/CardDemo.controlm:32-56].

### 2.7 `transaction-posting` - EXCAVATED

| Artefact | Role | Anchor |
|---|---|---|
| `CBTRN02C` | Daily validation and posting; six files: `DALYTRAN` (INPUT), `TRANFILE` (**OUTPUT**), `XREFFILE`, `DALYREJS` (OUTPUT), `ACCTFILE` (I-O), `TCATBALF` (I-O) | ● [app/cbl/CBTRN02C.cbl:23] [app/cbl/CBTRN02C.cbl:28-61] [app/cbl/CBTRN02C.cbl:256] |
| `CBTRN01C` | Lookup-only predecessor: same header, no WRITE, no JCL trigger | ● [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN01C.cbl:254-345] |
| `CVTRA06Y` (`DALYTRAN-RECORD`) / `CVTRA05Y` (`TRAN-RECORD`) | Field-for-field identical 350-byte layouts; `TRAN-PROC-TS` at offset 304 = AIX key | ● [app/cpy/CVTRA06Y.cpy:4-18] [app/cpy/CVTRA05Y.cpy:4-18] [app/jcl/TRANFILE.jcl:82-86] |
| `POSTTRAN.jcl` | `STEP15 EXEC PGM=CBTRN02C`; rejects to `AWS.M2.CARDDEMO.DALYREJS(+1)` LRECL 430 | ● [app/jcl/POSTTRAN.jcl:23-42] |
| `TRANFILE.jcl` / `TRANIDX.jcl` | CEMT close, delete/define KSDS `KEYS(16 0) RECORDSIZE(350 350) SHAREOPTIONS(2 3)`, REPRO seed, AIX `KEYS(26 304) NONUNIQUEKEY UPGRADE`, PATH, BLDINDEX, CEMT open; TRANIDX repeats the AIX steps alone | ● [app/jcl/TRANFILE.jcl:22-27] [app/jcl/TRANFILE.jcl:49-62] [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANFILE.jcl:116-121] [app/jcl/TRANIDX.jcl:22-55] |
| `COMBTRAN.jcl` | SORT `TRANSACT.BKUP(0)` + `SYSTRAN(0)` on `TRAN-ID` -> `TRANSACT.COMBINED(+1)`; REPRO into the master | ● [app/jcl/COMBTRAN.jcl:22-37] [app/jcl/COMBTRAN.jcl:41-49] |
| `DALYREJS.jcl` | GDG base `LIMIT(5) SCRATCH` | ● [app/jcl/DALYREJS.jcl:24-28] |

Key facts. ● Validation = xref existence (100), account existence (101), overlimit `ACCT-CREDIT-LIMIT >= ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` (102), expiry string compare (103); `* ADD MORE VALIDATIONS HERE` [app/cbl/CBTRN02C.cbl:370-378] [app/cbl/CBTRN02C.cbl:380-420] (BR-TRP-01..05, A-TRP-10). ● Posting order per transaction: `TCATBAL` create-or-add -> account `REWRITE` (INVALID KEY only, reason 109 dead) -> transaction master `WRITE` (abend on any non-`'00'`); no checkpoint [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:467-542] [app/cbl/CBTRN02C.cbl:545-579] (BR-TRP-10, A-TRP-01, A-TRP-02). ● `RETURN-CODE = 4` when rejects exist [app/cbl/CBTRN02C.cbl:229-231] (BR-TRP-17). ● CA7 daily chain `CLOSEFIL -> CBPAUP0J -> POSTTRAN -> WAITSTEP -> OPENFIL` [app/scheduler/CardDemo.ca7:18] [app/scheduler/CardDemo.ca7:42-43] [app/scheduler/CardDemo.ca7:70] [app/scheduler/CardDemo.ca7:97] [app/scheduler/CardDemo.ca7:124].

### 2.8 `transaction-inquiry` - OUT OF SCOPE (targeted spans)

◐ `COTRN00C` (list), `COTRN01C` (view), `COTRN02C` (add) over `TRANSACT` [app/cbl/COTRN00C.cbl:5] [app/cbl/COTRN01C.cbl:5] [app/cbl/COTRN02C.cbl:5]; CSD `CT00`..`CT02` [app/csd/CARDDEMO.CSD:419-440]. ● `COTRN02C` generates the new `TRAN-ID` online by `STARTBR` + `READPREV` on the master (last key) then `ADD 1 TO WS-TRAN-ID-N` and `EXEC CICS WRITE` [app/cbl/COTRN02C.cbl:644-647] [app/cbl/COTRN02C.cbl:675-679] [app/cbl/COTRN02C.cbl:448-451] [app/cbl/COTRN02C.cbl:713-718]. ● It validates dates by `CALL`ing the shared utility `CSUTLDTC` (unassigned file) [app/cbl/COTRN02C.cbl:62-69] [app/cbl/COTRN02C.cbl:389-391] [app/cbl/CSUTLDTC.cbl:20].

### 2.9 `bill-payment` - OUT OF SCOPE (targeted spans)

◐ `COBIL00C` ("Bill Payment - Pay account balance in full", `CB00`) [app/cbl/COBIL00C.cbl:5] [app/csd/CARDDEMO.CSD:337-338]. ● It is an **online writer of both shared money files**: `EXEC CICS READ ... UPDATE` + `REWRITE` on `ACCTDAT` (`COMPUTE ACCT-CURR-BAL = ACCT-CURR-BAL - TRAN-AMT`), and a `WRITE` to `TRANSACT` with a transaction built as type `'02'`, category `2`, source `'POS TERM'`, description `'BILL PAYMENT - ONLINE'`, id = last key + 1 [app/cbl/COBIL00C.cbl:345-351] [app/cbl/COBIL00C.cbl:379] [app/cbl/COBIL00C.cbl:216-224] [app/cbl/COBIL00C.cbl:234] [app/cbl/COBIL00C.cbl:512-517]. ○ Whether it also updates `TCATBALF` (no CICS FILE for it exists in the CSD) is not read.

### 2.10 `customer-data-management` - OUT OF SCOPE

◐ `CBCUS01C` prints the customer file [app/cbl/CBCUS01C.cbl:5] [app/cbl/CBCUS01C.cbl:29]. ● `CBEXPORT` ("Export Customer Data for Branch Migration") reads customer, account, xref, transaction and card files and writes one `EXPORT-RECORD` stream (`EXPORT-REC-TYPE X(1)`, `EXPORT-BRANCH-ID X(4)`, `EXPORT-REGION-CODE X(5)`, `EXPORT-RECORD-DATA X(460)` redefined per type) to `AWS.M2.CARDDEMO.EXPORT.DATA` (KSDS `KEYS(4 28)`) [app/cbl/CBEXPORT.cbl:8] [app/cbl/CBEXPORT.cbl:35-65] [app/cpy/CVEXPORT.cpy:9-19] [app/jcl/CBEXPORT.jcl:30-38]. ● `CBIMPORT` reverses it into `*.IMPORT` flat files plus an error file [app/cbl/CBIMPORT.cbl:8] [app/cbl/CBIMPORT.cbl:37-68] [app/jcl/CBIMPORT.jcl:29-44]. ● Customer master `KEYS(9 0) RECORDSIZE(500 500)`; layout `CVCUS01Y` (`CUSTOMER-RECORD`, RECLN 500, contains `CUST-SSN PIC 9(09)`, `CUST-FICO-CREDIT-SCORE PIC 9(03)`) [app/jcl/CUSTFILE.jcl:46-52] [app/cpy/CVCUS01Y.cpy:4-23]. ◐ This is the only "external system" boundary visible in the core tree (branch migration); the counterpart system is not in the repository (○).

### 2.11 `transaction-type-reference` - OUT OF SCOPE

● Two parallel stores exist for the same reference data: VSAM `AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS` (`KEYS(2 0) RECORDSIZE(60 60) SHAREOPTIONS(1 4)`) and `TRANCATG.VSAM.KSDS` (`KEYS(6 0) RECORDSIZE(60 60)`) loaded by `TRANTYPE.jcl` / `TRANCATG.jcl` [app/jcl/TRANTYPE.jcl:36-42] [app/jcl/TRANCATG.jcl:36-42], with layouts `CVTRA03Y` (`TRAN-TYPE-RECORD`) and `CVTRA04Y` (`TRAN-CAT-RECORD`, key `TRAN-TYPE-CD` + `TRAN-CAT-CD`) [app/cpy/CVTRA03Y.cpy:4-7] [app/cpy/CVTRA04Y.cpy:4-9]; and DB2 tables `CARDDEMO.TRANSACTION_TYPE` maintained by `COTRTUPC` (embedded static SQL, `EXEC SQL INCLUDE DCLTRTYP`) in the extension tree [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:282-288] [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545]. ◐ The extension README describes a weekly extract (`TRANEXTR`) that regenerates the VSAM files from DB2 [app/app-transaction-type-db2/README.md:45-47]; scheduled in Control-M `WEEKLY-TransactionTypesDBRefresh` [app/scheduler/CardDemo.controlm:26-31] [app/scheduler/CardDemo.controlm:57-63]. ● Neither excavated batch program validates type/category codes against either store [app/cbl/CBTRN02C.cbl:28-61] (A-TRP-10, Q-016).

### 2.12 `authorization-processing` - OUT OF SCOPE

◐ Extension "Credit Card Authorizations with IMS, DB2, and MQ": `COPAUA0C` consumes MQ requests (`MQOPEN`/`MQGET`/`MQPUT1`) and stores authorizations in IMS via `EXEC DLI`; `COPAUS0C`/`COPAUS1C`/`COPAUS2C` are the pending-authorization screens; `CBPAUP0C` purges expired authorizations and is the only batch program seen to take checkpoints (`EXEC DLI CHKP`) [app/app-authorization-ims-db2-mq/README.md:1-7] [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262] [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:400] [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:758] [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:913] [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:355]. ● Its CSD group defines transactions `CP00`, `CPVS`, `CPVD` [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-60]. ● `CBPAUP0J` (its purge job) is wired into the core daily CA7 chain ahead of `POSTTRAN` although no JCL of that name exists under `app/jcl/` [app/scheduler/CardDemo.ca7:42-43] (Q-012).

### 2.13 `statements` - OUT OF SCOPE

◐ `CBSTM03A` ("Print Account Statements from Transaction data") writes text and HTML statements; `CBSTM03B` is its file-access subprogram [app/cbl/CBSTM03A.CBL:8] [app/cbl/CBSTM03A.CBL:39-40] [app/cbl/CBSTM03B.CBL:8]. ● `CBSTM03A` uses `ALTER ... TO PROCEED TO` / `GO TO` to select the file-open paragraph [app/cbl/CBSTM03A.CBL:298-312]. ● `CREASTMT.JCL` sorts the transaction master into `TRXFL.SEQ`, REPROs it into a `KEYS(32 0)` KSDS and runs `CBSTM03A` against xref, account and customer [app/jcl/CREASTMT.JCL:29-33] [app/jcl/CREASTMT.JCL:44-48] [app/jcl/CREASTMT.JCL:79-86]. ● CA7: `CLOSEFIL -> CREASTMT -> TXT2PDF1 -> WAITSTEP -> OPENFIL` [app/scheduler/CardDemo.ca7:468] [app/scheduler/CardDemo.ca7:495] [app/scheduler/CardDemo.ca7:522] [app/scheduler/CardDemo.ca7:527].

### 2.14 `reporting` - OUT OF SCOPE (one online span read)

◐ `CBTRN03C` ("Print the transaction detail report") reads a sorted transaction extract plus xref, type and category files and a date-parameter file [app/cbl/CBTRN03C.cbl:5] [app/cbl/CBTRN03C.cbl:29-55]; report layouts in `CVTRA07Y` [app/cpy/CVTRA07Y.cpy:4-30]. ● `TRANREPT.jcl`: REPRO via `PROC=REPROC`, SORT with hard-coded `PARM-START-DATE,C'2022-01-01'` / `PARM-END-DATE,C'2022-07-06'` into `TRANSACT.DALY(+1)`, then `CBTRN03C` [app/jcl/TRANREPT.jcl:23] [app/jcl/TRANREPT.jcl:37] [app/jcl/TRANREPT.jcl:43-44] [app/jcl/TRANREPT.jcl:59]. ● `CORPT00C` ("Print Transaction reports by submitting batch", `CR00`) submits JCL from CICS by `EXEC CICS WRITEQ TD QUEUE('JOBS')`, an extrapartition TD queue `DDNAME(INREADER)` [app/cbl/CORPT00C.cbl:5] [app/cbl/CORPT00C.cbl:517-522] [app/csd/CARDDEMO.CSD:499-503]. ● `PRTCATBL` prints the category balances (REPRO to `TCATBALF.BKUP(+1)`, SORT to `TCATBALF.REPT`) [app/jcl/PRTCATBL.jcl:29-45] [app/scheduler/CardDemo.ca7:537]. ● GDG bases for `TRANSACT.BKUP`, `TRANSACT.DALY`, `TRANREPT`, `TCATBALF.BKUP`, `SYSTRAN`, `TRANSACT.COMBINED`, all `LIMIT(5)` [app/jcl/DEFGDGB.jcl:24-56].

### 2.15 `batch-orchestration` - OUT OF SCOPE (read as substrate for this document)

● `CARDDEMO.CSD` (all CICS resources, §1), the CA7 listing and the Control-M export (§4), `WAITSTEP.jcl` running `COBSWAIT` with an in-stream centiseconds value (`00003600` = 36 s) to pace the chains [app/jcl/WAITSTEP.jcl:22-26] [app/cbl/COBSWAIT.cbl:23], `CBADMCDJ.jcl` (`DFHCSDUP`, resource creation) [app/jcl/CBADMCDJ.jcl:27], `INTRDRJ1.JCL` (IDCAMS/IEBGENER to the internal reader) [app/jcl/INTRDRJ1.JCL:6] [app/jcl/INTRDRJ1.JCL:14]. ◐ `COBDATFT.asm`, `MVSWAIT.asm`, the two macros and `CSUTLDWY.cpy` are date/wait utilities, not read.

### 2.16 Unassigned files worth naming

● `CLOSEFIL.jcl` / `OPENFIL.jcl` (the CEMT bracket, §3.3) and `TRANBKP.jcl` ("REPRO and Delete Transaction Master": REPRO to `TRANSACT.BKUP(+1)` then IDCAMS `DELETE` + `DEFINE` of the KSDS, Control-M `DAILY-TransactionBackup`) [app/jcl/TRANBKP.jcl:23-33] [app/jcl/TRANBKP.jcl:37-45] [app/jcl/TRANBKP.jcl:51-67] [app/scheduler/CardDemo.controlm:8-13]. ● `CSUTLDTC.cbl` (date validation utility called by online programs) [app/cbl/CSUTLDTC.cbl:20]. ● `app/app-vsam-mq/` (MQ request/response over VSAM: `CODATE01`, `COACCT01`) [app/app-vsam-mq/README.md:8] [app/app-vsam-mq/README.md:33-34]. ● `LISTCAT.txt` is a catalog snapshot used as evidence for dataset attributes [app/catlg/LISTCAT.txt:3846] [app/catlg/LISTCAT.txt:3868-3869].

---

## 3. Integration mechanisms

### 3.1 Commarea + XCTL (online)

● One copybook, `COCOM01Y`, is the whole inter-program contract: `CDEMO-GENERAL-INFO` (from/to tranid and program, user id, user type, `CDEMO-PGM-CONTEXT` enter/re-enter flag), `CDEMO-CUSTOMER-INFO`, `CDEMO-ACCOUNT-INFO`, `CDEMO-CARD-INFO`, `CDEMO-MORE-INFO` (last map/mapset) [app/cpy/COCOM01Y.cpy:19-44]. ● It is copied by the 16 core online programs listed in the unit data dictionary and has fan-in 19 in the substrate graph (`parse.sh lens god-nodes`) [app/cpy/COCOM01Y.cpy:19]. ● Receivers copy `DFHCOMMAREA(1:EIBCALEN)` into working storage; some programs append their own state after the shared part (`DFHCOMMAREA(LENGTH OF CARDDEMO-COMMAREA + 1:...)`) [app/cbl/COMEN01C.cbl:86] [app/cbl/COACTVWC.cbl:288-290]. ● Transfer is always `XCTL` (no `LINK` found in the online programs grepped: `COMEN01C`, `COADM01C`, `COBIL00C`, `COACTUPC`, `COCRDUPC`, `COTRN02C`, `CORPT00C`, `COUSR01C`..`COUSR03C`) [app/cbl/COMEN01C.cbl:156-159] [app/cbl/COADM01C.cbl:146] [app/cbl/COBIL00C.cbl:282]. See ADR-0003, ADR-0009.

### 3.2 VSAM files shared between online and batch

| CICS FILE | Dataset | Online writers (targeted spans) | Batch writers | Anchor |
|---|---|---|---|---|
| `ACCTDAT` | `ACCTDATA.VSAM.KSDS` | `COACTUPC` (REWRITE), `COBIL00C` (REWRITE) | `CBTRN02C` (REWRITE), `CBACT04C` (REWRITE) | ● [app/csd/CARDDEMO.CSD:1-2] [app/cbl/COBIL00C.cbl:379] [app/cbl/CBTRN02C.cbl:554] [app/cbl/CBACT04C.cbl:356] |
| `TRANSACT` (+ `CXACAIX` is the xref AIX path; the transaction AIX has no CICS FILE in the CSD) | `TRANSACT.VSAM.KSDS` | `COBIL00C`, `COTRN02C` (WRITE) | `CBTRN02C` (OPEN OUTPUT + WRITE), IDCAMS REPRO in `TRANFILE`, `COMBTRAN`, delete in `TRANBKP` | ● [app/csd/CARDDEMO.CSD:76-77] [app/cbl/COBIL00C.cbl:512] [app/cbl/COTRN02C.cbl:713] [app/cbl/CBTRN02C.cbl:256] [app/jcl/COMBTRAN.jcl:41-49] [app/jcl/TRANBKP.jcl:40-41] |
| `CCXREF` / `CXACAIX` | `CARDXREF.VSAM.KSDS` / `.AIX.PATH` | none seen | read by `CBTRN02C`, `CBACT04C` (AIX) | ● [app/csd/CARDDEMO.CSD:37-39] [app/csd/CARDDEMO.CSD:63-65] [app/cbl/CBACT04C.cbl:36-39] |
| `CARDDAT` / `CARDAIX` | `CARDDATA.VSAM.KSDS` / `.AIX.PATH` | `COCRDUPC` (◐) | `CBACT02C` read | ● [app/csd/CARDDEMO.CSD:13-14] [app/csd/CARDDEMO.CSD:25-26] |
| `CUSTDAT` | `CUSTDATA.VSAM.KSDS` | `COACTUPC` (◐ READ UPDATE seen) | `CBEXPORT` read | ● [app/csd/CARDDEMO.CSD:50-52] [app/cbl/COACTUPC.cbl:3921-3923] |
| `USRSEC` | `USRSEC.VSAM.KSDS` | `COUSR01C`..`COUSR03C` | `DUSRSECJ` (delete/define/REPRO) | ● [app/csd/CARDDEMO.CSD:88-89] [app/jcl/DUSRSECJ.jcl:58-87] |
| (none) | `TCATBALF.VSAM.KSDS` | none (no CICS FILE definition; grep of the CSD for `TCATBAL` is empty) | `CBTRN02C` (WRITE/REWRITE), `CBACT04C` (read) | ● [app/jcl/TCATBALF.jcl:36-42] [app/cbl/CBTRN02C.cbl:329] |
| (none) | `DISCGRP.VSAM.KSDS` | none | `DISCGRP` job load, `CBACT04C` read | ● [app/jcl/DISCGRP.jcl:33-49] |

● All core clusters are `SHAREOPTIONS(2 3)` (one writer + readers across regions, no read integrity), except `TRANTYPE` which is `SHAREOPTIONS(1 4)` [app/jcl/ACCTFILE.jcl:42] [app/jcl/TRANFILE.jcl:55] [app/jcl/XREFFILE.jcl:45] [app/jcl/CARDFILE.jcl:56] [app/jcl/CUSTFILE.jcl:52] [app/jcl/TCATBALF.jcl:42] [app/jcl/TRANTYPE.jcl:42]. ● All CICS FILEs are `JOURNAL(NO)`, `RLSACCESS(NO)`, `UPDATEMODEL(LOCKING)` [app/csd/CARDDEMO.CSD:1-8] [app/csd/CARDDEMO.CSD:76-83] [app/csd/CARDDEMO.CSD:88-95].

### 3.3 The CICS CLOSEFIL / OPENFIL bracket around batch

● `CLOSEFIL` issues, via SDSF, `/F CICSAWSA,'CEMT SET FIL(...) CLO'` for `TRANSACT`, `CCXREF`, `ACCTDAT`, `CXACAIX`, `USRSEC`; `OPENFIL` issues the matching `OPE` [app/jcl/CLOSEFIL.jcl:22-30] [app/jcl/OPENFIL.jcl:22-30]. ● Every scheduled chain in both schedulers starts with `CLOSEFIL` and ends with `WAITSTEP -> OPENFIL` (CA7: daily posting, reference loads, readers, statements, category-balance print; Control-M: daily backup, weekly disclosure refresh, monthly interest) [app/scheduler/CardDemo.ca7:18] [app/scheduler/CardDemo.ca7:124] [app/scheduler/CardDemo.ca7:162] [app/scheduler/CardDemo.ca7:216-217] [app/scheduler/CardDemo.ca7:453] [app/scheduler/CardDemo.ca7:527] [app/scheduler/CardDemo.ca7:569] [app/scheduler/CardDemo.controlm:3-25] [app/scheduler/CardDemo.controlm:64-92]. ● The one-off definition jobs carry their own bracket for the files they touch (`TRANFILE`, `CARDFILE`, `CUSTFILE`) [app/jcl/TRANFILE.jcl:22-27] [app/jcl/TRANFILE.jcl:116-121] [app/jcl/CARDFILE.jcl:22-27] [app/jcl/CUSTFILE.jcl:22-26] [app/jcl/CUSTFILE.jcl:76-80]; `DUSRSECJ`, `POSTTRAN`, `INTCALC` carry none and rely on the chain [app/jcl/DUSRSECJ.jcl:19-89] [app/jcl/POSTTRAN.jcl:23-42] [app/jcl/INTCALC.jcl:22-41]. ◐ `TCATBALF` and `DISCGRP` are absent from the CEMT lists because they have no CICS FILE; `CARDDAT`/`CARDAIX`/`CUSTDAT` are absent from `CLOSEFIL` although CICS holds them, so batch jobs that write them (none found among core batch, `CBIMPORT` writes flat files) would run against open CICS files. See ADR-0004, TD-005.

### 3.4 Batch-to-batch: GDGs, SORT, IDCAMS

● Sequential hand-offs between jobs are GDG generations: `DALYREJS(+1)` (rejects), `SYSTRAN(+1)` (interest transactions) consumed as `SYSTRAN(0)` by `COMBTRAN`, `TRANSACT.BKUP(+1)` by `TRANBKP` consumed as `(0)` by `COMBTRAN` and `(+1)` by `TRANREPT`, `TRANSACT.COMBINED(+1)`, `TRANSACT.DALY(+1)`, `TCATBALF.BKUP(+1)`; all bases `LIMIT(5)` [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/INTCALC.jcl:37-41] [app/jcl/COMBTRAN.jcl:23-26] [app/jcl/TRANBKP.jcl:29-33] [app/jcl/TRANREPT.jcl:37-38] [app/jcl/DEFGDGB.jcl:24-56] [app/jcl/DALYREJS.jcl:24-28]. ● DFSORT with `SYMNAMES` is the merge/filter engine (`SORT FIELDS=(TRAN-ID,A)` in `COMBTRAN`; date `INCLUDE COND` in `TRANREPT`) [app/jcl/COMBTRAN.jcl:27-37] [app/jcl/TRANREPT.jcl:43-48]. ● IDCAMS `REPRO` is the only loader of every KSDS (61 inbound edges on `IDCAMS` in the substrate graph, the highest fan-in of the system) [app/jcl/ACCTFILE.jcl:61] [app/jcl/TRANFILE.jcl:67-75] [app/jcl/COMBTRAN.jcl:41-49] [app/jcl/DISCGRP.jcl:54-61]; a shared `PROC=REPROC` wraps it for backups [app/jcl/TRANBKP.jcl:23-24] [app/proc/REPROC.prc:1]. See ADR-0007.

### 3.5 Online-to-batch: TD queue to the internal reader

● `CORPT00C` writes JCL records to TD queue `JOBS` (`TYPE(EXTRA) DDNAME(INREADER) TYPEFILE(OUTPUT) RECORDSIZE(80)`) to submit a report job from a CICS screen [app/cbl/CORPT00C.cbl:517-522] [app/csd/CARDDEMO.CSD:499-503]. ◐ This is the only path by which an online user triggers batch; it bypasses the scheduler chains and therefore the CLOSEFIL/OPENFIL bracket (TD-020).

### 3.6 Uniform conventions found in every batch program (shared kernel, see bounded-contexts.md)

● File-status pattern: `APPL-RESULT` 8/0/12/16 with 88-levels `APPL-AOK`/`APPL-EOF`; `9910-DISPLAY-IO-STATUS` decoding VSAM extended statuses through a `TWO-BYTES-BINARY` redefinition; `9999-ABEND-PROGRAM` = `CALL 'CEE3ABD' USING ABCODE, TIMING` with `ABCODE = 999` [app/cbl/CBACT04C.cbl:133-135] [app/cbl/CBACT04C.cbl:628-648] [app/cbl/CBTRN02C.cbl:142-144] [app/cbl/CBTRN02C.cbl:707-727] (BR-INT-26, BR-TRP-18). ● `CEE3ABD` has fan-in 8 in the substrate graph (`parse.sh lens god-nodes`), i.e. the convention is system-wide.

---

## 4. Runtime topology as observed

```mermaid
flowchart LR
    subgraph CICS["CICS region CICSAWSA"]
        SGN[COSGN00C CC00]
        MEN[COMEN01C CM00 / COADM01C CA00]
        ONL[online programs CO*C: accounts, cards, transactions, bill pay, users, reports]
        TDQ[TDQUEUE JOBS -> INREADER]
    end
    subgraph VSAM["VSAM KSDS AWS.M2.CARDDEMO.*"]
        ACC[(ACCTDATA)]
        TRN[(TRANSACT + AIX on TRAN-PROC-TS)]
        XRF[(CARDXREF + AIX on acct id)]
        CRD[(CARDDATA + AIX on acct id)]
        CUS[(CUSTDATA)]
        USR[(USRSEC)]
        TCB[(TCATBALF - batch only)]
        DGR[(DISCGRP - batch only)]
    end
    subgraph BATCH["Batch chains: CA7 / Control-M"]
        CLO[CLOSEFIL CEMT CLO]
        PST[POSTTRAN CBTRN02C daily]
        INT[INTCALC CBACT04C monthly]
        CMB[COMBTRAN SORT + REPRO]
        BKP[TRANBKP REPRO + DELETE/DEFINE]
        OPN[WAITSTEP -> OPENFIL CEMT OPE]
    end
    DALY[/AWS.M2.CARDDEMO.DALYTRAN.PS - producer unknown/]
    REJ[/DALYREJS GDG/]
    SYS[/SYSTRAN GDG/]
    SGN --> MEN --> ONL
    SGN -.READ.-> USR
    ONL --> ACC
    ONL --> TRN
    ONL --> XRF
    ONL --> CRD
    ONL --> CUS
    ONL --> USR
    ONL --> TDQ
    CLO -.closes TRANSACT CCXREF ACCTDAT CXACAIX USRSEC.-> CICS
    DALY --> PST
    PST --> ACC
    PST --> TCB
    PST --> TRN
    PST --> REJ
    TCB --> INT
    DGR --> INT
    XRF --> INT
    INT --> ACC
    INT --> SYS
    SYS --> CMB
    BKP --> CMB
    CMB --> TRN
    PST --> OPN
    CMB --> OPN
```

Evidence: CICS resources [app/csd/CARDDEMO.CSD:1-95] [app/csd/CARDDEMO.CSD:499-503]; region name `CICSAWSA` [app/jcl/CLOSEFIL.jcl:26]; batch file bindings [app/jcl/POSTTRAN.jcl:28-42] [app/jcl/INTCALC.jcl:27-41] [app/jcl/COMBTRAN.jcl:23-49]; chains [app/scheduler/CardDemo.ca7:18-124] [app/scheduler/CardDemo.controlm:3-92]. ○ The producer of `AWS.M2.CARDDEMO.DALYTRAN.PS` is not in the repository (Q-013). ○ Volumes, number of terminals, region count and RACF configuration are not derivable from the source.

Observed cadence (scheduler definitions, not runtime logs): ● daily `DAILY-TransactionBackup` (Control-M) and `CLOSEFIL -> CBPAUP0J -> POSTTRAN` (CA7); weekly `WEEKLY-TransactionTypesDBRefresh` -> `WEEKLY-DisclosureGroupsRefresh` (`DAYS="SA"`); monthly `MONTHLY-InterestCalculation` [app/scheduler/CardDemo.controlm:3] [app/scheduler/CardDemo.controlm:26] [app/scheduler/CardDemo.controlm:32] [app/scheduler/CardDemo.controlm:64] [app/scheduler/CardDemo.ca7:43] [app/scheduler/CardDemo.ca7:70]. ◐ Two scheduler definitions for overlapping chains (CA7 lists the posting chain, Control-M the backup and interest chains; both list `CLOSEFIL`/`OPENFIL`) suggest a migration between schedulers; which one is authoritative is ○.

---

## 5. Technology debt table

Debt is a first-class output. Each row: id | debt | evidence anchor | consequence | related anomaly alias / rule / ADR.

| Id | Debt | Evidence | Consequence | Related |
|---|---|---|---|---|
| TD-001 | Passwords stored and compared in clear text, case-folded, in a VSAM record with no ESM involvement | ● [app/cpy/CSUSR01Y.cpy:21] [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:221-223] | Anyone able to read `USRSEC` (CICS, IDCAMS PRINT, the seed PS) holds every credential; key space reduced to upper-case 8 chars | A-AUT-01, A-AUT-12, BR-AUT-06, BR-AUT-10, ADR-0002 |
| TD-002 | Application-level authentication only: no `EXEC CICS SIGNON`, `RESSEC(NO) CMDSEC(NO)` on every transaction; no CICS user identity exists after sign-on | ● [app/cbl/COSGN00C.cbl:72-257] [app/csd/CARDDEMO.CSD:385] | Transaction/resource security cannot compensate application flaws; audit by CICS/ESM impossible | A-AUT-03, A-AUT-11, BR-AUT-24, ADR-0002 |
| TD-003 | Seed credentials in clear text in JCL; the load job deletes and redefines the live credential KSDS with no CICS bracket and no scheduler guard; seed PS left catalogued | ● [app/jcl/DUSRSECJ.jcl:35-44] [app/jcl/DUSRSECJ.jcl:58-87] [app/catlg/LISTCAT.txt:3831] | Rerun wipes users added online and resets everyone to `PASSWORD` | A-AUT-02, BR-AUT-25, BR-AUT-26 |
| TD-004 | Session identity and privilege live only in the commarea; menus accept any non-empty commarea; user-type re-derivation is commented out downstream | ● [app/cbl/COSGN00C.cbl:224-240] [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173] | A crafted commarea is an authenticated admin; deleted or demoted users keep privilege for the conversation | A-AUT-03, A-AUT-04, BR-AUT-19, BR-AUT-20, ADR-0003 |
| TD-005 | Batch/online file sharing relies on an operational CEMT close/open chain; clusters are `SHAREOPTIONS(2 3)`; `TCATBALF` has no CICS FILE and `CARDDAT`/`CUSTDAT` are not in `CLOSEFIL`; `POSTTRAN`/`INTCALC` allocate `DISP=SHR` and carry no bracket of their own | ● [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/ACCTFILE.jcl:42] [app/jcl/INTCALC.jcl:33-34] [app/jcl/POSTTRAN.jcl:39-42] | A manual rerun outside the chain performs read-add-REWRITE against files CICS has open: lost updates on money fields | A-INT-04, A-TRP-03, Q-012, ADR-0004 |
| TD-006 | Multi-file posting (TCATBAL -> account -> master) with no checkpoint, restart key or commit scope; abend mid-file leaves partial postings; plain rerun double-posts | ● [app/cbl/CBTRN02C.cbl:440-442] [app/cbl/CBTRN02C.cbl:562-579] [app/cbl/CBTRN02C.cbl:193-234] | Manual repair of `ACCTDATA`/`TCATBALF` before any rerun; no tooling exists for it | A-TRP-02, BR-TRP-10, Q-006, ADR-0005 |
| TD-007 | Daily poster opens the transaction master `OUTPUT` (VSAM load mode) while three other routes REPRO/delete the same non-`REUSE` cluster | ● [app/cbl/CBTRN02C.cbl:256] [app/jcl/TRANFILE.jcl:49-58] [app/jcl/COMBTRAN.jcl:41-49] [app/jcl/TRANBKP.jcl:40-41] | Day's activity either fails to open or replaces the master; expected job order is undocumented | A-TRP-04, BR-TRP-16, Q-001, Q-002 |
| TD-008 | Three uncoordinated `TRAN-ID` generators share one 16-byte key space: verbatim `DALYTRAN-ID` (batch), JCL `PARM` + per-run 6-digit counter (interest), online `READPREV` last key + 1 (`COBIL00C`, `COTRN02C`) | ● [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBACT04C.cbl:474-480] [app/cbl/COBIL00C.cbl:216-219] [app/cbl/COTRN02C.cbl:448-451] | Duplicate keys surface as VSAM status `'22'` abends or REPRO duplicate errors at load time, never at generation time | A-INT-05, A-INT-06, BR-INT-12, Q-007, ADR-0006 |
| TD-009 | Control-break accrual never flushes the last account (dead `ELSE`) | ● [app/cbl/CBACT04C.cbl:188-222] [app/cbl/CBACT04C.cbl:350-356] | Transaction file and account master disagree by one account's monthly interest every cycle | A-INT-01, A-INT-02, BR-INT-22, ADR-0008 |
| TD-010 | Business dates hard-coded in JCL: `PARM='2022071800'` in `INTCALC`, `C'2022-01-01'`/`C'2022-07-06'` in `TRANREPT`; `PARM-LENGTH` never checked | ● [app/jcl/INTCALC.jcl:22] [app/jcl/TRANREPT.jcl:43-44] [app/cbl/CBACT04C.cbl:176-178] | Every cycle requires a JCL edit; unchanged PARM produces identical ids | A-INT-05, A-INT-12, BR-INT-27 |
| TD-011 | Stubs on the money path: `1400-COMPUTE-FEES` empty; `* ADD MORE VALIDATIONS HERE`; `ACCT-ACTIVE-STATUS` never read by batch | ● [app/cbl/CBACT04C.cbl:518-520] [app/cbl/CBTRN02C.cbl:377] [app/cpy/CVACT01Y.cpy:6] | No fees ever assessed; closed accounts post and accrue | A-INT-03, A-TRP-10, BR-INT-31, BR-TRP-21, Q-008 |
| TD-012 | Orphan and duplicated code: `CBTRN01C` claims to post but writes nothing and has no trigger; `TRANIDX` duplicates `TRANFILE` steps verbatim; `DALYREJS.jcl` carries a foreign step comment | ● [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN01C.cbl:254-345] [app/jcl/TRANIDX.jcl:22-55] [app/jcl/DALYREJS.jcl:19] | Migration inventories over-count; two copies to keep in sync | A-TRP-11, A-TRP-12, BR-TRP-26, Q-011 |
| TD-013 | Money arithmetic without `ON SIZE ERROR`, with work fields narrower than operands (`WS-TEMP-BAL S9(09)V99` vs `S9(10)V99`), no `ROUNDED` on interest, 6-digit id counter | ● [app/cbl/CBTRN02C.cbl:187] [app/cbl/CBTRN02C.cbl:403-407] [app/cbl/CBTRN02C.cbl:547-551] [app/cbl/CBACT04C.cbl:464-465] [app/cbl/CBACT04C.cbl:173] | Silent high-order truncation; overlimit test passes on wrapped values | A-TRP-07, A-TRP-08, A-INT-06, BR-INT-02, Q-010 |
| TD-014 | Dates as `X(10)` strings compared alphanumerically; typo `ACCT-EXPIRAION-DATE` frozen in two record layouts; no format validation of feed timestamps | ● [app/cbl/CBTRN02C.cbl:414-420] [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVACT02Y.cpy:9] | Blank timestamp passes expiry; layout change needed to rename | A-TRP-09, A-TRP-16, BR-TRP-05, Q-009 |
| TD-015 | Reference data (`TRANTYPE`, `TRANCATG`) is never consulted at posting or accrual; unknown codes mint new `TCATBAL` rows; two stores (VSAM + DB2) for the same reference data | ● [app/cbl/CBTRN02C.cbl:28-61] [app/cbl/CBTRN02C.cbl:503-510] [app/jcl/TRANTYPE.jcl:36-42] [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545] | Data quality drift; rate lookups later miss and abend | A-TRP-10, A-INT-07, Q-016 |
| TD-016 | Category balances (`TCATBALF`) are only ever incremented; no job resets them; the interest run reads them `INPUT` | ● [app/cbl/CBTRN02C.cbl:508] [app/cbl/CBTRN02C.cbl:527] [app/cbl/CBACT04C.cbl:236] | Interest base grows across cycles unless an unseen job resets it | Q-015, BR-INT-25 |
| TD-017 | GDG retention `LIMIT(5)` for rejects, backups, interest transactions; no reader of rejects in the repository | ● [app/jcl/DALYREJS.jcl:24-28] [app/jcl/DEFGDGB.jcl:24-56] | Five runs of history; reprocessing or audit beyond that impossible | BR-TRP-25, Q-014, ADR-0007 |
| TD-018 | Uniform abend policy `CEE3ABD` U0999 without closing files, without restart support | ● [app/cbl/CBACT04C.cbl:628-632] [app/cbl/CBTRN02C.cbl:707-711] | VSAM VERIFY and manual repair after every abend; half-updated masters | A-INT-11, BR-INT-26, BR-TRP-18 |
| TD-019 | Copy-paste diagnostics: wrong file named in error messages, wrong status displayed, duplicate `FD-ACCT-DATA` names | ● [app/cbl/CBACT04C.cbl:281] [app/cbl/CBTRN02C.cbl:649] [app/cbl/CBTRN01C.cbl:372-373] [app/cbl/CBTRN02C.cbl:74] [app/cbl/CBTRN02C.cbl:89] | Operators pointed to the wrong file during incidents | A-INT-10, A-TRP-13, A-TRP-14 |
| TD-020 | Online JCL submission through TD queue `JOBS` -> internal reader, outside the scheduler and its CEMT bracket | ● [app/cbl/CORPT00C.cbl:517-522] [app/csd/CARDDEMO.CSD:499-503] | Report jobs read `TRANSACT` while CICS writes it; JCL text maintained inside a COBOL program | ◐ consequence; no anomaly alias (unit out of scope) |
| TD-021 | `ALTER ... TO PROCEED TO` / `GO TO` control flow in the statement program | ● [app/cbl/CBSTM03A.CBL:298-312] | Non-structured flow; hard to analyse or migrate mechanically | ◐ (unit out of scope) |
| TD-022 | Sign-on transaction `CONFDATA(NO) TRACE(YES) DUMP(YES)`, program `CEDF(YES)`; typed password echoed back through the `I`/`O` map overlay | ● [app/csd/CARDDEMO.CSD:382-384] [app/csd/CARDDEMO.CSD:252] [app/cpy-bms/COSGN00.CPY:78] [app/cpy-bms/COSGN00.CPY:146] | Clear passwords in traces, dumps, EDF and on the wire twice | A-AUT-09, A-AUT-10 |
| TD-023 | No journaling on any CICS file (`JOURNAL(NO)`), no audit write at sign-on, no last-logon or attempt counter in the credential record | ● [app/csd/CARDDEMO.CSD:7-8] [app/csd/CARDDEMO.CSD:94-95] [app/cpy/CSUSR01Y.cpy:17-23] [app/cbl/COSGN00C.cbl:209-257] | No forward recovery, no authentication audit trail, unlimited guessing | A-AUT-11, BR-AUT-16 |
| TD-024 | Menu navigation table is a compiled copybook with program names and a per-option user-type letter; `OCCURS 12` vs `VALUE 11` count; optional module presence probed at runtime with `INQUIRE PROGRAM` | ● [app/cpy/COMEN02Y.cpy:21] [app/cpy/COMEN02Y.cpy:93-98] [app/cbl/COMEN01C.cbl:147-159] | Adding a menu entry or a role means recompiling the menu; roles are a single letter | BR-AUT-22, ADR-0009 |
| TD-025 | Parallel scheduler definitions (CA7 listing and Control-M export) for overlapping chains; `CBPAUP0J` referenced by CA7 with no JCL under `app/jcl/` | ● [app/scheduler/CardDemo.ca7:42-43] [app/scheduler/CardDemo.controlm:3-25] [app/scheduler/CardDemo.controlm:64-92] | Two sources of truth for job order; a missing member in the daily chain | Q-012, ADR-0004 |
| TD-026 | Two-digit year on screen headers (`WS-CURDATE-YEAR(3:2)`) and `mm/dd/yy` placeholders | ● [app/cbl/COSGN00C.cbl:186-190] [app/bms/COSGN00.bms:47-51] | Display-only today; a pattern that leaks into persisted fields if copied | dismissed D5 in `A-AUT` judgments (display-only) |
