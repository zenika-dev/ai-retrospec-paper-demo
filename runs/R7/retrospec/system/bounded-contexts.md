# Bounded Contexts — CardDemo

## Context map

The 15 domain units map to 6 bounded contexts. The shared kernel is the
`CARDDEMO-COMMAREA` communication area and the VSAM file schemas that cross
context boundaries.

```
┌─────────────────────────────────────────────────────────────┐
│                    Identity & Access Context                  │
│  authentication-and-session, user-administration             │
│  Shared kernel: CARDDEMO-COMMAREA (CDEMO-USER-ID,             │
│  CDEMO-USER-TYPE), SEC-USER-DATA                              │
├─────────────────────────────────────────────────────────────┤
│                    Card & Account Context                     │
│  card-management, account-management, customer-data-mgmt     │
│  Shared: CARD-XREF-RECORD, ACCOUNT-RECORD, CARD-RECORD,       │
│  CUSTOMER-RECORD                                               │
├─────────────────────────────────────────────────────────────┤
│                  Transaction Processing Context               │
│  transaction-posting, transaction-inquiry, bill-payment,     │
│  interest-calculation                                         │
│  Shared: TRAN-RECORD, TRAN-CAT-BAL-RECORD, DALYTRAN-RECORD    │
├─────────────────────────────────────────────────────────────┤
│                   Reference Data Context                      │
│  transaction-type-reference                                   │
│  DB2 tables: TRTYP, TRCAT                                     │
├─────────────────────────────────────────────────────────────┤
│                  Authorization Context                        │
│  authorization-processing                                      │
│  IMS DB: DBPAUTP0, DB2: AUTHFRDS, MQ queues                   │
├─────────────────────────────────────────────────────────────┤
│                   Output & Operations Context                 │
│  statements, reporting, batch-orchestration, menu-navigation  │
│  Shared: CSD definitions, scheduler definitions               │
└─────────────────────────────────────────────────────────────┘
```

## Context 1: Identity & Access

**Units:** `authentication-and-session`, `user-administration`

**Purpose:** Manage user credentials, roles, and the CICS session identity.
The sign-on program authenticates against the `USRSEC` VSAM file and
populates `CARDDEMO-COMMAREA` with the authenticated user-id and role. User
administration programs provide CRUD over the same `USRSEC` file.

**Ubiquitous language (from source):**
- `SEC-USR-ID` — the user identifier (VSAM key) ●
  [app/cpy/CSUSR01Y.cpy:18]
- `SEC-USR-PWD` — the password (clear text) ● [app/cpy/CSUSR01Y.cpy:21]
- `SEC-USR-TYPE` — the role: `'A'` = admin, `'U'` = user ●
  [app/cpy/CSUSR01Y.cpy:22]
- `CDEMO-USER-ID` — the authenticated user-id in the commarea ●
  [app/cpy/COCOM01Y.cpy:25]
- `CDEMO-USER-TYPE` — the role in the commarea ●
  [app/cpy/COCOM01Y.cpy:26]
- `CDEMO-PGM-CONTEXT` — enter (0) vs re-enter (1) ●
  [app/cpy/COCOM01Y.cpy:29]
- `ERR-FLG-ON` / `ERR-FLG-OFF` — error flag 88-levels ●
  [app/cbl/COSGN00C.cbl:40-42]

**Shared kernel:** `CARDDEMO-COMMAREA` (defined in `COCOM01Y.cpy`) is the
shared kernel. Every CICS program in every context receives it via `CICS
XCTL COMMAREA` or `CICS RETURN COMMAREA`. The `CDEMO-GENERAL-INFO` subgroup
(identity fields) is set by the sign-on program and read by all downstream
programs. ● [app/cpy/COCOM01Y.cpy:19-44] [app/cbl/COSGN00C.cbl:224-228]

**Relationships:**
- **Customer-Supplier** to all other contexts: Identity & Access supplies
  the authenticated `CARDDEMO-COMMAREA` that every other context consumes.
  The commarea is the contract. ● [app/cbl/COSGN00C.cbl:230-240]

## Context 2: Card & Account

**Units:** `card-management`, `account-management`, `customer-data-management`

**Purpose:** Manage the card master, account master, customer master, and
the card-account-customer cross-reference. Online CICS programs provide
inquiry and update; batch programs provide read-only file readers and
export/import utilities.

**Ubiquitous language (from source):**
- `ACCT-ID` — account identifier (9(11)) ● [app/cpy/CVACT01Y.cpy:5]
- `ACCT-CURR-BAL` — current account balance ● [app/cpy/CVACT01Y.cpy:7]
- `ACCT-CREDIT-LIMIT` — credit limit for overlimit check ●
  [app/cpy/CVACT01Y.cpy:8]
- `ACCT-EXPIRAION-DATE` — account expiration date (typo preserved) ●
  [app/cpy/CVACT01Y.cpy:11]
- `ACCT-CURR-CYC-CREDIT` / `ACCT-CURR-CYC-DEBIT` — current cycle
  credit/debit totals ● [app/cpy/CVACT01Y.cpy:13-14]
- `ACCT-GROUP-ID` — account group for rate lookup ●
  [app/cpy/CVACT01Y.cpy:16]
- `XREF-CARD-NUM` — card number (cross-reference primary key) ●
  [app/cpy/CVACT03Y.cpy:5]
- `XREF-ACCT-ID` — account id in the cross-reference (alternate key) ●
  [app/cpy/CVACT03Y.cpy:7]

**Shared data:**
- `CARD-XREF-RECORD` is shared between Card & Account and Transaction
  Processing (both read it to resolve card → account). ●
  [app/cpy/CVACT03Y.cpy:4-8]
- `ACCOUNT-RECORD` is shared between Card & Account and Transaction
  Processing (interest calc updates `ACCT-CURR-BAL`; posting updates
  `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT/DEBIT`). ●
  [app/cpy/CVACT01Y.cpy:4-17] [app/cbl/CBACT04C.cbl:352-354]
  [app/cbl/CBTRN02C.cbl:547-552]

**Relationships:**
- **Shared** with Transaction Processing via `ACCOUNT-RECORD` and
  `CARD-XREF-RECORD` schemas — both contexts read/write the same VSAM files.
  There is no ACL; the schemas are copybooks shared by COPY.
- **Conformist** to Identity & Access: the card/account programs receive
  `CARDDEMO-COMMAREA` and do not modify the identity fields.

## Context 3: Transaction Processing

**Units:** `transaction-posting`, `transaction-inquiry`, `bill-payment`,
`interest-calculation`

**Purpose:** Validate, post, and inquire on transactions. Daily batch
posting reads a sequential feed, validates against card xref and account
master, posts valid transactions to the transaction master and per-category
balance ledger, and writes rejects. Monthly interest calculation reads
per-category balances, looks up disclosure-group rates, computes interest,
and updates the account master.

**Ubiquitous language (from source):**
- `DALYTRAN-RECORD` — daily transaction feed input record ●
  [app/cpy/CVTRA06Y.cpy:4]
- `TRAN-RECORD` — posted transaction master record ●
  [app/cpy/CVTRA05Y.cpy:4]
- `TRAN-CAT-BAL-RECORD` — per-category balance ledger ●
  [app/cpy/CVTRA01Y.cpy:4]
- `DIS-GROUP-RECORD` — disclosure-group rate table ●
  [app/cpy/CVTRA02Y.cpy:4]
- `WS-VALIDATION-FAIL-REASON` — validation reason code (0=pass, 100=bad
  card, 101=no account, 102=overlimit, 103=expired) ●
  [app/cbl/CBTRN02C.cbl:181]
- `OVERLIMIT TRANSACTION` — validation failure description ●
  [app/cbl/CBTRN02C.cbl:411]
- `TRANSACTION RECEIVED AFTER ACCT EXPIRATION` — validation failure
  description ● [app/cbl/CBTRN02C.cbl:418]
- `WS-MONTHLY-INT` — computed monthly interest ●
  [app/cbl/CBACT04C.cbl:168]
- `WS-TOTAL-INT` — accumulated interest per account ●
  [app/cbl/CBACT04C.cbl:171]
- `PARM-DATE` — batch date parameter (`YYYYMMDD00`) ●
  [app/cbl/CBACT04C.cbl:178]

**Shared data:**
- `TRAN-RECORD` and `TRAN-CAT-BAL-RECORD` are written by transaction posting
  and read by interest calculation. ● [app/cbl/CBTRN02C.cbl:564]
  [app/cbl/CBACT04C.cbl:97]
- `ACCOUNT-RECORD` is read and rewritten by both posting and interest calc.
  ● [app/cbl/CBTRN02C.cbl:554] [app/cbl/CBACT04C.cbl:352]

**Relationships:**
- **Conformist** to Card & Account: Transaction Processing reads
  `ACCOUNT-RECORD` and `CARD-XREF-RECORD` using the schemas defined in Card
  & Account copybooks. No transformation, no ACL.
- **Customer-Supplier** to Card & Account: posting and interest calc update
  account balances, acting as suppliers of balance changes.
- **Conformist** to Reference Data: the validation reason codes and
  transaction type/category codes align with the DB2 reference tables.

## Context 4: Reference Data

**Units:** `transaction-type-reference`

**Purpose:** Maintain transaction type and category reference data in DB2.
Online CICS programs provide inquiry and update of the reference tables.

**Ubiquitous language (from source):**
- `DCLTRTYP` — DB2 DCL for transaction type ●
  [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:1]
- `DCLTRCAT` — DB2 DCL for transaction category ●
  [app/app-transaction-type-db2/dcl/DCLTRCAT.dcl:1]
- `MNTTRDB2` — maintenance JCL for DB2 refresh ●
  [app/app-transaction-type-db2/jcl/MNTTRDB2.jcl:1]

**Relationships:**
- **Shared** with Transaction Processing: the type/category codes in
  `DALYTRAN-RECORD` and `TRAN-RECORD` must match the values in the DB2
  reference tables. There is no runtime enforcement — consistency is by
  convention.

## Context 5: Authorization

**Units:** `authorization-processing`

**Purpose:** Process credit card authorization requests from MQ, store
authorization details in IMS DB, track fraud in DB2, and provide online
enquiry and management screens. This is an extension module with its own
CSD (`CRDDEMO2.csd`).

**Ubiquitous language (from source):**
- `AUTHFRDS` — DB2 fraud analytics table ●
  [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1]
- `DBPAUTP0` — IMS HIDAM primary database ●
  [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1]
- `PSBPAUTB` / `PSBPAUTL` — IMS PSBs for BMP and load ●
  [app/app-authorization-ims-db2-mq/ims/PSBPAUTB.psb:1]
- `CBPAUP0C` — batch purge program ●
  [app/app-authorization-ims-db2-mq/cbl/CBPAUP0C.cbl:1]
- `COPAUS0C` — authorization summary enquiry ●
  [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:1]

**Relationships:**
- **Conformist** to Identity & Access: receives `CARDDEMO-COMMAREA` via
  CICS XCTL.
- **Customer-Supplier** with Card & Account: reads `CARD-XREF-RECORD` and
  `ACCOUNT-RECORD` via VSAM to resolve card/account for authorization
  processing. ● [app/app-authorization-ims-db2-mq/README.md:57]
- **ACL** (implicit): the authorization extension has its own CSD
  (`CRDDEMO2.csd`) separate from the main `CARDDEMO.CSD`, providing a
  deployment-level boundary. ●
  [app/app-authorization-ims-db2-mq/csd/CRDDEMO2.csd:1]

## Context 6: Output & Operations

**Units:** `statements`, `reporting`, `batch-orchestration`, `menu-navigation`

**Purpose:** Generate customer statements (text and HTML), produce
transaction reports, orchestrate batch job scheduling, and provide the
main menu navigation hub.

**Ubiquitous language (from source):**
- `CREASTMT` — create statement JCL ● [app/jcl/CREASTMT.JCL:1]
- `TRANREPT` — transaction report procedure ● [app/proc/TRANREPT.prc:1]
- `CardDemo.controlm` / `CardDemo.ca7` — scheduler definitions ●
  [app/scheduler/CardDemo.controlm:1] [app/scheduler/CardDemo.ca7:1]
- `CARDDEMO.CSD` — CICS system definition ● [app/csd/CARDDEMO.CSD:1]
- `INTRDRJ1` — internal reader JCL for CICS job submission ●
  [app/jcl/INTRDRJ1.JCL:1]

**Relationships:**
- **Conformist** to Identity & Access: menu navigation receives
  `CARDDEMO-COMMAREA` and dispatches to downstream programs.
- **Customer-Supplier** with all batch contexts: batch-orchestration
  submits jobs for transaction posting, interest calculation, statements,
  and reporting.
- **Shared** with all contexts via `CARDDEMO.CSD` — the CSD defines all
  files, programs, transactions, and mapsets that every context depends on.
  ● [app/csd/CARDDEMO.CSD:1-505]

## Shared kernel summary

The shared kernel across all contexts consists of:

1. **`CARDDEMO-COMMAREA`** (`COCOM01Y.cpy`) — the session identity contract.
   Set by `authentication-and-session`, consumed by all. ●
   [app/cpy/COCOM01Y.cpy:19-44]

2. **VSAM file schemas** (copybooks) — `ACCOUNT-RECORD` (`CVACT01Y`),
   `CARD-XREF-RECORD` (`CVACT03Y`), `TRAN-RECORD` (`CVTRA05Y`),
   `TRAN-CAT-BAL-RECORD` (`CVTRA01Y`), `DIS-GROUP-RECORD` (`CVTRA02Y`),
   `DALYTRAN-RECORD` (`CVTRA06Y`). These are shared by COPY, with no
   anti-corruption layer. ● [app/cpy/CVACT01Y.cpy:4-17]
   [app/cpy/CVTRA05Y.cpy:4-18]

3. **CICS Resource Definitions** (`CARDDEMO.CSD`) — the file, program, and
   transaction bindings that all contexts depend on. ●
   [app/csd/CARDDEMO.CSD:1-505]

The absence of ACLs between contexts sharing VSAM files means schema
changes in one context directly affect all others — a classic conformist
pattern with no protective layer.
