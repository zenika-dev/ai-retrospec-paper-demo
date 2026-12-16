# Entity Relationship Diagram — CardDemo

Built from the data dictionaries of the three in-scope units:
`interest-calculation`, `transaction-posting`, and `authentication-and-session`.
Cardinalities marked with `◐` could not be anchored to enforcing code.

```mermaid
erDiagram
    SEC_USER_DATA ||--o{ CARDDEMO_COMMAREA : "authenticates into"
    ACCOUNT_RECORD ||--o{ TRAN_CAT_BAL_RECORD : "has category balances"
    ACCOUNT_RECORD ||--o{ TRAN_RECORD : "owns posted transactions"
    CARD_XREF_RECORD ||--o{ TRAN_RECORD : "card references transactions"
    CARD_XREF_RECORD ||--o{ ACCOUNT_RECORD : "card maps to account"
    DIS_GROUP_RECORD ||--o{ TRAN_CAT_BAL_RECORD : "rates per type/cat"
    DALYTRAN_RECORD ||--o{ TRAN_RECORD : "posted as"
    DALYTRAN_RECORD ||--o{ REJECT_RECORD : "rejected as"

    SEC_USER_DATA {
        string SEC_USR_ID PK "X(08) — VSAM key"
        string SEC_USR_FNAME "X(20)"
        string SEC_USR_LNAME "X(20)"
        string SEC_USR_PWD "X(08) — clear text"
        string SEC_USR_TYPE "X(01) — A=admin U=user"
    }

    CARDDEMO_COMMAREA {
        string CDEMO_USER_ID "X(08) — from SEC_USR_ID"
        string CDEMO_USER_TYPE "X(01) — from SEC_USR_TYPE"
        string CDEMO_FROM_TRANID "X(04)"
        string CDEMO_FROM_PROGRAM "X(08)"
        string CDEMO_PGM_CONTEXT "9(01) — 0=enter 1=reenter"
    }

    ACCOUNT_RECORD {
        decimal ACCT_ID PK "9(11) — VSAM key"
        string ACCT_ACTIVE_STATUS "X(01)"
        decimal ACCT_CURR_BAL "S9(10)V99"
        decimal ACCT_CREDIT_LIMIT "S9(10)V99"
        decimal ACCT_CASH_CREDIT_LIMIT "S9(10)V99"
        string ACCT_OPEN_DATE "X(10)"
        string ACCT_EXPIRAION_DATE "X(10) — typo preserved"
        string ACCT_REISSUE_DATE "X(10)"
        decimal ACCT_CURR_CYC_CREDIT "S9(10)V99"
        decimal ACCT_CURR_CYC_DEBIT "S9(10)V99)"
        string ACCT_ADDR_ZIP "X(10)"
        string ACCT_GROUP_ID "X(10)"
    }

    CARD_XREF_RECORD {
        string XREF_CARD_NUM PK "X(16) — VSAM key"
        decimal XREF_CUST_ID "9(09)"
        decimal XREF_ACCT_ID "9(11) — alternate key"
    }

    TRAN_CAT_BAL_RECORD {
        decimal TRANCAT_ACCT_ID PK "9(11) — composite key part 1"
        string TRANCAT_TYPE_CD PK "X(02) — composite key part 2"
        decimal TRANCAT_CD PK "9(04) — composite key part 3"
        decimal TRAN_CAT_BAL "S9(09)V99 — running balance"
    }

    TRAN_RECORD {
        string TRAN_ID PK "X(16) — VSAM key KEYS(16 0)"
        string TRAN_TYPE_CD "X(02)"
        decimal TRAN_CAT_CD "9(04)"
        string TRAN_SOURCE "X(10)"
        string TRAN_DESC "X(100)"
        decimal TRAN_AMT "S9(09)V99"
        decimal TRAN_MERCHANT_ID "9(09)"
        string TRAN_MERCHANT_NAME "X(50)"
        string TRAN_MERCHANT_CITY "X(50)"
        string TRAN_MERCHANT_ZIP "X(10)"
        string TRAN_CARD_NUM "X(16)"
        string TRAN_ORIG_TS "X(26)"
        string TRAN_PROC_TS "X(26) — AIX KEYS(26 304)"
    }

    DALYTRAN_RECORD {
        string DALYTRAN_ID "X(16)"
        string DALYTRAN_TYPE_CD "X(02)"
        decimal DALYTRAN_CAT_CD "9(04)"
        string DALYTRAN_SOURCE "X(10)"
        string DALYTRAN_DESC "X(100)"
        decimal DALYTRAN_AMT "S9(09)V99"
        decimal DALYTRAN_MERCHANT_ID "9(09)"
        string DALYTRAN_MERCHANT_NAME "X(50)"
        string DALYTRAN_MERCHANT_CITY "X(50)"
        string DALYTRAN_MERCHANT_ZIP "X(10)"
        string DALYTRAN_CARD_NUM "X(16)"
        string DALYTRAN_ORIG_TS "X(26)"
        string DALYTRAN_PROC_TS "X(26)"
    }

    DIS_GROUP_RECORD {
        string DIS_ACCT_GROUP_ID PK "X(10) — composite key part 1"
        string DIS_TRAN_TYPE_CD PK "X(02) — composite key part 2"
        decimal DIS_TRAN_CAT_CD PK "9(04) — composite key part 3"
        decimal DIS_INT_RATE "S9(04)V99 — overpunch signed"
    }

    REJECT_RECORD {
        string REJECT_TRAN_DATA "X(350) — original feed record"
        decimal WS_VALIDATION_FAIL_REASON "9(04) — reason code"
        string WS_VALIDATION_FAIL_REASON_DESC "X(76) — reason description"
    }
```

## Cardinality evidence

| Relationship | Cardinality | Anchor | Confidence |
|---|---|---|---|
| `SEC_USER_DATA` → `CARDDEMO_COMMAREA` | 1:N (one user, many sessions) | `CDEMO-USER-ID` set from `WS-USER-ID` which comes from `SEC-USR-ID` ● [app/cbl/COSGN00C.cbl:226] | ◐ |
| `ACCOUNT_RECORD` → `TRAN_CAT_BAL_RECORD` | 1:N (one account, many category balances) | `TRANCAT-ACCT-ID` in `TRAN-CAT-BAL-RECORD` is the account id ● [app/cpy/CVTRA01Y.cpy:6] | ● |
| `ACCOUNT_RECORD` → `TRAN_RECORD` | 1:N (one account, many transactions) | `CBTRN02C` posts transactions to accounts; `ACCT-CURR-BAL` updated per post ● [app/cbl/CBTRN02C.cbl:547] | ● |
| `CARD_XREF_RECORD` → `ACCOUNT_RECORD` | 1:1 (one card maps to one account) | `XREF-ACCT-ID` used to look up account ● [app/cpy/CVACT03Y.cpy:7] [app/cbl/CBTRN02C.cbl:394-395] | ◐ |
| `CARD_XREF_RECORD` → `TRAN_RECORD` | 1:N (one card, many transactions) | `TRAN-CARD-NUM` set from `XREF-CARD-NUM` in interest calc ● [app/cbl/CBACT04C.cbl:495] | ● |
| `DIS_GROUP_RECORD` → `TRAN_CAT_BAL_RECORD` | 1:N (one rate group, many category balances) | rate lookup by `ACCT-GROUP-ID` + `TRANCAT-TYPE-CD` + `TRANCAT-CD` ● [app/cbl/CBACT04C.cbl:210-213] | ● |
| `DALYTRAN_RECORD` → `TRAN_RECORD` | 1:1 (one feed record → one posted transaction) | field-by-field MOVE in `2000-POST-TRANSACTION` ● [app/cbl/CBTRN02C.cbl:425-436] | ● |
| `DALYTRAN_RECORD` → `REJECT_RECORD` | 1:1 (one feed record → one reject) | `MOVE DALYTRAN-RECORD TO REJECT-TRAN-DATA` ● [app/cbl/CBTRN02C.cbl:447] | ● |

## Key definitions

- `TRAN-CAT-BAL-RECORD` composite key: (`TRANCAT-ACCT-ID` 9(11),
  `TRANCAT-TYPE-CD` X(02), `TRANCAT-CD` 9(04)) — 17 bytes. ●
  [app/cpy/CVTRA01Y.cpy:5-8]
- `DIS-GROUP-RECORD` composite key: (`DIS-ACCT-GROUP-ID` X(10),
  `DIS-TRAN-TYPE-CD` X(02), `DIS-TRAN-CAT-CD` 9(04)) — 16 bytes,
  IDCAMS `KEYS(16 0)`. ● [app/cpy/CVTRA02Y.cpy:5-8]
  [app/jcl/DISCGRP.jcl:40]
- `TRAN-RECORD` primary key: `TRAN-ID` X(16), base KSDS `KEYS(16 0)`.
  ● [app/cpy/CVTRA05Y.cpy:5] [app/jcl/TRANFILE.jcl:49-62]
- `TRAN-RECORD` alternate key: `TRAN-PROC-TS` X(26), AIX `KEYS(26 304)`,
  `NONUNIQUEKEY`. ● [app/cpy/CVTRA05Y.cpy:17]
  [app/jcl/TRANFILE.jcl:82-91]
- `SEC-USER-DATA` key: `SEC-USR-ID` X(08), VSAM `KEYS(8,0)`. ●
  [app/cpy/CSUSR01Y.cpy:18] [app/jcl/DUSRSECJ.jcl:65]
- `CARD-XREF-RECORD` primary key: `XREF-CARD-NUM` X(16). ●
  [app/cpy/CVACT03Y.cpy:5]
- `CARD-XREF-RECORD` alternate key: `XREF-ACCT-ID` 9(11). ●
  [app/cpy/CVACT03Y.cpy:7] [app/cbl/CBACT04C.cbl:38, 394-395]
- `ACCOUNT-RECORD` key: `ACCT-ID` 9(11). ● [app/cpy/CVACT01Y.cpy:5]
