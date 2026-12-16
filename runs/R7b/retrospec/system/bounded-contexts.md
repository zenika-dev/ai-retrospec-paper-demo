# Bounded Contexts — CardDemo

DDD reading of the CardDemo system, mapping domain units to bounded
contexts and identifying the shared kernel, context relationships, and
ubiquitous language.

## Context map

The system decomposes into 15 domain units (see
`retrospec/ledger/units.json`). Each unit is a candidate bounded
context. The three in-scope units are detailed below; the remaining
12 are listed with their context relationships at a summary level.

### In-scope bounded contexts

#### 1. Authentication & Session context

- **Unit:** `authentication-and-session`
- **Core program:** `COSGN00C` (CICS transid `CC00`)
- **Responsibility:** Credential validation (read USRSEC), session
  establishment (populate commarea), and dispatch to the admin or user
  menu based on user type.
- **Ubiquitous language:**
  - User ID (`SEC-USR-ID`, `WS-USER-ID`, `CDEMO-USER-ID`) ●
    [app/cpy/CSUSR01Y.cpy:18, app/cbl/COSGN00C.cbl:45, 134]
  - Password (`SEC-USR-PWD`, `WS-USER-PWD`) ●
    [app/cpy/CSUSR01Y.cpy:21, app/cbl/COSGN00C.cbl:46]
  - User type (`SEC-USR-TYPE`, `CDEMO-USER-TYPE`) — `A` = admin, `U` =
    user ● [app/cpy/CSUSR01Y.cpy:22, app/cpy/COCOM01Y.cpy:26-28]
  - Commarea (`CARDDEMO-COMMAREA`) — the shared session context ●
    [app/cpy/COCOM01Y.cpy:19]
  - Program context (`CDEMO-PGM-CONTEXT`) — `0` = enter, `1` = reenter
    ● [app/cpy/COCOM01Y.cpy:29-31]
  - Sign-on screen, transaction ID (`CC00`), mapset (`COSGN00`) ●
    [app/cbl/COSGN00C.cbl:37, app/bms/COSGN00.bms:26-28]
  - Pseudo-conversational return (`EXEC CICS RETURN TRANSID`) ●
    [app/cbl/COSGN00C.cbl:98-102]

- **Shared kernel contributor:** This context writes the identity
  fields of the shared commarea (`CDEMO-USER-ID`, `CDEMO-USER-TYPE`,
  `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`, `CDEMO-PGM-CONTEXT`).
  Downstream programs consume these to enforce authorization and
  maintain navigation state. ● [app/cbl/COSGN00C.cbl:224-228],
  [app/cpy/COCOM01Y.cpy:19-31].

- **Context relationships:**
  - **Shared kernel** with `menu-navigation` and `user-administration`
    via `CARDDEMO-COMMAREA` (copybook `COCOM01Y`). All three contexts
    read and write the commarea; `COSGN00C` is the origin (populates
    identity), and the menu/admin programs are consumers. ●
    [app/cpy/COCOM01Y.cpy:19-44].
  - **Conformist** to the commarea structure: `COSGN00C` must conform
    to the commarea layout defined in `COCOM01Y`; it does not own the
    full structure (customer, account, card, navigation fields are
    populated by other programs). ●
    [app/cpy/COCOM01Y.cpy:32-44] (fields not set by COSGN00C).

#### 2. Interest Calculation context

- **Unit:** `interest-calculation`
- **Core program:** `CBACT04C` (batch, JCL `INTCALC`)
- **Responsibility:** Monthly interest accrual: read category
  balances, look up rates from disclosure groups, compute interest,
  write interest transactions, and update account balances.
- **Ubiquitous language:**
  - Transaction category balance (`TRAN-CAT-BAL-RECORD`,
    `TRAN-CAT-BAL`) — the per-account/type/category balance ●
    [app/cpy/CVTRA01Y.cpy:4-9]
  - Disclosure group (`DIS-GROUP-RECORD`, `DIS-INT-RATE`) — the
    interest rate lookup table keyed by account-group/type/category ●
    [app/cpy/CVTRA02Y.cpy:4-9]
  - Account group (`ACCT-GROUP-ID`) — the grouping key for rate lookup
    ● [app/cbl/CBACT04C.cbl:210]
  - DEFAULT group — fallback when a specific group's rate is not
    found ● [app/cbl/CBACT04C.cbl:436-438]
  - Monthly interest (`WS-MONTHLY-INT`) — computed interest per
    category balance ● [app/cbl/CBACT04C.cbl:464-465]
  - Account break — the point where the account ID changes in the
    sequential TCATBALF read, triggering account update ●
    [app/cbl/CBACT04C.cbl:194-201]
  - Transaction ID suffix (`WS-TRANID-SUFFIX`) — 6-digit counter for
    generating unique interest transaction IDs ●
    [app/cbl/CBACT04C.cbl:173, 474]
  - DB2-format timestamp (`DB2-FORMAT-TS`) — timestamp format for
    transaction records ● [app/cbl/CBACT04C.cbl:150-165]
  - Fee computation (`1400-COMPUTE-FEES`) — stub, no implementation ●
    [app/cbl/CBACT04C.cbl:518-520]

- **Context relationships:**
  - **Conformist** to `account-management`: reads `ACCOUNT-RECORD`
    (copybook `CVACT01Y`) for `ACCT-GROUP-ID` and updates
    `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT`.
    The account record layout is owned by `account-management`;
    `interest-calculation` conforms to it. ●
    [app/cbl/CBACT04C.cbl:112, 210, 352-354].
  - **Conformist** to `card-management`: reads `CARD-XREF-RECORD`
    (copybook `CVACT03Y`) for the card number; the cross-reference
    layout is owned by `card-management`. ●
    [app/cbl/CBACT04C.cbl:102, 495].
  - **Shared kernel** with `transaction-posting`: both use
    `TRAN-RECORD` (copybook `CVTRA05Y`) and `TRAN-CAT-BAL-RECORD`
    (copybook `CVTRA01Y`). `CBTRN02C` writes TCATBALF; `CBACT04C`
    reads it. The copybooks form a shared data contract. ●
    [app/cpy/CVTRA05Y.cpy:4, app/cpy/CVTRA01Y.cpy:4,
    app/jcl/POSTTRAN.jcl:41-42, app/jcl/INTCALC.jcl:27-28].
  - **Published language** via `SYSTRAN(+1)`: the GDG output from
    `CBACT04C` is consumed by `COMBTRAN.jcl` (in `transaction-posting`)
    via SORT + REPRO. The transaction record format is the contract. ●
    [app/jcl/COMBTRAN.jcl:22-26, app/jcl/INTCALC.jcl:37-41].

#### 3. Transaction Posting context

- **Unit:** `transaction-posting`
- **Core programs:** `CBTRN02C` (batch, JCL `POSTTRAN`),
  `CBTRN01C` (batch, dead program), `COMBTRAN.jcl` (JCL utility)
- **Responsibility:** Daily transaction validation (card exists,
  account exists, credit limit, expiration), posting to account
  balance, category balance, and transaction master, and writing
  rejects.
- **Ubiquitous language:**
  - Daily transaction (`DALYTRAN-RECORD`, `DALYTRAN-ID`,
    `DALYTRAN-AMT`, `DALYTRAN-CARD-NUM`) — the raw input ●
    [app/cpy/CVTRA06Y.cpy:4-18]
  - Transaction master (`TRAN-RECORD`, `TRAN-ID`) — the posted
    transaction ● [app/cpy/CVTRA05Y.cpy:4-18]
  - Validation reason codes (`WS-VALIDATION-FAIL-REASON`) — 100
    (invalid card), 101 (account not found), 102 (overlimit), 103
    (expired), 109 (account REWRITE failed) ●
    [app/cbl/CBTRN02C.cbl:181, 385-417, 556]
  - Reject record (`REJECT-RECORD`, `REJECT-TRAN-DATA`,
    `VALIDATION-TRAILER`) — the rejected transaction with trailer ●
    [app/cbl/CBTRN02C.cbl:176-178]
  - Credit limit check (`ACCT-CREDIT-LIMIT`, `WS-TEMP-BAL`) —
    projected cycle net balance vs. credit limit ●
    [app/cbl/CBTRN02C.cbl:403-413]
  - Account expiration (`ACCT-EXPIRAION-DATE`) — sic, preserved
    verbatim ● [app/cpy/CVACT01Y.cpy:11]
  - Category balance update (`TRAN-CAT-BAL`, `ADD DALYTRAN-AMT`) ●
    [app/cbl/CBTRN02C.cbl:508, 527]
  - Posting (`2000-POST-TRANSACTION`) — the post step ●
    [app/cbl/CBTRN02C.cbl:424]
  - System transactions (`SYSTRAN`) — GDG output from
    `interest-calculation` combined with backup transactions ●
    [app/jcl/COMBTRAN.jcl:25-26]

- **Context relationships:**
  - **Conformist** to `account-management` and `card-management`:
    reads `ACCOUNT-RECORD` (`CVACT01Y`) and `CARD-XREF-RECORD`
    (`CVACT03Y`), conforms to their layouts. ●
    [app/cbl/CBTRN02C.cbl:40-44, 51-55].
  - **Shared kernel** with `interest-calculation` via
    `TRAN-CAT-BAL-RECORD` (`CVTRA01Y`): `CBTRN02C` writes, `CBACT04C`
    reads. ● [app/cpy/CVTRA01Y.cpy:4, app/jcl/POSTTRAN.jcl:41-42,
    app/jcl/INTCALC.jcl:27-28].
  - **Shared kernel** with `interest-calculation` via
    `TRAN-RECORD` (`CVTRA05Y`): `CBACT04C` writes interest
    transactions using this layout; `CBTRN02C` writes posted
    transactions using the same layout. ●
    [app/cpy/CVTRA05Y.cpy:4, app/cbl/CBACT04C.cbl:117,
    app/cbl/CBTRN02C.cbl:425-436].
  - **Published language** via `TRANSACT.VSAM.KSDS`: the transaction
    master is the published output, consumed by the
    `transaction-inquiry` unit (online screens) and the `reporting`
    unit. ● [app/csd/CARDDEMO.CSD:76-87].
  - **Anticorruption layer:** none. `CBTRN02C` directly reads the
    daily transaction flat file (`DALYTRAN.PS`) with no validation or
    transformation before the in-program validation — the raw external
    data enters the context directly. ●
    [app/cbl/CBTRN02C.cbl:29-32, 238].

## Shared kernel: CARDDEMO-COMMAREA

The `CARDDEMO-COMMAREA` (defined in `app/cpy/COCOM01Y.cpy:19-44`) is
the **shared kernel** for all CICS online programs. It carries:

- **Identity:** `CDEMO-USER-ID`, `CDEMO-USER-TYPE` (populated by
  `COSGN00C`) ● [app/cpy/COCOM01Y.cpy:25-28, app/cbl/COSGN00C.cbl:226-227]
- **Navigation:** `CDEMO-FROM-TRANID`, `CDEMO-FROM-PROGRAM`,
  `CDEMO-TO-TRANID`, `CDEMO-TO-PROGRAM`, `CDEMO-PGM-CONTEXT` ●
  [app/cpy/COCOM01Y.cpy:21-31]
- **Business state:** `CDEMO-CUST-ID`, `CDEMO-CUST-FNAME`,
  `CDEMO-CUST-MNAME`, `CDEMO-CUST-LNAME`, `CDEMO-ACCT-ID`,
  `CDEMO-ACCT-STATUS`, `CDEMO-CARD-NUM` (populated by downstream
  programs, not by `COSGN00C`) ● [app/cpy/COCOM01Y.cpy:32-41]
- **Screen state:** `CDEMO-LAST-MAP`, `CDEMO-LAST-MAPSET` ●
  [app/cpy/COCOM01Y.cpy:43-44]

This monolithic commarea creates tight coupling: every online program
depends on the full structure even if it only reads or writes a subset
of fields. Any change to the commarea layout requires recompiling all
dependent programs. ● [app/cpy/COCOM01Y.cpy:19-44].

## Shared kernel: VSAM data contract copybooks

Several copybooks serve as shared data contracts between batch
contexts:

| Copybook | Record | Shared between | Role |
|---|---|---|---|
| `CVACT01Y` | `ACCOUNT-RECORD` | account-management, interest-calculation, transaction-posting | Account master layout (300 bytes) |
| `CVACT03Y` | `CARD-XREF-RECORD` | card-management, interest-calculation, transaction-posting | Card cross-reference layout (50 bytes) |
| `CVTRA01Y` | `TRAN-CAT-BAL-RECORD` | interest-calculation, transaction-posting | Category balance layout (50 bytes) |
| `CVTRA05Y` | `TRAN-RECORD` | interest-calculation, transaction-posting, transaction-inquiry, reporting | Transaction master layout (350 bytes) |
| `CVTRA06Y` | `DALYTRAN-RECORD` | transaction-posting | Daily transaction layout (350 bytes) |
| `COCOM01Y` | `CARDDEMO-COMMAREA` | authentication-and-session, menu-navigation, user-administration, all online units | CICS commarea (session context) |

● [app/cpy/CVACT01Y.cpy:4, app/cpy/CVACT03Y.cpy:4,
app/cpy/CVTRA01Y.cpy:4, app/cpy/CVTRA05Y.cpy:4,
app/cpy/CVTRA06Y.cpy:4, app/cpy/COCOM01Y.cpy:19].

## Full context map (all 15 units)

| # | Bounded context | Unit name | Key programs | Relationship to in-scope |
|---|---|---|---|---|
| 1 | Authentication & Session | `authentication-and-session` | `COSGN00C` | **In scope** |
| 2 | User Administration | `user-administration` | `COADM01C`–`COUSR03C` | Shared kernel (commarea) — receives identity from #1 |
| 3 | Menu Navigation | `menu-navigation` | `COMEN01C` | Shared kernel (commarea) — receives identity from #1 |
| 4 | Card Management | `card-management` | `COCRDLIC`, `COCRDSLC`, `COCRDUPC` | Shared kernel (CVACT03Y, CARDXREF VSAM) — #5 and #6 read its data |
| 5 | Account Management | `account-management` | `CBACT01C`–`CBACT03C`, `COACTUPC`, `COACTVWC` | Shared kernel (CVACT01Y, ACCTDATA VSAM) — #5 and #6 read/write its data |
| 6 | Interest Calculation | `interest-calculation` | `CBACT04C` | **In scope** |
| 7 | Transaction Posting | `transaction-posting` | `CBTRN01C`, `CBTRN02C` | **In scope** |
| 8 | Transaction Inquiry | `transaction-inquiry` | `COTRN00C`–`COTRN02C` | Published language (TRANSACT VSAM) — reads #7's output |
| 9 | Bill Payment | `bill-payment` | `COBIL00C` | Shared kernel (commarea, ACCTDATA VSAM) |
| 10 | Customer Data Management | `customer-data-management` | `CBCUS01C`, `CBEXPORT`, `CBIMPORT` | Shared kernel (CVACT01Y via CVCUS01Y) |
| 11 | Transaction Type Reference | `transaction-type-reference` | `COTRTLIC`, `COTRTUPC`, `COBTUPDT` | Published language (DB2 tables) — reference data for #7 |
| 12 | Authorization Processing | `authorization-processing` | `CBPAUP0C`, `COPAUA0C`, etc. | Separate (IMS/DB2/MQ) — no direct relationship to in-scope |
| 13 | Statements | `statements` | `CBSTM03A`, `CBSTM03B` | Published language (TRANSACT VSAM, ACCOUNT VSAM) |
| 14 | Reporting | `reporting` | `CBTRN03C`, `CORPT00C` | Published language (TRANSACT VSAM, TCATBALF VSAM) |
| 15 | Batch Orchestration | `batch-orchestration` | CSD, CA7, Control-M | Infrastructure — schedules #6, #7 and all batch jobs |

◐ [retrospec/ledger/units.json:3-349] (unit definitions).

## Context relationship diagram

```mermaid
flowchart LR
    subgraph "CICS Online (shared kernel: CARDDEMO-COMMAREA)"
        AUTH["Authentication & Session\n(COSGN00C)"]
        MENU["Menu Navigation\n(COMEN01C)"]
        USRADM["User Administration\n(COADM01C..COUSR03C)"]
        CARD["Card Management\n(CO*CRD*C)"]
        ACCT["Account Management\n(CO*ACT*C, CBACT01-03C)"]
        TRNQ["Transaction Inquiry\n(COTRN0*C)"]
        BILL["Bill Payment\n(COBIL00C)"]
    end

    subgraph "Batch (shared kernel: VSAM copybooks)"
        INTCALC["Interest Calculation\n(CBACT04C)"]
        TRNPOST["Transaction Posting\n(CBTRN02C)"]
        CUST["Customer Data Mgmt\n(CBCUS01C, CBEXPORT)"]
        STMT["Statements\n(CBSTM03A/B)"]
        RPT["Reporting\n(CBTRN03C, CORPT00C)"]
        BATCH["Batch Orchestration\n(CSD, CA7, ControlM)"]
    end

    subgraph "External systems"
        DB2["Transaction Type Ref\n(DB2)"]
        IMS["Authorization Processing\n(IMS/DB2/MQ)"]
    end

    AUTH -->|"XCTL + commarea"| MENU
    AUTH -->|"XCTL + commarea"| USRADM
    MENU -->|"XCTL + commarea"| CARD
    MENU -->|"XCTL + commarea"| ACCT
    MENU -->|"XCTL + commarea"| TRNQ
    MENU -->|"XCTL + commarea"| BILL

    BATCH -->|"JCL submits"| INTCALC
    BATCH -->|"JCL submits"| TRNPOST
    BATCH -->|"JCL submits"| CUST
    BATCH -->|"JCL submits"| STMT
    BATCH -->|"JCL submits"| RPT

    TRNPOST -->|"writes TCATBALF"| INTCALC
    TRNPOST -->|"writes ACCTDATA"| INTCALC
    INTCALC -->|"writes SYSTRAN GDG"| TRNPOST
    TRNPOST -->|"writes TRANSACT VSAM"| TRNQ
    TRNPOST -->|"writes TRANSACT VSAM"| RPT
    INTCALC -->|"reads ACCTDATA"| ACCT
    TRNPOST -->|"reads ACCTDATA"| ACCT
    INTCALC -->|"reads CARDXREF"| CARD
    TRNPOST -->|"reads CARDXREF"| CARD
```

● [app/cbl/COSGN00C.cbl:230-239] (AUTH → MENU/USRADM), ●
[app/jcl/INTCALC.jcl:27-36, app/jcl/POSTTRAN.jcl:28-42] (INTCALC and
POSTTRAN share VSAM files), ● [app/jcl/COMBTRAN.jcl:22-49]
(SYSTRAN → COMBTRAN → TRANSACT VSAM).
