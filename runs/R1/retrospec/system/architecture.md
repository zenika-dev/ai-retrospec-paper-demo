# CardDemo — architecture overview

> ## ▲ COVERAGE — READ THIS FIRST
>
> **This artifact is derived from 3 of the 15 analysis units. It is partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (source read end to end, `●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Anything said about an unexcavated unit is `◐` (inferred from
> `retrospec/ledger/units.json` and from targeted, *non-excavating* reads of
> declaration files — CSD, DDL, DBD, copybook headers, scheduler exports) or
> `○` (gap). **No `●` is asserted for an unexcavated unit anywhere in this
> file.** Those areas are drawn as *known-but-unanalysed*, never omitted: an
> absent box would read as "does not exist", which would be false.
>
> **Regenerate this file when excavation completes.** Its unexcavated half is a
> work list, not a description.

`●` CONFIRMED · `◐` INFERRED · `○` GAP. Every claim carries an anchor
`[path:Lstart-Lend]`. Counts are never computed here; they come from
`retrospec/ledger/inventory.json` and `retrospec/ledger/units.json`.

---

## 1. What the system is

CardDemo is a credit-card servicing application on z/OS, in the AWS Mainframe
Modernization lineage, stripped for analysis. It has two execution halves that
share one storage layer:

- an **online half**: CICS pseudo-conversational COBOL programs driving 3270
  BMS maps, entered by transaction id. `◐` The CICS resource group `CARDDEMO`
  defines the files, mapsets, programs and transactions of that half in one
  CSD member [app/csd/CARDDEMO.CSD:1-505];
- a **batch half**: standalone COBOL programs (no CICS, no SQL) run by JCL
  steps over the same VSAM clusters, plus IDCAMS/IEBGENER/SORT utility steps
  that define, seed and reload those clusters. `●` The posted-transaction
  program takes no parameters and issues exactly one external call, the
  Language Environment abend service [app/cbl/CBTRN02C.cbl:193],
  [app/cbl/CBTRN02C.cbl:711].

`●` The two halves do not call each other. They meet **only on the file
system**: the daily posting job closes the CICS files, rewrites the cluster and
reopens them [app/jcl/TRANFILE.jcl:22-28], [app/jcl/TRANFILE.jcl:116-122], and
the online sign-on reads a KSDS that a batch job created and loaded
[app/cbl/COSGN00C.cbl:211-219], [app/jcl/DUSRSECJ.jcl:58-88].

`◐` Two further storage technologies sit alongside VSAM in unexcavated areas:
DB2 tables for transaction-type reference data
[app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3],
[app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:1-7], and DB2 + IMS DL/I + MQ
for authorization processing [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28],
[app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41],
[app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262]. Neither area is
excavated; their internals are `○`.

---

## 2. Module map

### 2.1 Online layer (CICS)

`◐` Every row below is read from the CSD resource definitions, not from an
excavated unit, except `CC00` / `COSGN00C` which is also confirmed in source.

| Transaction | Program | Unit | Status |
|---|---|---|---|
| `CC00` | `COSGN00C` | `authentication-and-session` | `●` excavated; `WS-TRANID VALUE 'CC00'` [app/cbl/COSGN00C.cbl:37], CSD entry [app/csd/CARDDEMO.CSD:378-380] |
| `CA00` | `COADM01C` | `user-administration` | `◐` not excavated [app/csd/CARDDEMO.CSD:327-329] |
| `CM00` | `COMEN01C` | `menu-navigation` | `◐` not excavated [app/csd/CARDDEMO.CSD:399-401] |
| `CAUP` / `CAVW` | `COACTUPC` / `COACTVWC` | `account-management` | `◐` not excavated [app/csd/CARDDEMO.CSD:306-308], [app/csd/CARDDEMO.CSD:317-319] |
| `CCLI` / `CCDL` / `CCUP` | `COCRDLIC` / `COCRDSLC` / `COCRDUPC` | `card-management` | `◐` not excavated [app/csd/CARDDEMO.CSD:357-359], [app/csd/CARDDEMO.CSD:347-349], [app/csd/CARDDEMO.CSD:367-369] |
| `CT00` / `CT01` / `CT02` | `COTRN00C` / `COTRN01C` / `COTRN02C` | `transaction-inquiry` | `◐` not excavated [app/csd/CARDDEMO.CSD:419-421], [app/csd/CARDDEMO.CSD:429-431], [app/csd/CARDDEMO.CSD:439-441] |
| `CB00` | `COBIL00C` | `bill-payment` | `◐` not excavated [app/csd/CARDDEMO.CSD:337-339] |
| `CR00` | `CORPT00C` | `reporting` | `◐` not excavated [app/csd/CARDDEMO.CSD:409-411] |
| `CU00`-`CU03` | `COUSR00C`-`COUSR03C` | `user-administration` | `◐` not excavated [app/csd/CARDDEMO.CSD:449-451], [app/csd/CARDDEMO.CSD:479-481] |
| `CDV1` | `COCRDSEC` | `○` unassigned in `units.json` | `◐` described in the CSD as "DEVELOPER TRANSACTION - 1" [app/csd/CARDDEMO.CSD:388-391] |
| `CP00` / `CPVS` / `CPVD` | authorization programs | `authorization-processing` | `◐` defined in a *separate* CSD member [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-59] |

`●` The one online control-flow edge proven by excavated source is the sign-on
fork: `EXEC CICS XCTL PROGRAM('COADM01C')` when the role byte is `'A'`, else
`EXEC CICS XCTL PROGRAM('COMEN01C')` [app/cbl/COSGN00C.cbl:230-239]. `○` What
either target does with the commarea is outside the excavated set.

### 2.2 Batch layer (JCL)

| Job | Program / utility | Unit | Effect |
|---|---|---|---|
| `POSTTRAN` | `CBTRN02C` | `transaction-posting` | `●` validates and posts the daily feed [app/jcl/POSTTRAN.jcl:23] |
| `COMBTRAN` | `SORT` + `IDCAMS` | `transaction-posting` | `●` merges the backup and the interest output back into the master [app/jcl/COMBTRAN.jcl:22-48] |
| `TRANFILE` | `SDSF` (CEMT) + `IDCAMS` | `transaction-posting` | `●` closes CICS files, redefines and seeds the master, rebuilds the AIX, reopens [app/jcl/TRANFILE.jcl:22-122] |
| `TRANIDX` | `IDCAMS` | `transaction-posting` | `●` defines the alternate index on `TRAN-PROC-TS` [app/jcl/TRANIDX.jcl:22-54] |
| `DALYREJS` | `IDCAMS` | `transaction-posting` | `●` defines the rejects GDG, `LIMIT(5) SCRATCH` [app/jcl/DALYREJS.jcl:21-28] |
| `INTCALC` | `CBACT04C` | `interest-calculation` | `●` accrues monthly interest, resets the cycle buckets [app/jcl/INTCALC.jcl:22] |
| `DISCGRP` | `IDCAMS` | `interest-calculation` | `●` deletes, redefines and REPROs the rate table [app/jcl/DISCGRP.jcl:22-61] |
| `DUSRSECJ` | `IEFBR14` + `IEBGENER` + `IDCAMS` | `authentication-and-session` | `●` rebuilds the security file from in-stream data [app/jcl/DUSRSECJ.jcl:23-88] |
| `CREASTMT` | `CBSTM03A` | `statements` | `◐` not excavated (unit file list, `units.json`) |
| `TRANREPT` / `PRTCATBL` | `CBTRN03C` / `CORPT00C` | `reporting` | `◐` not excavated |
| `ACCTFILE` / `CARDFILE` / `CUSTFILE` / `XREFFILE` / `TCATBALF` | `IDCAMS` | account/card/customer-data units | `◐` cluster define-and-load jobs, not excavated [app/jcl/ACCTFILE.jcl:1-65], [app/jcl/TCATBALF.jcl:1-65] |
| `CBEXPORT` / `CBIMPORT` | `CBEXPORT` / `CBIMPORT` | `customer-data-management` | `◐` not excavated |
| `WAITSTEP` / `OPENFIL` / `CLOSEFIL` / `INTRDRJ1` | assembler + COBOL utilities | `batch-orchestration` | `◐` not excavated; an assembler wait module and its macro exist [app/asm/MVSWAIT.asm:1-30], [app/maclib/ASMWAIT.mac:1-20] |

`◐` Run order is **not** in the JCL. It exists only as two scheduler exports,
a CA-7 job listing [app/scheduler/CardDemo.ca7:18-48] and a Control-M folder
definition whose `INCOND`/`OUTCOND` pairs encode the dependencies
[app/scheduler/CardDemo.controlm:3-30]. `○` Which of the two is authoritative
is not stated anywhere in the repository.

### 2.3 File / dataset layer

`●` The excavated units share one VSAM estate, all `DISP=SHR`, all under the
`AWS.M2.CARDDEMO.*` high-level qualifier:

| Cluster | Key | Written by | Read by |
|---|---|---|---|
| `…ACCTDATA.VSAM.KSDS` | `ACCT-ID` `9(11)` | `●` `CBTRN02C` (balances) [app/cbl/CBTRN02C.cbl:554], `●` `CBACT04C` (interest + cycle reset) [app/cbl/CBACT04C.cbl:356] | `●` both, `OPEN I-O` [app/cbl/CBTRN02C.cbl:311], [app/cbl/CBACT04C.cbl:291] |
| `…TCATBALF.VSAM.KSDS` | `TRAN-CAT-KEY` 17 bytes | `●` `CBTRN02C` WRITE + REWRITE [app/cbl/CBTRN02C.cbl:467-542] | `●` `CBACT04C` sequential driver [app/cbl/CBACT04C.cbl:236] |
| `…CARDXREF.VSAM.KSDS` (+ `.AIX.PATH`) | `XREF-CARD-NUM`, alt `XREF-ACCT-ID` | `○` no writer in the excavated set | `●` `CBTRN02C` by card [app/cbl/CBTRN02C.cbl:382], `●` `CBACT04C` by account (alternate key) [app/cbl/CBACT04C.cbl:394-395] |
| `…TRANSACT.VSAM.KSDS` (+ `.AIX`) | `TRAN-ID` `KEYS(16 0)`; AIX `KEYS(26 304)` | `●` `CBTRN02C` under `OPEN OUTPUT` [app/cbl/CBTRN02C.cbl:256], [app/cbl/CBTRN02C.cbl:564]; `●` `COMBTRAN` REPRO [app/jcl/COMBTRAN.jcl:41-48] | `◐` the online transaction screens, not excavated [app/csd/CARDDEMO.CSD:76-87] |
| `…DISCGRP.VSAM.KSDS` | `DIS-GROUP-KEY` `KEYS(16 0)` | `●` `DISCGRP` REPRO only [app/jcl/DISCGRP.jcl:54-61] | `●` `CBACT04C` random read [app/cbl/CBACT04C.cbl:416] |
| `…USRSEC.VSAM.KSDS` | `SEC-USR-ID` `KEYS(8,0)` | `●` `DUSRSECJ` REPRO only [app/jcl/DUSRSECJ.jcl:80-88] | `●` `COSGN00C` `EXEC CICS READ` [app/cbl/COSGN00C.cbl:211-219] |
| `…DALYTRAN.PS` | sequential | `○` producer outside the excavated set | `●` `CBTRN02C` / `CBTRN01C` [app/jcl/POSTTRAN.jcl:30-31] |
| `…DALYREJS` (GDG) | sequential, `LRECL=430` | `●` `CBTRN02C` [app/cbl/CBTRN02C.cbl:451] | `○` no consumer in the excavated set |
| `…SYSTRAN` (GDG) | sequential, `LRECL=350` | `●` `CBACT04C` writes `(+1)` [app/jcl/INTCALC.jcl:37-41] | `●` `COMBTRAN` reads `(0)` [app/jcl/COMBTRAN.jcl:26] |

`◐` Four further clusters are declared to CICS but have no excavated writer or
reader: `CARDDAT`, `CARDAIX`, `CUSTDAT`, `CCXREF`
[app/csd/CARDDEMO.CSD:13-24], [app/csd/CARDDEMO.CSD:25-36],
[app/csd/CARDDEMO.CSD:50-62], [app/csd/CARDDEMO.CSD:37-49]. They belong to
`card-management`, `customer-data-management` and `account-management`.

### 2.4 Copybook layer — the de-facto schema registry

`●` There is no DDL for the VSAM estate. The record layout *is* the copybook,
and the same copybook is `COPY`d into every program that touches the file. The
excavated set proves the sharing:

| Copybook | Entity | Shared by |
|---|---|---|
| `CVACT01Y` | `ACCOUNT-RECORD` | `●` `CBACT04C` [app/cbl/CBACT04C.cbl:112], `CBTRN02C` [app/cbl/CBTRN02C.cbl:121], `CBTRN01C` [app/cbl/CBTRN01C.cbl:119] |
| `CVACT03Y` | `CARD-XREF-RECORD` | `●` [app/cbl/CBACT04C.cbl:102], [app/cbl/CBTRN02C.cbl:112], [app/cbl/CBTRN01C.cbl:109] |
| `CVTRA01Y` | `TRAN-CAT-BAL-RECORD` | `●` [app/cbl/CBACT04C.cbl:97], [app/cbl/CBTRN02C.cbl:126] |
| `CVTRA05Y` | `TRAN-RECORD` | `●` [app/cbl/CBACT04C.cbl:117], [app/cbl/CBTRN02C.cbl:107], [app/cbl/CBTRN01C.cbl:124] |
| `CVTRA02Y` | `DIS-GROUP-RECORD` | `●` interest only [app/cbl/CBACT04C.cbl:107] |
| `CVTRA06Y` | `DALYTRAN-RECORD` | `●` posting only [app/cbl/CBTRN02C.cbl:102] |
| `CSUSR01Y` | `SEC-USER-DATA` | `●` sign-on only [app/cbl/COSGN00C.cbl:55] |
| `COCOM01Y` | `CARDDEMO-COMMAREA` | `●` sign-on [app/cbl/COSGN00C.cbl:48]; `◐` its own header calls it the "Communication area for CardDemo application programs" [app/cpy/COCOM01Y.cpy:1-44] — i.e. shared across the whole online half |

`●` Every program additionally re-declares the same bytes a second time as an
`FD` key-plus-blob view [app/cbl/CBTRN02C.cbl:66-97], [app/cbl/CBACT04C.cbl:62-92].
That duplication is the source of several collisions recorded in
`retrospec/ledger/canonical.md`.

---

## 3. Technology debt

Every item is anchored. `◐` items whose evidence is a declaration file in an
unexcavated unit are marked as such; they are candidates, not verdicts.

| # | Debt | Evidence | Conf. | Impact |
|---|---|---|---|---|
| D-01 | Passwords stored and compared in clear text, and seeded in clear text in a JCL member — all ten identical | [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223], [app/jcl/DUSRSECJ.jcl:35-44] | `●` | Critical |
| D-02 | No external security manager takes part in the decision; the CSD transactions carry `RESSEC(NO) CMDSEC(NO)` | [app/cbl/COSGN00C.cbl:72-257], [app/csd/CARDDEMO.CSD:384-385] | `●` / `◐` (CSD) | Critical |
| D-03 | Authorisation is one unsigned byte carried by value in a commarea; any value that is not `'A'` silently grants regular-user access | [app/cpy/COCOM01Y.cpy:26-28], [app/cbl/COSGN00C.cbl:227], [app/cbl/COSGN00C.cbl:230-240] | `●` | Critical |
| D-04 | User enumeration: "User not found" and "Wrong Password" are distinct messages | [app/cbl/COSGN00C.cbl:242], [app/cbl/COSGN00C.cbl:249] | `●` | High |
| D-05 | The submitted user id and clear-text password are re-sent to the terminal on every failed attempt (output view `REDEFINES` the input view, `FSET`, no `DATAONLY`) | [app/cpy-bms/COSGN00.CPY:85], [app/bms/COSGN00.bms:175-180], [app/cbl/COSGN00C.cbl:151-157] | `◐` | High |
| D-06 | No attempt counter, lockout, delay or audit trail; the security record has no status, expiry or last-sign-on field | [app/cpy/CSUSR01Y.cpy:17-23], [app/cbl/COSGN00C.cbl:209-257] | `●` | High |
| D-07 | Input is upper-cased before the compare, halving the password alphabet and making any lower-case stored password unmatchable | [app/cbl/COSGN00C.cbl:135-136], [app/cbl/COSGN00C.cbl:223] | `●` | Medium |
| D-08 | 9 of the 10 `EXEC CICS` commands in the sign-on carry no usable response handling; the `RECEIVE` `RESP` is captured and never tested | [app/cbl/COSGN00C.cbl:110-115], [app/cbl/COSGN00C.cbl:231-239] | `●` | Medium |
| D-09 | No transaction manager in batch: no `SYNCPOINT`, no rollback, no checkpoint, no `RESTART=` | [app/cbl/CBTRN02C.cbl:193-727], [app/jcl/POSTTRAN.jcl:1-42] | `●` | Critical |
| D-10 | Posting is not idempotent: a re-run re-applies every `ADD` to the account and category balances | [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBTRN02C.cbl:508] | `◐` | Critical |
| D-11 | The live transaction master is opened `OUTPUT` on every posting run, which on a KSDS is a load open; the artefact an operator would inspect to detect a double post is the one that hides it | [app/cbl/CBTRN02C.cbl:256], [app/jcl/POSTTRAN.jcl:28-29] | `◐` | Critical |
| D-12 | Balances are persisted before the transaction record; an abend between them leaves money moved with no record | [app/cbl/CBTRN02C.cbl:545-560], [app/cbl/CBTRN02C.cbl:562-579] | `●` | Critical |
| D-13 | The rejects generation is `DISP=(NEW,CATLG,DELETE)`, so every reject of the run is destroyed by the abend that made it interesting | [app/jcl/POSTTRAN.jcl:34] | `●` | High |
| D-14 | No `COND=` anywhere in the five posting jobs, nor in the security load: a step runs whether or not its predecessor produced anything | [app/jcl/POSTTRAN.jcl:1-42], [app/jcl/COMBTRAN.jcl:1-52], [app/jcl/TRANFILE.jcl:1-125], [app/jcl/TRANIDX.jcl:1-58], [app/jcl/DALYREJS.jcl:1-32], [app/jcl/DUSRSECJ.jcl:23-88] | `●` | High |
| D-15 | The CICS reopen step has no `COND=EVEN`, so an abend leaves the online region without its transaction master and alternate index until an operator intervenes | [app/jcl/TRANFILE.jcl:116-122] | `◐` | High |
| D-16 | All eight CICS file definitions are `RECOVERY(NONE) FWDRECOVLOG(NO) JOURNAL(NO)` — no online update is recoverable | [app/csd/CARDDEMO.CSD:9], [app/csd/CARDDEMO.CSD:96] | `◐` (declaration read, unit not excavated) | Critical |
| D-17 | The account `REWRITE` has no file-status check at all, and its `INVALID KEY` sets reason `109`, which nothing ever reads | [app/cbl/CBTRN02C.cbl:545-560] | `●` | High |
| D-18 | Money arithmetic without `ROUNDED` and without `ON SIZE ERROR`: the interest formula truncates to two decimals | [app/cbl/CBACT04C.cbl:464-465], [app/cbl/CBTRN02C.cbl:508] | `●` | Medium |
| D-19 | Accumulators one digit narrower than their targets: `WS-TOTAL-INT S9(09)V99` into `ACCT-CURR-BAL S9(10)V99`; `WS-TEMP-BAL S9(09)V99` against `S9(10)V99` operands | [app/cbl/CBACT04C.cbl:169], [app/cpy/CVACT01Y.cpy:7], [app/cbl/CBTRN02C.cbl:187], [app/cbl/CBTRN02C.cbl:403-405] | `●` | High |
| D-20 | The last account of the interest run is never flushed — the `ELSE PERFORM 1050-UPDATE-ACCOUNT` branch is unreachable | [app/cbl/CBACT04C.cbl:188-221] | `●` | Critical |
| D-21 | Uninitialised storage is written to the transaction master: `TRAN-DESC` bytes 25-100 and the trailing `FILLER X(20)` are never set by the interest writer | [app/cbl/CBACT04C.cbl:485-489], [app/cpy/CVTRA05Y.cpy:18] | `●` | Medium |
| D-22 | One primary key, two incompatible generation rules: the interest run mints `TRAN-ID` as `PARM-DATE` + sequence, the poster copies it verbatim from the feed | [app/cbl/CBACT04C.cbl:476-480], [app/cbl/CBTRN02C.cbl:425] | `●` | High |
| D-23 | The cycle-bucket reset that gives the credit-limit check its meaning lives in the interest job, and no job dependency enforces it; if the interest run is skipped the limit check degrades monotonically | [app/cbl/CBACT04C.cbl:353-354], [app/cbl/CBTRN02C.cbl:403-413], [app/jcl/POSTTRAN.jcl:1-42] | `◐` | Critical |
| D-24 | Reference rates have no effective date, expiry date or version, and are replaced wholesale by a REPRO that deletes every previous row | [app/cpy/CVTRA02Y.cpy:4-10], [app/jcl/DISCGRP.jcl:22-61] | `●` | High |
| D-25 | The security file load resets the entire user population to a seeded list, with no CICS close/reopen around the delete-and-redefine | [app/jcl/DUSRSECJ.jcl:58-88] | `●` | High |
| D-26 | Schema duplication: the customer entity is defined by two copybooks that differ in a field name (`CUST-DOB-YYYY-MM-DD` vs `CUST-DOB-YYYYMMDD`) | [app/cpy/CVCUS01Y.cpy:19], [app/cpy/CUSTREC.cpy:19] | `◐` (declaration read, units not excavated) | High |
| D-27 | Schema duplication: `CVTRA05Y` and `CVTRA06Y` are field-for-field identical, differing only by the `DALYTRAN-` prefix | [app/cpy/CVTRA05Y.cpy:4-18], [app/cpy/CVTRA06Y.cpy:4-18] | `●` | Medium |
| D-28 | Every record layout is declared a second time as an `FD` key-plus-blob view, producing in-program name collisions (`FD-ACCT-DATA` is `X(289)` in one FD and `X(334)` in another) | [app/cbl/CBTRN02C.cbl:66-97], [app/cbl/CBTRN01C.cbl:66-94], [app/cbl/CBACT04C.cbl:85-92] | `●` | Medium |
| D-29 | Source typos frozen into the schema and propagated everywhere: `ACCT-EXPIRAION-DATE`, `FD-FD-TRAN-CAT-DATA`, and in DB2 `MERCHANT_CATAGORY_CODE` | [app/cpy/CVACT01Y.cpy:11], [app/cbl/CBTRN02C.cbl:97], [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:14] | `●` / `◐` (DDL) | Medium |
| D-30 | VSAM component naming is inconsistent across the estate: `.DAT`/`.IDX` for the security file, `.DATA`/`.INDEX` for the transaction master | [app/jcl/DUSRSECJ.jcl:72-73], [app/jcl/TRANFILE.jcl:59-62] | `●` | Low |
| D-31 | `CBTRN01C` opens six files, reads three, writes nothing, and no job runs it — dead weight that still declares a dependency surface | [app/cbl/CBTRN01C.cbl:154-489] | `●` | Medium |
| D-32 | Batch run order exists nowhere in the JCL; it survives only as two scheduler exports (CA-7 and Control-M) with no stated precedence | [app/jcl/POSTTRAN.jcl:1-42], [app/scheduler/CardDemo.ca7:18-48], [app/scheduler/CardDemo.controlm:3-30] | `◐` | High |
| D-33 | Four persistence technologies in one estate — VSAM KSDS, DB2, IMS DL/I and MQ — each with its own schema language and its own recovery model | [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3], [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28], [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41], [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262] | `◐` (declarations read, unit not excavated) | High |
| D-34 | Assembler and macro dependencies survive in the batch utility layer, for a function (wait) with no COBOL equivalent in the estate | [app/asm/MVSWAIT.asm:1-30], [app/maclib/ASMWAIT.mac:1-20], [app/cbl/COBSWAIT.cbl:1-41] | `◐` | Medium |
| D-35 | A copybook named `UNUSED1Y` and a developer transaction `CDV1` are shipped in the production resource group | [app/cpy/UNUSED1Y.cpy:1-10], [app/csd/CARDDEMO.CSD:388-391] | `◐` | Low |

`○` **Debt not yet assessable.** The 12 unexcavated units contribute an unknown
quantity of debt that this table cannot enumerate. In particular:
authorization processing carries the only MQ and IMS code in the estate
[app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:262],
[app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41]; account management
holds the largest single program in the repository, 4 236 lines
[app/cbl/COACTUPC.cbl:1-4236]; and the reporting and statement units are
entirely unread. `retrospec/ledger/inventory.json` is the authority on file
and line counts.

---

## 4. Cross-cutting observations

1. `●` **Every integration is a file.** In the excavated set there is not one
   program-to-program `CALL` other than the LE abend service
   [app/cbl/CBTRN02C.cbl:711], [app/cbl/CBACT04C.cbl:632],
   [app/cbl/CBTRN01C.cbl:473]. Online-to-online handover is `XCTL` with a
   commarea [app/cbl/COSGN00C.cbl:231-239]; batch-to-batch handover is a
   dataset.
2. `●` **Reference data is replaced, never versioned.** Both the rate table and
   the security file are deleted, redefined and REPROed as a unit
   [app/jcl/DISCGRP.jcl:22-61], [app/jcl/DUSRSECJ.jcl:58-88].
3. `◐` **The estate has no single deployment boundary.** Three CSD members
   exist: the core group [app/csd/CARDDEMO.CSD:1-505], an authorization group
   [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-59], and further
   members listed as unassigned residue in `retrospec/ledger/units.json`.
4. `○` **No recovery or restart procedure is written down anywhere** in the
   repository for any excavated job [app/jcl/POSTTRAN.jcl:1-42],
   [app/jcl/COMBTRAN.jcl:1-52].

---

## 5. Related artifacts

- C4: `retrospec/system/c4-context.md`, `c4-containers.md`, `c4-components.md`
- Data: `retrospec/system/erd.md`
- DDD: `retrospec/system/bounded-contexts.md`
- Decisions and their observed consequences: `retrospec/adrs/`
