# Data Dictionary — transaction-posting

## Packet-owned records

### DALYTRAN-RECORD (CVTRA06Y.cpy) — daily transaction feed input

Defined in `COPY CVTRA06Y` [app/cbl/CBTRN01C.cbl:99][app/cbl/CBTRN02C.cbl:102].
RECLN = 350. ● [app/cpy/CVTRA06Y.cpy:2]

| Field | PIC | Key? | Notes |
|---|---|---|---|
| `DALYTRAN-ID` | `X(16)` | — | transaction identifier ● [app/cpy/CVTRA06Y.cpy:5] |
| `DALYTRAN-TYPE-CD` | `X(02)` | — | transaction type code ● [app/cpy/CVTRA06Y.cpy:6] |
| `DALYTRAN-CAT-CD` | `9(04)` | — | transaction category code ● [app/cpy/CVTRA06Y.cpy:7] |
| `DALYTRAN-SOURCE` | `X(10)` | — | transaction source ● [app/cpy/CVTRA06Y.cpy:8] |
| `DALYTRAN-DESC` | `X(100)` | — | transaction description ● [app/cpy/CVTRA06Y.cpy:9] |
| `DALYTRAN-AMT` | `S9(09)V99` | — | signed transaction amount (cents implied) ● [app/cpy/CVTRA06Y.cpy:10] |
| `DALYTRAN-MERCHANT-ID` | `9(09)` | — | merchant id ● [app/cpy/CVTRA06Y.cpy:11] |
| `DALYTRAN-MERCHANT-NAME` | `X(50)` | — | merchant name ● [app/cpy/CVTRA06Y.cpy:12] |
| `DALYTRAN-MERCHANT-CITY` | `X(50)` | — | merchant city ● [app/cpy/CVTRA06Y.cpy:13] |
| `DALYTRAN-MERCHANT-ZIP` | `X(10)` | — | merchant zip ● [app/cpy/CVTRA06Y.cpy:14] |
| `DALYTRAN-CARD-NUM` | `X(16)` | — | card number (used as xref lookup key) ● [app/cpy/CVTRA06Y.cpy:15] |
| `DALYTRAN-ORIG-TS` | `X(26)` | — | original timestamp (first 10 chars = date used for expiration check) ● [app/cpy/CVTRA06Y.cpy:16] |
| `DALYTRAN-PROC-TS` | `X(26)` | — | processing timestamp (in the feed, unused by program — overwritten on post) ● [app/cpy/CVTRA06Y.cpy:17] |
| `FILLER` | `X(20)` | — | padding ● [app/cpy/CVTRA06Y.cpy:18] |

### TRAN-RECORD (CVTRA05Y.cpy) — posted transaction master record

Defined in `COPY CVTRA05Y` [app/cbl/CBTRN01C.cbl:124][app/cbl/CBTRN02C.cbl:107].
RECLN = 350. ● [app/cpy/CVTRA05Y.cpy:2]

| Field | PIC | Key? | Notes |
|---|---|---|---|
| `TRAN-ID` | `X(16)` | primary (base KSDS, KEYS(16 0)) | transaction id ● [app/cpy/CVTRA05Y.cpy:5][app/jcl/TRANFILE.jcl:53] |
| `TRAN-TYPE-CD` | `X(02)` | — | transaction type code ● [app/cpy/CVTRA05Y.cpy:6] |
| `TRAN-CAT-CD` | `9(04)` | — | transaction category code ● [app/cpy/CVTRA05Y.cpy:7] |
| `TRAN-SOURCE` | `X(10)` | — | transaction source ● [app/cpy/CVTRA05Y.cpy:8] |
| `TRAN-DESC` | `X(100)` | — | transaction description ● [app/cpy/CVTRA05Y.cpy:9] |
| `TRAN-AMT` | `S9(09)V99` | — | signed transaction amount ● [app/cpy/CVTRA05Y.cpy:10] |
| `TRAN-MERCHANT-ID` | `9(09)` | — | merchant id ● [app/cpy/CVTRA05Y.cpy:11] |
| `TRAN-MERCHANT-NAME` | `X(50)` | — | merchant name ● [app/cpy/CVTRA05Y.cpy:12] |
| `TRAN-MERCHANT-CITY` | `X(50)` | — | merchant city ● [app/cpy/CVTRA05Y.cpy:13] |
| `TRAN-MERCHANT-ZIP` | `X(10)` | — | merchant zip ● [app/cpy/CVTRA05Y.cpy:14] |
| `TRAN-CARD-NUM` | `X(16)` | — | card number ● [app/cpy/CVTRA05Y.cpy:15] |
| `TRAN-ORIG-TS` | `X(26)` | — | original timestamp ● [app/cpy/CVTRA05Y.cpy:16] |
| `TRAN-PROC-TS` | `X(26)` | alternate (AIX, KEYS(26 304), NONUNIQUEKEY) | processing timestamp (DB2-format) ● [app/cpy/CVTRA05Y.cpy:17][app/jcl/TRANFILE.jcl:84] |
| `FILLER` | `X(20)` | — | padding ● [app/cpy/CVTRA05Y.cpy:18] |

### TRAN-CAT-BAL-RECORD (CVTRA01Y.cpy) — per-category balance ledger

Defined in `COPY CVTRA01Y` [app/cbl/CBTRN02C.cbl:126].
RECLN = 50. ● [app/cpy/CVTRA01Y.cpy:3]

| Field | PIC | Key? | Notes |
|---|---|---|---|
| `TRANCAT-ACCT-ID` | `9(11)` | part of composite key | account id ● [app/cpy/CVTRA01Y.cpy:6] |
| `TRANCAT-TYPE-CD` | `X(02)` | part of composite key | transaction type code ● [app/cpy/CVTRA01Y.cpy:7] |
| `TRANCAT-CD` | `9(04)` | part of composite key | transaction category code ● [app/cpy/CVTRA01Y.cpy:8] |
| `TRAN-CAT-BAL` | `S9(09)V99` | — | running category balance (ADD DALYTRAN-AMT) ● [app/cpy/CVTRA01Y.cpy:9] |
| `FILLER` | `X(22)` | — | padding ● [app/cpy/CVTRA01Y.cpy:10] |

Composite key: `TRAN-CAT-KEY` = (`TRANCAT-ACCT-ID`, `TRANCAT-TYPE-CD`,
`TRANCAT-CD`). ● [app/cpy/CVTRA01Y.cpy:5-8]

Program-local FD key: `FD-TRAN-CAT-KEY` = (`FD-TRANCAT-ACCT-ID` PIC
9(11), `FD-TRANCAT-TYPE-CD` PIC X(02), `FD-TRANCAT-CD` PIC 9(04)). ●
[app/cbl/CBTRN02C.cbl:93-96]

## Program-local FD records

### FD-TRAN-RECORD (CBTRN01C, CBTRN02C) — FD wrapper for daily feed

| Field | PIC | Notes |
|---|---|---|
| `FD-TRAN-ID` | `X(16)` | ● [app/cbl/CBTRN01C.cbl:68][app/cbl/CBTRN02C.cbl:68] |
| `FD-CUST-DATA` | `X(334)` | ● [app/cbl/CBTRN01C.cbl:69][app/cbl/CBTRN02C.cbl:69] |

### FD-CUSTFILE-REC (CBTRN01C only) — FD wrapper for customer file

| Field | PIC | Notes |
|---|---|---|
| `FD-CUST-ID` | `9(09)` | record key ● [app/cbl/CBTRN01C.cbl:73, 37] |
| `FD-CUST-DATA` | `X(491)` | ● [app/cbl/CBTRN01C.cbl:74] |

### FD-XREFFILE-REC (CBTRN01C, CBTRN02C) — FD wrapper for card xref

| Field | PIC | Notes |
|---|---|---|
| `FD-XREF-CARD-NUM` | `X(16)` | record key ● [app/cbl/CBTRN01C.cbl:78, 43][app/cbl/CBTRN02C.cbl:78, 43] |
| `FD-XREF-DATA` | `X(34)` | ● [app/cbl/CBTRN01C.cbl:79][app/cbl/CBTRN02C.cbl:79] |

### FD-CARDFILE-REC (CBTRN01C only) — FD wrapper for card master

| Field | PIC | Notes |
|---|---|---|
| `FD-CARD-NUM` | `X(16)` | record key ● [app/cbl/CBTRN01C.cbl:83, 49] |
| `FD-CARD-DATA` | `X(134)` | ● [app/cbl/CBTRN01C.cbl:84] |

### FD-ACCTFILE-REC (CBTRN01C, CBTRN02C) — FD wrapper for account master

| Field | PIC | Notes |
|---|---|---|
| `FD-ACCT-ID` | `9(11)` | record key ● [app/cbl/CBTRN01C.cbl:88, 55][app/cbl/CBTRN02C.cbl:88, 54] |
| `FD-ACCT-DATA` | `X(289)` | ● [app/cbl/CBTRN01C.cbl:89][app/cbl/CBTRN02C.cbl:89] |

### FD-TRANFILE-REC (CBTRN01C, CBTRN02C) — FD wrapper for transaction master

| Field | PIC | Notes |
|---|---|---|
| `FD-TRANS-ID` | `X(16)` | record key ● [app/cbl/CBTRN01C.cbl:93, 61][app/cbl/CBTRN02C.cbl:73, 37] |
| `FD-ACCT-DATA` | `X(334)` | ● [app/cbl/CBTRN01C.cbl:94][app/cbl/CBTRN02C.cbl:74] |

### FD-REJS-RECORD (CBTRN02C only) — FD wrapper for rejects

| Field | PIC | Notes |
|---|---|---|
| `FD-REJECT-RECORD` | `X(350)` | original transaction data ● [app/cbl/CBTRN02C.cbl:83] |
| `FD-VALIDATION-TRAILER` | `X(80)` | validation trailer ● [app/cbl/CBTRN02C.cbl:84] |

Total LRECL = 430 (350 + 80). ● [app/jcl/POSTTRAN.jcl:36]

## Work areas (CBTRN02C)

### REJECT-RECORD [app/cbl/CBTRN02C.cbl:176-178]

| Field | PIC | Notes |
|---|---|---|
| `REJECT-TRAN-DATA` | `X(350)` | original feed record ● [app/cbl/CBTRN02C.cbl:177] |
| `VALIDATION-TRAILER` | `X(80)` | reason + desc ● [app/cbl/CBTRN02C.cbl:178] |

### WS-VALIDATION-TRAILER [app/cbl/CBTRN02C.cbl:180-182]

| Field | PIC | Notes |
|---|---|---|
| `WS-VALIDATION-FAIL-REASON` | `9(04)` | reason code (0 = pass, 100 = bad card, 101 = no account, 102 = overlimit, 103 = expired, 109 = rewrite fail) ● [app/cbl/CBTRN02C.cbl:181] |
| `WS-VALIDATION-FAIL-REASON-DESC` | `X(76)` | reason description ● [app/cbl/CBTRN02C.cbl:182] |

### WS-COUNTERS [app/cbl/CBTRN02C.cbl:184-187]

| Field | PIC | Notes |
|---|---|---|
| `WS-TRANSACTION-COUNT` | `9(09)` VALUE 0 | total records read ● [app/cbl/CBTRN02C.cbl:185] |
| `WS-REJECT-COUNT` | `9(09)` VALUE 0 | rejected records ● [app/cbl/CBTRN02C.cbl:186] |
| `WS-TEMP-BAL` | `S9(09)V99` | computed available balance for overlimit check ● [app/cbl/CBTRN02C.cbl:187] |

### WS-FLAGS [app/cbl/CBTRN02C.cbl:189-190]

| Field | PIC | Notes |
|---|---|---|
| `WS-CREATE-TRANCAT-REC` | `X(01)` VALUE `'N'` | flag: create vs update TCATBAL record ● [app/cbl/CBTRN02C.cbl:190] |

### COBOL-TS / DB2-FORMAT-TS [app/cbl/CBTRN02C.cbl:150-174]

`COBOL-TS` — CURRENT-DATE staging (21 chars: YYYY MM DD HH MIN SS MIL
REST). ● [app/cbl/CBTRN02C.cbl:150-158]

`DB2-FORMAT-TS` — 26-char output:
`YYYY-MM-DD-HH.MM.SS.mmmm0000`. ● [app/cbl/CBTRN02C.cbl:159-174]

## Work areas (CBTRN01C)

### WS-MISC-VARIABLES [app/cbl/CBTRN01C.cbl:149-151]

| Field | PIC | Notes |
|---|---|---|
| `WS-XREF-READ-STATUS` | `9(04)` | 0 = found, 4 = not found ● [app/cbl/CBTRN01C.cbl:150] |
| `WS-ACCT-READ-STATUS` | `9(04)` | 0 = found, 4 = not found ● [app/cbl/CBTRN01C.cbl:151] |

## Non-packet copybooks (referenced via COPY, layouts cited for completeness)

### ACCOUNT-RECORD (CVACT01Y) — account master, RECLN 300

`COPY CVACT01Y` [app/cbl/CBTRN01C.cbl:119][app/cbl/CBTRN02C.cbl:121].
Full layout: ● [app/cpy/CVACT01Y.cpy:4-17]

| Field | PIC | Used by this unit? |
|---|---|---|
| `ACCT-ID` | `9(11)` | yes — read key ● [app/cpy/CVACT01Y.cpy:5] |
| `ACCT-ACTIVE-STATUS` | `X(01)` | no ◐ [app/cpy/CVACT01Y.cpy:6] |
| `ACCT-CURR-BAL` | `S9(10)V99` | yes — ADD DALYTRAN-AMT, REWRITE ● [app/cpy/CVACT01Y.cpy:7][app/cbl/CBTRN02C.cbl:547] |
| `ACCT-CREDIT-LIMIT` | `S9(10)V99` | yes — overlimit check ● [app/cpy/CVACT01Y.cpy:8][app/cbl/CBTRN02C.cbl:407] |
| `ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` | no ◐ [app/cpy/CVACT01Y.cpy:9] |
| `ACCT-OPEN-DATE` | `X(10)` | no ◐ [app/cpy/CVACT01Y.cpy:10] |
| `ACCT-EXPIRAION-DATE` | `X(10)` | yes — expiration check (note: `EXPIRAION` typo preserved) ● [app/cpy/CVACT01Y.cpy:11][app/cbl/CBTRN02C.cbl:414] |
| `ACCT-REISSUE-DATE` | `X(10)` | no ◐ [app/cpy/CVACT01Y.cpy:12] |
| `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | yes — overlimit computation, ADD on post ● [app/cpy/CVACT01Y.cpy:13][app/cbl/CBTRN02C.cbl:403, 549] |
| `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | yes — overlimit computation, ADD on post ● [app/cpy/CVACT01Y.cpy:14][app/cbl/CBTRN02C.cbl:404, 551] |
| `ACCT-ADDR-ZIP` | `X(10)` | no ◐ [app/cpy/CVACT01Y.cpy:15] |
| `ACCT-GROUP-ID` | `X(10)` | no ◐ [app/cpy/CVACT01Y.cpy:16] |
| `FILLER` | `X(178)` | no ● [app/cpy/CVACT01Y.cpy:17] |

### CARD-XREF-RECORD (CVACT03Y) — card cross-reference, RECLN 50

`COPY CVACT03Y` [app/cbl/CBTRN01C.cbl:109][app/cbl/CBTRN02C.cbl:112].
Full layout: ● [app/cpy/CVACT03Y.cpy:4-8]

| Field | PIC | Used by this unit? |
|---|---|---|
| `XREF-CARD-NUM` | `X(16)` | yes — lookup key ● [app/cpy/CVACT03Y.cpy:5] |
| `XREF-CUST-ID` | `9(09)` | displayed by CBTRN01C only ● [app/cpy/CVACT03Y.cpy:6][app/cbl/CBTRN01C.cbl:238] |
| `XREF-ACCT-ID` | `9(11)` | yes — passed to account lookup ● [app/cpy/CVACT03Y.cpy:7][app/cbl/CBTRN02C.cbl:394] |
| `FILLER` | `X(14)` | no ● [app/cpy/CVACT03Y.cpy:8] |

### CARD-RECORD (CVACT02Y) — card master, RECLN 150

`COPY CVACT02Y` [app/cbl/CBTRN01C.cbl:114]. Full layout: ●
[app/cpy/CVACT02Y.cpy:4-11]

Not read by the main loop of CBTRN01C. The file is opened but no READ
references `CARD-RECORD` fields. ◐ [app/cbl/CBTRN01C.cbl:309]

### CUSTOMER-RECORD (CVCUS01Y) — customer master, RECLN 500

`COPY CVCUS01Y` [app/cbl/CBTRN01C.cbl:104]. Full layout: ●
[app/cpy/CVCUS01Y.cpy:4-23]

Not read by the main loop of CBTRN01C. The file is opened but no READ
references `CUSTOMER-RECORD` fields. ◐ [app/cbl/CBTRN01C.cbl:273]

## Common work areas (both programs)

### File-status / IO-status

| Field | PIC | Notes |
|---|---|---|
| `DALYTRAN-STATUS` | `XX` (STAT1+STAT2) | DALYTRAN file status ● [app/cbl/CBTRN01C.cbl:100-102][app/cbl/CBTRN02C.cbl:103-105] |
| `CUSTFILE-STATUS` | `XX` | customer file status (CBTRN01C only) ● [app/cbl/CBTRN01C.cbl:105-107] |
| `XREFFILE-STATUS` | `XX` | xref file status ● [app/cbl/CBTRN01C.cbl:110-112][app/cbl/CBTRN02C.cbl:113-115] |
| `CARDFILE-STATUS` | `XX` | card file status (CBTRN01C only) ● [app/cbl/CBTRN01C.cbl:115-117] |
| `ACCTFILE-STATUS` | `XX` | account file status ● [app/cbl/CBTRN01C.cbl:120-122][app/cbl/CBTRN02C.cbl:122-124] |
| `TRANFILE-STATUS` | `XX` | transaction master file status ● [app/cbl/CBTRN01C.cbl:125-127][app/cbl/CBTRN02C.cbl:108-110] |
| `DALYREJS-STATUS` | `XX` | rejects file status (CBTRN02C only) ● [app/cbl/CBTRN02C.cbl:117-119] |
| `TCATBALF-STATUS` | `XX` | TCATBAL file status (CBTRN02C only) ● [app/cbl/CBTRN02C.cbl:127-129] |
| `IO-STATUS` | `XX` (STAT1+STAT2) | generic IO status for display ● [app/cbl/CBTRN01C.cbl:129-131][app/cbl/CBTRN02C.cbl:131-133] |
| `IO-STATUS-04` | `9(1) + 9(3)` | 4-digit display form ● [app/cbl/CBTRN01C.cbl:138-140][app/cbl/CBTRN02C.cbl:138-140] |
| `TWO-BYTES-BINARY` | `9(4) BINARY` | binary conversion for class-9 status ● [app/cbl/CBTRN01C.cbl:133][app/cbl/CBTRN02C.cbl:134] |

### Control / abend

| Field | PIC | Notes |
|---|---|---|
| `APPL-RESULT` | `S9(9) COMP` | result code; 88-levels `APPL-AOK` (0), `APPL-EOF` (16) ● [app/cbl/CBTRN01C.cbl:142-144][app/cbl/CBTRN02C.cbl:142-144] |
| `END-OF-DAILY-TRANS-FILE` | `X(01)` VALUE `'N'` | EOF flag (CBTRN01C) ● [app/cbl/CBTRN01C.cbl:146] |
| `END-OF-FILE` | `X(01)` VALUE `'N'` | EOF flag (CBTRN02C) ● [app/cbl/CBTRN02C.cbl:146] |
| `ABCODE` | `S9(9) BINARY` | abend code (set to 999) ● [app/cbl/CBTRN01C.cbl:147][app/cbl/CBTRN02C.cbl:147] |
| `TIMING` | `S9(9) BINARY` | abend timing (set to 0) ● [app/cbl/CBTRN01C.cbl:148][app/cbl/CBTRN02C.cbl:148] |

## File status codes used

| Code | Meaning in this unit | Source |
|---|---|---|
| `'00'` | successful operation | ● [app/cbl/CBTRN02C.cbl:239, 257, 276, 294, 312, 330] |
| `'10'` | end of file (sequential read) | ● [app/cbl/CBTRN02C.cbl:351] |
| `'23'` | record not found / duplicate key (treated as AOK for TCATBAL read) | ● [app/cbl/CBTRN02C.cbl:481] |
| other | error → abend | ● [app/cbl/CBTRN02C.cbl:354, 366] |

## Validation reason codes (enum)

| Code | Description | Where set |
|---|---|---|
| `0` | pass (no failure) | initialized ● [app/cbl/CBTRN02C.cbl:208] |
| `100` | `INVALID CARD NUMBER FOUND` | `1500-A-LOOKUP-XREF` ● [app/cbl/CBTRN02C.cbl:385-387] |
| `101` | `ACCOUNT RECORD NOT FOUND` | `1500-B-LOOKUP-ACCT` ● [app/cbl/CBTRN02C.cbl:397-399] |
| `102` | `OVERLIMIT TRANSACTION` | `1500-B-LOOKUP-ACCT` ● [app/cbl/CBTRN02C.cbl:410-412] |
| `103` | `TRANSACTION RECEIVED AFTER ACCT EXPIRATION` | `1500-B-LOOKUP-ACCT` ● [app/cbl/CBTRN02C.cbl:417-419] |
| `109` | `ACCOUNT RECORD NOT FOUND` (REWRITE failure) | `2800-UPDATE-ACCOUNT-REC` ● [app/cbl/CBTRN02C.cbl:556-558] |
