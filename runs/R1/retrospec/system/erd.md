# CardDemo — system data model (ERD)

> ## ▲ COVERAGE — READ THIS FIRST
>
> **Derived from 3 of the 15 analysis units. Partial by construction.**
>
> | | Units |
> |---|---|
> | **Excavated** (`●` permitted) | `interest-calculation`, `transaction-posting`, `authentication-and-session` |
> | **NOT excavated** (12) | `user-administration`, `menu-navigation`, `card-management`, `account-management`, `transaction-inquiry`, `bill-payment`, `customer-data-management`, `transaction-type-reference`, `authorization-processing`, `statements`, `reporting`, `batch-orchestration` |
>
> Entities that belong to unexcavated units are included and marked `○`,
> because `retrospec/ledger/units.json` and their copybook / DDL declarations
> evidence that they exist. Their *fields* are transcribed verbatim from those
> declarations, but nothing is claimed about how the code uses them.
> **Regenerate when excavation completes.**

`●` CONFIRMED · `◐` INFERRED · `○` GAP. Field names, PIC clauses, SQL types and
typos are verbatim.

---

## 1. Diagram

Entity names are the record names as declared. Relationship labels name the
field that carries the link.

```mermaid
erDiagram
    "CARD-XREF-RECORD" ||--|| "ACCOUNT-RECORD" : "XREF-ACCT-ID, alternate key declared without duplicates"
    "ACCOUNT-RECORD" ||--o{ "TRAN-CAT-BAL-RECORD" : "TRANCAT-ACCT-ID, one row per type and category"
    "ACCOUNT-RECORD" }o--|| "DIS-GROUP-RECORD" : "ACCT-GROUP-ID to DIS-ACCT-GROUP-ID"
    "DALYTRAN-RECORD" ||--o| "TRAN-RECORD" : "posted, field for field, when the reason code is zero"
    "DALYTRAN-RECORD" ||--o| "REJECT-RECORD" : "rejected, whole record plus an 80-byte verdict"
    "TRAN-RECORD" }o--|| "CARD-XREF-RECORD" : "TRAN-CARD-NUM to XREF-CARD-NUM"
    "TRAN-CAT-BAL-RECORD" ||--o{ "TRAN-RECORD" : "interest run emits one transaction per non-zero rate"
    "CARD-XREF-RECORD" }o--o| "CUSTOMER-RECORD" : "XREF-CUST-ID, GAP: no excavated reader"
    "CARD-RECORD" }o--|| "ACCOUNT-RECORD" : "CARD-ACCT-ID, GAP: unexcavated"
    "CARD-RECORD" ||--|| "CARD-XREF-RECORD" : "CARD-NUM to XREF-CARD-NUM, GAP: unexcavated"
    "TRAN-TYPE-RECORD" ||--o{ "TRAN-CAT-RECORD" : "TRAN-TYPE-CD, GAP: unexcavated"
    "TRAN-TYPE-RECORD" ||--o{ "TRAN-RECORD" : "TRAN-TYPE-CD, GAP: no integrity check in VSAM"
    "TRAN-CAT-RECORD" ||--o{ "TRAN-CAT-BAL-RECORD" : "type plus category, GAP: no integrity check in VSAM"
    "TRANSACTION_TYPE" ||--o{ "TRANSACTION_TYPE_CATEGORY" : "DB2 FOREIGN KEY ON DELETE RESTRICT"
    "AUTHFRDS" }o--o| "ACCOUNT-RECORD" : "ACCT_ID, GAP: unexcavated DB2 table"
    "AUTHFRDS" }o--o| "CUSTOMER-RECORD" : "CUST_ID, GAP: unexcavated DB2 table"
    "SEC-USER-DATA" {
    }
```

`●` **`SEC-USER-DATA` is drawn with no relationship on purpose.** The security
record carries a user id, two names, a password and a role byte and nothing
else — there is no customer id, account id or card number on it
[app/cpy/CSUSR01Y.cpy:17-23]. The identity domain and the business domain are
not joined anywhere in the excavated set.

---

## 2. Entities from the excavated units (`●`)

### 2.1 `ACCOUNT-RECORD` — account master, 300 bytes

`●` [app/cpy/CVACT01Y.cpy:4-17]. Stored in `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`,
`OPEN I-O` by both batch writers [app/cbl/CBTRN02C.cbl:311],
[app/cbl/CBACT04C.cbl:291].

| Field | PIC | Role |
|---|---|---|
| `ACCT-ID` | `9(11)` | `●` primary key [app/cpy/CVACT01Y.cpy:5], [app/cbl/CBTRN02C.cbl:54] |
| `ACCT-ACTIVE-STATUS` | `X(01)` | `●` never examined by either excavated writer [app/cpy/CVACT01Y.cpy:6] |
| `ACCT-CURR-BAL` | `S9(10)V99` | `●` mutated by posting and by interest [app/cbl/CBTRN02C.cbl:547], [app/cbl/CBACT04C.cbl:352] |
| `ACCT-CREDIT-LIMIT` | `S9(10)V99` | `●` the authorisation threshold [app/cbl/CBTRN02C.cbl:407] |
| `ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` | `●` never referenced [app/cpy/CVACT01Y.cpy:9] |
| `ACCT-OPEN-DATE` | `X(10)` | `●` never referenced [app/cpy/CVACT01Y.cpy:10] |
| `ACCT-EXPIRAION-DATE` | `X(10)` | `●` compared alphanumerically against the transaction timestamp; typo verbatim [app/cpy/CVACT01Y.cpy:11], [app/cbl/CBTRN02C.cbl:414] |
| `ACCT-REISSUE-DATE` | `X(10)` | `●` never referenced [app/cpy/CVACT01Y.cpy:12] |
| `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | `●` grown by posting, zeroed by interest [app/cbl/CBTRN02C.cbl:549], [app/cbl/CBACT04C.cbl:353] |
| `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | `●` same [app/cbl/CBTRN02C.cbl:551], [app/cbl/CBACT04C.cbl:354] |
| `ACCT-ADDR-ZIP` | `X(10)` | `●` never referenced [app/cpy/CVACT01Y.cpy:15] |
| `ACCT-GROUP-ID` | `X(10)` | `●` the pricing-group pointer [app/cpy/CVACT01Y.cpy:16], [app/cbl/CBACT04C.cbl:210] |
| `FILLER` | `X(178)` | `●` carried through unchanged [app/cpy/CVACT01Y.cpy:17] |

### 2.2 `CARD-XREF-RECORD` — card / account / customer cross reference, 50 bytes

`●` [app/cpy/CVACT03Y.cpy:4-8]. `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`.

| Field | PIC | Role |
|---|---|---|
| `XREF-CARD-NUM` | `X(16)` | `●` primary key [app/cpy/CVACT03Y.cpy:5], [app/cbl/CBTRN02C.cbl:43] |
| `XREF-CUST-ID` | `9(09)` | `●` customer link; displayed by `CBTRN01C`, unused by the poster [app/cpy/CVACT03Y.cpy:6], [app/cbl/CBTRN01C.cbl:238] |
| `XREF-ACCT-ID` | `9(11)` | `●` account link; **alternate record key, declared without `WITH DUPLICATES`** [app/cpy/CVACT03Y.cpy:7], [app/cbl/CBACT04C.cbl:37-38] |
| `FILLER` | `X(14)` | `●` [app/cpy/CVACT03Y.cpy:8] |

`●` **Cardinality, with its enforcement anchor.** The alternate key
`FD-XREF-ACCT-ID` is declared with no `WITH DUPLICATES` phrase
[app/cbl/CBACT04C.cbl:37-38], and the interest run reads the xref by that
alternate key expecting a single hit [app/cbl/CBACT04C.cbl:394-395]. The access
method therefore enforces **at most one xref row per account**, i.e.
account : card is 1 : 1 through this table. `◐` That this is the intended
business rule — rather than an unnoticed restriction on multi-card accounts —
is not stated anywhere.

### 2.3 `TRAN-CAT-BAL-RECORD` — category balance, 50 bytes

`●` [app/cpy/CVTRA01Y.cpy:4-10]. `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`.

| Field | PIC | Role |
|---|---|---|
| `TRAN-CAT-KEY` | group, 17 | `●` composite primary key [app/cpy/CVTRA01Y.cpy:5] |
| `TRANCAT-ACCT-ID` | `9(11)` | `●` account part; drives the interest control break [app/cpy/CVTRA01Y.cpy:6], [app/cbl/CBACT04C.cbl:194] |
| `TRANCAT-TYPE-CD` | `X(02)` | `●` type part [app/cpy/CVTRA01Y.cpy:7] |
| `TRANCAT-CD` | `9(04)` | `●` category part [app/cpy/CVTRA01Y.cpy:8] |
| `TRAN-CAT-BAL` | `S9(09)V99` | `●` accumulated by posting, read by interest [app/cpy/CVTRA01Y.cpy:9], [app/cbl/CBTRN02C.cbl:508] |
| `FILLER` | `X(22)` | `◐` not cleared by `INITIALIZE` on the create path [app/cbl/CBTRN02C.cbl:504] |

`●` **Cardinality**: one account has zero-or-more category-balance rows; the row
is created on first use by the poster [app/cbl/CBTRN02C.cbl:503-528]. `○` Who
else populates this file, and over what accounting period `TRAN-CAT-BAL`
aggregates, is not determinable from the excavated set
[app/cpy/CVTRA01Y.cpy:9].

### 2.4 `DIS-GROUP-RECORD` — disclosure group / rate table, 50 bytes

`●` [app/cpy/CVTRA02Y.cpy:4-10]. `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`.

| Field | PIC | Role |
|---|---|---|
| `DIS-GROUP-KEY` | group, 16 | `●` composite key, matching `KEYS(16 0)` [app/cpy/CVTRA02Y.cpy:5], [app/jcl/DISCGRP.jcl:40] |
| `DIS-ACCT-GROUP-ID` | `X(10)` | `●` pricing group; `'DEFAULT   '` is a reserved value hard-coded as the fallback [app/cpy/CVTRA02Y.cpy:6], [app/cbl/CBACT04C.cbl:437] |
| `DIS-TRAN-TYPE-CD` | `X(02)` | `●` [app/cpy/CVTRA02Y.cpy:7] |
| `DIS-TRAN-CAT-CD` | `9(04)` | `●` [app/cpy/CVTRA02Y.cpy:8] |
| `DIS-INT-RATE` | `S9(04)V99` | `●` divided by the bare literal `1200` at use; `◐` an annual percentage rate, inferred from that divisor [app/cpy/CVTRA02Y.cpy:9], [app/cbl/CBACT04C.cbl:464-465] |
| `FILLER` | `X(28)` | `●` [app/cpy/CVTRA02Y.cpy:10] |

`●` **No effective date, no expiry date, no version field** exists on this
entity [app/cpy/CVTRA02Y.cpy:4-10]; the whole table is replaced by a REPRO
[app/jcl/DISCGRP.jcl:54-61].

### 2.5 `TRAN-RECORD` — transaction master, 350 bytes

`●` [app/cpy/CVTRA05Y.cpy:4-18]. `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS`.

| Field | PIC | Role |
|---|---|---|
| `TRAN-ID` | `X(16)` | `●` primary key, `KEYS(16 0)` [app/jcl/TRANFILE.jcl:53]. **Two generation rules**: minted as `PARM-DATE` + sequence by interest [app/cbl/CBACT04C.cbl:476-480], copied verbatim from the feed by posting [app/cbl/CBTRN02C.cbl:425] |
| `TRAN-TYPE-CD` | `X(02)` | `●` [app/cpy/CVTRA05Y.cpy:6] |
| `TRAN-CAT-CD` | `9(04)` | `●` [app/cpy/CVTRA05Y.cpy:7] |
| `TRAN-SOURCE` | `X(10)` | `●` `'System'` from interest, carried through from the feed by posting [app/cbl/CBACT04C.cbl:484], [app/cbl/CBTRN02C.cbl:428] |
| `TRAN-DESC` | `X(100)` | `●` fully written by posting, bytes 25-100 left uninitialised by interest [app/cbl/CBTRN02C.cbl:429], [app/cbl/CBACT04C.cbl:485-489] |
| `TRAN-AMT` | `S9(09)V99` | `●` [app/cpy/CVTRA05Y.cpy:10] |
| `TRAN-MERCHANT-ID` | `9(09)` | `●` [app/cpy/CVTRA05Y.cpy:11] |
| `TRAN-MERCHANT-NAME` | `X(50)` | `●` [app/cpy/CVTRA05Y.cpy:12] |
| `TRAN-MERCHANT-CITY` | `X(50)` | `●` [app/cpy/CVTRA05Y.cpy:13] |
| `TRAN-MERCHANT-ZIP` | `X(10)` | `●` [app/cpy/CVTRA05Y.cpy:14] |
| `TRAN-CARD-NUM` | `X(16)` | `●` the card link [app/cpy/CVTRA05Y.cpy:15] |
| `TRAN-ORIG-TS` | `X(26)` | `●` [app/cpy/CVTRA05Y.cpy:16] |
| `TRAN-PROC-TS` | `X(26)` | `●` **alternate index key**, `KEYS(26 304)`, `NONUNIQUEKEY`, `UPGRADE` [app/cpy/CVTRA05Y.cpy:17], [app/jcl/TRANIDX.jcl:25-34] |
| `FILLER` | `X(20)` | `○` never set by either writer [app/cpy/CVTRA05Y.cpy:18] |

### 2.6 `DALYTRAN-RECORD` — daily transaction feed, 350 bytes

`●` [app/cpy/CVTRA06Y.cpy:4-18]. `AWS.M2.CARDDEMO.DALYTRAN.PS`, sequential.
`●` Field-for-field identical to `TRAN-RECORD`, differing only by the
`DALYTRAN-` prefix — compare [app/cpy/CVTRA06Y.cpy:4-18] with
[app/cpy/CVTRA05Y.cpy:4-18]. Recorded as schema duplication, debt item D-27 of
`retrospec/system/architecture.md`.

### 2.7 `REJECT-RECORD` — rejected daily transaction, 430 bytes

`●` [app/cbl/CBTRN02C.cbl:176-178]. `AWS.M2.CARDDEMO.DALYREJS(+1)`, a GDG that
is deleted if the step abends [app/jcl/POSTTRAN.jcl:34].

| Field | PIC | Role |
|---|---|---|
| `REJECT-TRAN-DATA` | `X(350)` | `●` the complete unmodified input record [app/cbl/CBTRN02C.cbl:447] |
| `VALIDATION-TRAILER` | `X(80)` | `●` the verdict [app/cbl/CBTRN02C.cbl:448] |
| `WS-VALIDATION-FAIL-REASON` | `9(04)` | `●` `0000`, `0100`, `0101`, `0102`, `0103`; `0109` exists but never reaches the file [app/cbl/CBTRN02C.cbl:180-182], [app/cbl/CBTRN02C.cbl:556] |
| `WS-VALIDATION-FAIL-REASON-DESC` | `X(76)` | `●` literal description [app/cbl/CBTRN02C.cbl:181] |

### 2.8 `SEC-USER-DATA` — user security record, 80 bytes

`●` [app/cpy/CSUSR01Y.cpy:17-23]. `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS`,
`KEYS(8,0)` [app/jcl/DUSRSECJ.jcl:65].

| Field | PIC | Role |
|---|---|---|
| `SEC-USR-ID` | `X(08)` | `●` primary key [app/cpy/CSUSR01Y.cpy:18] |
| `SEC-USR-FNAME` | `X(20)` | `●` read but never displayed or forwarded [app/cpy/CSUSR01Y.cpy:19] |
| `SEC-USR-LNAME` | `X(20)` | `●` same [app/cpy/CSUSR01Y.cpy:20] |
| `SEC-USR-PWD` | `X(08)` | `●` **clear text**, compared with a plain `IF` [app/cpy/CSUSR01Y.cpy:21], [app/cbl/COSGN00C.cbl:223] |
| `SEC-USR-TYPE` | `X(01)` | `●` role byte; `'A'` and `'U'` observed, no level-88 on the field itself [app/cpy/CSUSR01Y.cpy:22], [app/jcl/DUSRSECJ.jcl:35-44] |
| `SEC-USR-FILLER` | `X(23)` | `●` [app/cpy/CSUSR01Y.cpy:23] |

`●` No hash, salt, expiry, failed-attempt counter, lock flag, last-sign-on
timestamp or status flag exists on this entity [app/cpy/CSUSR01Y.cpy:17-23].

### 2.9 Not an entity: `CARDDEMO-COMMAREA`

`●` The 160-byte session context [app/cpy/COCOM01Y.cpy:19-44] is **never
persisted**: the sign-on performs exactly one file operation, a keyed `READ`
without `UPDATE`, and issues no `WRITE`, `REWRITE`, `DELETE`, `WRITEQ` or
`SYNCPOINT` anywhere [app/cbl/COSGN00C.cbl:72-257]. It carries identity across
a task boundary and is therefore modelled in
`retrospec/system/bounded-contexts.md`, not here.

---

## 3. Entities from unexcavated units (`○`)

Each is evidenced by its declaration. **No behaviour is claimed.**

### 3.1 `CUSTOMER-RECORD` — 500 bytes, declared **twice**

`○` [app/cpy/CVCUS01Y.cpy:4-23] and, as a second copy,
[app/cpy/CUSTREC.cpy:4-23]. Fields: `CUST-ID 9(09)` (key), `CUST-FIRST-NAME
X(25)`, `CUST-MIDDLE-NAME X(25)`, `CUST-LAST-NAME X(25)`, `CUST-ADDR-LINE-1/2/3
X(50)`, `CUST-ADDR-STATE-CD X(02)`, `CUST-ADDR-COUNTRY-CD X(03)`,
`CUST-ADDR-ZIP X(10)`, `CUST-PHONE-NUM-1/2 X(15)`, `CUST-SSN 9(09)`,
`CUST-GOVT-ISSUED-ID X(20)`, a date-of-birth field, `CUST-EFT-ACCOUNT-ID
X(10)`, `CUST-PRI-CARD-HOLDER-IND X(01)`, `CUST-FICO-CREDIT-SCORE 9(03)`,
`FILLER X(168)` [app/cpy/CVCUS01Y.cpy:5-23].

`◐` **The two copies disagree on a field name**: `CUST-DOB-YYYY-MM-DD`
[app/cpy/CVCUS01Y.cpy:19] versus `CUST-DOB-YYYYMMDD` [app/cpy/CUSTREC.cpy:19].
Debt item D-26.

`●` The customer file is opened and closed by `CBTRN01C` and never read
[app/cbl/CBTRN01C.cbl:273], [app/cbl/CBTRN01C.cbl:381], so the excavated set
proves the link exists in the xref [app/cpy/CVACT03Y.cpy:6] and proves nothing
about how it is used.

### 3.2 `CARD-RECORD` — 150 bytes

`○` [app/cpy/CVACT02Y.cpy:4-11]: `CARD-NUM X(16)` (key), `CARD-ACCT-ID 9(11)`,
`CARD-CVV-CD 9(03)`, `CARD-EMBOSSED-NAME X(50)`, `CARD-EXPIRAION-DATE X(10)`
(same typo as on the account), `CARD-ACTIVE-STATUS X(01)`, `FILLER X(59)`.
`◐` `CARD-ACCT-ID` duplicates the account link that the xref already carries
[app/cpy/CVACT03Y.cpy:7] — two paths from card to account, with no evidenced
reconciliation.

### 3.3 `TRAN-TYPE-RECORD` and `TRAN-CAT-RECORD` — the reference pair

`○` [app/cpy/CVTRA03Y.cpy:4-7]: `TRAN-TYPE X(02)`, `TRAN-TYPE-DESC X(50)`,
`FILLER X(08)`.
`○` [app/cpy/CVTRA04Y.cpy:4-9]: `TRAN-CAT-KEY` group of `TRAN-TYPE-CD X(02)` +
`TRAN-CAT-CD 9(04)`, then `TRAN-CAT-TYPE-DESC X(50)`, `FILLER X(04)`.

`●` **Neither is referenced by any excavated program.** The type and category
codes that the poster and the interest run stamp on every transaction
[app/cbl/CBTRN02C.cbl:426-427], [app/cbl/CBACT04C.cbl:482-483] are validated
against nothing: there is no read of a type or category table in either program
[app/cbl/CBTRN02C.cbl:29-61], [app/cbl/CBACT04C.cbl:28-56].

### 3.4 The same reference data, again, in DB2

`◐` [app/app-transaction-type-db2/ddl/TRNTYPE.ddl:1-3]:
`CARDDEMO.TRANSACTION_TYPE (TR_TYPE CHAR(2) NOT NULL PRIMARY KEY,
TR_DESCRIPTION VARCHAR(50) NOT NULL)`.
`◐` [app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:1-7]:
`CARDDEMO.TRANSACTION_TYPE_CATEGORY (TRC_TYPE_CODE CHAR(2), TRC_TYPE_CATEGORY
CHAR(4), TRC_CAT_DATA VARCHAR(50))`, primary key on the pair, **and a real
`FOREIGN KEY … ON DELETE RESTRICT`** back to `TRANSACTION_TYPE`
[app/app-transaction-type-db2/ddl/TRNTYCAT.ddl:6-7].

`◐` This is the single place in the estate where referential integrity is
declared and enforced by the store rather than by convention. The VSAM twin of
the same data [app/cpy/CVTRA03Y.cpy:4-7], [app/cpy/CVTRA04Y.cpy:4-9] has no
such guarantee. `○` Which of the two is authoritative is not stated anywhere.

### 3.5 `AUTHFRDS` — authorization / fraud, DB2

`◐` [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28]. Primary key
`(CARD_NUM, AUTH_TS)`. Carries `ACCT_ID DECIMAL(11)` and `CUST_ID DECIMAL(9)`
[app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:26-27] — the same two
identifiers the VSAM xref holds [app/cpy/CVACT03Y.cpy:6-7], in a different
notation, in a different store, with no evidenced synchronisation. Note
`MERCHANT_CATAGORY_CODE`, the typo preserved verbatim
[app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:14].

### 3.6 Pending authorizations — IMS DL/I

`○` [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:1-41]. A DL/I database
exists; its segments and hierarchy are unread.

---

## 4. What the model does **not** enforce

1. `●` **No referential integrity anywhere in VSAM.** Every link above is a
   convention held by application code. The poster resolves card to account by
   reading the xref and rejects with reason `100` when the read fails
   [app/cbl/CBTRN02C.cbl:380-392] — an application check, not a constraint.
2. `●` **No uniqueness check on the transaction master beyond the KSDS key.**
   The poster never reads the master before writing [app/cbl/CBTRN02C.cbl:256],
   and a duplicate id within one run abends the job *after* both balances have
   already been moved [app/cbl/CBTRN02C.cbl:566-578].
3. `●` **Two independent notations for the same identifier.** The card number
   is `PIC X(16)` on every record [app/cpy/CVACT03Y.cpy:5],
   [app/cpy/CVTRA05Y.cpy:15] but `PIC 9(16)` on the session context
   [app/cpy/COCOM01Y.cpy:41]. Recorded as a cross-unit DISAGREE in
   `retrospec/ledger/canonical.md`.
4. `●` **No temporal dimension on reference data**: no effective date on the
   rate table [app/cpy/CVTRA02Y.cpy:4-10], and no audit columns on the security
   record [app/cpy/CSUSR01Y.cpy:17-23].
5. `○` **The full model cannot be closed from 3 units.** Account, card,
   customer, statement and report entities are declared here but their
   relationships, invariants and lifecycles are unknown until those units are
   excavated.
