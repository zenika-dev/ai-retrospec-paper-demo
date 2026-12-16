# CardDemo — C4 level 3: components

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Only the excavated components are decomposed to paragraph level. The
> unexcavated online and batch programs appear as single `◐` boxes carrying
> their CSD or `units.json` evidence — they are known to exist, and nothing
> more is claimed. **Regenerate when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP.

---

## 1. Online region — components

```mermaid
C4Component
    title CardDemo CICS region - Components (only CC00 is excavated)
    Container_Boundary(cics, "CICS online region CICSAWSA") {
        Component(sgn, "COSGN00C - sign-on", "COBOL + CICS + BMS", "EXCAVATED: pseudo-conversational loop, credential compare, role fork")
        Component(map, "COSGN00 mapset and symbolic map", "BMS", "EXCAVATED: 11 named fields, all FSET; PASSWD is DRK with INITIAL underscores")
        Component(comm, "CARDDEMO-COMMAREA", "COBOL copybook COCOM01Y", "EXCAVATED: 160-byte session context passed on RETURN TRANSID and on both XCTLs")
        Component(adm, "COADM01C - admin menu", "COBOL + CICS", "INFERRED: XCTL target when the role byte is 'A'; unexcavated")
        Component(men, "COMEN01C - main menu", "COBOL + CICS", "INFERRED: XCTL target for every other role byte; unexcavated")
        Component(rest, "15 further online programs", "COBOL + CICS", "INFERRED from the CSD: account, card, transaction, bill-pay, report and user-admin screens; unexcavated")
    }
    ContainerDb(usrsec, "USRSEC KSDS", "VSAM, KEYS(8,0)", "The user security file, RECOVERY(NONE)")
    ContainerDb(othervsam, "ACCTDAT, CARDDAT, CUSTDAT, CCXREF, TRANSACT", "VSAM", "Declared to CICS; no excavated online reader")
    Rel(sgn, map, "SEND MAP and RECEIVE MAP", "BMS, no MAPONLY and no DATAONLY on the resend")
    Rel(sgn, usrsec, "READ by upper-cased user id, KEYLENGTH 8, no UPDATE", "EXEC CICS READ")
    Rel(sgn, comm, "Fills identity and breadcrumb on success only", "WORKING-STORAGE copy")
    Rel(sgn, adm, "XCTL when CDEMO-USRTYP-ADMIN", "EXEC CICS XCTL with commarea")
    Rel(sgn, men, "XCTL otherwise", "EXEC CICS XCTL with commarea")
    Rel(adm, rest, "Dispatches the admin screens", "INFERRED, unexcavated")
    Rel(men, rest, "Dispatches the user screens", "INFERRED, unexcavated")
    Rel(rest, othervsam, "Reads and updates the masters", "INFERRED, unexcavated")
```

### Evidence

| Component | Anchor | Conf. |
|---|---|---|
| `COSGN00C` main loop, `EIBCALEN` / `EIBAID` dispatch | [app/cbl/COSGN00C.cbl:72-102] | `●` |
| `READ-USER-SEC-FILE` and the credential compare | [app/cbl/COSGN00C.cbl:211-223] | `●` |
| Role fork and the two `XCTL`s | [app/cbl/COSGN00C.cbl:230-239] | `●` |
| `SEND-SIGNON-SCREEN` / `POPULATE-HEADER-INFO` | [app/cbl/COSGN00C.cbl:151-204] | `●` |
| Mapset attributes, `PASSWD` `DRK` + `FSET` + `INITIAL` | [app/bms/COSGN00.bms:175-180] | `●` |
| Output view redefining the input view | [app/cpy-bms/COSGN00.CPY:85] | `●` |
| `COADM01C` / `COMEN01C` as literals only | [app/cbl/COSGN00C.cbl:232], [app/cbl/COSGN00C.cbl:237] | `●` literal, `◐` behaviour |
| The 15 other programs | [app/csd/CARDDEMO.CSD:173-305] | `◐` |

`○` What `COADM01C` and `COMEN01C` do with a commarea that did not come from
`COSGN00C` is unknown; the sign-on itself never reads its inbound commarea
content, only its length [app/cbl/COSGN00C.cbl:64-67],
[app/cbl/COSGN00C.cbl:80].

---

## 2. Daily posting batch — components

```mermaid
C4Component
    title POSTTRAN - Components of CBTRN02C (excavated)
    Container_Boundary(post, "Daily posting batch - POSTTRAN") {
        Component(drv, "0000 main driver", "COBOL paragraph", "Opens six files, loops until DALYTRAN EOF, closes, sets RC=4 if any reject")
        Component(val, "1500-VALIDATE-TRAN", "COBOL paragraph", "Four checks in order: xref 100, account 101, credit limit 102, expiry 103 which overwrites 102")
        Component(pos, "2000-POST-TRANSACTION", "COBOL paragraph", "Builds TRAN-RECORD, stamps TRAN-PROC-TS from the clock")
        Component(tcb, "2700-UPDATE-TCATBAL", "COBOL paragraph", "WRITE on status 23, REWRITE otherwise; accumulates TRAN-CAT-BAL")
        Component(acc, "2800-UPDATE-ACCOUNT-REC", "COBOL paragraph", "ADDs to ACCT-CURR-BAL and routes the amount to a cycle bucket; REWRITE with NO status check")
        Component(wrt, "2900-WRITE-TRANSACTION-FILE", "COBOL paragraph", "WRITE to the master under key TRAN-ID; non-00 abends")
        Component(rej, "2500-WRITE-REJECT-REC", "COBOL paragraph", "430-byte record: the whole input plus reason code and text")
        Component(abd, "9999-ABEND-PROGRAM", "COBOL paragraph", "CALL CEE3ABD with ABCODE 999")
    }
    ContainerDb(acctds, "ACCTDATA KSDS", "VSAM I-O", "Account master")
    ContainerDb(tcatds, "TCATBALF KSDS", "VSAM I-O", "Category balances")
    ContainerDb(trands, "TRANSACT KSDS", "VSAM OPEN OUTPUT", "Transaction master, emptied at start-up")
    ContainerDb(rejds, "DALYREJS GDG", "Sequential, LRECL 430", "Deleted if the step abends")
    Rel(drv, val, "Per input record", "PERFORM")
    Rel(drv, pos, "When the reason code is zero", "PERFORM")
    Rel(drv, rej, "Otherwise", "PERFORM")
    Rel(pos, tcb, "Step 2 of 4", "PERFORM")
    Rel(pos, acc, "Step 3 of 4 - persists BEFORE the record exists", "PERFORM")
    Rel(pos, wrt, "Step 4 of 4", "PERFORM")
    Rel(tcb, tcatds, "WRITE or REWRITE", "VSAM, no syncpoint")
    Rel(acc, acctds, "REWRITE", "VSAM, no status check")
    Rel(wrt, trands, "WRITE", "VSAM, abends on non-00")
    Rel(rej, rejds, "WRITE", "Sequential")
    Rel(wrt, abd, "On any non-00 status", "PERFORM then CALL")
```

### Evidence

| Component | Anchor | Conf. |
|---|---|---|
| Main driver and the six opens | [app/cbl/CBTRN02C.cbl:194-232] | `●` |
| Validation order and reason codes 100/101/102/103 | [app/cbl/CBTRN02C.cbl:380-420] | `●` |
| `2000-POST-TRANSACTION` field-by-field build | [app/cbl/CBTRN02C.cbl:425-438] | `●` |
| `2700-UPDATE-TCATBAL` create-or-accumulate | [app/cbl/CBTRN02C.cbl:467-542] | `●` |
| `2800-UPDATE-ACCOUNT-REC`, no status check, dead reason 109 | [app/cbl/CBTRN02C.cbl:545-560] | `●` |
| `2900-WRITE-TRANSACTION-FILE` | [app/cbl/CBTRN02C.cbl:562-579] | `●` |
| `2500-WRITE-REJECT-REC` | [app/cbl/CBTRN02C.cbl:446-465] | `●` |
| `9999-ABEND-PROGRAM` | [app/cbl/CBTRN02C.cbl:707-711] | `●` |
| `CBTRN01C`, the never-scheduled sibling | [app/cbl/CBTRN01C.cbl:154-489] | `●` |

`●` **The failure window is a component-level fact, not a footnote**: the two
balance components persist before the record component runs, and there is no
syncpoint or back-out anywhere in the program or the job
[app/cbl/CBTRN02C.cbl:440-442], [app/cbl/CBTRN02C.cbl:193-727],
[app/jcl/POSTTRAN.jcl:1-42].

---

## 3. Interest accrual batch — components

```mermaid
C4Component
    title INTCALC - Components of CBACT04C (excavated)
    Container_Boundary(intc, "Interest accrual batch - INTCALC") {
        Component(loop, "Main control-break loop", "COBOL", "Drives on TRANCAT-ACCT-ID changes over the category-balance file")
        Component(flush, "1050-UPDATE-ACCOUNT", "COBOL paragraph", "ADDs WS-TOTAL-INT to ACCT-CURR-BAL and forces both cycle buckets to zero; REWRITE")
        Component(getacc, "1100-GET-ACCT-DATA", "COBOL paragraph", "Random READ of the account by id; supplies ACCT-GROUP-ID")
        Component(getxref, "1110-GET-XREF-DATA", "COBOL paragraph", "READ of the xref by its ALTERNATE key to obtain the card number")
        Component(rate, "1200-GET-INTEREST-RATE", "COBOL paragraph", "Random READ on group+type+category, with a DEFAULT-group retry that is unguarded")
        Component(calc, "1300-COMPUTE-INTEREST", "COBOL paragraph", "balance times rate divided by the literal 1200, no ROUNDED")
        Component(tx, "1300-B-WRITE-TX", "COBOL paragraph", "Mints TRAN-ID as PARM-DATE plus a 6-digit suffix; type 01 category 05 source System")
        Component(fees, "1400-COMPUTE-FEES", "COBOL paragraph", "Empty stub")
    }
    ContainerDb(tcat, "TCATBALF KSDS", "VSAM INPUT sequential", "The driver file")
    ContainerDb(disc, "DISCGRP KSDS", "VSAM INPUT random", "Rate table, no effective date")
    ContainerDb(acct2, "ACCTDATA KSDS", "VSAM I-O", "Account master")
    ContainerDb(systran, "SYSTRAN GDG", "Sequential, LRECL 350", "Interest transactions, merged later by COMBTRAN")
    Rel(loop, tcat, "Sequential READ", "VSAM")
    Rel(loop, flush, "On an account break, except the last account", "PERFORM")
    Rel(loop, getacc, "On an account break", "PERFORM")
    Rel(loop, getxref, "On an account break", "PERFORM")
    Rel(loop, rate, "Per category row", "PERFORM")
    Rel(rate, disc, "READ, then retry under group DEFAULT", "VSAM random")
    Rel(loop, calc, "When the rate is not zero", "PERFORM")
    Rel(calc, tx, "Writes one transaction per category", "PERFORM")
    Rel(tx, systran, "WRITE", "Sequential GDG")
    Rel(flush, acct2, "REWRITE", "VSAM, no syncpoint")
    Rel(calc, fees, "Then", "PERFORM - no-op")
```

### Evidence

| Component | Anchor | Conf. |
|---|---|---|
| Control-break loop | [app/cbl/CBACT04C.cbl:188-222] | `●` |
| `1050-UPDATE-ACCOUNT` — interest plus cycle reset | [app/cbl/CBACT04C.cbl:350-356] | `●` |
| Last account never flushed (unreachable `ELSE`) | [app/cbl/CBACT04C.cbl:188-221] | `●` |
| `1200-GET-INTEREST-RATE` and the unguarded `DEFAULT` retry | [app/cbl/CBACT04C.cbl:415-460] | `●` primary, `◐` retry semantics |
| The formula, divided by the bare literal `1200` | [app/cbl/CBACT04C.cbl:464-465] | `●` |
| `1300-B-WRITE-TX` and the minted `TRAN-ID` | [app/cbl/CBACT04C.cbl:473-500] | `●` |
| `1400-COMPUTE-FEES` empty | [app/cbl/CBACT04C.cbl:518-520] | `●` |

---

## 4. Components that exist and are not decomposed here

`◐` Each of these is known from `retrospec/ledger/units.json` and from a
declaration file, and is deliberately shown as one opaque box rather than
omitted:

| Area | Declaration evidence |
|---|---|
| Account management screens and batch readers | [app/csd/CARDDEMO.CSD:306-326], [app/cbl/COACTUPC.cbl:1-4236] |
| Card management | [app/csd/CARDDEMO.CSD:347-377], [app/jcl/CARDFILE.jcl:1-128] |
| Transaction inquiry and bill payment | [app/csd/CARDDEMO.CSD:419-448], [app/csd/CARDDEMO.CSD:337-339] |
| User administration | [app/csd/CARDDEMO.CSD:449-481], [app/cbl/COADM01C.cbl:1-288] |
| Menu navigation | [app/cbl/COMEN01C.cbl:1-308], [app/cpy/COMEN02Y.cpy:1-101] |
| Statements | [app/cbl/CBSTM03A.CBL:1-924], [app/cpy/COSTM01.CPY:1-38] |
| Reporting | [app/cbl/CBTRN03C.cbl:1-649], [app/cpy/CVTRA07Y.cpy:1-73], [app/proc/TRANREPT.prc:1-82] |
| Customer data management, export and import | [app/cbl/CBEXPORT.cbl:1-582], [app/jcl/CUSTFILE.jcl:1-84] |
| Transaction-type reference (DB2) | [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3], [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1-49] |
| Authorization processing (IMS + DB2 + MQ) | [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:1-1026], [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41] |
| Batch orchestration and utilities | [app/scheduler/CardDemo.ca7:18-48], [app/asm/MVSWAIT.asm:1-30], [app/cbl/COBSWAIT.cbl:1-41] |
