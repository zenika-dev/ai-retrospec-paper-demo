# Entities in Transaction Posting

## Files
| Entity Name                     | Role                                                                 | Defining Anchor                     |
|----------------------------------|----------------------------------------------------------------------|-------------------------------------|
| `DALYTRAN-FILE`                 | ● Input file containing daily transactions to be posted.            | [app/cpy/CVTRA06Y.cpy:4]            |
| `TRANSACT-FILE`                 | ● Master file for posted transactions (VSAM KSDS).                  | [app/cpy/CVTRA05Y.cpy:4]            |
| `XREF-FILE`                     | ● Maps card numbers to account and customer IDs (VSAM KSDS).        | [app/cbl/CBTRN01C.cbl:40-44]        |
| `ACCOUNT-FILE`                  | ● Master file for account data, updated during posting (VSAM KSDS). | [app/cbl/CBTRN01C.cbl:52-56]        |
| `TCATBAL-FILE`                  | ● Tracks transaction category balances by account (VSAM KSDS).      | [app/cbl/CBTRN02C.cbl:57-61]        |
| `DALYREJS-FILE`                 | ● Stores rejected transactions with validation reasons (GDG).       | [app/cbl/CBTRN02C.cbl:46-49]        |

## Records
| Entity Name                     | Role                                                                 | Defining Anchor                     |
|----------------------------------|----------------------------------------------------------------------|-------------------------------------|
| `DALYTRAN-RECORD`               | ● Record layout for `DALYTRAN-FILE` (350 bytes).                    | [app/cpy/CVTRA06Y.cpy:4]            |
| `TRAN-RECORD`                   | ● Record layout for `TRANSACT-FILE` (350 bytes).                    | [app/cpy/CVTRA05Y.cpy:4]            |
| `FD-XREFFILE-REC`               | ● Record layout for `XREF-FILE` (50 bytes).                         | [app/cbl/CBTRN01C.cbl:76-80]        |
| `FD-ACCTFILE-REC`               | ● Record layout for `ACCOUNT-FILE` (300 bytes).                     | [app/cbl/CBTRN01C.cbl:86-90]        |
| `FD-TRAN-CAT-BAL-RECORD`        | ● Record layout for `TCATBAL-FILE` (44 bytes).                      | [app/cbl/CBTRN02C.cbl:92-97]        |
| `FD-REJS-RECORD`                | ● Record layout for `DALYREJS-FILE` (430 bytes).                    | [app/cbl/CBTRN02C.cbl:82-84]        |

## Key Fields
| Entity Name                     | Role                                                                 | Defining Anchor                     |
|----------------------------------|----------------------------------------------------------------------|-------------------------------------|
| `DALYTRAN-ID`                   | ● Unique transaction ID (16 bytes).                                 | [app/cpy/CVTRA06Y.cpy:5]            |
| `TRAN-ID`                       | ● Unique transaction ID (key for `TRANSACT-FILE`, 16 bytes).        | [app/cpy/CVTRA05Y.cpy:5]            |
| `DALYTRAN-CARD-NUM`             | ● Card number (16 bytes, masked).                                   | [app/cpy/CVTRA06Y.cpy:15]           |
| `XREF-CARD-NUM`                 | ● Card number (key for `XREF-FILE`, 16 bytes).                      | [app/cbl/CBTRN01C.cbl:171]          |
| `XREF-ACCT-ID`                  | ● Account ID (11 bytes).                                             | [app/cbl/CBTRN01C.cbl:175]          |
| `ACCT-ID`                       | ● Account ID (key for `ACCOUNT-FILE`, 11 bytes).                     | [app/cbl/CBTRN01C.cbl:55]           |
| `TRAN-CAT-CD`                   | ● Transaction category code (4 bytes).                              | [app/cpy/CVTRA05Y.cpy:7]            |
| `TRAN-AMT`                      | ● Transaction amount (signed, 11 bytes).                             | [app/cpy/CVTRA05Y.cpy:10]           |
| `ACCT-CURR-BAL`                 | ● Current account balance (signed, 11 bytes).                       | [app/cbl/CBTRN02C.cbl:547]          |
| `TRAN-PROC-TS`                  | ● Processing timestamp (26 bytes, alternate index key).              | [app/cpy/CVTRA05Y.cpy:17]           |