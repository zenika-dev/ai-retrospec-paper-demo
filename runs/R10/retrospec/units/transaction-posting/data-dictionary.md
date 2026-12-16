# transaction-posting — data dictionary

Every record/structure the packet's files OWN or WRITE, verbatim names and PIC clauses, with anchors. Glyphs: `●` confirmed · `◐` inferred · `○` gap.

---

## 1. `DALYTRAN-RECORD` — daily transaction input (owned: `app/cpy/CVTRA06Y.cpy`, "RECLN = 350")

- ● Sequential input of both CBTRN01C and CBTRN02C, read `INTO` from `FD-TRAN-RECORD` [app/cbl/CBTRN02C.cbl:346] [app/cbl/CBTRN01C.cbl:203]. Dataset `AWS.M2.CARDDEMO.DALYTRAN.PS` [app/jcl/POSTTRAN.jcl:30-31].

| Field | PIC | Offset (0-based) | Role in this unit | Anchor |
|---|---|---|---|---|
| `DALYTRAN-ID` | `X(16)` | 0 | copied verbatim to `TRAN-ID`; displayed on skip in CBTRN01C | ● [app/cpy/CVTRA06Y.cpy:5] [app/cbl/CBTRN02C.cbl:425] [app/cbl/CBTRN01C.cbl:181-183] |
| `DALYTRAN-TYPE-CD` | `X(02)` | 16 | part of `TCATBAL` key; copied to `TRAN-TYPE-CD` | ● [app/cpy/CVTRA06Y.cpy:6] [app/cbl/CBTRN02C.cbl:426,470] |
| `DALYTRAN-CAT-CD` | `9(04)` | 18 | part of `TCATBAL` key; copied to `TRAN-CAT-CD` | ● [app/cpy/CVTRA06Y.cpy:7] [app/cbl/CBTRN02C.cbl:427,471] |
| `DALYTRAN-SOURCE` | `X(10)` | 22 | copied to `TRAN-SOURCE` | ● [app/cpy/CVTRA06Y.cpy:8] [app/cbl/CBTRN02C.cbl:428] |
| `DALYTRAN-DESC` | `X(100)` | 32 | copied to `TRAN-DESC` | ● [app/cpy/CVTRA06Y.cpy:9] [app/cbl/CBTRN02C.cbl:429] |
| `DALYTRAN-AMT` | `S9(09)V99` | 132 | overlimit test operand; added to `TRAN-CAT-BAL`, `ACCT-CURR-BAL`, cycle credit/debit; copied to `TRAN-AMT` | ● [app/cpy/CVTRA06Y.cpy:10] [app/cbl/CBTRN02C.cbl:405,430,508,527,547-551] |
| `DALYTRAN-MERCHANT-ID` | `9(09)` | 143 | copied to `TRAN-MERCHANT-ID` | ● [app/cpy/CVTRA06Y.cpy:11] [app/cbl/CBTRN02C.cbl:431] |
| `DALYTRAN-MERCHANT-NAME` | `X(50)` | 152 | copied to `TRAN-MERCHANT-NAME` | ● [app/cpy/CVTRA06Y.cpy:12] [app/cbl/CBTRN02C.cbl:432] |
| `DALYTRAN-MERCHANT-CITY` | `X(50)` | 202 | copied to `TRAN-MERCHANT-CITY` | ● [app/cpy/CVTRA06Y.cpy:13] [app/cbl/CBTRN02C.cbl:433] |
| `DALYTRAN-MERCHANT-ZIP` | `X(10)` | 252 | copied to `TRAN-MERCHANT-ZIP` | ● [app/cpy/CVTRA06Y.cpy:14] [app/cbl/CBTRN02C.cbl:434] |
| `DALYTRAN-CARD-NUM` | `X(16)` | 262 | key for `XREF-FILE` lookup; copied to `TRAN-CARD-NUM` | ● [app/cpy/CVTRA06Y.cpy:15] [app/cbl/CBTRN02C.cbl:382,435] |
| `DALYTRAN-ORIG-TS` | `X(26)` | 278 | `(1:10)` compared to `ACCT-EXPIRAION-DATE`; copied to `TRAN-ORIG-TS` | ● [app/cpy/CVTRA06Y.cpy:16] [app/cbl/CBTRN02C.cbl:414,436] |
| `DALYTRAN-PROC-TS` | `X(26)` | 304 | **not used** — `TRAN-PROC-TS` is generated from the clock instead | ● [app/cpy/CVTRA06Y.cpy:17] [app/cbl/CBTRN02C.cbl:437-438] |
| `FILLER` | `X(20)` | 330 | — | ● [app/cpy/CVTRA06Y.cpy:18] |

- ● No level-88 values, no `VALUE` clauses [app/cpy/CVTRA06Y.cpy:4-18]. ○ Valid values of `DALYTRAN-TYPE-CD` / `DALYTRAN-CAT-CD` are not visible in this packet (the reference files are not opened).

## 2. `TRAN-RECORD` — transaction master record (owned: `app/cpy/CVTRA05Y.cpy`, "RECLN = 350")

- ● Written by CBTRN02C `WRITE FD-TRANFILE-REC FROM TRAN-RECORD` into `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` [app/cbl/CBTRN02C.cbl:564] [app/jcl/POSTTRAN.jcl:28-29].
- ● Primary key: `TRAN-ID` — cluster `KEYS(16 0)`; alternate index on `TRAN-PROC-TS` — `KEYS(26 304) NONUNIQUEKEY UPGRADE` [app/jcl/TRANFILE.jcl:53,84-86].

| Field | PIC | Offset | Source when written by CBTRN02C | Anchor |
|---|---|---|---|---|
| `TRAN-ID` | `X(16)` | 0 (primary key) | `DALYTRAN-ID` | ● [app/cpy/CVTRA05Y.cpy:5] [app/cbl/CBTRN02C.cbl:425] |
| `TRAN-TYPE-CD` | `X(02)` | 16 | `DALYTRAN-TYPE-CD` | ● [app/cpy/CVTRA05Y.cpy:6] [app/cbl/CBTRN02C.cbl:426] |
| `TRAN-CAT-CD` | `9(04)` | 18 | `DALYTRAN-CAT-CD` | ● [app/cpy/CVTRA05Y.cpy:7] [app/cbl/CBTRN02C.cbl:427] |
| `TRAN-SOURCE` | `X(10)` | 22 | `DALYTRAN-SOURCE` | ● [app/cpy/CVTRA05Y.cpy:8] [app/cbl/CBTRN02C.cbl:428] |
| `TRAN-DESC` | `X(100)` | 32 | `DALYTRAN-DESC` | ● [app/cpy/CVTRA05Y.cpy:9] [app/cbl/CBTRN02C.cbl:429] |
| `TRAN-AMT` | `S9(09)V99` | 132 | `DALYTRAN-AMT` | ● [app/cpy/CVTRA05Y.cpy:10] [app/cbl/CBTRN02C.cbl:430] |
| `TRAN-MERCHANT-ID` | `9(09)` | 143 | `DALYTRAN-MERCHANT-ID` | ● [app/cpy/CVTRA05Y.cpy:11] [app/cbl/CBTRN02C.cbl:431] |
| `TRAN-MERCHANT-NAME` | `X(50)` | 152 | `DALYTRAN-MERCHANT-NAME` | ● [app/cpy/CVTRA05Y.cpy:12] [app/cbl/CBTRN02C.cbl:432] |
| `TRAN-MERCHANT-CITY` | `X(50)` | 202 | `DALYTRAN-MERCHANT-CITY` | ● [app/cpy/CVTRA05Y.cpy:13] [app/cbl/CBTRN02C.cbl:433] |
| `TRAN-MERCHANT-ZIP` | `X(10)` | 252 | `DALYTRAN-MERCHANT-ZIP` | ● [app/cpy/CVTRA05Y.cpy:14] [app/cbl/CBTRN02C.cbl:434] |
| `TRAN-CARD-NUM` | `X(16)` | 262 | `DALYTRAN-CARD-NUM` | ● [app/cpy/CVTRA05Y.cpy:15] [app/cbl/CBTRN02C.cbl:435] |
| `TRAN-ORIG-TS` | `X(26)` | 278 | `DALYTRAN-ORIG-TS` | ● [app/cpy/CVTRA05Y.cpy:16] [app/cbl/CBTRN02C.cbl:436] |
| `TRAN-PROC-TS` | `X(26)` | 304 (AIX key) | `DB2-FORMAT-TS` = `'YYYY-MM-DD-HH.MM.SS.hh0000'` from `FUNCTION CURRENT-DATE` | ● [app/cpy/CVTRA05Y.cpy:17] [app/cbl/CBTRN02C.cbl:437-438,692-703] |
| `FILLER` | `X(20)` | 330 | never assigned | ● [app/cpy/CVTRA05Y.cpy:18] [app/cbl/CBTRN02C.cbl:425-438] |

## 3. Reject record (owned: `app/cbl/CBTRN02C.cbl`; written to `AWS.M2.CARDDEMO.DALYREJS(+1)`, `RECFM=F LRECL=430`)

### 3.1 FD `FD-REJS-RECORD` (430 bytes)

| Field | PIC | Anchor |
|---|---|---|
| `FD-REJECT-RECORD` | `X(350)` | ● [app/cbl/CBTRN02C.cbl:83] |
| `FD-VALIDATION-TRAILER` | `X(80)` | ● [app/cbl/CBTRN02C.cbl:84] |

### 3.2 Working-storage `REJECT-RECORD` (source of the WRITE)

| Field | PIC | Content | Anchor |
|---|---|---|---|
| `REJECT-TRAN-DATA` | `X(350)` | `DALYTRAN-RECORD` verbatim | ● [app/cbl/CBTRN02C.cbl:177,447] |
| `VALIDATION-TRAILER` | `X(80)` | `WS-VALIDATION-TRAILER` | ● [app/cbl/CBTRN02C.cbl:178,448] |

### 3.3 `WS-VALIDATION-TRAILER` (80 bytes)

| Field | PIC | Anchor |
|---|---|---|
| `WS-VALIDATION-FAIL-REASON` | `9(04)` | ● [app/cbl/CBTRN02C.cbl:181] |
| `WS-VALIDATION-FAIL-REASON-DESC` | `X(76)` | ● [app/cbl/CBTRN02C.cbl:182] |

Values of `WS-VALIDATION-FAIL-REASON` (no level-88s in source; literal MOVEs):

| Value | `WS-VALIDATION-FAIL-REASON-DESC` | Meaning | Anchor |
|---|---|---|---|
| `0` | SPACES | valid (reset before each transaction) | ● [app/cbl/CBTRN02C.cbl:208-209] |
| `100` | `'INVALID CARD NUMBER FOUND'` | card number not a key of `XREF-FILE` | ● [app/cbl/CBTRN02C.cbl:385-387] |
| `101` | `'ACCOUNT RECORD NOT FOUND'` | `XREF-ACCT-ID` not a key of `ACCOUNT-FILE` | ● [app/cbl/CBTRN02C.cbl:397-399] |
| `102` | `'OVERLIMIT TRANSACTION'` | `ACCT-CREDIT-LIMIT < ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` | ● [app/cbl/CBTRN02C.cbl:403-412] |
| `103` | `'TRANSACTION RECEIVED AFTER ACCT EXPIRATION'` | `ACCT-EXPIRAION-DATE < DALYTRAN-ORIG-TS(1:10)` | ● [app/cbl/CBTRN02C.cbl:414-419] |
| `109` | `'ACCOUNT RECORD NOT FOUND'` | account REWRITE `INVALID KEY` — set but never written to the reject file | ● [app/cbl/CBTRN02C.cbl:554-559] |

## 4. `TRAN-CAT-BAL-RECORD` — written (create + rewrite) by CBTRN02C (layout owned elsewhere: `app/cpy/CVTRA01Y.cpy`, "RECLN = 50")

- ● Dataset `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS`, opened `I-O` [app/jcl/POSTTRAN.jcl:41-42] [app/cbl/CBTRN02C.cbl:329].

| Field | PIC | Written as | Anchor |
|---|---|---|---|
| `TRAN-CAT-KEY` . `TRANCAT-ACCT-ID` | `9(11)` | `XREF-ACCT-ID` | ● [app/cpy/CVTRA01Y.cpy:6] [app/cbl/CBTRN02C.cbl:505] |
| `TRAN-CAT-KEY` . `TRANCAT-TYPE-CD` | `X(02)` | `DALYTRAN-TYPE-CD` | ● [app/cpy/CVTRA01Y.cpy:7] [app/cbl/CBTRN02C.cbl:506] |
| `TRAN-CAT-KEY` . `TRANCAT-CD` | `9(04)` | `DALYTRAN-CAT-CD` | ● [app/cpy/CVTRA01Y.cpy:8] [app/cbl/CBTRN02C.cbl:507] |
| `TRAN-CAT-BAL` | `S9(09)V99` | create: `0 + DALYTRAN-AMT`; update: `TRAN-CAT-BAL + DALYTRAN-AMT` | ● [app/cpy/CVTRA01Y.cpy:9] [app/cbl/CBTRN02C.cbl:508,527] |
| `FILLER` | `X(22)` | INITIALIZE (create) / unchanged (update) | ● [app/cpy/CVTRA01Y.cpy:10] [app/cbl/CBTRN02C.cbl:504] |

### 4.1 FD `FD-TRAN-CAT-BAL-RECORD` (program-local key mirror, owned: `app/cbl/CBTRN02C.cbl`)

| Field | PIC | Anchor |
|---|---|---|
| `FD-TRAN-CAT-KEY` . `FD-TRANCAT-ACCT-ID` | `9(11)` | ● [app/cbl/CBTRN02C.cbl:93-94] |
| `FD-TRAN-CAT-KEY` . `FD-TRANCAT-TYPE-CD` | `X(02)` | ● [app/cbl/CBTRN02C.cbl:95] |
| `FD-TRAN-CAT-KEY` . `FD-TRANCAT-CD` | `9(04)` | ● [app/cbl/CBTRN02C.cbl:96] |
| `FD-FD-TRAN-CAT-DATA` | `X(33)` | ● [app/cbl/CBTRN02C.cbl:97] |

## 5. `ACCOUNT-RECORD` — fields read/updated by CBTRN02C (layout owned elsewhere: `app/cpy/CVACT01Y.cpy`, "RECLN 300")

- ● Dataset `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, opened `I-O`, key `FD-ACCT-ID PIC 9(11)` [app/jcl/POSTTRAN.jcl:39-40] [app/cbl/CBTRN02C.cbl:51-55,311].

| Field | PIC | Use | Anchor |
|---|---|---|---|
| `ACCT-ID` | `9(11)` | key (via `FD-ACCT-ID ← XREF-ACCT-ID`) | ● [app/cpy/CVACT01Y.cpy:5] [app/cbl/CBTRN02C.cbl:394] |
| `ACCT-ACTIVE-STATUS` | `X(01)` | **not referenced** | ● [app/cpy/CVACT01Y.cpy:6] [app/cbl/CBTRN02C.cbl:370-422] |
| `ACCT-CURR-BAL` | `S9(10)V99` | updated: `+ DALYTRAN-AMT` | ● [app/cpy/CVACT01Y.cpy:7] [app/cbl/CBTRN02C.cbl:547] |
| `ACCT-CREDIT-LIMIT` | `S9(10)V99` | read: overlimit bound | ● [app/cpy/CVACT01Y.cpy:8] [app/cbl/CBTRN02C.cbl:407] |
| `ACCT-CASH-CREDIT-LIMIT` | `S9(10)V99` | not referenced | ● [app/cpy/CVACT01Y.cpy:9] |
| `ACCT-EXPIRAION-DATE` | `X(10)` | read: expiry bound (typo verbatim) | ● [app/cpy/CVACT01Y.cpy:11] [app/cbl/CBTRN02C.cbl:414] |
| `ACCT-CURR-CYC-CREDIT` | `S9(10)V99` | read in overlimit formula; updated `+ DALYTRAN-AMT` when `DALYTRAN-AMT >= 0` | ● [app/cpy/CVACT01Y.cpy:13] [app/cbl/CBTRN02C.cbl:403,549] |
| `ACCT-CURR-CYC-DEBIT` | `S9(10)V99` | read in overlimit formula; updated `+ DALYTRAN-AMT` when `DALYTRAN-AMT < 0` | ● [app/cpy/CVACT01Y.cpy:14] [app/cbl/CBTRN02C.cbl:404,551] |
| `ACCT-OPEN-DATE`, `ACCT-REISSUE-DATE`, `ACCT-ADDR-ZIP`, `ACCT-GROUP-ID` | `X(10)` each | not referenced; rewritten unchanged from the READ image | ● [app/cpy/CVACT01Y.cpy:10,12,15-16] [app/cbl/CBTRN02C.cbl:395,554] |
| `FILLER` | `X(178)` | rewritten unchanged | ● [app/cpy/CVACT01Y.cpy:17] [app/cbl/CBTRN02C.cbl:554] |

- ● The three `ADD`s into `ACCT-CURR-BAL`, `ACCT-CURR-CYC-CREDIT`, `ACCT-CURR-CYC-DEBIT` have no `ON SIZE ERROR` [app/cbl/CBTRN02C.cbl:547-551]. ◐ Silent truncation beyond 9,999,999,999.99.

## 6. `CARD-XREF-RECORD` — read only (layout owned elsewhere: `app/cpy/CVACT03Y.cpy`, "RECLN 50")

| Field | PIC | Use | Anchor |
|---|---|---|---|
| `XREF-CARD-NUM` | `X(16)` | key (via `FD-XREF-CARD-NUM ← DALYTRAN-CARD-NUM`) | ● [app/cpy/CVACT03Y.cpy:5] [app/cbl/CBTRN02C.cbl:382] |
| `XREF-CUST-ID` | `9(09)` | displayed by CBTRN01C only | ● [app/cpy/CVACT03Y.cpy:6] [app/cbl/CBTRN01C.cbl:238] |
| `XREF-ACCT-ID` | `9(11)` | account key and `TCATBAL` key component | ● [app/cpy/CVACT03Y.cpy:7] [app/cbl/CBTRN02C.cbl:394,469,505] |

## 7. Program-local structures (owned: `app/cbl/CBTRN02C.cbl`)

### 7.1 FD record areas

| FD | Record | Fields | Anchor |
|---|---|---|---|
| `DALYTRAN-FILE` | `FD-TRAN-RECORD` | `FD-TRAN-ID X(16)`, `FD-CUST-DATA X(334)` | ● [app/cbl/CBTRN02C.cbl:66-69] |
| `TRANSACT-FILE` | `FD-TRANFILE-REC` | `FD-TRANS-ID X(16)` (key), `FD-ACCT-DATA X(334)` | ● [app/cbl/CBTRN02C.cbl:71-74] |
| `XREF-FILE` | `FD-XREFFILE-REC` | `FD-XREF-CARD-NUM X(16)` (key), `FD-XREF-DATA X(34)` | ● [app/cbl/CBTRN02C.cbl:76-79] |
| `ACCOUNT-FILE` | `FD-ACCTFILE-REC` | `FD-ACCT-ID 9(11)` (key), `FD-ACCT-DATA X(289)` | ● [app/cbl/CBTRN02C.cbl:86-89] |

### 7.2 Working storage

| Structure / field | PIC / VALUE | Role | Anchor |
|---|---|---|---|
| `DALYTRAN-STATUS` (`DALYTRAN-STAT1`, `-STAT2`) | `X`, `X` | file status | ● [app/cbl/CBTRN02C.cbl:103-105] |
| `TRANFILE-STATUS`, `XREFFILE-STATUS`, `DALYREJS-STATUS`, `ACCTFILE-STATUS`, `TCATBALF-STATUS` | 2 × `X` each | file statuses | ● [app/cbl/CBTRN02C.cbl:108-129] |
| `IO-STATUS` (`IO-STAT1`, `IO-STAT2`) | `X`, `X` | status copied for display | ● [app/cbl/CBTRN02C.cbl:131-133] |
| `TWO-BYTES-BINARY` / `TWO-BYTES-ALPHA` (`TWO-BYTES-LEFT`, `TWO-BYTES-RIGHT`) | `9(4) BINARY` / REDEFINES `X`,`X` | binary decode of `IO-STAT2` | ● [app/cbl/CBTRN02C.cbl:134-137] |
| `IO-STATUS-04` (`IO-STATUS-0401 PIC 9 VALUE 0`, `IO-STATUS-0403 PIC 999 VALUE 0`) | — | 4-digit displayed status | ● [app/cbl/CBTRN02C.cbl:138-140] |
| `APPL-RESULT` | `S9(9) COMP`; 88 `APPL-AOK VALUE 0`, `APPL-EOF VALUE 16`; literals 8, 12 | I/O outcome | ● [app/cbl/CBTRN02C.cbl:142-144,237,242] |
| `END-OF-FILE` | `X(01) VALUE 'N'`; `'Y'` at EOF | loop control | ● [app/cbl/CBTRN02C.cbl:146,361] |
| `ABCODE`, `TIMING` | `S9(9) BINARY` each; 999 / 0 | `CEE3ABD` args | ● [app/cbl/CBTRN02C.cbl:147-148,709-710] |
| `COBOL-TS` | `COB-YYYY X(04)`, `COB-MM X(02)`, `COB-DD X(02)`, `COB-HH X(02)`, `COB-MIN X(02)`, `COB-SS X(02)`, `COB-MIL X(02)`, `COB-REST X(05)` | receives `FUNCTION CURRENT-DATE` | ● [app/cbl/CBTRN02C.cbl:150-158] |
| `DB2-FORMAT-TS` | `X(26)`; REDEFINES `DB2-YYYY X(004)`, `DB2-STREEP-1 X`, `DB2-MM X(002)`, `DB2-STREEP-2 X`, `DB2-DD X(002)`, `DB2-STREEP-3 X`, `DB2-HH X(002)`, `DB2-DOT-1 X`, `DB2-MIN X(002)`, `DB2-DOT-2 X`, `DB2-SS X(002)`, `DB2-DOT-3 X`, `DB2-MIL 9(002)`, `DB2-REST X(04)` | `TRAN-PROC-TS` source | ● [app/cbl/CBTRN02C.cbl:159-174] |
| `WS-COUNTERS` | `WS-TRANSACTION-COUNT 9(09) VALUE 0`, `WS-REJECT-COUNT 9(09) VALUE 0`, `WS-TEMP-BAL S9(09)V99` | `WS-TRANSACTION-COUNT += 1` per record read; `WS-REJECT-COUNT += 1` per reject; `WS-TEMP-BAL = ACCT-CURR-CYC-CREDIT - ACCT-CURR-CYC-DEBIT + DALYTRAN-AMT` (no `ON SIZE ERROR`, narrower than its `S9(10)V99` operands) | ● [app/cbl/CBTRN02C.cbl:184-187,206,214,403-405] [app/cpy/CVACT01Y.cpy:13-14] |
| `WS-FLAGS` | `WS-CREATE-TRANCAT-REC X(01) VALUE 'N'`; `'Y'` when TCATBAL key absent | create-vs-update switch | ● [app/cbl/CBTRN02C.cbl:189-190,473,478] |
| `RETURN-CODE` (special register) | 4 when `WS-REJECT-COUNT > 0` | step return code | ● [app/cbl/CBTRN02C.cbl:229-231] |

## 8. Program-local structures (owned: `app/cbl/CBTRN01C.cbl`) — nothing written to disk

### 8.1 FD record areas

| FD | Record | Fields | Anchor |
|---|---|---|---|
| `DALYTRAN-FILE` | `FD-TRAN-RECORD` | `FD-TRAN-ID X(16)`, `FD-CUST-DATA X(334)` | ● [app/cbl/CBTRN01C.cbl:66-69] |
| `CUSTOMER-FILE` | `FD-CUSTFILE-REC` | `FD-CUST-ID 9(09)` (key), `FD-CUST-DATA X(491)` | ● [app/cbl/CBTRN01C.cbl:71-74] |
| `XREF-FILE` | `FD-XREFFILE-REC` | `FD-XREF-CARD-NUM X(16)` (key), `FD-XREF-DATA X(34)` | ● [app/cbl/CBTRN01C.cbl:76-79] |
| `CARD-FILE` | `FD-CARDFILE-REC` | `FD-CARD-NUM X(16)` (key), `FD-CARD-DATA X(134)` | ● [app/cbl/CBTRN01C.cbl:81-84] |
| `ACCOUNT-FILE` | `FD-ACCTFILE-REC` | `FD-ACCT-ID 9(11)` (key), `FD-ACCT-DATA X(289)` | ● [app/cbl/CBTRN01C.cbl:86-89] |
| `TRANSACT-FILE` | `FD-TRANFILE-REC` | `FD-TRANS-ID X(16)` (key), `FD-ACCT-DATA X(334)` | ● [app/cbl/CBTRN01C.cbl:91-94] |

### 8.2 Working storage

| Structure / field | PIC / VALUE | Role | Anchor |
|---|---|---|---|
| six `*-STATUS` pairs (`DALYTRAN-`, `CUSTFILE-`, `XREFFILE-`, `CARDFILE-`, `ACCTFILE-`, `TRANFILE-`) | 2 × `X` | file statuses | ● [app/cbl/CBTRN01C.cbl:100-127] |
| `IO-STATUS`, `TWO-BYTES-BINARY`/`-ALPHA`, `IO-STATUS-04` | as in CBTRN02C | status display | ● [app/cbl/CBTRN01C.cbl:129-140] |
| `APPL-RESULT` (88 `APPL-AOK 0`, `APPL-EOF 16`) | `S9(9) COMP` | I/O outcome | ● [app/cbl/CBTRN01C.cbl:142-144] |
| `END-OF-DAILY-TRANS-FILE` | `X(01) VALUE 'N'` | loop control | ● [app/cbl/CBTRN01C.cbl:146,217] |
| `ABCODE`, `TIMING` | `S9(9) BINARY` | `CEE3ABD` args | ● [app/cbl/CBTRN01C.cbl:147-148] |
| `WS-MISC-VARIABLES` | `WS-XREF-READ-STATUS 9(04)`, `WS-ACCT-READ-STATUS 9(04)`; 0 = found, 4 = invalid key | lookup outcome | ● [app/cbl/CBTRN01C.cbl:149-151,233,247] |

## 9. Datasets and VSAM definitions (owned by the packet's JCL)

| Dataset | Definition | Anchor |
|---|---|---|
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS` | `DEFINE CLUSTER` `CYLINDERS(1 5)` `VOLUMES(AWSHJ1)` `KEYS(16 0)` `RECORDSIZE(350 350)` `SHAREOPTIONS(2 3)` `ERASE` `INDEXED`; components `.DATA`, `.INDEX` | ● [app/jcl/TRANFILE.jcl:49-62] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX` | `DEFINE ALTERNATEINDEX` `RELATE(...KSDS)` `KEYS(26 304)` `NONUNIQUEKEY` `UPGRADE` `RECORDSIZE(350,350)` `VOLUMES(AWSHJ1)` `CYLINDERS(5,1)`; components `.AIX.DATA`, `.AIX.INDEX` | ● [app/jcl/TRANFILE.jcl:82-91] [app/jcl/TRANIDX.jcl:25-34] |
| `AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX.PATH` | `DEFINE PATH` `PATHENTRY(...AIX)` | ● [app/jcl/TRANFILE.jcl:99-101] [app/jcl/TRANIDX.jcl:42-44] |
| `AWS.M2.CARDDEMO.DALYREJS` (GDG base) | `DEFINE GENERATIONDATAGROUP` `LIMIT(5)` `SCRATCH` | ● [app/jcl/DALYREJS.jcl:24-28] |
| `AWS.M2.CARDDEMO.DALYREJS(+1)` | `DISP=(NEW,CATLG,DELETE)` `UNIT=SYSDA` `DCB=(RECFM=F,LRECL=430,BLKSIZE=0)` `SPACE=(CYL,(1,1),RLSE)` | ● [app/jcl/POSTTRAN.jcl:34-38] |
| `AWS.M2.CARDDEMO.TRANSACT.COMBINED(+1)` | `DISP=(NEW,CATLG,DELETE)` `UNIT=SYSDA` `DCB=(*.SORTIN)` `SPACE=(CYL,(1,1),RLSE)`; sorted on `TRAN-ID,1,16,CH` ascending | ● [app/jcl/COMBTRAN.jcl:27-37] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS` | input, `DISP=SHR` (producer not in packet) | ● [app/jcl/POSTTRAN.jcl:30-31] |
| `AWS.M2.CARDDEMO.DALYTRAN.PS.INIT` | REPRO source seeding the transaction master | ● [app/jcl/TRANFILE.jcl:69-70] |
| `AWS.M2.CARDDEMO.TRANSACT.BKUP(0)`, `AWS.M2.CARDDEMO.SYSTRAN(0)` | SORTIN concatenation of COMBTRAN | ● [app/jcl/COMBTRAN.jcl:23-26] |
| `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS`, `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` | referenced `DISP=SHR` (defined elsewhere) | ● [app/jcl/POSTTRAN.jcl:32-33,39-42] |
| `AWS.M2.CARDDEMO.LOADLIB` | STEPLIB | ● [app/jcl/POSTTRAN.jcl:24-25] |
