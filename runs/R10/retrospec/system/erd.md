# CardDemo - Entity-Relationship view

Glyphs: `●` confirmed · `◐` inferred · `○` gap. Sources: the three unit data dictionaries (`retrospec/units/*/data-dictionary.md`), `retrospec/ledger/canonical.md`, and the copybooks under `app/cpy/` for the out-of-scope entities (graded `◐` where no excavated program reads or writes them).

**Encoding rule for the diagram.** Mermaid `erDiagram` identifiers admit only letters, digits and underscores, so every COBOL name appears in the diagram with `-` replaced by `_` (mechanical, reversible). The **verbatim** COBOL names and native `PIC` clauses are in the attribute tables below; the diagram type token is a coarse class (`string`, `numeric`, `decimal`, `date`, `timestamp`) and the exact `PIC` is carried in the trailing comment.

There is no referential integrity engine: every "relationship" below is either a program `READ` by key / alternate key, an IDCAMS AIX definition, or an inference from matching key layouts.

## Diagram

```mermaid
erDiagram
    CUSTOMER_RECORD {
        numeric CUST_ID PK "PIC 9(09)"
        string CUST_FIRST_NAME "PIC X(25)"
        string CUST_LAST_NAME "PIC X(25)"
        numeric CUST_SSN "PIC 9(09)"
        date CUST_DOB_YYYY_MM_DD "PIC X(10)"
        numeric CUST_FICO_CREDIT_SCORE "PIC 9(03)"
    }
    ACCOUNT_RECORD {
        numeric ACCT_ID PK "PIC 9(11)"
        string ACCT_ACTIVE_STATUS "PIC X(01)"
        decimal ACCT_CURR_BAL "PIC S9(10)V99"
        decimal ACCT_CREDIT_LIMIT "PIC S9(10)V99"
        decimal ACCT_CASH_CREDIT_LIMIT "PIC S9(10)V99"
        date ACCT_OPEN_DATE "PIC X(10)"
        date ACCT_EXPIRAION_DATE "PIC X(10) typo verbatim"
        date ACCT_REISSUE_DATE "PIC X(10)"
        decimal ACCT_CURR_CYC_CREDIT "PIC S9(10)V99"
        decimal ACCT_CURR_CYC_DEBIT "PIC S9(10)V99"
        string ACCT_ADDR_ZIP "PIC X(10)"
        string ACCT_GROUP_ID FK "PIC X(10) disclosure group"
    }
    CARD_RECORD {
        string CARD_NUM PK "PIC X(16)"
        numeric CARD_ACCT_ID FK "PIC 9(11) AIX KEYS 11 16"
        numeric CARD_CVV_CD "PIC 9(03)"
        string CARD_EMBOSSED_NAME "PIC X(50)"
        date CARD_EXPIRAION_DATE "PIC X(10) typo verbatim"
        string CARD_ACTIVE_STATUS "PIC X(01)"
    }
    CARD_XREF_RECORD {
        string XREF_CARD_NUM PK "PIC X(16)"
        numeric XREF_CUST_ID FK "PIC 9(09)"
        numeric XREF_ACCT_ID FK "PIC 9(11) AIX KEYS 11 25"
    }
    TRAN_RECORD {
        string TRAN_ID PK "PIC X(16)"
        string TRAN_TYPE_CD FK "PIC X(02)"
        numeric TRAN_CAT_CD FK "PIC 9(04)"
        string TRAN_SOURCE "PIC X(10)"
        string TRAN_DESC "PIC X(100)"
        decimal TRAN_AMT "PIC S9(09)V99"
        numeric TRAN_MERCHANT_ID "PIC 9(09)"
        string TRAN_MERCHANT_NAME "PIC X(50)"
        string TRAN_MERCHANT_CITY "PIC X(50)"
        string TRAN_MERCHANT_ZIP "PIC X(10)"
        string TRAN_CARD_NUM FK "PIC X(16)"
        timestamp TRAN_ORIG_TS "PIC X(26)"
        timestamp TRAN_PROC_TS "PIC X(26) AIX KEYS 26 304"
    }
    DALYTRAN_RECORD {
        string DALYTRAN_ID PK "PIC X(16)"
        string DALYTRAN_TYPE_CD "PIC X(02)"
        numeric DALYTRAN_CAT_CD "PIC 9(04)"
        string DALYTRAN_SOURCE "PIC X(10)"
        string DALYTRAN_DESC "PIC X(100)"
        decimal DALYTRAN_AMT "PIC S9(09)V99"
        numeric DALYTRAN_MERCHANT_ID "PIC 9(09)"
        string DALYTRAN_CARD_NUM FK "PIC X(16)"
        timestamp DALYTRAN_ORIG_TS "PIC X(26)"
        timestamp DALYTRAN_PROC_TS "PIC X(26) not used"
    }
    REJECT_RECORD {
        string REJECT_TRAN_DATA "PIC X(350) the DALYTRAN record"
        numeric WS_VALIDATION_FAIL_REASON "PIC 9(04) 100 101 102 103"
        string WS_VALIDATION_FAIL_REASON_DESC "PIC X(76)"
    }
    TRAN_CAT_BAL_RECORD {
        numeric TRANCAT_ACCT_ID PK "PIC 9(11)"
        string TRANCAT_TYPE_CD PK "PIC X(02)"
        numeric TRANCAT_CD PK "PIC 9(04)"
        decimal TRAN_CAT_BAL "PIC S9(09)V99"
    }
    TRAN_TYPE_RECORD {
        string TRAN_TYPE PK "PIC X(02)"
        string TRAN_TYPE_DESC "PIC X(50)"
    }
    TRAN_CAT_RECORD {
        string TRAN_TYPE_CD PK "PIC X(02)"
        numeric TRAN_CAT_CD PK "PIC 9(04)"
        string TRAN_CAT_TYPE_DESC "PIC X(50)"
    }
    DIS_GROUP_RECORD {
        string DIS_ACCT_GROUP_ID PK "PIC X(10) DEFAULT is the fallback row"
        string DIS_TRAN_TYPE_CD PK "PIC X(02)"
        numeric DIS_TRAN_CAT_CD PK "PIC 9(04)"
        decimal DIS_INT_RATE "PIC S9(04)V99 annual percent"
    }
    SEC_USER_DATA {
        string SEC_USR_ID PK "PIC X(08)"
        string SEC_USR_FNAME "PIC X(20)"
        string SEC_USR_LNAME "PIC X(20)"
        string SEC_USR_PWD "PIC X(08) clear text"
        string SEC_USR_TYPE "PIC X(01) A or U"
    }
    CUSTOMER_RECORD ||--o{ CARD_XREF_RECORD : "XREF-CUST-ID"
    ACCOUNT_RECORD ||--o{ CARD_XREF_RECORD : "XREF-ACCT-ID via AIX"
    ACCOUNT_RECORD ||--o{ CARD_RECORD : "CARD-ACCT-ID via AIX"
    CARD_RECORD ||--o| CARD_XREF_RECORD : "same 16-byte card number"
    CARD_XREF_RECORD ||--o{ TRAN_RECORD : "TRAN-CARD-NUM resolved to account"
    DALYTRAN_RECORD ||--o| TRAN_RECORD : "posted copy field for field"
    DALYTRAN_RECORD ||--o| REJECT_RECORD : "rejected with one reason"
    ACCOUNT_RECORD ||--o{ TRAN_CAT_BAL_RECORD : "TRANCAT-ACCT-ID"
    TRAN_CAT_RECORD ||--o{ TRAN_CAT_BAL_RECORD : "type and category codes"
    TRAN_TYPE_RECORD ||--o{ TRAN_CAT_RECORD : "TRAN-TYPE-CD"
    TRAN_TYPE_RECORD ||--o{ TRAN_RECORD : "TRAN-TYPE-CD"
    DIS_GROUP_RECORD }o--o| ACCOUNT_RECORD : "ACCT-GROUP-ID with DEFAULT fallback"
    TRAN_CAT_RECORD ||--o{ DIS_GROUP_RECORD : "type and category codes"
    TRAN_CAT_BAL_RECORD ||--o{ TRAN_RECORD : "interest transaction per balance row"
```

## Entities, verbatim layouts and physical stores

| Entity (copybook) | Verbatim fields and PIC (key first) | Physical store | Grade / anchor |
|---|---|---|---|
| `ACCOUNT-RECORD` (`CVACT01Y`, "RECLN 300") | `ACCT-ID PIC 9(11)`, `ACCT-ACTIVE-STATUS PIC X(01)`, `ACCT-CURR-BAL PIC S9(10)V99`, `ACCT-CREDIT-LIMIT PIC S9(10)V99`, `ACCT-CASH-CREDIT-LIMIT PIC S9(10)V99`, `ACCT-OPEN-DATE PIC X(10)`, `ACCT-EXPIRAION-DATE PIC X(10)`, `ACCT-REISSUE-DATE PIC X(10)`, `ACCT-CURR-CYC-CREDIT PIC S9(10)V99`, `ACCT-CURR-CYC-DEBIT PIC S9(10)V99`, `ACCT-ADDR-ZIP PIC X(10)`, `ACCT-GROUP-ID PIC X(10)`, `FILLER PIC X(178)` | `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` `KEYS(11 0) RECORDSIZE(300 300)`; CICS `ACCTDAT` | ● [app/cpy/CVACT01Y.cpy:4-17] [app/jcl/ACCTFILE.jcl:36-42] [app/csd/CARDDEMO.CSD:1-2] |
| `CUSTOMER-RECORD` (`CVCUS01Y`, "RECLN 500") | `CUST-ID PIC 9(09)`, `CUST-FIRST-NAME PIC X(25)`, `CUST-MIDDLE-NAME PIC X(25)`, `CUST-LAST-NAME PIC X(25)`, `CUST-ADDR-LINE-1..3 PIC X(50)`, `CUST-ADDR-STATE-CD PIC X(02)`, `CUST-ADDR-COUNTRY-CD PIC X(03)`, `CUST-ADDR-ZIP PIC X(10)`, `CUST-PHONE-NUM-1..2 PIC X(15)`, `CUST-SSN PIC 9(09)`, `CUST-GOVT-ISSUED-ID PIC X(20)`, `CUST-DOB-YYYY-MM-DD PIC X(10)`, `CUST-EFT-ACCOUNT-ID PIC X(10)`, `CUST-PRI-CARD-HOLDER-IND PIC X(01)`, `CUST-FICO-CREDIT-SCORE PIC 9(03)`, `FILLER PIC X(168)` | `AWS.M2.CARDDEMO.CUSTDATA.VSAM.KSDS` `KEYS(9 0) RECORDSIZE(500 500)`; CICS `CUSTDAT` | ◐ layout ● [app/cpy/CVCUS01Y.cpy:4-23] [app/jcl/CUSTFILE.jcl:46-52] [app/csd/CARDDEMO.CSD:50-52]; no excavated program reads it (`CBTRN01C` copies the copybook, never reads the file [app/cbl/CBTRN01C.cbl:273]) |
| `CARD-RECORD` (`CVACT02Y`, "RECLN 150") | `CARD-NUM PIC X(16)`, `CARD-ACCT-ID PIC 9(11)`, `CARD-CVV-CD PIC 9(03)`, `CARD-EMBOSSED-NAME PIC X(50)`, `CARD-EXPIRAION-DATE PIC X(10)`, `CARD-ACTIVE-STATUS PIC X(01)`, `FILLER PIC X(59)` | `AWS.M2.CARDDEMO.CARDDATA.VSAM.KSDS` `KEYS(16 0) RECORDSIZE(150 150)` + AIX `KEYS(11 16) NONUNIQUEKEY`; CICS `CARDDAT`, `CARDAIX` | ◐ layout ● [app/cpy/CVACT02Y.cpy:4-11] [app/jcl/CARDFILE.jcl:50-56] [app/jcl/CARDFILE.jcl:83-88] [app/csd/CARDDEMO.CSD:13-14] [app/csd/CARDDEMO.CSD:25-26]; not read by any excavated program (posting never checks card status, A-TRP-10) |
| `CARD-XREF-RECORD` (`CVACT03Y`, "RECLN 50") | `XREF-CARD-NUM PIC X(16)`, `XREF-CUST-ID PIC 9(09)`, `XREF-ACCT-ID PIC 9(11)`, `FILLER PIC X(14)` | `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS` `KEYS(16 0) RECORDSIZE(50 50)` + AIX `KEYS(11,25) NONUNIQUEKEY UPGRADE` + PATH; CICS `CCXREF`, `CXACAIX` | ● [app/cpy/CVACT03Y.cpy:4-8] [app/jcl/XREFFILE.jcl:39-45] [app/jcl/XREFFILE.jcl:72-77] [app/csd/CARDDEMO.CSD:37-39] [app/csd/CARDDEMO.CSD:63-65] |
| `TRAN-RECORD` (`CVTRA05Y`, "RECLN = 350") | `TRAN-ID PIC X(16)`, `TRAN-TYPE-CD PIC X(02)`, `TRAN-CAT-CD PIC 9(04)`, `TRAN-SOURCE PIC X(10)`, `TRAN-DESC PIC X(100)`, `TRAN-AMT PIC S9(09)V99`, `TRAN-MERCHANT-ID PIC 9(09)`, `TRAN-MERCHANT-NAME PIC X(50)`, `TRAN-MERCHANT-CITY PIC X(50)`, `TRAN-MERCHANT-ZIP PIC X(10)`, `TRAN-CARD-NUM PIC X(16)`, `TRAN-ORIG-TS PIC X(26)`, `TRAN-PROC-TS PIC X(26)`, `FILLER PIC X(20)` | `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` `KEYS(16 0) RECORDSIZE(350 350)` + AIX `KEYS(26 304) NONUNIQUEKEY UPGRADE` on `TRAN-PROC-TS`; CICS `TRANSACT`; also GDGs `SYSTRAN`, `TRANSACT.BKUP`, `TRANSACT.COMBINED`, `TRANSACT.DALY` (LRECL 350) | ● [app/cpy/CVTRA05Y.cpy:4-18] [app/jcl/TRANFILE.jcl:49-62] [app/jcl/TRANFILE.jcl:82-86] [app/csd/CARDDEMO.CSD:76-77] [app/jcl/INTCALC.jcl:37-41] [app/jcl/DEFGDGB.jcl:24-56] |
| `DALYTRAN-RECORD` (`CVTRA06Y`, "RECLN = 350") | `DALYTRAN-ID PIC X(16)`, `DALYTRAN-TYPE-CD PIC X(02)`, `DALYTRAN-CAT-CD PIC 9(04)`, `DALYTRAN-SOURCE PIC X(10)`, `DALYTRAN-DESC PIC X(100)`, `DALYTRAN-AMT PIC S9(09)V99`, `DALYTRAN-MERCHANT-ID PIC 9(09)`, `DALYTRAN-MERCHANT-NAME PIC X(50)`, `DALYTRAN-MERCHANT-CITY PIC X(50)`, `DALYTRAN-MERCHANT-ZIP PIC X(10)`, `DALYTRAN-CARD-NUM PIC X(16)`, `DALYTRAN-ORIG-TS PIC X(26)`, `DALYTRAN-PROC-TS PIC X(26)`, `FILLER PIC X(20)` | `AWS.M2.CARDDEMO.DALYTRAN.PS` (sequential, producer ○) | ● [app/cpy/CVTRA06Y.cpy:4-18] [app/jcl/POSTTRAN.jcl:30-31] |
| Reject record (`CBTRN02C` working storage, 430 bytes) | `REJECT-TRAN-DATA PIC X(350)` + `VALIDATION-TRAILER PIC X(80)` = `WS-VALIDATION-FAIL-REASON PIC 9(04)` + `WS-VALIDATION-FAIL-REASON-DESC PIC X(76)`; reasons `100 'INVALID CARD NUMBER FOUND'`, `101 'ACCOUNT RECORD NOT FOUND'`, `102 'OVERLIMIT TRANSACTION'`, `103 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'` (`109` set but never written) | `AWS.M2.CARDDEMO.DALYREJS(+1)` GDG `LIMIT(5) SCRATCH`, `LRECL=430` | ● [app/cbl/CBTRN02C.cbl:176-182] [app/cbl/CBTRN02C.cbl:385-387] [app/cbl/CBTRN02C.cbl:397-399] [app/cbl/CBTRN02C.cbl:410-412] [app/cbl/CBTRN02C.cbl:417-419] [app/cbl/CBTRN02C.cbl:554-559] [app/jcl/POSTTRAN.jcl:34-38] [app/jcl/DALYREJS.jcl:24-28] |
| `TRAN-CAT-BAL-RECORD` (`CVTRA01Y`, "RECLN = 50") | `TRAN-CAT-KEY` = `TRANCAT-ACCT-ID PIC 9(11)` + `TRANCAT-TYPE-CD PIC X(02)` + `TRANCAT-CD PIC 9(04)`; `TRAN-CAT-BAL PIC S9(09)V99`; `FILLER PIC X(22)` | `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` `KEYS(17 0) RECORDSIZE(50 50)`; no CICS FILE | ● [app/cpy/CVTRA01Y.cpy:4-10] [app/jcl/TCATBALF.jcl:36-42] |
| `TRAN-TYPE-RECORD` (`CVTRA03Y`, "RECLN = 60") | `TRAN-TYPE PIC X(02)`, `TRAN-TYPE-DESC PIC X(50)`, `FILLER PIC X(08)` | `AWS.M2.CARDDEMO.TRANTYPE.VSAM.KSDS` `KEYS(2 0) RECORDSIZE(60 60) SHAREOPTIONS(1 4)`; DB2 mirror `CARDDEMO.TRANSACTION_TYPE` in the extension | ◐ [app/cpy/CVTRA03Y.cpy:4-7] [app/jcl/TRANTYPE.jcl:36-42] [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545]; read only by the out-of-scope report program [app/cbl/CBTRN03C.cbl:39-42] |
| `TRAN-CAT-RECORD` (`CVTRA04Y`, "RECLN = 60") | `TRAN-CAT-KEY` = `TRAN-TYPE-CD PIC X(02)` + `TRAN-CAT-CD PIC 9(04)`; `TRAN-CAT-TYPE-DESC PIC X(50)`; `FILLER PIC X(04)` | `AWS.M2.CARDDEMO.TRANCATG.VSAM.KSDS` `KEYS(6 0) RECORDSIZE(60 60)` | ◐ [app/cpy/CVTRA04Y.cpy:4-9] [app/jcl/TRANCATG.jcl:36-42] |
| `DIS-GROUP-RECORD` (`CVTRA02Y`, "RECLN = 50") | `DIS-GROUP-KEY` = `DIS-ACCT-GROUP-ID PIC X(10)` + `DIS-TRAN-TYPE-CD PIC X(02)` + `DIS-TRAN-CAT-CD PIC 9(04)`; `DIS-INT-RATE PIC S9(04)V99`; `FILLER PIC X(28)`; sample groups `A000000000`, `DEFAULT   `, `ZEROAPR   ` | `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS` `KEYS(16 0) RECORDSIZE(50 50)`; no CICS FILE | ● [app/cpy/CVTRA02Y.cpy:4-10] [app/jcl/DISCGRP.jcl:33-49]; sample values ◐ [app/data/ASCII/discgrp.txt:1-51] |
| `SEC-USER-DATA` (`CSUSR01Y`) | `SEC-USR-ID PIC X(08)`, `SEC-USR-FNAME PIC X(20)`, `SEC-USR-LNAME PIC X(20)`, `SEC-USR-PWD PIC X(08)`, `SEC-USR-TYPE PIC X(01)`, `SEC-USR-FILLER PIC X(23)` | `AWS.M2.CARDDEMO.USRSEC.VSAM.KSDS` `KEYS(8,0) RECORDSIZE(80,80) REUSE`; CICS `USRSEC` | ● [app/cpy/CSUSR01Y.cpy:17-23] [app/jcl/DUSRSECJ.jcl:64-71] [app/csd/CARDDEMO.CSD:88-89] |
| `CARDDEMO-COMMAREA` (`COCOM01Y`) - not persisted | `CDEMO-FROM-TRANID X(04)`, `CDEMO-FROM-PROGRAM X(08)`, `CDEMO-TO-TRANID X(04)`, `CDEMO-TO-PROGRAM X(08)`, `CDEMO-USER-ID X(08)`, `CDEMO-USER-TYPE X(01)` (88 `'A'`/`'U'`), `CDEMO-PGM-CONTEXT 9(01)` (88 `0`/`1`), `CDEMO-CUST-ID 9(09)`, `CDEMO-CUST-FNAME/MNAME/LNAME X(25)`, `CDEMO-ACCT-ID 9(11)`, `CDEMO-ACCT-STATUS X(01)`, `CDEMO-CARD-NUM 9(16)`, `CDEMO-LAST-MAP X(7)`, `CDEMO-LAST-MAPSET X(7)` | CICS commarea only (session), excluded from the diagram | ● [app/cpy/COCOM01Y.cpy:19-44] |

## Relationships and the code that enforces or assumes them

| Relationship | Cardinality as drawn | Evidence | Grade |
|---|---|---|---|
| `CUSTOMER_RECORD` 1 - 0..n `CARD_XREF_RECORD` | one customer, many xref rows | `XREF-CUST-ID PIC 9(09)` matches `CUST-ID PIC 9(09)`; no excavated program reads a customer through it (`CBTRN01C` only displays `XREF-CUST-ID`) [app/cpy/CVACT03Y.cpy:6] [app/cpy/CVCUS01Y.cpy:5] [app/cbl/CBTRN01C.cbl:238] | ◐ |
| `ACCOUNT_RECORD` 1 - 0..n `CARD_XREF_RECORD` | one account, many cards in xref | AIX on `XREF-ACCT-ID` defined `KEYS(11,25) NONUNIQUEKEY` (many permitted) [app/jcl/XREFFILE.jcl:72-77]; posting reads the account by `XREF-ACCT-ID` [app/cbl/CBTRN02C.cbl:393-395]; the interest run reads the xref by alternate key `FD-XREF-ACCT-ID` without `WITH DUPLICATES` and takes the first row [app/cbl/CBACT04C.cbl:36-39] [app/cbl/CBACT04C.cbl:204-205] | ● definition; ◐ that several rows per account exist in data |
| `ACCOUNT_RECORD` 1 - 0..n `CARD_RECORD` | one account, many cards | AIX on `CARD-ACCT-ID` `KEYS(11 16) NONUNIQUEKEY` [app/jcl/CARDFILE.jcl:83-88]; `CARD-ACCT-ID PIC 9(11)` [app/cpy/CVACT02Y.cpy:6] | ● definition (unit out of scope) |
| `CARD_RECORD` 1 - 0..1 `CARD_XREF_RECORD` | same card number as key on both | `CARD-NUM PIC X(16)` and `XREF-CARD-NUM PIC X(16)` are both primary keys `KEYS(16 0)` [app/cpy/CVACT02Y.cpy:5] [app/cpy/CVACT03Y.cpy:5] [app/jcl/CARDFILE.jcl:54] [app/jcl/XREFFILE.jcl:43]; no program in the three units joins them | ◐ |
| `CARD_XREF_RECORD` 1 - 0..n `TRAN_RECORD` | a transaction points to a card, the card resolves to the account | `MOVE DALYTRAN-CARD-NUM TO FD-XREF-CARD-NUM`, `READ XREF-FILE` (reason 100 on miss); `TRAN-CARD-NUM` carried on the master; the transaction record holds **no account id** [app/cbl/CBTRN02C.cbl:380-392] [app/cbl/CBTRN02C.cbl:435] [app/cpy/CVTRA05Y.cpy:4-18] | ● |
| `DALYTRAN_RECORD` 1 - 0..1 `TRAN_RECORD` | each daily record becomes at most one master record | field-for-field MOVEs, `TRAN-ID <- DALYTRAN-ID` [app/cbl/CBTRN02C.cbl:425-436]; identical layouts [app/cpy/CVTRA06Y.cpy:4-18] [app/cpy/CVTRA05Y.cpy:4-18] | ● |
| `DALYTRAN_RECORD` 1 - 0..1 `REJECT_RECORD` | rejected records carry one reason | `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA`, single reason slot (103 overwrites 102) [app/cbl/CBTRN02C.cbl:446-451] [app/cbl/CBTRN02C.cbl:403-420] | ● |
| `ACCOUNT_RECORD` 1 - 0..n `TRAN_CAT_BAL_RECORD` | one balance row per (account, type, category) | key built from `XREF-ACCT-ID`, `DALYTRAN-TYPE-CD`, `DALYTRAN-CAT-CD` and created on miss [app/cbl/CBTRN02C.cbl:467-479] [app/cbl/CBTRN02C.cbl:503-510]; the interest run reads the account by `TRANCAT-ACCT-ID` (miss is fatal) [app/cbl/CBACT04C.cbl:201-203] [app/cbl/CBACT04C.cbl:372-391] | ● |
| `TRAN_CAT_RECORD` 1 - 0..n `TRAN_CAT_BAL_RECORD` | balance rows keyed by a reference (type, category) | same key shape (`X(02)` + `9(04)`) [app/cpy/CVTRA04Y.cpy:6-7] [app/cpy/CVTRA01Y.cpy:7-8]; **not enforced**: posting never opens the reference file and mints rows for any code [app/cbl/CBTRN02C.cbl:28-61] [app/cbl/CBTRN02C.cbl:503-510] (A-TRP-10, Q-016) | ◐ intended, ● not enforced |
| `TRAN_TYPE_RECORD` 1 - 0..n `TRAN_CAT_RECORD` | category key embeds the type code | `TRAN-CAT-KEY` = `TRAN-TYPE-CD` + `TRAN-CAT-CD` [app/cpy/CVTRA04Y.cpy:5-7]; both opened by the report program [app/cbl/CBTRN03C.cbl:39-46] | ◐ |
| `TRAN_TYPE_RECORD` 1 - 0..n `TRAN_RECORD` | transaction carries a type code | `TRAN-TYPE-CD PIC X(02)` [app/cpy/CVTRA05Y.cpy:6]; values written: `'01'` interest [app/cbl/CBACT04C.cbl:482], `'02'` bill payment [app/cbl/COBIL00C.cbl:220]; never validated at posting | ◐ |
| `DIS_GROUP_RECORD` 0..n - 0..1 `ACCOUNT_RECORD` | account optionally names a disclosure group; missing group rows fall back to `DEFAULT` | `MOVE ACCT-GROUP-ID TO FD-DIS-ACCT-GROUP-ID` + `READ DISCGRP-FILE`; on `'23'` `MOVE 'DEFAULT' TO FD-DIS-ACCT-GROUP-ID` and re-read [app/cbl/CBACT04C.cbl:210-213] [app/cbl/CBACT04C.cbl:416-439] | ● |
| `TRAN_CAT_RECORD` 1 - 0..n `DIS_GROUP_RECORD` | rate rows keyed by (type, category) | `DIS-TRAN-TYPE-CD` + `DIS-TRAN-CAT-CD` in the rate key [app/cpy/CVTRA02Y.cpy:7-8]; not validated against the reference file | ◐ |
| `TRAN_CAT_BAL_RECORD` 1 - 0..n `TRAN_RECORD` | each balance row with a non-zero rate yields one interest transaction per run | `IF DIS-INT-RATE NOT = 0 PERFORM 1300-COMPUTE-INTEREST` -> `1300-B-WRITE-TX` per row [app/cbl/CBACT04C.cbl:214-217] [app/cbl/CBACT04C.cbl:462-500] | ● |
| `SEC_USER_DATA` - (none) | standalone | no field of `SEC-USER-DATA` references another entity; `CDEMO-USER-ID` in the commarea is the only carrier [app/cpy/CSUSR01Y.cpy:17-23] [app/cpy/COCOM01Y.cpy:25] | ● |

## Observations that matter for a rewrite

- ● The transaction master has **no account id**; the account is always derived through the card cross-reference, and the interest run attributes the whole account's interest to the first card returned by the alternate index [app/cpy/CVTRA05Y.cpy:4-18] [app/cbl/CBACT04C.cbl:394-395] [app/cbl/CBACT04C.cbl:495] (BR-INT-16).
- ● `TRAN-ID` is the only primary key shared by three generators (verbatim feed id, `PARM` + counter, online last-key + 1) [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBACT04C.cbl:474-480] [app/cbl/COBIL00C.cbl:216-219] (TD-008, ADR-0006).
- ● Reference integrity between transactions / balances and the type-category reference is by convention only; the reference exists twice (VSAM and DB2 extension) [app/jcl/TRANTYPE.jcl:36-42] [app/app-transaction-type-db2/cbl/COTRTUPC.cbl:1544-1545] (TD-015).
- ● Dates are `X(10)` text (`YYYY-MM-DD` assumed), timestamps `X(26)` DB2-style text; the typo `EXPIRAION` is part of two persisted layouts [app/cpy/CVACT01Y.cpy:11] [app/cpy/CVACT02Y.cpy:9] (TD-014).
- ○ Record counts, key distributions and whether multi-card accounts exist in production are not derivable from the source; the sample data under `app/data/` is not evidence of production shape.
