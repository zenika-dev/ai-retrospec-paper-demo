# Bounded contexts — Lens 3 (DDD)

Domain-driven reading of the CardDemo system: the 15 units of the frozen
decomposition (`retrospec/ledger/units.json`) mapped onto bounded contexts,
the shared kernel between them, and the context relationships the code
evidences. Glyphs and anchors follow `references/confidence.md`; anchor paths
are relative to the repo root and exist in `retrospec/ledger/inventory.json`.

**Scope honesty.** Behavioral evidence exists for 3 of the 15 units — the
Protocol A excavations `authentication-and-session`, `transaction-posting` and
`interest-calculation` (`retrospec/units/*/analysis.md`, read fully, gated).
Claims about the other 12 units are **structural**: unit charters and file
lists from `retrospec/ledger/units.json`, the substrate graph
(`parse.sh lens neighbors` / `lens communities`), and targeted single-line
reads of COPY statements, CSD definitions, JCL and scheduler files — each such
line is anchored below, but the units' internal behavior was NOT read for this
artifact. Structural claims carry `◐`; a `●` here means the cited line was
read directly (by this lens or by a gated excavation).

---

## The map — 8 contexts over 15 units

| # | Context | Units | Named from (verbatim code language) |
|---|---|---|---|
| BC1 | Session & Security | authentication-and-session, user-administration, menu-navigation | "Security User" / sign-on / commarea |
| BC2 | Card, Customer & Account Masters | account-management, card-management, customer-data-management | account / card / card xref / customer "entity" |
| BC3 | Transaction Movement | transaction-posting, transaction-inquiry, bill-payment | "TRANsaction record", posting, daily transaction |
| BC4 | Interest & Disclosure-Group Pricing | interest-calculation | disclosure group, interest rate, category balance |
| BC5 | Transaction Type & Category Reference | transaction-type-reference | transaction type / transaction category type |
| BC6 | Pending-Authorization Capture | authorization-processing | "PENDING AUTHORIZATION REQUEST" |
| BC7 | Statements & Reporting (read models) | statements, reporting | "Daily Transaction Report", statement |
| BC8 | Batch Operations & Scheduling | batch-orchestration | JOB / CEMT SET FIL / backup-restore cycle |

Grouping rationale is stated per context; it is a lens judgment (`◐`) grounded
in the sharing evidence anchored in each section.

### BC1 — Session & Security (the security-user language)

Units: `authentication-and-session` (behavioral `●`), `user-administration`,
`menu-navigation` (structural `◐`).

- The language is the security user and the session it opens: `SEC-USER-DATA`
  with `SEC-USR-ID`, `SEC-USR-PWD`, `SEC-USR-TYPE` `●` [app/cpy/CSUSR01Y.cpy:17-23];
  the sign-on transaction `CC00` `●` [app/cbl/COSGN00C.cbl:37]; the session
  contract `CARDDEMO-COMMAREA` with `CDEMO-USER-ID` / `CDEMO-USER-TYPE` and
  88s `CDEMO-USRTYP-ADMIN 'A'` / `CDEMO-USRTYP-USER 'U'` `●` [app/cpy/COCOM01Y.cpy:19, 26-28].
- Behavior (excavated): `COSGN00C` reads FILE `USRSEC` by user id, compares
  the plaintext password, populates the commarea and `XCTL`s to `COADM01C`
  (admin) or `COMEN01C` (user) `●` [app/cbl/COSGN00C.cbl:209-240].
- The two menus speak the same language: admin menu transaction `CA00`
  `●` [app/cbl/COADM01C.cbl:37] dispatching through `CDEMO-ADMIN-OPT`
  entries `COUSR00C`–`COUSR03C` `●` [app/cpy/COADM02Y.cpy:29-44]; user menu
  `CM00` `●` [app/cbl/COMEN01C.cbl:37] dispatching through `CDEMO-MENU-OPT`
  with a `CDEMO-MENU-OPT-USRTYPE` discriminator `●` [app/cpy/COMEN02Y.cpy:94-98]
  and `CDEMO-MENU-OPT-PGMNAME` targets `COACTVWC`, `COACTUPC`, `COCRDLIC`,
  `COCRDSLC`, `COCRDUPC`, `COTRN00C`, `COTRN01C`, `COTRN02C`, `CORPT00C`,
  `COBIL00C`, `COPAUS0C` `●` [app/cpy/COMEN02Y.cpy:28-89] — the dispatch
  table that enumerates BC2/BC3/BC6/BC7 online entry points `◐`.
- The user-administration programs reuse the identical copy set (`COUSR00C`
  copies `COCOM01Y`, `COTTL01Y`, `CSDAT01Y`, `CSMSG01Y`, `CSUSR01Y`)
  `●` [app/cbl/COUSR00C.cbl:66, 78-81] — same language, same session
  contract `◐`.

### BC2 — Card, Customer & Account Masters (the card-ledger language)

Units: `account-management`, `card-management`, `customer-data-management`
(all structural `◐`).

- The entities name themselves "entity" in the copybooks, verbatim:
  "Data-structure for  account entity (RECLN 300)" `01 ACCOUNT-RECORD`
  `●` [app/cpy/CVACT01Y.cpy:2-4]; "Data-structure for card entity
  (RECLN 150)" `01 CARD-RECORD` `●` [app/cpy/CVACT02Y.cpy:2-4];
  "Data-structure for card xref (RECLN 50)" `01 CARD-XREF-RECORD` — the
  card↔customer↔account bridge — `●` [app/cpy/CVACT03Y.cpy:2-4];
  "Data-structure for Customer entity (RECLN 500)" `01 CUSTOMER-RECORD`
  `●` [app/cpy/CVCUS01Y.cpy:2-4].
- The datasets are owned here: `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`
  defined by `DEFINE CLUSTER` `●` [app/jcl/ACCTFILE.jcl:36];
  `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` `●` [app/jcl/XREFFILE.jcl:39];
  `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS` `●` [app/jcl/CARDFILE.jcl:50];
  and the CICS-side names they are bound to online: `FILE(ACCTDAT)` →
  `DSNAME(AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS)` `●` [app/csd/CARDDEMO.CSD:1-3],
  `FILE(CCXREF)` `●` [app/csd/CARDDEMO.CSD:37-40], `FILE(CARDDAT)` `●`
  [app/csd/CARDDEMO.CSD:25-27], `FILE(CUSTDAT)` `●` [app/csd/CARDDEMO.CSD:50-53].
- The online servicing programs copy the whole entity set in one place each:
  `COACTVWC` copies `CVCRD01Y`, `COCOM01Y`, `CSUSR01Y`, `CVACT01Y`,
  `CVACT03Y`, `CVCUS01Y` `●` [app/cbl/COACTVWC.cbl:207-254]; `COACTUPC`
  the same six `●` [app/cbl/COACTUPC.cbl:597-650]; `COCRDLIC`/`COCRDSLC`/
  `COCRDUPC` copy `COCOM01Y`, `CSUSR01Y`, `CVCUS01Y` and the card work areas
  `CVCRD01Y` `●` [app/cbl/COCRDUPC.cbl:268, 272, 346, 359] `●`
  [app/cbl/COCRDLIC.cbl:227] (card-management's batch readers/export are
  structural `◐`).
- The customer-data unit's export dialect: "CVEXPORT.cpy - CardDemo
  Multi-Record Export Layout … Total Record Length: 500 bytes" with
  `01 EXPORT-RECORD` `●` [app/cpy/CVEXPORT.cpy:2, 9].

### BC3 — Transaction Movement (the "TRANsaction" language)

Units: `transaction-posting` (behavioral `●`), `transaction-inquiry`,
`bill-payment` (structural `◐`).

- Core nouns: "Data-structure for TRANsaction record (RECLN = 350)"
  `01 TRAN-RECORD` with `TRAN-ID PIC X(16)` `●` [app/cpy/CVTRA05Y.cpy:2-5];
  "Data-structure for DALYTRANsaction record" `01 DALYTRAN-RECORD` (source
  spelling preserved) `●` [app/cpy/CVTRA06Y.cpy:2-4]. The master cluster
  `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` with `KEYS(16 0)` — the key is
  `TRAN-ID` — is defined and provisioned here `●` [app/jcl/TRANFILE.jcl:49-62].
- Behavior (excavated): `POSTTRAN` runs `CBTRN02C`, which validates each
  daily transaction (reject reasons 100 'INVALID CARD NUMBER FOUND',
  101 'ACCOUNT RECORD NOT FOUND', 102 'OVERLIMIT TRANSACTION',
  103 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' `●`
  [app/cbl/CBTRN02C.cbl:380-420]) and posts to three stores in order —
  category balance, account master, transaction master `●`
  [app/cbl/CBTRN02C.cbl:440-442].
- The online side of the same language: transactions `CT00`, `CT01`, `CT02`
  bound to `COTRN00C`/`COTRN01C`/`COTRN02C` `●` [app/csd/CARDDEMO.CSD:419-440],
  and bill payment `CB00` → `COBIL00C` `●` [app/csd/CARDDEMO.CSD:337-338];
  `COBIL00C` copies the entity and transaction records (`CVACT01Y`,
  `CVACT03Y`, `CVTRA05Y`) `●` [app/cbl/COBIL00C.cbl:80-82] — one language
  over the same master data, two delivery modes `◐`.

### BC4 — Interest & Disclosure-Group Pricing

Unit: `interest-calculation` (behavioral `●`).

- Own model, distinct nouns: "Data-structure for disclosure group
  (RECLN = 50)" `01 DIS-GROUP-RECORD` with `DIS-INT-RATE PIC S9(04)V99`
  `●` [app/cpy/CVTRA02Y.cpy:2-9]; group ids 'A000000000', 'DEFAULT',
  'ZEROAPR' `●` [app/data/ASCII/discgrp.txt:1-51]; and the balance input
  "Data-structure for transaction category balance (RECLN = 50)"
  `01 TRAN-CAT-BAL-RECORD` `●` [app/cpy/CVTRA01Y.cpy:2-4].
- Behavior (excavated): the job's own words are "Process transaction balance
  file and compute interest and fees" `●` [app/jcl/INTCALC.jcl:20];
  `CBACT04C` accrues `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` per category row
  `●` [app/cbl/CBACT04C.cbl:464-465], rewrites the account master
  `●` [app/cbl/CBACT04C.cbl:352-356] and writes `TRAN-RECORD`-shaped
  interest transactions to a new `AWS.M2.CARDDEMO.SYSTRAN(+1)` generation
  `●` [app/cbl/CBACT04C.cbl:476-514] `●` [app/jcl/INTCALC.jcl:37-41].

### BC5 — Transaction Type & Category Reference

Unit: `transaction-type-reference` (structural `◐`).

- Reference nouns: "Data-structure for transaction type (RECLN = 60)"
  `01 TRAN-TYPE-RECORD` `●` [app/cpy/CVTRA03Y.cpy:2-4]; "Data-structure for
  transaction category type (RECLN = 60)" `01 TRAN-CAT-RECORD` `●`
  [app/cpy/CVTRA04Y.cpy:2-4]. Its DB2 tables and DCLGENs
  (`DCLTRTYP.dcl`, `DCLTRCAT.dcl`, `TRNTYPE.ddl`, `TRNTYCAT.ddl`) and load
  JCLs (`TRANTYPE.jcl`, `TRANCATG.jcl`) are listed in this unit's charter
  (`retrospec/ledger/units.json`) `◐`.
- Maintenance is gated behind BC1's admin menu: `COTRTLIC` and `COTRTUPC`
  appear as admin options `●` [app/cpy/COADM02Y.cpy:49, 53], and
  `COTRTUPC` copies the session kernel and security record `●`
  [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:277, 292].

### BC6 — Pending-Authorization Capture

Unit: `authorization-processing` (structural `◐`).

- Its copybooks announce their own language: "PENDING AUTHORIZATION
  REQUEST" `●` [app/app-authorization-ims-db2-mq/cpy/CCPAURQY.cpy:2]. The
  unit's charter places it on a different stack (IMS/DB2 with MQ: DBDs
  `DBPAUTP0.dbd`/`DBPAUTX0.dbd`, PSBs, MQ copybooks `CMQMDV`/`CMQODV`)
  (`retrospec/ledger/units.json`) `◐`; the substrate's community lens
  separates it into its own module community with load-bearing copybooks
  `CIPAUDTY.cpy` / `CIPAUSMY.cpy` (`parse.sh lens communities`, script
  output) `◐`.
- It participates in the session kernel (`COPAUS0C` copies `COCOM01Y`)
  `●` [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:116] and re-copies
  the master records `CVACT01Y`, `CVACT03Y`, `CVCUS01Y` `●`
  [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:144-153] — conformist
  to the BC2 record language, without sharing its datasets' ownership `◐`.

### BC7 — Statements & Reporting (read models)

Units: `statements`, `reporting` (structural `◐`).

- Report nouns: "Reporting data structure for transaction report"
  `01 REPORT-NAME-HEADER` with `REPT-SHORT-NAME 'DALYREPT'` and
  'Daily Transaction Report' `●` [app/cpy/CVTRA07Y.cpy:2-6]; the
  transaction detail/groups `TRANSACTION-DETAIL-REPORT`,
  `REPORT-PAGE-TOTALS`, `REPORT-GRAND-TOTALS` `●` [app/cpy/CVTRA07Y.cpy:15-62].
- Statement nouns: "CardDemo - Transaction altered Layout for use in
  reporting" with `01 TRNX-RECORD` `●` [app/cpy/COSTM01.CPY:2-3, 20]; output
  `AWS.M2.CARDDEMO.STATEMNT.HTML` `●` [app/jcl/CREASTMT.JCL:71].
- This unit owns the cluster definition of the pricing balance file:
  `DEFINE CLUSTER (NAME(AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS)` `●`
  [app/jcl/TCATBALF.jcl:36], and prints it ("Print Trasaction Category
  Balance File" — verbatim, source spelling) `●` [app/jcl/PRTCATBL.jcl:1].

### BC8 — Batch Operations & Scheduling (the job language)

Unit: `batch-orchestration` (structural `◐`) — plus, notably, JCL the
decomposition left as unassigned residue but the scheduler names as
first-class jobs `◐` (`retrospec/ledger/units.json` lists `CLOSEFIL.jcl`,
`OPENFIL.jcl`, `TRANBKP.jcl` under `unassigned`).

- The language is jobs and CICS file states, not business entities: Control-M
  folder `DAILY-TransactionBackup` chaining jobs `CLOSEFIL` → `TRANBKP` →
  `WAITSTEP` → `OPENFIL` `●` [app/scheduler/CardDemo.controlm:4, 8, 14, 20];
  CA7 scheduling `CLOSEFIL`, `POSTTRAN`, `OPENFIL` `●`
  [app/scheduler/CardDemo.ca7:24, 78, 132].
- The quiesce contract in code: `CEMT SET FIL(TRANSACT ) CLO`, `CCXREF`,
  `ACCTDAT`, `CXACAIX`, `USRSEC` against region `CICSAWSA` `●`
  [app/jcl/CLOSEFIL.jcl:26-30], reopened by the mirror job `●`
  [app/jcl/OPENFIL.jcl:26-30].

---

## The shared kernel

### Kernel A — the online session contract (`COCOM01Y` + companions)

`CARDDEMO-COMMAREA` (`COCOM01Y`) is the contract copybook: declared in the
authentication unit's packet `●` [app/cpy/COCOM01Y.cpy:19], populated at
sign-on `●` [app/cbl/COSGN00C.cbl:224-228], handed to every downstream
program via `XCTL`/`RETURN COMMAREA` `●` [app/cbl/COSGN00C.cbl:98-102]
`●` [app/cbl/COSGN00C.cbl:231-239], and copied by programs of every online unit:

- menu-navigation `●` [app/cbl/COMEN01C.cbl:50], user-administration `●`
  [app/cbl/COUSR01C.cbl:46] `●` [app/cbl/COUSR00C.cbl:66], account-management
  `●` [app/cbl/COACTVWC.cbl:211] `●` [app/cbl/COACTUPC.cbl:650],
  card-management `●` [app/cbl/COCRDUPC.cbl:272] `●` [app/cbl/COCRDLIC.cbl:227],
  transaction-inquiry `●` [app/cbl/COTRN01C.cbl:52], bill-payment `●`
  [app/cbl/COBIL00C.cbl:63], reporting's online screen `●`
  [app/cbl/CORPT00C.cbl:138], transaction-type-reference `●`
  [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:292], authorization-processing
  `●` [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:116].

The same fan-in set carries the screen-chrome books — `CSDAT01Y`
(date/time `●` [app/cpy/CSDAT01Y.cpy:17]), `COTTL01Y` (titles `●`
[app/cpy/COTTL01Y.cpy:17]) and `CSMSG01Y` (messages `●`
[app/cpy/CSMSG01Y.cpy:17]) — e.g. `COSGN00C` copies all of them `●`
[app/cbl/COSGN00C.cbl:48-55] as does `COADM01C` `●` [app/cbl/COADM01C.cbl:50-58].
The security record `CSUSR01Y` rides the same kernel: re-copied by online
programs of BC2 and BC5 (`COACTVWC` `●` [app/cbl/COACTVWC.cbl:241],
`COCRDLIC` `●` [app/cbl/COCRDLIC.cbl:227], `COTRTUPC` `●`
[app/app-transaction-type-db2/cbl/COTRTUPC.cbl:277]) — the security-user
language is shared, not owned exclusively by BC1's screens `◐`. The
substrate's community lens reports fan-in 19–20 for `COCOM01Y`/`CSDAT01Y`/
`COTTL01Y`/`CSMSG01Y` and 13 for `CSUSR01Y` (`parse.sh lens communities`,
script-computed) `◐`.

### Kernel B — the data-record language (shared online↔batch)

The canonical ledger (`retrospec/ledger/canonical.md`) records these
cross-unit entities; each claim is re-anchored here:

- `ACCOUNT-RECORD` (`CVACT01Y`, owned by account-management) is consumed by
  both excavated batch units — copied into `CBTRN02C` `●`
  [app/cbl/CBTRN02C.cbl:121] and `CBACT04C` `●` [app/cbl/CBACT04C.cbl:112];
  posting rewrites `ACCT-CURR-BAL` from it `●` [app/cbl/CBTRN02C.cbl:545-554],
  interest adds accrued interest to it `●` [app/cbl/CBACT04C.cbl:352-356].
- `CARD-XREF-RECORD` (`CVACT03Y`, owned by account-management) is the shared
  card→account resolver: copied by `CBTRN02C` `●` [app/cbl/CBTRN02C.cbl:112]
  and `CBACT04C` `●` [app/cbl/CBACT04C.cbl:102].
- `TRAN-RECORD` (`CVTRA05Y`, owned by transaction-posting) is WRITTEN by the
  interest unit — fields `TRAN-ID` … `TRAN-PROC-TS` populated verbatim `●`
  [app/cbl/CBACT04C.cbl:476-498].
- `TRAN-CAT-BAL-RECORD` (`CVTRA01Y`, in the interest unit's packet) is
  read + rewritten by the posting unit `●` [app/cbl/CBTRN02C.cbl:505-508]
  `●` [app/cbl/CBTRN02C.cbl:526-542] and read sequentially by interest `●`
  [app/cbl/CBACT04C.cbl:326].
- The kernel is shared as LAYOUT, not as code: each batch program
  re-declares its own FD wrappers around the records (`FD-ACCT-DATA` reused
  at `PIC X(289)` and `PIC X(334)` `●` [app/cbl/CBTRN01C.cbl:89, 94]
  `●` [app/cbl/CBACT04C.cbl:87, 92], `FD-CUST-DATA` likewise `●`
  [app/cbl/CBTRN01C.cbl:69, 74]; identical `FD-XREFFILE-REC`/`FD-ACCTFILE-REC`/`FD-TRANFILE-REC` names in
  separate programs `●` [app/cbl/CBACT04C.cbl:70, 85, 90] vs `●`
  [app/cbl/CBTRN01C.cbl:77, 87, 92]) — the canonical ledger records the name
  conflicts verbatim rather than renaming `◐`.
- `CUSTOMER-RECORD` is declared twice under the same 01 name in two
  copybooks — `CVCUS01Y` `●` [app/cpy/CVCUS01Y.cpy:4] and the statements
  unit's `CUSTREC` `●` [app/cpy/CUSTREC.cpy:4] — one customer language
  restated, never renamed `◐`.

---

## Context relationships (as evidenced)

1. **BC1 → all online contexts: SHARED KERNEL.** The commarea and its
   companion books are the kernel; every online program is a conformist
   consumer that re-copies the contract rather than redefining it (anchor
   list under Kernel A). Dispatch is kernel-aware: the user menu routes by
   `CDEMO-MENU-OPT-USRTYPE` `●` [app/cpy/COMEN02Y.cpy:98], sign-on routes by
   `CDEMO-USRTYP-ADMIN` `●` [app/cbl/COSGN00C.cbl:230-240].
2. **BC3/BC4 consume BC2's and BC3's datasets without sharing code —
   CUSTOMER/SUPPLIER over a dataset contract, with CONFORMIST
   re-declaration.** The same VSAM clusters are bound online as CICS files
   (`FILE(ACCTDAT)` → `ACCTDATA.VSAM.KSDS` `●` [app/csd/CARDDEMO.CSD:1-3];
   `FILE(TRANSACT)` → `TRANSACT.VSAM.KSDS` `●` [app/csd/CARDDEMO.CSD:76-78])
   and opened by batch through plain DD cards (`ACCTFILE` `●`
   [app/jcl/POSTTRAN.jcl:39-40]; `TRANFILE` `●` [app/jcl/POSTTRAN.jcl:28-29]).
   No batch program invokes online code: the only external call in both
   excavated batch programs is the abend `CALL 'CEE3ABD'` `●`
   [app/cbl/CBTRN02C.cbl:707-711] `●` [app/cbl/CBACT04C.cbl:628-632]. The
   cluster is declared `SHAREOPTIONS(2 3)` — cross-region shareable `●`
   [app/jcl/TRANFILE.jcl:55] — and provisioning quiesces the online region
   with CEMT close/reopen steps around the batch window `●`
   [app/jcl/TRANFILE.jcl:26-27, 120-121].
3. **BC3 ↔ BC4: CUSTOMER/SUPPLIER WITH FEEDBACK.** Posting writes the
   category balances interest accrues from (`TCATBALF` write side `●`
   [app/jcl/POSTTRAN.jcl:41-42], read side `●` [app/jcl/INTCALC.jcl:27-28]);
   interest's output flows back into the transaction master via the
   `COMBTRAN` merge of `TRANSACT.BKUP(0)` + `SYSTRAN(0)` into the KSDS `●`
   [app/jcl/COMBTRAN.jcl:23-26, 41-48]. Note the three-way split of one
   dataset's ownership: the `TCATBALF` cluster is DEFINED in BC7's
   `TCATBALF.jcl` `●` [app/jcl/TCATBALF.jcl:36], WRITTEN by BC3 `●`
   [app/jcl/POSTTRAN.jcl:41-42], READ by BC4 `●` [app/jcl/INTCALC.jcl:27-28]
   — a contract nobody owns alone `◐`.
4. **BC7 statements: ANTI-CORRUPTION-style copy.** The statements job
   physically re-keys the master into its own model: "CREATE COPY OF
   TRANSACT FILE WITH CARD NUMBER AND TRAN ID AS KEY" `●`
   [app/jcl/CREASTMT.JCL:42] — `SORTIN DISP=SHR,DSN=AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`
   `●` [app/jcl/CREASTMT.JCL:45] → its own `TRXFL.SEQ`/`TRXFL.VSAM.KSDS`
   `●` [app/jcl/CREASTMT.JCL:48, 58-59] — and restates the customer record
   in its own `CUSTREC` copybook `●` [app/cpy/CUSTREC.cpy:4]. A conformist
   translation layer, not a shared-model participant `◐`.
5. **BC6: ISOLATED model, CONFORMIST to Kernel A.** Own language
   ("PENDING AUTHORIZATION REQUEST" `●`
   [app/app-authorization-ims-db2-mq/cpy/CCPAURQY.cpy:2]), own store (IMS
   DBDs / DB2 DCLGENs, structural `◐`), but it copies the session contract
   and the master record layouts `●`
   [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:116, 144-153].
6. **BC8 → all batch contexts: CUSTOMER/SUPPLIER OVER TIME.** The scheduler
   runs BC3's `POSTTRAN` inside the CICS close/open window `●`
   [app/scheduler/CardDemo.ca7:24, 78, 132], backs up the transaction
   master (`REPRO` of `TRANSACT.VSAM.KSDS` into `TRANSACT.BKUP(+1)` `●`
   [app/jcl/TRANBKP.jcl:27, 33]) — the very `BKUP(0)` generation BC3's
   `COMBTRAN` re-consumes `●` [app/jcl/COMBTRAN.jcl:23-24] — and refreshes
   BC4's disclosure-group file weekly (jobs `CLOSEFIL` → `DISCGRP` →
   `WAITSTEP` → `OPENFIL` in `DisclosureGroupsRefresh` `●`
   [app/scheduler/CardDemo.controlm:33, 38, 44, 50]). BC8 owns no business
   entity; its model is the run calendar `◐`.
7. **BC5 → BC3/BC4: shared code vocabulary.** The type/category code pair
   (`TRAN-TYPE-CD PIC X(02)`, `TRAN-CAT-CD PIC 9(04)`) is the reference
   context's vocabulary embedded in the movement record `●`
   [app/cpy/CVTRA05Y.cpy:6-7], the balance key `●` [app/cpy/CVTRA01Y.cpy:5-9]
   and the disclosure-group key `●` [app/cpy/CVTRA02Y.cpy:5-9]; maintenance
   sits behind BC1's admin menu `●` [app/cpy/COADM02Y.cpy:49, 53].

---

## Ubiquitous language — verbatim nouns and where each lives

| Noun (verbatim) | Declaration home | Context |
|---|---|---|
| `ACCOUNT-RECORD` — "account entity (RECLN 300)"; `ACCT-ID PIC 9(11)`, `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`, `ACCT-EXPIRAION-DATE` (source spelling) | [app/cpy/CVACT01Y.cpy:2-9] `●` | BC2 |
| `CARD-RECORD` — "card entity (RECLN 150)"; `CARD-NUM PIC X(16)` | [app/cpy/CVACT02Y.cpy:2-5] `●` | BC2 |
| `CARD-XREF-RECORD` — "card xref (RECLN 50)" | [app/cpy/CVACT03Y.cpy:2-4] `●` | BC2 |
| `CUSTOMER-RECORD` — "Customer entity (RECLN 500)"; also restated verbatim in statements' `CUSTREC` | [app/cpy/CVCUS01Y.cpy:2-4] `●`, [app/cpy/CUSTREC.cpy:2-4] `●` | BC2, BC7 |
| `TRAN-RECORD` — "TRANsaction record (RECLN = 350)"; `TRAN-ID PIC X(16)` | [app/cpy/CVTRA05Y.cpy:2-5] `●` | BC3, written by BC4 |
| `DALYTRAN-RECORD` — "DALYTRANsaction record" | [app/cpy/CVTRA06Y.cpy:2-4] `●` | BC3 |
| `TRAN-CAT-BAL-RECORD` — "transaction category balance (RECLN = 50)" | [app/cpy/CVTRA01Y.cpy:2-4] `●` | BC4 key, BC3 writes |
| `DIS-GROUP-RECORD` — "disclosure group (RECLN = 50)"; `DIS-INT-RATE PIC S9(04)V99`; ids 'A000000000'/'DEFAULT'/'ZEROAPR' | [app/cpy/CVTRA02Y.cpy:2-9] `●`, [app/data/ASCII/discgrp.txt:1-51] `●` | BC4 |
| `SEC-USER-DATA` — `SEC-USR-ID`, `SEC-USR-PWD`, `SEC-USR-TYPE` ('A'/'U' seeds) | [app/cpy/CSUSR01Y.cpy:17-23] `●` | BC1, re-copied in BC2/BC5 |
| `CARDDEMO-COMMAREA` — `CDEMO-USER-ID`, `CDEMO-USER-TYPE`, `CDEMO-PGM-CONTEXT` | [app/cpy/COCOM01Y.cpy:19-44] `●` | Kernel A |
| `TRAN-TYPE-RECORD` / `TRAN-CAT-RECORD` — "transaction type" / "transaction category type" | [app/cpy/CVTRA03Y.cpy:2-4] `●`, [app/cpy/CVTRA04Y.cpy:2-4] `●` | BC5 |
| "PENDING AUTHORIZATION REQUEST" (`CCPAURQY`) | [app/app-authorization-ims-db2-mq/cpy/CCPAURQY.cpy:2] `●` | BC6 |
| `REPORT-NAME-HEADER` — `REPT-SHORT-NAME 'DALYREPT'`, 'Daily Transaction Report' | [app/cpy/CVTRA07Y.cpy:2-6] `●` | BC7 |
| `TRNX-RECORD` — "Transaction altered Layout for use in reporting"; statement output `STATEMNT.HTML` | [app/cpy/COSTM01.CPY:2-3, 20] `●`, [app/jcl/CREASTMT.JCL:71] `●` | BC7 |
| `EXPORT-RECORD` — "CardDemo Multi-Record Export Layout", 500 bytes | [app/cpy/CVEXPORT.cpy:2, 9] `●` | BC2 |
| Screen chrome: `CCDA-SCREEN-TITLE`, `CCDA-COMMON-MESSAGES`, `WS-DATE-TIME` | [app/cpy/COTTL01Y.cpy:17] `●`, [app/cpy/CSMSG01Y.cpy:17] `●`, [app/cpy/CSDAT01Y.cpy:17] `●` | Kernel A |
| Job language: `CLOSEFIL`, `TRANBKP`, `WAITSTEP`, `OPENFIL`; `CEMT SET FIL(…) CLO/OPE` | [app/scheduler/CardDemo.controlm:4, 8, 14, 20] `●`, [app/jcl/CLOSEFIL.jcl:26-30] `●`, [app/jcl/OPENFIL.jcl:26-30] `●` | BC8 |

---

## What this map cannot decide (gaps, honestly)

- Whether transaction-inquiry and bill-payment deserve contexts of their
  own or are online delivery modes of BC2/BC3: their behavior was not
  excavated; the grouping rests on their copy sets (`COTRN01C` `●`
  [app/cbl/COTRN01C.cbl:52] `●` [app/cbl/COTRN01C.cbl:69]; `COBIL00C` `●`
  [app/cbl/COBIL00C.cbl:63] `●` [app/cbl/COBIL00C.cbl:80-82]) `○` for intent,
  `◐` for the grouping.
- `TCATBALF`'s three-way ownership (BC7 defines, BC3 writes, BC4 reads,
  anchored above) is a modeling question no single unit answers `○`.
- The dead copies of `CUSTOMER-RECORD`/`CARD-RECORD` in `CBTRN01C` `●`
  [app/cbl/CBTRN01C.cbl:104, 114] (copied, never referenced — recorded by
  the excavation) suggest either an aborted shared-model ambition or
  copy-paste residue; the map records both possibilities `○`.
- The 12 non-excavated units' internal boundaries may split or merge the
  structural contexts above once Protocol A reaches them; this artifact
  should be revised, not trusted, for those units' internals `○`.
