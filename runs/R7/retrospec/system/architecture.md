# Architecture Overview — CardDemo

## What the system is

CardDemo is a CICS-based credit card management and banking demonstration
application built for the AWS Mainframe Modernization platform. It
implements the full lifecycle of a card management system: user
authentication via CICS sign-on, menu-driven online transactions for card,
account, and customer management, daily batch processing for transaction
posting and interest accrual, reporting, statement generation, and an
extension for credit card authorization processing that integrates IMS DB,
DB2, and MQ. ● [app/cbl/COSGN00C.cbl:36-37] [app/csd/CARDDEMO.CSD:378-387]

The online tier is a set of pseudo-conversational COBOL/CICS programs that
share a common communication area (`CARDDEMO-COMMAREA`) passed via `CICS XCTL`
and `CICS RETURN ... COMMAREA`. Each program presents a BMS screen map,
receives input, performs file I/O against VSAM KSDS data sets, and routes to
the next program. The sign-on program (`COSGN00C`, transaction `CC00`) is the
entry point; it authenticates users against a `USRSEC` VSAM file and routes
to either the admin menu (`COADM01C`) or user menu (`COMEN01C`). ●
[app/cbl/COSGN00C.cbl:230-240] [app/cpy/COCOM01Y.cpy:19-44]

The batch tier consists of JCL-driven COBOL programs executed by a job
scheduler (Control-M and CA7 definitions are present). Batch programs read
sequential feeds and VSAM files, validate and post transactions
(`CBTRN02C`), accrue monthly interest (`CBACT04C`), generate reports and
statements, and perform file maintenance. The authorization extension
adds IMS DB for hierarchical authorization storage, DB2 for fraud
analytics, and MQ for message-based authorization request/response. ●
[app/app-authorization-ims-db2-mq/README.md:1-7, 48-57]
[app/scheduler/CardDemo.controlm:1-4]

## Module map

The 15 domain units from `retrospec/ledger/units.json`, their purposes and
key files:

| # | Unit | Purpose | Key files |
|---|---|---|---|
| 1 | authentication-and-session | Sign-on, credential check, shared CICS session/commarea context | `app/cbl/COSGN00C.cbl`, `app/cpy/COCOM01Y.cpy`, `app/cpy/CSUSR01Y.cpy` |
| 2 | user-administration | Create, update, delete, list security users; admin menu | `app/cbl/COADM01C.cbl`, `app/cbl/COUSR01C.cbl`, `app/cbl/COUSR03C.cbl` |
| 3 | menu-navigation | Main menu and dispatch to transaction programs | `app/cbl/COMEN01C.cbl`, `app/cpy/COMEN02Y.cpy` |
| 4 | card-management | Card list, detail view, update against card master and cross-reference | `app/cbl/COCRDLIC.cbl`, `app/cbl/COCRDUPC.cbl`, `app/cpy/CVCRD01Y.cpy` |
| 5 | account-management | Account master inquiry and update, batch readers | `app/cbl/CBACT01C.cbl`, `app/cbl/COACTUPC.cbl`, `app/cpy/CVACT01Y.cpy` |
| 6 | interest-calculation | Monthly interest accrual by account group; disclosure-group rate lookup | `app/cbl/CBACT04C.cbl`, `app/cpy/CVTRA01Y.cpy`, `app/cpy/CVTRA02Y.cpy` |
| 7 | transaction-posting | Daily transaction validation and posting to accounts and transaction master | `app/cbl/CBTRN01C.cbl`, `app/cbl/CBTRN02C.cbl`, `app/cpy/CVTRA05Y.cpy` |
| 8 | transaction-inquiry | Transaction list, add, view screens | `app/cbl/COTRN00C.cbl`, `app/cbl/COTRN01C.cbl`, `app/cbl/COTRN02C.cbl` |
| 9 | bill-payment | Online bill payment against account balance | `app/cbl/COBIL00C.cbl` |
| 10 | customer-data-management | Customer master access; export/import of card corpus | `app/cbl/CBCUS01C.cbl`, `app/cbl/CBEXPORT.cbl`, `app/cbl/CBIMPORT.cbl` |
| 11 | transaction-type-reference | Transaction type and category reference data in DB2 | `app/app-transaction-type-db2/cbl/COTRTUPC.cbl`, `app/app-transaction-type-db2/dcl/DCLTRTYP.dcl` |
| 12 | authorization-processing | Pending-authorization capture, enquiry, purge over IMS/DB2 with MQ | `app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl`, `app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl` |
| 13 | statements | Customer statement generation in text and HTML | `app/cbl/CBSTM03A.CBL`, `app/cbl/CBSTM03B.CBL` |
| 14 | reporting | Transaction reports and category-balance printing | `app/cbl/CBTRN03C.cbl`, `app/cbl/CORPT00C.cbl` |
| 15 | batch-orchestration | Job scheduling, CICS resource definitions, utility steps | `app/csd/CARDDEMO.CSD`, `app/scheduler/CardDemo.controlm`, `app/scheduler/CardDemo.ca7` |

● [retrospec/ledger/units.json:4-348]

## Technology stack

| Layer | Technology | Evidence |
|---|---|---|
| Online transaction processing | CICS | `app/csd/CARDDEMO.CSD:378-387` (transaction `CC00` → `COSGN00C`) |
| Batch processing | JCL | `app/jcl/INTCALC.jcl:1,22` (`//INTCALC JOB`, `EXEC PGM=CBACT04C`) |
| Business logic | COBOL | `app/cbl/COSGN00C.cbl:22-23` (PROGRAM-ID `COSGN00C`) |
| Screen maps | BMS | `app/bms/COSGN00.bms:19-25` (DFHMSD mapset) |
| Primary storage | VSAM KSDS | `app/csd/CARDDEMO.CSD:1-5` (FILE `ACCTDAT` → `ACCTDATA.VSAM.KSDS`), `app/csd/CARDDEMO.CSD:88-99` (FILE `USRSEC`) |
| Authorization extension storage | IMS DB (HIDAM) | `app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1` |
| Fraud analytics | DB2 | `app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1` |
| Message queue | MQ | `app/app-authorization-ims-db2-mq/README.md:56` |
| Reference data (transaction types) | DB2 | `app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1` |
| Job scheduler | Control-M, CA7 | `app/scheduler/CardDemo.controlm:1-4`, `app/scheduler/CardDemo.ca7:1` |
| Assembler utilities | HLASM | `app/asm/MVSWAIT.asm:1`, `app/asm/COBDATFT.asm:1` |
| CICS resource definitions | CSD | `app/csd/CARDDEMO.CSD:1-505` |
| Abend handling | LE `CEE3ABD` | `app/cbl/CBACT04C.cbl:628-632` |

● [retrospec/ledger/inventory.json:6-91] (file counts by extension: 44 `.cbl`,
62 `.cpy`, 46 `.jcl`, 21 `.bms`, 2 `.asm`, 4 `.dbd`, 4 `.psb`, 3 `.dcl`,
6 `.ddl`, 4 `.csd`)

## Technology debt table

| # | Debt item | Anchor | Confidence |
|---|---|---|---|
| TD-01 | **VSAM KSDS as sole persistent store for core business data** — accounts, cards, customers, transactions, user security, cross-references, and disclosure-group rates are all stored in VSAM KSDS files. No relational database, no transactional integrity beyond CICS file-level locking (`UPDATEMODEL(LOCKING)`), no referential enforcement. | `app/csd/CARDDEMO.CSD:1-5` (FILE `ACCTDAT`), `app/csd/CARDDEMO.CSD:88-99` (FILE `USRSEC`), `app/jcl/INTCALC.jcl:28-41` (DD bindings to VSAM DSNs) | ● |
| TD-02 | **Clear-text password storage** — `SEC-USR-PWD` is stored as `PIC X(08)` clear text in the USRSEC VSAM file. Seed data shows passwords like `PASSWORDA` / `PASSWORDU`. No hashing, salting, or encryption. | `app/cpy/CSUSR01Y.cpy:21`, `app/jcl/DUSRSECJ.jcl:35-44` | ● |
| TD-03 | **Case-insensitive password comparison** — `FUNCTION UPPER-CASE` is applied to the password before comparison, making passwords case-insensitive by construction. | `app/cbl/COSGN00C.cbl:135-136` | ● |
| TD-04 | **No account lockout or retry limit** — failed sign-on attempts simply re-display the screen with an error message. Unlimited retries are possible, enabling brute-force attacks. | `app/cbl/COSGN00C.cbl:241-257` | ● |
| TD-05 | **2-digit year display** — the sign-on screen truncates the 4-digit year to 2 digits (`WS-CURDATE-YEAR(3:2)` → `WS-CURDATE-YY`). The underlying field is 4 digits, so computation is unaffected, but the display is Y2K-style. | `app/cbl/COSGN00C.cbl:188`, `app/cpy/CSDAT01Y.cpy:20` | ● |
| TD-06 | **Missing final-flush in interest calculation** — the `PERFORM UNTIL END-OF-FILE = 'Y'` loop in `CBACT04C` is test-before, so the last account's accumulated interest (`WS-TOTAL-INT`) is never posted to the account master. The `ELSE` branch containing `PERFORM 1050-UPDATE-ACCOUNT` is dead code. This is a data-integrity bug: every run under-posts the final account's interest. | `app/cbl/CBACT04C.cbl:188, 219-220, 222-228` | ● |
| TD-07 | **Fee computation is a no-op stub** — `1400-COMPUTE-FEES` contains only `* To be implemented` and `EXIT`. Fees are never computed despite the JCL comment saying "compute interest and fees". | `app/cbl/CBACT04C.cbl:518-520`, `app/jcl/INTCALC.jcl:20` | ● |
| TD-08 | **Balance record dumped to SYSOUT on every iteration** — `DISPLAY TRAN-CAT-BAL-RECORD` writes account financial data to the job log on every loop iteration in the interest batch, exposing account financial data in the SYSOUT spool. | `app/cbl/CBACT04C.cbl:193` | ● |
| TD-09 | **Cycle credit/debit zeroed without accumulation** — `1050-UPDATE-ACCOUNT` unconditionally moves 0 to `ACCT-CURR-CYC-CREDIT` and `ACCT-CURR-CYC-DEBIT`, destroying existing cycle totals when interest is posted. | `app/cbl/CBACT04C.cbl:353-354` | ● |
| TD-10 | **Misleading error messages from copy-paste** — `0200-DISCGRP-OPEN` displays `'ERROR OPENING DALY REJECTS FILE'` on failure (it is the disclosure-group file, not daily rejects). `9000-DALYTRAN-CLOSE` in `CBTRN01C` displays `'ERROR CLOSING CUSTOMER FILE'` but checks `DALYTRAN-STATUS`. | `app/cbl/CBACT04C.cbl:281`, `app/cbl/CBTRN01C.cbl:372` | ● |
| TD-11 | **Dead opens in CBTRN01C** — `CUSTOMER-FILE` and `CARD-FILE` are opened `INPUT` but never read by the main loop. `TRANSACT-FILE` is also opened but never referenced. | `app/cbl/CBTRN01C.cbl:273, 309, 345` | ● |
| TD-12 | **Typo in field name propagated across codebase** — `ACCT-EXPIRAION-DATE` (not `EXPIRATION`) in `CVACT01Y.cpy`. The typo propagates to every program that references the field. | `app/cpy/CVACT01Y.cpy:11`, `app/cbl/CBTRN02C.cbl:414` | ● |
| TD-13 | **Typo in timestamp field names** — `DB2-STREEP-1/2/3` (apparent misspelling of "STREP" or "SEP") in `CBACT04C` and `CBTRN02C`. | `app/cbl/CBACT04C.cbl:153, 155, 157`, `app/cbl/CBTRN02C.cbl:162-166` | ● |
| TD-14 | **Validation failure reason overwrite** — in `CBTRN02C`, if both the overlimit check (reason 102) and expiration check (reason 103) fail, the expiration check overwrites reason 102 with 103 — only the last failure reason survives. The checks are sequential, not nested; there is no short-circuit. | `app/cbl/CBTRN02C.cbl:407-420` | ● |
| TD-15 | **Partial posting without rollback** — in `CBTRN02C`, `2800-UPDATE-ACCOUNT-REC` sets `WS-VALIDATION-FAIL-REASON = 109` on `INVALID KEY` for the REWRITE, but this is inside `2000-POST-TRANSACTION` which is only called after validation passed. The reject path is not invoked; the transaction may already be partially posted (TCATBAL already updated). | `app/cbl/CBTRN02C.cbl:554-559` | ● |
| TD-16 | **COMBTRAN REPRO without DELETE** — `COMBTRAN.jcl` REPROs a combined file into the transaction master KSDS without first deleting existing records, potentially overwriting or duplicating `TRAN-ID` keys. | `app/jcl/COMBTRAN.jcl:41-49` | ◐ |
| TD-17 | **No CICS RECEIVE RESP check** — `COSGN00C` captures `RESP`/`RESP2` on `CICS RECEIVE MAP` but never checks them. If the RECEIVE fails, the program proceeds to validate potentially stale/garbage input. | `app/cbl/COSGN00C.cbl:110-130` | ● |
| TD-18 | **No validation of `SEC-USR-TYPE` values** — the `ELSE` branch in `COSGN00C` catches any `SEC-USR-TYPE` that is not `'A'`, including unexpected values. A corrupt value would be treated as a regular user and routed to `COMEN01C`. | `app/cbl/COSGN00C.cbl:230-239` | ● |
| TD-19 | **Assembler modules for batch orchestration** — `COBDATFT.asm` and `MVSWAIT.asm` are hand-written assembler modules for file date formatting and wait-step processing, adding platform-specific maintenance burden. | `app/asm/COBDATFT.asm:1`, `app/asm/MVSWAIT.asm:1` | ● |
| TD-20 | **`CDEMO-USER-ID` populated before credential check** — the commarea carries the unauthenticated user-id even when authentication fails, since `CDEMO-USER-ID` is set at line 134 unconditionally before the `READ-USER-SEC-FILE` call. | `app/cbl/COSGN00C.cbl:134` | ● |
| TD-21 | **Dual scheduler definitions** — both Control-M (`CardDemo.controlm`) and CA7 (`CardDemo.ca7`) scheduler definitions are present, creating ambiguity about which is authoritative. | `app/scheduler/CardDemo.controlm:1`, `app/scheduler/CardDemo.ca7:1` | ◐ |
| TD-22 | **No CICS ABEND handling in sign-on** — `COSGN00C` has no `EXEC CICS ABEND`, `CALL CEE3ABD`, or `HANDLE ABEND`. All CICS READ errors are handled by re-displaying the screen, but catastrophic CICS failures would not be caught. | `app/cbl/COSGN00C.cbl:1-260` | ● |
| TD-23 | **Hardcoded transaction and program names** — XCTL targets (`'COADM01C'`, `'COMEN01C'`), transaction IDs (`'CC00'`), and file names (`'USRSEC  '`) are hardcoded in program source rather than configurable. | `app/cbl/COSGN00C.cbl:36-39, 232, 237` | ● |
| TD-24 | **Default fallback rate without type/cat code reset** — when DISCGRP lookup fails with status `'23'`, only `FD-DIS-ACCT-GROUP-ID` is set to `'DEFAULT'`; the retry READ relies on key fields still being populated from the failed read. | `app/cbl/CBACT04C.cbl:436-444` | ● |
