# Entity Relationship Diagram — CardDemo

Derived from the data dictionaries and the canonical entity dictionary.
Cardinalities are anchored where the code enforces or assumes them; `◐`
marks inferred relationships.

```mermaid
erDiagram
    SEC_USER_DATA ||--o{ CARDDEMO_COMMAREA : "populates on sign-on"
    ACCOUNT_RECORD ||--o{ TRAN_CAT_BAL_RECORD : "has category balances"
    ACCOUNT_RECORD ||--|| CARD_XREF_RECORD : "mapped by card cross-ref"
    ACCOUNT_RECORD ||--o{ TRAN_RECORD : "has posted transactions"
    DIS_GROUP_RECORD ||--o{ TRAN_CAT_BAL_RECORD : "provides interest rate for"
    DALYTRAN_RECORD ||--o| TRAN_RECORD : "posted as"
    DALYTRAN_RECORD ||--o| REJECT_RECORD : "rejected as"
    TRAN_CAT_BAL_RECORD }o--|| TRAN_RECORD : "balance updated by posting"
    CARD_XREF_RECORD ||--o{ DALYTRAN_RECORD : "resolves card number for"

    SEC_USER_DATA {
        string SEC_USR_ID PK "PIC X(08)"
        string SEC_USR_FNAME "PIC X(20)"
        string SEC_USR_LNAME "PIC X(20)"
        string SEC_USR_PWD "PIC X(08) clear text"
        string SEC_USR_TYPE "PIC X(01) A=admin U=user"
    }

    CARDDEMO_COMMAREA {
        string CDEMO_FROM_TRANID "PIC X(04)"
        string CDEMO_FROM_PROGRAM "PIC X(08)"
        string CDEMO_USER_ID "PIC X(08)"
        string CDEMO_USER_TYPE "PIC X(01)"
        number CDEMO_PGM_CONTEXT "PIC 9(01) 0=enter 1=reenter"
        number CDEMO_CUST_ID "PIC 9(09)"
        number CDEMO_ACCT_ID "PIC 9(11)"
        number CDEMO_CARD_NUM "PIC 9(16)"
    }

    ACCOUNT_RECORD {
        number ACCT_ID PK "PIC 9(11)"
        string ACCT_ACTIVE_STATUS "PIC X(01)"
        decimal ACCT_CURR_BAL "PIC S9(10)V99"
        decimal ACCT_CREDIT_LIMIT "PIC S9(10)V99"
        decimal ACCT_CASH_CREDIT_LIMIT "PIC S9(10)V99"
        string ACCT_OPEN_DATE "PIC X(10)"
        string ACCT_EXPIRAION_DATE "PIC X(10) sic"
        string ACCT_REISSUE_DATE "PIC X(10)"
        decimal ACCT_CURR_CYC_CREDIT "PIC S9(10)V99"
        decimal ACCT_CURR_CYC_DEBIT "PIC S9(10)V99"
        string ACCT_ADDR_ZIP "PIC X(10)"
        string ACCT_GROUP_ID "PIC X(10)"
    }

    CARD_XREF_RECORD {
        string XREF_CARD_NUM PK "PIC X(16)"
        number XREF_CUST_ID "PIC 9(09)"
        number XREF_ACCT_ID "PIC 9(11) alternate key"
    }

    TRAN_CAT_BAL_RECORD {
        number TRANCAT_ACCT_ID PK "PIC 9(11) key part 1"
        string TRANCAT_TYPE_CD PK "PIC X(02) key part 2"
        number TRANCAT_CD PK "PIC 9(04) key part 3"
        decimal TRAN_CAT_BAL "PIC S9(09)V99"
    }

    DIS_GROUP_RECORD {
        string DIS_ACCT_GROUP_ID PK "PIC X(10) key part 1"
        string DIS_TRAN_TYPE_CD PK "PIC X(02) key part 2"
        number DIS_TRAN_CAT_CD PK "PIC 9(04) key part 3"
        decimal DIS_INT_RATE "PIC S9(04)V99 annual APR"
    }

    DALYTRAN_RECORD {
        string DALYTRAN_ID PK "PIC X(16)"
        string DALYTRAN_TYPE_CD "PIC X(02)"
        number DALYTRAN_CAT_CD "PIC 9(04)"
        string DALYTRAN_SOURCE "PIC X(10)"
        string DALYTRAN_DESC "PIC X(100)"
        decimal DALYTRAN_AMT "PIC S9(09)V99"
        number DALYTRAN_MERCHANT_ID "PIC 9(09)"
        string DALYTRAN_MERCHANT_NAME "PIC X(50)"
        string DALYTRAN_MERCHANT_CITY "PIC X(50)"
        string DALYTRAN_MERCHANT_ZIP "PIC X(10)"
        string DALYTRAN_CARD_NUM "PIC X(16)"
        string DALYTRAN_ORIG_TS "PIC X(26)"
        string DALYTRAN_PROC_TS "PIC X(26)"
    }

    TRAN_RECORD {
        string TRAN_ID PK "PIC X(16)"
        string TRAN_TYPE_CD "PIC X(02)"
        number TRAN_CAT_CD "PIC 9(04)"
        string TRAN_SOURCE "PIC X(10)"
        string TRAN_DESC "PIC X(100)"
        decimal TRAN_AMT "PIC S9(09)V99"
        number TRAN_MERCHANT_ID "PIC 9(09)"
        string TRAN_MERCHANT_NAME "PIC X(50)"
        string TRAN_MERCHANT_CITY "PIC X(50)"
        string TRAN_MERCHANT_ZIP "PIC X(10)"
        string TRAN_CARD_NUM "PIC X(16)"
        string TRAN_ORIG_TS "PIC X(26)"
        string TRAN_PROC_TS "PIC X(26)"
    }

    REJECT_RECORD {
        string REJECT_TRAN_DATA "PIC X(350) original DALYTRAN"
        number WS_VALIDATION_FAIL_REASON "PIC 9(04) 100 101 102 103 109"
        string WS_VALIDATION_FAIL_REASON_DESC "PIC X(76)"
    }
```

## Relationship anchors

### SEC_USER_DATA → CARDDEMO_COMMAREA

- `COSGN00C` reads `SEC-USER-DATA` from `USRSEC`, validates the
  password, and populates `CDEMO-USER-ID` and `CDEMO-USER-TYPE` in the
  commarea. ● [app/cbl/COSGN00C.cbl:211-228]. One user → many
  sign-on sessions (commarea is per-session). ◐

### ACCOUNT_RECORD → TRAN_CAT_BAL_RECORD

- `CBACT04C` reads `TCATBALF` sequentially; records are grouped by
  `TRANCAT-ACCT-ID`. At each account break, it looks up the
  `ACCOUNT-RECORD` by `FD-ACCT-ID` = `TRANCAT-ACCT-ID`. ●
  [app/cbl/CBACT04C.cbl:194-203]. One account → many category
  balances (one per type-code × category-code combination). ●
  [app/cpy/CVTRA01Y.cpy:5-8] (composite key with ACCT-ID as first
  component).

### ACCOUNT_RECORD → CARD_XREF_RECORD

- `CBACT04C` reads `XREF-FILE` by alternate key `FD-XREF-ACCT-ID` to
  obtain the card number for an account. ●
  [app/cbl/CBACT04C.cbl:204-205, 393-413]. `CBTRN02C` reads
  `XREF-FILE` by `FD-XREF-CARD-NUM` to resolve the account for a
  transaction's card. ● [app/cbl/CBTRN02C.cbl:380-392]. One account →
  one or more cards (cross-reference maps card → account). ◐ (the
  1:1 vs 1:many cardinality is not enforced by the code in-scope; the
  XREF key is card-number, and account-ID is an alternate key that
  could be non-unique).

### DIS_GROUP_RECORD → TRAN_CAT_BAL_RECORD

- `CBACT04C` builds the DISCGRP lookup key from the account's
  `ACCT-GROUP-ID` + the TCATBALF record's `TRANCAT-TYPE-CD` +
  `TRANCAT-CD`, and reads the `DIS-GROUP-RECORD` to get the interest
  rate. ● [app/cbl/CBACT04C.cbl:210-213, 416-420]. One disclosure
  group rate → many category balances (all balances for that
  group/type/category combination use the same rate). ●

### DALYTRAN_RECORD → TRAN_RECORD

- `CBTRN02C` copies all fields from `DALYTRAN-RECORD` to `TRAN-RECORD`
  during posting, adding a generated `TRAN-PROC-TS`. ●
  [app/cbl/CBTRN02C.cbl:425-438]. One daily transaction → one posted
  transaction (if valid) or zero (if rejected). ●

### DALYTRAN_RECORD → REJECT_RECORD

- `CBTRN02C` writes a `REJECT-RECORD` for each transaction that fails
  validation, containing the original `DALYTRAN-RECORD` data (350
  bytes) plus a validation trailer (80 bytes: reason code +
  description). ● [app/cbl/CBTRN02C.cbl:446-465]. One daily
  transaction → one reject record (if invalid). ●

### TRAN_RECORD → TRAN_CAT_BAL_RECORD

- `CBTRN02C` updates `TRAN-CAT-BAL` by adding `DALYTRAN-AMT` for the
  category identified by the transaction's account-ID, type-CD, and
  cat-CD. ● [app/cbl/CBTRN02C.cbl:467-542]. Many transactions → one
  category balance (balance is a running total). ●

### CARD_XREF_RECORD → DALYTRAN_RECORD

- `CBTRN02C` resolves the account for a daily transaction by looking
  up `DALYTRAN-CARD-NUM` in the XREF file. ●
  [app/cbl/CBTRN02C.cbl:380-392]. One card → many daily transactions.
  ●
