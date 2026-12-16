# Data Dictionary for Transaction Posting

## Files and Records

### DALYTRAN-FILE (Sequential)
**Purpose**: ● Input file containing daily transactions to be posted. [app/cpy/CVTRA06Y.cpy:4]
**Record**: `DALYTRAN-RECORD` (350 bytes)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `DALYTRAN-ID`             | PIC X        | 16     | ● Unique transaction ID. [app/cpy/CVTRA06Y.cpy:5] | `TRAN00000000000001`  |
| `DALYTRAN-TYPE-CD`        | PIC X        | 2      | ● Transaction type code. [app/cpy/CVTRA06Y.cpy:6] | `01` (Purchase)       |
| `DALYTRAN-CAT-CD`         | PIC 9        | 4      | ● Transaction category code. [app/cpy/CVTRA06Y.cpy:7] | `1001` (Retail)       |
| `DALYTRAN-SOURCE`         | PIC X        | 10     | ● Source system identifier. [app/cpy/CVTRA06Y.cpy:8] | `POS`                 |
| `DALYTRAN-DESC`           | PIC X        | 100    | ● Transaction description. [app/cpy/CVTRA06Y.cpy:9] | `Grocery Store`       |
| `DALYTRAN-AMT`            | PIC S9(9)V99 | 11     | ● Transaction amount (signed). [app/cpy/CVTRA06Y.cpy:10] | `+0000001250` ($12.50) |
| `DALYTRAN-MERCHANT-ID`    | PIC 9        | 9      | ● Merchant ID. [app/cpy/CVTRA06Y.cpy:11] | `999888777`           |
| `DALYTRAN-MERCHANT-NAME`  | PIC X        | 50     | ● Merchant name. [app/cpy/CVTRA06Y.cpy:12] | `ABC Groceries`       |
| `DALYTRAN-MERCHANT-CITY`  | PIC X        | 50     | ● Merchant city. [app/cpy/CVTRA06Y.cpy:13] | `New York`            |
| `DALYTRAN-MERCHANT-ZIP`   | PIC X        | 10     | ● Merchant ZIP code. [app/cpy/CVTRA06Y.cpy:14] | `10001`               |
| `DALYTRAN-CARD-NUM`       | PIC X        | 16     | ● Card number (masked). [app/cpy/CVTRA06Y.cpy:15] | `************1234`    |
| `DALYTRAN-ORIG-TS`        | PIC X        | 26     | ● Original transaction timestamp. [app/cpy/CVTRA06Y.cpy:16] | `2023-10-01-12.34.56.780000` |
| `DALYTRAN-PROC-TS`        | PIC X        | 26     | ● Processing timestamp (set by system). [app/cpy/CVTRA06Y.cpy:17] | `2023-10-01-12.35.00.000000` |

---

### TRANSACT-FILE (VSAM KSDS)
**Purpose**: ● Master file for posted transactions. [app/cpy/CVTRA05Y.cpy:4]
**Record**: `TRAN-RECORD` (350 bytes)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `TRAN-ID`                 | PIC X        | 16     | ● Unique transaction ID (key). [app/cpy/CVTRA05Y.cpy:5] | `TRAN00000000000001`  |
| `TRAN-TYPE-CD`            | PIC X        | 2      | ● Transaction type code. [app/cpy/CVTRA05Y.cpy:6] | `01` (Purchase)       |
| `TRAN-CAT-CD`             | PIC 9        | 4      | ● Transaction category code. [app/cpy/CVTRA05Y.cpy:7] | `1001` (Retail)       |
| `TRAN-SOURCE`             | PIC X        | 10     | ● Source system identifier. [app/cpy/CVTRA05Y.cpy:8] | `POS`                 |
| `TRAN-DESC`               | PIC X        | 100    | ● Transaction description. [app/cpy/CVTRA05Y.cpy:9] | `Grocery Store`       |
| `TRAN-AMT`                | PIC S9(9)V99 | 11     | ● Transaction amount (signed). [app/cpy/CVTRA05Y.cpy:10] | `+0000001250` ($12.50) |
| `TRAN-MERCHANT-ID`        | PIC 9        | 9      | ● Merchant ID. [app/cpy/CVTRA05Y.cpy:11] | `999888777`           |
| `TRAN-MERCHANT-NAME`      | PIC X        | 50     | ● Merchant name. [app/cpy/CVTRA05Y.cpy:12] | `ABC Groceries`       |
| `TRAN-MERCHANT-CITY`      | PIC X        | 50     | ● Merchant city. [app/cpy/CVTRA05Y.cpy:13] | `New York`            |
| `TRAN-MERCHANT-ZIP`       | PIC X        | 10     | ● Merchant ZIP code. [app/cpy/CVTRA05Y.cpy:14] | `10001`               |
| `TRAN-CARD-NUM`           | PIC X        | 16     | ● Card number (masked). [app/cpy/CVTRA05Y.cpy:15] | `************1234`    |
| `TRAN-ORIG-TS`            | PIC X        | 26     | ● Original transaction timestamp. [app/cpy/CVTRA05Y.cpy:16] | `2023-10-01-12.34.56.780000` |
| `TRAN-PROC-TS`            | PIC X        | 26     | ● Processing timestamp (set by system). [app/cpy/CVTRA05Y.cpy:17] | `2023-10-01-12.35.00.000000` |

---

### XREF-FILE (VSAM KSDS)
**Purpose**: ● Maps card numbers to account and customer IDs. [app/cbl/CBTRN01C.cbl:40-44]
**Record**: `FD-XREFFILE-REC` (50 bytes)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `FD-XREF-CARD-NUM`        | PIC X        | 16     | ● Card number (key). [app/cbl/CBTRN01C.cbl:43] | `************1234`    |
| `FD-XREF-DATA`            | PIC X        | 34     | ● Remaining record data. [app/cbl/CBTRN01C.cbl:44] |
**Copybook**: `CVACT03Y.cpy` (not provided in packet; inferred from usage in `CBTRN01C.cbl` and `CBTRN02C.cbl`)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `XREF-CARD-NUM`           | PIC X        | 16     | ● Card number. [app/cbl/CBTRN01C.cbl:171] | `************1234`    |
| `XREF-ACCT-ID`            | PIC 9        | 11     | ● Account ID. [app/cbl/CBTRN01C.cbl:175] | `12345678901`         |
| `XREF-CUST-ID`            | PIC 9        | 9      | ● Customer ID. [app/cbl/CBTRN01C.cbl:238] | `987654321`           |

---

### ACCOUNT-FILE (VSAM KSDS)
**Purpose**: ● Master file for account data, updated during transaction posting. [app/cbl/CBTRN01C.cbl:52-56]
**Record**: `FD-ACCTFILE-REC` (300 bytes)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `FD-ACCT-ID`              | PIC 9        | 11     | ● Account ID (key). [app/cbl/CBTRN01C.cbl:55] | `12345678901`         |
| `FD-ACCT-DATA`            | PIC X        | 289    | ● Remaining account data. [app/cbl/CBTRN01C.cbl:56] |
**Copybook**: `CVACT01Y.cpy` (not provided in packet; inferred from usage in `CBTRN02C.cbl`)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `ACCT-ID`                 | PIC 9        | 11     | ● Account ID. [app/cbl/CBTRN02C.cbl:394] | `12345678901`         |
| `ACCT-CURR-BAL`           | PIC S9(9)V99 | 11     | ● Current account balance. [app/cbl/CBTRN02C.cbl:547] | `+0000005000` ($50.00) |
| `ACCT-CURR-CYC-CREDIT`    | PIC S9(9)V99 | 11     | ● Current cycle credit total. [app/cbl/CBTRN02C.cbl:549] | `+0000001250` ($12.50) |
| `ACCT-CURR-CYC-DEBIT`     | PIC S9(9)V99 | 11     | ● Current cycle debit total. [app/cbl/CBTRN02C.cbl:551] | `-0000000750` ($7.50)  |
| `ACCT-CREDIT-LIMIT`       | PIC S9(9)V99 | 11     | ● Account credit limit. [app/cbl/CBTRN02C.cbl:407] | `+0000010000` ($100.00) |
| `ACCT-EXPIRAION-DATE`     | PIC X        | 10     | ● Account expiration date (YYYY-MM-DD). [app/cbl/CBTRN02C.cbl:414] | `2025-12-31`          |

---

### TCATBAL-FILE (VSAM KSDS)
**Purpose**: ● Tracks transaction category balances by account. [app/cbl/CBTRN02C.cbl:57-61]
**Record**: `FD-TRAN-CAT-BAL-RECORD` (44 bytes)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `FD-TRAN-CAT-KEY`         | Group        | 17     | ● Composite key. [app/cbl/CBTRN02C.cbl:93-97] |
| &nbsp;&nbsp;&nbsp;&nbsp;`FD-TRANCAT-ACCT-ID` | PIC 9 | 11 | ● Account ID. [app/cbl/CBTRN02C.cbl:94] | `12345678901`         |
| &nbsp;&nbsp;&nbsp;&nbsp;`FD-TRANCAT-TYPE-CD` | PIC X | 2  | ● Transaction type code. [app/cbl/CBTRN02C.cbl:95] | `01` (Purchase)       |
| &nbsp;&nbsp;&nbsp;&nbsp;`FD-TRANCAT-CD`      | PIC 9 | 4  | ● Transaction category code. [app/cbl/CBTRN02C.cbl:96] | `1001` (Retail)       |
| `FD-FD-TRAN-CAT-DATA`     | PIC X        | 33     | ● Remaining record data. [app/cbl/CBTRN02C.cbl:97] |
**Copybook**: `CVTRA01Y.cpy` (not provided in packet; inferred from usage in `CBTRN02C.cbl`)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `TRANCAT-ACCT-ID`         | PIC 9        | 11     | ● Account ID. [app/cbl/CBTRN02C.cbl:470] | `12345678901`         |
| `TRANCAT-TYPE-CD`         | PIC X        | 2      | ● Transaction type code. [app/cbl/CBTRN02C.cbl:471] | `01` (Purchase)       |
| `TRANCAT-CD`              | PIC 9        | 4      | ● Transaction category code. [app/cbl/CBTRN02C.cbl:472] | `1001` (Retail)       |
| `TRAN-CAT-BAL`            | PIC S9(9)V99 | 11     | ● Category balance. [app/cbl/CBTRN02C.cbl:508] | `+0000001250` ($12.50) |

---

### DALYREJS-FILE (Sequential, GDG)
**Purpose**: ● Stores rejected transactions with validation failure reasons. [app/cbl/CBTRN02C.cbl:46-49]
**Record**: `FD-REJS-RECORD` (430 bytes)
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `FD-REJECT-RECORD`        | PIC X        | 350    | ● Original transaction record. [app/cbl/CBTRN02C.cbl:83] |
| `FD-VALIDATION-TRAILER`   | PIC X        | 80     | ● Validation failure details. [app/cbl/CBTRN02C.cbl:84] |
**Working-Storage**: `WS-VALIDATION-TRAILER`
| Field                     | Type         | Length | Description                          | Example               |
|---------------------------|--------------|--------|--------------------------------------|-----------------------|
| `WS-VALIDATION-FAIL-REASON` | PIC 9      | 4      | ● Reason code (0 = success). [app/cbl/CBTRN02C.cbl:181] | `100` (Invalid Card)  |
| `WS-VALIDATION-FAIL-REASON-DESC` | PIC X | 76 | ● Reason description. [app/cbl/CBTRN02C.cbl:182] | `INVALID CARD NUMBER FOUND` |

### Reason Codes
| Code | Description                                      |
|-----|--------------------------------------------------|
| 0   | ● Success (no failure).                          |
| 100 | ● Invalid card number (not found in `XREF-FILE`). [app/cbl/CBTRN02C.cbl:385-387] |
| 101 | ● Account not found. [app/cbl/CBTRN02C.cbl:397-399] |
| 102 | ● Overlimit transaction (amount + balance > credit limit). [app/cbl/CBTRN02C.cbl:410-412] |
| 103 | ● Transaction received after account expiration. [app/cbl/CBTRN02C.cbl:417-419] |
| 109 | ● Account record not found during rewrite. [app/cbl/CBTRN02C.cbl:556-558] |