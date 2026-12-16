# Data Dictionary — transaction-posting

## Copybook: CVTRA06Y — Daily Transaction Record (RECLN = 350)

Defining anchor: [app/cpy/CVTRA06Y.cpy:4]

| Field | PIC | Type | Notes | Anchor |
|---|---|---|---|---|
| `DALYTRAN-ID` | X(16) | alpha | Transaction ID | [app/cpy/CVTRA06Y.cpy:5] |
| `DALYTRAN-TYPE-CD` | X(02) | alpha | Transaction type code | [app/cpy/CVTRA06Y.cpy:6] |
| `DALYTRAN-CAT-CD` | 9(04) | numeric | Transaction category code | [app/cpy/CVTRA06Y.cpy:7] |
| `DALYTRAN-SOURCE` | X(10) | alpha | Transaction source | [app/cpy/CVTRA06Y.cpy:8] |
| `DALYTRAN-DESC` | X(100) | alpha | Transaction description | [app/cpy/CVTRA06Y.cpy:9] |
| `DALYTRAN-AMT` | S9(09)V99 | signed numeric | Transaction amount (implied decimal) | [app/cpy/CVTRA06Y.cpy:10] |
| `DALYTRAN-MERCHANT-ID` | 9(09) | numeric | Merchant ID | [app/cpy/CVTRA06Y.cpy:11] |
| `DALYTRAN-MERCHANT-NAME` | X(50) | alpha | Merchant name | [app/cpy/CVTRA06Y.cpy:12] |
| `DALYTRAN-MERCHANT-CITY` | X(50) | alpha | Merchant city | [app/cpy/CVTRA06Y.cpy:13] |
| `DALYTRAN-MERCHANT-ZIP` | X(10) | alpha | Merchant ZIP code | [app/cpy/CVTRA06Y.cpy:14] |
| `DALYTRAN-CARD-NUM` | X(16) | alpha | Card number | [app/cpy/CVTRA06Y.cpy:15] |
| `DALYTRAN-ORIG-TS` | X(26) | alpha | Original timestamp | [app/cpy/CVTRA06Y.cpy:16] |
| `DALYTRAN-PROC-TS` | X(26) | alpha | Processing timestamp | [app/cpy/CVTRA06Y.cpy:17] |
| `FILLER` | X(20) | alpha | Padding to 350 bytes | [app/cpy/CVTRA06Y.cpy:18] |

Parent record: `01 DALYTRAN-RECORD` [app/cpy/CVTRA06Y.cpy:4]

## Copybook: CVTRA05Y — Transaction Record (RECLN = 350)

Defining anchor: [app/cpy/CVTRA05Y.cpy:4]

| Field | PIC | Type | Notes | Anchor |
|---|---|---|---|---|
| `TRAN-ID` | X(16) | alpha | Transaction ID | [app/cpy/CVTRA05Y.cpy:5] |
| `TRAN-TYPE-CD` | X(02) | alpha | Transaction type code | [app/cpy/CVTRA05Y.cpy:6] |
| `TRAN-CAT-CD` | 9(04) | numeric | Transaction category code | [app/cpy/CVTRA05Y.cpy:7] |
| `TRAN-SOURCE` | X(10) | alpha | Transaction source | [app/cpy/CVTRA05Y.cpy:8] |
| `TRAN-DESC` | X(100) | alpha | Transaction description | [app/cpy/CVTRA05Y.cpy:9] |
| `TRAN-AMT` | S9(09)V99 | signed numeric | Transaction amount (implied decimal) | [app/cpy/CVTRA05Y.cpy:10] |
| `TRAN-MERCHANT-ID` | 9(09) | numeric | Merchant ID | [app/cpy/CVTRA05Y.cpy:11] |
| `TRAN-MERCHANT-NAME` | X(50) | alpha | Merchant name | [app/cpy/CVTRA05Y.cpy:12] |
| `TRAN-MERCHANT-CITY` | X(50) | alpha | Merchant city | [app/cpy/CVTRA05Y.cpy:13] |
| `TRAN-MERCHANT-ZIP` | X(10) | alpha | Merchant ZIP code | [app/cpy/CVTRA05Y.cpy:14] |
| `TRAN-CARD-NUM` | X(16) | alpha | Card number | [app/cpy/CVTRA05Y.cpy:15] |
| `TRAN-ORIG-TS` | X(26) | alpha | Original timestamp | [app/cpy/CVTRA05Y.cpy:16] |
| `TRAN-PROC-TS` | X(26) | alpha | Processing timestamp | [app/cpy/CVTRA05Y.cpy:17] |
| `FILLER` | X(20) | alpha | Padding to 350 bytes | [app/cpy/CVTRA05Y.cpy:18] |

Parent record: `01 TRAN-RECORD` [app/cpy/CVTRA05Y.cpy:4]

## Copybook: CVACT03Y — Card Cross-Reference Record (RECLN = 50)

Defining anchor: [app/cpy/CVACT03Y.cpy:4]

| Field | PIC | Type | Notes | Anchor |
|---|---|---|---|---|
| `XREF-CARD-NUM` | X(16) | alpha | Card number (primary key) | [app/cpy/CVACT03Y.cpy:5] |
| `XREF-CUST-ID` | 9(09) | numeric | Customer number | [app/cpy/CVACT03Y.cpy:6] |
| `XREF-ACCT-ID` | 9(11) | numeric | Account ID (alternate key) | [app/cpy/CVACT03Y.cpy:7] |
| `FILLER` | X(14) | alpha | Padding to 50 bytes | [app/cpy/CVACT03Y.cpy:8] |

Parent record: `01 CARD-XREF-RECORD` [app/cpy/CVACT03Y.cpy:4]

## Copybook: CVACT01Y — Account Record (RECLN = 300)

Defining anchor: [app/cpy/CVACT01Y.cpy:4]

| Field | PIC | Type | Notes | Anchor |
|---|---|---|---|---|
| `ACCT-ID` | 9(11) | numeric | Account ID (primary key) | [app/cpy/CVACT01Y.cpy:5] |
| `ACCT-ACTIVE-STATUS` | X(01) | alpha | Account active status | [app/cpy/CVACT01Y.cpy:6] |
| `ACCT-CURR-BAL` | S9(10)V99 | signed numeric | Current balance | [app/cpy/CVACT01Y.cpy:7] |
| `ACCT-CREDIT-LIMIT` | S9(10)V99 | signed numeric | Credit limit | [app/cpy/CVACT01Y.cpy:8] |
| `ACCT-CASH-CREDIT-LIMIT` | S9(10)V99 | signed numeric | Cash credit limit | [app/cpy/CVACT01Y.cpy:9] |
| `ACCT-OPEN-DATE` | X(10) | alpha | Account open date | [app/cpy/CVACT01Y.cpy:10] |
| `ACCT-EXPIRAION-DATE` | X(10) | alpha | Account expiration date (sic — spelling preserved) | [app/cpy/CVACT01Y.cpy:11] |
| `ACCT-REISSUE-DATE` | X(10) | alpha | Account reissue date | [app/cpy/CVACT01Y.cpy:12] |
| `ACCT-CURR-CYC-CREDIT` | S9(10)V99 | signed numeric | Current cycle credit total | [app/cpy/CVACT01Y.cpy:13] |
| `ACCT-CURR-CYC-DEBIT` | S9(10)V99 | signed numeric | Current cycle debit total | [app/cpy/CVACT01Y.cpy:14] |
| `ACCT-ADDR-ZIP` | X(10) | alpha | Address ZIP code | [app/cpy/CVACT01Y.cpy:15] |
| `ACCT-GROUP-ID` | X(10) | alpha | Account group ID | [app/cpy/CVACT01Y.cpy:16] |
| `FILLER` | X(178) | alpha | Padding to 300 bytes | [app/cpy/CVACT01Y.cpy:17] |

Parent record: `01 ACCOUNT-RECORD` [app/cpy/CVACT01Y.cpy:4]

## Copybook: CVTRA01Y — Transaction Category Balance Record (RECLN = 50)

Defining anchor: [app/cpy/CVTRA01Y.cpy:4]

| Field | PIC | Type | Notes | Anchor |
|---|---|---|---|---|
| `TRANCAT-ACCT-ID` | 9(11) | numeric | Account ID (key part 1) | [app/cpy/CVTRA01Y.cpy:6] |
| `TRANCAT-TYPE-CD` | X(02) | alpha | Transaction type code (key part 2) | [app/cpy/CVTRA01Y.cpy:7] |
| `TRANCAT-CD` | 9(04) | numeric | Transaction category code (key part 3) | [app/cpy/CVTRA01Y.cpy:8] |
| `TRAN-CAT-BAL` | S9(09)V99 | signed numeric | Category balance | [app/cpy/CVTRA01Y.cpy:9] |
| `FILLER` | X(22) | alpha | Padding to 50 bytes | [app/cpy/CVTRA01Y.cpy:10] |

Parent record: `01 TRAN-CAT-BAL-RECORD` with group key `05 TRAN-CAT-KEY` [app/cpy/CVTRA01Y.cpy:4-5]

## File Section FD records in CBTRN01C

### DALYTRAN-FILE (FD)

| Field | PIC | Anchor |
|---|---|---|
| `FD-TRAN-ID` | X(16) | [app/cbl/CBTRN01C.cbl:68] |
| `FD-CUST-DATA` | X(334) | [app/cbl/CBTRN01C.cbl:69] |

Record: `01 FD-TRAN-RECORD` [app/cbl/CBTRN01C.cbl:67], total 350 bytes.

### CUSTOMER-FILE (FD)

| Field | PIC | Anchor |
|---|---|---|
| `FD-CUST-ID` | 9(09) | [app/cbl/CBTRN01C.cbl:73] |
| `FD-CUST-DATA` | X(491) | [app/cbl/CBTRN01C.cbl:74] |

Record: `01 FD-CUSTFILE-REC` [app/cbl/CBTRN01C.cbl:72], total 500 bytes.

### XREF-FILE (FD)

| Field | PIC | Anchor |
|---|---|---|
| `FD-XREF-CARD-NUM` | X(16) | [app/cbl/CBTRN01C.cbl:78] |
| `FD-XREF-DATA` | X(34) | [app/cbl/CBTRN01C.cbl:79] |

Record: `01 FD-XREFFILE-REC` [app/cbl/CBTRN01C.cbl:77], total 50 bytes.

### CARD-FILE (FD)

| Field | PIC | Anchor |
|---|---|---|
| `FD-CARD-NUM` | X(16) | [app/cbl/CBTRN01C.cbl:83] |
| `FD-CARD-DATA` | X(134) | [app/cbl/CBTRN01C.cbl:84] |

Record: `01 FD-CARDFILE-REC` [app/cbl/CBTRN01C.cbl:82], total 150 bytes.

### ACCOUNT-FILE (FD, CBTRN01C)

| Field | PIC | Anchor |
|---|---|---|
| `FD-ACCT-ID` | 9(11) | [app/cbl/CBTRN01C.cbl:88] |
| `FD-ACCT-DATA` | X(289) | [app/cbl/CBTRN01C.cbl:89] |

Record: `01 FD-ACCTFILE-REC` [app/cbl/CBTRN01C.cbl:87], total 300 bytes.

### TRANSACT-FILE (FD, CBTRN01C)

| Field | PIC | Anchor |
|---|---|---|
| `FD-TRANS-ID` | X(16) | [app/cbl/CBTRN01C.cbl:93] |
| `FD-ACCT-DATA` | X(334) | [app/cbl/CBTRN01C.cbl:94] |

Record: `01 FD-TRANFILE-REC` [app/cbl/CBTRN01C.cbl:92], total 350 bytes.

### Field name collisions across FD records in CBTRN01C

`FD-CUST-DATA` is defined **twice** with different PICs in CBTRN01C:
- `FD-CUST-DATA` PIC X(334) in `01 FD-TRAN-RECORD` (DALYTRAN-FILE) — [app/cbl/CBTRN01C.cbl:69]
- `FD-CUST-DATA` PIC X(491) in `01 FD-CUSTFILE-REC` (CUSTOMER-FILE) — [app/cbl/CBTRN01C.cbl:74]

`FD-ACCT-DATA` is defined **twice** with different PICs in CBTRN01C:
- `FD-ACCT-DATA` PIC X(289) in `01 FD-ACCTFILE-REC` (ACCOUNT-FILE) — [app/cbl/CBTRN01C.cbl:89]
- `FD-ACCT-DATA` PIC X(334) in `01 FD-TRANFILE-REC` (TRANSACT-FILE) — [app/cbl/CBTRN01C.cbl:94]

These are COBOL field name collisions: the same field name is declared at the same level (05) in different `01` FD record structures with incompatible lengths. Since each `01` record is associated with a distinct `FD`, the compiler keeps them in separate storage areas, but the names are not qualified in the PROCEDURE DIVISION — any reference to `FD-CUST-DATA` or `FD-ACCT-DATA` is ambiguous without context. ● [app/cbl/CBTRN01C.cbl:69, 74, 89, 94]

## File Section FD records in CBTRN02C

### DALYTRAN-FILE (FD, CBTRN02C)

Same layout as CBTRN01C. ● [app/cbl/CBTRN02C.cbl:66-69]

### TRANSACT-FILE (FD, CBTRN02C)

| Field | PIC | Anchor |
|---|---|---|
| `FD-TRANS-ID` | X(16) | [app/cbl/CBTRN02C.cbl:73] |
| `FD-ACCT-DATA` | X(334) | [app/cbl/CBTRN02C.cbl:74] |

Record: `01 FD-TRANFILE-REC` [app/cbl/CBTRN02C.cbl:72], total 350 bytes.

### XREF-FILE (FD, CBTRN02C)

Same layout as CBTRN01C. ● [app/cbl/CBTRN02C.cbl:76-79]

### DALYREJS-FILE (FD)

| Field | PIC | Anchor |
|---|---|---|
| `FD-REJECT-RECORD` | X(350) | [app/cbl/CBTRN02C.cbl:83] |
| `FD-VALIDATION-TRAILER` | X(80) | [app/cbl/CBTRN02C.cbl:84] |

Record: `01 FD-REJS-RECORD` [app/cbl/CBTRN02C.cbl:82], total 430 bytes.

### ACCOUNT-FILE (FD, CBTRN02C)

Same layout as CBTRN01C. ● [app/cbl/CBTRN02C.cbl:86-89]

### TCATBAL-FILE (FD)

| Field | PIC | Anchor |
|---|---|---|
| `FD-TRANCAT-ACCT-ID` | 9(11) | [app/cbl/CBTRN02C.cbl:94] |
| `FD-TRANCAT-TYPE-CD` | X(02) | [app/cbl/CBTRN02C.cbl:95] |
| `FD-TRANCAT-CD` | 9(04) | [app/cbl/CBTRN02C.cbl:96] |
| `FD-FD-TRAN-CAT-DATA` | X(33) | [app/cbl/CBTRN02C.cbl:97] |

Record: `01 FD-TRAN-CAT-BAL-RECORD` with group `05 FD-TRAN-CAT-KEY` [app/cbl/CBTRN02C.cbl:92-93], total 50 bytes.

## Working-Storage structures in CBTRN02C

### DALYREJS-STATUS (WS)

| Field | PIC | Anchor |
|---|---|---|
| `DALYREJS-STATUS` (group) | — | [app/cbl/CBTRN02C.cbl:117] |
| `DALYREJS-STAT1` | X | [app/cbl/CBTRN02C.cbl:118] |
| `DALYREJS-STAT2` | X | [app/cbl/CBTRN02C.cbl:119] |

### IO-STATUS (WS, CBTRN02C)

| Field | PIC | Anchor |
|---|---|---|
| `IO-STATUS` (group) | — | [app/cbl/CBTRN02C.cbl:131] |
| `IO-STAT1` | X | [app/cbl/CBTRN02C.cbl:132] |
| `IO-STAT2` | X | [app/cbl/CBTRN02C.cbl:133] |

### TWO-BYTES-BINARY (WS, CBTRN02C, with REDEFINES)

| Field | PIC | Anchor |
|---|---|---|
| `TWO-BYTES-BINARY` | 9(4) BINARY | [app/cbl/CBTRN02C.cbl:134] |
| `TWO-BYTES-ALPHA` (REDEFINES) | — | [app/cbl/CBTRN02C.cbl:135] |
| `TWO-BYTES-LEFT` | X | [app/cbl/CBTRN02C.cbl:136] |
| `TWO-BYTES-RIGHT` | X | [app/cbl/CBTRN02C.cbl:137] |

### IO-STATUS-04 (WS, CBTRN02C)

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `IO-STATUS-04` (group) | — | — | [app/cbl/CBTRN02C.cbl:138] |
| `IO-STATUS-0401` | 9 | 0 | [app/cbl/CBTRN02C.cbl:139] |
| `IO-STATUS-0403` | 999 | 0 | [app/cbl/CBTRN02C.cbl:140] |

### APPL-RESULT (WS, CBTRN02C, with 88-levels)

| Field | PIC | 88-level | Value | Anchor |
|---|---|---|---|---|
| `APPL-RESULT` | S9(9) COMP | `APPL-AOK` | 0 | [app/cbl/CBTRN02C.cbl:142-143] |
| `APPL-RESULT` | S9(9) COMP | `APPL-EOF` | 16 | [app/cbl/CBTRN02C.cbl:142,144] |

### Standalone WS fields in CBTRN02C

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `END-OF-FILE` | X(01) | 'N' | [app/cbl/CBTRN02C.cbl:146] |
| `ABCODE` | S9(9) BINARY | (uninitialized) | [app/cbl/CBTRN02C.cbl:147] |
| `TIMING` | S9(9) BINARY | (uninitialized) | [app/cbl/CBTRN02C.cbl:148] |

### REJECT-RECORD (WS)

| Field | PIC | Anchor |
|---|---|---|
| `REJECT-TRAN-DATA` | X(350) | [app/cbl/CBTRN02C.cbl:177] |
| `VALIDATION-TRAILER` | X(80) | [app/cbl/CBTRN02C.cbl:178] |

### WS-VALIDATION-TRAILER

| Field | PIC | Anchor |
|---|---|---|
| `WS-VALIDATION-FAIL-REASON` | 9(04) | [app/cbl/CBTRN02C.cbl:181] |
| `WS-VALIDATION-FAIL-REASON-DESC` | X(76) | [app/cbl/CBTRN02C.cbl:182] |

### WS-COUNTERS

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `WS-TRANSACTION-COUNT` | 9(09) | 0 | [app/cbl/CBTRN02C.cbl:185] |
| `WS-REJECT-COUNT` | 9(09) | 0 | [app/cbl/CBTRN02C.cbl:186] |
| `WS-TEMP-BAL` | S9(09)V99 | (uninitialized) | [app/cbl/CBTRN02C.cbl:187] |

### WS-FLAGS

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `WS-CREATE-TRANCAT-REC` | X(01) | 'N' | [app/cbl/CBTRN02C.cbl:190] |

### COBOL-TS (timestamp work area)

| Field | PIC | Anchor |
|---|---|---|
| `COB-YYYY` | X(04) | [app/cbl/CBTRN02C.cbl:151] |
| `COB-MM` | X(02) | [app/cbl/CBTRN02C.cbl:152] |
| `COB-DD` | X(02) | [app/cbl/CBTRN02C.cbl:153] |
| `COB-HH` | X(02) | [app/cbl/CBTRN02C.cbl:154] |
| `COB-MIN` | X(02) | [app/cbl/CBTRN02C.cbl:155] |
| `COB-SS` | X(02) | [app/cbl/CBTRN02C.cbl:156] |
| `COB-MIL` | X(02) | [app/cbl/CBTRN02C.cbl:157] |
| `COB-REST` | X(05) | [app/cbl/CBTRN02C.cbl:158] |

### DB2-FORMAT-TS (REDEFINES)

26-byte DB2 timestamp format: `YYYY-MM-DD-HH.MM.SS.mmmm0000`. ● [app/cbl/CBTRN02C.cbl:159-174]

Base field: `01 DB2-FORMAT-TS PIC X(26)` [app/cbl/CBTRN02C.cbl:159]

`01 FILLER REDEFINES DB2-FORMAT-TS` [app/cbl/CBTRN02C.cbl:160]

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `DB2-YYYY` | X(004) | Year | [app/cbl/CBTRN02C.cbl:161] |
| `DB2-STREEP-1` | X | Date separator (sic — "STREEP" preserved verbatim) | [app/cbl/CBTRN02C.cbl:162] |
| `DB2-MM` | X(002) | Month | [app/cbl/CBTRN02C.cbl:163] |
| `DB2-STREEP-2` | X | Date separator (sic) | [app/cbl/CBTRN02C.cbl:164] |
| `DB2-DD` | X(002) | Day | [app/cbl/CBTRN02C.cbl:165] |
| `DB2-STREEP-3` | X | Date separator (sic) | [app/cbl/CBTRN02C.cbl:166] |
| `DB2-HH` | X(002) | Hour | [app/cbl/CBTRN02C.cbl:167] |
| `DB2-DOT-1` | X | Time separator (dot) | [app/cbl/CBTRN02C.cbl:168] |
| `DB2-MIN` | X(002) | Minute | [app/cbl/CBTRN02C.cbl:169] |
| `DB2-DOT-2` | X | Time separator (dot) | [app/cbl/CBTRN02C.cbl:170] |
| `DB2-SS` | X(002) | Second | [app/cbl/CBTRN02C.cbl:171] |
| `DB2-DOT-3` | X | Time separator (dot) | [app/cbl/CBTRN02C.cbl:172] |
| `DB2-MIL` | 9(002) | Milliseconds | [app/cbl/CBTRN02C.cbl:173] |
| `DB2-REST` | X(04) | Trailing filler | [app/cbl/CBTRN02C.cbl:174] |

## Working-Storage structures in CBTRN01C

### IO-STATUS (WS)

| Field | PIC | Anchor |
|---|---|---|
| `IO-STATUS` (group) | — | [app/cbl/CBTRN01C.cbl:129] |
| `IO-STAT1` | X | [app/cbl/CBTRN01C.cbl:130] |
| `IO-STAT2` | X | [app/cbl/CBTRN01C.cbl:131] |

### TWO-BYTES-BINARY (WS, with REDEFINES)

| Field | PIC | Anchor |
|---|---|---|
| `TWO-BYTES-BINARY` | 9(4) BINARY | [app/cbl/CBTRN01C.cbl:133] |
| `TWO-BYTES-ALPHA` (REDEFINES) | — | [app/cbl/CBTRN01C.cbl:134] |
| `TWO-BYTES-LEFT` | X | [app/cbl/CBTRN01C.cbl:135] |
| `TWO-BYTES-RIGHT` | X | [app/cbl/CBTRN01C.cbl:136] |

### IO-STATUS-04 (WS)

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `IO-STATUS-04` (group) | — | — | [app/cbl/CBTRN01C.cbl:138] |
| `IO-STATUS-0401` | 9 | 0 | [app/cbl/CBTRN01C.cbl:139] |
| `IO-STATUS-0403` | 999 | 0 | [app/cbl/CBTRN01C.cbl:140] |

### APPL-RESULT (WS, with 88-levels)

| Field | PIC | 88-level | Value | Anchor |
|---|---|---|---|---|
| `APPL-RESULT` | S9(9) COMP | `APPL-AOK` | 0 | [app/cbl/CBTRN01C.cbl:142-143] |
| `APPL-RESULT` | S9(9) COMP | `APPL-EOF` | 16 | [app/cbl/CBTRN01C.cbl:142,144] |

### WS-MISC-VARIABLES (WS)

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `WS-XREF-READ-STATUS` | 9(04) | (uninitialized) | [app/cbl/CBTRN01C.cbl:150] |
| `WS-ACCT-READ-STATUS` | 9(04) | (uninitialized) | [app/cbl/CBTRN01C.cbl:151] |

### Standalone WS fields in CBTRN01C

| Field | PIC | Initial | Anchor |
|---|---|---|---|
| `END-OF-DAILY-TRANS-FILE` | X(01) | 'N' | [app/cbl/CBTRN01C.cbl:146] |
| `ABCODE` | S9(9) BINARY | (uninitialized) | [app/cbl/CBTRN01C.cbl:147] |
| `TIMING` | S9(9) BINARY | (uninitialized) | [app/cbl/CBTRN01C.cbl:148] |

## File status constants

| Status | Meaning | Anchor |
|---|---|---|
| `'00'` | Success | [app/cbl/CBTRN02C.cbl:239, 257, etc.] |
| `'10'` | EOF (sequential read) | [app/cbl/CBTRN02C.cbl:351] |
| `'23'` | Record not found (indexed read, no INVALID KEY) | [app/cbl/CBTRN02C.cbl:481] |

## Validation reason codes (valid values)

| Code | Description | Anchor |
|---|---|---|
| `0` | Validation passed | [app/cbl/CBTRN02C.cbl:208, 211] |
| `100` | INVALID CARD NUMBER FOUND | [app/cbl/CBTRN02C.cbl:385] |
| `101` | ACCOUNT RECORD NOT FOUND | [app/cbl/CBTRN02C.cbl:397] |
| `102` | OVERLIMIT TRANSACTION | [app/cbl/CBTRN02C.cbl:410] |
| `103` | TRANSACTION RECEIVED AFTER ACCT EXPIRATION | [app/cbl/CBTRN02C.cbl:417] |
| `109` | ACCOUNT RECORD NOT FOUND (on REWRITE) | [app/cbl/CBTRN02C.cbl:556] |
