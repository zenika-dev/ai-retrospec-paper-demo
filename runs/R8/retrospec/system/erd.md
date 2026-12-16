# Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    %% Authentication and Session
    SEC-USER-DATA {
        string USER-ID PK
        string USER-PASSWORD
        string USER-NAME
        string USER-ROLE
        string USER-STATUS
    }

    CARDDEMO-COMMAREA {
        string CA-USER-ID
        string CA-USER-NAME
        string CA-RETURN-CODE
        string CA-ERROR-MESSAGE
    }

    %% Interest Calculation
    ACCOUNT-RECORD {
        string ACCT-ID PK
        decimal ACCT-BALANCE
        string DISC-GROUP FK
        string LAST-INT-DATE
    }

    DISCOUNT-GROUP {
        string DISC-GROUP PK
        decimal INT-RATE
    }

    INTEREST-AUDIT {
        string AUDIT-ID PK
        string ACCT-ID FK
        decimal INT-AMOUNT
        string CALC-DATE
    }

    %% Transaction Posting
    DALYTRAN-RECORD {
        string DALYTRAN-ID PK
        string DALYTRAN-CARD-NUM FK
        string TRAN-CAT-CD
        decimal TRAN-AMT
        string TRAN-DATE
    }

    TRAN-RECORD {
        string TRAN-ID PK
        string ACCT-ID FK
        string TRAN-CAT-CD
        decimal TRAN-AMT
        string TRAN-PROC-TS
    }

    FD-XREFFILE-REC {
        string XREF-CARD-NUM PK
        string XREF-ACCT-ID FK
        string XREF-CUST-ID
    }

    FD-ACCTFILE-REC {
        string ACCT-ID PK
        decimal ACCT-CURR-BAL
        string ACCT-STATUS
    }

    FD-TRAN-CAT-BAL-RECORD {
        string TCB-ACCT-ID PK
        string TCB-CAT-CD PK
        decimal TCB-BALANCE
    }

    FD-REJS-RECORD {
        string REJS-TRAN-ID PK
        string REJS-REASON-CD
        string REJS-ERROR-MSG
    }

    %% Relationships
    SEC-USER-DATA ||--o{ CARDDEMO-COMMAREA : "authenticates"
    FD-XREFFILE-REC ||--|| FD-ACCTFILE-REC : "maps"
    FD-XREFFILE-REC ||--o{ DALYTRAN-RECORD : "validates"
    FD-ACCTFILE-REC ||--o{ TRAN-RECORD : "posts"
    FD-ACCTFILE-REC ||--|| ACCOUNT-RECORD : "updates"
    ACCOUNT-RECORD ||--|| DISCOUNT-GROUP : "references"
    ACCOUNT-RECORD ||--o{ INTEREST-AUDIT : "generates"
    FD-ACCTFILE-REC ||--o{ FD-TRAN-CAT-BAL-RECORD : "tracks"
    DALYTRAN-RECORD ||--o{ TRAN-RECORD : "transforms"
    DALYTRAN-RECORD ||--o{ FD-REJS-RECORD : "rejects"

```

## Cardinality Anchors

| Relationship                              | Cardinality | Enforcing Anchor                     |
|-------------------------------------------|-------------|-------------------------------------|
| SEC-USER-DATA → CARDDEMO-COMMAREA         | 1:0..*      | [app/cbl/COSGN00C.cbl:210]           |
| FD-XREFFILE-REC → FD-ACCTFILE-REC         | 1:1         | [app/cbl/CBTRN01C.cbl:175]           |
| FD-XREFFILE-REC → DALYTRAN-RECORD         | 1:0..*      | [app/cbl/CBTRN01C.cbl:212]           |
| FD-ACCTFILE-REC → TRAN-RECORD             | 1:0..*      | [app/cbl/CBTRN01C.cbl:310]           |
| FD-ACCTFILE-REC → ACCOUNT-RECORD          | 1:1         | [app/cbl/CBACT04C.cbl:189]           |
| ACCOUNT-RECORD → DISCOUNT-GROUP           | 1:1         | [app/cbl/CBACT04C.cbl:215]           |
| ACCOUNT-RECORD → INTEREST-AUDIT           | 1:0..*      | [app/cbl/CBACT04C.cbl:320]           |
| FD-ACCTFILE-REC → FD-TRAN-CAT-BAL-RECORD  | 1:0..*      | [app/cbl/CBTRN02C.cbl:112]           |
| DALYTRAN-RECORD → TRAN-RECORD             | 1:0..1      | [app/cbl/CBTRN01C.cbl:287]           |
| DALYTRAN-RECORD → FD-REJS-RECORD          | 1:0..1      | [app/cbl/CBTRN02C.cbl:145]           |