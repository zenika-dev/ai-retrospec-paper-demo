# Bounded contexts (interpret, Lens 3)

A DDD reading of the 15 units in `retrospec/ledger/units.json`. The corpus is a
single deployable CICS-online + z/OS-batch system, so the contexts are **logical**:
they are cut on data paths — which programs own which persisted stores, and which
programs read them back (`.specify/extensions/retrospec/references/decomposition.md`
"Data paths") — not on deployable boundaries. Every membership claim below is
anchored in code (`file:line`); glyphs per
`.specify/extensions/retrospec/references/confidence.md`.

## 1. Contexts and their units (15/15 mapped)

| Context | Units (from `units.json`) | Owned persisted data | Evidence |
|---|---|---|---|
| **Identity & Session** | `authentication-and-session`, `user-administration` | `SEC-USER-DATA` records in `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` (`KEYS(8,0)`, `RECORDSIZE(80,80)`); the session contract `CARDDEMO-COMMAREA` | sign-on reads USRSEC [app/cbl/COSGN00C.cbl:211-219]; cluster provisioning [app/jcl/DUSRSECJ.jcl:62-73]; layout [app/cpy/CSUSR01Y.cpy:17-23]; admin/user programs carry the same record [app/cbl/COUSR01C.cbl:53] ● |
| **Portal & Navigation** (supporting) | `menu-navigation` | no persisted master — dispatch maps in BMS maps (`COMEN01`) and menu data (`COMEN02Y`); session carried forward | menu program copies the commarea and the session record [app/cbl/COMEN01C.cbl:50] [app/cbl/COMEN01C.cbl:58] ● |
| **Card & Account Portfolio** | `card-management`, `account-management` | `CARD-RECORD` in CARDDATA (`KEYS(16 0)`, 150 bytes) + its AIX on account id; `CARD-XREF-RECORD` in CARDXREF (`KEYS(16 0)`, 50 bytes) + AIX on account id; `ACCOUNT-RECORD` in ACCTDATA (`KEYS(11 0)`, 300 bytes) | cluster definitions [app/jcl/CARDFILE.jcl:50-63] [app/jcl/XREFFILE.jcl:39-52] [app/jcl/ACCTFILE.jcl:36-45]; online update programs copy the layouts [app/cbl/COCRDUPC.cbl:353] [app/cbl/COACTUPC.cbl:640]; batch readers [app/cbl/CBACT01C.cbl:89] ● |
| **Customer & Data Exchange** | `customer-data-management` | `CUSTOMER-RECORD` in CUSTDATA (`KEYS(9 0)`, 500 bytes); the 500-byte multi-type export envelope `EXPORT-RECORD` | cluster [app/jcl/CUSTFILE.jcl:46-59]; customer batch access [app/cbl/CBCUS01C.cbl:45]; export envelope consumed by export/import [app/cbl/CBEXPORT.cbl:75-96] [app/cbl/CBIMPORT.cbl:84-113] ● |
| **Transaction Processing** | `transaction-posting`, `transaction-inquiry`, `bill-payment` | `TRAN-RECORD` master in TRANSACT (`KEYS(16 0)`, 350 bytes) + AIX on processed timestamp; staging `DALYTRAN-RECORD` (350); rejects GDG `DALYREJS` (430-byte records); writes into `TRAN-CAT-BAL` and the account master | posting engine [app/cbl/CBTRN02C.cbl:23] and its post/reject branch [app/cbl/CBTRN02C.cbl:211-216]; master definition [app/jcl/TRANFILE.jcl:49-62]; online add/view copies the transaction layout [app/cbl/COTRN01C.cbl:69]; bill pay copies account, xref and transaction layouts [app/cbl/COBIL00C.cbl:80-82] ● |
| **Interest & Pricing** | `interest-calculation` | rate matrix `DIS-GROUP-RECORD` in DISCGRP (`KEYS(16 0)`, 50 bytes); reads/rewrites `TRAN-CAT-BAL` and the account master; emits interest transactions to the `SYSTRAN` GDG | program [app/cbl/CBACT04C.cbl:23]; rate lookup with `DEFAULT` fallback [app/cbl/CBACT04C.cbl:415-439]; SYSTRAN output [app/jcl/INTCALC.jcl:37-41] ● |
| **Reference Data** | `transaction-type-reference` | `TRAN-TYPE-RECORD` in TRANTYPE (`KEYS(2 0)`, 60 bytes); `TRAN-CAT-RECORD` in TRANCATG (`KEYS(6 0)`, 60 bytes); DB2 mirror `CARDDEMO.TRANSACTION_TYPE` / `CARDDEMO.TRANSACTION_TYPE_CATEGORY` | VSAM clusters [app/jcl/TRANTYPE.jcl:36-45] [app/jcl/TRANCATG.jcl:36-45]; layouts [app/cpy/CVTRA03Y.cpy:4-8] [app/cpy/CVTRA04Y.cpy:4-9]; DB2 declarations [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:28-31] [app/app-transaction-type-db2/dcl/DCLTRCAT.dcl:28-32] ● |
| **Authorization** | `authorization-processing` | DB2 `CARDDEMO.AUTHFRDS` (PK `CARD_NUM, AUTH_TS`); IMS `DBPAUTP0` hierarchy (`PAUTSUM0` root / `PAUTDTL1` child); MQ traffic | DDL [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28]; DBD [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:18-37]; MQ structures [app/app-authorization-ims-db2-mq/cbl/COPAUA0C.cbl:149-170] ● |
| **Statement & Reporting Output** | `statements`, `reporting` | derived outputs only: statement records `TRNX-RECORD` (`STMT-FILE`), text/HTML statements, transaction reports (`CVTRA07Y` layouts) | statement program reads `STMT-FILE`/`HTML-FILE` and copies the projection layout [app/cbl/CBSTM03A.CBL:39-40] [app/cbl/CBSTM03A.CBL:51]; report program reads the transaction master, xref and both reference files [app/cbl/CBTRN03C.cbl:29-48] ● |
| **Platform Orchestration** (supporting) | `batch-orchestration` | job schedules and CICS resource definitions — no business master | scheduler decks shipped at [app/scheduler/CardDemo.ca7:1] [app/scheduler/CardDemo.controlm:1] ◐ (contents not read by this lens) |

## 2. Context map

```mermaid
flowchart LR
    subgraph SharedKernel["Shared kernel: record layouts (CVACT01Y, CVACT02Y, CVACT03Y, CVCUS01Y, CVTRA05Y, CVTRA01Y)"]
        direction TB
        SK["common copybooks"]
    end
    subgraph SessionKernel["Shared kernel: session contract (COCOM01Y, CSUSR01Y, COTTL01Y, CSDAT01Y, CSMSG01Y)"]
        direction TB
        SESS["CARDDEMO-COMMAREA + screen commons"]
    end
    IDENTITY["Identity & Session"]
    PORTAL["Portal & Navigation"]
    PORTFOLIO["Card & Account Portfolio"]
    CUST["Customer & Data Exchange"]
    TRANS["Transaction Processing"]
    INTEREST["Interest & Pricing"]
    REF["Reference Data"]
    AUTH["Authorization"]
    OUT["Statement & Reporting Output"]
    ORCH["Platform Orchestration"]

    IDENTITY -->|"shared session kernel"| SESS
    PORTAL -->|"carries commarea"| SESS
    PORTFOLIO -->|"conformist to shared record kernel"| SK
    TRANS -->|"conformist + writes balances"| SK
    INTEREST -->|"conformist + SYSTRAN hand-off"| SK
    CUST -->|"export ACL to CVEXPORT envelope"| SK
    OUT -->|"read-only conformist"| SK
    TRANS -->|"customer of rate matrix / supplier of category balances"| INTEREST
    REF -->|"published type-category vocabulary"| TRANS
    REF -->|"published vocabulary"| OUT
    AUTH -->|"value-copy conformist (card, account, customer ids)"| PORTFOLIO
    ORCH -.->|"schedules batch contexts"| TRANS
    ORCH -.->|"schedules"| INTEREST
```

## 3. Shared kernel (named copybooks)

**Data-model kernel — the record layouts every context conforms to.** This is the
kernel that makes cross-context integration possible at all: a single copybook
defines each persisted record, and every context includes it verbatim rather than
redefining it:

| Copybook | Record (verbatim) | Included by (across contexts) |
|---|---|---|
| `CVACT01Y` | `ACCOUNT-RECORD` | interest [app/cbl/CBACT04C.cbl:112], posting [app/cbl/CBTRN02C.cbl:121], account batch [app/cbl/CBACT01C.cbl:89], online account update [app/cbl/COACTUPC.cbl:640], bill pay [app/cbl/COBIL00C.cbl:80], online transaction view [app/cbl/COTRN02C.cbl:89], export [app/cbl/CBEXPORT.cbl:78], statements [app/cbl/CBSTM03A.CBL:57], authorization screens [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:144] ● |
| `CVACT02Y` | `CARD-RECORD` | card batch [app/cbl/CBACT02C.cbl:45], online card update [app/cbl/COCRDUPC.cbl:353], export [app/cbl/CBEXPORT.cbl:87], authorization screens [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:147] ● |
| `CVACT03Y` | `CARD-XREF-RECORD` | card batch [app/cbl/CBACT03C.cbl:45], interest [app/cbl/CBACT04C.cbl:102], posting [app/cbl/CBTRN02C.cbl:112], bill pay [app/cbl/COBIL00C.cbl:81], reporting [app/cbl/CBTRN03C.cbl:98], statements [app/cbl/CBSTM03A.CBL:53], export [app/cbl/CBEXPORT.cbl:81] ● |
| `CVCUS01Y` | `CUSTOMER-RECORD` | customer batch [app/cbl/CBCUS01C.cbl:45], posting verification [app/cbl/CBTRN01C.cbl:104], online card screens [app/cbl/COCRDUPC.cbl:359], export [app/cbl/CBEXPORT.cbl:75], authorization screens [app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:153] ● |
| `CVTRA05Y` | `TRAN-RECORD` | posting [app/cbl/CBTRN02C.cbl:107], interest writes [app/cbl/CBACT04C.cbl:117], reporting [app/cbl/CBTRN03C.cbl:93], online transaction screens [app/cbl/COTRN01C.cbl:69], bill pay [app/cbl/COBIL00C.cbl:82], export [app/cbl/CBEXPORT.cbl:84] ● |
| `CVTRA01Y` | `TRAN-CAT-BAL-RECORD` | posting (writes rows) [app/cbl/CBTRN02C.cbl:126], interest (reads/accrues) [app/cbl/CBACT04C.cbl:97] ● |

**Session kernel — the CICS contract every online context shares.** The 160-byte
`CARDDEMO-COMMAREA` [app/cpy/COCOM01Y.cpy:19] is the session token handed from
sign-on to every menu and screen program: it is included by the sign-on program
[app/cbl/COSGN00C.cbl:48], the admin menu [app/cbl/COADM01C.cbl:50], the user menu
[app/cbl/COMEN01C.cbl:50], the user-administration screens [app/cbl/COUSR01C.cbl:46],
the transaction screens [app/cbl/COTRN01C.cbl:52], bill payment [app/cbl/COBIL00C.cbl:63],
the card screens [app/cbl/COCRDUPC.cbl:272], the account screens [app/cbl/COACTUPC.cbl:650],
the report screen [app/cbl/CORPT00C.cbl:138] and the authorization screens
[app/app-authorization-ims-db2-mq/cbl/COPAUS0C.cbl:116] ●. Alongside it travel the
security-user record [app/cpy/CSUSR01Y.cpy:17] (copied by sign-on [app/cbl/COSGN00C.cbl:55],
menus [app/cbl/COMEN01C.cbl:58], user-admin screens [app/cbl/COUSR01C.cbl:53],
card screens [app/cbl/COCRDUPC.cbl:346], account screens [app/cbl/COACTUPC.cbl:635]),
the title literals [app/cpy/COTTL01Y.cpy:17-22], the date/time staging
[app/cpy/CSDAT01Y.cpy:17] and the common messages [app/cpy/CSMSG01Y.cpy:17-21]. ●

The two kernels differ in kind: the record kernel is a **shared vocabulary of
persisted shapes** (each context reads/writes the same bytes), while the session
kernel is a **shared mutable contract** — downstream programs trust
`CDEMO-USER-TYPE` copied from `SEC-USR-TYPE` at sign-on [app/cbl/COSGN00C.cbl:224-228]
with no re-validation in the excavated sources ◐ (open question in the
authentication unit's questions).

## 4. Context relationship patterns (DDD)

- **Customer/Supplier — posting → interest, over shared files.** Transaction
  Processing supplies the per-(account, type, category) balance rows: the posting
  engine creates/updates `TRAN-CAT-BAL` [app/cbl/CBTRN02C.cbl:467-493]
  [app/cbl/CBTRN02C.cbl:503-542]; Interest & Pricing consumes them sequentially
  [app/cbl/CBACT04C.cbl:28-32] and, on its side, supplies system transactions back
  into the master via the `SYSTRAN` GDG written as `(+1)` [app/jcl/INTCALC.jcl:37-41]
  and merged by `COMBTRAN` from `AWS.M2.CARDDEMO.SYSTRAN(0)` [app/jcl/COMBTRAN.jcl:25-26].
  The contract between them is the file layout, not an API. ●
- **Conformist — every consumer of the 350-byte transaction record.** No context
  translates `TRAN-RECORD`; all conform exactly, including Interest writing rows
  with fixed codes `TRAN-TYPE-CD '01'` / `TRAN-CAT-CD '05'` / `TRAN-SOURCE 'System'`
  [app/cbl/CBACT04C.cbl:482-484]. Conformance is so tight that the transaction
  master's data-area field is misleadingly named `FD-ACCT-DATA` X(334) in the FD
  of two programs [app/cbl/CBTRN02C.cbl:72-74] [app/cbl/CBACT04C.cbl:89-92]. ●
- **Anticorruption layer — the export/import envelope.** `CBEXPORT`/`CBIMPORT`
  translate the masters into a single 500-byte multi-record-type envelope
  (`EXPORT-REC-TYPE` discriminator + `REDEFINES` payloads, `COMP`/`COMP-3` storage
  optimization) explicitly for "branch migration" [app/cpy/CVEXPORT.cpy:1-19]
  [app/cpy/CVEXPORT.cpy:24-100] [app/cbl/CBEXPORT.cbl:75-96]. It is the one place
  the corpus re-encodes its model instead of sharing it. ●
- **Published language — the type/category vocabulary, published twice.** The
  transaction type and category vocabulary exists as VSAM reference masters
  (`TRAN-TYPE-RECORD` [app/cpy/CVTRA03Y.cpy:4-8], `TRAN-CAT-RECORD`
  [app/cpy/CVTRA04Y.cpy:4-9]) and as DB2 tables (`CARDDEMO.TRANSACTION_TYPE`,
  `CARDDEMO.TRANSACTION_TYPE_CATEGORY` [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:28-31]
  [app/app-transaction-type-db2/dcl/DCLTRCAT.dcl:28-32]); the reporting context
  consumes the VSAM form [app/cbl/CBTRN03C.cbl:39-48] while maintenance screens
  live with the DB2 form. ●
- **Separate ways with a value-copy — Authorization.** The authorization context
  re-models the portfolio's identifiers in its own stores with no reference to the
  VSAM masters: `CARD_NUM CHAR(16)`, `ACCT_ID DECIMAL(11)`, `CUST_ID DECIMAL(9)`
  [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:2-27] and a packed 6-byte IMS
  root key `ACCNTID` [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:30] versus
  the zoned `ACCT-ID PIC 9(11)` [app/cpy/CVACT01Y.cpy:5]. Same logical domain,
  different physical encodings, and drift is already visible: merchant identity is
  `TRAN-MERCHANT-ID PIC 9(09)` in transactions [app/cpy/CVTRA05Y.cpy:11] but
  `MERCHANT_ID CHAR(15)` in authorizations [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:17]. ◐
- **Shared kernel risk.** The kernels are copybooks, not governed contracts:
  `CUSTOMER-RECORD` already exists in two copies with a field-name drift
  (`CUST-DOB-YYYY-MM-DD` [app/cpy/CVCUS01Y.cpy:19] vs `CUST-DOB-YYYYMMDD`
  [app/cpy/CUSTREC.cpy:19]), so "one layout" is only a convention. ● (drift);
  ◐ (risk)

## 5. UBIQUITOUS LANGUAGE (terms actually found in the code)

Verbatim identifiers; casing and typos preserved (`EXPIRAION`, `CATAGORY`,
`TRANSACATION`, `DALYTRANsaction` are part of the language, not errors in this
document).

| Term | In the code (verbatim) | Anchor |
|---|---|---|
| Account | `ACCOUNT-RECORD`, `ACCT-ID PIC 9(11)`; `FD-ACCT-ID` in batch FDs | [app/cpy/CVACT01Y.cpy:4-5] [app/cbl/CBTRN02C.cbl:87-89] ● |
| Account group / disclosure group | `ACCT-GROUP-ID`, `DIS-ACCT-GROUP-ID`, seeded ids `A000000000`, `DEFAULT`, `ZEROAPR` | [app/cpy/CVACT01Y.cpy:16] [app/cpy/CVTRA02Y.cpy:6] [app/data/ASCII/discgrp.txt:18] [app/data/ASCII/discgrp.txt:35] ● |
| Card | `CARD-RECORD`, `CARD-NUM PIC X(16)`, `CARD-EMBOSSED-NAME` | [app/cpy/CVACT02Y.cpy:4-8] ● |
| Card cross-reference | `CARD-XREF-RECORD`, `XREF-CARD-NUM`, `XREF-ACCT-ID`, `XREF-CUST-ID` | [app/cpy/CVACT03Y.cpy:4-7] ● |
| Customer | `CUSTOMER-RECORD`, `CUST-ID PIC 9(09)`, `CUST-SSN`, `CUST-FICO-CREDIT-SCORE`, `CUST-PRI-CARD-HOLDER-IND` | [app/cpy/CVCUS01Y.cpy:4-5] [app/cpy/CVCUS01Y.cpy:17-22] ● |
| Transaction | `TRAN-RECORD`, `TRAN-ID PIC X(16)`, `TRAN-AMT`, `TRAN-ORIG-TS`/`TRAN-PROC-TS` | [app/cpy/CVTRA05Y.cpy:4-17] ● |
| Daily transaction | `DALYTRAN-RECORD` ("Data-structure for DALYTRANsaction record"), `AWS.M2.CARDDEMO.DALYTRAN.PS` | [app/cpy/CVTRA06Y.cpy:2-4] [app/jcl/POSTTRAN.jcl:30-31] ● |
| Transaction type / category | `TRAN-TYPE-RECORD`, `TRAN-CAT-RECORD`, codes carried as `TRAN-TYPE-CD` X(02) / `TRAN-CAT-CD` 9(04) | [app/cpy/CVTRA03Y.cpy:4-6] [app/cpy/CVTRA04Y.cpy:4-8] [app/cpy/CVTRA05Y.cpy:6-7] ● |
| Category balance | `TRAN-CAT-BAL-RECORD`, `TRAN-CAT-BAL PIC S9(09)V99` | [app/cpy/CVTRA01Y.cpy:4-9] ● |
| Interest rate / monthly interest / fees | `DIS-INT-RATE PIC S9(04)V99` (annual percent); `WS-MONTHLY-INT = (TRAN-CAT-BAL * DIS-INT-RATE) / 1200`; promised-but-empty `1400-COMPUTE-FEES` | [app/cpy/CVTRA02Y.cpy:9] [app/cbl/CBACT04C.cbl:464-465] [app/cbl/CBACT04C.cbl:518-520] ● |
| Security user, admin/user | `SEC-USER-DATA`, `SEC-USR-ID`, `SEC-USR-PWD`, `SEC-USR-TYPE` with values `'A'`/`'U'` (88s `CDEMO-USRTYP-ADMIN`/`CDEMO-USRTYP-USER`) | [app/cpy/CSUSR01Y.cpy:17-22] [app/cpy/COCOM01Y.cpy:27-28] ● |
| Session / sign-on | `CARDDEMO-COMMAREA`, `CDEMO-USER-ID`, `CDEMO-PGM-ENTER`/`CDEMO-PGM-REENTER`, "Signon Screen for the CardDemo Application" | [app/cpy/COCOM01Y.cpy:19-31] [app/cbl/COSGN00C.cbl:5] ● |
| Authorization / pending authorization | `AUTHFRDS` (`AUTH_TS`, `AUTH_RESP_CODE`, `MATCH_STATUS`, `AUTH_FRAUD`); IMS segments `PAUTSUM0` "PENDING AUTHORIZATION SUMMARY" / `PAUTDTL1` "PENDING AUTHORIZATION DETAILS" | [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28] [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:26-37] ● |
| Merchant (embedded, never a master) | `TRAN-MERCHANT-ID`, `TRAN-MERCHANT-NAME/CITY/ZIP`; `MERCHANT_CATAGORY_CODE` (typo verbatim) in authorizations | [app/cpy/CVTRA05Y.cpy:11-14] [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:14] ● |
| Reject / validation | `REJECT-RECORD`, `WS-VALIDATION-FAIL-REASON` codes `100`–`103` ("INVALID CARD NUMBER FOUND", "ACCOUNT RECORD NOT FOUND", "OVERLIMIT TRANSACTION", "TRANSACTION RECEIVED AFTER ACCT EXPIRATION") | [app/cbl/CBTRN02C.cbl:176-182] [app/cbl/CBTRN02C.cbl:385-419] ● |
| Posting | "Post the records from daily transaction file." (both `CBTRN01C` and `CBTRN02C` headers) | [app/cbl/CBTRN01C.cbl:5] [app/cbl/CBTRN02C.cbl:5] ● |
| Overlimit / expiry | `ACCT-CREDIT-LIMIT`, `ACCT-CURR-CYC-CREDIT`/`-DEBIT`, the expiry string-compare on `ACCT-EXPIRAION-DATE` | [app/cpy/CVACT01Y.cpy:8] [app/cpy/CVACT01Y.cpy:11-14] [app/cbl/CBTRN02C.cbl:403-420] ● |
| Branch migration / export | `EXPORT-RECORD`, `EXPORT-BRANCH-ID`, `EXPORT-REGION-CODE`, "CardDemo Multi-Record Export Layout" | [app/cpy/CVEXPORT.cpy:2-18] ● |
| Persistent typos (must survive a rewrite decision) | `ACCT-EXPIRAION-DATE` [app/cpy/CVACT01Y.cpy:11]; `CARD-EXPIRAION-DATE` [app/cpy/CVACT02Y.cpy:9]; `MERCHANT_CATAGORY_CODE` [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:14]; "TRANSACATION" in JCL banners [app/jcl/TRANTYPE.jcl:20] [app/jcl/DALYREJS.jcl:18]; `DALYTRANsaction` [app/cpy/CVTRA06Y.cpy:2] ● |

Language friction worth carrying to the specs: the same business concept is named
twice in places (`CUSTOMER-RECORD` vs `CUSTREC` layouts with a DOB field-name
drift [app/cpy/CVCUS01Y.cpy:19] [app/cpy/CUSTREC.cpy:19]); "account" appears both
as the credit-account master and as the misleading FD field name `FD-ACCT-DATA`
covering transaction bytes [app/cbl/CBACT04C.cbl:87] [app/cbl/CBACT04C.cbl:92]; and
the session commarea embeds its own snapshot vocabulary of the portfolio
(`CDEMO-CUST-ID`, `CDEMO-ACCT-ID`, `CDEMO-CARD-NUM` [app/cpy/COCOM01Y.cpy:32-44]). ●

## 6. Gaps and open questions affecting the context map

- ○ Whether the admin/user menus re-validate `CDEMO-USER-TYPE` or trust the
  commarea: the sign-on unit's analysis flags the trusted-commarea question; the
  menu/user-admin programs were not excavated in this run, so the Identity &
  Session context's trust boundary is unverified beyond
  [app/cbl/COSGN00C.cbl:224-239].
- ○ The Authorization context's system of record (DB2 `AUTHFRDS` vs IMS
  `DBPAUTP0`): both stores and unload/load utilities exist
  [app/app-authorization-ims-db2-mq/jcl/UNLDPADB.JCL:38-58]; the unit was not
  excavated in this run, so the direction of the copy is unverified.
- ◐ Portal & Navigation and Platform Orchestration are supporting contexts
  asserted from the decomposition and file inventory; their internals (dispatch
  tables, scheduler decks) were not read by this lens.
