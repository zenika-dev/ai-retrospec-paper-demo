# interest-calculation — data dictionary

Every record/structure the packet's files own or write, verbatim names and PIC clauses, with anchors. Referenced-only layouts (account, cross-reference, transaction) are listed in §5 for the fields CBACT04C reads or writes; they are owned by other units.

Glyphs: `●` confirmed · `◐` inferred · `○` gap.

## 1. `TRAN-CAT-BAL-RECORD` — transaction category balance (owned: `app/cpy/CVTRA01Y.cpy`)

● Header comment: "Data-structure for transaction category balance (RECLN = 50)" [app/cpy/CVTRA01Y.cpy:2].

| Level / field | PIC | Role | Anchor |
|---|---|---|---|
| `01 TRAN-CAT-BAL-RECORD` | (group, 50 bytes) | one balance per (account, type, category) | ● [app/cpy/CVTRA01Y.cpy:4] |
| `05 TRAN-CAT-KEY` | (group, 17 bytes) | VSAM primary key | ● [app/cpy/CVTRA01Y.cpy:5] |
| `10 TRANCAT-ACCT-ID` | `PIC 9(11)` | account id; drives the control break and the account/xref lookups | ● [app/cpy/CVTRA01Y.cpy:6] [app/cbl/CBACT04C.cbl:194,201-204] |
| `10 TRANCAT-TYPE-CD` | `PIC X(02)` | transaction type code; part of the rate lookup key | ● [app/cpy/CVTRA01Y.cpy:7] [app/cbl/CBACT04C.cbl:212] |
| `10 TRANCAT-CD` | `PIC 9(04)` | transaction category code; part of the rate lookup key | ● [app/cpy/CVTRA01Y.cpy:8] [app/cbl/CBACT04C.cbl:211] |
| `05 TRAN-CAT-BAL` | `PIC S9(09)V99` | balance on which interest is computed | ● [app/cpy/CVTRA01Y.cpy:9] [app/cbl/CBACT04C.cbl:465] |
| `05 FILLER` | `PIC X(22)` | unused | ● [app/cpy/CVTRA01Y.cpy:10] |

- ● Program-side FD mirror: `FD-TRAN-CAT-BAL-RECORD` = `FD-TRAN-CAT-KEY` (`FD-TRANCAT-ACCT-ID PIC 9(11)`, `FD-TRANCAT-TYPE-CD PIC X(02)`, `FD-TRANCAT-CD PIC 9(04)`) + `FD-FD-TRAN-CAT-DATA PIC X(33)`; `RECORD KEY IS FD-TRAN-CAT-KEY` [app/cbl/CBACT04C.cbl:31,61-67].
- ● Access: read-only, sequential (key order) in CBACT04C [app/cbl/CBACT04C.cbl:28-32,236,326].
- ● Dataset: `AWS.M2.CARDDEMO.TCATBALF.VSAM.KSDS` [app/jcl/INTCALC.jcl:27-28].
- ○ Valid values of `TRANCAT-TYPE-CD` / `TRANCAT-CD` are not defined in this packet; the sample rate table uses types `01`-`07` and categories `0001`-`0004` [app/data/ASCII/discgrp.txt:1-51] (question in `questions.md`).
- ● No level-88 or constant defines these codes anywhere in the packet's files; the only literal codes are the interest posting's own `'01'`/`'05'` [app/cbl/CBACT04C.cbl:482-483] [app/cpy/CVTRA01Y.cpy:4-10].

## 2. `DIS-GROUP-RECORD` — disclosure group rate (owned: `app/cpy/CVTRA02Y.cpy`)

● Header comment: "Data-structure for disclosure group (RECLN = 50)" [app/cpy/CVTRA02Y.cpy:2].

| Level / field | PIC | Role | Anchor |
|---|---|---|---|
| `01 DIS-GROUP-RECORD` | (group, 50 bytes) | one annual rate per (group, type, category) | ● [app/cpy/CVTRA02Y.cpy:4] |
| `05 DIS-GROUP-KEY` | (group, 16 bytes) | VSAM primary key, `KEYS(16 0)` | ● [app/cpy/CVTRA02Y.cpy:5] [app/jcl/DISCGRP.jcl:40] |
| `10 DIS-ACCT-GROUP-ID` | `PIC X(10)` | pricing group id; matched against `ACCT-GROUP-ID`, fallback literal `'DEFAULT'` | ● [app/cpy/CVTRA02Y.cpy:6] [app/cbl/CBACT04C.cbl:210,437] |
| `10 DIS-TRAN-TYPE-CD` | `PIC X(02)` | transaction type code | ● [app/cpy/CVTRA02Y.cpy:7] |
| `10 DIS-TRAN-CAT-CD` | `PIC 9(04)` | transaction category code | ● [app/cpy/CVTRA02Y.cpy:8] |
| `05 DIS-INT-RATE` | `PIC S9(04)V99` | rate; ◐ annual percentage (divided by 1200 for a month); `0` means "no interest" | ● [app/cpy/CVTRA02Y.cpy:9] [app/cbl/CBACT04C.cbl:214,465] |
| `05 FILLER` | `PIC X(28)` | unused | ● [app/cpy/CVTRA02Y.cpy:10] |

- ● Program-side FD mirror: `FD-DISCGRP-REC` = `FD-DISCGRP-KEY` (`FD-DIS-ACCT-GROUP-ID PIC X(10)`, `FD-DIS-TRAN-TYPE-CD PIC X(02)`, `FD-DIS-TRAN-CAT-CD PIC 9(04)`) + `FD-DISCGRP-DATA PIC X(34)`; `RECORD KEY IS FD-DISCGRP-KEY` [app/cbl/CBACT04C.cbl:50,76-82].
- ● Access: read-only, random, in CBACT04C [app/cbl/CBACT04C.cbl:47-51,272,416,444].
- ● Dataset: `AWS.M2.CARDDEMO.DISCGRP.VSAM.KSDS`, `RECORDSIZE(50 50)`, `SHAREOPTIONS(2 3)`, loaded by REPRO from `AWS.M2.CARDDEMO.DISCGRP.PS` [app/jcl/DISCGRP.jcl:36-49,56-61] [app/jcl/INTCALC.jcl:35-36].
- Observed key values in sample data (◐ decoded per layout): `DIS-ACCT-GROUP-ID` ∈ {`A000000000`, `DEFAULT   `, `ZEROAPR   `}; `DIS-INT-RATE` ∈ {0.00, 15.00, 25.00} [app/data/ASCII/discgrp.txt:1-51]. ◐ The trailing `{` in each rate field is the EBCDIC positive-sign zone of the last digit (zoned decimal `+0`) as rendered in ASCII.

## 3. Program-local structures written by CBACT04C (owned: `app/cbl/CBACT04C.cbl`)

### 3.1 FD record areas

| Record | Fields | Anchor |
|---|---|---|
| `FD-XREFFILE-REC` | `FD-XREF-CARD-NUM PIC X(16)` (RECORD KEY), `FD-XREF-CUST-NUM PIC 9(09)`, `FD-XREF-ACCT-ID PIC 9(11)` (ALTERNATE RECORD KEY), `FD-XREF-FILLER PIC X(14)` | ● [app/cbl/CBACT04C.cbl:37-38,69-74] |
| `FD-ACCTFILE-REC` | `FD-ACCT-ID PIC 9(11)` (RECORD KEY), `FD-ACCT-DATA PIC X(289)` | ● [app/cbl/CBACT04C.cbl:44,84-87] |
| `FD-TRANFILE-REC` | `FD-TRANS-ID PIC X(16)`, `FD-ACCT-DATA PIC X(334)` (duplicate data-name, see analysis §1.9) | ● [app/cbl/CBACT04C.cbl:89-92] |

### 3.2 Working storage

| Field | PIC / VALUE | Role | Anchor |
|---|---|---|---|
| `TCATBALF-STATUS` (`-STAT1`, `-STAT2`) | `PIC X` ×2 | file status TCATBALF | ● [app/cbl/CBACT04C.cbl:98-100] |
| `XREFFILE-STATUS` | `PIC X` ×2 | file status XREFFILE | ● [app/cbl/CBACT04C.cbl:103-105] |
| `DISCGRP-STATUS` | `PIC X` ×2 | file status DISCGRP | ● [app/cbl/CBACT04C.cbl:108-110] |
| `ACCTFILE-STATUS` | `PIC X` ×2 | file status ACCTFILE | ● [app/cbl/CBACT04C.cbl:113-115] |
| `TRANFILE-STATUS` | `PIC X` ×2 | file status TRANSACT | ● [app/cbl/CBACT04C.cbl:118-120] |
| `IO-STATUS` (`IO-STAT1`, `IO-STAT2`) | `PIC X` ×2 | copy of the failing status for display | ● [app/cbl/CBACT04C.cbl:122-124] |
| `TWO-BYTES-BINARY` / `TWO-BYTES-ALPHA` (`TWO-BYTES-LEFT`, `TWO-BYTES-RIGHT`) | `PIC 9(4) BINARY` redefined as `PIC X` ×2 | converts the 2nd status byte to a number | ● [app/cbl/CBACT04C.cbl:125-128] |
| `IO-STATUS-04` (`IO-STATUS-0401 PIC 9 VALUE 0`, `IO-STATUS-0403 PIC 999 VALUE 0`) | 4 digits | displayed `NNNN` status | ● [app/cbl/CBACT04C.cbl:129-131] |
| `APPL-RESULT` | `PIC S9(9) COMP`; 88 `APPL-AOK VALUE 0`, 88 `APPL-EOF VALUE 16` | operation outcome (8 pending, 12 error) | ● [app/cbl/CBACT04C.cbl:133-135] |
| `END-OF-FILE` | `PIC X(01) VALUE 'N'` | loop control, `'Y'` at status `'10'` | ● [app/cbl/CBACT04C.cbl:137,340] |
| `ABCODE`, `TIMING` | `PIC S9(9) BINARY` | CEE3ABD args (999, 0) | ● [app/cbl/CBACT04C.cbl:138-139,630-631] |
| `COBOL-TS` (`COB-YYYY X(04)`, `COB-MM X(02)`, `COB-DD X(02)`, `COB-HH X(02)`, `COB-MIN X(02)`, `COB-SS X(02)`, `COB-MIL X(02)`, `COB-REST X(05)`) | 21 bytes | receives `FUNCTION CURRENT-DATE` | ● [app/cbl/CBACT04C.cbl:141-149,614] |
| `DB2-FORMAT-TS` | `PIC X(26)` redefined as `DB2-YYYY X(004)`, `DB2-STREEP-1 X`, `DB2-MM X(002)`, `DB2-STREEP-2 X`, `DB2-DD X(002)`, `DB2-STREEP-3 X`, `DB2-HH X(002)`, `DB2-DOT-1 X`, `DB2-MIN X(002)`, `DB2-DOT-2 X`, `DB2-SS X(002)`, `DB2-DOT-3 X`, `DB2-MIL 9(002)`, `DB2-REST X(04)` | `YYYY-MM-DD-HH.MM.SS.hh0000` timestamp | ● [app/cbl/CBACT04C.cbl:150-165,615-624] |
| `01 WS-MISC-VARS` | group | holds the four control-break / interest fields below | ● [app/cbl/CBACT04C.cbl:166] |
| `WS-LAST-ACCT-NUM` | `PIC X(11) VALUE SPACES` | previous account id (control break) | ● [app/cbl/CBACT04C.cbl:167] |
| `WS-MONTHLY-INT` | `PIC S9(09)V99` | interest of one category row | ● [app/cbl/CBACT04C.cbl:168] |
| `WS-TOTAL-INT` | `PIC S9(09)V99` | interest accumulated for the account | ● [app/cbl/CBACT04C.cbl:169] |
| `WS-FIRST-TIME` | `PIC X(01) VALUE 'Y'` | suppresses the flush before the first account | ● [app/cbl/CBACT04C.cbl:170] |
| `01 WS-COUNTERS` | group | holds the two counters below | ● [app/cbl/CBACT04C.cbl:171] |
| `WS-RECORD-COUNT` | `PIC 9(09) VALUE 0` | input records read (unused afterwards) | ● [app/cbl/CBACT04C.cbl:172] |
| `WS-TRANID-SUFFIX` | `PIC 9(06) VALUE 0` | per-run sequence, suffix of `TRAN-ID` | ● [app/cbl/CBACT04C.cbl:173] |

### 3.3 Linkage

| Field | PIC | Role | Anchor |
|---|---|---|---|
| `EXTERNAL-PARMS` / `PARM-LENGTH` | `PIC S9(04) COMP` | JCL PARM length (never tested) | ● [app/cbl/CBACT04C.cbl:176-177] |
| `PARM-DATE` | `PIC X(10)` | JCL PARM value, prefix of `TRAN-ID`; JCL supplies `'2022071800'` | ● [app/cbl/CBACT04C.cbl:178,476] [app/jcl/INTCALC.jcl:22] |

## 4. Output written: interest transaction (`TRAN-RECORD`, layout owned elsewhere: `app/cpy/CVTRA05Y.cpy`)

● "Data-structure for TRANsaction record (RECLN = 350)" [app/cpy/CVTRA05Y.cpy:2]. Values set by CBACT04C per interest posting:

| Field | PIC | Value written | Anchor |
|---|---|---|---|
| `TRAN-ID` | `PIC X(16)` | `PARM-DATE` (10) ‖ `WS-TRANID-SUFFIX` (6) | ● [app/cpy/CVTRA05Y.cpy:5] [app/cbl/CBACT04C.cbl:476-480] |
| `TRAN-TYPE-CD` | `PIC X(02)` | `'01'` | ● [app/cpy/CVTRA05Y.cpy:6] [app/cbl/CBACT04C.cbl:482] |
| `TRAN-CAT-CD` | `PIC 9(04)` | literal `'05'` (◐ stored `0005`) | ● [app/cpy/CVTRA05Y.cpy:7] [app/cbl/CBACT04C.cbl:483] |
| `TRAN-SOURCE` | `PIC X(10)` | `'System'` | ● [app/cpy/CVTRA05Y.cpy:8] [app/cbl/CBACT04C.cbl:484] |
| `TRAN-DESC` | `PIC X(100)` | bytes 1-24 = `'Int. for a/c '` ‖ `ACCT-ID`; bytes 25-100 not written by the STRING (◐ WORKING-STORAGE initial content, not guaranteed spaces) | ● [app/cpy/CVTRA05Y.cpy:9] [app/cbl/CBACT04C.cbl:485-489] |
| `TRAN-AMT` | `PIC S9(09)V99` | `WS-MONTHLY-INT` | ● [app/cpy/CVTRA05Y.cpy:10] [app/cbl/CBACT04C.cbl:490] |
| `TRAN-MERCHANT-ID` | `PIC 9(09)` | `0` | ● [app/cpy/CVTRA05Y.cpy:11] [app/cbl/CBACT04C.cbl:491] |
| `TRAN-MERCHANT-NAME` | `PIC X(50)` | `SPACES` | ● [app/cpy/CVTRA05Y.cpy:12] [app/cbl/CBACT04C.cbl:492] |
| `TRAN-MERCHANT-CITY` | `PIC X(50)` | `SPACES` | ● [app/cpy/CVTRA05Y.cpy:13] [app/cbl/CBACT04C.cbl:493] |
| `TRAN-MERCHANT-ZIP` | `PIC X(10)` | `SPACES` | ● [app/cpy/CVTRA05Y.cpy:14] [app/cbl/CBACT04C.cbl:494] |
| `TRAN-CARD-NUM` | `PIC X(16)` | `XREF-CARD-NUM` | ● [app/cpy/CVTRA05Y.cpy:15] [app/cbl/CBACT04C.cbl:495] |
| `TRAN-ORIG-TS` | `PIC X(26)` | `DB2-FORMAT-TS` (run time) | ● [app/cpy/CVTRA05Y.cpy:16] [app/cbl/CBACT04C.cbl:497] |
| `TRAN-PROC-TS` | `PIC X(26)` | `DB2-FORMAT-TS` (same value) | ● [app/cpy/CVTRA05Y.cpy:17] [app/cbl/CBACT04C.cbl:498] |
| `FILLER` | `PIC X(20)` | not set | ● [app/cpy/CVTRA05Y.cpy:18] |

- ● Physical file: `AWS.M2.CARDDEMO.SYSTRAN(+1)`, `RECFM=F,LRECL=350` [app/jcl/INTCALC.jcl:37-41].

## 5. Referenced layouts (fields read/updated by CBACT04C; owned by other units)

### 5.1 `ACCOUNT-RECORD` (`app/cpy/CVACT01Y.cpy`, "account entity (RECLN 300)")

| Field | PIC | Use in this unit | Anchor |
|---|---|---|---|
| `ACCT-ID` | `PIC 9(11)` | read into `TRAN-DESC` | ● [app/cpy/CVACT01Y.cpy:5] [app/cbl/CBACT04C.cbl:486] |
| `ACCT-ACTIVE-STATUS` | `PIC X(01)` | **not consulted** | ● [app/cpy/CVACT01Y.cpy:6] [app/cbl/CBACT04C.cbl:350-356] |
| `ACCT-CURR-BAL` | `PIC S9(10)V99` | **written**: `+= WS-TOTAL-INT` | ● [app/cpy/CVACT01Y.cpy:7] [app/cbl/CBACT04C.cbl:352] |
| `ACCT-CREDIT-LIMIT`, `ACCT-CASH-CREDIT-LIMIT` | `PIC S9(10)V99` | untouched | ● [app/cpy/CVACT01Y.cpy:8-9] |
| `ACCT-OPEN-DATE`, `ACCT-EXPIRAION-DATE`, `ACCT-REISSUE-DATE` | `PIC X(10)` | untouched (typo `EXPIRAION` is verbatim) | ● [app/cpy/CVACT01Y.cpy:10-12] |
| `ACCT-CURR-CYC-CREDIT` | `PIC S9(10)V99` | **written**: reset to 0 | ● [app/cpy/CVACT01Y.cpy:13] [app/cbl/CBACT04C.cbl:353] |
| `ACCT-CURR-CYC-DEBIT` | `PIC S9(10)V99` | **written**: reset to 0 | ● [app/cpy/CVACT01Y.cpy:14] [app/cbl/CBACT04C.cbl:354] |
| `ACCT-ADDR-ZIP` | `PIC X(10)` | untouched | ● [app/cpy/CVACT01Y.cpy:15] |
| `ACCT-GROUP-ID` | `PIC X(10)` | read: disclosure group of the account → rate key | ● [app/cpy/CVACT01Y.cpy:16] [app/cbl/CBACT04C.cbl:210] |
| `FILLER` | `PIC X(178)` | untouched | ● [app/cpy/CVACT01Y.cpy:17] |

- ● Whole record rewritten to `AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS` at each account break — for every account of the run except the last in key order, which is never rewritten (dead EOF branch, analysis §1.4 step 9) [app/cbl/CBACT04C.cbl:188-222,356] [app/jcl/INTCALC.jcl:33-34].

### 5.2 `CARD-XREF-RECORD` (`app/cpy/CVACT03Y.cpy`, "card xref (RECLN 50)")

| Field | PIC | Use | Anchor |
|---|---|---|---|
| `XREF-CARD-NUM` | `PIC X(16)` | read → `TRAN-CARD-NUM` | ● [app/cpy/CVACT03Y.cpy:5] [app/cbl/CBACT04C.cbl:495] |
| `XREF-CUST-ID` | `PIC 9(09)` | not used | ● [app/cpy/CVACT03Y.cpy:6] |
| `XREF-ACCT-ID` | `PIC 9(11)` | alternate key used for the lookup (via `FD-XREF-ACCT-ID`) | ● [app/cpy/CVACT03Y.cpy:7] [app/cbl/CBACT04C.cbl:204,395] |
| `FILLER` | `PIC X(14)` | — | ● [app/cpy/CVACT03Y.cpy:8] |

- ● Datasets: base `AWS.M2.CARDDEMO.CARDXREF.VSAM.KSDS`, AIX path `AWS.M2.CARDDEMO.CARDXREF.VSAM.AIX.PATH` [app/jcl/INTCALC.jcl:29-32].
