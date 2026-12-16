# ERD — the persisted data model (interpret, Lens 3)

The complete entity-relationship model of what this corpus **persists**: the VSAM
KSDS/flat-file masters laid out by the `app/cpy/CV*` record copybooks, the DB2
tables declared by DCLGEN/DDL, the IMS segments declared by the DBD, and the
interchange/staging records written to DASD. Screen-support copybooks (`CVCRD01Y`
work areas [app/cpy/CVCRD01Y.cpy:1-2], `CSLKPCDY` code lists [app/cpy/CSLKPCDY.cpy:24],
`CSSETATY` [app/cpy/CSSETATY.cpy:17-27], `CSSTRPFY` [app/cpy/CSSTRPFY.cpy:17-21],
`CSDAT01Y` [app/cpy/CSDAT01Y.cpy:17], `COTTL01Y`/`CSMSG01Y` literals) and the
transient CICS session commarea `CARDDEMO-COMMAREA` [app/cpy/COCOM01Y.cpy:19] are
working structures, not persisted entities; they are treated in
`retrospec/system/bounded-contexts.md`, not here.

Glyphs: `●` CONFIRMED (anchored), `◐` INFERRED, `○` GAP — per
`.specify/extensions/retrospec/references/confidence.md`. Every cardinality below
carries either the code that enforces/assumes it (`file:line`) or an explicit `◐`/`○`.

## 1. Diagram

Entity and attribute names are rendered underscored for Mermaid; the verbatim
COBOL/SQL names are carried in the attribute comments and in the catalog (§3).

```mermaid
erDiagram
    ACCOUNT {
        decimal ACCT_ID PK "ACCT-ID PIC 9(11), VSAM KEYS(11 0)"
        char ACCT_ACTIVE_STATUS "ACCT-ACTIVE-STATUS PIC X(01)"
        decimal ACCT_CURR_BAL "ACCT-CURR-BAL PIC S9(10)V99"
        decimal ACCT_CREDIT_LIMIT "ACCT-CREDIT-LIMIT PIC S9(10)V99"
        decimal ACCT_CASH_CREDIT_LIMIT "ACCT-CASH-CREDIT-LIMIT PIC S9(10)V99"
        char ACCT_OPEN_DATE "ACCT-OPEN-DATE PIC X(10)"
        char ACCT_EXPIRAION_DATE "ACCT-EXPIRAION-DATE PIC X(10), typo verbatim"
        char ACCT_REISSUE_DATE "ACCT-REISSUE-DATE PIC X(10)"
        decimal ACCT_CURR_CYC_CREDIT "ACCT-CURR-CYC-CREDIT PIC S9(10)V99"
        decimal ACCT_CURR_CYC_DEBIT "ACCT-CURR-CYC-DEBIT PIC S9(10)V99"
        char ACCT_ADDR_ZIP "ACCT-ADDR-ZIP PIC X(10)"
        char ACCT_GROUP_ID "ACCT-GROUP-ID PIC X(10)"
    }
    CARD {
        char CARD_NUM PK "CARD-NUM PIC X(16), VSAM KEYS(16 0)"
        decimal CARD_ACCT_ID FK "CARD-ACCT-ID PIC 9(11)"
        decimal CARD_CVV_CD "CARD-CVV-CD PIC 9(03)"
        char CARD_EMBOSSED_NAME "CARD-EMBOSSED-NAME PIC X(50)"
        char CARD_EXPIRAION_DATE "CARD-EXPIRAION-DATE PIC X(10), typo verbatim"
        char CARD_ACTIVE_STATUS "CARD-ACTIVE-STATUS PIC X(01)"
    }
    CARD_XREF {
        char XREF_CARD_NUM PK "XREF-CARD-NUM PIC X(16), VSAM KEYS(16 0)"
        decimal XREF_CUST_ID FK "XREF-CUST-ID PIC 9(09)"
        decimal XREF_ACCT_ID FK "XREF-ACCT-ID PIC 9(11), AIX KEYS(11,25) NONUNIQUEKEY"
    }
    CUSTOMER {
        decimal CUST_ID PK "CUST-ID PIC 9(09), VSAM KEYS(9 0)"
        char CUST_FIRST_NAME "CUST-FIRST-NAME PIC X(25)"
        char CUST_LAST_NAME "CUST-LAST-NAME PIC X(25)"
        char CUST_ADDR_STATE_CD "CUST-ADDR-STATE-CD PIC X(02)"
        char CUST_ADDR_ZIP "CUST-ADDR-ZIP PIC X(10)"
        decimal CUST_SSN "CUST-SSN PIC 9(09)"
        char CUST_DOB "CUST-DOB-YYYY-MM-DD PIC X(10)"
        char CUST_PRI_CARD_HOLDER_IND "CUST-PRI-CARD-HOLDER-IND PIC X(01)"
        decimal CUST_FICO_CREDIT_SCORE "CUST-FICO-CREDIT-SCORE PIC 9(03)"
    }
    TRANSACTION {
        char TRAN_ID PK "TRAN-ID PIC X(16), VSAM KEYS(16 0)"
        char TRAN_TYPE_CD "TRAN-TYPE-CD PIC X(02)"
        decimal TRAN_CAT_CD "TRAN-CAT-CD PIC 9(04)"
        char TRAN_SOURCE "TRAN-SOURCE PIC X(10)"
        char TRAN_DESC "TRAN-DESC PIC X(100)"
        zoned TRAN_AMT "TRAN-AMT PIC S9(09)V99"
        decimal TRAN_MERCHANT_ID "TRAN-MERCHANT-ID PIC 9(09)"
        char TRAN_CARD_NUM "TRAN-CARD-NUM PIC X(16)"
        char TRAN_ORIG_TS "TRAN-ORIG-TS PIC X(26)"
        char TRAN_PROC_TS "TRAN-PROC-TS PIC X(26), AIX KEYS(26 304) NONUNIQUEKEY"
    }
    DAILY_TRANSACTION {
        char DALYTRAN_ID "DALYTRAN-ID PIC X(16)"
        zoned DALYTRAN_AMT "DALYTRAN-AMT PIC S9(09)V99"
        char DALYTRAN_CARD_NUM "DALYTRAN-CARD-NUM PIC X(16)"
        char DALYTRAN_ORIG_TS "DALYTRAN-ORIG-TS PIC X(26)"
    }
    REJECT {
        char REJECT_TRAN_DATA "REJECT-TRAN-DATA PIC X(350)"
        decimal VALIDATION_FAIL_REASON "WS-VALIDATION-FAIL-REASON PIC 9(04)"
        char VALIDATION_FAIL_REASON_DESC "WS-VALIDATION-FAIL-REASON-DESC PIC X(76)"
    }
    TRAN_CAT_BAL {
        decimal TRANCAT_ACCT_ID PK "TRANCAT-ACCT-ID PIC 9(11), key part 1 of VSAM KEYS(17 0)"
        char TRANCAT_TYPE_CD PK "TRANCAT-TYPE-CD PIC X(02), key part 2"
        decimal TRANCAT_CD PK "TRANCAT-CD PIC 9(04), key part 3"
        zoned TRAN_CAT_BAL "TRAN-CAT-BAL PIC S9(09)V99"
    }
    DISC_GROUP {
        char DIS_ACCT_GROUP_ID PK "DIS-ACCT-GROUP-ID PIC X(10), key part 1 of VSAM KEYS(16 0)"
        char DIS_TRAN_TYPE_CD PK "DIS-TRAN-TYPE-CD PIC X(02), key part 2"
        decimal DIS_TRAN_CAT_CD PK "DIS-TRAN-CAT-CD PIC 9(04), key part 3"
        zoned DIS_INT_RATE "DIS-INT-RATE PIC S9(04)V99, annual percent"
    }
    TRAN_TYPE {
        char TRAN_TYPE PK "TRAN-TYPE PIC X(02), VSAM KEYS(2 0)"
        char TRAN_TYPE_DESC "TRAN-TYPE-DESC PIC X(50)"
    }
    TRAN_CAT {
        char TRAN_TYPE_CD PK "TRAN-TYPE-CD PIC X(02), key part 1 of VSAM KEYS(6 0)"
        decimal TRAN_CAT_CD PK "TRAN-CAT-CD PIC 9(04), key part 2"
        char TRAN_CAT_TYPE_DESC "TRAN-CAT-TYPE-DESC PIC X(50)"
    }
    SEC_USER {
        char SEC_USR_ID PK "SEC-USR-ID PIC X(08), VSAM KEYS(8,0)"
        char SEC_USR_FNAME "SEC-USR-FNAME PIC X(20)"
        char SEC_USR_LNAME "SEC-USR-LNAME PIC X(20)"
        char SEC_USR_PWD "SEC-USR-PWD PIC X(08), cleartext"
        char SEC_USR_TYPE "SEC-USR-TYPE PIC X(01), A or U"
    }
    TRANSACTION_TYPE {
        char TR_TYPE "TR_TYPE CHAR(2) NOT NULL"
        varchar TR_DESCRIPTION "TR_DESCRIPTION VARCHAR(50) NOT NULL"
    }
    TRANSACTION_TYPE_CATEGORY {
        char TRC_TYPE_CODE "TRC_TYPE_CODE CHAR(2) NOT NULL"
        char TRC_TYPE_CATEGORY "TRC_TYPE_CATEGORY CHAR(4) NOT NULL"
        varchar TRC_CAT_DATA "TRC_CAT_DATA VARCHAR(50) NOT NULL"
    }
    AUTHFRDS {
        char CARD_NUM PK "CARD_NUM CHAR(16) NOT NULL, PK part 1"
        timestamp AUTH_TS PK "AUTH_TS TIMESTAMP NOT NULL, PK part 2"
        char AUTH_RESP_CODE "AUTH_RESP_CODE CHAR(2)"
        zoned TRANSACTION_AMT "TRANSACTION_AMT DECIMAL(12,2)"
        char MERCHANT_CATAGORY_CODE "MERCHANT_CATAGORY_CODE CHAR(4), typo verbatim"
        char MERCHANT_ID "MERCHANT_ID CHAR(15)"
        decimal ACCT_ID "ACCT_ID DECIMAL(11)"
        decimal CUST_ID "CUST_ID DECIMAL(9)"
    }
    PAUTSUM0 {
        packed ACCNTID "ACCNTID BYTES=6 TYPE=P, IMS root key"
    }
    PAUTDTL1 {
        char PAUT9CTS "PAUT9CTS BYTES=8 TYPE=C, IMS child key"
    }
    EXPORT_RECORD {
        char EXPORT_REC_TYPE "EXPORT-REC-TYPE PIC X(1), envelope discriminator"
        char EXPORT_TIMESTAMP "EXPORT-TIMESTAMP PIC X(26)"
        decimal EXPORT_SEQUENCE_NUM "EXPORT-SEQUENCE-NUM PIC 9(9) COMP"
        char EXPORT_RECORD_DATA "EXPORT-RECORD-DATA PIC X(460), REDEFINES payloads"
    }
    TRNX {
        char TRNX_CARD_NUM PK "TRNX-CARD-NUM PIC X(16), statement key part 1"
        char TRNX_ID PK "TRNX-ID PIC X(16), statement key part 2"
        zoned TRNX_AMT "TRNX-AMT PIC S9(09)V99"
    }

    ACCOUNT ||--o{ CARD : "CARD-ACCT-ID"
    ACCOUNT ||--o{ CARD_XREF : "XREF-ACCT-ID"
    CUSTOMER ||--o{ CARD_XREF : "XREF-CUST-ID"
    CARD |o--o| CARD_XREF : "same 16-byte card number"
    TRANSACTION }o--o| CARD_XREF : "TRAN-CARD-NUM"
    TRANSACTION }o--o| TRAN_TYPE : "TRAN-TYPE-CD"
    TRANSACTION }o--o| TRAN_CAT : "TRAN-CAT-CD"
    ACCOUNT ||--o{ TRAN_CAT_BAL : "TRANCAT-ACCT-ID"
    TRAN_CAT_BAL }o--o| TRAN_TYPE : "TRANCAT-TYPE-CD"
    TRAN_CAT_BAL }o--o| TRAN_CAT : "TRANCAT-CD"
    ACCOUNT }o--o| DISC_GROUP : "ACCT-GROUP-ID"
    DISC_GROUP }o--o| TRAN_TYPE : "DIS-TRAN-TYPE-CD"
    DISC_GROUP }o--o| TRAN_CAT : "DIS-TRAN-CAT-CD"
    DAILY_TRANSACTION ||--o| TRANSACTION : "posted copy"
    DAILY_TRANSACTION ||--o| REJECT : "rejected copy"
    TRANSACTION ||--o| TRNX : "statement projection"
    CARD ||--o{ AUTHFRDS : "CARD_NUM"
    AUTHFRDS }o--o| ACCOUNT : "ACCT_ID"
    AUTHFRDS }o--o| CUSTOMER : "CUST_ID"
    TRANSACTION_TYPE ||--o{ TRANSACTION_TYPE_CATEGORY : "TRC_TYPE_CODE"
    PAUTSUM0 ||--o{ PAUTDTL1 : "IMS parent-child"
    PAUTSUM0 }o--o| ACCOUNT : "ACCNTID"
```

## 2. Relationship evidence — every cardinality anchored or marked

| # | Relationship (diagram line) | Cardinality | Enforced by / assumed at | Anchor | Glyph |
|---|---|---|---|---|---|
| R1 | `ACCOUNT ||--o{ CARD` | 1 account : 0..n cards | CARDDATA alternate index on the account id: `KEYS(11 16)` `NONUNIQUEKEY` `UPGRADE` permits many cards per account; the FK value is stored on the card row | [app/jcl/CARDFILE.jcl:83-92] [app/cpy/CVACT02Y.cpy:6] | ● (many side); ◐ referential existence of `CARD-ACCT-ID` in ACCTDATA is not enforced by any cross-file constraint |
| R2 | `ACCOUNT ||--o{ CARD_XREF` | 1 account : 0..n xref rows | CARDXREF alternate index on the account id: `KEYS(11,25)` `NONUNIQUEKEY`; the interest run reads the xref by that alternate key and treats a miss as fatal (abend), i.e. at runtime 1 account : ≥1 xref row is assumed | [app/jcl/XREFFILE.jcl:72-82] [app/cbl/CBACT04C.cbl:38] [app/cbl/CBACT04C.cbl:393-413] | ● |
| R3 | `CUSTOMER ||--o{ CARD_XREF` | 1 customer : 0..n xref rows | value-only: `XREF-CUST-ID` `PIC 9(09)` matches the `CUST-ID` domain; no index and no constraint tie xref rows to CUSTDATA | [app/cpy/CVACT03Y.cpy:6] [app/cpy/CVCUS01Y.cpy:5] [app/cbl/CBTRN01C.cbl:228-238] | ◐ |
| R4 | `CARD |o--o| CARD_XREF` | ≤1 card row : ≤1 xref row per card number | both clusters are keyed unique on the same 16-byte card number at offset 0 (`KEYS(16 0)` each), so a card number appears at most once in each file; the two files are provisioned independently, so pairing is by value only | [app/jcl/CARDFILE.jcl:54] [app/jcl/XREFFILE.jcl:43] | ● (uniqueness); ◐ (pairing) |
| R5 | `TRANSACTION }o--o| CARD_XREF` | 0..n transactions : 0..1 xref row | at posting time every accepted transaction's `TRAN-CARD-NUM` had to resolve through the xref (miss = reject reason `100` `INVALID CARD NUMBER FOUND`); afterwards no index or constraint on the master maintains the link | [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBTRN02C.cbl:425-436] [app/cpy/CVTRA05Y.cpy:15] | ● (procedural at write); ◐ (persistence of the link) |
| R6 | `TRANSACTION }o--o| TRAN_TYPE` | 0..n transactions : 0..1 type row | value-domain: `TRAN-TYPE-CD` `X(02)`; the type master is keyed `KEYS(2 0)`; no FK — an unknown code is stored unchecked | [app/cpy/CVTRA05Y.cpy:6] [app/cpy/CVTRA03Y.cpy:5] [app/jcl/TRANTYPE.jcl:40] | ◐ |
| R7 | `TRANSACTION }o--o| TRAN_CAT` | 0..n transactions : 0..1 category row | value-domain: `TRAN-CAT-CD` `9(04)` against the (type, category) key of the category master | [app/cpy/CVTRA05Y.cpy:7] [app/cpy/CVTRA04Y.cpy:5-8] [app/jcl/TRANCATG.jcl:40] | ◐ |
| R8 | `ACCOUNT ||--o{ TRAN_CAT_BAL` | 1 account : 0..n balance rows (one per type+category) | TCATBALF primary key `KEYS(17 0)` = `TRANCAT-ACCT-ID` 9(11) + `TRANCAT-TYPE-CD` X(02) + `TRANCAT-CD` 9(04); rows are created by posting keyed by the xref account id, and the interest run abends on a balance row whose account is missing (orphan = fatal, procedurally 1 : ≥1 per keyed row) | [app/jcl/TCATBALF.jcl:36-45] [app/cpy/CVTRA01Y.cpy:6-8] [app/cbl/CBTRN02C.cbl:467-493] [app/cbl/CBACT04C.cbl:372-391] | ● |
| R9 | `TRAN_CAT_BAL }o--o| TRAN_TYPE` | 0..n balance rows : 0..1 type row | value-domain `TRANCAT-TYPE-CD` | [app/cpy/CVTRA01Y.cpy:7] | ◐ |
| R10 | `TRAN_CAT_BAL }o--o| TRAN_CAT` | 0..n balance rows : 0..1 category row | value-domain `TRANCAT-CD` | [app/cpy/CVTRA01Y.cpy:8] | ◐ |
| R11 | `ACCOUNT }o--o| DISC_GROUP` | n accounts : 0..1 rate matrix per (group, type, category) | value join `ACCT-GROUP-ID` X(10) = `DIS-ACCT-GROUP-ID` X(10); the lookup key is (group, type, cat) and a miss falls back to the literal group `DEFAULT` — absence of matching rate rows is an expected, handled case, so the relationship is optional in both directions | [app/cpy/CVACT01Y.cpy:16] [app/cbl/CBACT04C.cbl:210-213] [app/cbl/CBACT04C.cbl:415-439] [app/jcl/DISCGRP.jcl:40] | ● (optional + fallback); ◐ (value join) |
| R12 | `DISC_GROUP }o--o| TRAN_TYPE` | 0..n rate rows : 0..1 type row | value-domain `DIS-TRAN-TYPE-CD`; seed covers 7 type codes | [app/cpy/CVTRA02Y.cpy:7] [app/data/ASCII/discgrp.txt:1-51] | ◐ |
| R13 | `DISC_GROUP }o--o| TRAN_CAT` | 0..n rate rows : 0..1 category row | value-domain `DIS-TRAN-CAT-CD` | [app/cpy/CVTRA02Y.cpy:8] | ◐ |
| R14 | `DAILY_TRANSACTION ||--o| TRANSACTION` | 1 input record : ≤1 posted master record | posting copies the validated daily record field-for-field into `TRAN-RECORD` and writes it; each input record goes to exactly one of post/reject | [app/cbl/CBTRN02C.cbl:211-216] [app/cbl/CBTRN02C.cbl:425-436] [app/cbl/CBTRN02C.cbl:562-578] | ● |
| R15 | `DAILY_TRANSACTION ||--o| REJECT` | 1 input record : ≤1 reject record | the reject record embeds the full 350-byte daily record plus an 80-byte validation trailer; reason codes `100`–`103` | [app/cbl/CBTRN02C.cbl:446-465] [app/cbl/CBTRN02C.cbl:176-182] [app/jcl/POSTTRAN.jcl:34-38] | ● |
| R16 | `TRANSACTION ||--o| TRNX` | 1 transaction : ≤1 statement row (per statement run) | statement projection re-keys the transaction as (card number, transaction id) in `TRNX-RECORD`; regenerated by the statement job | [app/cpy/COSTM01.CPY:20-36] [app/cbl/CBSTM03A.CBL:51] | ◐ |
| R17 | `CARD ||--o{ AUTHFRDS` | 1 card : 0..n authorization records | DB2 primary key `(CARD_NUM, AUTH_TS)` allows many per card, one per (card, timestamp); unique index `XAUTHFRD` on `(CARD_NUM ASC, AUTH_TS DESC)` | [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:28] [app/app-authorization-ims-db2-mq/ddl/XAUTHFRD.ddl:1-4] | ● |
| R18 | `AUTHFRDS }o--o| ACCOUNT` | 0..n auth rows : 0..1 account | value-only: `ACCT_ID DECIMAL(11)` matches the `ACCT-ID` `PIC 9(11)` domain; no FK declared | [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:26] [app/cpy/CVACT01Y.cpy:5] | ◐ |
| R19 | `AUTHFRDS }o--o| CUSTOMER` | 0..n auth rows : 0..1 customer | value-only: `CUST_ID DECIMAL(9)` matches `CUST-ID` `PIC 9(09)`; no FK declared | [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:27] [app/cpy/CVCUS01Y.cpy:5] | ◐ |
| R20 | `TRANSACTION_TYPE ||--o{ TRANSACTION_TYPE_CATEGORY` | 1 type code : 0..n categories | value pairing `TRC_TYPE_CODE` = `TR_TYPE`; the DCLGEN declarations read declare columns only, no PK/FK | [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:28-31] [app/app-transaction-type-db2/dcl/DCLTRCAT.dcl:28-32] | ◐ |
| R21 | `PAUTSUM0 ||--o{ PAUTDTL1` | 1 root : 0..n detail segments | IMS hierarchical DBD: child segment `PAUTDTL1` declares `PARENT=((PAUTSUM0,))`; the DBD enforces the parent-child cardinality | [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:36-37] | ● |
| R22 | `PAUTSUM0 }o--o| ACCOUNT` | 0..n IMS roots : 0..1 account | root key `ACCNTID` `BYTES=6` `TYPE=P` (packed) names the account; same logical domain as `ACCT-ID`, different physical encoding; no constraint ties it to ACCTDATA | [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:30] [app/cpy/CVACT01Y.cpy:5] | ◐ |
| R23 | `AUTHFRDS` vs `PAUTSUM0`/`PAUTDTL1` (not drawn) | same logical data persisted twice | the authorization context keeps pending authorizations in DB2 (relational, card-rooted) and IMS (hierarchical, account-rooted), with unload utilities for the IMS form; whether the two populations are row-for-row identical is not established by the sources read | [app/app-authorization-ims-db2-mq/jcl/UNLDPADB.JCL:38-58] [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:18] | ○ |

Uniqueness of a master row per primary key value (the `||`/`|o` "one" sides of
R1–R8, R14–R17) comes from the VSAM cluster definitions — unique primary keys by
construction: ACCTDATA `KEYS(11 0)` `RECORDSIZE(300 300)` [app/jcl/ACCTFILE.jcl:36-45],
CARDDATA `KEYS(16 0)` `RECORDSIZE(150 150)` [app/jcl/CARDFILE.jcl:50-63], CARDXREF
`KEYS(16 0)` `RECORDSIZE(50 50)` [app/jcl/XREFFILE.jcl:39-52], CUSTDATA `KEYS(9 0)`
`RECORDSIZE(500 500)` [app/jcl/CUSTFILE.jcl:46-59], TRANSACT `KEYS(16 0)`
`RECORDSIZE(350 350)` [app/jcl/TRANFILE.jcl:49-62], TCATBALF `KEYS(17 0)`
`RECORDSIZE(50 50)` [app/jcl/TCATBALF.jcl:36-45], TRANTYPE `KEYS(2 0)`
[app/jcl/TRANTYPE.jcl:36-45], TRANCATG `KEYS(6 0)` [app/jcl/TRANCATG.jcl:36-45],
DISCGRP `KEYS(16 0)` [app/jcl/DISCGRP.jcl:33-49], USRSEC `KEYS(8,0)`
`RECORDSIZE(80,80)` [app/jcl/DUSRSECJ.jcl:62-73]. ●

Non-unique alternate indexes (each permitting the "many" side of a one-to-many
edge): CARDXREF AIX on account id [app/jcl/XREFFILE.jcl:72-82], CARDDATA AIX on
account id [app/jcl/CARDFILE.jcl:83-92], TRANSACT AIX on processed timestamp
`KEYS(26 304)` `NONUNIQUEKEY` [app/jcl/TRANFILE.jcl:82-91]. ●

## 3. Entity catalog (verbatim names preserved)

| Entity | Record (verbatim) | Layout owner | Dataset / store | Key | Anchor |
|---|---|---|---|---|---|
| ACCOUNT | `ACCOUNT-RECORD` | `CVACT01Y` (RECLN 300) | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` | `ACCT-ID` | [app/cpy/CVACT01Y.cpy:4] [app/jcl/ACCTFILE.jcl:36-45] |
| CARD | `CARD-RECORD` | `CVACT02Y` (RECLN 150) | `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS` | `CARD-NUM` | [app/cpy/CVACT02Y.cpy:4] [app/jcl/CARDFILE.jcl:50-63] |
| CARD_XREF | `CARD-XREF-RECORD` | `CVACT03Y` (RECLN 50) | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` | `XREF-CARD-NUM` | [app/cpy/CVACT03Y.cpy:4] [app/jcl/XREFFILE.jcl:39-52] |
| CUSTOMER | `CUSTOMER-RECORD` | `CVCUS01Y` (RECLN 500) | `AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS` | `CUST-ID` | [app/cpy/CVCUS01Y.cpy:4] [app/jcl/CUSTFILE.jcl:46-59] |
| TRANSACTION | `TRAN-RECORD` | `CVTRA05Y` (RECLN 350) | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | `TRAN-ID` | [app/cpy/CVTRA05Y.cpy:4] [app/jcl/TRANFILE.jcl:49-62] |
| DAILY_TRANSACTION | `DALYTRAN-RECORD` | `CVTRA06Y` (RECLN 350) | `AWS.M2.CARDDEMO.DALYTRAN.PS` (sequential staging) | — (sequential) | [app/cpy/CVTRA06Y.cpy:4] [app/jcl/POSTTRAN.jcl:30-31] |
| REJECT | `REJECT-RECORD` (350+80) | declared in `CBTRN02C` | `AWS.M2.CARDDEMO.DALYREJS(+1)` GDG, `LRECL=430` | — (sequential) | [app/cbl/CBTRN02C.cbl:176-182] [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:24-28] |
| TRAN_CAT_BAL | `TRAN-CAT-BAL-RECORD` | `CVTRA01Y` (RECLN 50) | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | `TRAN-CAT-KEY` (acct, type, cat) | [app/cpy/CVTRA01Y.cpy:4-8] [app/jcl/TCATBALF.jcl:36-45] |
| DISC_GROUP | `DIS-GROUP-RECORD` | `CVTRA02Y` (RECLN 50) | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` | `DIS-GROUP-KEY` (group, type, cat) | [app/cpy/CVTRA02Y.cpy:4-8] [app/jcl/DISCGRP.jcl:33-49] |
| TRAN_TYPE | `TRAN-TYPE-RECORD` | `CVTRA03Y` (RECLN 60) | `AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS` | `TRAN-TYPE` | [app/cpy/CVTRA03Y.cpy:4] [app/jcl/TRANTYPE.jcl:36-45] |
| TRAN_CAT | `TRAN-CAT-RECORD` | `CVTRA04Y` (RECLN 60) | `AWS.M2.CARDDEMO.TRANCATG.VSAM.KSDS` | `TRAN-CAT-KEY` (type, cat) | [app/cpy/CVTRA04Y.cpy:4-8] [app/jcl/TRANCATG.jcl:36-45] |
| SEC_USER | `SEC-USER-DATA` | `CSUSR01Y` (80 bytes) | `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` | `SEC-USR-ID` | [app/cpy/CSUSR01Y.cpy:17] [app/jcl/DUSRSECJ.jcl:62-73] |
| TRANSACTION_TYPE | `CARDDEMO.TRANSACTION_TYPE` | DCLGEN `DCLTRTYP` | DB2 table | `TR_TYPE` (natural; no PK declared in the DCLGEN read) | [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:28-31] |
| TRANSACTION_TYPE_CATEGORY | `CARDDEMO.TRANSACTION_TYPE_CATEGORY` | DCLGEN `DCLTRCAT` | DB2 table | (`TRC_TYPE_CODE`, `TRC_TYPE_CATEGORY`) natural; no PK declared | [app/app-transaction-type-db2/dcl/DCLTRCAT.dcl:28-32] |
| AUTHFRDS | `CARDDEMO.AUTHFRDS` | DDL `AUTHFRDS` | DB2 table | `PRIMARY KEY(CARD_NUM, AUTH_TS)` | [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:1-28] |
| PAUTSUM0 | segment `PAUTSUM0` (root, 100 bytes) | IMS DBD `DBPAUTP0` (HIDAM/VSAM) | `OEM.IMS.IMSP.PAUTHDB` (DD `DDPAUTP0`) | `ACCNTID` packed | [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:18] [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:28-31] [app/app-authorization-ims-db2-mq/jcl/UNLDPADB.JCL:58] |
| PAUTDTL1 | segment `PAUTDTL1` (child, 200 bytes) | IMS DBD `DBPAUTP0` | same IMS database | `PAUT9CTS` | [app/app-authorization-ims-db2-mq/ims/DBPAUTP0.dbd:36-37] |
| EXPORT_RECORD | `EXPORT-RECORD` (500 bytes) | `CVEXPORT` | `AWS.M2.CARDDEMO.EXPORT.DATA.PS` (multi-record-type envelope; payloads `EXPORT-CUSTOMER-DATA`, `EXPORT-ACCOUNT-DATA`, `EXPORT-TRANSACTION-DATA`, `EXPORT-CARD-XREF-DATA`, `EXPORT-CARD-DATA` all `REDEFINES EXPORT-RECORD-DATA`) | — (sequential) | [app/cpy/CVEXPORT.cpy:9-19] [app/cpy/CVEXPORT.cpy:24-100] [app/cbl/CBEXPORT.cbl:75-96] |
| TRNX | `TRNX-RECORD` | `COSTM01` ("Transaction altered Layout for use in reporting") | statement file (`STMT-FILE`) read by `CBSTM03A` | `TRNX-KEY` (card, id) | [app/cpy/COSTM01.CPY:20-36] [app/cbl/CBSTM03A.CBL:39-40] [app/cbl/CBSTM03A.CBL:51] |

Duplicate-layout note: `CUSTOMER-RECORD` is declared twice — `CVCUS01Y`
[app/cpy/CVCUS01Y.cpy:4-23] and `CUSTREC.cpy` [app/cpy/CUSTREC.cpy:4-23] — with one
field-name drift (`CUST-DOB-YYYY-MM-DD` [app/cpy/CVCUS01Y.cpy:19] vs
`CUST-DOB-YYYYMMDD` [app/cpy/CUSTREC.cpy:19]); the statements program copies the
`CUSTREC` variant [app/cbl/CBSTM03A.CBL:55]. Both name the same persisted customer
row. ◐

## 4. Integrity model notes

- **No declared foreign keys anywhere.** The VSAM masters are independent clusters;
  cross-references are by value only, and integrity is enforced procedurally at
  runtime: the posting engine rejects transactions whose card is absent from the
  xref (reason `100`) or whose account is missing (reason `101`) [app/cbl/CBTRN02C.cbl:380-399],
  while the interest run abends outright on an orphan balance row or a missing
  xref row [app/cbl/CBACT04C.cbl:372-413]. ●
- **Composite-key aggregates.** `TRAN-CAT-BAL` and `DIS-GROUP` are keyed composites
  (17-byte and 16-byte keys), not join tables: the account/type/category
  relationships are embedded in the key bytes [app/cpy/CVTRA01Y.cpy:5-8]
  [app/cpy/CVTRA02Y.cpy:5-8]. ●
- **The transaction master stores no account id.** `TRAN-RECORD` carries
  `TRAN-CARD-NUM` only [app/cpy/CVTRA05Y.cpy:15]; the account association exists
  only through the xref resolution performed at posting/validation time
  [app/cbl/CBTRN02C.cbl:390-399]. Report/account views re-resolve it — e.g. the
  report line's account id field `TRAN-REPORT-ACCOUNT-ID` [app/cpy/CVTRA07Y.cpy:18]
  and the statement record's card-based key [app/cpy/COSTM01.CPY:21-23]. ●
- **Cross-check (reconciliation).** TCATBALF's cluster key is `KEYS(17 0)`
  [app/jcl/TCATBALF.jcl:40], matching `TRANCAT-ACCT-ID` 9(11) + `TRANCAT-TYPE-CD`
  X(02) + `TRANCAT-CD` 9(04) = 17 bytes [app/cpy/CVTRA01Y.cpy:6-8]; the
  transaction-posting data-dictionary's remark that this key is "16 bytes" is an
  arithmetic slip in that artifact — the diagram and table here use the
  cluster-declared length. ●
- **Merchant is not an entity.** Merchant attributes
  (`TRAN-MERCHANT-ID/NAME/CITY/ZIP`) are embedded in the transaction record
  [app/cpy/CVTRA05Y.cpy:11-14]; no merchant master exists in the corpus. ●

## 5. Gaps

- ○ Row-level correspondence between DB2 `AUTHFRDS` and the IMS
  `PAUTSUM0`/`PAUTDTL1` hierarchy (R23): the load/unload utilities exist
  [app/app-authorization-ims-db2-mq/jcl/UNLDPADB.JCL:38-58], but which is the
  system of record and whether the populations match was not established from
  the sources read.
- ○ Whether `CARD-NUM` values in `AUTHFRDS`/IMS correspond to rows in the
  CARDDATA/CARDXREF masters: the authorization unit stores card numbers by value
  with no reference to the VSAM files [app/app-authorization-ims-db2-mq/ddl/AUTHFRDS.ddl:2].
- ○ Primary keys of the DB2 `TRANSACTION_TYPE`/`TRANSACTION_TYPE_CATEGORY` tables:
  the DCLGEN declarations read list columns only [app/app-transaction-type-db2/dcl/DCLTRTYP.dcl:28-31];
  the CREATE TABLE DDL lives in files outside this lens's reading.
