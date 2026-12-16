# CardDemo - Bounded contexts (DDD reading)

Glyphs: `●` confirmed · `◐` inferred · `○` gap. The three excavated units (`interest-calculation`, `transaction-posting`, `authentication-and-session`) are read deeply; the twelve out-of-scope units are mapped provisionally (`◐`) from headers, CSD and JCL. Ubiquitous-language terms are quoted **verbatim** from identifiers, literals and comments.

## 1. Context map

```mermaid
flowchart LR
    subgraph ID["Identity and Session"]
        AUTH[authentication-and-session]
        USRADM[user-administration]
        MENU[menu-navigation]
    end
    subgraph LEDGER["Account Ledger"]
        POST[transaction-posting]
        INT[interest-calculation]
        BILL[bill-payment]
        ACCT[account-management]
    end
    subgraph PORTFOLIO["Customer and Card Portfolio"]
        CARD[card-management]
        CUST[customer-data-management]
    end
    subgraph TXN["Transaction Records"]
        TRQ[transaction-inquiry]
        RPT[reporting]
        STM[statements]
    end
    subgraph REF["Reference Data"]
        TTYP[transaction-type-reference]
        DISC[disclosure groups - DISCGRP job and CVTRA02Y]
    end
    subgraph OPS["Operations Platform"]
        ORCH[batch-orchestration]
    end
    subgraph EXT["Authorization - optional"]
        AUTHZ[authorization-processing]
    end
    KERNEL{{Shared kernel: COCOM01Y commarea, CVACT01Y CVACT03Y CVTRA05Y layouts, type and category codes, APPL-RESULT CEE3ABD convention}}
    AUTH -- "commarea contract, conformist" --> MENU
    MENU -- "XCTL dispatch, conformist" --> LEDGER
    MENU -- "XCTL dispatch, conformist" --> PORTFOLIO
    MENU -- "XCTL dispatch, conformist" --> TXN
    MENU -. "INQUIRE PROGRAM guard, optional" .-> AUTHZ
    POST -- "TCATBALF customer-supplier" --> INT
    INT -- "SYSTRAN GDG, then COMBTRAN" --> TXN
    POST -- "TRANSACT KSDS" --> TXN
    BILL -- "TRANSACT KSDS" --> TXN
    PORTFOLIO -- "CARDXREF lookup, conformist" --> LEDGER
    REF -. "codes by convention, no validation" .-> LEDGER
    DISC -- "rate table, supplier" --> INT
    ORCH -- "CEMT close open bracket" --> LEDGER
    ORCH -- "CEMT close open bracket" --> ID
    AUTHZ -- "CBPAUP0J in daily chain" --> ORCH
    KERNEL --- ID
    KERNEL --- LEDGER
    KERNEL --- TXN
```

## 2. Contexts

### 2.1 Identity and Session (`authentication-and-session`, `user-administration`, `menu-navigation`) - deep for sign-on

- **Core model.** ● `SEC-USER-DATA` (id, names, clear password, one-letter type) is the aggregate; the session is the commarea `CDEMO-GENERAL-INFO` [app/cpy/CSUSR01Y.cpy:17-23] [app/cpy/COCOM01Y.cpy:20-31].
- **Invariants actually enforced.** ● User id and password upper-cased; exact 8-byte key read; plaintext equality; type `'A'` -> `COADM01C`, everything else -> `COMEN01C` [app/cbl/COSGN00C.cbl:132-136] [app/cbl/COSGN00C.cbl:211-240] (BR-AUT-06, BR-AUT-07, BR-AUT-10, BR-AUT-12). ● Admin-only menu options refused when `CDEMO-USRTYP-USER` [app/cbl/COMEN01C.cbl:136-141].
- **Invariants NOT enforced.** ● No lockout, no audit, no re-verification of the type after sign-on (re-derivation commented out) [app/cbl/COSGN00C.cbl:209-257] [app/cbl/COMEN01C.cbl:181-182] [app/cbl/COUSR01C.cbl:172-173] (BR-AUT-16, BR-AUT-20, A-AUT-03, A-AUT-11).
- **Language.** `USRSEC`, `SEC-USR-TYPE`, `CDEMO-USRTYP-ADMIN` / `CDEMO-USRTYP-USER`, `CDEMO-PGM-ENTER` / `CDEMO-PGM-REENTER`, "Signon Screen", "Regular users", "Admin users", "User List (Security)", "No access - Admin Only option..." [app/cbl/COSGN00C.cbl:39] [app/cpy/COCOM01Y.cpy:26-31] [app/cbl/COMEN01C.cbl:5] [app/cbl/COADM01C.cbl:5] [app/cpy/COADM02Y.cpy:28] [app/cbl/COMEN01C.cbl:139].
- ◐ `user-administration` and `menu-navigation` belong here by data (`USRSEC`) and by contract (they consume and produce `COCOM01Y`), read only in targeted spans.

### 2.2 Account Ledger (`transaction-posting`, `interest-calculation`, `bill-payment`, `account-management`) - deep for posting and interest

- **Core model.** ● `ACCOUNT-RECORD` is the money aggregate: `ACCT-CURR-BAL`, `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`, `ACCT-GROUP-ID` [app/cpy/CVACT01Y.cpy:4-17]. ● `TRAN-CAT-BAL-RECORD` is the per-(account, type, category) cycle accumulator that feeds interest [app/cpy/CVTRA01Y.cpy:4-10].
- **Domain events (as files).** ● Daily: `DALYTRAN-RECORD` in -> account and category balances updated, `TRAN-RECORD` written, or `REJECT-RECORD` with a reason 100-103 [app/cbl/CBTRN02C.cbl:370-465]. ● Monthly: interest per balance row -> `SYSTRAN(+1)`; account balance += total; cycle counters reset [app/cbl/CBACT04C.cbl:350-356] [app/cbl/CBACT04C.cbl:462-500].
- **Rules in the language of the code.** ● "OVERLIMIT TRANSACTION" = `ACCT-CREDIT-LIMIT < ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` [app/cbl/CBTRN02C.cbl:403-412]; "TRANSACTION RECEIVED AFTER ACCT EXPIRATION" = `ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS(1:10)` [app/cbl/CBTRN02C.cbl:414-419]; "cycle credit" receives amounts `>= 0`, "cycle debit" amounts `< 0` [app/cbl/CBTRN02C.cbl:548-552]; monthly interest = `(TRAN-CAT-BAL * DIS-INT-RATE) / 1200` [app/cbl/CBACT04C.cbl:464-465]; "Int. for a/c" description, `'System'` source [app/cbl/CBACT04C.cbl:484-489].
- **Relationship to Portfolio.** ● Conformist downstream of the card cross-reference: a transaction is accepted only if `DALYTRAN-CARD-NUM` is a key of `XREFFILE`, and the account is whatever `XREF-ACCT-ID` says [app/cbl/CBTRN02C.cbl:380-395].
- **Relationship inside the context.** ● `transaction-posting` is supplier of `TCATBALF` to `interest-calculation` (customer); the customer never resets the supplier's rows [app/cbl/CBTRN02C.cbl:467-542] [app/cbl/CBACT04C.cbl:236] (Q-015).
- ◐ `bill-payment` is an online member of this context: it rewrites `ACCT-CURR-BAL` and writes a `TRAN-RECORD` type `'02'` "BILL PAYMENT - ONLINE" [app/cbl/COBIL00C.cbl:220-224] [app/cbl/COBIL00C.cbl:234]. ◐ `account-management` owns the aggregate's online view/update and the only optimistic-lock pattern seen [app/cbl/COACTUPC.cbl:3950].

### 2.3 Customer and Card Portfolio (`card-management`, `customer-data-management`) - provisional ◐

- ◐ Aggregates `CUSTOMER-RECORD`, `CARD-RECORD`, `CARD-XREF-RECORD`; the cross-reference is the published language of this context towards the ledger (`XREF-CARD-NUM`, `XREF-CUST-ID`, `XREF-ACCT-ID`) [app/cpy/CVCUS01Y.cpy:4-23] [app/cpy/CVACT02Y.cpy:4-11] [app/cpy/CVACT03Y.cpy:4-8].
- ◐ "Branch Migration" export/import is this context's integration with an external counterpart (`EXPORT-BRANCH-ID`, `EXPORT-REGION-CODE`) [app/cbl/CBEXPORT.cbl:8] [app/cpy/CVEXPORT.cpy:17-18].
- Language: `CARDDAT`, `CARDAIX`, `CCXREF`, `CXACAIX`, `XREF`, "card xref", "Credit Card List/View/Update" [app/csd/CARDDEMO.CSD:13] [app/csd/CARDDEMO.CSD:37] [app/csd/CARDDEMO.CSD:63] [app/cpy/CVACT03Y.cpy:2] [app/cpy/COMEN02Y.cpy:39-51].

### 2.4 Transaction Records (`transaction-inquiry`, `reporting`, `statements`) - provisional ◐

- ◐ Read-mostly context over `TRAN-RECORD` and its GDG copies: list/view/add screens, `TRANREPT` report, `CREASTMT` statements [app/cbl/COTRN00C.cbl:5] [app/jcl/TRANREPT.jcl:59] [app/jcl/CREASTMT.JCL:79]. ● `COTRN02C` ("Transaction Add") is also a writer and an id generator [app/cbl/COTRN02C.cbl:448-451] [app/cbl/COTRN02C.cbl:713-718].
- Language: `TRANSACT`, `DALYREPT` / "Daily Transaction Report", `TRANSACT.DALY`, `TRANSACT.BKUP`, `TRXFL` [app/cpy/CVTRA07Y.cpy:5-8] [app/jcl/TRANREPT.jcl:37-38] [app/jcl/CREASTMT.JCL:29].

### 2.5 Reference Data (`transaction-type-reference`, disclosure groups) - provisional ◐ except the rate lookup

- ● Disclosure group rates: `DIS-GROUP-RECORD` keyed (`DIS-ACCT-GROUP-ID`, `DIS-TRAN-TYPE-CD`, `DIS-TRAN-CAT-CD`), replaced wholesale by job `DISCGRP`, no effective dates; the `DEFAULT` group is the contractual fallback [app/cpy/CVTRA02Y.cpy:4-10] [app/jcl/DISCGRP.jcl:22-61] [app/cbl/CBACT04C.cbl:436-439] (BR-INT-07, BR-INT-28).
- ◐ Transaction types and categories: VSAM `TRANTYPE` / `TRANCATG` plus DB2 `CARDDEMO.TRANSACTION_TYPE` in the extension; weekly refresh chain [app/jcl/TRANTYPE.jcl:36-42] [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545] [app/scheduler/CardDemo.controlm:26-31].
- **Relationship.** ● Published language **not honoured**: the ledger context copies codes verbatim and never validates them (`* ADD MORE VALIDATIONS HERE`) [app/cbl/CBTRN02C.cbl:370-378] (A-TRP-10).
- Language: `DISCGRP`, "disclosure group", `DEFAULT`, `ZEROAPR`, `TRANCATG`, `TRANTYPE`, "transaction category type", `TRAN-CAT-TYPE-DESC` [app/cpy/CVTRA02Y.cpy:2] [app/data/ASCII/discgrp.txt:18] [app/data/ASCII/discgrp.txt:35] [app/cpy/CVTRA04Y.cpy:2-8].

### 2.6 Operations Platform (`batch-orchestration`) - provisional ◐, bracket ●

- ● The `CLOSEFIL` / `WAITSTEP` / `OPENFIL` bracket is a platform concern imposed on every batch context [app/jcl/CLOSEFIL.jcl:26-30] [app/jcl/WAITSTEP.jcl:22-26] [app/jcl/OPENFIL.jcl:26-30] [app/scheduler/CardDemo.ca7:18-124].
- ◐ Owns the CSD, the two scheduler definitions, wait/date utilities and the internal-reader path [app/csd/CARDDEMO.CSD:499-503] [app/jcl/INTRDRJ1.JCL:6].

### 2.7 Authorization (`authorization-processing`) - external/optional ◐

- ◐ Different technology stack (IMS DB, DB2, MQ), own CSD group file, own copybooks (`CIPAUDTY`, `CIPAUSMY` are god nodes of their own community in `parse.sh lens communities`) [app/app-authorization-ims-db2-mq/README.md:1-7] [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:39-60]. ● Coupled to the core by two threads: menu option 11 with an `INQUIRE PROGRAM` guard and job `CBPAUP0J` in the daily CA7 chain [app/cbl/COMEN01C.cbl:147-159] [app/scheduler/CardDemo.ca7:42-43].

## 3. Shared kernel actually found in code

| Kernel element | What is shared | Sharers (evidence) | Grade |
|---|---|---|---|
| `COCOM01Y` (`CARDDEMO-COMMAREA`) | Session and navigation contract; 88-levels for user type and enter/re-enter | Copied by `COSGN00C` and, per the unit data dictionary grep, by `COACTUPC`, `COACTVWC`, `COADM01C`, `COBIL00C`, `COCRDLIC`, `COCRDSLC`, `COCRDUPC`, `COMEN01C`, `CORPT00C`, `COTRN00C`, `COTRN01C`, `COTRN02C`, `COUSR00C`..`COUSR03C`; fan-in 19 in the substrate [app/cpy/COCOM01Y.cpy:19-44] [app/cbl/COSGN00C.cbl:48] | ● |
| `CVACT01Y` (`ACCOUNT-RECORD`) | Money fields and their PICs | Batch `CBTRN02C`, `CBACT04C`, `CBTRN01C`; online account, bill-payment programs (fan-in 13) [app/cbl/CBTRN02C.cbl:121] [app/cbl/CBACT04C.cbl:1-56] [app/cpy/CVACT01Y.cpy:4-17] | ● |
| `CVACT03Y` (`CARD-XREF-RECORD`) | Card -> customer/account resolution (fan-in 14, highest of the record layouts) | `CBTRN02C`, `CBACT04C`, `CBTRN01C`, `CBEXPORT`, `CBTRN03C`, statements [app/cbl/CBTRN02C.cbl:112] [app/cpy/CVACT03Y.cpy:4-8] | ● |
| `CVTRA05Y` (`TRAN-RECORD`) and its twin `CVTRA06Y` | The 350-byte transaction shape, `TRAN-ID X(16)`, `TRAN-PROC-TS` at 304 = AIX key | `CBTRN02C`, `CBACT04C`, `COBIL00C`, `COTRN02C`, `CBTRN03C`, `CBEXPORT`, SORT `SYMNAMES` [app/cpy/CVTRA05Y.cpy:4-18] [app/jcl/COMBTRAN.jcl:27-30] [app/jcl/TRANFILE.jcl:84] | ● |
| Type / category codes | `X(02)` type + `9(04)` category as literals: `'01'`/`'05'` interest, `'02'`/`2` bill payment; reference rows keyed the same way | [app/cbl/CBACT04C.cbl:482-483] [app/cbl/COBIL00C.cbl:220-221] [app/cpy/CVTRA04Y.cpy:6-7] [app/cpy/CVTRA02Y.cpy:7-8] | ● literals; ◐ meaning |
| File-status / abend convention | `APPL-RESULT` (0/8/12/16, `APPL-AOK`, `APPL-EOF`), `IO-STATUS-04` decoding with `TWO-BYTES-BINARY`, `9910-DISPLAY-IO-STATUS`, `9999-ABEND-PROGRAM` -> `CEE3ABD` with `ABCODE 999` | `CBACT04C`, `CBTRN02C`, `CBTRN01C` (fan-in 8 on `CEE3ABD`) [app/cbl/CBACT04C.cbl:133-135] [app/cbl/CBACT04C.cbl:628-648] [app/cbl/CBTRN02C.cbl:142-144] [app/cbl/CBTRN02C.cbl:707-727] [app/cbl/CBTRN01C.cbl:469-489] | ● |
| DB2-format timestamp builder | `COBOL-TS` -> `DB2-FORMAT-TS` `YYYY-MM-DD-HH.MM.SS.hh0000` from `FUNCTION CURRENT-DATE`, duplicated per program (not a copybook) | [app/cbl/CBACT04C.cbl:141-165] [app/cbl/CBACT04C.cbl:613-626] [app/cbl/CBTRN02C.cbl:149-174] [app/cbl/CBTRN02C.cbl:692-705]; the online equivalent is `WS-TIMESTAMP` in `CSDAT01Y` [app/cpy/CSDAT01Y.cpy:42-55] | ● |
| Online display kernel | `COTTL01Y` titles, `CSDAT01Y` date/time, `CSMSG01Y` messages, `DFHAID`, `DFHBMSCA` (fan-in 20 each) | every online program [app/cbl/COSGN00C.cbl:48-58] | ● |
| Operational bracket | `CLOSEFIL` / `WAITSTEP` / `OPENFIL` | every scheduled chain [app/scheduler/CardDemo.ca7:18-124] [app/scheduler/CardDemo.controlm:3-92] | ● |

## 4. Context relationships (pattern, evidence)

| Upstream -> downstream | Pattern | Evidence | Grade |
|---|---|---|---|
| Identity -> every online context | **Conformist**: downstream programs trust `CDEMO-USER-ID`/`CDEMO-USER-TYPE` as delivered; presence of a commarea is the proof of sign-on | [app/cbl/COMEN01C.cbl:82-90] [app/cbl/COADM01C.cbl:86-94] [app/cbl/COMEN01C.cbl:136-141] | ● |
| Menu -> feature programs | **Conformist / open host by table**: static option table names the program and the required type letter | [app/cpy/COMEN02Y.cpy:25-98] [app/cbl/COMEN01C.cbl:156-159] | ● |
| Portfolio (xref) -> Ledger | **Conformist**: the ledger has no card model of its own; card validity = key exists in `XREFFILE`; card status never read | [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBTRN02C.cbl:28-61] | ● |
| Posting -> Interest | **Customer-supplier through a file** (`TCATBALF`); supplier increments, customer reads; no reset contract | [app/cbl/CBTRN02C.cbl:503-528] [app/cbl/CBACT04C.cbl:236] | ● contract as coded; ○ intended reset |
| Interest -> Transaction Records | **Published language + batch pipeline**: `TRAN-RECORD` rows on `SYSTRAN(+1)`, merged by `COMBTRAN` SORT/REPRO | [app/jcl/INTCALC.jcl:37-41] [app/jcl/COMBTRAN.jcl:22-49] | ● |
| Reference -> Ledger | **Intended published language, not honoured** (no ACL, no validation) | [app/cbl/CBTRN02C.cbl:370-378] [app/cbl/CBTRN02C.cbl:503-510] | ● |
| Disclosure groups -> Interest | **Supplier with fallback contract** (`DEFAULT` row) | [app/cbl/CBACT04C.cbl:416-460] [app/data/ASCII/discgrp.txt:18-34] | ● |
| Operations -> all batch | **Separate ways at code level, coupled at runtime**: no program knows about the bracket; correctness depends on scheduler order | [app/jcl/POSTTRAN.jcl:23-42] [app/scheduler/CardDemo.ca7:18-124] | ● |
| Core -> Authorization extension | **Optional partnership**: `INQUIRE PROGRAM` before XCTL; purge job in the daily chain | [app/cbl/COMEN01C.cbl:147-159] [app/scheduler/CardDemo.ca7:42-43] | ● |
| Core -> DB2 transaction-type extension | **Parallel model** (same reference data in VSAM and DB2), refreshed weekly by extract | [app/jcl/TRANTYPE.jcl:36-42] [app/app-transaction-type-db2/README.md:45-47] | ◐ |

## 5. Ubiquitous language actually found (verbatim)

| Term | Meaning as used | Where |
|---|---|---|
| `DALYTRAN` | the daily transaction input file/record | [app/cpy/CVTRA06Y.cpy:4] [app/jcl/POSTTRAN.jcl:30-31] |
| `DALYREJS`, "DALY REJECTS" | the reject GDG (the misspelling also appears in a misrouted message) | [app/jcl/DALYREJS.jcl:24-28] [app/cbl/CBACT04C.cbl:281] |
| `TRANSACT`, "TRANSACATION MASTER" | the transaction master KSDS and its CICS file (typo verbatim in JCL comments) | [app/csd/CARDDEMO.CSD:76] [app/jcl/TRANBKP.jcl:35] |
| `TRANCAT`, `TCATBALF`, "transaction category balance" | per-account, per-type, per-category cycle balance | [app/cpy/CVTRA01Y.cpy:2-8] |
| `TRANCATG`, `TRANTYPE`, "transaction category type" | reference codes | [app/cpy/CVTRA03Y.cpy:2] [app/cpy/CVTRA04Y.cpy:2] |
| `XREF`, "card xref", `CCXREF`, `CXACAIX` | card -> customer/account cross-reference and its AIX path | [app/cpy/CVACT03Y.cpy:2] [app/csd/CARDDEMO.CSD:37] [app/csd/CARDDEMO.CSD:63] |
| `DISCGRP`, "disclosure group", `DIS-ACCT-GROUP-ID`, `DEFAULT`, `ZEROAPR` | pricing group of an account and its rate rows; fallback and zero-rate groups | [app/cpy/CVTRA02Y.cpy:2-6] [app/cbl/CBACT04C.cbl:437] [app/data/ASCII/discgrp.txt:35] |
| `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT`, "cycle credit/debit" | cycle accumulators; credit = amounts `>= 0`, debit = amounts `< 0`; reset by the interest flush | [app/cpy/CVACT01Y.cpy:13-14] [app/cbl/CBTRN02C.cbl:548-552] [app/cbl/CBACT04C.cbl:353-354] |
| Reason codes `100`, `101`, `102`, `103`, `109` | "INVALID CARD NUMBER FOUND", "ACCOUNT RECORD NOT FOUND", "OVERLIMIT TRANSACTION", "TRANSACTION RECEIVED AFTER ACCT EXPIRATION", account rewrite failure (dead) | [app/cbl/CBTRN02C.cbl:385-387] [app/cbl/CBTRN02C.cbl:397-399] [app/cbl/CBTRN02C.cbl:410-412] [app/cbl/CBTRN02C.cbl:417-419] [app/cbl/CBTRN02C.cbl:556-558] |
| `'System'`, "Int. for a/c" | source and description of interest transactions | [app/cbl/CBACT04C.cbl:484-486] |
| `'POS TERM'`, "BILL PAYMENT - ONLINE" | source and description of online bill payments | [app/cbl/COBIL00C.cbl:222-223] |
| `PARM-DATE` | 10-byte JCL parameter used as the id prefix of interest transactions | [app/cbl/CBACT04C.cbl:178] [app/jcl/INTCALC.jcl:22] |
| `SYSTRAN` | "system-generated" transactions GDG (interest output) | [app/jcl/INTCALC.jcl:41] [app/jcl/DEFGDGB.jcl:49] |
| `USRSEC`, `SEC-USR-TYPE` `'A'`/`'U'`, "Regular users", "Admin users" | credential store and the two roles | [app/csd/CARDDEMO.CSD:88] [app/cpy/CSUSR01Y.cpy:22] [app/cbl/COMEN01C.cbl:5] [app/cbl/COADM01C.cbl:5] |
| `CDEMO-PGM-ENTER` / `CDEMO-PGM-REENTER` | first entry vs re-entry of a pseudo-conversational program | [app/cpy/COCOM01Y.cpy:29-31] |
| `CLOSEFIL` / `OPENFIL` / `WAITSTEP` | the CICS file bracket around batch | [app/jcl/CLOSEFIL.jcl:1] [app/jcl/OPENFIL.jcl:1] [app/jcl/WAITSTEP.jcl:22] |
| `APPL-AOK` / `APPL-EOF`, "ABENDING PROGRAM", `ABCODE` 999 | batch outcome vocabulary | [app/cbl/CBTRN02C.cbl:142-144] [app/cbl/CBTRN02C.cbl:707-711] |
| `ACCT-EXPIRAION-DATE`, `CARD-EXPIRAION-DATE` | expiry dates (typo is part of the language) | [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVACT02Y.cpy:9] |
| "Branch Migration" | the export/import exchange of the customer corpus | [app/cbl/CBEXPORT.cbl:8] [app/cbl/CBIMPORT.cbl:8] |

○ Terms whose business meaning is not decidable from the code: the sign convention of `DALYTRAN-AMT` (Q-003), what a "cycle" is and when it closes (Q-015), the valid set of type/category codes (Q-016), and whether `ZEROAPR` / `A000000000` are production group ids.
